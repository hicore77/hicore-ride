// 0.203.0 Dreiländereck Winterszenen + Wildwechsel: fährt ohne Zeichnen (wie tdorf.js). KM, V, PRE (z. B. 'window.WW_T0=5;window.WW_ALL=1;window.WSZ_NEAR=1'), SEL=winter, OUT=bild (1 Bild am Ende, Kamera auf nächstes Objekt)
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:900,height:520}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if (m.type()==='warning' && /wild|winter|wsz|schnee|reiter|kutsch|land/i.test(m.text())) errs.push('W '+m.text()); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(([PRE,SEL])=>{ localStorage.setItem('hicoreRide.jz',JSON.stringify(SEL)); if (PRE) eval(PRE); }, [process.env.PRE||'', process.env.SEL||'winter']);
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(SEL=>{ SZN.sel=SEL; selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); }, process.env.SEL||'winter');
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 await p.waitForTimeout(8000);
 await p.evaluate(()=>{ const fr=window.frame; window.__fr=fr; window.frame=function(){}; });
 const KM=+(process.env.KM||4), V=+(process.env.V||8); const drive=async n=>p.evaluate(([n,V])=>{ let now=window.__now||performance.now(); for (let q=0;q<n;q++){ now+=1000/30; meP.v=V; S.power=200; window.__fr(now,true); } window.__now=now; GFXR.lastF=performance.now(); return S.dist; },[n,V]);
 const t0=Date.now(), d0=await p.evaluate(()=>S.dist); const seen={ww:0, wwKinds:{}, plans:0}; let lastPlan=null, last=-1;
 while (Date.now()-t0<+(process.env.WT||900000)){ const d=await drive(90); await p.waitForTimeout(40);
   const r=await p.evaluate(()=>({km:+(S.dist/1000).toFixed(2), szn:SZN.opt, wsz:wszOn(), plan:WSZ.plan?{sd:Math.round(WSZ.plan.sd), objs:WSZ.plan.objs.length, kids:WSZ.plan.kids.length, men:WSZ.plan.men.length, hill:!!WSZ.plan.hill, ball:!!WSZ.plan.ball, heaps:WSZ.plan.heaps?WSZ.plan.heaps.length||1:0}:null, ww:WW.G?{k:WW.G.kind||WW.G.k, ph:WW.G.ph, road:!!WW.G.road}:null, wwOn:WW.on, why:WW.st&&WW.st.why, heap:Math.round(performance.memory.usedJSHeapSize/1e6)}));
   if (r.plan && r.plan.sd!==lastPlan){ lastPlan=r.plan.sd; seen.plans++; console.log('Plan', JSON.stringify(r.plan), 'km', r.km); }
   if (r.ww && !seen._g){ seen._g=1; seen.ww++; seen.wwKinds[r.ww.k]=(seen.wwKinds[r.ww.k]||0)+1; console.log('Wild', JSON.stringify(r.ww), 'km', r.km); } if (!r.ww) seen._g=0;
   if (Math.floor(r.km)!==last){ last=Math.floor(r.km); console.log(JSON.stringify(r)); }
   if (Math.abs(d-d0)>KM*1000) break; }
 console.log('gesehen', JSON.stringify(seen));
 if (process.env.OUT){ await p.evaluate(()=>{ const P=me.g.position; let best=null, bd=1e9; const L=(WSZ.plan?WSZ.plan.kids.filter(k=>k.W).map(k=>k.W.G.position):[]).concat(WSZ.plan?WSZ.plan.objs.map(o=>o.position):[]); L.forEach(q=>{ const d=Math.hypot(q.x-P.x,q.z-P.z); if (d<bd){ bd=d; best=q; } }); if (best){ const dx=P.x-best.x, dz=P.z-best.z, l=Math.hypot(dx,dz)||1; window._camFix=[best.x+dx/l*13, best.y+4.5, best.z+dz/l*13, best.x, best.y+0.6, best.z]; console.warn('wsz ziel '+Math.round(bd)); } let now=window.__now; for (let i=0;i<3;i++){ now+=33; window.__fr(now,false); } window.__now=now; }); await p.waitForTimeout(800); await p.screenshot({path:process.env.OUT+'.jpg', quality:85}); }
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
