// 0.147.0 Raser: seltene schnelle Fahrzeuge (Sportwagen, Rennmaschine) ziehen außerorts schnell am Fahrer vorbei.
// Zeitraffer ohne Zeichnen. W=zittau (Netzverkehr) | W=insel (Streckenverkehr). Erzwingt Raser per RASER_T0/RASER_DT. SIM=Sekunden, RV=Fahrertempo m/s.
// Je Raser: Tempo max / beim Vorbeiziehen, seitlicher Abstand zum Fahrer, Gegenverkehr nah beim Überholen, Kollisionen, Rotfahrten, Tempo innerorts. PRE='window.OLD_RASER=1' = alt
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message)); p.on('console',m=>{ if (/raser|netzverkehr|verkehr/i.test(m.text()) && !/räder/.test(m.text())) console.log('C',m.text().slice(0,200)); });
 const W=process.env.W||'zittau';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(`window.RASER_T0=4;window.RASER_DT=${process.env.DT||35};`+(process.env.PRE||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(W=>{ selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, W);
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.waitForFunction(()=>{ try{ TRAFFIC.nvReset(); TRAFFIC.reset(); TRAFFIC.prebuild(true); return TRAFFIC.pool.length>=21 && TRAFFIC.pool.every(q=>q._mk); }catch(e){ return false; } },null,{timeout:300000,polling:2000}).catch(()=>console.log('modelle fehlen'));
 const res=await p.evaluate(async([SIM,RV,W])=>{ window.requestAnimationFrame=()=>0; S.running=true; TRAFFIC.on=true;   /* 0.514.0: Start läuft inzwischen später an, ohne das standen null Autos im Test */
   const o={W, old:!!window.OLD_RASER};
   if (W==='zittau'){ setRoute(NET.main); S.dist=L*(+(window.__ST||0.3)); } else S.dist=200; S.dir=1; TRAFFIC.reset(); TRAFFIC.prebuild(true); TRAFFIC.clk=0; TRAFFIC.rasAt=null; TRAFFIC.rareAt=null;
   const dt=0.05, info=new Map(), ev={collide:0, colInfo:[], red:0, riderHit:0, rasN:0, tl:[]}; let tStep=0, steps=0;
   const allCars=()=>TRAFFIC.act.concat(TRAFFIC.nv?TRAFFIC.nv.cars:[]).filter(c=>c.o);
   for (let t=0;t<SIM;t+=dt){ meP.v=RV; S.dist+=meP.v*dt; if (S.dist>=L) S.dist-=L; placeRider(me,S.dist,TRAFFIC.rLane,false); const mp=me.g.position, h=headingAt(S.dist), hx=Math.sin(h), hz=Math.cos(h);
     camera.position.set(mp.x-hx*6, mp.y+2.5, mp.z-hz*6); camera.lookAt(mp.x, mp.y+1, mp.z); camera.updateMatrixWorld();
     const t1=performance.now(); TRAFFIC.step(dt,true); tStep+=performance.now()-t1; steps++;
     const cars=allCars();
     for (const c of cars){ const T=TRAFFIC.types[c.ti], q=c.o.position;
       if (c.ras){ let I=info.get(c); if (!I){ I={m:T.m, ras:Math.round(c.ras*3.6), t0:+t.toFixed(1), vmax:0, vPass:null, side:null, oppNear:1e9, vTown:0, passed:false, maxDec:0, pv:c.v, lat:0, trail:null}; info.set(c,I); ev.rasN++; }
         I.vmax=Math.max(I.vmax, Math.round(c.v*3.6)); I.maxDec=Math.max(I.maxDec, +((I.pv-c.v)/dt).toFixed(1)); I.pv=c.v; I.lat=Math.max(I.lat,+c.lat.toFixed(2));
         const tw=TRAFFIC.town(q.x,q.z); if (tw) I.vTown=Math.max(I.vTown, Math.round(c.v*3.6));
         const dx=q.x-mp.x, dz=q.z-mp.z, al=dx*hx+dz*hz, sd=dx*hz-dz*hx; const dRider=Math.hypot(dx,dz);
         if (Math.abs(al)<T.len*0.5+1 && Math.abs(sd)<8){ const cl=Math.abs(sd)-(T.w||1.9)/2-0.3; I.side=I.side==null?cl:Math.min(I.side,cl); if (I.vPass==null){ I.vPass=Math.round(c.v*3.6); I.rv=Math.round(RV*3.6); I.tw=tw; } }
         if (I.trail==null && dRider<300) I.trail=[]; if (I.trail && I.trail.length<400 && steps%4===0) I.trail.push([+t.toFixed(1), Math.round(al), +sd.toFixed(1), Math.round(c.v*3.6)]);
         if (al>T.len && I.vPass!=null) I.passed=true;
         if (c.lat>0.3) for (const d2 of cars){ if (d2===c) continue; const q2=d2.o.position, dd=Math.hypot(q2.x-q.x,q2.z-q.z); const hd=Math.cos((d2.hd||0)-(c.hd||0)); if (hd<-0.5 && dd<I.oppNear) I.oppNear=Math.round(dd); }
       }
       if (window.__DBGR && c.ras){ for (const d2 of TRAFFIC.act){ if (d2===c||d2.cd!==c.cd) continue; const dd=((d2.d-c.d)*c.cd%L+L)%L; if (dd<60 && (ev.dbg=ev.dbg||[]).length<120) ev.dbg.push([+t.toFixed(2), +dd.toFixed(1), +c.v.toFixed(1), +d2.v.toFixed(1), c.mode, +c.lat.toFixed(1), +c.latT.toFixed(1), +d2.lat.toFixed(1), c.ov?1:0, TRAFFIC.types[d2.ti].m]); } }
       if (c.ov && !c._ovS){ c._ovS=1; ev.ovN=(ev.ovN||0)+1; } if (!c.ov) c._ovS=0;
       if ((c.lat||0)>0.6) for (const d2 of cars){ if (d2===c) continue; const q2=d2.o.position, dd=Math.hypot(q2.x-q.x,q2.z-q.z); if (Math.cos((d2.hd||0)-(c.hd||0))<-0.5 && dd<(ev.oppMin||1e9)){ ev.oppMin=Math.round(dd); ev.oppInfo={t:+t.toFixed(1), a:TRAFFIC.types[c.ti].m, ov:!!c.ov, ras:!!c.ras, av:+c.v.toFixed(1), bv:+d2.v.toFixed(1)}; } }
       if (c.ampW!=null && c.ampW<0.5 && c.v>3) ev.red++;
       const dR=Math.hypot(q.x-mp.x,q.z-mp.z); if (dR<1.6){ ev.riderHit++; (ev.hit=ev.hit||[]).length<5 && ev.hit.push({t:+t.toFixed(1), m:TRAFFIC.types[c.ti].m, ras:!!c.ras, v:+c.v.toFixed(1), lat:+(c.lat||0).toFixed(1), rl:+TRAFFIC.rLane.toFixed(1), x:Math.round(q.x), z:Math.round(q.z), ps:!!c.passing, ov:c.ov||0, ab:+(c.abort||0).toFixed(1), md:c.mode}); }
       for (const d2 of cars){ if (d2===c) continue; const q2=d2.o.position; if (Math.hypot(q2.x-q.x,q2.z-q.z)<2.0){ ev.collide++; if (ev.colInfo.length<6) ev.colInfo.push({t:+t.toFixed(1), a:TRAFFIC.types[c.ti].m, ar:!!c.ras, av:+c.v.toFixed(1), b:TRAFFIC.types[d2.ti].m, bv:+d2.v.toFixed(1), aov:!!c.ov, bov:!!d2.ov, alat:+(c.lat||0).toFixed(1), blat:+(d2.lat||0).toFixed(1), tw:TRAFFIC.town(q.x,q.z), x:Math.round(q.x), z:Math.round(q.z)}); } }
     }
     if (steps%400===1) ev.tl.push([Math.round(t), cars.length, TRAFFIC.town(mp.x,mp.z)?'ort':'land', Math.round(mp.x), Math.round(mp.z)]);
   }
   o.end={clk:+TRAFFIC.clk.toFixed(1), rasAt:+(TRAFFIC.rasAt||0).toFixed(1), maxa:TRAFFIC.MAXA, busyRare:TRAFFIC.pool.filter(q=>q.rare&&q.busy).length, freeRas:TRAFFIC.pool.filter(q=>q.rare&&!q.busy&&TRAFFIC.rasType(TRAFFIC.types[q.ti])).length, act:TRAFFIC.act.map(c=>({m:TRAFFIC.types[c.ti].m, ras:!!c.ras, mode:c.mode, v:+c.v.toFixed(1), r:Math.round(TRAFFIC.rel(c.d)), lat:+c.lat.toFixed(1)})), nv:(TRAFFIC.nv.cars||[]).filter(c=>c.ras).length};
   o.rasers=[...info.values()].map(I=>{ const tr=I.trail; delete I.trail; if (window.__TRAIL) I.trail=tr; return I; }); Object.assign(o, ev, {collide:ev.collide/2, msStep:+(tStep/steps).toFixed(3), errN:TRAFFIC._nveN, errMsg:TRAFFIC._nveMsg}); return o; }, [+(process.env.SIM||600), +(process.env.RV||7), W]);
 console.log(JSON.stringify(res,null,1)); console.log('errs',errs.slice(0,5)); await b.close(); })();
