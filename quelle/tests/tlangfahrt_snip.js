/* 0.153.0 Lange Fahrt Zittau → B178 → Löbau → Görlitz → Bautzen mit der Kamera (Kacheln laden wie beim Fahren), alle 1,5 km Heap nach GC. Aufruf: GC=1 node sitzung.js, Schnipsel nach BEREIT. */
(async()=>{ const W=window.LANGW||[[3941,-5778],[557,-12939],[-3718,-20797],[-5150,-27726],[2000,-31000],[10000,-33000],[17430,-34250],[5000,-38000],[-8000,-38000],[-22485,-36736]];
 const pts=[]; for (let s=1;s<W.length;s++){ const [ax,az]=W[s-1],[bx,bz]=W[s], L=Math.hypot(bx-ax,bz-az), n=Math.max(1,Math.round(L/1500)); for (let i=(s===1?0:1);i<=n;i++) pts.push([ax+(bx-ax)*i/n, az+(bz-az)*i/n]); }
 const wait=ms=>new Promise(r=>setTimeout(r,ms)); const out=[]; let km=0, prev=pts[0];
 for (let k=0;k<pts.length;k++){ const [x,z]=pts[k]; km+=Math.hypot(x-prev[0],z-prev[1])/1000; prev=pts[k]; const nx=pts[Math.min(k+1,pts.length-1)], dx=nx[0]-x, dz=nx[1]-z, l=Math.hypot(dx,dz)||1, y=gdemH(x,z);
   window.camAbs=[x,y+3,z,x+dx/l*50,y+1,z+dz/l*50]; const f0=FRC, t0=performance.now(); while ((FRC<f0+25 || GT.job || (GT.wk||'')) && performance.now()-t0<12000) await wait(200);
   for (let g=0;g<2;g++){ gc(); await wait(100); } let xc=0; if (XH&&XH.rc) xc=XH.rc.size; out.push([+km.toFixed(1), Math.round(performance.memory.usedJSHeapSize/1e6), GT.tiles?GT.tiles.size:0, GT.bi?GT.bi.size:0, xc, RG.side?RG.side.C.size:0, Math.round(performance.now()-t0)]); console.log('## '+JSON.stringify(out[out.length-1])); }
 return {spalten:['km','heapMB','gtKacheln','hausZellen','xhZellen','rgSideKacheln','ms'], out}; })()
