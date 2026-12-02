"""Build frame exposure data and two transparent FFmpeg atmosphere plates."""
import json
from pathlib import Path
import random
import numpy as np
import soundfile as sf
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
timing=json.loads((ROOT/"audio/timing.json").read_text())
frames={}
for line in timing["lines"]:
    y,rate=sf.read(ROOT/line["wav"],dtype="float32")
    size=rate//24
    padded=np.pad(y,(0,(-len(y))%size)).reshape(-1,size)
    energy=np.sqrt(np.mean(padded*padded,axis=1))
    cues=json.loads((ROOT/line["lip_sync"]).read_text())["mouthCues"] if line["lip_sync"] else []
    shape=["X"]*len(padded)
    for cue in cues:
        for f in range(max(0,int(cue["start"]*24)-1),min(len(shape),int(cue["end"]*24)+2)):
            if cue["start"]<=(f+.5)/24<cue["end"]:shape[f]=cue["value"]
    frames[line["id"]]={"mouth":"".join(shape),"stress":np.minimum(100,np.round(energy*450)).astype(int).tolist()}
blinks={}
for role in "RJWG":
    rng=random.Random(ord(role)*37);f=rng.randint(37,92);lst=[]
    while f<timing["total_frames"]:
        lst.append(f);f+=rng.randint(60,108)
    blinks[role]=lst
(ROOT/"audio/exposures.json").write_text(json.dumps(dict(lines=frames,blinks=blinks),separators=(",",":")))
dest=ROOT/"assets/fx";dest.mkdir(exist_ok=True)
w,h=512,288;y,x=np.mgrid[0:h,0:w];u=x/w;v=y/h
rng=np.random.default_rng(991)
cloud=np.zeros((h,w))
for k,amp in ((1,.48),(2,.27),(4,.13),(8,.065),(13,.035)):
    cloud+=amp*np.cos(2*np.pi*(u*k+v*.4*k)+1.9*np.sin(v*7+k*.3)+rng.uniform(-3,3))
alpha=np.clip(.34+.33*cloud,0,.88)*(.17+.80*np.exp(-((v-.68)/.24)**2))
for name,factor in (("mist",.53),("haze",.15)):
    rgba=np.empty((h,w,4),dtype=np.uint8);rgba[:,:,:3]=[141,164,179]
    rgba[:,:,3]=np.uint8(255*factor*alpha)
    Image.fromarray(rgba).save(dest/(name+".png"))

from PIL import ImageDraw
drizzle=Image.new("RGBA",(w,h),(0,0,0,0))
brush=ImageDraw.Draw(drizzle)
for i in range(100):
    xx,yy=rng.integers([0,0],[w,h]);length=int(rng.integers(3,9))
    brush.line((int(xx),int(yy),int(xx)-2,int(yy)+length),fill=(186,197,198,int(rng.integers(9,26))),width=1)
drizzle.save(dest/"drizzle.png")
