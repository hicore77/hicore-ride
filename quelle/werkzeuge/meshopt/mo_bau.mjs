// 0.229.0 Modelle (quelle/props/*.glb) mit EXT_meshopt_compression packen, verlustfrei (nur Kodierung, keine Filter, keine neue Quantisierung).
// Heiko 12.12.2026: „Ja, Meshopt einbauen“ (erster Start Dreiländereck zu langsam). Das Spiel entpackt mit MeshoptDecoder (quelle/meshopt, MIT).
// Einmalig: cd quelle/werkzeuge/meshopt && npm i
// Aufruf:   node mo_bau.mjs        (nur neue/geänderte Modelle)   ALLE=1 node mo_bau.mjs (alle neu)
// Ergebnis: quelle/props_mo/<name>.glb + liste.json {name: md5 des Originals}. build_gpu.py nimmt die gepackte Fassung nur, wenn der md5 passt.
// Vorher reorder() (Ecken-Reihenfolge für bessere Packung). Jede Datei wird danach wieder entpackt und mit dem Original verglichen: dieselben Dreiecke
// (Menge aller Dreiecke aus den Attributwerten ihrer Ecken, Drehung egal), sonst bleibt das Original. Genommen nur, wenn gzip-Größe (wie GitHub Pages ausliefert) mindestens 5 % kleiner.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { reorder } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'; import zlib from 'zlib';
import fs from 'fs'; import path from 'path'; import crypto from 'crypto'; import { fileURLToPath } from 'url';
const Q=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..','..'), SRC=process.env.SRC||Q+'/props', OUT=process.env.OUT||Q+'/props_mo';
fs.mkdirSync(OUT,{recursive:true}); await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const LF=OUT+'/liste.json', L=fs.existsSync(LF)?JSON.parse(fs.readFileSync(LF)):{};
const prims=doc=>doc.getRoot().listMeshes().flatMap(m=>m.listPrimitives());
const same=(a,b)=>{ if (!a||!b) return a===b; const x=a.getArray(), y=b.getArray(); if (a.getType()!==b.getType()||a.getNormalized()!==b.getNormalized()||x.constructor!==y.constructor||x.length!==y.length) return false; for (let i=0;i<x.length;i++) if (x[i]!==y[i] && !(Number.isNaN(x[i])&&Number.isNaN(y[i]))) return false; return true; };
/* Meshopt dreht die Ecken eines Dreiecks zyklisch (gleiches Dreieck, gleiche Umlaufrichtung): Dreieck für Dreieck bis auf Drehung vergleichen */
const sameTri=(a,b)=>{ if (!a||!b) return a===b; const x=a.getArray(), y=b.getArray(); if (x.length!==y.length||x.length%3) return false;
  for (let i=0;i<x.length;i+=3){ const A=[x[i],x[i+1],x[i+2]], B=[y[i],y[i+1],y[i+2]]; if (!(A.join()===B.join() || A.join()===[B[1],B[2],B[0]].join() || A.join()===[B[2],B[0],B[1]].join())) return false; } return true; };
/* Fingerabdruck aller Dreiecke: je Ecke alle Attributwerte, je Dreieck kleinste Drehung, sortiert, gehasht */
const triSet=p=>{ const sem=p.listSemantics(), A=sem.map(s=>p.getAttribute(s).getArray()), W=sem.map(s=>p.getAttribute(s).getElementSize()), I=p.getIndices()?p.getIndices().getArray():[...Array(p.getAttribute(sem[0]).getCount()).keys()];
  const v=i=>A.map((x,k)=>Array.from(x.subarray(i*W[k],(i+1)*W[k])).join(',')).join('|'); const T=[];
  for (let i=0;i+2<I.length;i+=3){ const t=[v(I[i]),v(I[i+1]),v(I[i+2])], r=[t, [t[1],t[2],t[0]], [t[2],t[0],t[1]]].map(x=>x.join('#')).sort()[0]; T.push(r); }
  T.sort(); return crypto.createHash('md5').update(T.join('\n')).digest('hex'); };
let n=0, vor=0, nach=0, fehl=[];
for (const f of fs.readdirSync(SRC).filter(f=>f.endsWith('.glb')).sort()){
  const nm=f.slice(0,-4), b=fs.readFileSync(SRC+'/'+f), h=crypto.createHash('md5').update(b).digest('hex');
  if (!process.env.ALLE && L[nm]===h && fs.existsSync(OUT+'/'+f)) continue;
  try{ const J=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)).toString()); if (J.extras){ delete L[nm]; try{ fs.unlinkSync(OUT+'/'+f); }catch(e){} console.log('ausgelassen (Wurzel-extras)', nm); continue; }
    const doc=await io.readBinary(new Uint8Array(b)); await doc.transform(reorder({encoder:MeshoptEncoder, target:'size'})); doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.QUANTIZE});
    const o=await io.writeBinary(doc);
    const a=prims(await io.readBinary(new Uint8Array(b))), c=prims(await io.readBinary(o)); let ok=a.length===c.length;
    for (let i=0;ok&&i<a.length;i++){ const p=a[i], q=c[i]; ok=p.getMode()===q.getMode() && p.getMaterial()?.getName()===q.getMaterial()?.getName() && p.listSemantics().join()===q.listSemantics().join() && triSet(p)===triSet(q); }
    const gzA=zlib.gzipSync(b).length, gzB=zlib.gzipSync(o).length;
    if (!ok || gzB>gzA*0.95){ fehl.push(nm+(ok?' (nicht kleiner)':' (ungleich)')); delete L[nm]; try{ fs.unlinkSync(OUT+'/'+f); }catch(e){} continue; }
    fs.writeFileSync(OUT+'/'+f,o); L[nm]=h; n++; vor+=gzA; nach+=gzB; console.log('MO', nm, 'gzip', gzA, '->', gzB);
  }catch(e){ fehl.push(nm+' '+String(e.message||e).slice(0,80)); } }
for (const k of Object.keys(L)) if (!fs.existsSync(SRC+'/'+k+'.glb')){ delete L[k]; try{ fs.unlinkSync(OUT+'/'+k+'.glb'); }catch(e){} }
fs.writeFileSync(LF, JSON.stringify(L,null,0).replace(/,"/g,',\n"'));
console.log('fertig', n, 'neu gepackt,', (vor/1048576).toFixed(1), '->', (nach/1048576).toFixed(1), 'MB gzip; nicht gepackt:', fehl.join('; ')||'keine');
