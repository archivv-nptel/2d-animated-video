"""Original scored ambience, stereo Foley and dialogue-led FFmpeg mix."""
import json
import math
import os
import sys
from pathlib import Path
import subprocess
import zlib

import numpy as np
from scipy import signal
import soundfile as sf

ROOT=Path(__file__).resolve().parents[1];os.chdir(ROOT)
WORK=Path(os.getenv("MIDNIGHT_TOOLS",".tools")).resolve()
OUT=WORK/"mix";OUT.mkdir(parents=True,exist_ok=True)
SFX=Path("assets/sfx");SFX.mkdir(parents=True,exist_ok=True)
SR=48000;FPS=24
ep=json.loads(Path("script/episodes_01_en.json").read_text())
timing=json.loads(Path("audio/timing.json").read_text())["lines"]
byid={i["id"]:i for i in timing}
tau=2*np.pi

def noise(rng,t,band):
    lo,hi=band
    sos=signal.butter(2,[lo,hi],btype="bandpass",fs=SR,output="sos")
    y=signal.sosfilt(sos,rng.standard_normal(len(t)).astype(np.float32))
    return y.astype(np.float32)/max(.05,np.std(y))
def tone(t,hz):return np.sin(tau*hz*t)
def build_effect(tag,d):
    rng=np.random.default_rng(zlib.crc32(tag.encode()));t=np.arange(round(SR*d))/SR
    n=lambda lo,hi:noise(rng,t,(lo,hi))
    decay=lambda k:np.exp(-k*t)
    if tag=="landline":
        pulse=(np.sin(tau*19*t)>-.35)*.55+.45
        y=(tone(t,720)+.5*tone(t,1213)+.32*tone(t,1630))*pulse*((t%.94)<.47)*.39
    elif tag=="ringtone":y=sum(.18*tone(t,f)*np.maximum(0,1-abs((t%1.35)-i*.18)/.14)**2 for i,f in enumerate([740,990,1110,880]))
    elif tag=="vibrate":y=.45*(tone(t,112)+.29*tone(t,227))*(.2+.8*(np.sin(tau*3.7*t)>0))*np.exp(-.5*t)
    elif tag in ("pickup","hangup","match","coin"):
        y=.7*n(450,5400)*decay(41)+(.42*tone(t,2187)*decay(9)+.17*tone(t,3328)*decay(14) if tag in ("coin","match") else .44*tone(t,245)*decay(24))
    elif tag in ("thud","tin","tailgate","foot"):
        y=(tone(t,52+28*decay(9))*.65*decay(11)+n(110,950)*.27*decay(13)+n(1500,4700)*.25*decay(44))
        if tag in ("tin","tailgate"):y+=.37*tone(t,181 if tag=="tailgate" else 725)*decay(6)+.22*n(780,3900)*decay(8)
        if tag=="foot":y+=.18*n(1600,4400)*decay(17)
    elif tag=="bell":y=(tone(t,1354)*.43+tone(t,2460)*.22+tone(t,3671)*.08)*decay(3)
    elif tag in ("shutter","gate","chain"):
        y=n(220,2490)*(.17+.10*tone(t,18))*(.5+.5*np.sin(np.pi*t/d))+.18*np.sin(tau*(340*t+70*t*t)+np.sin(tau*17*t))*np.sin(np.pi*t/d)
    elif tag=="ignite":y=(.32*tone(t,49+8*t)+.12*n(120,1150))*(.28+.72*(np.sin(tau*9*t)>.2))+.22*tone(t,37)
    elif tag in ("gravel","paper","tear"):
        lo,hi=(700,7300) if tag!="gravel" else (180,3100)
        y=n(lo,hi)*(.08+.32*(.5+.5*tone(t,12+2*t))**4)*np.sin(np.pi*t/d)**.6
    elif tag=="screech":y=(.27*np.sin(tau*(820*t+190*t*t)+3*np.sin(tau*61*t))+.18*n(1600,6500))*np.sin(np.pi*t/d)
    elif tag in ("sting","riser"):
        y=(.37*tone(t,50)+.21*tone(t,53.1)+.15*tone(t,152.3)+.18*n(270,3200)*decay(2.3))*np.exp(-1.2*t)
        if tag=="riser":y=(.26*np.sin(tau*(78*t+21*t*t))+.15*n(270,2900))*(t/d)**2
    else:raise KeyError(tag)
    env=np.minimum(1,t/.008)*np.minimum(1,(d-t)/.04)
    y=(y*env).astype(np.float32)
    return y*.70/max(.72,np.max(abs(y)))
