// 0.37.0 Versuch Texturkompression: Fotos aus quelle/texjpg und quelle/texjpg_ph als KTX2 (Basis Universal) ablegen.
// Einmalig: cd quelle/werkzeuge/ktx && npm i   (ktx2-encoder MIT, enthält basis_encoder.wasm Apache-2.0; jpeg-js BSD-3)
// Aufruf:   node ktx_bau.mjs [schluessel ...]      ohne Angabe: alle Fotos
// Ergebnis: quelle/ktx/etc1s/<k>.ktx2 (klein, Qualität mittel) und quelle/ktx/uastc/<k>.ktx2 (groß, fast verlustfrei), Poly-Haven-Fassung als ph_<k>.
// Dazu quelle/ktx/rasen_detail.ktx2 = Graustufen-Rasen wie grassDetailTexture() im Spiel (Helligkeit je Bildpunkt, ohne Zufallsflecken).
import { encodeToKTX2 } from 'ktx2-encoder';
import jpeg from 'jpeg-js';
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const Q=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..','..'); const OUT=Q+'/ktx';
const want=process.argv.slice(2);
const dec=async b=>{ const r=jpeg.decode(b,{useTArray:true, formatAsRGBA:true}); return {data:r.data, width:r.width, height:r.height}; };
const raw=img=>async()=>img;
const jobs=[];
for (const [dir,pre] of [['texjpg',''],['texjpg_ph','ph_']]) for (const f of fs.readdirSync(Q+'/'+dir).sort()) if (f.endsWith('.jpg')){ const k=f.slice(0,-4); if (want.length && !want.includes(k) && !want.includes(pre+k)) continue; jobs.push({k:pre+k, src:Q+'/'+dir+'/'+f}); }
fs.mkdirSync(OUT+'/etc1s',{recursive:true}); fs.mkdirSync(OUT+'/uastc',{recursive:true});
const enc=async(img,opt)=>encodeToKTX2(new Uint8Array(1),{generateMipmap:true, isKTX2File:true, imageDecoder:raw(img), ...opt});
const ETC1S={isUASTC:false, qualityLevel:255, compressionLevel:2, needSupercompression:true};
const UASTC={isUASTC:true, uastcLDRQualityLevel:2, needSupercompression:true, enableRDO:true, rdoQualityLevel:1.0};
for (const j of jobs){ const img=await dec(fs.readFileSync(j.src)); const t0=Date.now();
  const a=await enc(img,ETC1S); fs.writeFileSync(OUT+'/etc1s/'+j.k+'.ktx2',a);
  const b=await enc(img,UASTC); fs.writeFileSync(OUT+'/uastc/'+j.k+'.ktx2',b);
  console.log(j.k, img.width+'x'+img.height, 'jpg', fs.statSync(j.src).size, 'etc1s', a.length, 'uastc', b.length, (Date.now()-t0)+' ms'); }
/* Rasen-Detail wie im Spiel: l=(0.25r+0.65g+0.1b)/Mittel, v=225*(1+(l-1)*1.3), Farbe (v, v, 0.94v), 512 px aus 2x2 gekacheltem Foto (Kachel 256 px) */
/* 0.95.0: rasen_detail2 = dasselbe mit Hochpass wie grassHP() im Spiel (Helligkeit / 3x Kastenfilter r=8 px mit Umlauf), ohne die Hell-/Dunkelflecken, die sich als Raster wiederholten */
const grassHP=(L,S)=>{ const N=S*S; let A=Float32Array.from(L), B=new Float32Array(N); const r=8, w=2*r+1;
  for (let p=0;p<3;p++){ for (let y=0;y<S;y++){ const o=y*S; let s=0; for (let k=-r;k<=r;k++) s+=A[o+((k+S)%S)]; for (let x=0;x<S;x++){ B[o+x]=s/w; s+=A[o+(x+r+1)%S]-A[o+(x-r+S)%S]; } }
    for (let x=0;x<S;x++){ let s=0; for (let k=-r;k<=r;k++) s+=B[((k+S)%S)*S+x]; for (let y=0;y<S;y++){ A[y*S+x]=s/w; s+=B[((y+r+1)%S)*S+x]-B[((y-r+S)%S)*S+x]; } } }
  const O=new Float32Array(N); let m=0; for (let i=0;i<N;i++){ O[i]=L[i]/Math.max(1,A[i]); m+=O[i]; } m/=N; for (let i=0;i<N;i++) O[i]/=m; return O; };
for (const [k,src] of [['rasen_detail',Q+'/texjpg/rasen.jpg'],['ph_rasen_detail',Q+'/texjpg_ph/rasen.jpg'],['rasen_detail2',Q+'/texjpg/rasen.jpg'],['ph_rasen_detail2',Q+'/texjpg_ph/rasen.jpg']]){ if (!fs.existsSync(src)) continue; if (want.length && !want.includes(k)) continue; const HP=k.endsWith('2');
  const im=await dec(fs.readFileSync(src)); const S=512, T=256, d=new Uint8Array(S*S*4);
  const px=(x,y)=>{ const sx=Math.min(im.width-1,Math.floor(x/T*im.width)), sy=Math.min(im.height-1,Math.floor(y/T*im.height)), i=(sy*im.width+sx)*4; return [im.data[i],im.data[i+1],im.data[i+2]]; };
  let m=0; const L=new Float32Array(S*S); for (let y=0;y<S;y++) for (let x=0;x<S;x++){ const [r,g,b]=px(x%T,y%T); const l=r*0.25+g*0.65+b*0.1; L[y*S+x]=l; m+=l; } m/=S*S; const Hq=HP?grassHP(L,S):null;
  for (let i=0;i<S*S;i++){ const v=Math.max(0,Math.min(255,225*(1+((Hq?Hq[i]:L[i]/m)-1)*1.3))); d[i*4]=v; d[i*4+1]=v; d[i*4+2]=v*0.94; d[i*4+3]=255; }
  const img={data:d,width:S,height:S}; fs.writeFileSync(OUT+'/etc1s/'+k+'.ktx2', await enc(img,ETC1S)); fs.writeFileSync(OUT+'/uastc/'+k+'.ktx2', await enc(img,UASTC)); console.log(k,'ok'); }
