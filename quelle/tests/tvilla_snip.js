// 0.111.0 Villen Sonneninsel: Schnipsel für sitzung.js (W=insel node sitzung.js; cp tvilla_snip.js /tmp/sess/in/x.js).
// Liefert Lageplan (Station, Seite, Entwurf, Zauntyp), Dreiecke, und prüft jedes Villen-Netz: keine Ecke auf der Fahrbahn (min. Abstand zur Achse), keine im See/Meer,
// kein wilder Baum, Fels oder Zaunfeld im Grundstück (baumIn), alte Hofhäuser weg. Alt: PRE="localStorage.setItem('hicoreRide.vla','alt')" oder PRE='window.OLD_VLA=1'.
// Bild: window._camFix=[x,y,z,zx,zy,zz] setzen und {shot:'datei.jpg',wait:25} zurückgeben; Entwürfe ohne Spiel: python3 werkzeuge/ringbau_bild.py insel bild.png 200 14 62 (TGT=x,z).
(()=>{ const r={on:VLA.on, st:VLA.st, hp:(window.HOUSE_PTS||[]).length};
 r.lots=VLA.lots.map(l=>({d:Math.round(l.d), side:l.side, k:l.k, sg:l.sg, st:l.st, W:l.W, D:+l.D.toFixed(1), sc:+l.sc.toFixed(2), x:Math.round(l.cx), z:Math.round(l.cz)}));
 let bad=[], n=0, cott=0, baumIn=0; worldGroup.traverse(o=>{ if (o.isInstancedMesh && /cottage/.test(o.name||'')) cott+=o.count; if (!/^villa_/.test(o.name)) return; n++; const P=o.geometry.attributes.position; let mn=1e9, wet=0;
   for (let i=0;i<P.count;i+=5){ const x=P.getX(i), z=P.getZ(i), d=roadD(x,z); if (d<mn) mn=d; if (inPond(x,z,0) || terrainH(x,z)<minY-1.7) wet++; } if (mn<(WORLD.roadW||7)/2 || wet) bad.push([o.name,+mn.toFixed(2),wet]); });
 const M=new THREE.Matrix4(); worldGroup.traverse(o=>{ if (!o.isInstancedMesh || /busch_blumen/.test(o.name||'')) return; for (let i=0;i<o.count;i+=1){ o.getMatrixAt(i,M); const x=M.elements[12], z=M.elements[14]; if (x===0 && z===0) continue; for (const l of VLA.lots){ const [u,v]=vlaUV(l,x,z); if (u>l.hb[0] && u<l.hb[1] && v>l.hb[2] && v<l.hb[3]){ baumIn++; break; } } } });
 r.bad=bad; r.netze=n; r.hofhaeuser=cott; r.imHaus=baumIn; return r; })()
