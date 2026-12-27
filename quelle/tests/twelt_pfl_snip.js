// 0.333.0 Wegrandpflanzen je Welt (nach thalt_lib_snip.js laden): fährt Streckenmeter an (window.__PD oder 4 Stellen der Runde), liefert Pflanzen, Arten, Lebensräume, Dreiecke, Rechenzeit und Bilder.
// boden = Höhe der Pflanzen über der sichtbaren Oberfläche in m (Median, größte Abweichung), Soll nahe 0. alt = kein Eintrag (window.OLD_WRPWELT=1)
(async()=>{ const W=ms=>new Promise(r=>setTimeout(r,ms)), out={welt:WORLD.id, jz:wrpSeason(), an:wrpOn(WORLD), arten:(WRP.K||[]).length, st:null, p:[], imgs:{}};
 /* Schritte ohne Zeichnen: viel schneller als __STEP in der Cloud */
 const dry=n=>{ const R=renderer, r=R.render; R.render=()=>{}; try{ __STEP(n); } finally{ R.render=r; } };
 const DD=window.__PD||[0.08,0.33,0.58,0.83].map(f=>Math.round(L*f));
 for (const d of DD){ window._camFix=null; S.dist=d; S.dir=1; S.paused=false; meP.v=0; snapCam=true; dry(40); for (let i=0;i<5;i++){ await W(600); dry(25); }
  __view(__road(d,4,1.7,-0.6,14),1); await W(900); __STEP(1); out.imgs['pfl_'+WORLD.id+'_'+d]=__pic(0.9);
  const p=posAt(d), ar={}, ms=[]; let nah=0; const near=[]; for (const f of (WRP.F||[])) for (const q of f.L){ const e=Math.hypot(q.x-p.x,q.z-p.z); if (e<60){ nah++; ar[q.k]=(ar[q.k]||0)+1; near.push(q); } }
  scene.traverse(o=>{ if (!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh||!o.visible||!o.geometry||!o.geometry.attributes.position||o.geometry.isInstancedBufferGeometry) return; if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); const b=o.geometry.boundingSphere.clone().applyMatrix4(o.matrixWorld); if (Math.hypot(b.center.x-p.x,b.center.z-p.z)<b.radius+70) ms.push(o); });
  const rc=new THREE.Raycaster(), D=[]; for (let i=0;i<near.length;i+=Math.max(1,Math.floor(near.length/40))){ const q=near[i]; rc.set(new THREE.Vector3(q.x,q.y+2.5,q.z),new THREE.Vector3(0,-1,0)); rc.far=5; const h=[]; for (const m of ms) try{ m.raycast(rc,h); }catch(e){} if (h.length){ h.sort((a,b)=>a.distance-b.distance); D.push(q.y-h[0].point.y); } }
  D.sort((a,b)=>a-b); out.p.push({d, nah, arten:ar, leb:{...WRW.leb}, dreiecke:WRP.st.dreiecke, boden:D.length?[+D[D.length>>1].toFixed(3),+D[0].toFixed(2),+D[D.length-1].toFixed(2)]:null}); }
 out.st={bloecke:WRP.st.bloecke, libMs:WRP.st.libMs, kb:WRP.st.kb, gen:{...WRW.st}, pflanzen:WRP.n}; return out; })()
