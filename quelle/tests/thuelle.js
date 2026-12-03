// 0.66.0: gemerkte Geländehülle prüfen. Lauf 1 rechnet und merkt (IndexedDB), Lauf 2 (gleicher Browser-Kontext, Seite neu geladen) setzt sie ein. Verglichen werden die Höhen des Grobgeländes
// (müssen Bit für Bit gleich sein), die Zeit „Welt bauen“ und die Zahl der Objekte/Dreiecke der Welt. Aufruf: node thuelle.js
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await require('./serve')(ctx);
 await ctx.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); const out=[], errs=[];
 for (let k=0;k<3;k++){ const p=await ctx.newPage(); p.on('pageerror',e=>errs.push(e.message)); if (k===2) await p.addInitScript(()=>{ window.OLD_HULLC=1; window.OLD_GNNEAR=1; });
  await p.goto('http://127.0.0.1:8765/index.html?gl=1&ktx=uastc&gter=2'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000}); await p.evaluate(async()=>{ await (window.PROPS_READY||0); await (window.KZ_READY||0); }); await p.waitForTimeout(2000);
  await p.evaluate(()=>{ selWorld='dolo'; $('bots').value='0'; BIKE='road'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:100}); await p.waitForTimeout(1500);
  out.push(await p.evaluate(()=>{ let big=null; worldGroup.traverse(m=>{ if (m.isMesh && m.geometry && m.geometry.attributes.luk && (!big || m.geometry.attributes.position.count>big.geometry.attributes.position.count)) big=m; });
    const a=big.geometry.attributes.position.array; let h1=0, h2=0; const u=new Uint32Array(a.buffer,a.byteOffset,a.length); for (let i=0;i<u.length;i++){ h1=(h1+u[i])|0; h2=(Math.imul(h2,31)+u[i])|0; }
    let tris=0, meshes=0; worldGroup.traverse(m=>{ if (m.isMesh && m.geometry){ meshes++; const g=m.geometry; tris+=(g.index?g.index.count:g.attributes.position.count)/3; } });
    return {bauen:Math.round(LOADT.b), gemerkt:LOADT.hc, info:diagInfo().slice(0,90), punkte:a.length/3, h1, h2, meshes, tris:Math.round(tris), vorlauf:window.PREROLL}; })); await p.close(); }
 console.log(JSON.stringify(out,null,1)); const ok=out[0].h1===out[1].h1 && out[0].h2===out[1].h2 && out[1].h1===out[2].h1 && out[1].h2===out[2].h2 && out[1].gemerkt===1 && !out[0].gemerkt && !out[2].gemerkt;
 console.log(ok?'GLEICH: gerechnet, gemerkt und alt (OLD_HULLC+OLD_GNNEAR) liefern dasselbe Grobgelände':'ABWEICHUNG'); console.log(errs.length?errs.slice(0,5).join('\n'):'Fehler: none'); await b.close(); process.exit(ok?0:1); })();
