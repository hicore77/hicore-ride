// 0.48.0: Ausbremsen am Töpferberg vor dem Blitzer – Geschwindigkeitsgrenzen entlang der Route (Kurven, Ampel, Steigung)
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const r=await p.evaluate(()=>{ window.requestAnimationFrame=()=>0; const out={};
   const D=gnRG(), A=gAdj(D); const ring=D.edges.find(E=>E.street==='Karl-Liebknecht-Ring' && E.ow), path=[]; let e=ring.k, from=ring.ow>0?ring.a:ring.b;
   for (let i=0;i<70;i++){ const E=D.edges[e], dir=E.a===from?0:1, to=dir?E.a:E.b; path.push({e,dir}); const nx=(A[to]||[]).filter(k=>k!==e && D.canGo(k,to)); if (!nx.length) break; nx.sort((x,y)=>((/Ring|Zirkus|Töpfer|Heine|Theater/.test(D.edges[y].street||'')?1:0)-(/Ring|Zirkus|Töpfer|Heine|Theater/.test(D.edges[x].street||'')?1:0))); e=nx[0]; from=to; }
   setRoute(gRoute(path,'test-ring')); S.dir=1;
   let bd=-1, bm=1e9; for (let d=0; d<L; d+=1){ const q=posAt(d), m=Math.hypot(q.x-BLITZ.x,q.z-BLITZ.z); if (m<bm){ bm=m; bd=d; } } out.bd=bd; out.bm=+bm.toFixed(1);
   out.streets=path.map(q=>D.edges[q.e].street+'#'+q.e+'('+Math.round(D.edges[q.e].len||0)+')').slice(0,30).join(' > ');
   /* Profil: alle 2 m von 400 m vor bis 120 m nach dem Blitzer */
   const prof=[]; for (let d=bd-400; d<=bd+120; d+=2){ S.dist=d; const q=posAt(d); prof.push([Math.round(d-bd), Math.round(curveVmax()*3.6), +(gradeAt(d)*100).toFixed(1), +(headingAt(d)*57.3).toFixed(1), Math.round(q.x), Math.round(q.z)]); }
   out.low=prof.filter(r=>r[1]<75);
   /* Fahrt mit 600 W ab 400 m vor dem Blitzer, echte Schritte wie im Spiel (ohne Verkehr) */
   TRAFFIC.act.slice().forEach(c=>TRAFFIC.kill(c)); window.TRAIN=false; S.dist=bd-400; meP.v=8; const log=[]; let last=null;
   for (let t=0;t<60 && S.dist<bd+100;t+=0.05){ const v0=meP.v; stepPhysics(meP,600,S.dist,0.05); const va=meP.v; let why=''; const vm=curveVmax(); if (meP.v>vm){ meP.v=Math.max(vm,meP.v-5*0.05); why+='kurve '; }
     const vb=meP.v; ampRider(0.05); if (meP.v<vb-1e-6) why+='ampel('+ (AMP.brk?'brk':'') +') '; if (TRAFFIC.hold) why+='hold ';
     S.dist+=meP.v*0.05; const k=Math.round((S.dist-bd)/5); if (why && k!==last){ last=k; log.push([Math.round(S.dist-bd), Math.round(meP.v*3.6), Math.round(va*3.6), why.trim(), Math.round(vm*3.6)]); }
     if (Math.abs(S.dist-bd)<2) out.atBlitz=Math.round(meP.v*3.6); }
   out.log=log;
   /* dieselbe Fahrt mit roter Fußgängerampel (erzwingt Rot für Signale der Art f) */
   const toasts=[]; const oT=window.toast; window.toast=m=>{ toasts.push(Math.round(S.dist-bd)+':'+m); }; const oS=window.ampSt; window.ampSt=sl=>sl.I.kind==='f'?'r':oS(sl);
   S.dist=bd-400; meP.v=8; AMP._as=AMP._ag=null; const log2=[]; let last2=null, minV=99, fAt=null; { const R=ampRoute(); const f=R.f.filter(e=>e.sl.I.kind==='f').map(e=>Math.round(e.d-bd)); out.fLights=f; }
   for (let t=0;t<25;t+=0.05){ stepPhysics(meP,600,S.dist,0.05); const vb=meP.v; ampRider(0.05); if (meP.v<vb-1e-6){ const k=Math.round((S.dist-bd)/10); if (k!==last2){ last2=k; log2.push([Math.round(S.dist-bd), Math.round(meP.v*3.6)]); } } S.dist+=meP.v*0.05; }
   window.ampSt=oS; window.toast=oT; out.redLog=log2; out.toasts=toasts; out.fProg=AMP.inst.filter(I=>I.kind==='f').map(I=>I.prog.T+'/'+I.prog.ph[0].g).slice(0,3);
   return out; });
 console.log(JSON.stringify(r)); console.log(errs.slice(0,5).join('\n')||'no errors'); await b.close(); })();
