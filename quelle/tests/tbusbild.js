// 0.201.0 Bild eines haltenden Linienbusses mit sitzenden Fahrgästen (Fahrplanbus). OUT=Präfix, CLOCK=Minuten (Standard 8*60), AT='[x,z]' Fahrerstandort
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:1100,height:620}}); await serve(ctx);
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message));
 await p.addInitScript(`window.BUS_CLOCK=${process.env.CLOCK||480};window.BUS_DAY=1;window.BUS_ALLSTOP=1;`);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='mittag'; ATMO.apply(); $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 const AT=JSON.parse(process.env.AT||'[4590,-5990]');
 await p.evaluate((AT)=>{ zgApplyStart({x:AT[0],z:AT[1]}); $('simW').value=0; document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); },AT);
 await p.waitForTimeout(3000);
 await p.waitForFunction(()=>{ try{ TRAFFIC.prebuild(true); return TRAFFIC.pool.every(q=>q._mk); }catch(e){ return false; } },null,{timeout:600000,polling:3000}).catch(()=>console.log('modelle?'));
 const info=await p.evaluate(async()=>{ const wait=ms=>new Promise(r=>setTimeout(r,ms)); TRAFFIC.busPre(); await wait(15000);
   const rp=posAt(S.dist); let c=null; for (let t=0;t<900 && !c;t+=0.05){ meP.v=0; if (!TRAFFIC.nv.cars.some(o=>o.bus)) TRAFFIC.busSpawnFP(rp,null,20,900); TRAFFIC.step(0.05,true);
     c=TRAFFIC.nv.cars.find(o=>o.bus && o.bus.st===1 && o.bm && o.bm.dK>0.9); if ((t*20|0)%100===0) await wait(0); }
   if (!c) return {fehler:'kein haltender Bus'}; c.bus.dw=1e6; window.__BUS=c;
   const L=TRAFFIC.busLines().L[c.bus.li]; return {linie:L.ref, ziel:L.to, fahrt:c.bus.trip&&c.bus.trip.key, fahrgaeste:c.bm.pax&&c.bm.pax.n, uhr:BUSFPS.clock().toFixed(1)}; });
 console.log(JSON.stringify(info)); if (info.fehler){ await b.close(); return; }
 const views=[['seite',[-6.5,1.9,0.8],[0,1.45,0.2]],['schraeg',[-7,2.6,11],[0,1.4,1]],['innen',[0.1,1.9,4.6],[0,1.3,-4]]];
 for (const [nm,cp,tp] of views){
   await p.evaluate(([cp,tp])=>{ const c=window.__BUS, a=c.o.localToWorld(new THREE.Vector3(...cp)), t=c.o.localToWorld(new THREE.Vector3(...tp)); window._camFix=[a.x,a.y,a.z,t.x,t.y,t.z]; window.__F0=FRC; },[cp,tp]);
   await p.waitForFunction(()=>FRC>=window.__F0+8,null,{timeout:1600000}); await p.screenshot({timeout:300000,path:(process.env.OUT||'/tmp/bus')+'_'+nm+'.jpg',quality:84}); console.log('shot',nm); }
 await b.close(); })();
