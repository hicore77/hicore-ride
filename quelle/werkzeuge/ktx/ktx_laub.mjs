// 0.311.0 Zweig- und Rindenbilder der EZ-Bäume (quelle/eztree/*.jpg, bleiben als Rückfall) als KTX2 UASTC ablegen: 1 statt 4 Byte je Bildpunkt auf dem Grafikchip.
// Die Mip-Stufen entstehen hier genau wie coverageMips() im Spiel (gleiche Blattdeckung bei Alphaschwelle 0,45, sonst werden ferne Kronen durchsichtig).
// Der Kodierer kann keine eigenen Mip-Stufen annehmen, deshalb wird jede Stufe einzeln kodiert und danach zu einer Datei zusammengesetzt.
// Bilder liegen auf dem Kopf in der Datei, weil komprimierte Texturen beim Hochladen nicht gespiegelt werden können (flipY).
// Blühsträucher: fl_<zweig>_<farbe>.png (Leinwand aus ezBlueten im Spiel, z. B. ezLeafTex('espe~rosa').image.toDataURL() mit window.OLD_LAUBKTX=1) in den Ordner PNGS legen.
// Einmalig: cd quelle/werkzeuge/ktx && npm i · Aufruf: node ktx_laub.mjs [schluessel ...] -> quelle/ktx/z/f_ez_<k>.ktx2 und Einträge in quelle/ktx/z/liste.json
import { encodeToKTX2 } from 'ktx2-encoder';
import jpeg from 'jpeg-js'; import { PNG } from 'pngjs';
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const Q=process.env.QUELLE||path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..','..'), IN=Q+'/eztree', OUT=Q+'/ktx/z', want=process.argv.slice(2), THR=0.45;
const lade=f=>jpeg.decode(fs.readFileSync(IN+'/'+f),{useTArray:true, formatAsRGBA:true});
const deckung=(d,s)=>{ let n=0; for (let i=3;i<d.length;i+=4) if (Math.round(d[i])*s>THR*255) n++; return n/(d.length/4); };
/* halbe Größe, Farben nach Deckung gewichtet (wie drawImage auf einer Leinwand) */
function halb(d,w,h){ const W=Math.max(1,w>>1), H=Math.max(1,h>>1), o=new Float32Array(W*H*4); for (let y=0;y<H;y++) for (let x=0;x<W;x++){ let r=0,g=0,b=0,a=0; for (let k=0;k<4;k++){ const i=(Math.min(h-1,y*2+(k>>1))*w+Math.min(w-1,x*2+(k&1)))*4, A=d[i+3]; r+=d[i]*A; g+=d[i+1]*A; b+=d[i+2]*A; a+=A; }
    const j=(y*W+x)*4; if (a>0){ o[j]=r/a; o[j+1]=g/a; o[j+2]=b/a; } o[j+3]=a/4; } return {d:o,w:W,h:H}; }
function stufen(im,laub){ let d=Float32Array.from(im.data), w=im.width, h=im.height; 
  const L=[{d,w,h}], ziel=laub?deckung(d,1):0; let v=L[0]; while (v.w>1||v.h>1){ v=halb(v.d,v.w,v.h); const o=v.d.slice(); if (laub){ let lo=1,hi=8; for (let k=0;k<12;k++){ const m=(lo+hi)/2; if (deckung(v.d,m)<ziel) lo=m; else hi=m; } for (let i=3;i<o.length;i+=4) o[i]=Math.min(255,o[i]*hi); } L.push({d:o,w:v.w,h:v.h}); }
  if (laub) for (const q of L) for (let i=0;i<q.d.length;i+=4){ const A=Math.round(q.d[i+3])/255; for (let c=0;c<3;c++) q.d[i+c]*=A; }   /* Farbe mal Deckung wie bei premultiplyAlpha, der Shader teilt wieder (kein heller oder dunkler Blattsaum) */
  return L.map(q=>{ const u=new Uint8Array(q.w*q.h*4); for (let y=0;y<q.h;y++) for (let i=0;i<q.w*4;i++) u[(q.h-1-y)*q.w*4+i]=Math.max(0,Math.min(255,Math.round(q.d[y*q.w*4+i]))); return {data:u,width:q.w,height:q.h}; }); }
