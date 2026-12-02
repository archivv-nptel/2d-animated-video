/** Headless shot blocking. The stage is 960 by 540 layout units, drawn at full delivery resolution. */
import fs from 'node:fs';
import {createCanvas,loadImage,GlobalFonts} from '@napi-rs/canvas';
import {loadCast} from './cast.mjs';

const read=p=>JSON.parse(fs.readFileSync(p));
const clamp=(a,x,b)=>Math.min(b,Math.max(a,x));
const smooth=p=>{p=clamp(0,p,1);return p*p*(3-2*p);};
const lerp=(a,b,p)=>a+(b-a)*p;
const TAU=2*Math.PI;
const words=s=>s.split(/\s+/);
export async function makeStage(width=1920,height=1080) {
  const ep=read('script/episodes_01_en.json'),timing=read('audio/timing.json'),exp=read('audio/exposures.json'),cues=read('audio/cues.json');
  const lookup=Object.fromEntries(timing.lines.map(l=>[l.id,l]));

  const canv=createCanvas(width,height),s=canv.getContext('2d'),K=width/960;
  const cast=await loadCast(s,exp),bg={},props={};
  for(const [kind,group] of [['backgrounds',bg],['props',props]]) {
    for(const n of fs.readdirSync('assets/'+kind).filter(n=>n.endsWith('.png')))group[n.slice(0,-4)]=await loadImage('assets/'+kind+'/'+n);
  }
  // Cache static tabletop wood and light falloff at output resolution.
  const table=createCanvas(width,height),tc=table.getContext('2d');tc.scale(K,K);
  let g=tc.createLinearGradient(0,0,960,540);g.addColorStop(0,'#463a37');g.addColorStop(.5,'#927352');g.addColorStop(1,'#59463a');tc.fillStyle=g;tc.fillRect(0,0,960,540);
  for(let i=0;i<12;i++){tc.beginPath();tc.moveTo(-10,i*56-95);tc.lineTo(970,i*56+18);tc.strokeStyle='#58493b';tc.lineWidth=2;tc.stroke();}
  for(let i=0;i<370;i++){let x=(i*593)%995,y=(i*283)%558;tc.beginPath();tc.moveTo(x,y);tc.bezierCurveTo(x+10,y-1,x+20,y+4,x+32+(i%6)*3,y+3);tc.strokeStyle=i%3?'#795f47':'#987856';tc.lineWidth=.65;tc.stroke();}
  const vign=createCanvas(480,270),vc=vign.getContext('2d'),vgr=vc.createRadialGradient(244,124,46,238,130,289);vgr.addColorStop(0,'rgba(7,13,24,0)');vgr.addColorStop(.63,'rgba(9,14,27,.045)');vgr.addColorStop(1,'rgba(5,10,21,.42)');vc.fillStyle=vgr;vc.fillRect(0,0,480,270);
  const scenes=ep.scenes.map(sc=>{
    const shots=sc.shots.map((sh,i)=>{
      const l=lookup[sh.id],prev=i?lookup[sc.shots[i-1].id]:null,next=i+1<sc.shots.length?lookup[sc.shots[i+1].id]:null;
      return {...sh,...l,cut:prev?Math.round((prev.end_frame+l.start_frame)/2):sc.in_frame,cutEnd:next?Math.round((l.end_frame+next.start_frame)/2):sc.out_frame,index:i};
    });return {...sc,shots};
  });
  let F=0,T=0,P=0,sub=0,elapsed=0,shot,scene;
  let cam={z:1,tx:0,ty:0};
  function world(){s.setTransform(K*cam.z,0,0,K*cam.z,K*cam.tx,K*cam.ty);s.globalAlpha=1;s.globalCompositeOperation='source-over';}
  function screen(){s.setTransform(K,0,0,K,0,0);s.globalAlpha=1;s.globalCompositeOperation='source-over';}
  function camera(z=1,cx=480,cy=270){
    z=Math.max(1,z);
    const halfw=480/z,halfh=270/z;
    cx=clamp(halfw,cx,960-halfw);cy=clamp(halfh,cy,540-halfh);
    cam={z,tx:480-cx*z,ty:270-cy*z};world();
  }
  function plate(n){world();s.drawImage(bg[n],0,0,960,540);}
  function prop(n,x,y,w,h,angle=0,opacity=1){
    if(!props[n])throw Error('Missing prop '+n);
    world();s.save();s.globalAlpha=opacity;s.translate(x,y);s.rotate(angle);s.drawImage(props[n],-w/2,-h/2,w,h);s.restore();
  }
  function ell(x,y,rx,ry,c,stroke=null,lw=1){s.beginPath();s.ellipse(x,y,rx,ry,0,0,TAU);s.fillStyle=c;s.fill();if(stroke){s.strokeStyle=stroke;s.lineWidth=lw;s.stroke();}}
  function rect(x,y,w,h,c){s.fillStyle=c;s.fillRect(x,y,w,h);}
  function path(points,c,stroke=null,lw=1){s.beginPath();for(let i=0;i<points.length;i+=2){if(i)s.lineTo(points[i],points[i+1]);else s.moveTo(points[i],points[i+1]);}s.closePath();s.fillStyle=c;s.fill();if(stroke){s.strokeStyle=stroke;s.lineWidth=lw;s.stroke();}}
  function stroke(points,c,lw=2){s.beginPath();for(let i=0;i<points.length;i+=2){if(i)s.lineTo(points[i],points[i+1]);else s.moveTo(points[i],points[i+1]);}s.strokeStyle=c;s.lineWidth=lw;s.lineCap='round';s.lineJoin='round';s.stroke();}
  function type(str,x,y,size,color,align='center',font='DejaVu Serif',weight='normal'){
    s.textAlign=align;s.textBaseline='alphabetic';s.font=weight+' '+size+'px "'+font+'"';s.fillStyle=color;s.fillText(str,x,y);
  }
  function light(x,y,r,color,strength){
    const gr=s.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,'rgba('+color+','+strength+')');gr.addColorStop(1,'rgba('+color+',0)');s.fillStyle=gr;s.fillRect(x-r,y-r,r*2,r*2);
  }
  function beam(x,y,dx,dy,spread,opacity=.32){
    world();const len=Math.hypot(dx,dy)||1,nx=-dy/len*spread,ny=dx/len*spread;
    const gr=s.createLinearGradient(x,y,x+dx,y+dy);gr.addColorStop(0,'rgba(255,227,159,'+opacity+')');gr.addColorStop(.8,'rgba(242,225,180,'+opacity*.22+')');gr.addColorStop(1,'rgba(226,225,197,0)');
    path([x,y-2,x+dx+nx,y+dy+ny,x+dx-nx,y+dy-ny,x,y+2],gr);
    light(x,y,12,'255,226,169',.35);
  }
  function actor(role,x,y,scale,dir=1,over={}){
    const own=shot.speaker===role,perf=exp.lines[shot.id],n=F-shot.start_frame;
    const mouth=own&&n>=0&&n<perf.mouth.length?perf.mouth[n]:'X';
    const stress=own&&n>=0&&n<perf.stress.length?perf.stress[n]/100:0;
    const gesture=own?shot.gesture:'still',emotion=own?shot.emotion:'calm';
    cast[role](F,{x:(cam.tx+x*cam.z)*K,y:(cam.ty+y*cam.z)*K,z:scale*K*cam.z},{direction:dir,mouth,stress,gesture,emotion,...over});
    world();
  }
  function shadow(x,y,rx,ry){world();ell(x,y,rx,ry,'rgba(14,21,30,.27)');}
  function lamp(x,y,scale=1){
    world();const flicker=.84+.10*Math.sin(T*8.1)+.04*Math.sin(T*17.4);
    light(x,y,77*scale,'255,182,79',.28*flicker);light(x,y+29*scale,124*scale,'255,188,82',.085*flicker);
    beam(x,y,0,150*scale,76*scale,.14*flicker);
  }
  function tablebase(){world();s.drawImage(table,0,0,960,540);light(470,244,435,'255,191,102',.15);}
  function note(x,y,w,kind='cash',ang=0){prop(kind,x,y,w,w*.445,ang);}

  function ship(x,y,sc,alpha){
    world();s.save();s.translate(x,y);s.scale(sc,sc);s.globalAlpha=alpha;
    path([-136,0,143,0,101,37,-91,40],'#587d83','#b3ccbb',2.2);
    for(let i=0;i<5;i++)stroke([-105+i*43,8,-86+i*43,27],'#a7b8ab',1);
    for(const [dx,h] of [[-70,115],[5,150],[77,88]]){
      stroke([dx,0,dx,-h],'#bdcec1',3);
      path([dx,-h,dx-48,-26,dx-10,-38,dx,-24],'#abc3b9','#5d8081',1.4);
      stroke([dx,-h+5,dx+56,0],'#7fa09e',1);
    }
    for(let i=0;i<4;i++)ell(-70+i*45,-7,3,4,'#d8d4a2');
    s.restore();world();
  }
  function lens(cx,cy,r){
    world();ell(cx,cy+5,r+12,r+9,'#29353b','#171f2a',3);
    ell(cx,cy,r,r,'#9f865e','#d1ba83',3);
    ell(cx,cy,r*.83,r*.83,'#7d9c9d','#4b5e64',3);
    for(let i=0;i<7;i++)ell(cx,cy,r*(.12+i*.10),r*(.12+i*.10),'rgba(210,226,196,.03)','#bdd0bd',1.5);
    light(cx,cy,r*1.8,'255,209,127',.23);
  }
  function title(){
    screen();s.save();s.globalAlpha=clamp(0,Math.min(elapsed/.6,(7-elapsed)/.8),1);
    const g=s.createLinearGradient(0,0,520,0);g.addColorStop(0,'rgba(10,18,32,.87)');g.addColorStop(1,'rgba(10,18,32,0)');
    s.fillStyle=g;s.fillRect(0,110,560,280);
    type('EPISODE 04',57,189,19,'#dfbd83','left','DejaVu Sans','bold');
    type('The Lighthouse',54,251,45,'#f3e1bb','left');type('That Remembered',54,306,43,'#f3e1bb','left');
    s.restore();
  }
  function draw(sc,local){
    scene=scenes[sc-1];F=scene.in_frame+local;T=F/24;
    shot=scene.shots.find(q=>F>=q.cut&&F<q.cutEnd)||scene.shots.at(-1);
    elapsed=(F-shot.cut)/24;P=clamp(0,(F-shot.cut)/Math.max(1,shot.cutEnd-shot.cut-1),1.0);
    const who=shot.speaker,loc=scene.location,wide=shot.camera==='wide'||shot.camera==='medium two-shot';
    const isExterior=['harbor','causeway','sea','dawn'].includes(loc);
    const focus=who==='J'?340:who==='W'?620:who==='G'?710:480;
    camera(wide?1.015+.035*P:1.33+.10*smooth(P),wide?480:focus,wide?270:205);plate(loc);
    if(isExterior){
      for(let i=0;i<26;i++){
        const x=(i*107+T*(11+(i%3)*3))%990-20,y=292+(i*31)%119;
        stroke([x,y,x+22+(i%4)*12,y+1],'rgba(139,175,181,.19)',.8);
      }
      const [lx,ly]=loc==='causeway'?[671,116]:loc==='sea'?[145,119]:[782,107];
      if(loc!=='dawn'){beam(lx,ly,Math.sin(T*.46)*800,60,72,.21);light(lx,ly,55,'255,212,140',.35);}
    }
    if(loc==='sea'){ship(320+310*smooth(P),342,.87,.55+.32*Math.sin(Math.PI*P));}
    if(loc==='radio'){light(722,224,96,'151,207,173',.16+.05*Math.sin(T*12));}
    if(loc==='lantern'){lens(490,240,68);beam(490,240,Math.sin(T*.8)*650,40,100,.32);}
    if(loc==='entry'&&shot.index===3){camera(1.62+.15*P,731,258);plate(loc);light(732,267,77,'255,205,119',.30);}
    const establishing=who==='N'&&shot.index===0&&P<.45;
    if(!establishing){
      const y=loc==='sea'?515:loc==='causeway'?500:490;
      const walk=loc==='causeway'&&who==='N';
      const jx=loc==='sea'?240:loc==='lantern'?282:345,wx=loc==='sea'?710:loc==='lantern'?690:619;
      shadow(jx,y,39,7);shadow(wx,y,42,7);
      actor('J',jx+(walk?14*Math.sin(T*.7):0),y,.94,1,{pose:walk?'walk':'stand',gesture:walk?'walk':who==='J'?shot.gesture:isExterior?'torch':'still',emotion:who==='J'?shot.emotion:'worried'});
      actor('W',wx+(walk?14*Math.sin(T*.7+.5):0),y,1.02,-1,{pose:walk?'walk':'stand',gesture:walk?'walk':who==='W'?shot.gesture:'still',emotion:who==='W'?shot.emotion:'worried'});
      if(isExterior&&loc!=='dawn'){light(jx+63,y-225,113,'255,188,99',.17);beam(jx+80,y-225,195,-12,32,.18);}
      if(who==='G'&&loc==='sea'){actor('G',495,460,.85,-1,{gesture:'open',emotion:'calm'});light(500,290,150,'129,205,188',.16);}
    }
    if(who==='G'&&loc!=='sea'){const cx=loc==='radio'?721:480,cy=loc==='radio'?224:152;
      world();for(let i=0;i<4;i++){const r=12+i*13+(T*12)%13;ell(cx,cy,r,r*.64,'rgba(0,0,0,0)','rgba(154,207,197,.32)',1.1);}
    }
    screen();s.drawImage(vign,0,0,960,540);
    if(sc===1&&shot.index===0)title();
    if(sc===scenes.length){const remain=(scene.out_frame-F)/24;if(remain<4.5){screen();rect(0,0,960,540,'rgba(9,15,25,'+smooth((4.5-remain)/2)+')');if(remain<3.4){s.globalAlpha=smooth((3.4-remain)/.65)*smooth(remain/.70);type('The End',480,281,39,'#ddc9a5');s.globalAlpha=1;}}}
    return canv;
  }
  return {draw,scenes,canvas:canv};
}
