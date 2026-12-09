// 0.183.0 Netzautos (Zittau, Alltag „alle“) überholen Alltagsradler mit 1,5 m Luft. PRE=window.OLD_NVCYP=1 = alt (nur dahinter). SIM, RV
// 0.183.0 Netzautos (Zittau, Alltag „alle“) überholen Alltagsradler mit 1,5 m Luft. PRE=window.OLD_NVCYP=1 = alt (nur dahinter). SIM, RV
// 0.183.0 Netzautos (Zittau, Alltag „alle“) überholen Alltagsradler mit 1,5 m Luft. PRE=window.OLD_NVCYP=1 = alt (nur dahinter). SIM, RV
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message)); p.on('console',m=>{ if (/raser|netzverkehr|verkehr/i.test(m.text()) && !/räder/.test(m.text())) console.log('C',m.text().slice(0,200)); });
 const W=process.env.W||'zittau';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate("localStorage.setItem('hicoreRide.alltag','alle');"+(process.env.PRE||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(W=>{ selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, W);
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const res=await p.evaluate(async([SIM,RV])=>{ window.requestAnimationFrame=()=>0; window.altDay=()=>true; const o={on:altOn(), old:!!window.OLD_NVCYP};
   setRoute(NET.main); S.dist=L*(+(window.__ST||0.3)); S.dir=1; TRAFFIC.reset(); TRAFFIC.prebuild(true); cyrClear(); CYR.t=0;
   const dt=0.05; let minGap=1e9, passes=0, cyPn=0, thru=0, spawned=0, minInfo=null; const st=new Map(), seenCy=new Set();
   for (let t=0;t<SIM;t+=dt){ if (Math.round(t/dt)%40===0) await new Promise(r=>setTimeout(r,0)); meP.v=RV; S.dist+=meP.v*dt; if (S.dist>=L) S.dist-=L; placeRider(me,S.dist,TRAFFIC.rLane,false); const mp=me.g.position, h=headingAt(S.dist), hx=Math.sin(h), hz=Math.cos(h);
     camera.position.set(mp.x-hx*6, mp.y+2.5, mp.z-hz*6); camera.lookAt(mp.x, mp.y+1, mp.z); camera.updateMatrixWorld();
     if (CYR.t>5) CYR.t=5; TRAFFIC.step(dt,true); try{ cyrStep(dt); }catch(e){ o.cyErr=String(e); }
     for (const cy of CYR.list){ if (!cy.g) continue; if (!seenCy.has(cy)){ seenCy.add(cy); spawned++; } const q=cy.g.position, ch=cy.g.rotation.y;
       for (const c of TRAFFIC.nv.cars){ if (!c.o) continue; const T=TRAFFIC.types[c.ti], cq=c.o.position, d=Math.hypot(cq.x-q.x,cq.z-q.z); if (d>30) continue; const hh=c.hd||0, fx=Math.sin(hh), fz=Math.cos(hh);
         if (fx*Math.sin(ch)+fz*Math.cos(ch)<0.5) continue; const dx=q.x-cq.x, dz=q.z-cq.z, al=dx*fx+dz*fz, la=Math.abs(dx*fz-dz*fx); if (c.cyP && !c._cyc){ c._cyc=1; cyPn++; }
         const k=st.get(c)||{}; if (k.cy===cy && k.al>0 && al<0) passes++; st.set(c,{cy, al});
         if (Math.abs(al)<T.len*0.5+0.4){ const g=la-(T.w||1.9)/2-0.35; if (g<minGap){ minGap=g; minInfo={g:+g.toFixed(2), cyP:c.cyP||0, v:+c.v.toFixed(1), lat:+(c.lat||0).toFixed(2), latT:+(c.latT||0).toFixed(2)}; } if (g<0.2) thru++; } } } }
   Object.assign(o,{spawned, passes, cyPn, minGap:+minGap.toFixed(2), thru, minInfo}); return o; }, [+(process.env.SIM||300), +(process.env.RV||2)]);
 console.log(JSON.stringify(res)); console.log('errs', errs.slice(0,5)); await b.close(); })();
