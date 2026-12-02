"""Record the cast, schedule lines on frame boundaries and extract mouth cues."""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import math
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
TOOLS = Path(os.environ.get("MIDNIGHT_TOOLS", ".tools")).resolve()
EP = json.loads(Path("script/episodes_01_en.json").read_text())
FPS = EP["fps"]
AUDIO = Path("audio")
DRY = TOOLS / "dry"
LIPS = Path("lip_sync")
RHUBARB = TOOLS / "tools/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb"
for directory in (DRY, AUDIO / "lines", AUDIO / "transcripts", LIPS):
    directory.mkdir(parents=True, exist_ok=True)

def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")

def recording_input():
    specification = [EP["cast"], [[s["in_frame"], s["out_frame"],
        [[v["id"], v["stage"], v["speaker"], v["dialogue"]] for v in s["shots"]]] for s in EP["scenes"]]]
    return hashlib.sha256(json.dumps(specification,sort_keys=True).encode()).hexdigest()

def recording_index():
    files = [AUDIO/"timing.json"]
    for scene in EP["scenes"]:
        for shot in scene["shots"]:
            key = shot["id"]
            files.extend([AUDIO/"lines"/(key+".wav"), AUDIO/"transcripts"/(key+".txt")])
    return {"performance":recording_input(), "files":{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}

def shipped_recordings_match():
    index=AUDIO/"recording-index.json"
    if not index.exists():return False
    try:return json.loads(index.read_text())==recording_index()
    except (ValueError,OSError):return False

def synthesize():
    import onnxruntime as ort
    from kokoro_onnx import Kokoro

    ort.set_seed(1977)
    opts = ort.SessionOptions()
    opts.use_deterministic_compute = True
    opts.intra_op_num_threads = int(os.getenv("VOICE_THREADS", "3"))
    opts.inter_op_num_threads = 1
    model = str(TOOLS / "models/kokoro-v1.0.onnx")
    session = ort.InferenceSession(model, sess_options=opts, providers=["CPUExecutionProvider"])
    engine = Kokoro.from_session(session, str(TOOLS / "models/voices-v1.0.bin"))
    for scene in EP["scenes"]:
        for shot in scene["shots"]:
            role = EP["cast"][shot["speaker"]]
            key = shot["id"]
            text = shot["dialogue"]
            speed = 0.99 if shot["speaker"] == "G" and scene["id"] == 2 else role["speed"]
            identity = hashlib.sha256(json.dumps([text, role, speed, "v1.1"]).encode()).hexdigest()
            wav, stamp = DRY / (key + ".wav"), DRY / (key + ".sha256")
            if not (wav.exists() and stamp.exists() and stamp.read_text() == identity):
                samples, rate = engine.create(text, voice=role["voice"], speed=speed, lang=role["lang"])
                if len(samples) < rate / 3 or not np.isfinite(samples).all() or max(abs(samples)) < 0.01:
                    raise ValueError("Invalid speech " + key)
                sf.write(wav, samples, rate, subtype="PCM_16")
                stamp.write_text(identity)
            (AUDIO / "transcripts" / (key + ".txt")).write_text(text + "\n")
        print("Recorded scene", scene["id"], flush=True)

def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *map(str,args)], check=True)

