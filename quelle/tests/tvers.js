// 0.37.0 Versuch Sonneninsel: lädt die Sonneninsel mit QS (z. B. '&ktx=etc1s&gter=2'), gibt versInfo, Höhenabgleich GPU-Gelände (gtxH) gegen terrainH,
// Zeichenaufrufe/Dreiecke und Speicher aus und macht Bilder (OUT/TAG_a.png Fahrerblick, _b nah am Rand, _c von oben). WGPU=1: echter WebGPU-Pfad (SwiftShader).
// Aufruf: QS='&ktx=etc1s&gter=2' TAG=neu OUT=/tmp/vers node tvers.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const WG=!!process.env.WGPU; const b=await chromium.launch(WG?{channel:'chromium', args:['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--enable-features=Vulkan']}:{args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:+(process.env.VW||640),height:+(process.env.VH||360)}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300))); p.on('console',m=>{ if (m.type()==='error'||(m.type()==='warning'&&/ktx|gelaende|GPU-Material|posNode|Grafik/i.test(m.text()))) errs.push(m.type()+' '+m.text().slice(0,300)); });
 await p.addInitScript((g)=>{ try{ localStorage.setItem('hicoreRide.gfx',JSON.stringify(g)); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }, process.env.GFX||'0.7');
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?fps=60'+(WG?'':'&gl=1')+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 const tL=Date.now(); await p.evaluate(()=>{ selWorld='insel'; $('bots').value='0'; BIKE='road'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='mittag'; ATMO.apply(); $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:1500000}); console.log('Laden s', ((Date.now()-tL)/1000).toFixed(0), JSON.stringify(await p.evaluate(()=>window.LOADT)));
 await p.evaluate(()=>{ $('simW').value='0'; TRAFFIC.nextT=1e9; });
 await p.waitForTimeout(+(process.env.WAIT||15)*1000);
 const r=await p.evaluate(()=>{ const o={info:versInfo(), be:window.GPU_BACKEND, ktx:{mode:KTXV.mode, fmt:KTXV.fmt, n:KTXV.n, mb:+(KTXV.bytes/1048576).toFixed(2), raw:+(KTXV.raw/1048576).toFixed(2), used:[...KTXV.used], ms:KTXV.ms, err:KTXV.err, sup:KTXV.sup}, gtx:{on:GTX.on, N:GTX.N, nf:GTX.nf, nq:GTX.nq, bake:Math.round(GTX.ms.bake)}, calls:renderer.info.render.calls, tris:renderer.info.render.triangles, texMB:+((renderer.info.memory.texturesSize||0)/1048576).toFixed(1), geoMB:+(((renderer.info.memory.total||0)-(renderer.info.memory.texturesSize||0))/1048576).toFixed(1)};
   if (GTX.on){ /* Höhenabgleich: überall und am Lochrand neben der Straße */ let a=0,m=0,n=0, ea=0, em=0, en=0; const R=(()=>{ let s=7; return ()=>(s=(s*16807)%2147483647)/2147483647; })();
     for (let i=0;i<4000;i++){ const x=OFF+EXT*(0.05+0.9*R()), z=OFF+EXT*(0.05+0.9*R()), d=Math.abs(gtxH(x,z)-terrainH(x,z)); a+=d; m=Math.max(m,d); n++; }
     for (let d=0; d<L; d+=25) for (const sd of [1,-1]){ const pp=posAt(d), hd=headingAt(d), w=(WORLD.roadW||7)/2+CORR.HOLE+0.3, x=pp.x+Math.cos(hd)*w*sd, z=pp.z-Math.sin(hd)*w*sd, e=Math.abs(gtxH(x,z)-terrainH(x,z)); ea+=e; em=Math.max(em,e); en++; }
     o.hoehe={mittel_cm:+(a/n*100).toFixed(2), max_cm:+(m*100).toFixed(1), rand_mittel_cm:+(ea/en*100).toFixed(2), rand_max_cm:+(em*100).toFixed(1)}; }
   if (TERR){ let a=0,m=0,n=0; const R=(()=>{ let s=11; return ()=>(s=(s*16807)%2147483647)/2147483647; })(); for (let i=0;i<4000;i++){ const x=OFF+EXT*(0.05+0.9*R()), z=OFF+EXT*(0.05+0.9*R()); const G0=GTX.on; GTX.on=false; const hm=terrainMeshH(x,z); GTX.on=G0; const d=Math.abs(hm-terrainH(x,z)); a+=d; m=Math.max(m,d); n++; } o.altNetz={mittel_cm:+(a/n*100).toFixed(2), max_cm:+(m*100).toFixed(1)}; }
   return o; });
 console.log(JSON.stringify(r,null,1));
 const out=process.env.OUT||'/tmp/vers', tag=process.env.TAG||'x'; require('fs').mkdirSync(out,{recursive:true});
 const grab=async f=>{ const d=await p.evaluate(()=>new Promise(res=>{ if (!POST.__g){ const o=POST.render.bind(POST); POST.render=function(){ const r=o.apply(null,arguments); if (window.__grab){ const cb=window.__grab; window.__grab=null; try{ cb(renderer.domElement.toDataURL('image/png')); }catch(e){ cb(''); } } return r; }; POST.__g=1; } window.__grab=res; })); require('fs').writeFileSync(f, Buffer.from(d.split(',')[1]||'','base64')); };
 const fr=async n=>{ const f0=await p.evaluate(()=>FRC); await p.waitForFunction(([f0,n])=>FRC>=f0+n,[f0,n],{timeout:900000}); };
 if (!process.env.NOSHOT){
  await fr(4); await grab(out+'/'+tag+'_a.png');
  const views=JSON.parse(process.env.VIEWS||'null')||await p.evaluate(()=>{ const d=60, pp=posAt(d), hd=headingAt(d), w=(WORLD.roadW||7)/2+6, x=pp.x+Math.cos(hd)*w, z=pp.z-Math.sin(hd)*w, q=posAt(d+45);
     return [[x,z,1.6,q.x+Math.cos(hd)*22,q.z-Math.sin(hd)*22],[pp.x-120,pp.z-120,90,pp.x+60,pp.z+60]]; });
  for (let i=0;i<views.length;i++){ const [x,z,h,lx,lz]=views[i]; await p.evaluate(([x,z,h,lx,lz])=>{ window._camFix=[x,terrainH(x,z)+h,z,lx,terrainH(lx,lz),lz]; },[x,z,h,lx,lz]); await fr(4); await grab(out+'/'+tag+'_'+'bcdefg'[i]+'.png'); }
 }
 if (process.env.EV) console.log('EV', JSON.stringify(await p.evaluate(process.env.EV)));
 { const u={}; errs.forEach(e=>u[e]=(u[e]||0)+1); console.log(Object.entries(u).slice(0,15).map(([k,v])=>v+'x '+k).join('\n')||'keine Seitenfehler'); } await b.close(); })();
