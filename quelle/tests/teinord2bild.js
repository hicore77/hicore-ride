// 0.98.0: Bild Einordnen nach Abbiegespuren (Straße mit Gegenverkehr). Fahrer steht BACK m vor Knoten NODE auf einer Zufahrt mit Abbiegespuren und will links. OUT=Datei, PRE='window.OLD_TL98=1' = alt
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:900,height:520}}); await serve(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message.slice(0,200)));
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ $('gfx').value='0.7'; selWorld='zittau'; $('bots').value='0'; BIKE='road'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 await p.evaluate(([NODE,BACK])=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; const D=GN.rg, A=gAdj(D), two=E=>TRAFFIC.lnTwo(E), endN=E=>E.ow>0?E.b:E.a, startN=E=>E.ow>0?E.a:E.b, dirOf=(e,from)=>D.edges[e].a===from?0:1;
   const oth=(E,n)=>E.a===n?E.b:E.a, can=(e,from)=>!D.canGo||D.canGo(e,from), drv=E=>E && (E.kind==='r' ? E.c!==15 : (E.kind==='s' && E.c>=20 && E.c<=24));
   let arr=null, ex=null; for (const e of (A[NODE]||[])){ if (!drv(D.edges[e]) || !can(e,oth(D.edges[e],NODE)) || !TRAFFIC.lnTL(e,NODE)) continue; for (const x of (A[NODE]||[])){ if (x===e || !drv(D.edges[x]) || !can(x,NODE)) continue; if (gTurnInfo(e,NODE,x).a<-60){ arr=e; ex=x; break; } } if (arr!=null) break; }
   window.__case={arr,ex,tl:arr!=null&&TRAFFIC.lnTL(arr,NODE)};
   const path=[]; let k=arr, from=oth(D.edges[arr],NODE), len=D.edges[arr].len; const back=[[arr,from]];
   for (let g=0; g<10 && len<230; g++){ const c=(A[from]||[]).filter(e=>e!==k && drv(D.edges[e]) && can(e,oth(D.edges[e],from))).map(e=>[e,Math.abs(gTurnInfo(e,from,k).a)]).sort((x,y)=>x[1]-y[1])[0]; if (!c || c[1]>50) break; const pf=oth(D.edges[c[0]],from); back.unshift([c[0],pf]); len+=D.edges[c[0]].len; k=c[0]; from=pf; }
   back.forEach(([e,f])=>path.push({e, dir:D.edges[e].a===f?0:1})); let n=NODE, e=ex;
   for (let g=0; g<4; g++){ path.push({e, dir:D.edges[e].a===n?0:1}); const far=oth(D.edges[e],n); const nx=(A[far]||[]).filter(q=>q!==e && drv(D.edges[q]) && can(q,far)).sort((x,y)=>Math.abs(gTurnInfo(e,far,x).a)-Math.abs(gTurnInfo(e,far,y).a))[0]; if (nx==null) break; n=far; e=nx; }
   const R=gRoute(path,'bild'); NET.main=R; NET.rc={'':R}; NET.revMain=null; NET.appl.clear(); NET.pend=null; setRoute(R); S.dist=R.ents.find(x=>x.e===arr && x.n1===NODE).r1-BACK; S.dir=1; snapCam=true; window.__F0=FRC; },[+(process.env.NODE||22077),+(process.env.BACK||25)]);
 await p.waitForFunction(()=>{ const c=posAt(S.dist), Sz=GT.S; let ok=GT.tiles.size>0, n=0; GT.tiles.forEach(t=>{ const dd=Math.hypot((t.i+0.5)*Sz-c.x,(t.j+0.5)*Sz-c.z); if (dd<500){ n++; if (t.hs===undefined) ok=false; } }); return ok&&n>0&&!GT.job&&!GT.hj; },null,{timeout:900000}).catch(()=>console.log('Kacheln Zeit abgelaufen'));
 await p.evaluate(()=>{ window.__F0=FRC; window.__T0=performance.now(); }); await p.waitForFunction(()=>FRC>=window.__F0+40 && performance.now()-window.__T0>9000,null,{timeout:1600000});
 console.log(JSON.stringify(await p.evaluate(()=>({c:window.__case, rLane:TRAFFIC.rLane, rLaneT:TRAFFIC.rLaneT, ln:TRAFFIC._ln&&{w:TRAFFIC._ln.w, ah:TRAFFIC._ln.ah, fr:TRAFFIC._ln.fr}, W:roadWAt(S.dist), cars:TRAFFIC.nv.cars.length}))));
 await p.screenshot({path:process.env.OUT||'/tmp/einord.jpg',quality:88,timeout:300000}); await b.close(); })();
