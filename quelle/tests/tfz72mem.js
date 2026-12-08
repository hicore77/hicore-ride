// 0.72.0 Vorrat der Verkehrsfahrzeuge: Bauzeit (reset + prebuild), Dreiecke, Texturen (Pixel, geschätzte MB unkomprimiert / ASTC), je Typ gezählt. PRE='window.OLD_CARS72=1' = alt. N=Wiederholungen
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:480,height:270}}); await serve(ctx);
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message)); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld=window.__W||'sonne'; $('bots').value='0'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 const r=await p.evaluate((N)=>{ const out=[]; for (let i=0;i<N;i++){ TRAFFIC.act.slice().forEach(c=>TRAFFIC.kill(c)); TRAFFIC._keep=null; TRAFFIC.pool=[]; TRAFFIC.cache.clear(); TRAFFIC.types.forEach(T=>{ T._sp=null; }); const t0=performance.now(); TRAFFIC.reset(); const t1=performance.now(); TRAFFIC.prebuild(true); const t2=performance.now();
     const tex=new Map(), geo=new Set(); let tri=0, objs=0; const types={};
     TRAFFIC.pool.forEach(q=>{ const m=TRAFFIC.types[q.ti].m; types[m]=(types[m]||0)+1; const g=q._mk&&q._mk.g; if (!g) return; objs++; g.traverse(o=>{ if (!o.isMesh) return; const ge=o.geometry; if (ge && !geo.has(ge)){ geo.add(ge); tri+=(ge.index?ge.index.count:ge.attributes.position.count)/3; } const mt=o.material; if (mt && mt.map && mt.map.image && !tex.has(mt.map)){ const im=mt.map.image; tex.set(mt.map, [im.width||0, im.height||0, !!mt.map.isCompressedTexture]); } }); });
     let px=0; tex.forEach(v=>{ px+=v[0]*v[1]; });
     out.push({resetMs:Math.round(t1-t0), prebuildMs:Math.round(t2-t1), pool:TRAFFIC.pool.length, gebaut:objs, typen:Object.keys(types).length, dreiecke:Math.round(tri), texturen:tex.size, texMB_rgba:+(px*4*1.333/1048576).toFixed(1), texMB_astc:+(px*1.333/1048576).toFixed(1), types}); }
   return out; }, +(process.env.N||3));
 r.forEach(o=>console.log(JSON.stringify(o))); await b.close(); })();