def prepare_scene(scene):
    shots = scene["shots"]
    duration = (scene["out_frame"] - scene["in_frame"]) / FPS
    ends = [sf.info(DRY / (v["id"] + ".wav")).duration for v in shots]
    lead = {1: 2.2, 5: 1.1, 8: 1.0, 11: 1.0}.get(scene["id"], 0.6)
    tail = 3.0 if scene["id"] == 12 else 0.7
    room = duration - lead - tail - 0.29 * max(1, len(ends)-1) - len(ends) / FPS
    tempo = max(1.0, sum(ends) / room)
    if tempo > 1.16:
        raise ValueError(f"Scene {scene['id']} needs a dialogue edit, tempo {tempo:.3f}")
    recorded = []
    for shot in shots:
        key = shot["id"]
        filters = [f"atempo={tempo:.7f}"] if tempo > 1.00001 else []
        filters += ["highpass=f=64", "acompressor=threshold=0.11:ratio=2.0:attack=12:release=120"]
        phone = (scene["id"] == 2 and shot["speaker"] == "G") or (scene["id"] == 10 and shot["speaker"] == "R")
        ghost = shot["speaker"] == "G" and scene["id"] > 2
        if phone:
            filters += ["highpass=f=300", "lowpass=f=3400", "volume=1.33"]
        if ghost:
            filters += ["asetrate=23040", "aresample=24000", "atempo=1.0416667", "aecho=0.86:0.78:64|109:0.18|0.09","volume=1.22"]
        filters += ["alimiter=limit=0.90:level=false:latency=1"]
        wav = AUDIO / "lines" / (key + ".wav")
        source = DRY / (key + ".wav")
        ffmpeg("-i",source,"-af",",".join(filters),"-ac","1","-ar","24000","-c:a","pcm_s16le",wav)
        recorded.append(sf.info(wav).frames)
    # Integer frame allocation prevents drift even when every line has a fractional ending.
    lengths = [math.ceil(n * FPS / 24000) for n in recorded]
    head_frames, tail_frames = round(lead*FPS), round(tail*FPS)
    spare = scene["out_frame"]-scene["in_frame"]-sum(lengths)-head_frames-tail_frames
    if spare < 0: raise ValueError("Speech exceeds scene")
    weights = [1.7 if s["stage"] in ("watchreveal","toy","silhouette","countershock","unload","real","letter") else 1.0 for s in shots[:-1]]
    weight_sum = sum(weights) or 1
    pos, accum, previous = scene["in_frame"]+head_frames, 0.0, 0
    out = []
    for i, (shot, count, length) in enumerate(zip(shots, recorded, lengths)):
        key = shot["id"]
        out.append(dict(id=key,scene=scene["id"],speaker=shot["speaker"],start_frame=pos,
                        end_frame=pos+length,sample_count=count,sample_rate=24000,
                        wav=f"audio/lines/{key}.wav",transcript=f"audio/transcripts/{key}.txt",
                        lip_sync=f"lip_sync/{key}.json" if shot["speaker"]!="N" else None))
        pos += length
        if i < len(weights):
            accum += weights[i]
            total = round(spare*accum/weight_sum)
            pos += total-previous
            previous = total
    print("Timed scene",scene["id"],"speech",round(sum(recorded)/24000,1),"s /",duration,"s",flush=True)
    return out

def recognize(line):
    if not line["lip_sync"]: return
    dest = Path(line["lip_sync"])
    tmp = dest.with_suffix(".part")
    proc = subprocess.run([str(RHUBARB),"-q","--threads","1","-r","pocketSphinx","-f","json",
                           "--extendedShapes","GHX","-d",line["transcript"],"-o",str(tmp),line["wav"]],
                          check=True, capture_output=True)
    data = json.loads(tmp.read_text())
    cues = data["mouthCues"]
    assert cues and any(c["value"] != "X" for c in cues), line["id"]
    assert all(c["value"] in list("ABCDEFGHX") and c["end"]>c["start"] for c in cues),line["id"]
    data["metadata"]["soundFile"]=line["wav"]
    write_json(dest,data)
    tmp.unlink()

if __name__=="__main__":
    mode = sys.argv[1] if len(sys.argv)>1 else "all"
    if mode in ("all","speech") and not shipped_recordings_match():
        synthesize()
        lines=[]
        for scene in EP["scenes"]: lines.extend(prepare_scene(scene))
        write_json(AUDIO / "timing.json",dict(fps=FPS,total_frames=EP["scenes"][-1]["out_frame"],lines=lines))
        write_json(AUDIO/"recording-index.json",recording_index())
    if mode in ("all","lips"):
        lines=json.loads((AUDIO/"timing.json").read_text())["lines"]
        speaking=[l for l in lines if l["lip_sync"]]
        recognize(speaking[0])
        with concurrent.futures.ThreadPoolExecutor(max_workers=int(os.getenv("LIP_JOBS","3"))) as pool:
            for n,_ in enumerate(pool.map(recognize,speaking[1:]),2):
                if n%10==0:print("Recognized",n,"/",len(speaking),flush=True)
        print("Verified character cues",len(speaking),flush=True)
