// 0.47.1 parkende Autos: vereinfachtes Auto-Modell mit UV (Textur kommt im Spiel vom fahrenden Auto). Aufruf (npm i @gltf-transform/core @gltf-transform/functions @gltf-transform/extensions meshoptimizer):
//   node pkw_lod_nah.mjs quelle/gpu/props/veh_klein.glb quelle/props/zs_pkw_klein.glb 8000 0.01   (mittel: 4500 0.02 -> zs_pkw_klein_m.glb)
import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {weld, simplify, prune, dedup} from '@gltf-transform/functions';
import {MeshoptSimplifier} from 'meshoptimizer';
const [,,inp,out,target]=process.argv;
await MeshoptSimplifier.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS); const doc=await io.read(inp);
for (const m of doc.getRoot().listMaterials()){ for (const k of ['setBaseColorTexture','setNormalTexture','setMetallicRoughnessTexture','setOcclusionTexture','setEmissiveTexture']) m[k](null); }
const count=()=>doc.getRoot().listMeshes().reduce((s,m)=>s+m.listPrimitives().reduce((t,p)=>t+(p.getIndices()?p.getIndices().getCount():p.getAttribute('POSITION').getCount())/3,0),0);
const t0=count();
await doc.transform(weld({}), simplify({simplifier:MeshoptSimplifier, ratio:(+target)/t0, error:+(process.argv[5]||0.05), lockBorder:false}), prune({keepAttributes:true}), dedup());
// Normalen/Farben weglassen? Normalen behalten
console.log(inp, t0, '->', count());
await io.write(out, doc);
