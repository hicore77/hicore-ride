// 0.40.0: Welche KTX2-Texturen (0.39.0) werden erst während der Fahrt umgewandelt? Zittau am See, WebGPU (SwiftShader), iPad-Kennung.
// Aufruf: WAIT=90 node tkzlate.js   (QS='&ktxz=0' zum Vergleich)
const {chromium}=require('playwright'); const serve=require('./serve'); const L=require('../ktx/z/liste.json');
(async()=>{ const b=await chromium.launch({channel:'chromium', args:['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--enable-features=Vulkan']});
 const ctx=await b.newContext({viewport:{width:800,height:450}, userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true});
 const p=await ctx.newPage(); await serve(p); const errs=[]; p.on('pageerror',e=>errs.push('PE '+(e.message).slice(0,200)));
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx',JSON.stringify('0.7')); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} });
 await p.goto('http://127.0.0.1:8765/index.html?x=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate((sp)=>{ if (sp) START_PICK=sp; selWorld='zittau'; $('bots').value='0'; BIKE='gravel'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='mittag'; ATMO.apply(); $('bSim').click(); }, process.env.SP?JSON.parse(process.env.SP):null);
 await p.waitForFunction(()=>S.running,null,{timeout:1500000}); const tRun=await p.evaluate(()=>performance.now());
 await p.waitForTimeout(+(process.env.WAIT||90)*1000);
 const r=await p.evaluate(()=>({tl:KZ.tl||[], t0:KZ.t0, n:KZ.n, tc:KZ.ms.tc, props:(window.PROP_LIST||[]).length, bpos:(()=>{ const a=posAt(S.dist); return [Math.round(a.x),Math.round(a.z)]; })()}));
 const late=r.tl.filter(q=>q[0]>tRun); console.log('Start Fahrt nach',((tRun-r.t0)/1000).toFixed(1),'s; Umwandlungen gesamt',r.tl.length,'davon während der Fahrt',late.length,'Summe ms',late.reduce((a,q)=>a+q[2],0),'Pos',r.bpos);
 late.forEach(q=>console.log('+'+((q[0]-tRun)/1000).toFixed(1)+' s',q[2]+' ms',q[3]+' px',(L[q[1]]||{}).src||q[1]));
 console.log(errs.slice(0,5).join('\n')||'keine Seitenfehler'); await b.close(); })();
