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
  GlobalFonts.registerFromPath('assets/fonts/Kalam-Regular.ttf','Kalam');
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
  function shop(k){
    const focus=shot.camera==='reverse close'?1.98:shot.camera==='medium close'?1.38:1.1;
    camera(focus+.036*smooth(P),457+8*Math.sin(P*2),199+3*P);plate('shop-interior');
    actor('R',k==='ledger'&&scene.id===1?415:443,k==='ledger'&&scene.id===1?579:487,1.04,1,{gesture:k==='mobile'?'smartphone':k==='ledger'?'write':'receiver',emotion:shot.speaker==='R'?shot.emotion:(scene.id===10?'terrified':'worried')});
    plate('counter');prop('landline',598,393,64,34);prop('ledger',403,397,101,39);
    if(k==='ledger'){
      if(P>.60||scene.id===1&&P<.26){camera(1.02+.035*P,480,270);tablebase();world();
        s.save();s.translate(487,266);s.rotate(-.065);
        rect(-197,-125,382,256,'#763d3d');rect(-187,-119,364,241,'#decba4');rect(-183,-113,355,229,'#ecdbb3');
        for(let i=0;i<10;i++)stroke([-167,-68+i*17,157,-68+i*17],'#b5a992',.7);
        stroke([-129,-99,-129,105],'#bb8076',1);stroke([83,-95,83,105],'#b98777',1);
        type('Daily accounts',0,-84,26,'#3b3934','center','Kalam');
        for(const [i,str] of ['Mustard oil','Flour','Sugar','Spices','Balance'].entries()){type(str,-119,-53+i*31,17,'#4e4a3c','left','Kalam');type(['6 tins','10 sacks','8 bags','4 boxes','₹ 1,860'][i],149,-53+i*31,16,'#514a3e','right','Kalam');}
        stroke([-125,63,154,63],'#9c4a43',1.5);s.restore();prop('ledger',152,406,160,60,-.2);prop('landline',789,128,157,85,.16);
      }
    }
    if(k==='landline'&&P<.55){camera(1.02+.035*P,480,270);tablebase();prop('ledger',281,182,275,110,-.16);const shake=(F%19<10?Math.sin(T*58)*1.7:0);shadow(559,331,160,23);prop('landline',548+shake,265,305,168,Math.sin(T*44)*.005);}
  }
  function cloud(x,y,w,h){
    world(); // All lobes share a single outline, with a clean fill over the joins.
    for(let i=0;i<12;i++){const a=i*TAU/12,xx=x+Math.cos(a)*w*.34,yy=y+Math.sin(a)*h*.29;ell(xx,yy,w*.17,h*.23,'#e4d8bd','#5a574e',1.8);}
    ell(x,y,w*.44,h*.40,'#e4d8bd');ell(x-w*.37,y+h*.46,9,7,'#e4d8bd','#5a574e',1.4);ell(x-w*.44,y+h*.55,4,4,'#e4d8bd','#5a574e',1.2);
  }
  function thought(isRaju){
    camera(1+.03*P);plate('shop-interior');actor('R',339,535,1.15,1,{gesture:isRaju?'smartphone':'receiver',emotion:'greedy'});plate('counter');prop('landline',536,400,61,33);
    const x=661,y=176+2*Math.sin(T*1.5);cloud(x,y,342,193);
    if(isRaju){world();s.save();s.beginPath();s.ellipse(x,y,116,61,0,0,TAU);s.clip();actor('J',x,y+242,.71,-1,{face:'front',emotion:'worried'});s.restore();world();}
    else for(let i=0;i<3;i++)prop('bundle',x-48+38*i,y+8-9*i,99,42,-.13+.08*i);
  }
  function sleep(){
    camera(1.10+.10*P,423,276);plate('bedroom');
    if(shot.gesture==='sleep'){
      // For the reclined sprite the head lies at the pillow end of the cot.
      actor('J',491,336,.80,1,{gesture:'sleep',pose:'sleep'});prop('blanket',402,327,408,81,-.02);
    }else{
      actor('J',352,469,.83,1,{pose:'seat',gesture:'smartphone',emotion:shot.emotion});prop('blanket',431,342,370,70,.04);
    }
    prop('smartphone',696+(shot.gesture==='sleep'?Math.sin(T*54)*1.3:0),320,29,13,-.14);
    world();light(683,152,177,'143,172,192',.13);
  }
  function pickup(x,y,sc,mode='side',load=true,rolling=true){
    world();const rot=rolling?T*5.9:0,bob=rolling?Math.sin(T*16)*.6*sc:0;
    const Y=y+bob;shadow(x,y+53*sc,131*sc,12*sc);
    if(mode==='side'){
      if(load){
        for(let i=0;i<4;i++)prop('flour',x+(-116+i*28)*sc,Y-3*sc,40*sc,45*sc);
        prop('sugar',x-57*sc,Y-30*sc,44*sc,36*sc);prop('ghee',x-17*sc,Y-9*sc,22*sc,31*sc);
      }
      prop('pickup-side',x,Y,313*sc,119*sc);
      if(rolling){
        world();s.save();s.beginPath();s.moveTo(x+1*sc,Y-35*sc);s.lineTo(x+25*sc,Y-35*sc);s.lineTo(x+25*sc,Y-9*sc);s.lineTo(x-4*sc,Y-9*sc);s.closePath();s.clip();
        actor('J',x+8*sc,Y+36*sc,.192*sc,1,{pose:'seat',gesture:'drive'});s.restore();world();
      }
      prop('wheel',x-97*sc,Y+43*sc,51*sc,51*sc,rot);prop('wheel',x+96*sc,Y+43*sc,51*sc,51*sc,rot);
      beam(x+142*sc,Y+10*sc,204*sc,24*sc,34*sc,.45); 
    }else if(mode==='front'){
      prop('pickup-front',x,Y,196*sc,122*sc);
      beam(x-18*sc,Y+20*sc,-61*sc,73*sc,31*sc,.32);beam(x+54*sc,Y+24*sc,45*sc,77*sc,29*sc,.34);
    }else{prop('pickup-rear',x,Y,189*sc,125*sc);light(x-68*sc,Y+14*sc,25*sc,'206,65,47',.38);light(x+64*sc,Y+15*sc,22*sc,'206,65,47',.4);}
  }
  function bicycle(x,y,sc=1,roll=true){
    for(const dx of [-38,35])prop('bike-wheel',x+dx*sc,y,52*sc,52*sc,roll?T*4.6:0);
    prop('bicycle',x,y-22*sc,100*sc,66*sc);world();
    const a=roll?T*4.6:0;stroke([x-2*sc,y-1*sc,x+Math.cos(a)*8*sc,y+Math.sin(a)*8*sc],'#b5ac95',2.4*sc);
  }
  function road(withTruck=true,speed=1){
    plate('road-sky');
    for(const [n,v] of [['road-distant',6],['road-track',33]]){
      const offset=((T*v*speed)%960+960)%960;world();s.drawImage(bg[n],-offset,0,960.4,540);s.drawImage(bg[n],960-offset,0,960.4,540);
    }
    if(withTruck)pickup(455+25*Math.sin(T*.12),366,1.11,'side',true,true);
  }
  function nearBushes(){const off=T*112%960;world();s.drawImage(bg['road-bushes'],-off,0,960.4,540);s.drawImage(bg['road-bushes'],960-off,0,960.4,540);}
  function cab(phone=false){
    camera(1);road(false,phone?.19:1);world();
    path([0,0,960,0,960,45,813,56,194,67,51,103,0,112],'#34414c','#202a35',3);
    path([0,50,74,40,136,371,96,500,0,540],'#677275','#29353e',4);path([821,31,875,35,960,278,960,386,921,373],'#677779','#303e45',4);
    path([0,414,170,365,916,338,960,351,960,540,0,540],'#3d4a52','#23303b',3);
    path([733,337,879,332,913,340,893,351,752,358],'#627279','#283640',2);
    world();s.save();s.translate(282,384);s.rotate(-.11);rect(-31,-103,71,225,'#5c5555');rect(-26,-96,60,206,'#786c64');s.restore();
    actor('J',363,644,1.50,1,{gesture:phone?'smartphone':'drive',pose:'seat',emotion:shot.speaker==='J'?shot.emotion:'worried',face:'three'});
    world();path([0,484,251,444,455,413,531,374,776,345,960,329,960,540,0,540],'#48565c','#2a3741',3);
    stroke([468,325,557,401],'#303b43',12);
    path([632,372,768,353,783,359,644,384],'#34434c','#27323c',1.4);
    for(let i=0;i<8;i++)stroke([647+i*14,373-i*1.9,650+i*14,366-i*1.9],'#86918a',1.2);
    s.save();s.translate(465,324);s.rotate(.06+.025*Math.sin(T*1.6));s.beginPath();s.ellipse(0,0,66,34,0,0,TAU);s.lineWidth=9;s.strokeStyle='#242e36';s.stroke();stroke([-60,5,2,15,60,-4],'#3a4448',7);stroke([2,15,9,29],'#303b42',8);s.restore();rect(0,491,960,49,'#36454e');
    if(phone)prop('smartphone',704,352,32,17,-.19);
  }
  function outside(k){
    if(k==='truckarrive'||k==='return'){
      camera(1.015+.04*P,493,290);plate('shop-exterior');lamp(544,224,.8);
      if(k==='truckarrive'&&P<.46)pickup(lerp(136,305,smooth(P/.46)),lerp(341,389,smooth(P/.46)),lerp(.42,.95,smooth(P/.46)),'front');
      else pickup(lerp(k==='return'?-80:251,415,smooth(k==='return'?P*3:(P-.46)/.51)),374,1.08,'side',k!=='return',k==='return'?P<.335:P<.76);
      if(k==='return'&&P>.34&&P<.94){
        const run=smooth((P-.34)/.60),step=Math.sin(T*10)*2;
        actor('J',lerp(531,739,run),lerp(426,365,run)+step,lerp(.53,.41,run),1,{pose:'walk',gesture:'walk',emotion:'terrified',face:run>.65?'back':'three'});
      }
    }else if(k==='depart'){
      camera(1.01);plate('shop-exterior');actor('R',495,388,.53,1,{gesture:'open'});pickup(lerp(345,1101,smooth(P)),389,1.10);lamp(544,224,.8);
    }else if(k==='dispatch'){
      const x=shot.speaker==='R'?563:351;camera(shot.camera==='medium two-shot'?1.01:1.24+.04*P,x,272);plate('shop-exterior');pickup(168,341,.75,'side',true,false);
      actor('J',362,499,1.01,1,{emotion:shot.speaker==='J'?shot.emotion:'earnest'});actor('R',591,480,.97,-1);lamp(544,224,.8);
    }else if(k==='bike'){
      camera(1.02);plate('shop-exterior');const x=lerp(-105,581,smooth(P/.70)),y=419;
      if(x>0){actor('W',x,y+40, .61,1,{pose:'pedal',gesture:'pedal',emotion:'tired'});bicycle(x+10,y,.99,P<.7);}
      actor('R',428,404,.68,1,{gesture:'open'});lamp(544,224,.8);
    }else{
      const close=k==='watchreveal',target=shot.speaker==='R'?338:615;
      const z=close?1.90+.66*smooth(P):shot.camera==='medium two-shot'?1.04:1.26+(shot.camera==='reverse close'?.27:.04)+.04*P;
      camera(z,shot.camera==='medium two-shot'&&!close?481:target,close?167:220);plate('shop-exterior');lamp(544,224,.9);
      bicycle(758,435,.92,false);shadow(331,478,44,7);shadow(620,488,43,8);
      actor('R',332,477,.97,1,{emotion:shot.speaker==='R'?shot.emotion:scene.id===7?'worried':'calm'});
      actor('W',616,488,1.02,-1,{emotion:shot.speaker==='W'?shot.emotion:close?'terrified':'tired',gesture:shot.speaker==='W'?shot.gesture:'still'});
      if(k==='match'&&P<.56){camera(1.03+.02*P);tablebase();prop('matches',486,264,234,144,-.10);world();for(let i=0;i<2;i++){ell(310+93*i,365-18*i,37,15,'#ad9071','#453f39',2);ell(310+93*i,362-18*i,33,12,'#ac9570','#7f725f',1);type('₹2',310+93*i,366-18*i,13,'#63594c');}}
    }
  }
  function gateScene(k){
    const ghostFocus=shot.speaker==='G'||k==='silhouette';
    if(k==='arrival'){camera(1+.07*P,481,270);plate('entrance');pickup(lerp(216,353,smooth(P)),lerp(343,395,smooth(P)),lerp(.61,1.10,P),'front',true,P<.85);return;}
    if(k==='gate'){camera(1.0+.05*P);plate('haveli');actor('G',572+65*P,370-.9*P,.44,-1,{pose:'walk',gesture:'point'});pickup(lerp(321,485,smooth(P)),lerp(437,360,smooth(P)),lerp(.98,.48,P),'rear');return;}
    const z=k==='ghost'?1.27+.19*P:k==='silhouette'?1.08+.24*P:1.05+.10*P;
    camera(z,ghostFocus?574:408,k==='ghost'?218:245);plate('entrance');pickup(216,337,.78,'side',true,false);
    const sway=4*Math.sin(T*1.22),jx=k==='search'?373+26*Math.sin(elapsed*.21):354;
    actor('J',jx,493,.97,1,{emotion:shot.speaker==='J'?shot.emotion:'worried',gesture:'torch',pose:k==='search'&&shot.speaker==='N'?'walk':'stand'});
    beam(jx+81,250,230,19+sway,35,.37);
    if(k==='silhouette'){
      const gscale=lerp(.45,.99,smooth(P)),x=lerp(697,643,smooth(P)),y=lerp(375,483,P);
      actor('G',x,y,gscale,-1,{pose:'walk',gesture:'walk',sil:true});
    }else if(k==='ghost'){actor('G',640,491,1.07,-1,{emotion:'calm',gesture:shot.speaker==='G'?'open':'still'});}
  }
  function cargo(){
    for(const e of cues.filter(e=>e.cargo!==undefined)){
      const d=F-e.frame;if(d < -13)continue;
      const i=e.cargo,name=i<10?'flour':i<12?'sugar':i<14?'ghee':'spices';
      const col=i<10?i%5:i-10,row=i<10?Math.floor(i/5):0;
      const x=i<10?420+col*37:626+col*28;
      const targetY=337-row*30,fall=d<0?-82*(1-((d+13)/13)**2):d<7?-4*Math.sin(d*Math.PI/7):0;
      const w=i<12?44:i<14?27:34;prop(name,x,targetY+fall,w,i<12?46:34,Math.sin(i*2.21)*.07);
    }
  }
  function mansion(k){
    if(k==='retreat'){
      const slam=(F-(shot.start_frame-7))/24,escape=smooth(Math.max(0,slam-.30)/3.1);
      camera(1.05);plate('haveli');actor('G',571,330,.47,-1);
      const x=lerp(449,803,escape),y=lerp(391,354,escape),sc=lerp(1.2,.36,escape);
      pickup(x,y,sc,'rear',false,escape>0);
      if(slam<.12){
        const shut=smooth((slam+.29)/.29);world();
        rect(x-74*sc,y,150*sc,38*sc,'#45525a');
        const edge=y+lerp(57,0,shut)*sc;
        path([x-76*sc,edge,x+76*sc,edge-2*sc,x+79*sc,y+39*sc,x-78*sc,y+39*sc],'#c1c6b9','#39454c',1.8);
        stroke([x-58*sc,edge+5*sc,x+57*sc,edge+4*sc],'#86918c',1.5);
      }
      return;
    }
    const z=k==='pay'?1.42+.12*P:k==='unload'?1.09+.07*P:1.02+.06*P;camera(z,k==='pay'?510:474,253);plate('haveli');pickup(191,343,.72,'side',false,false);cargo();
    actor('G',619,433,.86,-1,{gesture:k==='pay'?'cash':'still'});
    const Jx=k==='unload'?356+32*Math.sin(elapsed*.66):395;
    actor('J',Jx,459,.88,1,{gesture:k==='pay'?'cash':k==='unload'?'carry':'still',emotion:'terrified',pose:k==='unload'?'walk':'stand'});
    if(k==='pay'&&P>.47&&shot.speaker==='G'){
      camera(1.02+.03*P);tablebase();prop('bundle',443,285,211,83,-.13);prop('bundle',580,254,135,54,.10);
    }
  }
  function counterScene(k){
    const who=shot.speaker,focus=who==='J'?700:who==='W'?484:296;
    const wide=shot.camera==='medium two-shot'&&k!=='countershock';
    camera(k==='ending'?lerp(1.58,1.02,smooth(P)):k==='countershock'?1.88+.45*P:wide?1.01:1.36+.09*P,
      wide?481:k==='ending'?lerp(311,471,P):focus,k==='countershock'?170:227);
    plate('shop-interior');actor('R',302,484,.98,1,{gesture:k==='ending'?'head':who==='R'?shot.gesture:'still',emotion:k==='ending'?'terrified':who==='R'?shot.emotion:'worried'});
    plate('counter');prop('ledger',231,404,73,29);prop('landline',798,411,50,29);prop('bundle',385,398,57,23,-.06);prop('bundle',419,397,35,16,.10);
    actor('W',516,529,1.06,-1,{gesture:who==='W'?shot.gesture:'still',emotion:who==='W'?shot.emotion:scene.id===11?'worried':'calm'});
    actor('J',717,535,1.03,-1,{gesture:who==='J'?shot.gesture:'still',emotion:who==='J'?shot.emotion:'worried'});
  }
  function insert(k){
    camera(1.015+.035*smooth(P),480,265);tablebase();
    if(k==='toy'||k==='envelope'){
      if(k==='toy'&&P<.13){counterScene('counter');return;}
      if(k==='toy'){
        world();path([0,0,224,0,203,43,0,74],'#654c3e','#3b3230',2.5);
        path([145,41,186,36,177,145,150,148],'#765945','#403932',2);
        const peel=smooth((P-.13)/.28);
        s.save();s.translate(430-70*peel,210-32*peel);s.rotate(-peel*.36);
        path([-38,-8,11,-8,4,-3,14,0,4,6,-38,8],'#b18d60','#765c45',1.2);s.restore();
        s.save();s.translate(428+82*peel,207+37*peel);s.rotate(peel*.61);
        path([-6,-8,38,-8,38,8,-6,8,4,1,-7,-2],'#b18d60','#765c45',1.2);s.restore();
      }
      prop('bundle',226,177,173,69,-.2);world();stroke([276,190,302,210,310,199,329,222],'#9d7952',8);
      for(let i=0;i<13;i++){
        const x=164+(i*137)%615,y=140+(i*77)%259,delay=(i%7)*.045,progress=k==='toy'?smooth((P-.13-delay)*3):1;
        note(lerp(412,x,progress),lerp(217,y,progress)-Math.sin(progress*Math.PI)*42,121,'toy',lerp(-.14,Math.sin(i*2.2)*.46,progress));
      }
      if(k==='envelope')prop('envelope',518,279,246,148,-.10);
    }else if(k==='real'){
      prop('envelope',324,193,236,146,-.13);
      for(let i=0;i<10;i++){const p=smooth((P-.024*i)*3);note(lerp(353,383+i*23,p),lerp(224,285+i*7,p),158,'cash',-.13+i*.025);}
    }else if(k==='letter'){
      prop('envelope',171,357,165,99,-.22);note(765,377,112,'toy',.17);
      world();s.save();s.translate(491,274);s.rotate(-.025);
      path([-238,-181,235,-178,241,178,-234,183],'#3e362f');
      path([-242,-185,229,-184,235,169,144,171,138,176,-238,177],'#e6d1a4','#9c815e',1.9);
      stroke([-233,-148,227,-147],'#d1b98e',.8);stroke([-233,31,228,33],'#cbb68e',.7);
      const first=shot.speaker==='R';
      let passage=shot.dialogue;
      if(first){type('Mr. Gupta,',-194,-126,28,'#873b3d','left','Kalam');passage=passage.replace(/^Mr[.] Gupta, */,'');}
      s.font='22px "Kalam"';const textLines=[];let current='';
      for(const word of words(passage)){const test=current?current+' '+word:word;if(s.measureText(test).width>385&&current){textLines.push(current);current=word;}else current=test;}
      if(current)textLines.push(current);
      for(let i=0;i<textLines.length;i++)type(textLines[i],-190,(first?-84:-102)+i*33,22,'#813a3b','left','Kalam');
      s.restore();
    }
  }
  function title(){
    screen();const alpha=clamp(0,Math.min(elapsed/.65,(6.7-elapsed)/.8),1);
    if(alpha<=0)return;
    s.save();s.globalAlpha=alpha;const g=s.createLinearGradient(0,0,463,0);g.addColorStop(0,'rgba(10,18,32,.79)');g.addColorStop(1,'rgba(10,18,32,0)');s.fillStyle=g;s.fillRect(0,102,480,315);
    type('THE',62,231,19,'#dfbd83','left','DejaVu Sans','bold');stroke([108,223,165,223],'#cda66d',1.4);
    type('Midnight',58,288,56,'#f3e1bb','left','DejaVu Serif','bold');type('Deal',58,347,57,'#f3e1bb','left','DejaVu Serif','bold');
    s.restore();
  }

  // Episode 3 uses the same cast and scenery, with new clock blocking and inserts.
  function brassClock(x,y,r,minute,forward=false){
    world();s.save();s.translate(x,y);
    ell(0,4,r+6,r+6,'#292620');ell(0,0,r,r,'#96723e','#332a22',2);
    ell(0,0,r*.86,r*.86,'#e2cda1','#624d35',2);
    for(let i=0;i<12;i++){
      const a=i*TAU/12-Math.PI/2;
      stroke([Math.cos(a)*r*.69,Math.sin(a)*r*.69,Math.cos(a)*r*.79,Math.sin(a)*r*.79],'#624d35',Math.max(1,r*.025));
      if(i%3===0)type(String(i||12),Math.cos(a)*r*.55,Math.sin(a)*r*.55+r*.07,r*.19,'#3b3329');
    }
    const hand=(value,len,width)=>{const a=value*TAU-Math.PI/2;stroke([0,0,Math.cos(a)*r*len,Math.sin(a)*r*len],'#39322d',width);};
    hand((2+minute/60)/12,.46,Math.max(2,r*.045));hand(minute/60,.69,Math.max(1.5,r*.032));
    hand((forward?T:-T)/60,.75,Math.max(1,r*.012));ell(0,0,r*.045,r*.045,'#885343');
    s.restore();
  }
  function clockTitle(){
    screen();const a=clamp(0,Math.min(elapsed/.7,(7-elapsed)/.9),1);if(!a)return;
    s.save();s.globalAlpha=a;rect(38,132,530,206,'rgba(10,18,32,.76)');
    type('EPISODE 3',60,173,19,'#dfbd83','left','DejaVu Sans','bold');
    type('The Clock That',58,232,43,'#f3e1bb','left','DejaVu Serif','bold');
    type('Would Not Stop',58,291,43,'#f3e1bb','left','DejaVu Serif','bold');s.restore();
  }
  function clockScene(k){
    const sid=scene.id,who=shot.speaker,minute=sid<9?17+((sid===1||sid===4)?(1-P)*4:0):17+smooth(P);
    const focus=who==='R'?305:who==='W'?490:who==='G'?650:685;
    if(k==='clockext'){
      camera(1.02+.06*P,520,270);plate('shop-exterior');lamp(543,224,.95);
      if(sid===1){brassClock(676,388,37,minute);clockTitle();}
      else {world();rect(500,282,133,45,'#dccca5');type('NO MIDNIGHT',566,300,11,'#493a32');type('DELIVERIES',566,316,12,'#493a32');}
      return;
    }
    if(k==='clocktable'||k==='clockpaper'){
      camera(1.02+.03*P);tablebase();
      if(k==='clocktable'){
        shadow(480,375,144,19);brassClock(480,262,119,minute,sid>=9);
        if(sid<9)light(476,258,170,'116,181,210',.08+.04*Math.sin(T*2));
        if(sid===1)type('R. GUPTA',480,418,19,'#dccba4');
      }else{
        prop('envelope',239,335,180,108,-.18);world();s.save();s.translate(484,266);s.rotate(-.04);
        rect(-234,-145,468,290,'#d9c5a0');rect(-226,-137,452,274,'#eddbb4');
        const lines=sid===7?['Give back the minute','that was taken.']:['Thank you for leaving','the gate open.','The keeper is home now.'];
        lines.forEach((line,i)=>type(line,0,-48+i*48,31,'#74423a','center','Kalam'));
        s.restore();
      }return;
    }
    if(k==='clockroad'){
      camera(1.02+.03*P);road(false,sid===5?.62:1);pickup(455+22*Math.sin(T*.12),366,1.11,'side',false,true);nearBushes();return;
    }
    if(k==='clockphone'){
      camera(1.02+.06*P);tablebase();prop('landline',475,265,315,170,.015*Math.sin(T*6));light(480,260,165,'106,172,205',.1);return;
    }
    if(k==='clockshop'){
      const wide=shot.camera==='medium two-shot'||who==='N';
      camera(wide?1.02:1.24+.07*P,wide?480:focus,250);plate('shop-interior');
      actor('R',302,484,.98,1);plate('counter');prop('ledger',230,404,73,29);prop('landline',798,411,50,29);
      if(sid<=4)brassClock(390,387,35,minute);
      if(sid>=11)prop('envelope',402,403,65,39,-.1);
      if(sid>=4)actor('W',516,529,1.06,-1);
      actor('J',717,535,1.03,-1);return;
    }
    if(k==='clockoutside'){
      camera(1.05+.045*P,480,270);plate('shop-exterior');lamp(544,224,.9);bicycle(815,435,.85,false);
      actor('R',260,482,.92,1);actor('W',490,492,.98,who==='J'?1:-1);actor('J',700,490,.95,-1);
      brassClock(400,424,29,minute);return;
    }
    if(k==='clockgate'||k==='clockhall'||k==='clockghost'){
      const gate=k==='clockgate',ghost=k==='clockghost';
      camera(shot.camera==='medium two-shot'||who==='N'?1.02:1.18+.08*P,ghost?focus:480,251);
      plate(gate?'entrance':'haveli');
      if(gate){pickup(180,343,.63,'side',false,false);actor('R',435,491,.89,1);actor('J',658,492,.95,-1,{gesture:who==='J'?shot.gesture:'torch'});beam(590,270,-220,18,36,.28);}
      else {
        world();rect(444,359,86,91,'#534e4a');path([433,359,542,359,530,346,447,346],'#8b8170','#3a3a36',2);
        brassClock(488,328,31,minute,sid>=9);
        actor('R',235,482,.87,1);actor('J',359,484,.90,1);
        if(ghost)actor('G',690,482,1.0,-1,{emotion:who==='G'?shot.emotion:'calm'});
      }
      if(sid===9&&gate){world();light(530+160*smooth(P),275,220,'255,215,145',.21*Math.sin(Math.PI*P));}
      return;
    }
    throw Error('Unmapped episode 3 stage '+k);
  }

  function draw(sc,local){
    scene=scenes[sc-1];F=scene.in_frame+local;T=F/24;
    shot=scene.shots.find(q=>F>=q.cut&&F<q.cutEnd)||scene.shots.at(-1);
    elapsed=(F-shot.cut)/24;P=clamp(0,(F-shot.cut)/Math.max(1,shot.cutEnd-shot.cut-1),1.0);
    screen();rect(0,0,960,540,'#263344');
    const k=shot.stage;
    if(ep.episode===3&&k.startsWith('clock'))clockScene(k);
    else if(k==='ext'){camera(1.015+.085*smooth(P),520,264);plate('shop-exterior');lamp(543,224,1.05);title();}
    else if(['phone','ledger','landline','mobile'].includes(k))shop(k);
    else if(k==='cashdream'||k==='rajudream')thought(k==='rajudream');
    else if(k==='bedroom')sleep();
    else if(['truckarrive','dispatch','depart','bike','watch','watchreveal','match','return'].includes(k))outside(k);
    else if(k==='road'||k==='callroad'){
      camera(1.02+.035*P);road(true,k==='callroad'?.48:1.0);nearBushes();
      if(k==='callroad'&&P>.13&&P<.57){
        camera(1.03+.018*P);world();path([0,223,960,104,960,540,0,540],'#40525c','#263541',4);
        path([0,302,960,176,960,209,0,337],'#4f626b','#2c3a42',2);
        for(let i=0;i<7;i++)stroke([696+i*19,241-i*2,701+i*19,227-i*2],'#283b46',5);
        s.save();s.translate(446+1.9*Math.sin(T*43),293);s.rotate(-.16+.011*Math.sin(T*52));
        rect(-66,-110,132,220,'#24303a');rect(-59,-100,118,194,'#69888b');rect(-55,-96,110,184,'#506e78');
        ell(0,-40,15,15,'#c1c9b5');ell(0,-22,25,12,'#c1c9b5');
        type('Ram Bharose',0,7,14,'#f1e3c4','center','DejaVu Sans','bold');type('Incoming call',0,27,11,'#d4e2d9','center','DejaVu Sans');
        ell(-22,64,10,10,'#85a783');ell(22,64,10,10,'#ad736b');s.restore();
      }
    }
    else if(k==='cab'||k==='cabcall')cab(k==='cabcall');
    else if(['arrival','search','silhouette','ghost','gate'].includes(k))gateScene(k);
    else if(['veranda','unload','pay','retreat'].includes(k))mansion(k);
    else if(['counter','countershock','ending'].includes(k))counterScene(k);
    else if(['toy','envelope','letter','real'].includes(k))insert(k);
    else throw Error('Unmapped stage '+k);
    screen();s.drawImage(vign,0,0,960,540);
    if(sc===12){
      const remain=(scene.out_frame-F)/24;
      if(remain<4.5){screen();rect(0,0,960,540,'rgba(9,15,25,'+smooth((4.5-remain)/2.0)+')');
        if(remain<3.4){s.globalAlpha=smooth((3.4-remain)/.65)*smooth(remain/.70);type('The End',480,281,39,'#ddc9a5');s.globalAlpha=1;}}
    }
    return canv;
  }
  return {draw,scenes,canvas:canv};
}
