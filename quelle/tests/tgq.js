// 0.252.0 Geometrie kompakt (GQ): Welt starten (Standard WebGPU-SwiftShader, GL=1 für WebGL), danach Grafikspeicher, gqInfo, GPU-Fehler (_gpuEL), Seitenfehler.
// Aufruf: [GL=1] [W=zittau] [PRE='window.OLD_GQ=1'] [WAIT=40] node tgq.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const GL=!!process.env.GL; const b=await chromium.launch(GL?{args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}:{channel:'chromium', args:['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--enable-features=Vulkan']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage();
 const errs=[]; p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300))); p.on('console',m=>{ const t=m.text(); if ((m.type()==='error'||m.type()==='warning') && !/404|ERR_TUNNEL|supabase/i.test(t)) errs.push(m.type()+' '+t.slice(0,240)); });
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html'+(GL?'?gl=1':'?x=1')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); }, process.env.W||'zittau'); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:500});
 await p.waitForTimeout(+(process.env.WAIT||40)*1000);
 const r=await p.evaluate(()=>{ const m=renderer.info.memory, MB=x=>Math.round(x/1048576); return {backend:window.GPU_BACKEND, total:MB(m.total), attr:MB(m.attributesSize), tex:MB(m.texturesSize), gq:gqInfo(), gpuErr:(window._gpuEL||[]).slice(0,8), frames:(typeof FRC!=='undefined'?FRC:null)}; });
 console.log(JSON.stringify(r,null,1)); const u={}; errs.forEach(e=>u[e]=(u[e]||0)+1); console.log(Object.entries(u).slice(0,15).map(([k,v])=>v+'x '+k).join('\n')||'keine Seitenfehler'); await b.close(); })();
