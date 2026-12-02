"""Mux individual scenes and join picture and lossless sound without AAC splice gaps."""
import json
import fcntl
import os
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1];os.chdir(ROOT)
CACHE=Path(os.environ.get("MIDNIGHT_TOOLS",".tools")).resolve()
OUT=ROOT/"output";SCENES=OUT/"scenes";SCENES.mkdir(parents=True,exist_ok=True)
ep=json.loads(Path("script/episodes_01_en.json").read_text())
def run(*args):
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*map(str,args)],check=True)
def listing(file,paths):
    def quote(path):return "'"+str(path).replace("'","'\\''")+"'"
    file.write_text("ffconcat version 1.0\n"+"".join("file "+quote(p)+"\n" for p in paths))
def finalize():
    video=[];audio=[];meta=[";FFMETADATA1","title="+ep["title"],"comment=English animated short film"]
    for s in ep["scenes"]:
        tag=f"s{s['id']:02d}";pic=CACHE/"picture"/(tag+".mp4");snd=CACHE/"mix"/(tag+".flac")
        frames=s["out_frame"]-s["in_frame"]
        result=subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=nb_frames","-of","csv=p=0",str(pic)],text=True)
        if int(result.strip())!=frames:raise RuntimeError("Frame count mismatch for "+tag)
        video.append(pic);audio.append(snd)
        target=SCENES/(tag+".mp4");tmp=SCENES/(tag+".partial.mp4")
        run("-i",pic,"-i",snd,"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","160k","-ar","48000","-metadata","title="+s["title"],"-metadata:s:a:0","language=eng","-movflags","+faststart",tmp)
        tmp.replace(target)
        meta.extend(["[CHAPTER]","TIMEBASE=1/24","START="+str(s["in_frame"]),"END="+str(s["out_frame"]),"title="+s["title"]])
    vlist,alist,chapters=(CACHE/n for n in ("picture.ffconcat","sound.ffconcat","chapters.ffmeta"))
    listing(vlist,video);listing(alist,audio);chapters.write_text("\n".join(meta)+"\n")
    dest=OUT/"episode_04_the_lighthouse_1080p.mp4";tmp=OUT/"episode_04_the_lighthouse_1080p.partial.mp4"
    run("-f","concat","-safe","0","-i",vlist,"-f","concat","-safe","0","-i",alist,"-f","ffmetadata","-i",chapters,
        "-map","0:v:0","-map","1:a:0","-map_metadata","2","-map_chapters","2","-c:v","copy","-video_track_timescale","24000",
        "-c:a","aac","-b:a","192k","-ar","48000","-metadata:s:a:0","language=eng","-movflags","+faststart",tmp)
    tmp.replace(dest);print("Wrote",dest,flush=True)
if __name__=="__main__":
    with (CACHE/"picture-commit.lock").open("a+") as lock:
        fcntl.flock(lock,fcntl.LOCK_SH)
        finalize()
