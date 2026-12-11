// 0.206.0 Bilder: Fahrplanzug (RBN-Zug oder Dampfzug) von der Seite. ORT=GTFS-Halt (Zittau), CLOCK=Minuten (421), ART=rb|dampf, OUT=Präfix
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:1100,height:620}}); await serve(ctx);
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message));
 await p.addInitScript(`window.BUS_CLOCK=${process.env.CLOCK||421};window.BUS_DAY=1;`);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='mittag'; ATMO.apply(); $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 await p.evaluate((ORT)=>{ const s=ZUGFP.S.find(q=>q[2]===ORT); zgApplyStart({x:s[0],z:s[1]}); $('simW').value=0; document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); }, process.env.ORT||'Zittau');
 await p.waitForTimeout(3000);
 const ART=process.env.ART||'rb';
 const info=await p.evaluate(async(ART)=>{ const wait=ms=>new Promise(r=>setTimeout(r,ms)); for (let i=0;i<240;i++){ meP.v=0; const T=ART==='dampf'?(ZSB.train&&ZSB.train.fp?ZSB.train:null):RBN.tr.find(t=>t.fp); if (T && T.cars[0].o.position.lengthSq()>1){ window.__T=T; return {linie:T.fp.nm||'DRB', s:Math.round(T.s), v:T.v, uhr:BUSFPS.clock().toFixed(1), info:ZFP.info()}; } await wait(1000); } return {fehler:'kein Zug', info:ZFP.info()}; }, ART);
 console.log(JSON.stringify(info)); if (info.fehler){ await b.close(); return; }
 const views=[['seite',[-14,3.0,4],[0,2.0,-4]],['schraeg',[-9,4.5,26],[0,2,0]]];
 for (const [nm,cp,tp] of views){
   await p.evaluate(([cp,tp])=>{ const c=window.__T.cars[0].o, a=c.localToWorld(new THREE.Vector3(...cp)), t=c.localToWorld(new THREE.Vector3(...tp)); window._camFix=[a.x,a.y,a.z,t.x,t.y,t.z]; window.__F0=FRC; },[cp,tp]);
   await p.waitForFunction(()=>FRC>=window.__F0+8,null,{timeout:1600000}); await p.screenshot({timeout:300000,path:(process.env.OUT||'/tmp/zug')+'_'+nm+'.jpg',quality:84}); console.log('shot',nm); }
 await b.close(); })();
