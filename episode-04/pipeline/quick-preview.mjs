import fs from 'node:fs';
import {spawn} from 'node:child_process';
import {createCanvas,loadImage} from '@napi-rs/canvas';
import {makeStage} from './stage.mjs';
const stage=await makeStage(960,540);
fs.mkdirSync('preview',{recursive:true});
const selected=[[1,1],[1,2],[2,0],[3,1],[4,2],[5,1],[6,1],[7,2],[8,1]];
const sheet=createCanvas(1440,3*300),s=sheet.getContext('2d');
s.fillStyle='#141d29';s.fillRect(0,0,1440,900);
const proc=spawn('ffmpeg',['-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','960x540','-r','24','-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','preview/episode-04-visual-preview.mp4'],{stdio:['pipe','ignore','inherit']});
let failure;proc.stdin.on('error',e=>failure=e);
const done=new Promise((resolve,reject)=>{proc.once('error',reject);proc.once('exit',code=>code===0?resolve():reject(Error('preview ffmpeg '+code)));});
done.catch(e=>failure=e);
for(const [i,[id,shotIndex]] of selected.entries()){
  const scene=stage.scenes[id-1],sh=scene.shots[shotIndex],middle=Math.floor((sh.start_frame+sh.end_frame)/2)-scene.in_frame;
  const image=stage.draw(id,middle);
  const filename='preview/'+sh.id+'.png';fs.writeFileSync(filename,image.toBuffer('image/png'));
  const x=(i%3)*480,y=Math.floor(i/3)*300;
  s.drawImage(await loadImage(filename),x+5,y+5,470,264);
  s.font='15px "DejaVu Sans"';s.fillStyle='#e8d7b1';s.fillText(scene.title+' / '+sh.speaker,x+10,y+290);
  for(let f=0;f<48;f++){if(failure)throw failure;const pixels=stage.draw(id,middle-24+f).data();await new Promise((ok,err)=>proc.stdin.write(pixels,e=>e?err(e):ok()));}
}
proc.stdin.end();await done;fs.writeFileSync('preview/contact-sheet.png',sheet.toBuffer('image/png'));
