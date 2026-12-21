// Fahrerfigur sichtbar? Startet Welt W, prüft nach N Bildern GLB-Fahrer: Eltern, layers, visible, frustumCulled, Abstand Kamera, GSP-Ausgelagert. SHOT=bild.png
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext(Object.assign({viewport:{width:480,height:270}}, process.env.IPAD?{userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}:{}));
 await serve(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300)));
 p.on('console',m=>{ const t=m.text(); if (/Fahrer|Kleid|GSP|Grafikspeicher/i.test(t)) console.log('CON',t.slice(0,300)); });
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx',JSON.stringify(+(process.env.GFX||0.5))); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} });
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 const info=()=>p.evaluate(()=>{ const R=me.glb; const out={glb:!!R, body:me.body.visible, meG:me.g.visible, meParent:me.g.parent&&(me.g.parent===scene?'scene':me.g.parent.name||me.g.parent.type), pos:me.g.position.toArray().map(v=>Math.round(v))};
   if (R){ out.holder=R.holder.visible; out.holderParent=!!R.holder.parent; const M=[]; R.holder.traverse(o=>{ if (o.isMesh){ let v=true,q=o; while(q){ if(!q.visible) v=false; q=q.parent; } M.push({n:o.name, skin:!!o.isSkinnedMesh, lm:o.layers.mask, vis:v, fc:o.frustumCulled, gsp:(typeof GSP!=='undefined'&&GSP.off.has(o)), hrLm:o._hrLm, mat:o.material&&o.material.visible, op:o.material&&o.material.opacity}); } }); out.meshes=M; }
   out.cam=camera.layers.mask; try{ const g=t=>t?{gone:GSP.gone&&GSP.gone.has(t), live:GSP.live&&GSP.live.has(t), keep:!!t._gspKeep}:null; out.kleidTex=g(KLEID.tex); const M=[]; me.glb.holder.traverse(o=>{ if(o.isSkinnedMesh){ const m=o.material; M.push({map:g(m.map), map0:g(m.userData.map0), tns:(m.userData.kl&&m.userData.kl.tns||[]).map(n=>g(n.value))}); } }); out.tex=M; const KP=[]; try{ for (const [t] of GSP.live) if (t._gspKeep) KP.push((t.name||'')+(t.image&&t.image.width?' '+t.image.width+'x'+t.image.height:'')+(t._gspPin?' pin':'')); }catch(e){} out.keep=KP; out.gsp={nTU:GSP.nTU, nTK:GSP.nTK, live:GSP.live&&GSP.live.size}; }catch(e){ out.e=String(e); } return out; });
 console.log('Menü', JSON.stringify(await info()));
 const t0=Date.now(); await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },process.env.W||'dolo'); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:200});
 console.log('Start nach', Math.round((Date.now()-t0)/1000),'s'); console.log('Fahrt', JSON.stringify(await info()));
 await p.waitForFunction(n=>GFXR.fN>=n,(await p.evaluate(()=>GFXR.fN))+(+process.env.N||40),{timeout:900000});
 console.log('nach N Bildern', JSON.stringify(await info()));
 if (process.env.WAIT){ await p.waitForTimeout(+process.env.WAIT); console.log('nach WAIT', JSON.stringify(await info())); }
 if (process.env.SHOT) await p.screenshot({path:process.env.SHOT});
 console.log(errs.length?errs.slice(0,10).join('\n'):'Fehler: none'); await b.close(); })();
