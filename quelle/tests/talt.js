// 0.172.0 Ausweichen: Fahrer überholt Alltagsradler links, Autos fahren nicht hindurch. W=insel. PRE='window.OLD_ALTPASS=1' = alt. RV=Fahrertempo
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE '+e.message));
 const W=process.env.W||'insel';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); if (process.env.PRE) await p.evaluate(process.env.PRE); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(W=>{ selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, W);
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.waitForFunction(()=>{ try{ TRAFFIC.reset(); TRAFFIC.prebuild(true); return TRAFFIC.pool.length>=21 && TRAFFIC.pool.every(q=>q._mk); }catch(e){ return false; } },null,{timeout:300000,polling:2000}).catch(()=>console.log('modelle fehlen'));
 const res=await p.evaluate(async([RV,N])=>{ window.requestAnimationFrame=()=>0; const out=[]; { const f=altCarCy; window.__TRC=[]; window.altCarCy=function(TR,c,T,vt,W,half,p){ const r=f(TR,c,T,vt,W,half,p); if (window.__TRC.length<400 && c.cd===1){ const o=altObst()[0]; if (o){ const q=altRelOf(o,p,headingAt(c.d)); if (q.rel>-10 && q.rel<120 && (window.__TRN=(window.__TRN||0)+1)%5===0) window.__TRC.push([Math.round(q.rel), +q.lat.toFixed(2), +c.lat.toFixed(2), +c.latT.toFixed(2), +c.v.toFixed(1), +r.toFixed(1), c.cyP||0, c.mode]); } } return r; }; }
   for (let run=0; run<N; run++){ S.dist=[500,1200,1900,2600,3300][run%5]; S.dir=1; TRAFFIC.reset(); cyrClear(); window.__CD=null; CYR.t=1e9; placeRider(me,S.dist,TRAFFIC.rLane,false);
     const rs=-(S.dir||1), H=spzPath(30-120, 30+260, rs, -0.65); if (!H){ out.push({run, err:'kein Pfad'}); continue; }
     const c={H, s:120, dir:1, v:3.6, fig:{fig:'alltag_05', W:null}, g:null, t:0, ca:0}; CYR.list.push(c);
     for (let i=0;i<200 && !c.g;i++){ cyrStep(0.01); await new Promise(r=>setTimeout(r,50)); }
     if (!c.g){ out.push({run, err:'keine Figur', on:altOn(), run2:S.running, n:CYR.list.length, w:!!c.fig.W, busy:JSON.stringify(ALT.busy), fb:Object.keys(window.FIG_B64||{}).length}); continue; }
     let minD=1e9, minLat=1e9, carMin=1e9, carSide=1e9, carN=0, passed=false, rlMax=-9; const dt=0.05; TRAFFIC.spawn(0.6); const seen=new Set();
     for (let t=0;t<60;t+=dt){ if (Math.abs(t-12)<dt/2) TRAFFIC.spawn(0.6); meP.v=RV; S.dist+=RV*dt; placeRider(me,S.dist,TRAFFIC.rLane,false); TRAFFIC.step(dt,true); cyrStep(dt);
       if (!c.g || !CYR.list.includes(c)) break; const mp=me.g.position, q=c.g.position, h=headingAt(S.dist), hx=Math.sin(h), hz=Math.cos(h), dx=q.x-mp.x, dz=q.z-mp.z, al=dx*hx+dz*hz, sd=dx*hz-dz*hx;
       const d=Math.hypot(dx,dz); minD=Math.min(minD,d); if (Math.abs(al)<1.5) minLat=Math.min(minLat, Math.abs(sd)); if (al<-3) passed=true; rlMax=Math.max(rlMax, TRAFFIC.rLane);
       for (const car of TRAFFIC.act.concat(TRAFFIC.nv?TRAFFIC.nv.cars:[])){ if (!car.o) continue; const cq=car.o.position; carMin=Math.min(carMin, Math.hypot(cq.x-q.x,cq.z-q.z)); const Tt=TRAFFIC.types[car.ti], ch=car.o.rotation.y, cdx=q.x-cq.x, cdz=q.z-cq.z, hh=headingAt(car.d)+(car.cd<0?Math.PI:0), ca=cdx*Math.sin(hh)+cdz*Math.cos(hh), cs=Math.abs(cdx*Math.cos(hh)-cdz*Math.sin(hh)); if (Math.abs(ca)<Tt.len*0.5+0.4){ const g0=cs-(Tt.w||1.9)/2-0.3; if (g0<carSide && car.cd===S.dir) window.__CD={g:+g0.toFixed(2), cyP:car.cyP||0, mode:car.mode, lat:+car.lat.toFixed(2), latT:+car.latT.toFixed(2), v:+car.v.toFixed(1), cd:car.cd, ov:!!car.ov}; carSide=Math.min(carSide, g0); if (!seen.has(car)){ seen.add(car); carN++; } } } }
     out.push({run, passed, minD:+minD.toFixed(2), minLat:+minLat.toFixed(2), rlMax:+rlMax.toFixed(2), carMin:+carMin.toFixed(1), carSide:+carSide.toFixed(2), carN, dbg:window.__CD, trc:window.__TRC.splice(0), W0:+roadWAt(S.dist).toFixed(1)}); }
   return out; }, [+(process.env.RV||8), +(process.env.N||4)]);
 console.log(JSON.stringify(res)); await b.close(); })();
