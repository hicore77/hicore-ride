// 0.100.0 Zittau: Dreiecke der ganzen Szene an mehreren Streckenpunkten (Wald, Ort), alt gegen neu. Aufruf: TAG=neu [PRE='window.OLD_EZZ=1'] [KM=2] [N=10] node tezz.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300)));
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; $('bots').value='0'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 await p.evaluate(()=>{ TRAFFIC.nextT=1e9; $('simW').value=0; });
 const KM=+(process.env.KM||2), N=+(process.env.N||10); let sA=0, sI=0, sF=0;
 for (let i=0;i<N;i++){ const d=i*KM*1000; await p.evaluate(d=>{ S.dist=d; snapCam=true; },d); await p.waitForTimeout(9000); await p.evaluate(()=>{ window.__F0=FRC; }); await p.waitForFunction(()=>FRC>=window.__F0+4,null,{timeout:600000});
  const r=await p.evaluate(()=>{ const tri=g=>(g.index?g.index.count:g.attributes.position.count)/3; let all=0, inst=0, wald=0; const fs=new Set(); (GT.tiles?[...GT.tiles.values()]:[]).forEach(t=>{ if (t&&t.fo&&t.fo.grp) fs.add(t.fo.grp); });
    scene.traverseVisible(o=>{ if (!o.isMesh||!o.geometry) return; const c=o.isInstancedMesh?o.count:1, t=c*tri(o.geometry); all+=t; if (o.isInstancedMesh) inst+=t; let q=o.parent; while(q){ if (fs.has(q)){ wald+=t; break; } q=q.parent; } });
    return [Math.round(all),Math.round(inst),Math.round(wald),Math.round(S.dist)]; });
  sA+=r[0]; sI+=r[1]; sF+=r[2]; console.log('PUNKT', r[3], 'alle', r[0], 'instanziert', r[1], 'wald', r[2]); }
 const m=await p.evaluate(()=>renderer.info.memory.total); console.log('SUMME alle', sA, 'instanziert', sI, 'wald', sF, 'speicher', Math.round(m/1048576),'MB');
 console.log('FEHLER', errs.length?errs.join('\n'):'none'); await b.close(); })();
