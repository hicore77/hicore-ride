// 0.124.0 Rundenauswahl im Reiter Welt (Sonneninsel) als Bild. OUT=datei.png
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:820}, deviceScaleFactor:2}); await serve(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>typeof rdRender==='function' && document.querySelector('#worlds .wcard'),null,{timeout:600000}); await p.waitForTimeout(800);
 await p.evaluate(()=>{ selWorld='insel'; store.set('runde_insel','nord'); store.set('rdStat_insel',{kueste:{km:2.73,up:24},kueste_g:{km:2.73,up:24},nord:{km:2.59,up:18},nord_g:{km:2.59,up:18},sued:{km:2.48,up:18},sued_g:{km:2.48,up:18}}); renderWorlds(); });
 await p.waitForTimeout(400); const el=await p.$('#menu .card'); await el.screenshot({path:process.env.OUT||'rd.png'}); console.log(errs.length?errs:'ok'); await b.close(); })().catch(e=>{ console.error(e); process.exit(1); });
