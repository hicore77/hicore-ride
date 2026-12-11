// 0.196.0 Alltag im Dreiländereck mit Dorfprofilen: W=zittau WT=ms Fahrzeit, FIX=hunde (Profil erzwingen), OUT=bild. Gibt Profile der Orte und Zähler aus.
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:800,height:450}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if (m.type()==='warning' && /alltag|radler|katzen|spazier|dorf|winter/.test(m.text())) errs.push('W '+m.text()); });
 const W=process.env.W||'zittau';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(PRE=>{ if (PRE) eval(PRE); }, process.env.PRE||'');
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(([W,FIX])=>{ if (FIX) window.DORF_FIX=FIX; selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, [W,process.env.FIX||'']);
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 if (process.env.TOD) await p.evaluate(TOD=>{ ATMO.tod=TOD; ATMO.apply(); }, process.env.TOD);   // 0.217.0: TOD=abend|nacht (weniger Leute)
 const prof=await p.evaluate(()=>{ const L=mapOrte()||[]; const c={}; const ex=[]; L.forEach(o=>{ const q=dorfProf(o.n); const k=q.ks.join('+'); c[k]=(c[k]||0)+1; if (ex.length<12 && o.r>=2) ex.push(o.n+': '+k); }); return {n:L.length, c, ex, start:(dorfNow()||{}).ks}; });
 console.log(JSON.stringify(prof));
 await p.evaluate(()=>{ const fr=window.frame; window.__fr=fr; window.frame=function(){}; });
 const KM=+(process.env.KM||6), V=+(process.env.V||8), log=[]; let last=-1;
 const drive=async n=>p.evaluate(([n,V])=>{ let now=window.__now||performance.now(); for (let q=0;q<n;q++){ now+=1000/30; meP.v=V; S.power=200; window.__fr(now,true); } window.__now=now; GFXR.lastF=performance.now(); return S.dist; },[n,V]);
 const t0=Date.now(); let d0=await p.evaluate(()=>S.dist), mx={spzL:0,cyrL:0,kat:0,grp:0,out:0,kid:0};
 while (Date.now()-t0<+(process.env.WT||900000)){ const d=await drive(90); await p.waitForTimeout(60);
   const r=await p.evaluate(()=>({km:+(S.dist/1000).toFixed(2), d:(dorfNow()||{n:'-'}).n, k:(dorfNow()||{ks:[]}).ks.join('+'), spz:SPZ.n, spzL:SPZ.list.filter(w=>w.kind?w.m.some(m=>m.W):w.fig.W).length, cyr:CYR.n, cyrL:CYR.list.filter(c=>c.fig.W).length, kat:KAT.list.length, grp:ALT.grp.length, out:VLB.lots.filter(o=>o.pp&&o.pp.W&&o.pp.W.G.parent).length, kid:VLB.lots.filter(o=>o.kid&&o.kid.W).length, heap:Math.round(performance.memory.usedJSHeapSize/1e6)}));
   if (process.env.OUT && (global.__sh||0)<+(process.env.NSHOT||4)){ const nd=await p.evaluate(()=>{ const P=me.g.position, h=headingAt(S.dist), L=[]; SPZ.list.forEach(w=>{ (w.kind?w.m:[w.fig]).forEach(m=>m.W&&L.push(m.W.G.position)); }); CYR.list.forEach(c=>c.g&&L.push(c.g.position)); VLB.lots.forEach(o=>o.pp&&o.pp.W&&o.pp.W.G.parent&&L.push(o.pp.W.G.position));
       let best=null, bd=1e9; for (const q of L){ const dx=q.x-P.x, dz=q.z-P.z, fw=dx*Math.sin(h)+dz*Math.cos(h), d=Math.hypot(dx,dz); if (fw>6 && d<40 && d<bd){ bd=d; best=q; } } return best?{x:best.x,y:best.y,z:best.z,d:bd}:null; });
     if (nd && r.km-(global.__lk||-9)>0.8){ global.__lk=r.km; global.__sh=(global.__sh||0)+1; await p.evaluate(nd=>{ const P=me.g.position; window._camFix=[P.x+(nd.x-P.x)*0.25, P.y+2.6, P.z+(nd.z-P.z)*0.25, nd.x, nd.y+1.0, nd.z]; let now=window.__now; for (let i=0;i<3;i++){ now+=33; window.__fr(now,false); } window.__now=now; }, nd); await p.waitForTimeout(500); await p.screenshot({path:process.env.OUT+'_'+global.__sh+'.jpg', quality:85}); await p.evaluate(()=>{ window._camFix=null; }); console.log('Bild', global.__sh, r.km, r.d, Math.round(nd.d)+' m'); } }
   for (const k in mx) mx[k]=Math.max(mx[k],r[k]); if (Math.floor(r.km*2)!==last){ last=Math.floor(r.km*2); log.push(r); } if (Math.abs(d-d0)>KM*1000) break; }
 console.log('max gleichzeitig sichtbar', JSON.stringify(mx), 'altLate', await p.evaluate(()=>+altLate().toFixed(2)), 'spz', log.length?log[log.length-1].spz:0, 'cyr', log.length?log[log.length-1].cyr:0);
 log.forEach(l=>console.log(JSON.stringify(l)));
 if (process.env.OUT) await p.screenshot({path:process.env.OUT+'.jpg', quality:85});
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
