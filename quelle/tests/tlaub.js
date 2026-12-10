// 0.198.0 Herbstlaub am Boden von oben: W=insel PRE='window.OLD_SZLEAF2=1' OUT=bild H=Höhe über Fahrer
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:900,height:620}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 const W=process.env.W||'insel';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(PRE=>{ localStorage.setItem('hicoreRide.jz',JSON.stringify('herbst')); if (PRE) eval(PRE); }, process.env.PRE||'');
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(W=>{ SZN.sel='herbst'; selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, W);
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 await p.waitForTimeout(4000);
 const at=await p.evaluate(()=>{ let bd=0,bv=-1; const N=SZLM.N; for (let d=100; d<L-100; d+=10){ const q=posAt(d), i=Math.floor((q.x-SZLM.x0)/SZLM.cs), j=Math.floor((q.z-SZLM.z0)/SZLM.cs); if (i<0||j<0||i>=N||j>=N) continue; const v=SZLM.f[j*N+i]; if (v>bv){ bv=v; bd=d; } } S.dist=bd; try{ placeRider(me,S.dist,TRAFFIC.rLane,false); }catch(e){} return [bd,bv]; }); console.log('Stelle',at);
 await p.waitForTimeout(+(process.env.WT||12000));
 const H=+(process.env.H||9); await p.evaluate(H=>{ const q=me.g.position, h=headingAt(S.dist); window._camFix=[q.x-Math.sin(h)*1.5, q.y+H, q.z-Math.cos(h)*1.5, q.x+Math.sin(h)*2, q.y, q.z+Math.cos(h)*2]; }, H);
 await p.waitForTimeout(5000); await p.screenshot({path:(process.env.OUT||'/tmp/laub')+'.jpg', quality:88});
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
