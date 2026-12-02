"""Render a scene, synthesize original ambience/Foley and mux the result."""
import argparse,json,math,os,subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
from art import frame,W,H
ROOT=Path(__file__).resolve().parents[1];os.chdir(ROOT)
SR=48000;FPS=24

def ff(*args):subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,args)],check=True)
def audio(scene,dest):
    count=scene['frames']*SR//FPS;voice=np.zeros(count,np.float32)
    for shot in scene['shots']:
        y,rate=sf.read(shot['wav'],dtype='float32');assert rate==24000
        # Linear interpolation to the shared 48kHz clock.
        y=np.interp(np.arange(len(y)*2)/2,np.arange(len(y)),y).astype(np.float32)
        start=shot['start']*SR//FPS;voice[start:start+len(y)]=y*min(1.9,.105/max(.03,float(np.sqrt(np.mean(y*y)))))
    rng=np.random.default_rng(400+scene['id']);loc=scene['location'];out=Path(dest)
    with sf.SoundFile(out,'w',samplerate=SR,channels=2,subtype='PCM_16') as f:
        for start in range(0,count,SR*4):
            end=min(count,start+SR*4);t=np.arange(start,end,dtype=np.float64)/SR;v=voice[start:end];root=49 if scene['id']<7 else 65.406
            chord=.022*np.sin(2*np.pi*root*t)+.013*np.sin(2*np.pi*root*1.5*t)+.009*np.sin(2*np.pi*root*(1.19 if scene['id']<7 else 1.25)*t)
            wind=rng.normal(0,1,len(t));wind=np.convolve(wind,np.ones(35)/35,mode='same')*.045
            waves=wind*(1+.55*np.sin(2*np.pi*.19*t))*(1 if loc in ['harbor','causeway','sea','dawn'] else .32)
            cue=np.zeros(len(t))
            for i,shot in enumerate(scene['shots']):
                if shot['speaker']=='E' or (scene['id'] in [1,6,7] and i==0):
                    dt=t-shot['start']/FPS;active=dt>=0;dd=np.maximum(0,dt);cue+=active*np.exp(-dd*2)*(.03*np.sin(2*np.pi*220*dd)+.017*np.sin(2*np.pi*331*dd))
            duck=1-.40*np.clip(np.abs(v)*6,0,1);fade=np.minimum(1,t/.3)*np.minimum(1,(count/SR-t)/.5)
            bed=(chord+waves+cue)*duck*fade;stereo=np.column_stack([v+bed,v+bed*.93+wind*.1*fade]);f.write(np.clip(stereo,-.89,.89))

def render(scene):
    out=Path('reels');out.mkdir(exist_ok=True);tag=f"s{scene['id']:02d}";wav=out/(tag+'.wav');silent=out/(tag+'.silent.mp4');final=out/(tag+'.mp4')
    audio(scene,wav)
    cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=1920:1080:flags=lanczos,format=yuv420p','-an','-c:v','libx264','-preset','veryfast','-tune','animation','-crf','19','-threads','3','-video_track_timescale','24000',str(silent)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE);shots=scene['shots'];i=0
    try:
        for n in range(scene['frames']):
            while i+1<len(shots) and n>=((shots[i]['end']+shots[i+1]['start'])//2):i+=1
            proc.stdin.write(frame(scene,shots[i],n).tobytes())
            if n%480==0:print(tag,n,'/',scene['frames'],flush=True)
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError('FFmpeg picture render failed')
    except BaseException:
        proc.kill();proc.wait();raise
    ff('-i',wav,'-c:a','flac',out/(tag+'.flac'))
    silent.replace(final);wav.unlink()

def main():
    p=argparse.ArgumentParser();p.add_argument('scenes',nargs='+',type=int);args=p.parse_args()
    data=json.loads(Path('prepared/timing.json').read_text());scenes={s['id']:s for s in data['scenes']}
    for sid in args.scenes:render(scenes[sid])
if __name__=='__main__':main()
