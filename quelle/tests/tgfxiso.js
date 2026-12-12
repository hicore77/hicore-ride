// 0.229.0 Zeichenfehler-Suche: ein Objekt, das bei jedem Bild einen Fehler wirft, wird gefunden und ausgeblendet (kein Geräte-Neustart, kein Neuladen).
// Aufruf: [W=insel] [ART=range|stack|oom|enc] node tgfxiso.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300)));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },process.env.W||'insel');
 await p.waitForFunction(()=>S.running,null,{timeout:1500000}); await p.waitForTimeout(4000);
 const r=await p.evaluate(async(art)=>{ localStorage.removeItem('hicoreRide.gfxLog'); const g=new THREE.Group(); g.name='prüfgruppe'; scene.add(g);
   for (let i=0;i<5;i++){ const m=new THREE.Mesh(new THREE.BoxGeometry(1,1,1), new THREE.MeshLambertMaterial()); m.name='kiste'+i; m.position.copy(camera.position); m.frustumCulled=false; g.add(m);
     if (i===3) m.onBeforeRender=function(){ if (art==='stack'){ const f=()=>f(); f(); } const er=new RangeError('Range consisting of offset and length are out of bounds'); if (art==='oom') er.stack='RangeError\n    at createAttribute (http://x/index.html:984:1969)\n    at update (http://x/index.html:439:131038)'; throw er; }; }
   if (art==='enc'){ g.clear(); localStorage.removeItem('hicoreRide.gfxDR'); window.gfxReloadRide=()=>{ window.__rl=(window.__rl||0)+1; }; const r0=renderer.render.bind(renderer); let k=0; renderer.render=function(){ if (++k===1){ const er=new Error('GPUDevice.createCommandEncoder: Unable to make command encoder'); er.stack='createCommandEncoder@[native code]\nbeginRender@x:987:17092'; throw er; } throw new RangeError('Maximum call stack size exceeded.'); };
     const n0=GFXR.n; await new Promise(r=>setTimeout(r,9000)); renderer.render=r0; return {log:JSON.parse(localStorage.getItem('hicoreRide.gfxLog')||'[]'), reload:window.__rl||0, neu:GFXR.n-n0, bloom:POST.on}; }
   const n0=GFXR.n; await new Promise(r=>setTimeout(r,5000));
   return {log:JSON.parse(localStorage.getItem('hicoreRide.gfxLog')||'[]'), rerr:GFXR.rerr, neu:GFXR.n-n0, iso:(GFXR.isoObj||[]).map(o=>o.name), ldp:(window.LDP&&LDP.rows?LDP.rows().filter(x=>/Grafik|Zeichen/.test(x[0]||'')):null)}; }, process.env.ART||'range');
 console.log(JSON.stringify(r,null,1)); const ok=process.env.ART==='enc' ? (r.reload===1 && r.neu===0 && r.log.some(l=>/Grafikspeicher voll: Befehlspuffer/.test(l)) && r.log.some(l=>/neu geladen, Fahrt geht weiter/.test(l))) :(process.env.ART!=='oom' || (r.log.some(l=>/Grafikspeicher voll/.test(l)) && r.log.some(l=>/Grenze für dieses Gerät gemerkt/.test(l)))) && r.iso.length===1 && r.iso[0]==='kiste3' && r.neu===0 && r.rerr===0;
 console.log(ok?'OK':'FEHLER'); console.log(errs.slice(0,5).join('\n')||'keine Seitenfehler'); await b.close(); process.exit(ok?0:1); })();
