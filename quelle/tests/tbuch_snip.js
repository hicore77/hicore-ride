// 0.406.0, mit tbuch_pre.js
// 18.000 Bilder Fahrt mit echten Einstellungen (nur Zeichenbefehle übersprungen): Verlauf der nachgebauten Buchführung
(async()=>{ const W=t=>new Promise(r=>setTimeout(r,t)), V=window.__V, o={ver:HR_VER,alt:!!window.OLD_TXR,r:[]}; __ride(300,4); S.dist=300; let mx=0; const T=performance.now();
 for (let i=1;i<=18000;i++){ S.dist+=0.24; __STEP(1); if (i%20===0) await W(0); if (i%60===0){ const b=V.bytes()/1048576; if (b>mx) mx=b; if (i%1500===0){ o.r.push([i,+(S.dist/1000).toFixed(2),+b.toFixed(1),+mx.toFixed(1),V.v.size]); console.warn('ETAPPE '+JSON.stringify(o.r[o.r.length-1])+' '+((performance.now()-T)/1000).toFixed(0)+' s'); } } }
 o.max=+mx.toFixed(1); o.info=window.OLD_TXR?'':txrInfo(); o.aus=TXR.off; o.fehler=(window._gpuEL||[]).slice(0,5); o.wg=window.__WG?window.__WG.err.slice(0,5):null; return o; })()
