// 0.32.1 Grafik-Neustart: lädt Zittau (Sim-Watt), Kamera fest am Olbersdorfer See (V0 wie tzan), dann
// 1) künstlicher Kontextverlust (WEBGL_lose_context) -> automatischer Neustart, 2) Knopf „⟳ Grafik“, 3) stehende Bildschleife (requestAnimationFrame abgeklemmt).
// Prüft je Schritt: Fahrzeit/Strecke/HUD laufen weiter, Bild danach wieder da. Bilder nach OUT (a_vorher, b_nach_verlust, c_nach_knopf, d_nach_stall).
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const WG=!!process.env.WG; const b=await chromium.launch({args:WG?['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--enable-features=Vulkan']:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:+(process.env.VW||800),height:+(process.env.VH||450)}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>{ errs.push('PE '+(e.stack||e.message).slice(0,400)); console.log('PE', (e.stack||e.message).slice(0,300)); }); p.on('console',m=>{ const t=m.text(); if (/Grafik|gfx|Nachbearbeitung|warm|GPU/.test(t)) console.log('  [log]', t.slice(0,200)); if (m.type()==='error') errs.push('E '+t.slice(0,300)); });
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?'+(WG?'wg=1':'gl=1')+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; $('bots').value='0'; BIKE='road'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='mittag'; ATMO.apply(); $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 const out=process.env.OUT||'/tmp/tgfx'; require('fs').mkdirSync(out,{recursive:true}); await p.evaluate(()=>{ TRAFFIC.nextT=1e9; $('simW').value=250; });
 const [x,z,h,lx,lz]=JSON.parse(process.env.V0||'[2453,-4700,5,2480,-4675]'); if (process.env.STOP1) process.env.__s='1';
 await p.evaluate(([x,z,h,lx,lz])=>{ window._camFix=[x,terrainH(x,z)+h,z,lx,terrainH(lx,lz),lz]; },[x,z,h,lx,lz]);
 try{ await p.evaluate(([x,z])=>kcWait([{x,z}],700,240000),[x,z]); }catch(e){ console.log('kcWait', String(e).slice(0,100)); }
 const st=()=>p.evaluate(()=>({t:+S.time.toFixed(1), odo:Math.round(S.odo||0), hud:$('time').textContent, frc:window.FRC, fi:window.FPSINFO, pipe:POST.pipe===undefined?'u':POST.pipe?'ja':'null', dres:DRES.k, pr:renderer.getPixelRatio(), cw:renderer.domElement.width, sh:renderer.shadowMap.enabled, rc:renderer.info.render.calls, fN:GFXR.fN, wN:GFXR.wN, dup:GFXR.dup, busy:GFXR.busy, n:GFXR.n, lost:!!renderer._isDeviceLost, ready:GPU_READY, be:window.GPU_BACKEND, cv:FREECV.size, cvb:[...FREECV].filter(t=>t.userData.cvb).length}));
 const shcmp=async tag=>{ const r=await p.evaluate(async()=>{ const w=n=>new Promise(r=>{ const f0=FRC; const iv=setInterval(()=>{ if (FRC>=f0+n){ clearInterval(iv); r(); } },50); }); await w(3); const a=renderer.info.render.calls; renderer.shadowMap.enabled=false; await w(3); const b=renderer.info.render.calls; renderer.shadowMap.enabled=true; await w(3); const c=renderer.info.render.calls; const L=[]; scene.traverse(o=>{ if (o.isLight && o.castShadow) L.push(o.type+(o.shadow.map?(' map '+o.shadow.map.width):' ohne map')); }); return {mit:a, ohne:b, wieder:c, L}; }); console.log('Schatten', tag, JSON.stringify(r)); };
 const frames=async n=>{ const f0=await p.evaluate(()=>FRC); await p.waitForFunction(([f0,n])=>FRC>=f0+n,[f0,n],{timeout:900000}); };
 const shot=async n=>{ await p.screenshot({timeout:180000,path:out+'/'+n+'.png'}); };
 const waitRestart=async n0=>{ await p.waitForFunction(n0=>GFXR.n>n0 && !GFXR.busy,n0,{timeout:1800000,polling:1000}); };
 await frames(20);
 if (!process.env.NOMEM) console.log('Speicher', JSON.stringify(await p.evaluate(()=>{ const seen=new Set(), by={}; let tex=0, geo=0; const gs=new Set();
   const tb=t=>{ if (!t || seen.has(t)) return; seen.add(t); const im=t.image||{}; let w=im.width||0, h=im.height||0; if (t.isRenderTargetTexture){ return; } if (t.isDataArrayTexture||t.isData3DTexture){ w*=1; h*=(im.depth||1); }
     const bpp=(t.type===THREE.FloatType?16:t.type===THREE.HalfFloatType?8:4); const mb=w*h*bpp*(t.generateMipmaps!==false && t.minFilter!==THREE.LinearFilter && t.minFilter!==THREE.NearestFilter?1.33:1)/1048576; tex+=mb; const k=((t.name||(im.src||'').split('/').pop()||(im.constructor&&im.constructor.name)||'?').slice(0,24)+' '+w+'x'+h+' @'+(window.__ON||'')).slice(0,80); by[k]=(by[k]||0)+mb; };
   scene.traverse(o=>{ if (o.geometry && !gs.has(o.geometry)){ gs.add(o.geometry); for (const k in o.geometry.attributes){ const a=o.geometry.attributes[k]; geo+=(a.array?a.array.byteLength:0)/1048576; } if (o.geometry.index) geo+=o.geometry.index.array.byteLength/1048576; }
     if (o.isInstancedMesh && o.instanceMatrix) geo+=o.instanceMatrix.array.byteLength/1048576;
     let q=o, nm=''; while(q && !nm){ nm=q.name; q=q.parent; } window.__ON=nm; const ms=o.material?(Array.isArray(o.material)?o.material:[o.material]):[]; ms.forEach(m=>{ for (const k in m){ const v=m[k]; if (v && v.isTexture) tb(v); } const fx=m.userData&&m.userData.fx; if (fx) try{ JSON.stringify(fx,(kk,v)=>{ if (v && v.isTexture){ tb(v); return 0; } return v; }); }catch(e){} }); });
   const top=Object.entries(by).sort((a,b)=>b[1]-a[1]).slice(0,40).map(([k,v])=>k+' '+v.toFixed(1));
   const ri=renderer.info&&renderer.info.memory; return {texMB:+tex.toFixed(0), nTex:seen.size, geoMB:+geo.toFixed(0), nGeo:gs.size, info:ri, top, leafHi:leafHiRes(), gfx:$('gfx').value}; })));
 if (process.env.STOPMEM){ await shot('m'); await p.evaluate(()=>{ const x=40,z=730; window._camFix=[x,terrainH(x,z)+4,z,76,terrainH(76,769)+8,769]; }); try{ await p.evaluate(()=>kcWait([{x:40,z:730}],700,240000)); }catch(e){} await frames(15); await shot('kirche_oybin'); await b.close(); return; }
 await shot('a_vorher'); if (process.env.CTRL){ await p.waitForTimeout(+process.env.CTRL); } let s0=await st(); await p.waitForTimeout(5000); const s0b=await st(); console.log('vorher', JSON.stringify(s0), 'Bilder in 5 s', s0b.frc-s0.frc, 'fN', s0b.fN-s0.fN); s0=s0b;
 await shcmp('vorher');
 if (!process.env.ONLYERR){
 // 1) Kontextverlust
 if (WG) await p.evaluate(()=>$('bGfx').click()); else await p.evaluate(()=>{ renderer.backend.gl.getExtension('WEBGL_lose_context').loseContext(); });
 await p.waitForTimeout(3000); console.log('3 s nach Verlust', JSON.stringify(await st()));
 await waitRestart(s0.n); let s1=await st(); console.log('nach Neustart', JSON.stringify(s1), 'Fahrzeit +', (s1.t-s0.t).toFixed(1), 's, Strecke +', s1.odo-s0.odo, 'm');
 await frames(10); await shot('b_nach_verlust'); await shcmp('nach Verlust');
 // 2) Knopf
 s0=await st(); await p.evaluate(()=>$('bGfx').click()); await waitRestart(s0.n); await frames(10); await shot('c_nach_knopf'); s1=await st(); console.log('nach Knopf', JSON.stringify(s1));
 // 3) Bildschleife steht
 s0=await st(); await p.evaluate(()=>{ window.__raf=window.requestAnimationFrame; window.requestAnimationFrame=()=>0; });
 await p.waitForTimeout(11000); s1=await st(); console.log('11 s ohne Bildschleife', JSON.stringify(s1), 'Fahrzeit +', (s1.t-s0.t).toFixed(1));
 await p.evaluate(()=>{ window.requestAnimationFrame=window.__raf.bind(window); }); await waitRestart(s0.n); await frames(10); await shot('d_nach_stall');
 const s2=await st(); await p.waitForTimeout(5000); const s3=await st(); console.log('nach Stall', JSON.stringify(s3), 'Bilder in 5 s', s3.frc-s2.frc, 'fN', s3.fN-s2.fN, 'wN', s3.wN-s2.wN, 'Fahrzeit +', (s3.t-s2.t).toFixed(1));
 }
 if (process.env.ERRT){ const n0=await p.evaluate(()=>GFXR.n); await p.evaluate(()=>$('bGfx').click()); await waitRestart(n0); await p.evaluate(()=>renderer.onError({api:'WebGPU',type:'GPUOutOfMemoryError',message:'Testfehler'}));
   const tq=Date.now(); await p.waitForFunction(()=>GFXR.log.some(x=>/hochgeladen/.test(x)),null,{timeout:600000,polling:500}); console.log('Texturen neu nach', ((Date.now()-tq)/1000).toFixed(0),'s'); console.log('nach Testfehler', JSON.stringify(await p.evaluate(()=>GFXR.log.slice(-3))));
   await p.evaluate(()=>renderer.onError({api:'WebGPU',type:'GPUOutOfMemoryError',message:'Testfehler 2'})); await p.waitForFunction(n=>GFXR.n>n+1 && !GFXR.busy, n0, {timeout:900000,polling:1000}); await frames(10); await shot('f_nach_retry');
   console.log('nach Retry', JSON.stringify(await p.evaluate(()=>GFXR.log.slice(-4)))); }
 await shot('e_ende'); console.log('ende', JSON.stringify(await st()));
 console.log('Protokoll', JSON.stringify(await p.evaluate(()=>GFXR.log)));
 console.log(errs.length?errs.slice(0,30).join('\n'):'Fehler: none'); await b.close(); })();
