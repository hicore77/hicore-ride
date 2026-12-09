// 0.183.0 Zuschauer am Ufer: wartet bis geladen, Bilder: Uferweg nah (CAM relativ zum Boot), plus Zähler.
// OUT=/tmp/zs Q='' node tzusch.js
const {chromium}=require('playwright'); const fs=require('fs'); const serve=require('./serve.js');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:800,height:500},deviceScaleFactor:1}); await serve(ctx);
  const p=await ctx.newPage(); const errs=[]; p.on('console',m=>{ const t=m.text(); if (m.type()==='error'||/Zuschauer|Wetter/.test(t)) errs.push(t.slice(0,300)); }); p.on('pageerror',e=>errs.push('pageerror: '+e.message));
  const OUT=process.env.OUT||'/tmp/zs'; fs.mkdirSync(OUT,{recursive:true});
  await p.goto('http://127.0.0.1:8765/rudern/index.html?gl=1&sim=1&spm=0'+(process.env.Q||''));
  await p.waitForFunction(()=>window.__READY,null,{timeout:300000}); await p.waitForFunction(()=>window.ZS_ON,null,{timeout:120000}).catch(()=>{});
  await p.evaluate(()=>{ for (const e of document.body.children) if (e.id!=='c' && e.tagName!=='SCRIPT') e.style.visibility='hidden'; });
  const info=await p.evaluate(()=>window.ZS_INFO&&window.ZS_INFO()); console.log(JSON.stringify(info));
  const shots=JSON.parse(process.env.SHOTS||'[]');
  for (let i=0;i<shots.length;i++){ await p.evaluate(s=>{ window.ZS_LOOK&&window.ZS_LOOK(s); },shots[i]); await p.waitForTimeout(+(process.env.CW||2500)); await p.screenshot({path:`${OUT}/z${i}.png`}); }
  console.log(errs.join('\n')); await b.close(); })();
