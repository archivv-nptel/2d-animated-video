"""Prepare GitHub Actions job outputs and render the assigned scene group."""
import argparse
import json
import os
from pathlib import Path

import batch

def set_output(name, value):
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf8") as out:
        print(f"{name}={value}", file=out)

def check_performance():
    import voice
    clean = voice.shipped_recordings_match()
    if clean:
        for line in json.loads(Path("audio/timing.json").read_text())["lines"]:
            if line["speaker"] == "N":
                continue
            try:
                cues = json.loads(Path(line["lip_sync"]).read_text())["mouthCues"]
                duration = line["sample_count"] / line["sample_rate"]
                clean = bool(cues) and abs(cues[-1]["end"] - duration) < .025 and any(c["value"] != "X" for c in cues)
            except (OSError, ValueError, KeyError, TypeError, IndexError):
                clean = False
            if not clean:
                break
    set_output("ready", str(clean).lower())

def plan():
    # Longest scene first keeps the four hosted runners close in total frame count.
    groups = [{"group": i+1, "scenes": [], "frames": 0} for i in range(min(4,len(batch.scenes)))]
    for sc in sorted(batch.scenes, key=lambda s: s["out_frame"]-s["in_frame"], reverse=True):
        group = min(groups, key=lambda g: g["frames"])
        group["scenes"].append(sc["id"])
        group["frames"] += sc["out_frame"]-sc["in_frame"]
    set_output("matrix", json.dumps({"include":groups},separators=(",",":")))
    set_output("edition", batch.fingerprint())

def render():
    ids = json.loads(os.environ["SCENE_IDS"])
    scene_map = {s["id"]:s for s in batch.scenes}
    if not isinstance(ids,list) or not ids or any(type(i) is not int or i not in scene_map for i in ids):
        raise ValueError("Invalid scene group")
    edition = batch.fingerprint()
    if edition != os.environ["PICTURE_EDITION"]:
        raise ValueError("Prepared picture inputs differ from the render job")
    for scene_id in ids:
        try:
            print(batch.one(scene_map[scene_id],edition),flush=True)
        except Exception:
            log = batch.WORK / "logs" / f"render-s{scene_id:02d}.log"
            if log.exists():
                print("\n".join(log.read_text(errors="replace").splitlines()[-40:]),flush=True)
            raise

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task",choices=("check-performance","plan","render"))
    task=parser.parse_args().task
    {"check-performance":check_performance,"plan":plan,"render":render}[task]()
