// 0.216.0 Weihnachtsbeleuchtung Dreiländereck: Zittau Winter, TOD=nacht|abend, WHAT=stern|tanne|kirche|strasse|kette, K=Index, OUT=Bild, DIST=Kameraabstand. Gibt XMG.st aus. PRE='window.OLD_XMASZG=1'
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:900,height:520}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if (m.type()==='warning' && /weihnacht|laternen/.test(m.text())) errs.push('W '+m.text()); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(PRE=>{ localStorage.setItem('hicoreRide.jz',JSON.stringify('winter')); if (PRE) eval(PRE); }, process.env.PRE||'');
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ SZN.sel='winter'; selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 await p.evaluate(TOD=>{ ATMO.tod=TOD; ATMO.apply(); }, process.env.TOD||'nacht');
 await p.waitForTimeout(+(process.env.WT||30000));
 console.log(JSON.stringify(await p.evaluate(()=>({szn:SZN.opt, on:XMAS.on, grp:!!XMG.grp, st:XMG.st, f:+(LAMP.f||0).toFixed(2), row:$('xmasRow').style.display, P:[Math.round(me.g.position.x),Math.round(me.g.position.z)]}))));
 const at=await p.evaluate(([WHAT,K,DI])=>{ const P=me.g.position; let t=null, L=[];
   if (WHAT==='tanne'){ for (const e of XMG.H.values()) if (e.it && e.it.firs.length) L.push({x:e.it.firs[0].x,y:e.it.firs[0].y+1.5,z:e.it.firs[0].z, e}); }
   else if (WHAT==='kette'){ for (const e of XMG.H.values()) if (e.it && e.it.dots.length && !e.it.firs.length) L.push({x:e.it.dots[0].x,y:e.it.dots[0].y,z:e.it.dots[0].z, e}); }
   else if (WHAT==='kirche'){ for (const c of XMG.CH.values()) L.push(c); }
   else if (WHAT==='strasse'){ L=XMG.L.stars.filter(s=>s.s===0.75); }
   else { for (const e of XMG.H.values()) if (e.it && e.it.stars.length) L.push({x:e.it.stars[0].x,y:e.it.stars[0].y,z:e.it.stars[0].z, e}); }
   L.sort((a,b)=>Math.hypot(a.x-P.x,a.z-P.z)-Math.hypot(b.x-P.x,b.z-P.z)); t=L[K]; if (!t) return {n:L.length};
   const r=zgRoadAt(t.x,t.z); let cx, cz, cy; if (r && WHAT!=='kirche'){ cx=r.x+r.tx*DI; cz=r.z+r.tz*DI; cy=r.y+2.2; } else { const dx=P.x-t.x, dz=P.z-t.z, l=Math.hypot(dx,dz)||1; cx=t.x+dx/l*DI*3; cz=t.z+dz/l*DI*3; cy=gtMeshH(cx,cz)+3; }
   window._camFix=[cx,cy,cz,t.x,t.y-0.4,t.z]; return {n:L.length, t:{x:Math.round(t.x),y:+t.y.toFixed(1),z:Math.round(t.z)}, d:Math.round(Math.hypot(t.x-P.x,t.z-P.z))}; }, [process.env.WHAT||'stern', +(process.env.K||0), +(process.env.DIST||12)]);
 console.log(JSON.stringify(at));
 if (process.env.OUT){ await p.waitForTimeout(6000); console.log(JSON.stringify(await p.evaluate(()=>XMG.st))); await p.screenshot({path:process.env.OUT+'.jpg', quality:85}); }
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
