// 0.69.0: Bild Einordnen. Fahrer steht 28 m vor Theaterring/Klosterstraße (links abbiegen). OUT=Datei, PRE='window.OLD_EINORD=1' = alt, ARR/EX = Kanten
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:900,height:520}}); await serve(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message.slice(0,200)));
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ $('gfx').value='0.7'; selWorld='zittau'; $('bots').value='0'; BIKE='road'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 await p.evaluate(([arr,ex,back])=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; const D=GN.rg, A=gAdj(D), two=E=>TRAFFIC.lnTwo(E), endN=E=>E.ow>0?E.b:E.a, startN=E=>E.ow>0?E.a:E.b, dirOf=(e,from)=>D.edges[e].a===from?0:1;
   const path=[]; let k=arr, len=0; const bk=[]; for (let g=0;g<12 && len<170;g++){ const E=D.edges[k], sn=startN(E); const pv=(A[sn]||[]).find(e=>e!==k && two(D.edges[e]) && endN(D.edges[e])===sn && !bk.includes(e)); if (pv==null) break; bk.unshift(pv); len+=D.edges[pv].len; k=pv; }
   bk.forEach(e=>path.push({e, dir:dirOf(e,startN(D.edges[e]))})); path.push({e:arr, dir:dirOf(arr,startN(D.edges[arr]))}); let node=endN(D.edges[arr]), e=ex; for (let g=0;g<5;g++){ path.push({e, dir:dirOf(e,node)}); const far=D.edges[e].a===node?D.edges[e].b:D.edges[e].a; const nx=(A[far]||[]).filter(q=>q!==e && (!D.canGo||D.canGo(q,far)) && D.edges[q].kind==='r').sort((x,y)=>Math.abs(gTurnInfo(e,far,x).a)-Math.abs(gTurnInfo(e,far,y).a))[0]; if (nx==null) break; node=far; e=nx; }
   const R=gRoute(path,'bild'); NET.main=R; NET.rc={'':R}; NET.revMain=null; NET.appl.clear(); NET.pend=null; setRoute(R); S.dist=R.ents.find(x=>x.e===arr).r1-back; S.dir=1; snapCam=true; window.__F0=FRC; },[+(process.env.ARR||327),+(process.env.EX||709),+(process.env.BACK||28)]);
 await p.waitForFunction(()=>{ const c=posAt(S.dist), Sz=GT.S; let ok=GT.tiles.size>0, n=0; GT.tiles.forEach(t=>{ const dd=Math.hypot((t.i+0.5)*Sz-c.x,(t.j+0.5)*Sz-c.z); if (dd<500){ n++; if (t.hs===undefined) ok=false; } }); return ok&&n>0&&!GT.job&&!GT.hj; },null,{timeout:900000}).catch(()=>console.log('Kacheln Zeit abgelaufen'));
 await p.evaluate(()=>{ window.__F0=FRC; window.__T0=performance.now(); }); await p.waitForFunction(()=>FRC>=window.__F0+40 && performance.now()-window.__T0>9000,null,{timeout:1600000});
 console.log(JSON.stringify(await p.evaluate(()=>({rLane:TRAFFIC.rLane, rLaneT:TRAFFIC.rLaneT, ln:TRAFFIC._ln&&{w:TRAFFIC._ln.w, ah:TRAFFIC._ln.ah}, W:roadWAt(S.dist), cars:TRAFFIC.nv.cars.length}))));
 await p.screenshot({path:process.env.OUT||'/tmp/einord.jpg',quality:88,timeout:300000}); await b.close(); })();
