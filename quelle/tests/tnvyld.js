// 0.97.0 Netzautos achten die Vorfahrt des Fahrers: Knoten auf der Strecke, an denen eine niederrangige Straße einmündet. Je Knoten ein Netzauto auf der Nebenstraße so
// einsetzen, dass es zugleich mit dem Fahrer (RV m/s, fährt durch) ankommt. Gezählt: Auto im Knoten, während der Fahrer drin ist (Abstand < 4 m = „überfahren“), Auto hält vor der Linie.
// N = Anzahl Knoten, PRE='window.ONLY=<Knoten>' = nur dieser Knoten mit Verlauf alle 0,2 s, PRE='window.OLD_NVYLD=1' = alt. Ausgabe auch Zeichen-Zuordnung (YLD.sgStat).
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message)); p.on('console',m=>{ if (/vorfahrt|netzauto/i.test(m.text())) errs.push(m.text().slice(0,200)); });
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.waitForFunction(()=>{ try{ TRAFFIC.nvReset(); TRAFFIC.reset(); TRAFFIC.prebuild(true); return TRAFFIC.pool.every(q=>q._mk||q.police); }catch(e){ return false; } },null,{timeout:300000,polling:2000}).catch(()=>console.log('modelle fehlen'));
 const res=await p.evaluate(async([N,RV])=>{ window.requestAnimationFrame=()=>0; window.TRAIN=0; window.toast=()=>{}; const D=GN.rg, out={sg:null, knoten:0, faelle:0, ueberfahren:0, haelt:0, durch:0, ohneAuto:0, ev:[]};
   try{ yldSigns(); out.sg=YLD.sgStat; }catch(e){ out.sg='-'; }
   const cand=[], seen=new Set(); const scan=(R,name)=>{ try{ setRoute(R); }catch(e){ return; } for (const s of [1,-1]){ for (let d=2; d<L-2; d+=40){ for (const r of yldRouteNodes(d,s,40)){ if (r.dn<0 || seen.has(r.n+':'+s)) continue; const nd=D.nodes[r.n];
       if (TRAFFIC.nvDeg(r.n)<3) continue; if (gnRBAt(nd.x,nd.z,3)) continue; if (AMP.sl && AMP.sl.some(sl=>Math.hypot(sl.x-nd.x,sl.z-nd.z)<45)) continue; const rr=yldRankN(r.Ein,r.n);
       for (const k of TRAFFIC.nvAdj(r.n)){ const E=D.edges[k]; if (!E || E===r.Ein || E===r.Eout || !TRAFFIC.nvDrv(E) || E.dup!=null) continue; const from=E.a===r.n?E.b:E.a; if (!TRAFFIC.nvCan(E,from)) continue; if (yldRankN(E,r.n)<=rr) continue;
         seen.add(r.n+':'+s); cand.push({R, name, s, d0:((d+s*r.dn)%L+L)%L, n:r.n, k, from, rr, re:yldRankN(E,r.n)}); break; } } } } };
   scan(NET.main,'main'); (NET.routes||[]).slice(0,40).forEach((R,i)=>scan(R,'r'+i)); out.knoten=cand.length;
   let K=[]; for (let i=0;i<cand.length && K.length<N;i+=Math.max(1,Math.floor(cand.length/N))) K.push(cand[i]); if (window.ONLY) K=cand.filter(c=>c.n===window.ONLY);
   const dt=1/30;
   for (const c of K){ setRoute(c.R); S.dir=c.s; const D0=55; S.dist=((c.d0-c.s*D0)%L+L)%L; meP.v=RV; YLD.done=-1; YLD._c=null; YLD.tW=0; TRAFFIC.reset(); TRAFFIC.nvReset(); TRAFFIC.nv.init=true; TRAFFIC.nv.spT=1e9; TRAFFIC.prebuild(true);
     placeRider(me,S.dist,TRAFFIC.rLane,false); const E=D.edges[c.k], free=TRAFFIC.freeP().filter(q=>!q.police && !TRAFFIC.types[q.ti].slow); if (!free.length){ out.ohneAuto++; continue; }
     const vC=E.kind==='s'?8.3:(free[0].vU||12); const dC=vC*D0/RV; const sOff=Math.max(0,E.len-dC); const car=TRAFFIC.nvMake(c.k, c.from, sOff, free[0]); if (!car){ out.ohneAuto++; continue; } TRAFFIC.nv.cars.push(car);
     const cut=(car._yJ&&car._yJ.cut)||6; let minD=1e9, stopped=0, inNode=0, maxStop=0, t=0;
     for (t=0;t<25;t+=dt){ TRAFFIC.nv.spT=1e9; S.dist=((S.dist+c.s*meP.v*dt)%L+L)%L; placeRider(me,S.dist,TRAFFIC.rLane,false); const mp=me.g.position; TRAFFIC.step(dt,true); if (!car.o || TRAFFIC.nv.cars.indexOf(car)<0) break;
       const dn=(c.d0-S.dist)*c.s, nd=D.nodes[c.n], q=car.o.position, dq=Math.hypot(q.x-nd.x,q.z-nd.z);
       if (window.ONLY && Math.round(t*30)%6===0){ const nd2=D.nodes[c.n]; out.ev.push(['t'+t.toFixed(1),'dn '+dn.toFixed(1),'car '+(q.x-nd2.x).toFixed(1)+','+(q.z-nd2.z).toFixed(1),'v '+car.v.toFixed(1),'yW '+car.yW,'J '+(car._yJ?[car._yJ.ok,car._yJ.rk,car._yJ.turn,car._yJ.cut.toFixed(1)].join('/'):'-'),'me '+(mp.x-nd2.x).toFixed(1)+','+(mp.z-nd2.z).toFixed(1)]); }
       if (Math.abs(dn)<10){ const dd=Math.hypot(q.x-mp.x,q.z-mp.z); if (dd<minD) minD=dd; if (dq<6) inNode=1; }
       if (car.v<0.3 && dq<30 && dn>-10){ stopped=1; maxStop=Math.max(maxStop,dq); }
       if (dn<-25) break; }
     out.faelle++; const ue=minD<4; if (ue) out.ueberfahren++; if (stopped) out.haelt++; if (!stopped && !inNode) out.durch++;
     out.ev.push([c.n, c.rr+'>'+c.re, 'min '+(minD<1e8?minD.toFixed(1):'-'), stopped?'hält '+maxStop.toFixed(0)+' m v. Mitte':'-', inNode?'im Knoten bei Fahrer':'']); }
   return out; }, [+(process.env.N||30), +(process.env.RV||8)]);
 console.log(JSON.stringify(res)); console.log('errs',errs.slice(0,5)); await b.close(); })();
