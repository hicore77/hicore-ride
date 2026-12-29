// 0.484.0 Schatten des eigenen Fahrers (FSH): nach thalt_lib_snip.js in einer thalt.js-Sitzung laden (Aufruf in docs/TESTS.md). Graue Prüfebene unter dem Rad, Fahrer rückt in 14-cm-Schritten vor (Stelle 1500 m: gerade; bei 900 m weicht das Rad seit 0.480.0 aus, dann zählt die Lenkbewegung mit), Kamera fährt mit:
// gezählt werden Bildpunkte, die sich im Schatten von Bild zu Bild ändern (mittag: Soll unter 20, mit window.OLD_FSH=1 um 900), dazu Zeichenaufrufe/Dreiecke im Schattendurchlauf (haupt Schattenkarte = schatten, Fahrerfeld = andere; Summe soll gleich bleiben).
(async()=>{ const r={}, im={}; GFXR.lastF=performance.now()+1e9; window._camFix=null; ATMO.tod='mittag'; ATMO.apply();
 const g=new THREE.PlaneGeometry(60,60); g.rotateX(-Math.PI/2); const m=new THREE.MeshLambertMaterial({color:0x777777}); m.userData.noSnow=true; m.userData.noStd=true; const P=new THREE.Mesh(g,m); P.receiveShadow=true; P.frustumCulled=false; scene.add(P);
 const setz=()=>{ const e=me.g.matrixWorld.elements; P.position.set(me.g.position.x,me.g.position.y+0.012,me.g.position.z); const f=new THREE.Vector3(e[8],e[9],e[10]).normalize(), n=new THREE.Vector3(0,1,0).addScaledVector(f,-f.y).normalize(); P.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),n); P.updateMatrixWorld(); };
 const c=document.createElement('canvas'), W=renderer.domElement.width, H=renderer.domElement.height; c.width=W; c.height=H; const x=c.getContext('2d',{willReadFrequently:true}), kopie=()=>{ x.drawImage(renderer.domElement,0,0); return x.getImageData(0,0,W,H).data; };
 __ride(1500,6); for (let i=0;i<30;i++) __STEP(1); setz(); const l=Math.hypot(SUN_DIR.x,SUN_DIR.z), sx=-SUN_DIR.x/l, sz=-SUN_DIR.z/l;
 for (const [t,k,hh] of [['mittag',0.7,4.2],['abend',5,7]]){ ATMO.tod=t; ATMO.apply(); const cam=()=>{ const p=me.g.position; window._camFix=[p.x+sx*k-sz*0.01,p.y+hh,p.z+sz*k+sx*2.4,p.x+sx*k,p.y,p.z+sz*k]; };
  for (let i=0;i<6;i++){ cam(); setz(); __STEP(1); await new Promise(q=>setTimeout(q,100)); }
  /* nur Fahrerschatten: Bild mit minus ohne Fahrer im Schatten (Rad selbst ausgeblendet per Ebene) */
  const nur=()=>{ const L=[]; scene.traverse(o=>{ if (o.isMesh && o.castShadow){ let q=o, ich=false; while(q){ if (q===me.g) ich=true; q=q.parent; } if (!ich) L.push(o); } }); return L; }; const L0=nur(); L0.forEach(o=>o.castShadow=false);
  let v=null, D=[]; const [y0,y1,x0,x1]=t==='mittag'?[0.42,0.58,0.40,0.60]:[0.12,0.98,0.2,0.8]; for (let i=0;i<9;i++){ S.dist=1500+i*0.137; __STEP(1); setz(); cam(); __STEP(1); const a=kopie(); if (i<3) im['q_'+t+i]=renderer.domElement.toDataURL('image/jpeg',0.93); if (v){ let b=0; for (let yy=Math.floor(y0*H);yy<y1*H;yy++) for (let xx=Math.floor(x0*W);xx<x1*W;xx++){ const q=(yy*W+xx)*4; if (Math.abs(a[q+1]-v[q+1])>10) b++; } D.push(b); } v=a; }
  r[t]=D; L0.forEach(o=>o.castShadow=true); }
 scene.remove(P); window._camFix=null; ATMO.tod='abend'; ATMO.apply(); __ride(900,4);
 const z=__stat(1), su=a=>[a.length,Math.round(a.reduce((s,q)=>s+q[3],0))]; r.stat={schatten:su(z.sh),haupt:su(z.main),andere:su(z.other)};
 { const s=sun.shadow, t=[]; for (let i=0;i<14;i++){ s.autoUpdate=i%2===0; s.needsUpdate=false; const t0=performance.now(); __STEP(1); t.push(performance.now()-t0); } s.autoUpdate=true; r.ms_mit=t.filter((v,i)=>i%2===0).map(Math.round); r.ms_ohne=t.filter((v,i)=>i%2).map(Math.round); }
 r.fsh=[FSH.k,FSH.H,FSH.st.ms]; r.imgs=im; return r; })()
