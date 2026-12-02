"""Fetch verified Kokoro weights, synthesize every line and produce frame-exact timing."""
import hashlib, json, math, urllib.request, shutil, os, subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
BASE='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/'
MODELS={'kokoro-v1.0.onnx':'beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a','voices-v1.0.bin':'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d'}
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fetch(name, expected):
    p=Path('.models')/name;p.parent.mkdir(exist_ok=True)
    if p.exists() and digest(p)==expected:return p
    tmp=p.with_suffix(p.suffix+'.part')
    for attempt in range(3):
        try:
            with urllib.request.urlopen(BASE+name,timeout=180) as src,tmp.open('wb') as dst:shutil.copyfileobj(src,dst)
            if digest(tmp)!=expected:raise ValueError('Model checksum mismatch: '+name)
            tmp.replace(p);return p
        except (OSError,ValueError):
            tmp.unlink(missing_ok=True)
            if attempt==2:raise

def main():
    import onnxruntime as ort
    from kokoro_onnx import Kokoro
    story=json.loads(Path('story/episode04.json').read_text());fps=story['fps']
    paths=[fetch(n,h) for n,h in MODELS.items()];opts=ort.SessionOptions();opts.intra_op_num_threads=3;opts.inter_op_num_threads=1
    ort.set_seed(404);opts.use_deterministic_compute=True
    engine=Kokoro.from_session(ort.InferenceSession(str(paths[0]),sess_options=opts,providers=['CPUExecutionProvider']),str(paths[1]))
    out=Path('prepared');out.mkdir(exist_ok=True);(out/'lines').mkdir(exist_ok=True)
    for scene in story['scenes']:
        pos=48
        for i,shot in enumerate(scene['shots']):
            key=f"s{scene['id']:02d}_{i+1:02d}";file=out/'lines'/f'{key}.wav'
            samples,rate=engine.create(shot['text'],voice=story['voice'],speed=story['cast'][shot['speaker']]['speed'],lang='en-us')
            if len(samples)<rate*.3 or not np.isfinite(samples).all() or np.max(np.abs(samples))<.01:raise ValueError(key+' invalid speech')
            raw=file.with_suffix('.raw.wav');sf.write(raw,samples,rate,subtype='PCM_16')
            filters='highpass=f=70,acompressor=threshold=0.12:ratio=2:attack=10:release=100'
            if shot['speaker']=='E':filters+=',lowpass=f=2900,aecho=0.8:0.65:90|170:0.17|0.08'
            if shot['speaker']=='I':filters+=',equalizer=f=180:t=q:w=1:g=2'
            subprocess.run(['ffmpeg','-v','error','-y','-i',str(raw),'-af',filters+',alimiter=limit=0.87:level=0:latency=1','-ar','24000','-ac','1',str(file)],check=True);raw.unlink()
            y,sr=sf.read(file,dtype='float32');length=math.ceil(len(y)*fps/sr);energy=[]
            for j in range(length):
                block=y[j*1000:(j+1)*1000];energy.append(round(float(np.sqrt(np.mean(block*block))) if len(block) else 0,5))
            shot.update(id=key,wav=str(file),start=pos,end=pos+length,energy=energy)
            pos+=length+18
        scene['frames']=math.ceil((pos+48)/fps)*fps
        print(scene['title'],scene['frames']/fps,'seconds',flush=True)
    (out/'timing.json').write_text(json.dumps(story,indent=2)+'\n')
if __name__=='__main__':main()
