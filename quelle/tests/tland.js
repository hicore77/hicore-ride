// 0.205.0 Landleben Dreiländereck (Netzautos): fährt ohne Zeichnen, zählt Traktoren mit Anhänger und Kutschen im Netzverkehr. PRE='window.KUT_T0=5;window.KUT_ANY=1' KM, OUT
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:900,height:520}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if (m.type()==='warning' && /land|anhaenger|kutsch/i.test(m.text())) errs.push('W '+m.text()); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(PRE=>{ if (PRE) eval(PRE); }, process.env.PRE||'');
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 await p.waitForTimeout(8000);
 console.log(await p.evaluate(()=>JSON.stringify({pool:TRAFFIC.pool.map(q=>{ const T=TRAFFIC.types[q.ti]; return T.anh||T.proc||''; }).filter(Boolean)})));
 await p.evaluate(()=>{ const fr=window.frame; window.__fr=fr; window.frame=function(){}; });
 const KM=+(process.env.KM||4), V=+(process.env.V||8); const drive=async n=>p.evaluate(([n,V])=>{ let now=window.__now||performance.now(); for (let q=0;q<n;q++){ now+=1000/30; meP.v=V; S.power=200; window.__fr(now,true); } window.__now=now; GFXR.lastF=performance.now(); return S.dist; },[n,V]);
 const t0=Date.now(), d0=await p.evaluate(()=>S.dist), seen={}; let shot=false;
 while (Date.now()-t0<+(process.env.WT||600000)){ const d=await drive(90); await p.waitForTimeout(30);
   const r=await p.evaluate(()=>{ const L=[]; const P=me.g.position; TRAFFIC.nv.cars.forEach(c=>{ const T=TRAFFIC.types[c.ti]; if (T.anh||T.proc) L.push({k:T.anh||T.proc, id:c.id||c.pk&&c.pk.id, d:Math.round(Math.hypot(c.o.position.x-P.x,c.o.position.z-P.z)), v:+(c.v*3.6).toFixed(0), rot:c.o.userData.anh?+c.o.userData.anh.A.rotation.y.toFixed(2):c.o.userData.proc?+c.o.userData.proc.front.rotation.y.toFixed(2):null}); }); return {km:+(S.dist/1000).toFixed(2), L}; });
   r.L.forEach(x=>{ const k=x.k+'@'+x.id; if (!seen[k]){ seen[k]=1; console.log('neu', JSON.stringify(x), 'km', r.km); } });
   if (process.env.OUT && !shot){ const t=r.L.find(x=>x.d<+(process.env.SD||60)); if (t){ shot=true; await p.evaluate(()=>{ const P=me.g.position; let best=null, bd=1e9; TRAFFIC.nv.cars.forEach(c=>{ const T=TRAFFIC.types[c.ti]; if (!(T.anh||T.proc)) return; const q=c.o.position, d=Math.hypot(q.x-P.x,q.z-P.z); if (d<bd){ bd=d; best=c; } }); if (best){ const q=best.o.position, h=best.hd; window._camFix=[q.x+Math.cos(h)*9-Math.sin(h)*6, q.y+3.5, q.z-Math.sin(h)*9-Math.cos(h)*6, q.x, q.y+1.2, q.z]; } let now=window.__now; for (let i=0;i<3;i++){ now+=33; window.__fr(now,false); } window.__now=now; }); await p.waitForTimeout(800); await p.screenshot({path:process.env.OUT+'.jpg', quality:85}); await p.evaluate(()=>{ window._camFix=null; }); } }
   if (Math.abs(d-d0)>KM*1000) break; }
 console.log('gesehen', Object.keys(seen).length, JSON.stringify(seen));
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
