/* Prüfschnipsel Paket 10 (Modul BTD): Heuballen, Teiche, Bögen, Schilder, Tonnen, Dampfer.
   Läuft in einer thalt.js-Sitzung. Soll: warte = 0, fehler leer, strasse = {} (nichts unter 2,6 m Höhe über der Fahrbahn), nan = 0.
   Je Objektart: Dreiecke x Stück und Zeichenaufrufe. Alt: window.OLD_BTD */
(async()=>{ const o={welt:WORLD.id,fehler:[],strasse:{},nan:0,art:{}}; for (let i=0;i<40 && (i<4 || BTD.wart.length);i++){ __STEP(2); await new Promise(r=>setTimeout(r,60)); }
 o.warte=BTD.wart.length; o.st=BTD.st; o.ufer=BTD.P.length; const V=new THREE.Vector3(), M4=new THREE.Matrix4(), hw=(WORLD.roadW||7)/2; scene.updateMatrixWorld(true);
 const netz=!!WORLD.graph, auf=(x,z)=>{ if (netz){ const r=zgRoadAt(x,z); return !!r && Math.hypot(x-r.x,z-r.z)<r.w/2-0.05; } const c=courseNear(x,z,24); return c.i>=0 && c.d<hw-0.05; };
 scene.traverse(m=>{ const n=m.name||''; if (!/^btd_/.test(n) || !m.geometry) return; const a=m.geometry.attributes.position, t=(m.geometry.index?m.geometry.index.count:a.count)/3, q=o.art[n]=o.art[n]||{netze:0,stueck:0,dreiecke:0}; q.netze++; q.stueck+=m.isInstancedMesh?m.count:1; q.dreiecke+=t*(m.isInstancedMesh?m.count:1);
  for (let i=0;i<a.array.length;i++) if (!isFinite(a.array[i])){ o.nan++; break; } if (/teich|ufer/.test(n)) return;
  const pruef=()=>{ if (V.y-groundAt(V.x,V.z)>(n==='btd_ziel'?1.4:2.6)) return;   /* Zielbögen sind halbrund */  if (auf(V.x,V.z)) o.strasse[n]=(o.strasse[n]||0)+1; };
  if (m.isInstancedMesh) for (let i=0;i<m.count;i++){ m.getMatrixAt(i,M4); V.setFromMatrixPosition(M4).applyMatrix4(m.matrixWorld); pruef(); } else for (let i=0,s=Math.max(1,Math.floor(a.count/1500));i<a.count;i+=s){ V.fromBufferAttribute(a,i).applyMatrix4(m.matrixWorld); pruef(); } });
 return o; })()
