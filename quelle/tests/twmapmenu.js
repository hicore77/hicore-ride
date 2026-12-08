// 0.127.1 Weltkacheln im Menü als Bild (OUT=datei), Admin-Ansicht mit allen Welten
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:820}, deviceScaleFactor:2}); await serve(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{ window.SHOW_ALL_WORLDS=1; });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>document.querySelector('#worlds .wcard') && window.ZGNET,null,{timeout:600000});
 await p.evaluate(()=>{ $('unlockAll').checked=true; selWorld='insel'; renderWorlds(); }); await p.waitForTimeout(2500); await p.evaluate(()=>renderWorlds()); await p.waitForTimeout(500);
 const st=await p.evaluate(()=>[...document.querySelectorAll('#worlds .wcard')].map(e=>e.querySelector('b').textContent+' | '+e.querySelector('.meta').textContent));
 console.log(st.join('\n')); const el=await p.$('#worlds'); await el.screenshot({path:process.env.OUT||'/tmp/wm.png'}); console.log(errs.length?errs:'ok'); await b.close(); })().catch(e=>{ console.error(e); process.exit(1); });
