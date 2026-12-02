// 0.56.0: Einbahn für den Fahrer: Runde, und nach jedem möglichen Abbiegen (gTurn + gOwFix) nie gegen eine Einbahnstraße
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const r=await p.evaluate((MAXT)=>{ window.requestAnimationFrame=()=>0; const D=gnRG(), A=gAdj(D), out={main:0, rev:0, turns:0, bad:0, badFix:0, ex:[]};
   const viol=(R,from)=>{ let n=0, first=null; R.ents.forEach(en=>{ if (en.r1<from+3) return; if (!D.canGo(en.e,en.n0)){ n++; if (!first) first=[D.edges[en.e].street||D.edges[en.e].nm, Math.round(en.r0)]; } }); return [n,first]; };
   out.main=viol(NET.main,-10)[0]; out.rev=viol(gRevMain(),-10)[0];
   for (const base of [NET.main]){ for (let i=0;i<base.ents.length-1 && out.turns<MAXT;i++){ const en=base.ents[i], node=en.n1;
     for (const k of (A[node]||[])){ if (k===en.e || k===base.ents[i+1].e) continue; if (!D.canGo(k,node)) continue; if (!gOfferable(D,k,node)) continue;
       let R=null; try{ R=gTurn(base,{i,node,rd:en.r1},k); }catch(e){ continue; } out.turns++;
       const [n,f]=viol(R,en.r1); if (n){ out.bad++; const R2=gOwFix(R,en.r1), [n2,f2]=viol(R2,en.r1); if (n2){ out.badFix++; if (out.ex.length<12) out.ex.push([D.edges[k].street||D.edges[k].nm, Math.round(en.r1), f, f2]); } } } } }
   return out; }, +(process.env.MAXT||400));
 console.log(JSON.stringify(r)); await b.close(); })();
