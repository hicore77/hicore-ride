// 0.47.1 parkende Autos fern: nur Lage vereinfacht (ca. 600 Dreiecke), UV je Ecke vom nächsten Originalpunkt (Farbe je Ecke wird im Spiel aus der Textur gelesen).
//   node pkw_lod_fern.mjs quelle/gpu/props/veh_klein.glb quelle/props/zs_pkw_klein_f.glb 600 0.3
import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {weld, simplify, prune, dedup, dequantize, flatten, join} from '@gltf-transform/functions';
import {MeshoptSimplifier} from 'meshoptimizer';
const [,,inp,out,target,err]=process.argv;
await MeshoptSimplifier.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS); const doc=await io.read(inp);
await doc.transform(dequantize(), flatten(), join());
for (const m of doc.getRoot().listMaterials()){ for (const k of ['setBaseColorTexture','setNormalTexture','setMetallicRoughnessTexture','setOcclusionTexture','setEmissiveTexture']) m[k](null); }
// Original-UVs merken (Weltkoordinaten der Primitive-Ecken)
const orig=[]; for (const me of doc.getRoot().listMeshes()) for (const p of me.listPrimitives()){ const P=p.getAttribute('POSITION'), U=p.getAttribute('TEXCOORD_0'); for (let i=0;i<P.getCount();i++) orig.push([...P.getElement(i,[]), ...U.getElement(i,[])]); p.setAttribute('TEXCOORD_0',null); p.setAttribute('NORMAL',null); }
const count=()=>doc.getRoot().listMeshes().reduce((s,m)=>s+m.listPrimitives().reduce((t,p)=>t+(p.getIndices()?p.getIndices().getCount():p.getAttribute('POSITION').getCount())/3,0),0);
const t0=count();
await doc.transform(weld({tolerance:0.002}), simplify({simplifier:MeshoptSimplifier, ratio:(+target)/t0, error:+err, lockBorder:false}), prune({keepAttributes:true}), dedup());
// Raster für Nachbarsuche
const G=new Map(), cs=0.02; const key=(x,y,z)=>Math.floor(x/cs)+','+Math.floor(y/cs)+','+Math.floor(z/cs);
let bb=[1e9,-1e9]; orig.forEach(o=>{ const k=key(o[0],o[1],o[2]); (G.get(k)||G.set(k,[]).get(k)).push(o); });
for (const me of doc.getRoot().listMeshes()) for (const p of me.listPrimitives()){ const P=p.getAttribute('POSITION'), n=P.getCount(), uv=new Float32Array(n*2);
  for (let i=0;i<n;i++){ const [x,y,z]=P.getElement(i,[]); let best=null, bd=1e9; for (let r=0;r<40 && !best;r++){ const fx=Math.floor(x/cs), fy=Math.floor(y/cs), fz=Math.floor(z/cs); for (let a=-r;a<=r;a++) for (let b=-r;b<=r;b++) for (let c=-r;c<=r;c++){ if (Math.max(Math.abs(a),Math.abs(b),Math.abs(c))!==r) continue; const l=G.get((fx+a)+','+(fy+b)+','+(fz+c)); if (!l) continue; for (const o of l){ const d=(o[0]-x)**2+(o[1]-y)**2+(o[2]-z)**2; if (d<bd){ bd=d; best=o; } } } }
    uv[i*2]=best?best[3]:0; uv[i*2+1]=best?best[4]:0; }
  p.setAttribute('TEXCOORD_0', doc.createAccessor().setType('VEC2').setArray(uv).setBuffer(doc.getRoot().listBuffers()[0])); }
console.log(inp, t0, '->', count());
await io.write(out, doc);
