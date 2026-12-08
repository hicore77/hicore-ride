// 0.128.2 Menükachel der gebauten Welt im gezeichneten Zittau-Stil (Heiko 08.12.: alle gezeichnet statt Satellit) + Länge/Hm. In sitzung.js (W=insel|elbe|huegel|pass|dolo), nach BEREIT kopieren. Ergebnis → werkzeuge/wthumb_save.py
(()=>{ const W=440, H=224, cv=document.createElement('canvas'); cv.width=W; cv.height=H; const g=cv.getContext('2d');
  let up=0; for (let i=1;i<=pts.length;i++){ const a=pts[i-1], b=pts[i%pts.length]; if (b.y>a.y) up+=b.y-a.y; }
  const gr=!!WORLD.graph, roads=gr?GN.d.edges.map(E=>E.P):wmapRoads().slice(1), main=WORLD.id==='zittau'?[].concat(...GN.d.loop.map(([e,dir])=>{ const P=GN.d.edges[e].P; return dir?P.slice().reverse():P; })):pts;
  let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9; const ext=p=>{ x0=Math.min(x0,p.x); x1=Math.max(x1,p.x); z0=Math.min(z0,p.z); z1=Math.max(z1,p.z); }; main.forEach(ext); if (WORLD.id==='zittau' || !gr) roads.forEach(P=>P.forEach(ext));
  const s=Math.min(W/(x1-x0),H/(z1-z0))*(gr?0.92:0.72), cx=(x0+x1)/2, cz=(z0+z1)/2, WX=i=>cx+(i-W/2)/s, WZ=j=>cz+(j-H/2)/s;
  /* Flächen wie in der Zittau-Kachel: Wiese #5d7a4a, Wald #3f6332, Wasser #3d8fc9 */
  const wy=wmapWaterY(WORLD), see=SEE&&SEE.w===WORLD?SEE:null, im=g.createImageData(W,H), d=im.data, C={l:[93,122,74], f:[63,99,50], w:[61,143,201], r:[150,146,132]};
  /* 0.128.2 (Heiko: „die gezeichneten können ja mit Höhenprofil sein“): Schummerung (Licht aus Nordwest) + Höhenstufen heller */
  const HG=new Float32Array(W*H); let lo=1e9, hi=-1e9; for (let j=0;j<H;j++) for (let i=0;i<W;i++){ const x=WX(i+0.5), z=WZ(j+0.5), h=gr?gdemH(x,z):terrainH(x,z); HG[j*W+i]=h; if (h>wy){ lo=Math.min(lo,h); hi=Math.max(hi,h); } }
  if (gr && GN.dem){ const D=GN.dem; for (let j=0;j<H;j++) for (let i=0;i<W;i++){ const x=WX(i+0.5), z=WZ(j+0.5); if (x<D.x0||z<D.z0||x>D.x0+D.cell*(D.nx-1)||z>D.z0+D.cell*(D.nz-1)) HG[j*W+i]=NaN; } }   /* außerhalb des Höhenmodells flach */
  if (!gr){ const tmp=new Float32Array(W*H), R=4; for (let it=0;it<2;it++){ for (let j=0;j<H;j++) for (let i=0;i<W;i++){ let a=0,n=0; for (let o=-R;o<=R;o++){ const ii=i+o; if (ii>=0&&ii<W){ a+=HG[j*W+ii]; n++; } } tmp[j*W+i]=a/n; } for (let j=0;j<H;j++) for (let i=0;i<W;i++){ let a=0,n=0; for (let o=-R;o<=R;o++){ const jj=j+o; if (jj>=0&&jj<H){ a+=tmp[jj*W+i]; n++; } } HG[j*W+i]=a/n; } } }   /* Kleinrauschen der Formelwelten glätten, sonst Streifen */
  const px=1/s, rg=Math.max(30,hi-lo);
  for (let j=0;j<H;j++) for (let i=0;i<W;i++){ const x=WX(i+0.5), z=WZ(j+0.5); let k='l';
    if (gr){ const lc=gnLC(x,z); k=lc===5?'w':gnForest(x,z)?'f':(lc===6||lc===9)?'r':'l'; }
    else { const h=terrainH(x,z); let wet=h<wy; if (!wet && see){ const dx=x-see.x, dz=z-see.z; if (dx*dx+dz*dz<see.R2 && h<see.y-0.15) wet=true; } k=wet?'w':(LU&&landUse(x,z).t===6)?'f':'l'; }
    const c=C[k], o=(j*W+i)*4; let f=1, add=0;
    if (k!=='w' && HG[j*W+i]===HG[j*W+i]){ const hx=HG[j*W+Math.min(W-1,i+1)]-HG[j*W+Math.max(0,i-1)], hz=HG[Math.min(H-1,j+1)*W+i]-HG[Math.max(0,j-1)*W+i]; f=(hx===hx&&hz===hz)?clamp(1-(hx+hz)/(2*px)*(WORLD.id==='zittau'?1.0:0.55),0.62,1.32):1; add=clamp((HG[j*W+i]-lo)/rg,0,1)*34; }
    d[o]=clamp(c[0]*f+add,0,255); d[o+1]=clamp(c[1]*f+add*0.9,0,255); d[o+2]=clamp(c[2]*f+add*0.75,0,255); d[o+3]=255; }
  g.putImageData(im,0,0); g.save(); g.setTransform(s,0,0,s,W/2-cx*s,H/2-cz*s); g.lineJoin='round'; g.lineCap='round';
  if (!gr && WORLD.terrain==='sandstone') SANDR.forEach(r=>{ g.beginPath(); g.ellipse(r.x,r.z,Math.max(1.5/s,r.r*(r.e||1)),Math.max(1.5/s,r.r),-(r.hd||0),0,7); g.fillStyle='#c9b8a0'; g.fill(); });
  g.strokeStyle='#e8e2d0'; g.lineWidth=(gr?2.4:2.4)/s; roads.forEach(P=>{ g.beginPath(); P.forEach((q,i)=>i?g.lineTo(q.x,q.z):g.moveTo(q.x,q.z)); g.stroke(); });
  g.beginPath(); main.forEach((q,i)=>i?g.lineTo(q.x,q.z):g.moveTo(q.x,q.z)); g.closePath(); g.strokeStyle='#ff7a1a'; g.lineWidth=4.8/s; g.stroke();
  g.restore();
  return {id:WORLD.id, km:+(L/1000).toFixed(2), up:Math.round(up), xr:XR.length, jpg:cv.toDataURL('image/jpeg',0.9)}; })()
