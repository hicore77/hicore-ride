// 0.176.0 Ruderwelt: Seite laden (?gl=1 = WebGL2 Software), Teststeuerung, Bilder je Kamera, Konsolenfehler.
// OUT=ordner CAMS=0,1,5 WAIT=8 Q='&x=1900' node trudern.js
const {chromium}=require('playwright'); const path=require('path'), fs=require('fs');
const serve=require('./serve.js');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:+(process.env.VW||1180),height:+(process.env.VH||820)},deviceScaleFactor:1}); await serve(ctx);
  const p=await ctx.newPage(); const errs=[]; p.on('console',m=>{ const t=m.text(); if (m.type()==='error'||/Fehler|rudern\]/.test(t)) errs.push(m.type()+': '+t.slice(0,400)); }); p.on('pageerror',e=>errs.push('pageerror: '+e.message));
  const OUT=process.env.OUT||'/tmp/rud'; fs.mkdirSync(OUT,{recursive:true});
  const cams=(process.env.CAMS||'0').split(','); const t0=Date.now();
  await p.goto('http://127.0.0.1:8765/rudern/index.html?gl=1&sim=1&cam='+cams[0]+(process.env.Q||''));
  await p.waitForFunction(()=>window.__READY,null,{timeout:300000}); console.log('bereit nach',(Date.now()-t0)/1000,'s');
  await p.waitForTimeout(+(process.env.WAIT||8)*1000);
  for (const c of cams){ await p.evaluate(c=>camSet(+c),c); await p.waitForTimeout(+(process.env.CW||2500)); await p.screenshot({path:OUT+'/cam'+c+'.jpg',quality:80,type:'jpeg'}); console.log('Bild',c); }
  const st=await p.evaluate(()=>({fps:FPS.v, x:me.x, v:me.v, ph:STK.ph, dist:RW.dist, spl:SPL.l.filter(v=>v>0).length, stat:document.getElementById('stat').textContent, race:document.getElementById('race').textContent, info:renderer.info.render}));
  console.log(JSON.stringify(st)); console.log(errs.slice(0,30).join('\n')); await b.close(); })();
