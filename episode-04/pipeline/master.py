"""Assemble, validate, and produce the downloadable MP4 and verification report."""
import hashlib,json,subprocess,os
from pathlib import Path
from fractions import Fraction
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1];os.chdir(ROOT)
def ff(*args):subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,args)],check=True)
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(p)]))
def main():
    data=json.loads(Path('prepared/timing.json').read_text());scenes=data['scenes'];out=Path('output');out.mkdir(exist_ok=True);qa=Path('qa');qa.mkdir(exist_ok=True)
    video=[Path(f"reels/s{s['id']:02d}.mp4").resolve() for s in scenes]
    audio=[Path(f"reels/s{s['id']:02d}.flac").resolve() for s in scenes]
    assert all(p.is_file() for p in video+audio)
    for i,(v,a) in enumerate(zip(video,audio)):
        vs=probe(v)['streams'][0];au=probe(a)['streams'][0]
        assert int(vs['nb_frames'])==scenes[i]['frames']
        assert Fraction(au['duration_ts'])*Fraction(au['time_base'])==Fraction(scenes[i]['frames'],24)
    def listing(name,items):
        p=out/name;p.write_text('ffconcat version 1.0\n'+''.join(f"file '{item}'\n" for item in items));return p
    vlist=listing('picture.ffconcat',video);alist=listing('audio.ffconcat',audio)
    chapters=[';FFMETADATA1','title='+data['title']];pos=0
    for scene in scenes:
        end=pos+scene['frames'];chapters+=['[CHAPTER]','TIMEBASE=1/24',f'START={pos}',f'END={end}','title='+scene['title']];pos=end
    meta=out/'chapters.ffmeta';meta.write_text('\n'.join(chapters)+'\n');movie=out/'episode_04_the_lighthouse_1080p.mp4'
    ff('-f','concat','-safe','0','-i',vlist,'-f','concat','-safe','0','-i',alist,'-f','ffmetadata','-i',meta,'-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-c:v','copy','-video_track_timescale','24000','-c:a','aac','-b:a','192k','-movflags','+faststart',movie)
    info=probe(movie);v=next(x for x in info['streams'] if x['codec_type']=='video');a=next(x for x in info['streams'] if x['codec_type']=='audio')
    assert (v['width'],v['height'],v['codec_name'])==(1920,1080,'h264');assert Fraction(v['avg_frame_rate'])==24;assert int(v['nb_frames'])==pos;assert a['channels']==2 and int(a['sample_rate'])==48000
    assert abs(float(info['format']['duration'])-pos/24)<.12;assert len(info['chapters'])==len(scenes)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(movie),'-map','0:v','-map','0:a','-f','null','-'],check=True)
    sheet=Image.new('RGB',(960,3*180),'#182c38');draw=ImageDraw.Draw(sheet);start=0
    for i,s in enumerate(scenes):
        p=qa/f"chapter-{i+1:02d}.jpg";ff('-ss',f'{(start+s["frames"]//2)/24:.4f}','-i',movie,'-frames:v','1','-vf','scale=448:252',p)
        with Image.open(p) as im:sheet.paste(im.resize((304,171)),((i%3)*320+8,(i//3)*180))
        start+=s['frames']
    sheet.save(qa/'contact-sheet.jpg',quality=90)
    (qa/'ffprobe.json').write_text(json.dumps(info,indent=2));
    with movie.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    report=dict(title=data['title'],voice=data['voice'],frames=pos,duration_seconds=pos/24,chapters=len(scenes),lines=sum(len(s['shots']) for s in scenes),resolution='1920x1080',fps=24,audio='48 kHz stereo AAC',decode='passed',sha256=sha)
    (qa/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
    for p in [vlist,alist,meta]:p.unlink()
if __name__=='__main__':main()
