// 0.180.0 Ruderer-Figur: Bilder je Schlagphase aus fester Kamera (Seite/schräg), zu einem Blatt zusammengesetzt.
// OUT=/tmp/rp PH=0,0.12,0.25,0.33,0.55,0.8 VIEW=seite|vorn|hinten Q='' node truderpose.js
const {chromium}=require('playwright'); const fs=require('fs'); const serve=require('./serve.js');
const VIEWS={seite:[0.3,1.0,-3.6,0.3,0.55,0,34], vorn:[-3.0,1.4,-2.2,0.2,0.6,0,34], hinten:[2.6,1.6,1.6,0,0.6,0,36], oben:[0.2,4.5,-0.6,0.2,0.4,0,40], kopf:[-1.1,1.25,-0.7,0.15,0.95,0,30], seite2:[-0.1,0.6,4.4,-0.1,0.38,0,36]};
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:640,height:460},deviceScaleFactor:1}); await serve(ctx);
  const p=await ctx.newPage(); const errs=[]; p.on('console',m=>{ const t=m.text(); if (m.type()==='error'||/Fehler|Ruderer/.test(t)) errs.push(t.slice(0,300)); }); p.on('pageerror',e=>errs.push('pageerror: '+e.message));
  const OUT=process.env.OUT||'/tmp/rp'; fs.mkdirSync(OUT,{recursive:true});
  await p.goto('http://127.0.0.1:8765/rudern/index.html?gl=1&sim=1&spm=0'+(process.env.Q||''));
  await p.waitForFunction(()=>window.__READY,null,{timeout:300000}); await p.waitForTimeout(3000); await p.evaluate(()=>{ for (const e of document.body.children) if (e.id!=='c' && e.tagName!=='SCRIPT') e.style.visibility='hidden'; });
  const views=(process.env.VIEW||'seite').split(','), phs=(process.env.PH||'0,0.12,0.25,0.33,0.55,0.8').split(',');
  for (const v of views){ await p.evaluate(f=>{ window.CAMFIX=f; },VIEWS[v]);
    for (const ph of phs){ await p.evaluate(x=>{ window.PHFIX=+x; },ph); await p.waitForTimeout(+(process.env.CW||1800)); await p.screenshot({path:`${OUT}/${v}_${ph}.png`}); console.log('Bild',v,ph); } }
  console.log(errs.join('\n')); await b.close(); })();
