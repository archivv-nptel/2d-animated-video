/** Stream the 24-fps native stage directly into one FFmpeg process per scene. */
import fs from 'node:fs';
import path from 'node:path';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {fileURLToPath} from 'node:url';
import {makeStage} from './stage.mjs';

process.chdir(fileURLToPath(new URL('../',import.meta.url)));
const work=path.resolve(process.env.MIDNIGHT_TOOLS||'.tools');
const dest=path.join(work,'picture');fs.mkdirSync(dest,{recursive:true});
const stage=await makeStage(),sceneNum=Number(process.argv[2]),scene=stage.scenes[sceneNum-1];
if(!scene)throw Error('Expected scene number 1 through 12');
const full=scene.out_frame-scene.in_frame,frames=Number(process.argv[3]||full);
const tag='s'+String(sceneNum).padStart(2,'0');
const next=sceneNum<stage.scenes.length&&frames===full;
const p=path.join(dest,(frames===full?tag:'benchmark-'+tag)+'.mp4'),tmp=p+'.partial.mp4';
const args=['-nostdin','-hide_banner','-loglevel','error','-y','-filter_complex_threads',process.env.FILTER_THREADS||'2',
  '-f','rawvideo','-pixel_format','rgba','-video_size','1920x1080','-framerate','24','-i','pipe:0',
  '-framerate','24','-i','assets/fx/'+([1,2,7].includes(sceneNum)?'mist':'haze')+'.png'];
if(next){
  const nextP=path.join(dest,tag+'-next.png');
  fs.writeFileSync(nextP,stage.draw(sceneNum+1,0).toBuffer('image/png'));args.push('-framerate','24','-i',nextP);
}
// The small print-camera drift is independent of the larger, per-shot camera moves.
// Smooth periodic mist is generated once, looped and scrolled as an alpha plane.
const rainy=sceneNum===2||sceneNum===7;
if(rainy)args.push('-framerate','24','-i','assets/fx/drizzle.png');
const zoom="zoompan=z='1.003+0.003*(1-cos(on/159))':x='(iw-iw/zoom)*(0.50+0.15*sin(on/181))':y='(ih-ih/zoom)*0.5':d=1:s=1920x1080:fps=24";
let graph="[0:v]format=yuv420p,"+zoom+"[camera];[1:v]format=rgba,loop=loop=-1:size=1:start=0,setpts=N/(24*TB),scroll=horizontal=0.00085,scale=1920:1080:flags=bilinear,format=yuva420p[mist];[camera][mist]overlay=shortest=1:format=yuv420[base];";
let atmospheric='base';
if(rainy){
  const input=next?3:2;
  graph+="["+input+":v]format=rgba,loop=loop=-1:size=1:start=0,setpts=N/(24*TB),scroll=horizontal=0.0008:vertical=-0.017,scale=1920:1080:flags=bilinear,format=yuva420p[rain];[base][rain]overlay=shortest=1:format=yuv420[wet];";
  atmospheric='wet';
}
if(next){
  const st=(frames-9)/24;
  graph+="[2:v]format=yuva420p,loop=loop=9:size=1:start=0,setpts=N/(24*TB),fade=t=in:st=0:d=0.333333:alpha=1,setpts=PTS+"+st.toFixed(7)+"/TB[head];["+atmospheric+"][head]overlay=eof_action=pass:enable='gte(t,"+st.toFixed(7)+")'[cut];";
}
const lightScene=[3,4,5,6,8].includes(sceneNum);
const brightness=lightScene?"'-0.009+0.002*sin(2*PI*t*4.1)'":"-0.010";
graph+=(next?'[cut]':'['+atmospheric+']')+"eq=contrast=1.045:saturation=1.05:brightness="+brightness+":eval=frame,format=yuv420p[film]";
args.push('-filter_complex',graph,'-map','[film]','-an','-frames:v',String(frames),'-c:v','libx264','-threads',process.env.ENCODE_THREADS||'3','-preset','veryfast','-tune','animation','-crf','20','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',tmp);
const proc=spawn('ffmpeg',args,{stdio:['pipe','ignore','inherit']});
let failure;proc.stdin.on('error',e=>{failure=e;});
const done=new Promise((resolve,reject)=>{proc.once('error',reject);proc.once('exit',(code,signal)=>code===0?resolve():reject(Error('FFmpeg exited '+code+' '+signal)));});
done.catch(e=>{failure=e;});
const start=Date.now();
for(let f=0;f<frames;f++){
  if(failure)throw failure;
  const data=stage.draw(sceneNum,f).data();
  await new Promise((resolve,reject)=>proc.stdin.write(data,e=>e?reject(e):resolve()));
  if((f+1)%480===0)console.log(tag,f+1,'/',frames,Math.round((f+1)*1000/(Date.now()-start))+' fps');
}
proc.stdin.end();await done;
fs.renameSync(tmp,p);console.log('Encoded',tag,frames,'frames in',((Date.now()-start)/1000).toFixed(1),'s');
