// 0.254.0 Vollstart: Ladeanzeige (Schritt + Restzeit) sekündlich mitschreiben, danach PREROLL.V, Restzeit-Schätzung gegen echt, was in den ersten 60 Bildern noch neu dazukommt.
// N=2 = zweimal hintereinander starten (gleiches Profil: 2. Start nutzt die gemerkten Dauern). Alt: PRE='window.OLD_VOLLSTART=1'
// Aufruf: W=zittau IPAD=1 N=2 node tvollstart.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext(Object.assign({viewport:{width:480,height:270}}, process.env.IPAD?{userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}:{}));
 await serve(ctx); const gfx=process.env.GFX||'0.7';
 await ctx.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',JSON.stringify(g)); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },gfx);
 if (process.env.PRE) await ctx.addInitScript(process.env.PRE);
 for (let run=1; run<=+(process.env.N||1); run++){
  const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300)));
  await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
  const t0=Date.now(); await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },process.env.W||'zittau');
  let lastTxt=''; while (true){ const r=await p.evaluate(()=>({run:S.running, st:($('loadstep')||{}).textContent, eta:($('loadeta')||{}).textContent, cur:LETA.cur})).catch(()=>null); if (!r) break;
    const txt=r.cur+' | '+r.st+' | '+r.eta; if (txt!==lastTxt){ console.log('  '+Math.round((Date.now()-t0)/1000)+' s  '+txt); lastTxt=txt; } if (r.run) break; await new Promise(z=>setTimeout(z,1000)); }
  const a=await p.evaluate(()=>({PR:window.PREROLL, LE:window.LETA_LAST, fN:GFXR.fN, obj:(()=>{ let n=0; scene.traverse(o=>{ if (o.geometry) n++; }); return n; })(), kach:GT.tiles?GT.tiles.size:0, far:LW.far.length, gsp:(()=>{ try{ return gspInfo(); }catch(e){ return String(e); } })(), mem:renderer.info.memory}));
  console.log('Lauf',run,'Start nach',Math.round((Date.now()-t0)/1000),'s',JSON.stringify(a));
  await p.waitForFunction(n=>GFXR.fN>=n,a.fN+60,{timeout:900000});
  const c=await p.evaluate(()=>({obj:(()=>{ let n=0; scene.traverse(o=>{ if (o.geometry) n++; }); return n; })(), kach:GT.tiles?GT.tiles.size:0, lw:LW.n, lwf:LW.nf||0, wl:WL.n, gsp:(()=>{ try{ return gspInfo(); }catch(e){ return String(e); } })()}));
  console.log('  nach 60 Bildern: neu Objekte',c.obj-a.obj,'Kacheln',c.kach-a.kach,'nachkompiliert',c.lw,'davon fern',c.lwf, 'WL',c.wl,c.gsp);
  console.log(errs.length?errs.slice(0,10).join('\n'):'  Fehler: none'); await p.close(); }
 await b.close(); })();
