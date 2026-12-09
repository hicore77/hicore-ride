// 0.183.0 Spritzer/Gischt: Teststeuerung rudert, Zeitlupe (window.TSCALE), feste Kamera am Blatt, Bildserie.
// OUT=/tmp/spz N=10 GAP=700 TS=0.2 CAM='[-1.2,0.9,4.6,0.4,0.1,2.3,40]' Q='' node tspritz.js
const {chromium}=require('playwright'); const fs=require('fs'); const serve=require('./serve.js');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:640,height:460},deviceScaleFactor:1}); await serve(ctx);
  const p=await ctx.newPage(); const errs=[]; p.on('console',m=>{ if (m.type()==='error') errs.push(m.text().slice(0,300)); }); p.on('pageerror',e=>errs.push('pageerror: '+e.message));
  const OUT=process.env.OUT||'/tmp/spz'; fs.mkdirSync(OUT,{recursive:true});
  await p.goto('http://127.0.0.1:8765/rudern/index.html?gl=1&sim=1&spm=26&w=220'+(process.env.Q||''));
  await p.waitForFunction(()=>window.__READY,null,{timeout:300000}); await p.waitForTimeout(+(process.env.WARM||6000));
  await p.evaluate(()=>{ for (const e of document.body.children) if (e.id!=='c' && e.tagName!=='SCRIPT') e.style.visibility='hidden'; });
  await p.evaluate(([c,ts])=>{ window.CAMFIX=c; window.TSCALE=ts; },[JSON.parse(process.env.CAM||'[-1.2,0.9,4.6,0.4,0.1,2.3,40]'),+(process.env.TS||0.2)]);
  for (let i=0;i<+(process.env.N||10);i++){ await p.waitForTimeout(+(process.env.GAP||700)); await p.screenshot({path:`${OUT}/s${String(i).padStart(2,'0')}.png`}); }
  console.log(errs.join('\n')||'keine Fehler'); await b.close(); })();
