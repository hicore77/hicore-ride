// 0.184.0 Gegenverkehr überholt einen Radler am Rand nicht, wenn du entgegenkommst (wartet oder bleibt in seiner Hälfte). PRE=window.OLD_CYFRONT=1 = alt. Sonneninsel
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE '+e.message));
 const W=process.env.W||'insel';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); if (process.env.PRE) await p.evaluate(process.env.PRE); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(W=>{ selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, W);
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.waitForFunction(()=>{ try{ TRAFFIC.reset(); TRAFFIC.prebuild(true); return TRAFFIC.pool.length>=21 && TRAFFIC.pool.every(q=>q._mk); }catch(e){ return false; } },null,{timeout:300000,polling:2000}).catch(()=>console.log('modelle fehlen'));
 const res=await p.evaluate(async()=>{ window.requestAnimationFrame=()=>0; window.altDay=()=>true; const out=[];
   for (const R of [40,70,100,120,140,170,200]){ S.dist=1200; S.dir=1; TRAFFIC.reset(); cyrClear(); CYR.t=1e9; meP.v=6; placeRider(me,S.dist,TRAFFIC.rLane,false);
     const H=spzPath(R-140, R+140, 1, -0.65); if (!H){ out.push({R, err:'pfad'}); continue; }
     const cy={H, s:140, dir:-1, v:4, fig:{fig:'alltag_03', W:null}, g:null, t:0, ca:0}; CYR.list.push(cy);
     for (let i=0;i<200 && !cy.g;i++){ cyrStep(0.01); await new Promise(r=>setTimeout(r,50)); }
     const n0=TRAFFIC.act.length; TRAFFIC.spawn(0.2); const car=TRAFFIC.act.find(c=>c.cd===-1); if (!car){ out.push({R, err:'kein auto'}); continue; } car.d=S.dist+250; car.v=19;
     let minGap=1e9, onSide=0, cyP=0, minCyGap=1e9; const dt=0.05;
     for (let t=0;t<25;t+=dt){ meP.v=6; S.dist+=6*dt; placeRider(me,S.dist,TRAFFIC.rLane,false); TRAFFIC.step(dt,true); cyrStep(dt); if (!car.o) continue; if (car.cyP) cyP=1;
       const T=TRAFFIC.types[car.ti], cw=(T.w||1.9)/2, mp=me.g.position, q=car.o.position, hh=headingAt(car.d)+Math.PI, fx=Math.sin(hh), fz=Math.cos(hh), dx=mp.x-q.x, dz=mp.z-q.z, al=dx*fx+dz*fz, la=dx*fz-dz*fx;
       if (al>-T.len && al<60 && car.lat+cw>0.05) onSide=Math.max(onSide, +(car.lat+cw).toFixed(2));
       if (Math.abs(al)<T.len*0.5+1) minGap=Math.min(minGap, Math.abs(la)-cw-0.3);
       if (cy.g){ const cq=cy.g.position, ex=cq.x-q.x, ez=cq.z-q.z, a2=ex*fx+ez*fz, l2=Math.abs(ex*fz-ez*fx); if (Math.abs(a2)<T.len*0.5+0.5) minCyGap=Math.min(minCyGap, l2-cw-0.35); } }
     out.push({R, cyP, onSide, riderGap:+minGap.toFixed(2), cyGap:+minCyGap.toFixed(2)}); }
   return out; });
 console.log(JSON.stringify(res)); await b.close(); })();
