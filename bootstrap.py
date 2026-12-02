"""Fetch the verified Linux production dependencies into a private project directory."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import urllib.request
import venv
import zipfile

ROOT=Path(__file__).resolve().parent
CACHE=Path(os.environ.get("MIDNIGHT_TOOLS",ROOT/".tools")).resolve()
BASE="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
FILES=[
    (BASE+"kokoro-v1.0.onnx","models/kokoro-v1.0.onnx","beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a"),
    (BASE+"voices-v1.0.bin","models/voices-v1.0.bin","bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"),
    ("https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.14.0/Rhubarb-Lip-Sync-1.14.0-Linux.zip","downloads/rhubarb.zip","a9a9074862cff47b2d59b8bf399a678a3b0b74f9452ad6ad94cb292913dd8667"),
]
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def fetch(item):
    url,relative,sha=item
    dest=CACHE/relative;dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists() and digest(dest)==sha:return
    tmp=dest.with_suffix(dest.suffix+".partial")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url,timeout=160) as source,tmp.open("wb") as f:shutil.copyfileobj(source,f)
            if digest(tmp)!=sha:raise ValueError("Checksum mismatch for "+relative)
            tmp.replace(dest);print("Verified",relative,flush=True);return
        except (OSError,ValueError):
            tmp.unlink(missing_ok=True)
            if attempt==2:raise
def main():
    if platform.system()!="Linux" or platform.machine() not in ("x86_64","AMD64"):
        raise SystemExit("The pinned Rhubarb binary in this bootstrap is for Linux x86-64.")
    for name in ("node","npm","ffmpeg","ffprobe"):
        if not shutil.which(name):raise SystemExit("Install "+name+" before running setup.")
    CACHE.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(fetch,FILES))
    target=CACHE/"tools";target.mkdir(exist_ok=True)
    with zipfile.ZipFile(CACHE/"downloads/rhubarb.zip") as archive:archive.extractall(target)
    binfile=target/"Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb";binfile.chmod(0o755)
    subprocess.run([str(binfile),"--version"],check=True)
    py=CACHE/"venv/bin/python"
    if not py.exists():venv.EnvBuilder(with_pip=True).create(CACHE/"venv")
    subprocess.run([str(py),"-m","pip","install","-r",str(ROOT/"requirements.txt")],check=True)
    subprocess.run(["npm","ci","--no-audit","--no-fund"],cwd=ROOT,check=True)
if __name__=="__main__":main()
