// 0.66.0: Weltaufbau-Zeit ohne Profiler messen (LOADT.b = Welt bauen). Aufruf: W=dolo RUNS=2 [PRE='window.OLD_GNNEAR=1'] node tbauzeit.js
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const out=[];
 for (let k=0;k<+(process.env.RUNS||2);k++){ const ctx=await b.newContext({viewport:{width:480,height:270},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await require('./serve')(ctx); const p=await ctx.newPage();
  await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
  await p.goto('http://127.0.0.1:8765/index.html?gl=1&ktx=uastc&gter=2'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000}); await p.evaluate(async()=>{ await (window.PROPS_READY||0); await (window.KZ_READY||0); }); await p.waitForTimeout(3000);
  const t0=Date.now(); await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },process.env.W||'dolo'); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:100});
  out.push(await p.evaluate(t=>({wand:Date.now()-t, bauen:Math.round(LOADT.b), vorlauf:window.PREROLL&&PREROLL.ms}),t0)); await ctx.close(); }
 console.log(JSON.stringify(out)); await b.close(); })();
