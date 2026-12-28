// 0.408.0 zweiter Start, mit tbuch_pre.js: 900 Bilder fahren, beenden, neu starten. Danach lädt die Seite neu; Ergebnis mit tgfs_nach_snip.js holen
(async()=>{ const W=t=>new Promise(r=>setTimeout(r,t)); const f=gfsFrei; $('simW').value=180; for (let i=0;i<900;i++){ __STEP(1,33.3); if (i%10===0) await W(1); }
 const v={km:S.dist/1000, mb:gspEst().sum, tl:GFS.l.length}; gfsFrei=function(){ const t=performance.now(), n=f(); if (n) localStorage.setItem('__frei',JSON.stringify({n,ms:performance.now()-t,v,at:Date.now()})); return n; };
 endRide(); $('summary').style.display='none'; setTimeout(()=>$('bSim').onclick(),300); return v; })()
