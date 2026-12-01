// 0.45.2: Hupen nur bei echter Rotfahrt, Überholen auf zweispuriger Einbahn, Tankstellen (Bild der Aral-Station ohne Rest der Welt)
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message)); p.on('console',m=>{ if (/tankst|ampel|verkehr|querv/i.test(m.text())) console.log('C',m.text().slice(0,200)); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const r=await p.evaluate(()=>{ window.requestAnimationFrame=()=>0; const out={fuelN:ZG_FUEL._n, fuelMesh:!!scene.getObjectByName('tankstellen'), aralRoofHit:fuelRoofHit(4340.8,-4893.4)};
   const D=gnRG(), A=gAdj(D); const ring=D.edges.find(E=>E.street==='Karl-Liebknecht-Ring' && E.ow), path=[]; let e=ring.k, from=ring.ow>0?ring.a:ring.b;
   for (let i=0;i<70;i++){ const E=D.edges[e], dir=E.a===from?0:1, to=dir?E.a:E.b; path.push({e,dir}); const nx=(A[to]||[]).filter(k=>k!==e && D.canGo(k,to)); if (!nx.length) break; nx.sort((x,y)=>((/Ring|Zirkus|Töpfer|Heine|Theater/.test(D.edges[y].street||'')?1:0)-(/Ring|Zirkus|Töpfer|Heine|Theater/.test(D.edges[x].street||'')?1:0))); e=nx[0]; from=to; }
   setRoute(gRoute(path,'test-ring')); S.dir=1; TRAFFIC.pk=pts; const rt=ampRoute();
   /* A: Hupen */
   const st=rt.f.find(x=>x.sl.I.kind==='k'); const horn=(train)=>{ window.TRAIN=train; AMP.on=true; const I=st.sl.I, n0=Date.now(), now=n0/1000; const dn=Date.now; Date.now=()=>n0; TRAFFIC.act.slice().forEach(c=>TRAFFIC.kill(c)); TRAFFIC.xact.slice().forEach(c=>TRAFFIC.xKill(c)); const cross=I.ap.find(a=>a.ax!==st.sl.ax);
       for (let o=0;o<I.prog.T;o+=0.5){ I.off=o; if (ampStK(I,cross.ax,now)==='g' && ampStK(I,cross.ax,now+3)==='g') break; }
       TRAFFIC.nextT=1e9; S.dist=st.d-200; meP.v=0; for (let t2=0;t2<3;t2+=0.05){ TRAFFIC.xT=Math.min(TRAFFIC.xT,0.3); TRAFFIC.step(0.05,true); }
       S.dist=st.d-40; meP.v=8; TRAFFIC.xHornCd=0; let hornd=0, yl=0; const seen=new Set(), dbgc=[], ls=[];
       for (let t2=0;t2<12;t2+=0.05){ ampRider(0.05); S.dist+=meP.v*0.05; TRAFFIC.step(0.05,true); if (Math.round(t2*20)%20===0) ls.push(ampStK(I,cross.ax,Date.now()/1000)+ampStK(I,st.sl.ax,Date.now()/1000)+':'+TRAFFIC.xact.map(o=>Math.round(o.X.sStop-o.s)+'/'+o.v.toFixed(0)+(o._ms?'m':'')).join(',')); TRAFFIC.xact.forEach(c=>{ if (c.yl>1.1 && !c._lg){ c._lg=1; dbgc.push([+c.v.toFixed(1), +meP.v.toFixed(1), +(TRAFFIC.xHornCd||0).toFixed(1), c.hornd||0, +(c.X.sStop-c.s).toFixed(1), ampStK(c.X.I,c.X.ax,Date.now()/1000), TRAFFIC.xact.map(o=>[+(o.X.sStop-o.s).toFixed(0),+o.v.toFixed(1),o.X===c.X?1:0])]); } if (c.hornd && !seen.has(c)){ seen.add(c); hornd++; } if (c.yl>0) yl++; }); if (!train) meP.v=Math.max(meP.v, AMP.wait?0:meP.v); }
       Date.now=dn; return {train, xcars:TRAFFIC.xact.length, hornd, brakingFrames:yl, riderToLine:+(st.d-S.dist).toFixed(1), v:+meP.v.toFixed(1), dbgc, ls:ls.join(' ')}; };
   out.horn=[horn(false), horn(true)]; window.TRAIN=false;
   /* B: Überholen auf zweispuriger Einbahn, Fahrer steht */
   let d2=-1; for (let d=100; d<L-200; d+=10){ const E=TRAFFIC.owAt(d), E2=TRAFFIC.owAt(d-60); if (E && E2 && (E.lanes||1)>=2 && (E2.lanes||1)>=2 && roadWAt(d)>=6 && !rt.f.some(x=>x.d>d-120 && x.d<d+60)){ d2=d; break; } }
   out.passSpot=d2; if (d2>0){ TRAFFIC.act.slice().forEach(c=>TRAFFIC.kill(c)); TRAFFIC.xact.slice().forEach(c=>TRAFFIC.xKill(c)); S.dist=d2; meP.v=0; TRAFFIC.nextT=1e9; TRAFFIC.spawn(0.95); const c=TRAFFIC.act[TRAFFIC.act.length-1];
     if (c){ c.cd=1; c.d=d2-70; c.v=10; c.lane=0; c.lat=c.latT=-roadWAt(c.d)/4; c.mode='drive'; let minR=1e9, maxLat=-9; for (let t=0;t<25;t+=0.05){ TRAFFIC.step(0.05,true); const rr=TRAFFIC.rel(c.d); minR=Math.min(minR,Math.abs(rr)); maxLat=Math.max(maxLat,c.lat); }
       out.pass={relAfter:Math.round(TRAFFIC.rel(c.d)), lane:c.lane, maxLat:+maxLat.toFixed(2), v:+c.v.toFixed(1), alive:TRAFFIC.act.includes(c)}; } }
   return out; });
 console.log(JSON.stringify(r,null,1));
 /* Tankstelle Aral: Dreiecke als JSON für eine Schrägansicht mit matplotlib */
 const tri=await p.evaluate(()=>{ const f=ZG_FUEL.find(q=>q[5]==='b'), out=[]; for (const nm of ['tankstellen','preistafeln']){ const m=scene.getObjectByName(nm); if (!m) continue; const P=m.geometry.attributes.position.array, C=m.geometry.attributes.color?m.geometry.attributes.color.array:null;
   for (let i=0;i<P.length;i+=9){ if (Math.abs(P[i]-f[0])>45 || Math.abs(P[i+2]-f[1])>45) continue; out.push([P[i]-f[0],P[i+1],P[i+2]-f[1],P[i+3]-f[0],P[i+4],P[i+5]-f[1],P[i+6]-f[0],P[i+7],P[i+8]-f[1], C?C[i]:0.95, C?C[i+1]:0.95, C?C[i+2]:0.7]); } }
   const R=zgRoadAt(f[0],f[1]); return {tri:out, road:R?[R.x-f[0],R.z-f[1],R.tx,R.tz,R.w]:null, f}; });
 require('fs').writeFileSync('/tmp/claude-0/w/fuel_tri.json', JSON.stringify(tri));
 console.log(errs.slice(0,5).join('\n')||'no errors'); await b.close(); })();
