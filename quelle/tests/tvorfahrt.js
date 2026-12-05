// 0.68.0 Vorfahrt achten: sucht auf der Strecke Knoten mit Vorfahrtstraße, fährt sie wiederholt an (RV m/s) und zählt Bremsen/Warten/Blickwechsel und enge Begegnungen im Knoten. SIM=Sekunden, PRE=JS vorab (z. B. window.OLD_YIELD=1)
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message)); p.on('console',m=>{ if (/vorfahrt|wenden/i.test(m.text())) errs.push(m.text().slice(0,200)); });
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.waitForFunction(()=>{ try{ TRAFFIC.nvReset(); TRAFFIC.reset(); TRAFFIC.prebuild(true); return TRAFFIC.pool.every(q=>q._mk||q.police); }catch(e){ return false; } },null,{timeout:300000,polling:2000}).catch(()=>console.log('modelle fehlen'));
 const res=await p.evaluate(async([SIM,RV])=>{ window.requestAnimationFrame=()=>0; window.TRAIN=0; const out={routes:0, knoten:[], ev:[], eng:0, anf:0, brems:0, wart:0, wartMax:0, blickL:0, blickR:0, toasts:0};
   const _t=window.toast; window.toast=function(x){ if (/Vorfahrt/.test(x)) out.toasts++; };
   /* Strecken absuchen */
   const cand=[]; const scan=(R,name)=>{ try{ setRoute(R); }catch(e){ return; } out.routes++; for (const s of [1,-1]){ S.dir=s; YLD._c=null; let last=-1; for (let d=2;d<L-2;d+=6){ S.dist=d; const J=yldNext(60); if (J && J.n!==last){ last=J.n; cand.push({R, name, s, d0:d+s*J.dn, n:J.n, cut:J.cut}); } } } };
   scan(NET.main,'main'); (NET.routes||[]).slice(0,40).forEach((R,i)=>scan(R,'r'+i)); const seen=new Set(), K=cand.filter(c=>{ const k=c.n+':'+c.s; if (seen.has(k)) return false; seen.add(k); return true; });
   out.knoten=K.length; out.bsp=K.slice(0,8).map(c=>[c.name,c.s,Math.round(c.d0),c.n,+c.cut.toFixed(1)]); if (!K.length) return out;
   const dt=1/30; let t=0, ki=0;
   while (t<SIM && ki<K.length*40){ const c=K[ki%K.length]; ki++; setRoute(c.R); S.dir=c.s; S.dist=((c.d0-c.s*75)%L+L)%L; meP.v=RV; YLD.done=-1; YLD._c=null; YLD.tW=0; TRAFFIC.reset(); TRAFFIC.prebuild(true);
     /* Verkehr 20 s einschwingen */ for (let w=0;w<20 && t<SIM;w+=dt){ placeRider(me,S.dist,TRAFFIC.rLane,false); TRAFFIC.step(dt,true); }
     let br=0, wt=0, eng=0, lk=[0,0], minD=1e9, dn=75; out.anf++;
     for (let u=0;u<70 && t<SIM;u+=dt, t+=dt){ me.lookCmd=null; yldRider(dt); if (!YLD.brk && !YLD.wait && meP.v<RV) meP.v=Math.min(RV,meP.v+1.2*dt); if (YLD.brk) br=1; if (YLD.wait) wt+=dt; if (me.lookCmd>0.5) lk[0]++; if (me.lookCmd<-0.5) lk[1]++;
       S.dist=((S.dist+c.s*meP.v*dt)%L+L)%L; dn=(c.d0-S.dist)*c.s; placeRider(me,S.dist,TRAFFIC.rLane,false); const mp=me.g.position; TRAFFIC.step(dt,true);
       if (dn<c.cut && dn>-c.cut) for (const q of TRAFFIC.nv.cars){ if (!q.o || q.v<2) continue; const dd=Math.hypot(q.o.position.x-mp.x,q.o.position.z-mp.z); if (dd<minD) minD=dd; }
       if (dn<-c.cut-6) break; }
     if (minD<5){ out.eng++; } out.brems+=br; if (wt>0.2){ out.wart++; out.wartMax=Math.max(out.wartMax,+wt.toFixed(1)); } out.blickL+=lk[0]>3?1:0; out.blickR+=lk[1]>3?1:0; if (br||wt||minD<8) out.ev.push([c.n,br,+wt.toFixed(1),+minD.toFixed(1),dn>0?'steht '+dn.toFixed(0)+' m davor':'durch']); }
   return out; }, [+(process.env.SIM||400), +(process.env.RV||7)]);
 console.log(JSON.stringify(res)); console.log('errs',errs.slice(0,5)); await b.close(); })();
