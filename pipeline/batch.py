"""Render individually restartable reels with bounded parallel workers."""
import concurrent.futures
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1];os.chdir(ROOT)
WORK=Path(os.getenv("MIDNIGHT_TOOLS",".tools")).resolve()
WORK.joinpath("logs").mkdir(exist_ok=True,parents=True)
PICTURE=WORK/"picture";PICTURE.mkdir(exist_ok=True)
scenes=json.loads(Path("script/episodes_01_en.json").read_text())["scenes"]
def fingerprint():
    digest=hashlib.sha256()
    inputs=[Path(v) for v in ("pipeline/stage.mjs","pipeline/cast.mjs","pipeline/render.mjs","package-lock.json","script/episodes_01_en.json","audio/timing.json","audio/exposures.json","audio/cues.json")]
    inputs+=sorted(p for p in Path("assets").rglob("*") if p.suffix in (".png",".obone",".ttf"))
    for p in inputs:digest.update(str(p).encode()+b"\0"+hashlib.sha256(p.read_bytes()).digest())
    return digest.hexdigest()
def one(sc,edition):
    name=f"s{sc['id']:02d}";frames=sc["out_frame"]-sc["in_frame"]
    target=PICTURE/(name+".mp4");stamp=PICTURE/(name+".source")
    with (PICTURE/(name+".lock")).open("w") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if target.exists() and stamp.exists() and stamp.read_text()==edition:
            cmd=["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=nb_frames","-of","csv=p=0",str(target)]
            probe = subprocess.run(cmd, capture_output=True, text=True)
            if probe.returncode == 0 and probe.stdout.strip() == str(frames):
                return "Cached "+name
        with open(WORK/"logs"/("render-"+name+".log"),"w") as log:
            subprocess.run(["node","pipeline/render.mjs",str(sc["id"])],stdout=log,stderr=subprocess.STDOUT,check=True)
        stamp.write_text(edition)
    return "Rendered "+name
if __name__=="__main__":
    ordered=sorted(scenes,key=lambda s:s["in_frame"]-s["out_frame"]);edition=fingerprint()
    with concurrent.futures.ThreadPoolExecutor(max_workers=int(os.getenv("RENDER_JOBS","3"))) as pool:
        tasks=[pool.submit(one,s,edition) for s in ordered]
        for task in concurrent.futures.as_completed(tasks):print(task.result(),flush=True)
