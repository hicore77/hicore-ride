// 0.98.0: Einordnen nach Abbiegespuren (OSM turn:lanes, wie die gemalten Pfeile) an allen Kreuzungen der Zittau-Welt, auch mit Gegenverkehr.
// Für jede Zufahrt mit Abbiegespuren und jede erlaubte Ausfahrt: Fahrer fährt (ohne Zeichnen) heran, Spur 40/20/10 m vor dem Knoten gegen die Spur des passenden Pfeils.
// PRE='window.OLD_TL98=1' = alt. CARS=1: dazu Netzautos 120 s, aus welcher Spur sie an diesen Knoten abbiegen.
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message));
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const r=await p.evaluate((CARS)=>{ window.requestAnimationFrame=()=>0; const D=GN.rg, A=gAdj(D), T=TRAFFIC, out={cases:[], n:0};
   const cam=()=>{ placeRider(me,S.dist,T.rLane,false); const mp=me.g.position, h=headingAt(S.dist); camera.position.set(mp.x-Math.sin(h)*6, mp.y+2.5, mp.z-Math.cos(h)*6); camera.lookAt(mp.x, mp.y+1, mp.z); camera.updateMatrixWorld(); };
   const oth=(E,n)=>E.a===n?E.b:E.a, can=(e,from)=>!D.canGo||D.canGo(e,from), drv=E=>E && (E.kind==='r' ? E.c!==15 : (E.kind==='s' && E.c>=20 && E.c<=24));
   /* alle Zufahrten mit Abbiegespuren */
   const ap=[]; D.nodes.forEach((n,ni)=>{ const ad=(A[ni]||[]); if (ad.filter(e=>drv(D.edges[e])).length<3) return; for (const e of ad){ const E=D.edges[e]; if (!drv(E) || !can(e,oth(E,ni))) continue; const tl=T.lnTL(e,ni); if (tl) ap.push({arr:e, node:ni, tl}); } });
   out.n=ap.length;
   const mk=(arr,node,ex)=>{ const path=[]; let k=arr, from=oth(D.edges[arr],node), len=D.edges[arr].len; const back=[[arr,from]];
     for (let g=0; g<10 && len<230; g++){ const c=(A[from]||[]).filter(e=>e!==k && drv(D.edges[e]) && can(e,oth(D.edges[e],from))).map(e=>[e,Math.abs(gTurnInfo(e,from,k).a)]).sort((x,y)=>x[1]-y[1])[0]; if (!c || c[1]>50) break; const pf=oth(D.edges[c[0]],from); back.unshift([c[0],pf]); len+=D.edges[c[0]].len; k=c[0]; from=pf; }
     back.forEach(([e,f])=>path.push({e, dir:D.edges[e].a===f?0:1})); let n=node, e=ex;
     for (let g=0; g<4; g++){ path.push({e, dir:D.edges[e].a===n?0:1}); const far=oth(D.edges[e],n); const nx=(A[far]||[]).filter(q=>q!==e && drv(D.edges[q]) && can(q,far)).sort((x,y)=>Math.abs(gTurnInfo(e,far,x).a)-Math.abs(gTurnInfo(e,far,y).a))[0]; if (nx==null) break; n=far; e=nx; }
     return {R:gRoute(path,'tl'+arr+'_'+ex), pre:len}; };
   const run=(c,ex)=>{ const {R,pre}=mk(c.arr,c.node,ex); NET.main=R; NET.rc={'':R}; NET.revMain=null; NET.appl.clear(); NET.pend=null; NET.pick=null; NET.hyp=null; setRoute(R); T.nvReset(); T.on=false;
     const ia=R.ents.findIndex(x=>x.e===c.arr && x.n1===c.node); if (ia<0) return {err:'Zufahrt nicht in Strecke'}; const rd=R.ents[ia].r1; S.dist=Math.max(1, rd-Math.min(pre-5,190)); S.dir=1; S.running=true; meP.v=7; S.speed=7;
     T.rLane=T.rLaneT=-3; T._mpL=null; T._ln=null; T._lnT=0; T._lnW=0; T._lnGo=0; T._lnF=0; const pk=T.lnTLPick(c.tl,c.arr,c.node,ex,T.lnNext(R.ents,ia,null)); const o={ex, a:Math.round(gTurnInfo(c.arr,c.node,ex).a), want:pk?pk.j:null, w:pk?pk.w:0, at:{}, st:Math.round(c.tl.st), startAh:Math.round(rd-S.dist)};
     let W=null, def=null;
     for (let i=0;i<1200;i++){ const dt=1/30; meP.v=7; S.speed=7; S.dist+=7*dt; try{ gNetStep(); }catch(e){ o.err=String(e); } cam(); T.step(dt,true); const ah=rd-S.dist;
       for (const m of [60,40,20,10]) if (o.at[m]==null && ah<=m){ o.at[m]=+T.rLane.toFixed(2); if (m===10){ W=roadWAt(S.dist); def=T.rLaneT; } }
       if (ah<=0) break; }
     o.W=W&&+W.toFixed(1); o.exp=pk&&W? +(pk.w>0? Math.min(W*pk.fr-0.25, W/2-0.9) : -Math.max(0.3,W/2-0.5)).toFixed(2) : null;
     o.tie=pk&&pk.tie; o.ok = pk && pk.tie ? 'gleich' : pk ? (pk.w>0 ? Math.abs(o.at[10]-o.exp)<0.5 && Math.abs(o.at[20]-o.exp)<0.8 : o.at[10]<=-Math.max(0.3,W/2-0.5)+0.15) : null; return o; };
   for (const c of ap){ const n=D.nodes[c.node], E=D.edges[c.arr]; const cs={node:c.node, arr:c.arr, x:Math.round(n.x), z:Math.round(n.z), name:E.street||E.ref||'', lanes:c.tl.L.map(t=>t.join(';')).join('|'), nO:c.tl.nO, runs:[]};
     for (const ex of (A[c.node]||[])){ if (ex===c.arr || !drv(D.edges[ex]) || !can(ex,c.node)) continue; try{ cs.runs.push(run(c,ex)); }catch(e){ cs.runs.push({ex, err:String(e&&e.stack||e).slice(0,200)}); } }
     out.cases.push(cs); }
   if (CARS){ /* Netzautos: je 90 s Verkehr an 4 Kreuzungen mit Abbiegespuren, Fahrer steht 60 m davor; zählen, wie weit vor dem Knoten sie auf der Spur des passenden Pfeils sind */
     const keys=new Map(ap.map(c=>[c.arr+'|'+c.node,c])), st={turns:0, okLane:0, bad:[], col:0, ms:0}; let last=new Map();
     for (const nn of [22077,17162,25821,77]){ const c0=ap.find(c=>c.node===nn)||ap[0]; const {R}=mk(c0.arr,c0.node,(A[c0.node]||[]).find(e=>e!==c0.arr && drv(D.edges[e]))); NET.main=R; NET.rc={'':R}; setRoute(R); const ia=R.ents.findIndex(x=>x.e===c0.arr && x.n1===c0.node); S.dist=Math.max(1,R.ents[ia].r1-60); meP.v=0; S.speed=0; T.on=true; T.nvReset(); T.reset(); T.prebuild(true); last=new Map();
     for (let i=0;i<2700;i++){ cam(); const t0=performance.now(); T.step(1/30,true); st.ms+=performance.now()-t0;
       for (const cc of T.nv.cars){ const sg=T.nvSegAt(cc.B,cc.s), pv=last.get(cc); if (pv && pv.k!==sg.k){ const c=keys.get(pv.k+'|'+sg.from); if (c){ const pk=T.lnTLPick(c.tl,pv.k,sg.from,sg.k); if (pk){ st.turns++; const exp=pk.fr*(pv.W); if (Math.abs(pv.lat-exp)<0.6) st.okLane++; else if (st.bad.length<8) st.bad.push([pv.k,sg.from,sg.k,+pv.lat.toFixed(2),+exp.toFixed(2)]); } } } last.set(cc,{k:sg.k, lat:cc.lat, W:sg.E.w||6}); }
       for (const c1 of T.nv.cars) for (const c2 of T.nv.cars){ if (c1!==c2 && Math.hypot(c1.o.position.x-c2.o.position.x,c1.o.position.z-c2.o.position.z)<2.2) st.col+=0.5; } }
     } st.ms=+(st.ms/10800).toFixed(3); st.err=T._nveMsg||null; out.cars=st; }
   return out; }, !!process.env.CARS);
 console.log('Zufahrten mit Abbiegespuren im Netz:', r.n); let ok=0, bad=0, nn=0, eq=0;
 for (const c of r.cases){ console.log('\n'+c.name+' Knoten '+c.node+' ('+c.x+','+c.z+') Zufahrt '+c.arr+' Spuren '+c.lanes+' Gegenspuren '+c.nO);
   for (const o of c.runs){ if (o.err){ console.log('  Ausfahrt', o.ex, 'FEHLER', o.err); continue; } if (o.ok===true) ok++; else if (o.ok===false) bad++; else if (o.ok==='gleich') eq++; else nn++;
     console.log('  Ausfahrt '+o.ex+' Winkel '+o.a+' -> Spur '+o.want+(o.w<0?' (rechts)':'')+' | Spur bei 60/40/20/10 m: '+[o.at[60],o.at[40],o.at[20],o.at[10]].join(' / ')+' Soll '+o.exp+' Breite '+o.W+' ab '+o.st+' m (Start '+o.startAh+' m) '+(o.ok===true?'OK':o.ok===false?'FALSCH':o.ok==='gleich'?'mehrere Spuren passen (Spur '+o.at[10]+')':'ohne Pfeil')); } }
 console.log('\nErgebnis: richtig', ok, 'falsch', bad, 'mehrere Spuren gleichwertig', eq, 'ohne passenden Pfeil', nn);
 if (r.cars) console.log('Autos:', JSON.stringify(r.cars));
 await b.close(); })();
