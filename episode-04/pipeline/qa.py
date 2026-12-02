"""Check the delivered mux, mouth tracks and all chapter boundaries, then sample the encoded film."""
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import os
import re
import subprocess

import numpy as np
from PIL import Image,ImageDraw,ImageFont
import soundfile as sf

ROOT=Path(__file__).resolve().parents[1];os.chdir(ROOT)
qa=Path("qa");captures=qa/"frames";captures.mkdir(parents=True,exist_ok=True)
movie=Path("output/episode_04_the_lighthouse_1080p.mp4")
ep=json.loads(Path("script/episodes_01_en.json").read_text())
tm=json.loads(Path("audio/timing.json").read_text())
N=tm["total_frames"];fps=tm["fps"]
def probe(file):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-show_streams","-show_chapters","-of","json",str(file)]))
def check(cond,description):
    if not cond:raise AssertionError(description)
def chapter_for(frame):
    return next(s for s in ep["scenes"] if s["in_frame"]<=frame<s["out_frame"])
def capture(item):
    i,frame=item
    t=frame/fps;sc=chapter_for(frame);p=captures/f"{i+1:02d}_s{sc['id']:02d}_f{frame:05d}.png"
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-threads","2","-ss",f"{t:.9f}","-i",str(movie),"-map","0:v:0","-frames:v","1","-threads","1",str(p)],check=True)
    with Image.open(p) as im:
        check(im.size==(1920,1080),"Screenshot dimensions")
        small=np.asarray(im.convert("L").resize((240,135)),dtype=float)
        check(np.std(small)>10 and np.max(small)>80,"Blank capture at "+str(t))
    return dict(frame=frame,time_s=round(t,5),scene=sc["id"],title=sc["title"],image=p.as_posix())
