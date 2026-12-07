// 0.45.0: Ampeln (Anlagen aus OSM, Halten bei Rot für Fahrer/Autos, Stau) und Einbahn-Verkehr auf dem Ring prüfen
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); if (process.env.PRE) await p.addInitScript(process.env.PRE); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message)); p.on('console',m=>{ if (/ampel|einbahn|verkehr/i.test(m.text())) console.log('C',m.text().slice(0,200)); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const r=await p.evaluate(()=>{ window.requestAnimationFrame=()=>0; const out={};
   out.inst=AMP.inst.map(I=>({id:I.id, k:I.kind, x:Math.round(I.x), z:Math.round(I.z), nax:I.nax, T:I.prog.T, ap:I.ap.map(a=>(gStreet(a.E)||'?')+'/'+a.ax+(a.ow?'E':'')+(a.main?'H':''))}));
   out.nInst=AMP.n; out.nSL=AMP.sl.length; out.nLamps=AMP.lamps?AMP.lamps.im.count:0; out.drawAmp=0; scene.traverse(o=>{ if (o.isMesh && o.parent && o.parent.name==='ampeln') out.drawAmp++; });
   const D=gnRG(), A=gAdj(D);
   /* Strecke über den Ring: ab Ringkante legal weiter, immer die erste erlaubte Ringkante, sonst geradeaus */
   const ring=D.edges.find(E=>E.street==='Karl-Liebknecht-Ring' && E.ow), path=[]; let e=ring.k, from=ring.ow>0?ring.a:ring.b;
   for (let i=0;i<40;i++){ const E=D.edges[e], dir=E.a===from?0:1, to=dir?E.a:E.b; path.push({e,dir}); const nx=(A[to]||[]).filter(k=>k!==e && D.canGo(k,to)); if (!nx.length) break; nx.sort((x,y)=>((/Ring|Zirkus|Töpfer|Heine|Theater/.test(D.edges[y].street||'')?1:0)-(/Ring|Zirkus|Töpfer|Heine|Theater/.test(D.edges[x].street||'')?1:0))); e=nx[0]; from=to; }
   const R=gRoute(path,'test-ring'); setRoute(R); S.dist=20; S.dir=1; meP.v=0;
   out.ringL=Math.round(L); out.ringStreets=[...new Set(path.map(q=>D.edges[q.e].street))];
   const rt=ampRoute(); out.routeStops=rt?rt.f.map(x=>[Math.round(x.d), x.sl.I.id]):null; out.routeStopsB=rt?rt.b.length:null;
   /* Einbahn: 60 Gegenverkehr-Wünsche */
   TRAFFIC.MAXA=8; let bad=0, sp=0; for (let i=0;i<60;i++){ TRAFFIC.act.slice().forEach(c=>TRAFFIC.kill(c)); TRAFFIC.pool.forEach(q=>q.busy=false); TRAFFIC.spawn(0.1); TRAFFIC.act.forEach(c=>{ sp++; if (c.cd!==S.dir && TRAFFIC.owAt(c.d)) bad++; }); }
   out.ow={spawned:sp, oncomingOnOneway:bad, lanes:TRAFFIC.act.map(c=>c.lane||0)};
   let lanes=[0,0]; for (let i=0;i<60;i++){ TRAFFIC.act.slice().forEach(c=>TRAFFIC.kill(c)); TRAFFIC.spawn(0.95); TRAFFIC.act.forEach(c=>lanes[c.lane?1:0]++); } out.lanesSame=lanes;
   /* Wenden auf Einbahn */
   S.ut=null; turnAround(); out.turnRefused=!S.ut && (S.dir||1)===1;
   /* Fahrer an roter Ampel */
   TRAFFIC.act.slice().forEach(c=>TRAFFIC.kill(c)); TRAFFIC.nextT=1e9;
   if (rt && rt.f.length){ const st=rt.f[0], I=st.sl.I, ax=st.sl.ax; const now=Date.now()/1000; const setPh=(want)=>{ for (let o=0;o<I.prog.T;o+=0.5){ I.off=o; if (ampStK(I,ax,now+0.5)===want && ampStK(I,ax,now+12)===want) return true; } return false; };
     setPh('r'); S.dist=st.d-160; meP.v=8; AMP.on=true; const log=[]; let tt=0;
     for (; tt<40; tt+=0.05){ meP.v=Math.min(9, meP.v+1.2*0.05); ampRider(0.05); S.dist+=meP.v*0.05; if (Math.round(tt*20)%40===0) log.push([+tt.toFixed(0), Math.round(st.d-S.dist), +meP.v.toFixed(1)]); }
     out.rider={stopGap:+(st.d-S.dist).toFixed(2), v:+meP.v.toFixed(2), state:ampSt(st.sl), log:log.slice(0,14)};
     /* Autos: zwei Autos in Streckenrichtung kommen an die rote Ampel (Fahrer steht weit weg) */
     const kl=[]; const ok=TRAFFIC.kill.bind(TRAFFIC); TRAFFIC.kill=c=>{ kl.push((new Error().stack.split('\n')[2]||'').slice(-60)+' r='+Math.round(TRAFFIC.rel(c.d))+' d='+Math.round(c.d)+' L='+Math.round(L)+' S='+Math.round(S.dist)); ok(c); }; out.kl=kl;
     S.dist=st.d-600; meP.v=0; TRAFFIC.pk=pts; setPh('r'); TRAFFIC.spawn(0.95); TRAFFIC.spawn(0.95); const cs=TRAFFIC.act.slice(); cs.forEach((c,i)=>{ c.mode='drive'; c.d=st.d-140-i*25; c.v=12; c.lat=c.latT=-roadWAt(c.d)/4; c.lane=0; });
     for (let t2=0;t2<25;t2+=0.05) TRAFFIC.step(0.05,true);
     out.cars=cs.map(c=>({toLine:+(st.d-c.d).toFixed(1), v:+c.v.toFixed(2), len:TRAFFIC.types[c.ti].len, alive:TRAFFIC.act.includes(c)}));
     /* Grün: fahren wieder an */
     out.gOK=setPh('g'); out.gDbg=cs.map(c=>{ const n=ampNext(c.d,c.cd,110); return [n&&+n.dd.toFixed(1), n&&ampSt(n.sl), n&&n.sl.I.id, c._ag&&c._ag.I.id, c._as&&c._as.I.id, c.mode, TRAFFIC.act.includes(c)]; }); for (let t2=0;t2<6;t2+=0.05) TRAFFIC.step(0.05,true); out.carsGreen=cs.map(c=>+c.v.toFixed(1));
   }
   /* Querverkehr: Fahrer steht an der Ringzufahrt der Anlage, Querachse erst Rot, dann Grün */
   { const I=AMP.inst.find(J=>J.ap.some(a=>a.sl!==undefined)||1) ; }
   { const st=rt.f.find(x=>x.sl.I.kind==='k'); if (st){ const I=st.sl.I; S.dist=st.d-8; meP.v=0; TRAFFIC.pk=pts; TRAFFIC.act.slice().forEach(c=>TRAFFIC.kill(c)); const now=Date.now()/1000; const cross=I.ap.find(a=>a.ax!==st.sl.ax);
       let o0=0; for (let o=0;o<I.prog.T;o+=0.5){ I.off=o; if (ampStK(I,cross.ax,now+1)==='r' && ampStK(I,cross.ax,now+15)==='r'){ o0=o; break; } }
       const xl=[]; let viol=0, maxN=0, stopped=0; for (let t2=0;t2<20;t2+=0.05){ TRAFFIC.xT=Math.min(TRAFFIC.xT,0.5); TRAFFIC.step(0.05,true); maxN=Math.max(maxN,TRAFFIC.xact.length); TRAFFIC.xact.forEach(c=>{ const dd=c.X.sStop-c.s; if (dd<-1 && dd>-3 && c.v>0.5 && ampStK(I,c.X.ax,Date.now()/1000)!=='g' && !c._ag) viol++; if (c.v<0.2 && dd>0 && dd<40) stopped++; }); }
       out.xtr={inst:I.id, maxN, viol, stoppedFrames:stopped, cars:TRAFFIC.xact.map(c=>({toLine:+(c.X.sStop-c.s).toFixed(1), v:+c.v.toFixed(1), L:Math.round(c.X.L)}))}; } }
   { const t0=performance.now(); AMP.rc=new WeakMap(); ampRoute(); const t1=performance.now(); for (let i=0;i<1000;i++){ AMP.keys.forEach(K=>K.st=''); ampTick(); } const t2=performance.now(); for (let i=0;i<1000;i++) ampNext(S.dist,1,110); const t3=performance.now();
     const g=new THREE.Group(); const t4=performance.now(); ampBuild(g); const t5=performance.now(); for (let i=0;i<200;i++) TRAFFIC.xStep(0.016,true); const t6=performance.now();
     out.cost={routeMs:+(t1-t0).toFixed(2), tickAllChangeUs:+((t2-t1)).toFixed(2), nextUs:+((t3-t2)).toFixed(2), buildMs:+(t5-t4).toFixed(1), xStepUs:+((t6-t5)*5).toFixed(1)}; }
   /* 0.45.1: Fahrer fährt bei abgeschaltetem Ampelhalt bei Rot über die Kreuzung, Querachse grün: Querautos bremsen und hupen */
   { const st=rt.f.find(x=>x.sl.I.kind==='k'); if (st){ const I=st.sl.I, now=Date.now()/1000; TRAFFIC.act.slice().forEach(c=>TRAFFIC.kill(c)); TRAFFIC.xact.slice().forEach(c=>TRAFFIC.xKill(c)); const cross=I.ap.find(a=>a.ax!==st.sl.ax);
       for (let o=0;o<I.prog.T;o+=0.5){ I.off=o; if (ampStK(I,cross.ax,now+1)==='g' && ampStK(I,cross.ax,now+12)==='g') break; }
       let horns=0; const oh=TRAFFIC.horn.bind(TRAFFIC); TRAFFIC.horn=(...a)=>{ horns++; oh(...a); };
       AMP.on=false; TRAFFIC.pk=pts; S.dist=st.d-200; meP.v=0; for (let t2=0;t2<6;t2+=0.05){ TRAFFIC.xT=Math.min(TRAFFIC.xT,0.3); TRAFFIC.step(0.05,true); }
       const n0=TRAFFIC.xact.length; S.dist=st.d-45; meP.v=8; let minD=99, brk=0;
       for (let t2=0;t2<12;t2+=0.05){ ampRider(0.05); S.dist+=meP.v*0.05; TRAFFIC.step(0.05,true); const P=posAt(S.dist); TRAFFIC.xact.forEach(c=>{ const d=Math.hypot(c.o.position.x-P.x,c.o.position.z-P.z); minD=Math.min(minD,d); if (c.yl>0) brk++; }); }
       out.redrun={xBefore:n0, minDist:+minD.toFixed(1), brakingFrames:brk, horns}; AMP.on=true; } }
   const dbg=[]; [[5117.7,-4383.3],[4649,-5944],[5197,-4197]].forEach(([x,z])=>{ const Dd=gnData(); const nn=Dd.nodes.map((n,i)=>[i,Math.round(Math.hypot(n.x-x,n.z-z)),Dd.adj[i].length]).filter(q=>q[1]<60); const rr=zgRoadAt(x,z); dbg.push({x,z,nn,road:rr?[Math.round(Math.hypot(rr.x-x,rr.z-z)),gStreet(rr.E)]:null}); }); out.dbg=dbg;
   return out; });
 console.log(JSON.stringify({nInst:r.nInst,nSL:r.nSL,nLamps:r.nLamps,drawAmp:r.drawAmp}));
 r.inst.forEach(I=>console.log(JSON.stringify(I)));
 delete r.inst; console.log(JSON.stringify(r)); console.log(errs.slice(0,5).join('\n')||'no errors'); await b.close(); })();
