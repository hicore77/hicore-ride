// 0.218.0 Fensterlicht Dreiländereck: Zittau, TOD=nacht|abend|tag, JZ=winter für Fenstersterne, K=Index des Hauses, DIST, OUT=Bild. Gibt FLG.st aus. PRE='window.OLD_FLZG=1'
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:900,height:520}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if (m.type()==='warning' && /weihnacht|laternen|fensterlicht|atlas/.test(m.text())) errs.push('W '+m.text()); });
 const JZ=process.env.JZ||'';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(([PRE,JZ])=>{ if (JZ) localStorage.setItem('hicoreRide.jz',JSON.stringify(JZ)); if (PRE) eval(PRE); }, [process.env.PRE||'',JZ]);
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(JZ=>{ if (JZ) SZN.sel=JZ; selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); }, JZ);
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 await p.evaluate(TOD=>{ ATMO.tod=TOD; ATMO.apply(); }, process.env.TOD||'nacht');
 await p.waitForTimeout(+(process.env.WT||30000));
 console.log(JSON.stringify(await p.evaluate(()=>{ let hw=0, nw=0; for (const e of XMG.H.values()) if (e.win){ hw++; nw+=e.win.length/8; } return {facw:(window.FACW||[]).map((a,i)=>a?i+':'+a.length:null).filter(Boolean).join(' '), haeuser:XMG.H.size, mitFenster:hw, fenster:nw, st:FLG.st, f:+FLG.f.toFixed(2), xmas:XMAS.on, xst:XMG.st, panes:FLG.pane?FLG.pane.map(m=>m.count):null}; })));
 const at=await p.evaluate(([K,DI])=>{ const P=me.g.position, L=[]; for (const e of XMG.H.values()){ if (!e.rm) continue; const n=e.rm.filter(r=>r.on).length; if (n<2) continue; const r=zgRoadAt(e.cx,e.cz); if (!r || Math.hypot(r.x-e.cx,r.z-e.cz)>22) continue; L.push({e,r,n}); }
   let L2=L; if (window.FL_STERN) L2=L.filter(q=>q.e.it && q.e.it.stars.some(s=>s.hs)); L2.sort((a,b)=>Math.hypot(a.e.cx-P.x,a.e.cz-P.z)-Math.hypot(b.e.cx-P.x,b.e.cz-P.z)); const t=L2[K]; if (!t) return {n:L2.length}; const e=t.e, r=t.r; if (window.FL_STERN){ const s=e.it.stars.find(s=>s.hs); window._camFix=[r.x+r.tx*DI*0.4,r.y+1.8,r.z+r.tz*DI*0.4,s.x,s.y,s.z]; return {n:L2.length, klein:e.it.stars.filter(s=>s.hs).length, y:+(s.y-e.gmax).toFixed(1)}; }
   window._camFix=[r.x+r.tx*DI,r.y+2.0,r.z+r.tz*DI,e.cx,e.gmax+2.6,e.cz]; return {n:L.length, an:t.n, raeume:e.rm.length, d:Math.round(Math.hypot(e.cx-P.x,e.cz-P.z)), w:Array.from(e.win.slice(0,8)).map(x=>+x.toFixed(2))}; }, [+(process.env.K||0), +(process.env.DIST||16)]);
 console.log(JSON.stringify(at));
 if (process.env.OUT){ await p.waitForTimeout(6000); console.log(JSON.stringify(await p.evaluate(()=>FLG.st))); await p.screenshot({path:process.env.OUT+'.jpg', quality:85}); }
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
