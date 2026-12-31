// 0.39.0 Zittau-Texturen komprimiert: Farbtexturen aus allen GLB-Modellen und einige Bilddateien als KTX2 (UASTC) ablegen.
// Einmalig: cd quelle/werkzeuge/ktx && npm i
// Aufruf:   node ktx_glb.mjs            (alle, schon vorhandene Dateien werden übersprungen)
//           node ktx_glb.mjs 4          (4 Prozesse parallel, je ca. 25 s pro 1024er-Bild)
// Ergebnis: quelle/ktx/z/<schluessel>.ktx2 und quelle/ktx/z/liste.json { schluessel: {w,h,quelle} }.
//  - GLB-Bilder: Schlüssel 'g<Bytes>_<FNV-1a 32 hex>' über die JPG/PNG-Bytes im GLB. Das Spiel rechnet beim Laden denselben Schlüssel
//    (GLTFLoader-Erweiterung) und nimmt die KTX2-Datei statt des JPG. Gleiche Bilder in mehreren GLB (FKK-Figuren) gibt es so nur einmal.
//    Nur Bilder, die ausschließlich als Farbe (baseColor/emissive) dienen; Normalen-/Rauheitskarten bleiben JPG.
//  - Dateien: Schlüssel 'f_<name>' (Wegeatlas, Trikots, Haut des Fahrers, Sandsteinfoto).
import { encodeToKTX2 } from 'ktx2-encoder';
import jpeg from 'jpeg-js';
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { spawn } from 'child_process';
const HERE=path.dirname(fileURLToPath(import.meta.url)), Q=process.env.QUELLE||path.resolve(HERE,'..','..'), OUT=Q+'/ktx/z';
fs.mkdirSync(OUT,{recursive:true});
const fnv=b=>{ let h=0x811c9dc5; for (let i=0;i<b.length;i++){ h^=b[i]; h=Math.imul(h,0x01000193)>>>0; } return h.toString(16).padStart(8,'0'); };
const jobs=[], seen=new Set();
/* Ausnahmen: Modelle im Zittau-Objekt-Atlas (ZA.names im Spiel) werden in eine Leinwand gemalt, brauchen also das Bild selbst */
const SKIP=new Set(['bank','schild_holz','fels_1','zs_schaufelrad','zs_muschel','zs_wohnmobil','zs_wohnwagen','zs_zelt1','zs_zelt2','zs_frau_liegt','zs_mann_liegt','zs_mann_steht','zs_frau_steht','zs_paar',
  'zs_fkk_frau_liegt','zs_fkk_frau_bauch','zs_fkk_frau_sitzt','zs_fkk_frau_steht','zs_fkk_mann_liegt','zs_fkk_mann_sitzt','zs_fkk_mann_steht','zs_fkk_paar','zs_oben_liegt','zs_oben_bauch','zs_oben_sitzt']);
/* Fahrzeuge im Verkehr lesen Bildpunkte (Lackfarbe, Rücklichter): dort zusätzlich ein kleines Bild (256 px) für die CPU, px:1 */
const PX=/^(veh_|polizeiauto|auto_rot|jeep)/;
/* 0.311.0 Menschen und Tiere (0,5 bis 2 m groß im Bild) als ETC1S: halb so viel Grafikspeicher wie UASTC und Dateien fast so klein wie die JPG */
const ETC=/figuren_mo\/|props\/(fuchs|wildschwein|frischling|mdrescher|elch|hirschkuh|konik|kuhbraun|wisent|kranich)\.glb$/;
const glbs=[...fs.readdirSync(Q+'/figuren_mo').filter(f=>f.endsWith('.glb')).sort().map(f=>Q+'/figuren_mo/'+f), ...fs.readdirSync(Q+'/props').filter(f=>f.endsWith('.glb')).sort().map(f=>Q+'/props/'+f), Q+'/rider.glb', Q+'/bframe/frame.glb'].filter(f=>fs.existsSync(f));
for (const f of glbs){ const nm=path.basename(f,'.glb'); if (SKIP.has(nm)) continue; const b=fs.readFileSync(f), jl=b.readUInt32LE(12), J=JSON.parse(b.slice(20,20+jl)), bin=20+jl+8;
  const use={}; const mark=(ti,kind)=>{ if (ti==null) return; const t=(J.textures||[])[ti]; if (!t || t.source==null) return; (use[t.source]=use[t.source]||new Set()).add(kind); };
  (J.materials||[]).forEach(m=>{ const p=m.pbrMetallicRoughness||{}; mark(p.baseColorTexture&&p.baseColorTexture.index,'farbe'); mark(m.emissiveTexture&&m.emissiveTexture.index,'farbe');
    mark(p.metallicRoughnessTexture&&p.metallicRoughnessTexture.index,'daten'); mark(m.normalTexture&&m.normalTexture.index,'daten'); mark(m.occlusionTexture&&m.occlusionTexture.index,'daten'); });
  (J.images||[]).forEach((im,i)=>{ if (im.bufferView==null || !use[i] || use[i].has('daten')) return; const bv=J.bufferViews[im.bufferView], o=bin+(bv.byteOffset||0), d=b.slice(o,o+bv.byteLength);
    const k='g'+d.length+'_'+fnv(d); if (seen.has(k)) return; seen.add(k); jobs.push({k, src:path.basename(f)+'#'+i, mime:im.mimeType, data:d, px:PX.test(nm), etc:ETC.test(f)}); }); }
