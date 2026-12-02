import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {makeStage} from './stage.mjs';
process.chdir(fileURLToPath(new URL('../',import.meta.url)));
const work=path.resolve(process.env.MIDNIGHT_TOOLS||'.tools');
const stage=await makeStage(Number(process.env.PREVIEW_WIDTH||960),Number(process.env.PREVIEW_WIDTH||960)*9/16);
const dir=path.join(work,'blocking');fs.mkdirSync(dir,{recursive:true});
for(const sc of stage.scenes)for(const sh of sc.shots){
 const frame=Math.round((sh.cut+sh.cutEnd)*.5)-sc.in_frame;
 const c=stage.draw(sc.id,frame);fs.writeFileSync(path.join(dir,sh.id+'.jpg'),c.encodeSync('jpeg',90));
}