/* einstufige KTX2-Dateien (UASTC + zstd, keine globalen Daten) zu einer mit allen Stufen zusammensetzen; Stufendaten kleinste zuerst wie von der Norm verlangt */
function zusammen(F){ const n=F.length, b0=Buffer.from(F[0]), dfo=b0.readUInt32LE(48), dfl=b0.readUInt32LE(52), kvo=b0.readUInt32LE(56), kvl=b0.readUInt32LE(60), dfd=b0.subarray(dfo,dfo+dfl), kvd=b0.subarray(kvo,kvo+kvl), kopf=80+24*n; let o=kopf; const nd=o; o+=dfl; const nk=kvl?o:0; o+=kvl;
  const S=F.map(f=>{ const b=Buffer.from(f); if (b.readUInt32LE(40)!==1||b.readUInt32LE(44)!==2) throw new Error('Stufe nicht einzeln oder nicht zstd'); const p=Number(b.readBigUInt64LE(80)), l=Number(b.readBigUInt64LE(88)); return {s:b.subarray(p,p+l), u:b.readBigUInt64LE(96)}; }); for (let i=n-1;i>=0;i--){ S[i].o=o; o+=S[i].s.length; }
  const out=Buffer.alloc(o); b0.copy(out,0,0,80); out.writeUInt32LE(n,40); out.writeUInt32LE(nd,48); out.writeUInt32LE(dfl,52); out.writeUInt32LE(nk,56); out.writeUInt32LE(kvl,60); dfd.copy(out,nd); if (kvl) kvd.copy(out,nk);
  S.forEach((q,i)=>{ out.writeBigUInt64LE(BigInt(q.o),80+24*i); out.writeBigUInt64LE(BigInt(q.s.length),88+24*i); out.writeBigUInt64LE(q.u,96+24*i); q.s.copy(out,q.o); }); return out; }
const liste=JSON.parse(fs.readFileSync(OUT+'/liste.json'));
/* mittlere Deckung in 16×16 Feldern (je eine Hex-Ziffer): sptMask() im Spiel ordnet danach die Zweigkarten, aus der komprimierten Textur kann es die Deckung nicht lesen */
const deck16=im=>{ const n=im.width/16; let o=''; for (let y=0;y<16;y++) for (let x=0;x<16;x++){ let s=0; for (let j=0;j<n;j++) for (let i=0;i<n;i++) s+=im.data[((y*n+j)*im.width+x*n+i)*4+3]; o+=Math.round(s/(n*n)/17).toString(16); } return o; };
async function leg(k,im,laub,src){ const F=[], t0=Date.now(); for (const q of stufen(im,laub)) F.push(await encodeToKTX2(new Uint8Array(1),{isUASTC:true, uastcLDRQualityLevel:2, needSupercompression:true, enableRDO:true, rdoQualityLevel:laub||/_n$/.test(k)?0.4:0.8, generateMipmap:false, isKTX2File:true, imageDecoder:async()=>q}));
  const b=zusammen(F); fs.writeFileSync(OUT+'/f_ez_'+k+'.ktx2',b); liste['f_ez_'+k]={w:im.width, h:im.height, src}; if (laub) liste['f_ez_'+k].a=deck16(im); console.log(k,im.width+'x'+im.height,F.length+' Stufen',b.length,(Date.now()-t0)+' ms'); }
for (const f of fs.readdirSync(IN).filter(f=>f.endsWith('.jpg')&&!f.endsWith('_a.jpg')).sort()){ const k=f.slice(0,-4); if (want.length&&!want.includes(k)) continue; const im=lade(f), laub=fs.existsSync(IN+'/'+k+'_a.jpg'); if (laub){ const a=lade(k+'_a.jpg').data; for (let i=0;i<a.length;i+=4) im.data[i+3]=a[i]; }
  await leg(k,im,laub,'eztree/'+f); }
for (const f of (process.env.PNGS?fs.readdirSync(process.env.PNGS):[]).filter(f=>/^fl_.*\.png$/.test(f)).sort()){ const k=f.slice(0,-4), p=PNG.sync.read(fs.readFileSync(process.env.PNGS+'/'+f)), im={data:new Uint8Array(p.data), width:p.width, height:p.height}; if (want.length&&!want.includes(k)) continue; await leg(k,im,true,'gemalt mit ezBlueten'); }
fs.writeFileSync(OUT+'/liste.json', JSON.stringify(liste,null,0).replace(/\},/g,'},\n'));
