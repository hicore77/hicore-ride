// 0.179.0 Ausweichen nur bei Leuten auf der eigenen Fahrbahnseite (Fahrer altRiderPlan, Bots altBotAvoid). PRE=window.OLD_ALTSIDE=1 = alt
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE '+e.message));
 const W=process.env.W||'insel';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); if (process.env.PRE) await p.evaluate(process.env.PRE); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(W=>{ selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, W);
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const res=await p.evaluate(()=>{ S.dist=1200; S.dir=1; const pp=posAt(S.dist), H=headingAt(S.dist), W0=roadWAt(S.dist), fx=Math.sin(H), fz=Math.cos(H), out={W0};
   const mk=(rel,lat,w,back)=>({x:pp.x+fx*rel+fz*lat, z:pp.z+fz*rel-fx*lat, hx:fx*(back?-1:1), hz:fz*(back?-1:1), v:w>0.34?3.5:1.2, w});
   const f=window.altObst; const res=[];
   for (const [n,o] of [['ped gegenueber',mk(10,W0/2-0.2,0.3,true)],['ped meine Seite',mk(10,-(W0/2-0.2),0.3,true)],['radler gegenueber',mk(10,W0/2-0.6,0.35,true)],['radler meine Seite',mk(10,-(W0/2-0.6),0.35,false)]]){
     window.altObst=()=>[o]; const pl=altRiderPlan(pp,H,TRAFFIC.rRight(W0),8,W0); const b={d:S.dist-8, lane:TRAFFIC.rRight(W0), ao:0}; let ao=0; for (let i=0;i<40;i++) ao=altBotAvoid(b,0.05); res.push([n, pl.lt==null?null:+pl.lt.toFixed(2), +ao.toFixed(2)]); }
   window.altObst=f; out.res=res; return out; });
 console.log(JSON.stringify(res)); await b.close(); })();
