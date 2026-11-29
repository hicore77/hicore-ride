// 0.34.2 gelandete Blätter am Hang geneigt (LEAVES.tilt)
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:800,height:450}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400)));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ START_PICK={x:3190,z:-4140,n:'See'}; selWorld='zittau'; $('bots').value='0'; BIKE='gravel'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 const r=await p.evaluate(()=>{ const out=[]; for (const [x,z] of [[2937,-4010],[2968,-4005],[3049,-4016],[3190,-4140]]){ const l={x,z}; LEAVES.tilt(l); const n=l.tq?new THREE.Vector3(0,1,0).applyQuaternion(l.tq):null; out.push([x,z,n?+(Math.acos(n.y)*57.3).toFixed(1):0]); } return out; });
 console.log('NEIGUNG Grad', JSON.stringify(r)); await p.waitForTimeout(3000);
 console.log(errs.length?errs.join('\n'):'Fehler: none'); await b.close(); })();
