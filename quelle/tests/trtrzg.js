// 0.207.0 Reiter + Mähdrescher Dreiländereck: fährt ohne Zeichnen (Sommer, Sonne), meldet Reitergruppen (RTR) und Mähdrescher-Schläge (MDR.zg). PRE KM V JZ(sommer) OUT (Bild beim ersten nahen Objekt)
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:900,height:520}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if (m.type()==='warning' && /rtr|mdr/i.test(m.text())) errs.push('W '+m.text()); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(([PRE,JZ])=>{ localStorage.setItem('hicoreRide.jz',JZ); window.RTR_T0=5; window.MDR_T0=5; window.MDR_FORCE=1; if (PRE) eval(PRE); }, [process.env.PRE||'', process.env.JZ||'sommer']);
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 await p.waitForTimeout(8000);
 console.log(await p.evaluate(()=>JSON.stringify({rtr:RTR.on, pferd:!!PROP_LIB.pferd, mdr:MDR.on, zg:!!MDR.zg, modell:!!PROP_LIB.mdrescher, st:MDR.st.aus||null})));
 await p.evaluate(()=>{ const fr=window.frame; window.__fr=fr; window.frame=function(){}; });
 const KM=+(process.env.KM||5), V=+(process.env.V||8); const drive=async n=>p.evaluate(([n,V])=>{ let now=window.__now||performance.now(); for (let q=0;q<n;q++){ now+=1000/30; meP.v=V; S.power=200; window.__fr(now,true); } window.__now=now; GFXR.lastF=performance.now(); return S.dist; },[n,V]);
 const t0=Date.now(), d0=await p.evaluate(()=>S.dist); let lastR=0, lastM=0, shot=false, hp=[];
 while (Date.now()-t0<+(process.env.WT||900000)){ const d=await drive(90); await p.waitForTimeout(30);
   const r=await p.evaluate(()=>{ const P=me.g.position, G=RTR.G, F=MDR.F; return {km:+(S.dist/1000).toFixed(2), rn:RTR.st.n, rl:RTR.st.last, rwhy:RTR.st.why, rd:G?Math.round(Math.hypot(G.M[0].h.position.x-P.x,G.M[0].h.position.z-P.z)):null, ry:G?+(G.M[0].h.position.y-altGY(G.M[0].h.position.x,G.M[0].h.position.z)).toFixed(2):null,
     mn:MDR.zg?MDR.zg.n:0, ml:MDR.zg&&MDR.zg.last, mwhy:MDR.zg&&MDR.zg.why, md:F&&F.tr?Math.round(Math.hypot(F.tr.position.x-P.x,F.tr.position.z-P.z)):null, mD:F?+(F.D/F.len).toFixed(2):null, mv:F?F.vNow:null, heap:Math.round(performance.memory.usedJSHeapSize/1e6)}; });
   hp.push(r.heap);
   if (r.rn>lastR){ lastR=r.rn; console.log('Reiter', JSON.stringify(r.rl), 'km', r.km); }
   if (r.mn>lastM){ lastM=r.mn; console.log('Mähdrescher', JSON.stringify(r.ml), 'km', r.km); }
   if (process.env.OUT && !shot && (process.env.WHAT==='mdr' ? (r.md!=null && r.md<140) : (r.rd!=null && r.rd<+(process.env.SD||70)))){ shot=true; await p.evaluate(W=>{ let q, h; if (W==='mdr'){ q=MDR.F.tr.position; h=MDR.F.yaw; } else { q=RTR.G.M[0].h.position; h=RTR.G.M[0].yaw; } window._camFix=[q.x+Math.cos(h)*(W==='mdr'?30:14)+Math.sin(h)*8, q.y+(W==='mdr'?14:5), q.z-Math.sin(h)*14+Math.cos(h)*8, q.x, q.y+1.4, q.z]; let now=window.__now; for (let i=0;i<3;i++){ now+=33; window.__fr(now,false); } window.__now=now; }, process.env.WHAT||'rtr'); for (let k=0;k<8;k++){ await p.waitForTimeout(900); await p.evaluate(()=>{ let now=window.__now; now+=33; window.__fr(now,false); window.__now=now; }); } await p.waitForTimeout(800); await p.screenshot({path:process.env.OUT+'.jpg', quality:85}); await p.evaluate(()=>{ window._camFix=null; }); console.log('Bild', JSON.stringify(r)); if (process.env.WHAT==='mdr') console.log('Probe', await p.evaluate(()=>{ const F=MDR.F, q=F.tr.position, c=F.C; return JSON.stringify({q:[q.x,q.y,q.z].map(v=>+v.toFixed(1)), tH:+terrainH(q.x,q.z).toFixed(1), aG:+altGY(q.x,q.z).toFixed(1), gA:+groundAt(q.x,q.z).toFixed(1), vis:F.tr.visible, par:!!F.tr.parent, inWG:F.tr.parent===worldGroup, gt:!!F.gt.parent, ch:F.tr.children.length, mod:!!F.mod, modVis:F.mod.visible, cam:window._camFix&&window._camFix.map(v=>+v.toFixed(1)), C:c.map(v=>Math.round(v))}); })); }
   if (Math.abs(d-d0)>KM*1000) break; }
 const fin=await p.evaluate(()=>({rwhy:RTR.st.why, rn:RTR.st.n, mz:MDR.zg, km:+(S.dist/1000).toFixed(2)}));
 console.log('Ende', JSON.stringify(fin), 'Heap', hp[0], '→', hp[hp.length-1], 'max', Math.max(...hp));
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
