// 0.102.0 Autolack Kosten: Vorrat bauen (ms), Geometrie-Bytes der Autos, Texturen, renderer.info, Zeit je Bild mit 10 Autos 6–30 m vor der Kamera (Software-Zeichnen = grober Anhalt für Pixelkosten).
// PRE='window.OLD_LACK=1' = alt. N=Bilder
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:800,height:450}}); await serve(ctx);
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message)); p.on('console',m=>{ if(/lack|GPU-Material/i.test(m.text())) console.log('CE',m.text().slice(0,300)); }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='sonne'; $('bots').value='0'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 const r=await p.evaluate(()=>{ TRAFFIC.act.slice().forEach(c=>TRAFFIC.kill(c)); TRAFFIC._keep=null; TRAFFIC.pool=[]; TRAFFIC.cache.clear(); TRAFFIC.types.forEach(T=>{ T._sp=null; }); const t0=performance.now(); TRAFFIC.reset(); TRAFFIC.prebuild(true); const t1=performance.now();
   const geo=new Set(); let by=0, cmB=0; TRAFFIC.pool.forEach(q=>{ const g=q._mk&&q._mk.g; if (!g) return; g.traverse(o=>{ if (!o.isMesh || geo.has(o.geometry)) return; geo.add(o.geometry); for (const k in o.geometry.attributes){ const n=o.geometry.attributes[k].array.byteLength; by+=n; if (k==='cm') cmB+=n; } if (o.geometry.index) by+=o.geometry.index.array.byteLength; }); });
   return {lack:TRAFFIC.lackOn(), prebuildMs:Math.round(t1-t0), geoMB:+(by/1048576).toFixed(1), cmMB:+(cmB/1048576).toFixed(2), welt:WORLD.id}; });
 console.log(JSON.stringify(r));
 await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); $('simW').value=0; S.paused=true; TRAFFIC.step=()=>{};
   const mp=me.g.position, h=headingAt(S.dist), f=[Math.sin(h),Math.cos(h)], sd=[f[1],-f[0]]; let k=0;
   TRAFFIC.pool.slice(0,10).forEach(q=>{ const g=q._mk&&q._mk.g; if (!g) return; const d=6+k*2.6, s=(k%2?1:-1)*(1.5+k*0.6); g.position.set(mp.x+f[0]*d+sd[0]*s, mp.y+40, mp.z+f[1]*d+sd[1]*s); g.rotation.set(0,h+k,0); scene.add(g);
     const lk=q._mk.f.lk; if (lk){ TRAFFIC.lackWarm(lk); lk.forEach(x=>{ x.m.material=x.l; }); } k++; });
   window._camFix=[mp.x-f[0]*2, mp.y+41.5, mp.z-f[1]*2, mp.x+f[0]*20, mp.y+40.3, mp.z+f[1]*20]; });
 await p.waitForTimeout(8000);
 const t=await p.evaluate(async(N)=>{ const t=[]; let last=performance.now(); for (let i=0;i<N;i++){ await new Promise(r=>requestAnimationFrame(r)); const n=performance.now(); t.push(n-last); last=n; } t.sort((a,b)=>a-b); const inf=renderer.info; return {median:+t[t.length>>1].toFixed(1), mean:+(t.reduce((a,b)=>a+b,0)/t.length).toFixed(1), drawCalls:inf.render&&inf.render.drawCalls, tris:inf.render&&inf.render.triangles, texturen:inf.memory&&inf.memory.textures, geometrien:inf.memory&&inf.memory.geometries}; }, +(process.env.N||60));
 console.log(JSON.stringify(t)); if (process.env.SHOT) await p.screenshot({path:process.env.SHOT, quality:85});
 await b.close(); })();
