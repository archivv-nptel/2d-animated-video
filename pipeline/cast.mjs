import fs from 'node:fs';
import {loadImage} from '@napi-rs/canvas';
import {createCanvas} from '@napi-rs/canvas';
import {Skeleton} from '@openbone/runtime';
import {CanvasRenderer} from '@openbone/render-canvas';

const rad=180/Math.PI;
function reach(bones,side,x,y,angle) {
  const max=108.7, ll=57, rr=52;
  const length=Math.max(7,Math.min(max,Math.hypot(x,y)));
  const aim=Math.atan2(x,y);
  const offset=Math.acos(Math.max(-1,Math.min(1,(ll*ll+length*length-rr*rr)/(2*ll*length))));
  const elbowSide=y<0 && side==='near' ? -1 : 1;
  const shoulder=aim-elbowSide*offset;
  const elbow=Math.acos(Math.max(-1,Math.min(1,(length*length-ll*ll-rr*rr)/(2*ll*rr))));
  bones[side+'Arm'].rotation=shoulder*rad;
  bones[side+'Fore'].rotation=elbowSide*elbow*rad;
  bones[side+'Hand'].rotation=angle-shoulder*rad-elbowSide*elbow*rad;
}
// Loose rectangular regions are exactly affine. Use one image draw per region;
// the standard OpenBone renderer handles any mesh, tint or non-region attachment.
class RegionRenderer extends CanvasRenderer {
  drawItem(item,wireframe,zoom) {
    if(item.attachment.type!=='region'||item.textureRect||item.dark||wireframe||!item.image||
       item.color.slice(0,3).some(c=>c!==1)) return super.drawItem(item,wireframe,zoom);
    const img=this.images(item.image.id),v=item.vertices,c=this.ctx;
    if(!img)throw Error('Missing artwork '+item.image.id);
    c.save();c.globalAlpha=item.color[3];
    c.transform((v[2]-v[0])/img.width,(v[3]-v[1])/img.width,(v[6]-v[0])/img.height,(v[7]-v[1])/img.height,v[0],v[1]);
    c.drawImage(img,0,0);c.restore();
  }
}
const targets={
 still:[4,102,0,'idle'],open:[71,46,22,'open'],point:[86,16,19,'point'],
 receiver:[-3,-47,-10,'receiver'],smartphone:[-4,-48,-14,'phone'],drive:[72,30,20,'grip'],
 pedal:[76,61,17,'grip'],write:[52,77,-16,'write'],cash:[57,35,9,'cash'],
 letter:[56,23,2,'letter'],carry:[70,49,30,'grip'],torch:[83,36,14,'torch'],
 head:[25,-60,-20,'open'],sleep:[23,-40,-24,'idle'],walk:[13,98,0,'idle']
};
export async function loadCast(ctx,exposures){
  const cast={};
  for(const [index,role] of [...'RJWG'].entries()){
    const dir='assets/rigs/'+role+'/',doc=JSON.parse(fs.readFileSync(dir+role+'.obone'));
    const images={},shadow={};
    for(const i of doc.images){
      const img=await loadImage(dir+i.src);images[i.id]=img;
      if(role==='G'){
        const c=createCanvas(img.width,img.height),s=c.getContext('2d');s.drawImage(img,0,0);
        s.globalCompositeOperation='source-in';s.fillStyle='#192431';s.fillRect(0,0,c.width,c.height);
        shadow[i.id]=c;
      }
    }
    const sk=new Skeleton(doc),bones=Object.fromEntries(sk.bones.map(b=>[b.name,b])),slots=Object.fromEntries(sk.slots.map(s=>[s.name,s]));
    const color=new RegionRenderer(ctx,id=>images[id]),silhouette=new RegionRenderer(ctx,id=>shadow[id]);
    const blinkStarts=exposures.blinks[role];
    cast[role]=function draw(frame,view,options={}){
      const {direction=1,gesture='still',emotion='calm',mouth='X',stress=0,pose='stand',face='three',sil=false}=options;
      const t=frame/24,phase=t*(2*Math.PI/3.15)+index*.91;
      sk.setToSetupPose();
      bones.root.scaleX=direction;
      bones.torso.y=1.35*Math.sin(phase);
      bones.torso.rotation=.45*Math.sin(phase*.72)+(emotion==='terrified'?-2.0:0);
      bones.head.rotation=1.0*Math.sin(phase+.25)+Math.sin(t*3.1+index)*stress*1.65+({worried:2,greedy:-2.5,terrified:2.5,tired:3,angry:-2}[emotion]||0);
      let [x,y,angle,hand]=targets[gesture]||targets.still;
      const beat=(Math.sin(t*4.1+.8*index)*.5+.5)*stress;
      if(['open','point','cash','letter','torch','carry'].includes(gesture)){x+=beat*5;y-=beat*8;angle+=beat*6;}
      reach(bones,'near',x,y,angle); slots.nearHand.attachmentName=hand;
      if(gesture==='drive'||gesture==='pedal')reach(bones,'far',51,45,10);
      else if(gesture==='carry'||gesture==='letter')reach(bones,'far',24,41,-2);
      else if(gesture==='head')reach(bones,'far',-5,-59,18);
      else reach(bones,'far',10+Math.sin(phase)*2,103,-3);
      if(pose==='walk'||pose==='pedal'){
        const p=t*(pose==='walk'?5.2:4.5)+index;
        for(const [n,side] of ['near','far'].entries()){
          const c=Math.sin(p+n*Math.PI);
          bones[side+'Thigh'].rotation=(pose==='walk'?19:51)+c*(pose==='walk'?23:26);
          bones[side+'Shin'].rotation=-(pose==='walk'?12:62)-(1-c)*(pose==='walk'?11:17);
          bones[side+'Foot'].rotation=-(bones[side+'Thigh'].rotation+bones[side+'Shin'].rotation)*.72;
        }
        bones.hips.y+=Math.cos(p*2)*1.8;
        if(pose==='walk'&&gesture==='walk'){bones.nearArm.rotation+=Math.sin(p)*15;bones.farArm.rotation-=Math.sin(p)*15;}
      }else if(pose==='seat'){
        for(const side of ['near','far']){
          bones[side+'Thigh'].rotation=72;bones[side+'Shin'].rotation=-76;bones[side+'Foot'].rotation=4;
        }
      }else if(pose==='sleep'){bones.root.rotation=88;bones.head.rotation=2;}
      if(gesture==='write')bones.nearHand.rotation+=Math.sin(t*8.4)*4;
      let eye=emotion==='terrified'?'wide':emotion==='angry'?'angry':emotion==='tired'?'half':'open';
      let lo=0,hi=blinkStarts.length;
      while(lo<hi){const mid=(lo+hi)>>1;if(blinkStarts[mid]<=frame)lo=mid+1;else hi=mid;}
      const d=frame-(blinkStarts[lo-1]??-200);
      if(d<4&&d>=0)eye=d===1||d===2?'closed':'half';
      if(gesture==='sleep')eye='closed';
      let brow=({terrified:'terrified',worried:'worried',uneasy:'worried',urgent:'worried',angry:'angry',greedy:'greedy'})[emotion]||'neutral';
      slots.face.attachmentName=face;slots.coat.attachmentName=face==='back'?'back':'front';
      slots.eyes.attachmentName=face==='back'?null:face+'-'+eye;
      slots.brows.attachmentName=face==='back'?null:face+'-'+brow;
      slots.mouth.attachmentName=face==='back'?null:face+'-'+mouth;
      sk.updateWorldTransform();
      (sil?silhouette:color).render(sk,{clear:false,view:{x:view.x-doc.originX*view.z,y:view.y-doc.originY*view.z,zoom:view.z}});
    };
  }
  return cast;
}