DURS=dict(landline=2.0,ringtone=2.4,vibrate=.9,pickup=.22,hangup=.29,match=.35,coin=.65,thud=.64,tin=.79,tailgate=.83,foot=.38,bell=1.3,shutter=1.1,gate=1.7,chain=1.5,ignite=1.7,gravel=1.15,paper=1.4,tear=.75,screech=1.15,sting=2.8,riser=2.0)
samples={k:build_effect(k,d) for k,d in DURS.items()}
for k,v in samples.items():sf.write(SFX/(k+".wav"),v,SR,subtype="PCM_16")
cues=[]
def marker(key,tag,offset=0,gain=.42,pan=0):
    t=byid[key]["start_frame"]/FPS+offset
    cues.append(dict(frame=round(t*FPS),effect=tag,gain=gain,pan=pan))
def add(key,*events):
    for x in events:marker(key,*x)
if ep.get("episode") == 3:
    for key, events in {
        "s01_04": [("thud", .1, .30, 0), ("thud", .5, .28, 0), ("thud", .9, .26, 0)],
        "s02_02": [("pickup", -.2, .38, -.2)], "s02_03": [("riser", -.4, .30, 0)],
        "s03_01": [("bell", -.3, .36, .5)], "s04_05": [("sting", .1, .28, 0)],
        "s05_01": [("ignite", -.3, .25, -.4)], "s05_03": [("riser", -.4, .37, 0)],
        "s06_01": [("gravel", -.3, .38, -.5)], "s06_04": [("gate", .3, .48, .4)],
        "s07_03": [("paper", .3, .32, 0)], "s08_01": [("foot", .2, .26, .4), ("foot", .7, .26, .3)],
        "s09_02": [("gate", .4, .38, .3)], "s09_03": [("coin", 2.0, .16, 0)],
        "s09_04": [("chain", 1.0, .30, .3)], "s10_03": [("bell", .7, .25, 0)],
        "s11_01": [("paper", .4, .34, 0)], "s12_05": [("bell", 1.3, .24, 0)],
    }.items():
        add(key, *events)
else:
    add("s02_01",("landline",-.55,.48,-.26),("landline",2.4,.30,-.26))
    add("s02_02",("pickup",-.42,.51,-.2))
    add("s03_01",("hangup",-.45,.55,.14))
    add("s03_02",("vibrate",-.3,.47,.37),("ringtone",.2,.46,.37))
    add("s04_01",("ignite",-.55,.5,-.6),("gravel",1.4,.45,-.28))
    add("s04_03",("tailgate",-.4,.34,.12))
    add("s04_07",("ignite",.4,.36,.26),("gravel",2.4,.35,.51))
    add("s05_01",("shutter",-.45,.37,-.2),("bell",1.6,.42,.58),("chain",2.1,.29,.52))
    add("s05_04",("coin",.1,.50,-.1),("coin",.34,.38,-.05),("match",1.3,.22,-.1))
    add("s05_13",("riser",-.65,.47,.05))
    add("s05_14",("sting",-.44,.55),("match",.21,.27,-.20))
    add("s07_06",("sting",-.3,.38))
    add("s08_02",("foot",-.2,.34,-.34),("foot",.45,.27,-.28))
    add("s08_03",("foot",.05,.31,-.2),("foot",.81,.27,-.14),("foot",1.62,.30,-.09))
    add("s08_05",("riser",-.65,.48,.3))
    add("s08_06",("sting",-.3,.37,.30))
    add("s08_08",("gate",.2,.53,.44))
    add("s09_01",("gravel",-.25,.46,-.37))
    start=byid["s09_02"]["start_frame"]+8;stop=byid["s09_04"]["start_frame"]-13
    for i in range(15):
        frame=round(start+(stop-start)*i/14)
        cues.append(dict(frame=frame,effect="tin" if i in (12,13) else "thud",gain=.28+(i%3)*.055,pan=.12+.02*(i%5),cargo=i))
    add("s09_04",("paper",-.25,.37,.12))
    add("s09_06",("tailgate",-.30,.64,-.25),("ignite",.3,.43,-.35),("gravel",2.3,.50,-.44))
    add("s10_01",("vibrate",-.35,.52,.1),("ringtone",.30,.34,.1))
    add("s11_01",("screech",.15,.53,-.54),("gravel",1.0,.4,-.4),("foot",2.9,.43),("foot",3.28,.4))
    add("s11_02",("thud",-.3,.36,.12),("paper",.1,.28,.12))
    add("s11_06",("sting",-.34,.68,.02))
    add("s11_08",("paper",.4,.4,.08))
    add("s11_09",("tear",-.5,.61,-.04),("sting",-.14,.62,.0),("paper",.4,.44,-.05))
    add("s11_10",("paper",-.1,.32,.15))
    add("s12_03",("paper",.04,.33,.07))
