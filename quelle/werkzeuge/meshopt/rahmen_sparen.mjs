// 0.302.0 Rennradrahmen sparsamer: 70.000 → 17.500 Dreiecke (jeder Fahrer, Hauptbild und Schatten), größte Abweichung 0,35 mm, Datei 1,26 → 0,36 MB.
// Quelle: quelle/bframe/frame_voll.glb (Original) → quelle/bframe/frame.glb (wird von build_gpu.py übernommen)
// Einmalig: cd quelle/werkzeuge/meshopt && npm i     Aufruf: node rahmen_sparen.mjs [Anteil, Standard 0.25]
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptSimplifier } from 'meshoptimizer';
import path from 'path'; import { fileURLToPath } from 'url';
const Q=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..','..','bframe'), T=+(process.argv[2]||0.25);
await MeshoptSimplifier.ready;
const doc=await new NodeIO().registerExtensions(ALL_EXTENSIONS).read(Q+'/frame_voll.glb');
for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()){
  const pos=new Float32Array(p.getAttribute('POSITION').getArray()), nrm=new Float32Array(p.getAttribute('NORMAL').getArray()), idx=new Uint32Array(p.getIndices().getArray());
  const [r,e]=MeshoptSimplifier.simplifyWithAttributes(idx,pos,3,nrm,3,[0.4,0.4,0.4],null,Math.floor(idx.length*T/3)*3,0.02,['LockBorder']);
  const map=new Map(), src=[], out=new Uint16Array(r.length); r.forEach((v,i)=>{ let k=map.get(v); if (k===undefined){ k=src.length; map.set(v,k); src.push(v); } out[i]=k; });
  const take=a=>{ const o=new Float32Array(src.length*3); src.forEach((v,i)=>o.set(a.subarray(v*3,v*3+3),i*3)); return o; };
  p.getAttribute('POSITION').setArray(take(pos)); p.getAttribute('NORMAL').setArray(take(nrm)); p.getIndices().setArray(out);
  console.log(m.getName(), idx.length/3, '→', r.length/3, 'Dreiecke, Abweichung', (e*MeshoptSimplifier.getScale(pos,3)*1000).toFixed(2), 'mm'); }
await new NodeIO().registerExtensions(ALL_EXTENSIONS).write(Q+'/frame.glb',doc);
