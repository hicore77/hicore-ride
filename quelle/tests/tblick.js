// 0.183.0 Ruderwelt Ansichten: feste Kameras relativ zum Boot (window.CAMFIX), z. B. Ufer, Hügel, Wetter (&wx=bedeckt).
// OUT=/tmp/bl V='[[0,1.4,2,40,0.8,8,60]]' Q='&wx=heiter' node tblick.js
const {chromium}=require('playwright'); const fs=require('fs'); const serve=require('./serve.js');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:800,height:500},deviceScaleFactor:1}); await serve(ctx);
  const p=await ctx.newPage(); const errs=[]; p.on('console',m=>{ const t=m.text(); if (m.type()==='error'||/Wetter|Fehler|Bäume/.test(t)) errs.push(t.slice(0,300)); }); p.on('pageerror',e=>errs.push('pageerror: '+e.message));
  const OUT=process.env.OUT||'/tmp/bl'; fs.mkdirSync(OUT,{recursive:true});
  await p.goto('http://127.0.0.1:8765/rudern/index.html?gl=1&sim=1&spm=0'+(process.env.Q||''));
  await p.waitForFunction(()=>window.__READY,null,{timeout:300000}); await p.waitForTimeout(+(process.env.WARM||3000));
  await p.evaluate(()=>{ for (const e of document.body.children) if (e.id!=='c' && e.tagName!=='SCRIPT') e.style.visibility='hidden'; });
  const V=JSON.parse(process.env.V||'[[0,1.4,2,40,0.8,8,60]]');
  for (let i=0;i<V.length;i++){ await p.evaluate(f=>{ window.CAMFIX=f; },V[i]); await p.waitForTimeout(+(process.env.CW||2500)); await p.screenshot({path:`${OUT}/b${i}.png`}); }
  console.log(errs.join('\n')); await b.close(); })();
