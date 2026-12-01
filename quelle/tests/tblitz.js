// 0.45.1/0.47.0: Blitzer Töpferberg 16 (ab 55 km/h, Fenster, Polizei), Trainingsmodus, Stadtverkehr-Kosten
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message)); p.on('console',m=>{ if (/blitz|polizei|verkehr/i.test(m.text())) console.log('C',m.text().slice(0,200)); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const r=await p.evaluate(()=>{ window.requestAnimationFrame=()=>0; const out={on:BLITZ.on, x:Math.round(BLITZ.x), z:Math.round(BLITZ.z), hx:+(BLITZ.hx||0).toFixed(2), hz:+(BLITZ.hz||0).toFixed(2), sd:Math.round(BLITZ.sd||0), side:BLITZ.side, post:[+(BLITZ.px||0).toFixed(1),+(BLITZ.pz||0).toFixed(1)], best:+(BLITZ.best||0).toFixed(1), toHouse:+Math.hypot((BLITZ.px||0)-4407.1,(BLITZ.pz||0)+5447.4).toFixed(1), meshes:BLITZ.G?BLITZ.G.children.length:0};
   const D=gnRG(), A=gAdj(D);
   const ring=D.edges.find(E=>E.street==='Karl-Liebknecht-Ring' && E.ow), path=[]; let e=ring.k, from=ring.ow>0?ring.a:ring.b;
   for (let i=0;i<70;i++){ const E=D.edges[e], dir=E.a===from?0:1, to=dir?E.a:E.b; path.push({e,dir}); const nx=(A[to]||[]).filter(k=>k!==e && D.canGo(k,to)); if (!nx.length) break; nx.sort((x,y)=>((/Ring|Zirkus|Töpfer|Heine|Theater/.test(D.edges[y].street||'')?1:0)-(/Ring|Zirkus|Töpfer|Heine|Theater/.test(D.edges[x].street||'')?1:0))); e=nx[0]; from=to; }
   setRoute(gRoute(path,'test-ring')); S.dir=1;
   let bd=-1, bm=1e9; for (let d=0; d<L; d+=1){ const q=posAt(d), m=Math.hypot(q.x-BLITZ.x,q.z-BLITZ.z); if (m<bm){ bm=m; bd=d; } } out.routeDist=+bm.toFixed(1); out.streets=[...new Set(path.map(q=>D.edges[q.e].street))];
   const q0=posAt(bd), q1=posAt(bd+5); out.slopePct=+((q1.y-q0.y)/5*100).toFixed(1); out.headDot=+(((q1.x-q0.x)*BLITZ.hx+(q1.z-q0.z)*BLITZ.hz)/5).toFixed(2);
   const run=(kmh,train)=>{ window.TRAIN=train; BLITZ.cd=0; TRAFFIC.polBusy=0; TRAFFIC.act.slice().forEach(c=>TRAFFIC.kill(c)); const bx=document.getElementById('blitzBox'); if (bx) bx.style.display='none';
     TRAFFIC.pk=pts; TRAFFIC.spawnPolice(); const pc=TRAFFIC.act.find(c=>c.police); if (pc){ pc.cd=1; pc.d=((bd-120)%L+L)%L; pc.mode='drive'; }
     S.dist=bd-40; meP.v=kmh/3.6; let flashed=false; const dg=[]; for (let t=0;t<5;t+=0.05){ blitzStep(0.05); S.dist+=meP.v*0.05; if (BLITZ.cd>0) flashed=true; const pp=posAt(S.dist); if (Math.random()<0.2) dg.push(Math.round(Math.hypot(pp.x-BLITZ.x,pp.z-BLITZ.z))); }
     const box=document.getElementById('blitzBox'); return {kmh, train, flashed, box:!!(box && box.style.display==='block'), txt:box?box.firstChild.textContent:'', pol:pc?pc.mode:null, polBusy:TRAFFIC.polBusy, dg:dg.join(','), run:S.running, ut:!!S.ut, L:Math.round(L), cd:BLITZ.cd}; };
   out.runs=[run(50,false), run(54,false), run(58,false), run(62,true)];
   /* Polizei holt ein und hält an (Fahrer rollt weiter mit 30 km/h) */
   { window.TRAIN=false; const pc=TRAFFIC.act.find(c=>c.police); let modes=[]; if (pc){ run(60,false); meP.v=8; for (let t=0;t<60;t+=0.05){ S.dist+=meP.v*0.05; TRAFFIC.step(0.05,true); if (TRAFFIC.hold) meP.v=Math.max(0,meP.v-6*0.05); const m=pc.mode; if (modes[modes.length-1]!==m) modes.push(m); } }
     const pb=document.getElementById('polBox'); out.police={modes, stopped:+meP.v.toFixed(1), msg:pb?pb.textContent.slice(0,160):''}; }
   /* Kosten Stadtverkehr: Fahrer in der Kernstadt, MAXA wie im Spiel */
   { TRAFFIC.polBusy=0; TRAFFIC.act.slice().forEach(c=>TRAFFIC.kill(c)); S.dist=bd-300; meP.v=7; let sp=0; for (let t=0;t<120;t+=0.05){ S.dist+=meP.v*0.05; TRAFFIC.step(0.05,true); }
     const t0=performance.now(); for (let i=0;i<600;i++){ S.dist+=meP.v*0.016; TRAFFIC.step(0.016,true); } const t1=performance.now();
     const P=posAt(S.dist); out.cost={city:TRAFFIC.city(P.x,P.z), act:TRAFFIC.act.length, police:TRAFFIC.act.filter(c=>c.police).length, xact:TRAFFIC.xact.length, stepUs:+((t1-t0)/600*1000).toFixed(1)}; }
   return out; });
 console.log(JSON.stringify(r,null,1)); console.log(errs.slice(0,5).join('\n')||'no errors'); await b.close(); })();