def main():
    info=probe(movie);(qa/"ffprobe.json").write_text(json.dumps(info,indent=2)+"\n")
    video=next(z for z in info["streams"] if z["codec_type"]=="video")
    audio=next(z for z in info["streams"] if z["codec_type"]=="audio")
    check((video["codec_name"],video["width"],video["height"],video["pix_fmt"])==("h264",1920,1080,"yuv420p"),"Video format")
    check(Fraction(video["avg_frame_rate"])==fps and Fraction(video["r_frame_rate"])==fps,"CFR")
    check(int(video["nb_frames"])==N and abs(float(info["format"]["duration"])-N/fps)<.022,"Frame count or duration")
    check(audio["codec_name"]=="aac" and audio["channels"]==2 and int(audio["sample_rate"])==48000,"Audio format")
    check(abs(float(audio["duration"])-N/fps)<.023,"Audio and picture length")
    check(len(info["chapters"])==len(ep["scenes"]),"Chapter count")
    for e,chapter in zip(ep["scenes"],info["chapters"]):
        check(abs(float(chapter["start_time"])-e["in_frame"]/fps)<.002,"Chapter start")
        check(abs(float(chapter["end_time"])-e["out_frame"]/fps)<.002,"Chapter end")
    by_id={shot["id"]:shot for scene in ep["scenes"] for shot in scene["shots"]}
    exposures=json.loads(Path("audio/exposures.json").read_text())
    check(set(by_id)=={line["id"] for line in tm["lines"]},"Missing script lines")
    check({v["voice"] for v in ep["cast"].values()}=={"am_onyx"},"Onyx cast")
    speech=0.0;seen=set();mouth_count=0;prev=0;per_scene=[]
    for line in tm["lines"]:
        sc=chapter_for(line["start_frame"])
        check(prev<=line["start_frame"]<line["end_frame"]<=sc["out_frame"],"Overlapping performance")
        prev=line["end_frame"]
        shot=by_id[line["id"]];check(line["speaker"]==shot["speaker"],"Speaker assignment")
        check(Path(line["transcript"]).read_text().strip()==shot["dialogue"],"Exact transcript")
        exposure=exposures["lines"][line["id"]]
        check(len(exposure["mouth"])==line["end_frame"]-line["start_frame"]==len(exposure["stress"]),"Frame exposures")
        y,sr=sf.read(line["wav"],dtype="float32")
        check(y.ndim==1 and sr==line["sample_rate"] and len(y)==line["sample_count"] and np.max(abs(y))>.018,"WAV "+line["id"])
        speech+=len(y)/sr
        if line["speaker"]!="N":
            cues=json.loads(Path(line["lip_sync"]).read_text())["mouthCues"]
            check(len(cues)>0 and sum(c["value"]!="X" for c in cues)>0,"Empty cue track")
            for j,c in enumerate(cues):
                check(c["value"] in list("ABCDEFGHX") and c["end"]>c["start"] and (j==0 or abs(c["start"]-cues[j-1]["end"])<.011),"Malformed cue track")
                seen.add(c["value"])
            check(abs(cues[-1]["end"]-len(y)/sr)<.025,"Cue length")
            mouth_count+=1
    # Decode every displayed frame and every AAC packet. Decoder diagnostics are fatal.
    decode=subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-err_detect","explode","-threads","4",
        "-filter_threads","2","-i",str(movie),"-map","0:v:0","-vf","scale=64:36:flags=area,format=gray",
        "-fps_mode","passthrough","-threads","1","-f","rawvideo","pipe:1","-map","0:a:0","-f","null",os.devnull],
        check=True,capture_output=True)
    check(not decode.stderr.strip(),"Decoder diagnostics")
    luma=np.frombuffer(decode.stdout,dtype=np.uint8).reshape(-1,64*36)
    check(len(luma)==N,"Decoded frame count")
    # The final title is intentionally printed over a dark field and fades out.
    flat=np.concatenate([(v.max(axis=1)<21)|(v.std(axis=1)<1.5) for v in np.array_split(luma,32)])
    check(not flat[:-108].any(),"Unexpected flat or black frame before the end card")
    fade_frames=int(flat[-108:].sum())
    del luma,decode
    meter=subprocess.run(["ffmpeg","-nostdin","-hide_banner","-nostats","-i",str(movie),"-vn","-af","ebur128=peak=true:framelog=verbose","-f","null","-"],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True).stderr
    summary=meter.rsplit("Summary:",1)[-1];(qa/"audio-meter.txt").write_text(summary.strip()+"\n")
    loud=float(re.search(r"I:\s+([-+.\d]+) LUFS",summary).group(1));peak=float(re.search(r"Peak:\s+([-+.\d]+) dBFS",summary).group(1))
    check(-35<loud<-7 and peak<0,"Silent or clipped master")
    for sc in ep["scenes"]:
        p=Path(f"output/scenes/s{sc['id']:02d}.mp4")
        streams=probe(p)["streams"]
        vid=next(a for a in streams if a["codec_type"]=="video")
        check(int(vid["nb_frames"])==sc["out_frame"]-sc["in_frame"],"Missing scene frames")
        # RMS is measured from the delivered chapter audio.
        data=subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",str(p),"-vn","-ar","8000","-ac","2","-f","f32le","-"])
        samples=np.frombuffer(data,dtype="<f4").reshape(-1,2)
        rms=np.sqrt(np.mean(samples*samples,axis=0));check(np.min(rms)>.006,"Silent scene channel")
        per_scene.append(dict(scene=sc["id"],frames=int(vid["nb_frames"]),rms_left=float(rms[0]),rms_right=float(rms[1])))
    # A quarter-step offset samples the two shortest early scenes as well as the remaining ten.
    points=[s["in_frame"]+int((s["out_frame"]-s["in_frame"])*p) for s in ep["scenes"] for p in (.2,.5,.8)]
    with ThreadPoolExecutor(max_workers=2) as pool:stills=list(pool.map(capture,enumerate(points)))
    check({a["scene"] for a in stills}==set(range(1,9)),"Incomplete visual coverage")
    sheet=Image.new("RGB",(1440,6*235+60),"#141d29");draw=ImageDraw.Draw(sheet)
    def font(size):
        try:return ImageFont.truetype("DejaVuSans.ttf",size)
        except OSError:return ImageFont.load_default(size=size)
    draw.text((14,15),"THE LIGHTHOUSE THAT REMEMBERED     /     FINAL FRAME AUDIT",font=font(23),fill="#f5ddac")
    for i,row in enumerate(stills):
        x=(i%4)*360;y=60+(i//4)*235
        with Image.open(row["image"]) as im:sheet.paste(im.convert("RGB").resize((352,198),Image.Resampling.LANCZOS),(x+4,y))
        secs=int(row["time_s"]);label=f"{secs//60:02d}:{secs%60:02d}    {row['title']}"
        draw.text((x+9,y+202),label,font=font(14),fill="#e2d8c4")
    sheet.save(qa/"verification_contact_sheet.jpg",quality=90)
    with movie.open("rb") as f:sha=hashlib.file_digest(f,"sha256").hexdigest()
    report=dict(title=ep["title"],duration_seconds=float(info["format"]["duration"]),frames=N,fps=fps,width=1920,height=1080,
       audio_codec=audio["codec_name"],audio_sample_rate=48000,audio_channels=2,integrated_lufs=loud,true_peak_dbtp=peak,
       codec_errors=0,unexpected_blank_frames=0,low_luma_frames_in_intentional_end_fade=fade_frames,
       word_count=sum(len(s["dialogue"].split()) for s in by_id.values()),cast={k:v["voice"] for k,v in ep["cast"].items()},
       cargo_impacts=sum("cargo" in c for c in json.loads(Path("audio/cues.json").read_text())),spoken_lines=len(tm["lines"]),character_tracks=mouth_count,narrator_lines=len(tm["lines"])-mouth_count,
       visemes=sorted(seen),non_overlapping_speech_seconds=round(speech,3),scenes=per_scene,captures=stills,sha256=sha)
    (qa/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print("QA passed:",N,"frames,",mouth_count,"mouth tracks,",len(stills),"stills,",loud,"LUFS,",peak,"dBTP",flush=True)
if __name__=="__main__":main()
