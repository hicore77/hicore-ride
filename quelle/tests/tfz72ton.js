// 0.72.0 Motorklang der neuen Fahrzeuge: laufen die Aufnahmen (Puffer geladen), entsteht je Fahrzeug eine Tonquelle ohne Fehler, welche Aufnahme. Zeitraffer wie tnv.js (seltene Fahrzeuge alle 20 s).
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require('./serve')(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(()=>{ window.RARE_T0=3; window.RARE_DT=20; }); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.waitForFunction(()=>{ try{ return AMB && AMB.ctx && AMB.buf && AMB.buf.e_klein && AMB.buf.e_mrenn; }catch(e){ return false; } },null,{timeout:120000,polling:1000}).catch(()=>console.log('Ton nicht bereit'));
 const r=await p.evaluate(async()=>{ const out={ctx:!!(AMB&&AMB.ctx), state:AMB&&AMB.ctx&&AMB.ctx.state, buf:Object.keys(AMB.buf||{}).filter(k=>/^e_/.test(k)).map(k=>k+':'+AMB.buf[k].duration.toFixed(2)), seen:{}, err:[]};
   window.requestAnimationFrame=()=>0; TRAFFIC.nvReset(); TRAFFIC.reset(); TRAFFIC.prebuild(true); setRoute(NET.main); S.dist=L*0.3; S.dir=1; const dt=0.05;
   for (let t=0;t<400;t+=dt){ meP.v=7; S.dist+=meP.v*dt; if (S.dist>=L) S.dist-=L; placeRider(me,S.dist,TRAFFIC.rLane,false); const mp=me.g.position; TRAFFIC.step(dt,true);
     try{ TRAFFIC.carAudio(dt, mp); }catch(e){ if (out.err.length<3) out.err.push(String(e.stack||e).slice(0,300)); }
     for (const c of TRAFFIC.nv.cars.concat(TRAFFIC.act)){ const T=TRAFFIC.types[c.ti]; if (!T.snd) continue; const q=c.o.position, d=Math.hypot(q.x-mp.x,q.z-mp.z), s=out.seen[T.m]=out.seen[T.m]||{dMin:1e9, au:0, eng:null, vmax:0}; s.dMin=Math.min(s.dMin,Math.round(d)); if (c.au){ s.au++; s.eng=c.eng; s.buf=c.au.s.buffer===AMB.buf[T.snd.k]; s.rate=+c.au.s.playbackRate.value.toFixed(2); } s.vmax=Math.max(s.vmax,Math.round(c.v*3.6)); } }
   return out; });
 console.log(JSON.stringify(r,null,1)); console.log('errs',errs.slice(0,5)); await b.close(); })();
