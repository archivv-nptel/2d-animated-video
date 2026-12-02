import fs from 'node:fs';
import path from 'node:path';
import { Resvg } from '@resvg/resvg-js';
import { fileURLToPath } from 'node:url';
const root=fileURLToPath(new URL('../assets/',import.meta.url));
const force=process.argv.includes('--force');
function raster(dir) {
  for (const entry of fs.readdirSync(dir,{withFileTypes:true})) {
    const file=path.join(dir,entry.name);
    if(entry.isDirectory()) raster(file);
    else if(entry.name.endsWith('.svg')) {
      const dst=file.slice(0,-4)+'.png';
      if(!force && fs.existsSync(dst) && fs.statSync(dst).mtimeMs>=fs.statSync(file).mtimeMs) continue;
      const art=new Resvg(fs.readFileSync(file),{font:{loadSystemFonts:true,defaultFontFamily:'DejaVu Sans'}});
      fs.writeFileSync(dst,art.render().asPng());
    }
  }
}
raster(root);
