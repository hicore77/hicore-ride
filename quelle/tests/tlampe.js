// 0.200.0 Straßenlaternen nachts: W=zittau TOD=nacht|abend AT=Streckenmeter OUT=bild PRE='window.OLD_LAMP=1' (alt). Gibt Laternen-Zahlen aus, 1 Bild Fahrersicht.
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:900,height:520}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if (m.type()==='warning' && /laternen/.test(m.text())) errs.push('W '+m.text()); });
 const W=process.env.W||'zittau';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(([PRE,TOD])=>{ localStorage.setItem('hicoreRide.tod',JSON.stringify(TOD)); if (PRE) eval(PRE); }, [process.env.PRE||'', process.env.TOD||'nacht']);
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(W=>{ selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, W);
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 await p.evaluate(TOD=>{ ATMO.tod=TOD; ATMO.apply(); }, process.env.TOD||'nacht');
 if (process.env.AT) await p.evaluate(AT=>{ S.dist=+AT; try{ placeRider(me,S.dist,TRAFFIC.rLane,false); }catch(e){} }, process.env.AT);
 await p.waitForTimeout(+(process.env.WT||30000));
 const info=await p.evaluate(()=>({tod:ATMO.tod, on:LAMP.on, f:+LAMP.f.toFixed(2), st:LAMP.st, gen:LAMP.gen.size, poles:LAMP.pole&&LAMP.pole.count, realCells:[...(ZO.cells||new Map()).values()].filter(c=>c.lamps&&c.lamps.length).length, me:[Math.round(me.g.position.x),Math.round(me.g.position.z)]}));
 console.log(JSON.stringify(info));
 if (process.env.PERF) console.log(await p.evaluate(()=>{ if (!WORLD.graph) return ''; const cp=me.g.position, i0=Math.floor(cp.x/200), j0=Math.floor(cp.z/200); let t0=performance.now(), n=0, mx=0, m=0; for (let a=-3;a<=3;a++) for (let b=-3;b<=3;b++){ const t=performance.now(); m+=lampGenCell(i0+a+20,j0+b).length/4; mx=Math.max(mx,performance.now()-t); n++; } const t1=performance.now(); for (let k=0;k<60;k++) lampStep(1/30); return 'Zellen '+n+' je '+((t1-t0)/n).toFixed(2)+' ms, max '+mx.toFixed(1)+' ms, Laternen '+m+'; lampStep '+((performance.now()-t1)/60).toFixed(3)+' ms'; }));
 if (process.env.CAM) await p.evaluate(()=>{ const L=LAMP.list[0]; if (!L) return; const [d,x,y,z,yaw]=L; const s=Math.sin(yaw), c=Math.cos(yaw), K=+(window.CAMK||0); window._camFix=[x+s*4+c*16, y+2.2, z+c*4-s*16, x+s*2-c*10, y+1.2, z+c*2+s*10]; });
 if (process.env.OUT){ await p.waitForTimeout(4000); await p.screenshot({path:process.env.OUT+'.jpg', quality:85}); }
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
