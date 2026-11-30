// 0.40.0: Stehen die nachgetragenen OSM-Gebäude (zg2/osm_gebaeude.json) im Spiel? Start am Olbersdorfer See, prüft je Gebäude, ob Hausgeometrie im Grundriss liegt.
// Aufruf: node tbldsee.js   (R=Radius um den Start, Standard 600 m; SHOT=datei.png für ein Bild)
const {chromium}=require('playwright'); const serve=require('./serve'); const L=require('../zg2/osm_gebaeude.json');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const p=await (await b.newContext({viewport:{width:900,height:520}})).newPage(); await serve(p); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message.slice(0,200)));
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx',JSON.stringify('0.7')); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 const sp=JSON.parse(process.env.SP||'{"x":3000,"z":-4835,"n":"See"}');
 await p.evaluate((sp)=>{ START_PICK=sp; selWorld='zittau'; $('bots').value='0'; BIKE='gravel'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='mittag'; ATMO.apply(); $('bSim').click(); },sp);
 await p.waitForFunction(()=>S.running,null,{timeout:1500000}); await p.evaluate(()=>{ $('simW').value=0; TRAFFIC.nextT=1e9; });
 try{ await p.evaluate((sp)=>kcWait([{x:sp.x,z:sp.z}],700,240000),sp); }catch(e){ console.log('kcWait',String(e).slice(0,80)); }
 await p.waitForTimeout(+(process.env.WAIT||60)*1000);
 if (process.env.EVAL){ console.log(JSON.stringify(await p.evaluate(process.env.EVAL))); await b.close(); return; }
 const R=+(process.env.R||600), near=L.filter(q=>Math.hypot(q[3]-sp.x,q[4]-sp.z)<R);
 const r=await p.evaluate((near)=>{ const hit=new Array(near.length).fill(0); const v=new THREE.Vector3();
   scene.traverse(o=>{ if (!o.isMesh || o.isInstancedMesh || !o.geometry || !o.geometry.attributes.position) return; const HM=GT.hm?Object.values(GT.hm):[]; const ms=Array.isArray(o.material)?o.material:[o.material]; if (!ms.some(m=>HM.includes(m))) return;
     const P=o.geometry.attributes.position; o.updateMatrixWorld(); for (let i=0;i<P.count;i+=3){ v.fromBufferAttribute(P,i).applyMatrix4(o.matrixWorld); for (let k=0;k<near.length;k++){ const n=near[k]; const s=Math.sqrt(n[2])/2+1; if (Math.abs(v.x-n[3])<s && Math.abs(v.z-n[4])<s) hit[k]++; } } });
   return hit; },near);
 let ok=0; near.forEach((q,i)=>{ if (r[i]) ok++; else console.log('fehlt im Bild:',q.join(' ')); });
 console.log('nachgetragen im Umkreis',near.length,'mit Geometrie',ok);
 if (process.env.SHOT){ const [x,z,lx,lz]=JSON.parse(process.env.CAM||'[2990,-4800,3060,-4900]'); await p.evaluate(([x,z,lx,lz])=>{ window._camFix=[x,terrainH(x,z)+6,z,lx,terrainH(lx,lz)+3,lz]; },[x,z,lx,lz]); await p.waitForTimeout(8000); await p.screenshot({path:process.env.SHOT}); }
 console.log(errs.slice(0,5).join('\n')||'keine Seitenfehler'); await b.close(); })();
