// Grafik-Neustart auf der Sonneninsel: Bild vorher, nach gfxRestart, Zählung fehlender Texturen. OUT=ordner [PRE=..] [WG=1]
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs');
(async()=>{ const WG=!!process.env.WG; const b=await chromium.launch({args:WG?['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--enable-features=Vulkan']:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:960,height:540}}); await serve(ctx); const p=await ctx.newPage();
 p.on('pageerror',e=>console.log('PE',(e.stack||e.message).slice(0,300))); p.on('console',m=>{ const t=m.text(); if (/Grafik|gfx|GPU/.test(t)||m.type()==='error') console.log('  [log]',t.slice(0,220)); });
 const GFX=process.env.GFX||'0.7'; await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },GFX); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?'+(WG?'wg=1':'gl=1')+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='insel'; $('bots').value='0'; BIKE='road'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 const out=process.env.OUT||'/tmp/tgfxi'; fs.mkdirSync(out,{recursive:true}); await p.evaluate(()=>{ $('simW').value=200; });
 const wait=n=>p.evaluate(n=>new Promise(r=>{ const f0=FRC; const iv=setInterval(()=>{ if (FRC>=f0+n){ clearInterval(iv); r(); } },100); }),n);
 const st=()=>p.evaluate(()=>({ktx:KTXV.mode+' '+KTXV.fmt+' n'+KTXV.n, kz:(window.KZ&&KZ.on)+'', t:+S.time.toFixed(1), odo:Math.round(S.odo||0), be:window.GPU_BACKEND, n:GFXR.n, err:GFXR.errN, log:GFXR.log.slice(-4)}));
 await wait(60); await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); });
 await wait(20); await p.screenshot({path:out+'/a_vorher.jpg',quality:85,type:'jpeg'}); console.log('vorher',JSON.stringify(await st()));
 const NR=+(process.env.NR||1);
 for (let i=0;i<NR;i++){ if (process.env.TESTGL) await p.evaluate(()=>{ window.GFX_TESTGL=1; });
   if (process.env.TESTFMT) await p.evaluate(()=>{ window.GFX_TESTFMT=1; });
   const ok=await p.evaluate(async()=>{ if (window.__LOSE){ const bk=renderer.backend; if (bk.gl){ bk.gl.getExtension('WEBGL_lose_context').loseContext(); await new Promise(r=>setTimeout(r,8000)); return 'lose'; } } return await gfxRestart('Knopf'); }); console.log('neustart',i,ok);
   await wait(80); await p.screenshot({path:out+'/b_nach'+i+'.jpg',quality:85,type:'jpeg'}); console.log('nach',JSON.stringify(await st())); }
 if (process.env.SNIP) console.log('snip', JSON.stringify(await p.evaluate(fs.readFileSync(process.env.SNIP,'utf8'))));
 await b.close(); })();