const files=[['ways_atlas','texways/ways_atlas.jpg'],['rider_base','rtex/base2.jpg'],['sandfoto','texjpg/sandfoto.jpg',1]];   /* 1 = im Spiel mit flipY (Bild-Textur): beim Umwandeln spiegeln, KTX2 kann flipY nicht */
for (const f of fs.readdirSync(Q+'/jer').filter(f=>/^tex_.*\.jpg$/.test(f)).sort()) files.push(['jer_'+f.slice(4,-4),'jer/'+f]);
for (const [n,p,fl] of files) if (fs.existsSync(Q+'/'+p)) jobs.push({k:'f_'+n, src:p, mime:'image/jpeg', data:fs.readFileSync(Q+'/'+p), flip:!!fl});

const UASTC={isUASTC:true, uastcLDRQualityLevel:2, needSupercompression:true, enableRDO:true, rdoQualityLevel:1.0, generateMipmap:true, isKTX2File:true};
const ETC1S={isUASTC:false, qualityLevel:255, compressionLevel:2, needSupercompression:true, generateMipmap:true, isKTX2File:true};
const decode=async j=>{ if (j.mime==='image/png'){ const {PNG}=await import('pngjs').catch(()=>({})); if (!PNG) throw new Error('PNG: npm i pngjs'); const p=PNG.sync.read(j.data); return {data:new Uint8Array(p.data), width:p.width, height:p.height}; }
  const r=jpeg.decode(j.data,{useTArray:true, formatAsRGBA:true, maxMemoryUsageInMB:2048}); return {data:r.data, width:r.width, height:r.height}; };
const par=+process.argv[2]||1, part=process.env.KTX_PART;
if (part==null && par>1){ // Verteiler: Teilprozesse starten, danach Liste schreiben
  await Promise.all([...Array(par).keys()].map(i=>new Promise(res=>{ const c=spawn(process.execPath,[fileURLToPath(import.meta.url)],{env:{...process.env, KTX_PART:i+'/'+par}, stdio:['ignore','inherit','inherit']}); c.on('exit',res); })));
} else { const [pi,pn]=(part||'0/1').split('/').map(Number);
  for (let n=0;n<jobs.length;n++){ if (n%pn!==pi) continue; const j=jobs[n], fo=OUT+'/'+j.k+'.ktx2'; if (fs.existsSync(fo)) continue;
    const img=await decode(j), t0=Date.now(); const o=await encodeToKTX2(new Uint8Array(1),{...(j.etc?ETC1S:UASTC), isYFlip:!!j.flip, imageDecoder:async()=>img});
    fs.writeFileSync(fo+'.tmp',o); fs.renameSync(fo+'.tmp',fo); console.log('KTX', j.k, j.src, img.width+'x'+img.height, 'jpg', j.data.length, 'ktx2', o.length, (Date.now()-t0)+' ms'); }
  if (part!=null) process.exit(0); }
const L={}; try{ const A=JSON.parse(fs.readFileSync(OUT+'/liste.json')); for (const k in A) if (/^f_(hx|ez)_/.test(k)) L[k]=A[k]; }catch(e){}   /* Einträge aus ktx_haus.mjs und ktx_laub.mjs behalten */
for (const j of jobs){ const fo=OUT+'/'+j.k+'.ktx2'; if (!fs.existsSync(fo)) continue; const b=fs.readFileSync(fo); L[j.k]={w:b.readUInt32LE(20), h:b.readUInt32LE(24), src:j.src}; if (j.px) L[j.k].px=1; }
fs.writeFileSync(OUT+'/liste.json', JSON.stringify(L,null,0).replace(/\},/g,'},\n'));
console.log('fertig', Object.keys(L).length, 'von', jobs.length);
