// 0.65.1 Startvorlauf: Was passiert in den ersten Bildern der Fahrt? Zählt Kacheln, Szenenobjekte und neu angelegte Grafikpuffer beim Start und nach 40 Bildern,
// dazu Kameraabstand zum Fahrer beim Start (Kamera muss im Vorlauf schon am Startpunkt stehen). Vergleich: PRE='window.OLD_PREROLL=1'.
// Aufruf: W=dolo IPAD=1 GFX=0.7 node tvorlauf.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext(Object.assign({viewport:{width:480,height:270}}, process.env.IPAD?{userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}:{}));
 await serve(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300)));
 const gfx=process.env.GFX||'0.7'; await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',JSON.stringify(g)); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },gfx);
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 const snap=()=>p.evaluate(()=>{ let obj=0; scene.traverse(o=>{ if (o.geometry) obj++; }); const m=renderer.info.memory||{}; const rp=posAt(S.dist||0); return {t:Math.round(performance.now()), run:S.running, kacheln:GT.tiles?GT.tiles.size:0, obj, geo:m.geometries, tex:m.textures, bilder:GFXR.fN, camAbst:Math.round(Math.hypot(camera.position.x-rp.x, camera.position.z-rp.z)), vor:window.PREROLL||null, lw:[LW.n,LW.ok]}; });
 const t0=Date.now(); await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },process.env.W||'dolo'); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:50});
 const a=await snap(); console.log('Start nach', Math.round((Date.now()-t0)/1000),'s', JSON.stringify(a));
 await p.waitForFunction(n=>GFXR.fN>=n,a.bilder+40,{timeout:900000}); const c=await snap(); console.log('nach 40 Bildern', JSON.stringify(c));
 console.log('NEU in den ersten 40 Bildern: Kacheln', c.kacheln-a.kacheln, '· Objekte', c.obj-a.obj, '· Geometrien', c.geo-a.geo, '· Texturen', c.tex-a.tex);
 console.log(errs.length?errs.slice(0,10).join('\n'):'Fehler: none'); await b.close(); })();
