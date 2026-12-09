// 0.175.0 Alltagsradler fährt nach dem Überholtwerden weiter (Weg wird verlängert). PRE=window.OLD_CYREXT=1 = alt
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE '+e.message));
 const W=process.env.W||'insel';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); if (process.env.PRE) await p.evaluate(process.env.PRE); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(W=>{ selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, W);
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.waitForFunction(()=>{ try{ TRAFFIC.reset(); TRAFFIC.prebuild(true); return TRAFFIC.pool.length>=21 && TRAFFIC.pool.every(q=>q._mk); }catch(e){ return false; } },null,{timeout:300000,polling:2000}).catch(()=>console.log('modelle fehlen'));
 const res=await p.evaluate(async()=>{ window.requestAnimationFrame=()=>0; const out=[];
   for (const [d0,dir] of [[1200,1],[1900,1],[1200,-1]]){ S.dist=d0; S.dir=1; TRAFFIC.reset(); cyrClear(); CYR.t=1e9; placeRider(me,S.dist,TRAFFIC.rLane,false);
     const a=40, side=dir>0?-1:1, H=spzPath(a-120, a+140, side, -0.65); if (!H){ out.push({err:'kein Pfad'}); continue; }
     const c={H, s:dir>0?120:120, dir, v:4, fig:{fig:'alltag_07', W:null}, g:null, t:0, ca:0, ex:{base:S.dist, dir:1, a0:a-120, a1:a+140, side}}; CYR.list.push(c);
     for (let i=0;i<200 && !c.g;i++){ cyrStep(0.01); await new Promise(r=>setTimeout(r,50)); }
     const L0=H.L; let alive=0, maxD=0; for (let t=0;t<90;t+=0.1){ meP.v=0; cyrStep(0.1); if (CYR.list.includes(c)){ alive=+t.toFixed(1); maxD=Math.max(maxD, Math.hypot(c.g.position.x-me.g.position.x, c.g.position.z-me.g.position.z)); } }
     out.push({dir, L0:Math.round(L0), L1:Math.round(c.H.L), alive, maxD:Math.round(maxD), ex:!!c.ex}); }
   return out; });
 console.log(JSON.stringify(res)); await b.close(); })();
