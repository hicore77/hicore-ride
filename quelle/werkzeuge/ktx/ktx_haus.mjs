// 0.305.0 Bilder der Villen (quelle/haustex/*.webp als Rückfall, Vorlage PNG aus werkzeuge/haus_texturen.py und haus_bilder.py) als KTX2 UASTC ablegen.
// Aufruf: node ktx_haus.mjs <Ordner mit hx_*.png> [nur]   (nur = s0|raum|… einzeln, danach einmal 'liste') -> quelle/ktx/z/f_hx_*.ktx2 und Einträge in quelle/ktx/z/liste.json
import { encodeToKTX2 } from 'ktx2-encoder';
import { PNG } from 'pngjs';
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const Q=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..','..'), OUT=Q+'/ktx/z', IN=process.argv[2], nur=process.argv[3];
for (const f of fs.readdirSync(IN).filter(f=>/^hx_(s\d|raum|deko)\.png$/.test(f)).sort()){ if (nur && !f.includes(nur)) continue; const p=PNG.sync.read(fs.readFileSync(IN+'/'+f)), img={data:new Uint8Array(p.data), width:p.width, height:p.height}, t0=Date.now();
  const b=await encodeToKTX2(new Uint8Array(1),{isUASTC:true, uastcLDRQualityLevel:2, needSupercompression:true, enableRDO:true, rdoQualityLevel:0.8, generateMipmap:true, isKTX2File:true, imageDecoder:async()=>img});
  const k='f_'+f.slice(0,-4); fs.writeFileSync(OUT+'/'+k+'.ktx2',b); console.log(k,p.width+'x'+p.height,b.length,(Date.now()-t0)+' ms'); }
if (nur==='liste' || !nur){ const L=JSON.parse(fs.readFileSync(OUT+'/liste.json')); for (const f of fs.readdirSync(OUT).filter(f=>/^f_hx_.*\.ktx2$/.test(f)).sort()){ const k=f.slice(0,-5), n=k.slice(2), p=IN+'/'+n+'.png'; if (!fs.existsSync(p)) continue; const h=PNG.sync.read(fs.readFileSync(p)); L[k]={w:h.width, h:h.height, src:'haustex/'+n+'.webp'}; }
fs.writeFileSync(OUT+'/liste.json', JSON.stringify(L,null,0).replace(/\},/g,'},\n')); }
