/* 0.140.0 Fahrt-Simulation für den Kachel-Verwalter: Kamera fährt in Bildschritten (0,5 m/Bild = 108 km/h bei 60 FPS) eine Strecke ab, ZK.step je Bild.
   Ergebnis: kürzeste Entfernung, in der eine Kachel erschien (soll > 3 km), längste Zeitscheibe, Zahl Bau/Weg. Aufruf in sitzung.js; Strecke in window.ZKF=[[x,z],…] */
(()=>{ const W=window.ZKF||[[3941,-5778],[-1500,-3500],[-6000,-3000],[1000,1500],[3941,-5778]], cam={x:W[0][0],z:W[0][1]}; ZK.px=ZK.pz=1e9; ZK.sync(cam);
 const st0=Object.assign({},ZK.st); ZK.st.mx=0; let minD=1e9, nAdd=0, fr=0; const MK={}; const add0=ZK.grp.add.bind(ZK.grp); const tB=performance.now();
 ZK.grp.add=function(o){ let c=null; for (const K of ZK.kinds) for (const q of K.cells.values()) if (q.ng===o||q.g===o) c=q; if (c){ const d=zkD(c,cam.x,cam.z); if (d<minD) minD=d; nAdd++; MK[c.K.name]=Math.min(MK[c.K.name]||1e9, Math.round(d)); } return add0(o); };
 try{ for (let s=1;s<W.length;s++){ const [ax,az]=W[s-1], [bx,bz]=W[s], L=Math.hypot(bx-ax,bz-az), n=Math.ceil(L/0.5); for (let i=1;i<=n;i++){ cam.x=ax+(bx-ax)*i/n; cam.z=az+(bz-az)*i/n; ZK.step(cam); fr++; } } }
 finally{ ZK.grp.add=add0; }
 /* am Ende: alles im Umkreis rin gebaut? */ let fehlt=0; ZK.kinds.forEach(K=>K.cells.forEach(c=>{ if (!c.g && zkD(c,cam.x,cam.z)<K.rin-200) fehlt++; }));
 let lang=ZK.st.lang-(st0.lang||0); return {lang12ms:lang, bilder:fr, ms:Math.round(performance.now()-tB), erschienenAb_m:Math.round(minD), jeArt_m:MK, neu:nAdd, gebaut:ZK.st.bau-st0.bau, weg:ZK.st.weg-st0.weg, laengsteScheibe_ms:+ZK.st.mx.toFixed(1), fehltAmEnde:fehlt, info:ZK.info()}; })()