Path("audio/cues.json").write_text(json.dumps(sorted(cues,key=lambda v:v["frame"]),indent=1)+"\n")

def scene_audio(scene):
    sid=scene["id"];base=scene["in_frame"];secs=(scene["out_frame"]-base)//FPS; n=secs*SR
    dest=OUT/f"s{sid:02d}.flac"
    temp=OUT/f"stems-{sid:02d}";temp.mkdir(exist_ok=True)
    rng=np.random.default_rng(707+sid)
    speech=np.zeros(n,dtype=np.float32);fx=np.zeros((n,2),dtype=np.float32)
    for line in timing:
        if line["scene"]!=sid:continue
        y,rate=sf.read(line["wav"],dtype="float32")
        y=signal.resample_poly(y,SR//rate,1).astype(np.float32)
        start=(line["start_frame"]-base)*SR//FPS
        rms=max(.035,float(np.sqrt(np.mean(y*y))))
        y*=min(2.6,.13/rms)
        speech[start:start+len(y)]=np.clip(y,-.76,.76)
        if sid==2 and line["speaker"]=="G":
            hiss=noise(rng,np.empty(len(y)),(500,4200))*.004
            fx[start:start+len(y),0]+=hiss;fx[start:start+len(y),1]+=hiss*.75
    for e in cues:
        f=e["frame"]-base
        if not 0<=f<secs*FPS:continue
        start=f*SR//FPS
        y=samples[e["effect"]][:n-start]*e["gain"]
        theta=(e["pan"]+1)*np.pi/4
        fx[start:start+len(y),0]+=y*np.cos(theta);fx[start:start+len(y),1]+=y*np.sin(theta)
    sf.write(temp/"speech.wav",speech,SR,subtype="PCM_16")
    sf.write(temp/"foley.wav",np.clip(fx,-.85,.85),SR,subtype="PCM_16")
    del fx,speech
    with sf.SoundFile(temp/"bed.wav","w",samplerate=SR,channels=2,subtype="PCM_16") as file:
        for second in range(0,secs,4):
            block=min(4,secs-second);t=np.arange(block*SR)/SR+second;gt=t+base/FPS
            forest=sid in (1,4,5,6,7,8,9,10)
            wind=noise(rng,t,(65,510))*(.008+.003*np.sin(tau*.1*gt))
            # Slowly changing minor dyads, with a major third under the letter.
            root=55.0 if sid not in (8,9,11,12) else (48.999 if sid!=12 else 65.4064)
            chord=(tone(gt,root)*.025+tone(gt,root*1.5+.09)*.014+tone(gt,root*(1.25 if sid==12 else 1.1892))*.012+tone(gt,root*.5)*.020)
            chord*=.75+.25*np.sin(tau*.031*gt)
            hum=tone(gt,100)*(.004 if sid in (1,2,3,5,7,11,12) else .0004)
            insects=(np.maximum(0,tone(gt,1.31))**5)*(.5+.5*tone(gt,32))*(tone(gt,3860)+.42*tone(gt,4155))*(.009 if forest else .002)
            engine=np.zeros(len(t))
            if sid in (4,6,8,9,10,11):
                level={4:.016,6:.043,8:.011,9:.012,10:.026,11:.006}[sid]
                phase=tau*(37*gt+.35*np.sin(tau*.18*gt))
                engine=level*(np.sin(phase)+.38*np.sin(phase*2.01)+.23*np.sin(phase*3.0))
            left=chord+wind+insects+hum+engine
            right=chord*.93+wind*.4+noise(rng,t,(70,610))*.005+insects*.60+hum+engine*.87
            fade=np.clip(t/.16,0,1)*np.clip((secs-t)/(.85 if sid==12 else .12),0,1)
            file.write(np.column_stack([left*fade,right*fade]))
    graph="[0:a]pan=stereo|c0=c0|c1=c0,asplit=2[voice][key];[1:a][key]sidechaincompress=threshold=0.033:ratio=4:attack=14:release=330[bed];[voice][bed][2:a]amix=inputs=3:normalize=0,alimiter=limit=0.89:level=0:latency=1[out]"
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",str(temp/"speech.wav"),"-i",str(temp/"bed.wav"),"-i",str(temp/"foley.wav"),"-filter_complex",graph,"-map","[out]","-ar","48000","-c:a","flac",str(dest)],check=True)
    for f in temp.iterdir():f.unlink()
    temp.rmdir()
    print("Mixed",sid,secs,flush=True)
if __name__=="__main__" and (len(sys.argv)==1 or sys.argv[1]=="mix"):
    for scene in ep["scenes"]:scene_audio(scene)
