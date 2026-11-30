// 0.43.0: Kosten des Kachelwalds (Bäume, Sträucher, Felsen, Zäune) in einem Ausschnitt: Bauzeit gtForest, Instanzen je Art, Zaun-Ecken; vorher/nachher vergleichen
// Aufruf: X=4600 Z=-5600 R=1200 node tforcost.js   (ROOT=… für einen anderen Build)
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const p=await (await b.newContext({viewport:{width:640,height:360}})).newPage(); await serve(p);
 const errs=[]; p.on('pageerror',e=>errs.push(e.message.slice(0,200)));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 const X=+(process.env.X||4600), Z=+(process.env.Z||-5600), R=+(process.env.R||1200);
 await p.evaluate(({X,Z})=>{ START_PICK={x:X,z:Z,n:'T'}; selWorld='zittau'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='mittag'; ATMO.apply(); $('bSim').click(); },{X,Z});
 await p.waitForFunction(()=>S.running,null,{timeout:1500000}); await p.evaluate(()=>{ $('simW').value=0; TRAFFIC.nextT=1e9; });
 await p.evaluate(({X,Z,R})=>kcWait([{x:X,z:Z}],R+800,300000),{X,Z,R}).catch(e=>console.log('kcWait',String(e).slice(0,80)));
 const r=await p.evaluate(({X,Z,R})=>{ const S=GT.S, by={}; let ms=0, mx=0, cells=0, fv=0, inst=0;
   for (let i=Math.floor((X-R)/S); i<=Math.floor((X+R)/S); i++) for (let j=Math.floor((Z-R)/S); j<=Math.floor((Z+R)/S); j++){ if (Math.hypot((i+0.5)*S-X,(j+0.5)*S-Z)>R) continue; cells++;
     const t0=performance.now(); const o=gtForest(i,j); const dt=performance.now()-t0; ms+=dt; mx=Math.max(mx,dt); if (!o) continue;
     o.types.forEach(T=>{ by[T.k]=(by[T.k]||0)+T.L.length; inst+=T.L.length; }); o.grp.children.forEach(m=>{ if (m.userData.fence && m.geometry.attributes.position) fv+=m.geometry.attributes.position.count; }); GT.grp.remove(o.grp); }
   return {zellen:cells, bauMs:Math.round(ms), maxZelleMs:Math.round(mx), baeume:inst, zaunEcken:fv, arten:by, dop:GT.dopN}; },{X,Z,R});
 console.log(JSON.stringify(r)); console.log(errs.slice(0,3).join('\n')||'keine Seitenfehler'); await b.close(); })();
