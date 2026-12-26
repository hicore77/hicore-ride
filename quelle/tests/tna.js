// 0.290.0 Alltagsfiguren Herkunft: Auswahl je Weltstart (altSet) neu/alt auf der Sonneninsel, ob Figuren mit 'na' dabei sind und laden.
// Aufruf: node tna.js   (PRE='window.OLD_ALTNA=1' = ganz alt). Bilder: tna_bild.js
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:800,height:450}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(PRE=>{ window.ALTNA_NEU=1; if (PRE) eval(PRE); }, process.env.PRE||'');
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='insel'; buildWorld(WORLDS.find(w=>w.id==='insel')); builtWorld='insel'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 const r=await p.evaluate(async()=>{ const o={}; ALT.fset=null; o.mode=altNaMode(); o.neu=altSet().big.filter(f=>(ALT_NFI[f]||[])[3]==='na'); o.nBig=altSet().big.length;
   const picks={}; for (let i=0;i<400;i++){ const f=altPickFig(); picks[f]=(picks[f]||0)+1; } o.pickNa=Object.keys(picks).filter(f=>(ALT_NFI[f]||[])[3]==='na').map(f=>f+':'+picks[f]);
   o.geladen=await Promise.all(o.neu.map(f=>new Promise(res=>{ const t=setTimeout(()=>res(f+':timeout'),60000); WALK.make(W=>{ clearTimeout(t); res(f+':ok '+Object.keys(W.R.B||{}).length+' Knochen'); }, {fig:f, idle:true}); })));
   localStorage.setItem('hicoreRide.altna','alt'); window.ALTNA_NEU=0; ALT.fset=null; o.alt=altSet().big.filter(f=>(ALT_NFI[f]||[])[3]==='na'); o.altN=altSet().big.length; localStorage.removeItem('hicoreRide.altna'); return o; });
 console.log(JSON.stringify(r)); console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
