// 0.177.0 Gegenverkehr: Fahrer wartet hinter Alltagsradler, bis ein entgegenkommendes Auto vorbei ist. Geisterauto in TRAFFIC.nv.cars. RV=Fahrertempo
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE '+e.message));
 const W=process.env.W||'insel';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); if (process.env.PRE) await p.evaluate(process.env.PRE); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(W=>{ selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, W);
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.waitForFunction(()=>{ try{ TRAFFIC.reset(); TRAFFIC.prebuild(true); return TRAFFIC.pool.length>=21 && TRAFFIC.pool.every(q=>q._mk); }catch(e){ return false; } },null,{timeout:300000,polling:2000}).catch(()=>console.log('modelle fehlen'));
 const res=await p.evaluate(async([RV])=>{ window.requestAnimationFrame=()=>0; const out=[]; if (window.__GAP) ALT_GAP.cy=window.__GAP;
   for (const ONC of [1,0]){ S.dist=1200; S.dir=1; TRAFFIC.reset(); cyrClear(); CYR.t=1e9; placeRider(me,S.dist,TRAFFIC.rLane,false);
     const H=spzPath(30-120, 30+260, -1, -0.65); if (!H){ out.push({err:'kein Pfad'}); continue; }
     const c={H, s:120, dir:1, v:3.6, fig:{fig:'alltag_05', W:null}, g:null, t:0, ca:0}; CYR.list.push(c);
     for (let i=0;i<200 && !c.g;i++){ cyrStep(0.01); await new Promise(r=>setTimeout(r,50)); }
     const gd={d:S.dist+170}, ghost={o:{position:new THREE.Vector3()}, hd:0, mode:'drive', cd:-1, nv:1, onR:0, v:12}; if (ONC) TRAFFIC.nv.cars.push(ghost);
     const tr=[]; let passT=null, ghostPass=null; const dt=0.05;
     for (let t=0;t<30;t+=dt){ if (ONC){ gd.d-=12*dt; const q=posAt(gd.d), h=headingAt(gd.d); ghost.o.position.set(q.x+Math.cos(h)*1.75, q.y, q.z-Math.sin(h)*1.75); ghost.hd=h+Math.PI; if (gd.d<S.dist && ghostPass==null) ghostPass=+t.toFixed(1); }
       meP.v=Math.max(meP.v, 0); if (!(TRAFFIC.altHold)) meP.v=Math.min(RV, meP.v+1.5*dt); S.dist+=meP.v*dt; placeRider(me,S.dist,TRAFFIC.rLane,false); TRAFFIC.step(dt,true); cyrStep(dt);
       const o=altObst()[0]; if (!o) break; const r=altRelOf(o, me.g.position, headingAt(S.dist)); if (r.rel<0 && passT==null) passT=+t.toFixed(1);
       if (Math.round(t/dt)%10===0) tr.push([+t.toFixed(1), +r.rel.toFixed(1), +r.lat.toFixed(2), +meP.v.toFixed(1), TRAFFIC.altHold||0, +(gd.d-S.dist).toFixed(0)]); }
     if (ONC){ const i=TRAFFIC.nv.cars.indexOf(ghost); if (i>=0) TRAFFIC.nv.cars.splice(i,1); }
     out.push({ONC, passT, ghostPass, tr}); }
   return out; }, [+(process.env.RV||8)]);
 console.log(JSON.stringify(res)); await b.close(); })();
