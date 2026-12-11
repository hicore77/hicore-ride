// Dolomiten-Balkone ansehen: window.BALP sammelt Balkone (Mitte, Höhe, Richtung nach außen, Länge, Haustyp). Bilder der N nächsten zum Fahrer. Aufruf: N=4 OUT=/tmp/b.jpg node tbalk.js
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:800,height:450},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await require('./serve')(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{ window.BALP=[]; try{ localStorage.setItem('hicoreRide.gfx','0.35'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1&ktx=uastc&gter=2'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='dolo'; $('bots').value='0'; BIKE='road'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:200}); await p.waitForTimeout(20000);
 const L=await p.evaluate(()=>{ const c=camera.position; const types={}; BALP.forEach(q=>types[q[6]]=(types[q[6]]||0)+1); return {n:BALP.length, types, near:BALP.map(q=>[Math.hypot(q[0]-c.x,q[1]-c.z),q]).sort((a,b)=>a[0]-b[0]).slice(0,40).map(x=>x[1])}; });
 console.log(L.n, JSON.stringify(L.types)); const N=+(process.env.N||4); let k=0;
 for (const q of L.near){ if (k>=N) break; if (k && L.near.slice(0,L.near.indexOf(q)).some(o=>Math.hypot(o[0]-q[0],o[1]-q[1])<25)) continue; k++;
  await p.evaluate(q=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; const l=Math.hypot(q[3],q[4])||1, ox=q[3]/l, oz=q[4]/l; window._camFix=[q[0]+ox*9-oz*4, q[2]+0.5, q[1]+oz*9+ox*4, q[0], q[2]+0.3, q[1]]; window.__F0=FRC; },q);
  await p.waitForFunction(()=>FRC>=window.__F0+30,null,{timeout:1600000,polling:500}); await p.screenshot({path:process.env.OUT.replace('.jpg','_'+k+'.jpg'),quality:85,type:'jpeg'}); console.log(k, JSON.stringify(q.map(v=>typeof v==='number'?Math.round(v*10)/10:v))); }
 console.log(errs.length?errs.slice(0,5).join('\n'):'Fehler: none'); await b.close(); })();
