// 0.212.0 Fensterlicht Sonneninsel (PRE='window.__REM=1' = Kamera auf die Remise, DUMP=datei Fensterliste mit Raum): TOD=nacht|abend|nachm, JZ=sommer|winter, K=Villa (Kamera), BACK=Abstand Kamera hinter dem Straßenpunkt, OUT=bild (ohne .jpg), PRE=JS vorab (z. B. window.OLD_FL=1). Gibt Zähler aus.
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:900,height:520}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if (m.type()==='warning' && /fensterlicht|weihnacht|laternen|villen/.test(m.text())) errs.push('W '+m.text()); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(([PRE,JZ])=>{ localStorage.setItem('hicoreRide.jz',JSON.stringify(JZ)); if (PRE) eval(PRE); }, [process.env.PRE||'', process.env.JZ||'sommer']);
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(JZ=>{ SZN.sel=JZ; selWorld='insel'; buildWorld(WORLDS.find(w=>w.id==='insel')); builtWorld='insel'; $('bSim').click(); }, process.env.JZ||'sommer');
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 await p.evaluate(TOD=>{ ATMO.tod=TOD; ATMO.apply(); }, process.env.TOD||'nacht');
 await p.waitForTimeout(+(process.env.WT||15000));
 const info=await p.evaluate(()=>({on:FL.on, st:FL.st, f:+(FL.f||0).toFixed(2), share:+flShare(FL.f).toFixed(2), lit:FL.rooms.filter(r=>r.on).length, rooms:FL.rooms.length, perVilla:VLA.lots.map((l,i)=>FL.rooms.filter(r=>r.g===i&&r.on).length+'/'+FL.rooms.filter(r=>r.g===i).length).join(' '), xst:XMAS.st, xmas:XMAS.on, xm:(VLA.win||[]).filter(w=>w.xm).length, draw:(FL.pane||[]).filter(Boolean).length+1}));
 console.log(JSON.stringify(info)); if (process.env.DUMP) require('fs').writeFileSync(process.env.DUMP, JSON.stringify(await p.evaluate(()=>(VLA.win||[]).map(w=>[w.g,+w.x.toFixed(2),+w.y.toFixed(2),+w.z.toFixed(2),+w.nx.toFixed(3),+w.nz.toFixed(3),+w.w.toFixed(2),+w.h.toFixed(2),FL.rooms.findIndex(r=>r.w.includes(w))]))));
 const at=await p.evaluate(([K,BACK])=>{ const l=VLA.lots[K]; if (!l) return null; const t={x:l.cx,z:l.cz}; if (window.__REM){ const q=vlaLW(l,l.du,l.rv); t.x=q[0]; t.z=q[1]; } let best=0, bd=1e9; for (let d=0; d<L; d+=2){ const q=posAt(d), dd=Math.hypot(q.x-t.x,q.z-t.z); if (dd<bd){ bd=dd; best=d; } }
   const q=posAt(best), h=headingAt(best), dir=[Math.sin(h),Math.cos(h)]; const cx=q.x-dir[0]*BACK, cz=q.z-dir[1]*BACK; window._camFix=[cx, q.y+1.9, cz, t.x, vlaGH(t.x,t.z)+(window.__REM?1.8:4), t.z]; return {d:Math.round(bd)}; }, [+(process.env.K||0), +(process.env.BACK||10)]);
 console.log(JSON.stringify(at));
 if (process.env.OUT){ await p.waitForTimeout(5000); await p.screenshot({path:process.env.OUT+'.jpg', quality:85}); }
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
