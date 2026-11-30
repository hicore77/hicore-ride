// 0.41.0: Kosten der Gebäude je Kachel (Bauzeit gtHouses, Ecken, MB Geometrie) in einem Ausschnitt; vorher/nachher vergleichen
// Aufruf: X=4600 Z=-5600 R=1200 node tbldcost.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const p=await (await b.newContext({viewport:{width:640,height:360}})).newPage(); await serve(p);
 const errs=[]; p.on('pageerror',e=>errs.push(e.message.slice(0,200)));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 const X=+(process.env.X||4600), Z=+(process.env.Z||-5600), R=+(process.env.R||1200);
 await p.evaluate(({X,Z})=>{ START_PICK={x:X,z:Z,n:'T'}; selWorld='zittau'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='mittag'; ATMO.apply(); $('bSim').click(); },{X,Z});
 await p.waitForFunction(()=>S.running,null,{timeout:1500000}); await p.evaluate(()=>{ $('simW').value=0; TRAFFIC.nextT=1e9; });
 await p.evaluate(({X,Z,R})=>kcWait([{x:X,z:Z}],R+800,300000),{X,Z,R}).catch(e=>console.log('kcWait',String(e).slice(0,80)));
 const r=await p.evaluate(({X,Z,R})=>{ const BI=gtBldIndex(); let n=0, ms=0, v=0, by=0, cells=0, mx=0; BI.forEach((L,k)=>{ const [i,j]=k.split(',').map(Number); if (Math.hypot((i+0.5)*GT.S-X,(j+0.5)*GT.S-Z)>R) return; cells++; n+=L.length; const t0=performance.now(); const g=gtHouses(i,j); const dt=performance.now()-t0; ms+=dt; mx=Math.max(mx,dt); if (g){ g.traverse(o=>{ if (o.geometry){ for (const a of Object.values(o.geometry.attributes)){ by+=a.array.byteLength; } if (o.geometry.attributes.position) v+=o.geometry.attributes.position.count; } }); g.parent&&g.parent.remove(g); g.traverse(o=>o.geometry&&o.geometry.dispose()); } });
   return {zellen:cells, gebaeude:n, bauMs:Math.round(ms), maxZelleMs:Math.round(mx), ecken:v, geoMB:+(by/1048576).toFixed(1)}; },{X,Z,R});
 console.log(JSON.stringify(r)); console.log(errs.slice(0,3).join('\n')||'keine Seitenfehler'); await b.close(); })();
