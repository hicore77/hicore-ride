// 0.102.0 Autolack in echter Fahrt (Sonneninsel, Verkehr an): wie viele Autos tragen den Lack, Lack-Pipelines fertig, Fehler. SIM=Sekunden
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:480,height:270}}); await serve(ctx);
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message)); p.on('console',m=>{ if(/lack|GPU-Material|warn/i.test(m.text())) console.log('CE',m.text().slice(0,200)); }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='sonne'; $('bots').value='0'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 if (process.env.RBIG) await p.evaluate(()=>{ TRAFFIC.lackR=()=>5000; });
 for (let i=0;i<(+process.env.N||8);i++){ await p.waitForTimeout(15000);
   console.log(JSON.stringify(await p.evaluate(()=>{ const all=TRAFFIC.act.concat(TRAFFIC.xact||[],TRAFFIC.nv.cars).filter(c=>c.o); const cp=camera.position; return {welt:WORLD.id, autos:all.length, mitLack:all.filter(c=>c.lk&&c.lk.on).length, nah:all.filter(c=>c.o.position.distanceTo(cp)<TRAFFIC.lackR()).length, R:TRAFFIC.lackR(), fertig:TRAFFIC.pool.filter(q=>q._mk&&q._mk.f.lk&&q._mk.f.lk.every(x=>x.l.userData._ok)).length, pool:TRAFFIC.pool.length, km:+(S.dist/1000).toFixed(2)}; }))); }
 await b.close(); })();
