// 0.127.0 Menükachel der gebauten Welt + Länge/Hm der Standardrunde messen. In sitzung.js (W=insel|elbe|huegel|pass|dolo). Ergebnis: {id, km, up, jpg(dataURL)} → werkzeuge/wthumb_save.py
(()=>{ const W=440, H=224, cv=document.createElement('canvas'); cv.width=W; cv.height=H; const g=cv.getContext('2d');
  let up=0; for (let i=1;i<=pts.length;i++){ const a=pts[i-1], b=pts[i%pts.length]; if (b.y>a.y) up+=b.y-a.y; }
  const roads=WORLD.graph?GN.d.edges.map(E=>E.P):wmapRoads().slice(1), main=pts;
  let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9; main.forEach(p=>{ x0=Math.min(x0,p.x); x1=Math.max(x1,p.x); z0=Math.min(z0,p.z); z1=Math.max(z1,p.z); });
  if (!WORLD.graph) roads.forEach(P=>P.forEach(p=>{ x0=Math.min(x0,p.x); x1=Math.max(x1,p.x); z0=Math.min(z0,p.z); z1=Math.max(z1,p.z); }));
  const s=Math.min(W/(x1-x0),H/(z1-z0))*(WORLD.graph?0.9:0.72), cx=(x0+x1)/2, cz=(z0+z1)/2;
  g.fillStyle=WORLD.terrain==='island'?'#2f78b8':'#3d6b3a'; g.fillRect(0,0,W,H); g.save(); g.setTransform(s,0,0,s,W/2-cx*s,H/2-cz*s); g.imageSmoothingEnabled=true;
  if (WORLD.graph){ const S2=window.DLSAT; if (S2) [S2.f,S2.n].forEach(I=>{ if (I&&I.im) g.drawImage(I.im, I.x0, I.z0, I.w*I.c, I.h*I.c); }); }
  else { const B=wmapBase(); g.drawImage(B.cv, B.x0-B.c/2, B.z0-B.c/2, B.w+B.c, B.h+B.c); }
  g.lineJoin='round'; g.lineCap='round';
  g.strokeStyle=WORLD.graph?'rgba(240,236,224,.85)':'#efe8d6'; g.lineWidth=(WORLD.graph?1.3:2.2)/s; roads.forEach(P=>{ g.beginPath(); P.forEach((q,i)=>i?g.lineTo(q.x,q.z):g.moveTo(q.x,q.z)); g.stroke(); });
  g.beginPath(); main.forEach((q,i)=>i?g.lineTo(q.x,q.z):g.moveTo(q.x,q.z)); g.closePath(); g.strokeStyle='rgba(0,0,0,.45)'; g.lineWidth=6/s; g.stroke(); g.strokeStyle='#ff7a1a'; g.lineWidth=3.6/s; g.stroke();
  g.restore();
  return {id:WORLD.id, km:+(L/1000).toFixed(2), up:Math.round(up), xr:XR.length, jpg:cv.toDataURL('image/jpeg',0.86)}; })()
