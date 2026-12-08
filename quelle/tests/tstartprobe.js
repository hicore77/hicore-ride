// Schnipsel vor dem Weltstart ausführen (EVAL=datei.js, nach dem Laden der Seite), dann Welt starten und window.__PROBE ausgeben. Aufruf: W=zittau EVAL=x.js node tstartprobe.js
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-precise-memory-info','--js-flags=--expose-gc']});
 const ctx=await b.newContext({viewport:{width:480,height:270},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(String(e.stack||e).slice(0,400)));
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000}); await p.evaluate(async()=>{ await (window.PROPS_READY||0); await (window.KZ_READY||0); }); await p.waitForTimeout(2000);
 if (process.env.EVAL) await p.evaluate(fs.readFileSync(process.env.EVAL,'utf8'));
 const t0=Date.now(); await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },process.env.W||'zittau'); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:200}); await p.waitForTimeout(+(process.env.RIDE||3)*1000);
 if (process.env.AFTER) console.log('AFTER', JSON.stringify(await p.evaluate(fs.readFileSync(process.env.AFTER,'utf8'))));
 const r=await p.evaluate(()=>{ try{ gc&&gc(); }catch(e){} return {probe:window.__PROBE||null, LOADT:Object.fromEntries(Object.entries(window.LOADT||{}).filter(e=>typeof e[1]==='number').map(e=>[e[0],Math.round(e[1])])), heap:Math.round(performance.memory.usedJSHeapSize/1048576)}; });
 console.log('Wand', Date.now()-t0); console.log(JSON.stringify(r)); console.log(errs.slice(0,5).join('\n')); await b.close(); })();
