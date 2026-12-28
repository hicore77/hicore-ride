// 0.407.0, mit tbuch_pre.js: Shader-Module nach dem Übersetzen losgelassen? Bild danach, Grafik-Neustart. Soll: gehalten 0, weggeräumt fast gleich losgelassen, fehler leer, neustart true
(async()=>{ const W=t=>new Promise(r=>setTimeout(r,t)), o={ver:HR_VER, start:shmInfo()};
 for (let i=1;i<=900;i++){ __STEP(1,33.3); if (i%10===0) await W(2); } await W(4500); o.nach900=shmInfo(); o.gehalten=SHM.q.size; o.los=SHM.los; o.weg=SHM.weg;
 o.neustart=await gfxRestart('test'); for (let i=0;i<20;i++){ await W(500); __STEP(1,33.3); } o.nachNeustart=shmInfo(); o.webgpu=!!renderer.backend.isWebGPUBackend; o.fehler=(window._gpuEL||[]).slice(0,5); o.log=(GFXR.log||[]).slice(-6); return o; })()
