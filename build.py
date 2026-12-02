"""One-command production build after bootstrap.py."""
import argparse
import fcntl
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parent;os.chdir(ROOT)
CACHE=Path(os.environ.get("MIDNIGHT_TOOLS",ROOT/".tools")).resolve()
PYTHON=CACHE/"venv/bin/python"
STEPS=("speech","lips","art","render","mix","assemble","qa")
def run(*args):
    print("Running",*args,flush=True)
    subprocess.run(list(map(str,args)),check=True)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-stage",choices=STEPS,default="speech",help="Resume at this production stage")
    parser.add_argument("--jobs",type=int,default=3,help="Simultaneous scene renders")
    opts=parser.parse_args()
    if opts.jobs<1:parser.error("--jobs must be positive")
    if not PYTHON.exists():raise SystemExit("Run python3.12 bootstrap.py to install the production dependencies.")
    os.environ["MIDNIGHT_TOOLS"]=str(CACHE);os.environ["RENDER_JOBS"]=str(opts.jobs)
    os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
    def script(filename,*args):run(PYTHON,ROOT/"pipeline"/filename,*args)
    with (CACHE/"build.lock").open("w") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        for phase in STEPS[STEPS.index(opts.from_stage):]:
            if phase=="speech":script("voice.py","speech")
            elif phase=="lips":script("voice.py","lips")
            elif phase=="art":
                script("rigs.py");script("scenery.py");run("node","pipeline/raster.mjs")
                for role in "RJWG":run("node_modules/.bin/openbone","validate",f"assets/rigs/{role}/{role}.obone")
            elif phase=="render":
                script("sound.py","cues");script("exposure.py");script("batch.py")
            elif phase=="mix":script("sound.py","mix")
            elif phase=="assemble":script("assemble.py")
            elif phase=="qa":script("qa.py")
if __name__=="__main__":main()
