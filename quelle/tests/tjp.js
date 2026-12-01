// 0.54.0: Kreuzungsflächen im Spiel prüfen: Anzahl, Rechenzeit, Gelände/Bankett nicht über der Fläche, Hauptband darüber, Netze/Dreiecke; Lageplan-JSON (OUT) für werkzeuge/jp_bild.py
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>{ errs.push(e.message); console.log('PE',e.message); }); p.on('console',m=>{ if (/Kreuzungsfl|warn/i.test(m.text())) console.log('C',m.text().slice(0,200)); });
 if (process.env.OLD) await p.addInitScript(()=>{ window.OLD_JPATCH=1; });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; });
 const r=await p.evaluate(()=>{ const o={}; let tris=0, meshes=0; worldGroup.traverse(m=>{ if (m.isMesh && m.geometry){ meshes++; const g=m.geometry; tris+=(g.index?g.index.count:g.attributes.position.count)/3; } }); o.meshes=meshes; o.tris=Math.round(tris);
   if (!JP){ o.jp=null; return o; } o.dyH=[...JP.dy.values()].sort((a,b)=>a-b).filter((v,i,A)=>i%Math.max(1,Math.floor(A.length/8))===0||i===A.length-1).map(v=>+v.toFixed(2)); o.nDy=JP.dy.size; o.nJ=JP.nJ; o.nF=JP.nF; o.ms=+JP.ms.toFixed(1); o.polys=JP.polys.length;
   const jm=worldGroup.getObjectByName('kreuzungsflaechen'), fm=worldGroup.getObjectByName('sperrflaechen'); o.jTris=jm?jm.geometry.index.count/3:0; const ma=m=>{ if (!m) return 0; const P=m.geometry.attributes.position, I=m.geometry.index.array; let a=0; for (let i=0;i<I.length;i+=3){ const ax=P.getX(I[i]), az=P.getZ(I[i]), bx=P.getX(I[i+1]), bz=P.getZ(I[i+1]), cx=P.getX(I[i+2]), cz=P.getZ(I[i+2]); a+=Math.abs((bx-ax)*(cz-az)-(cx-ax)*(bz-az))/2; } return Math.round(a); }; o.meshArea=[ma(jm),ma(fm)]; o.polyArea=[0,0]; JP.polys.forEach(P=>{ let a=0; const R=P.ring; for (let i=0;i<R.length;i++){ const A=R[i], B=R[(i+1)%R.length]; a+=A[0]*B[2]-B[0]*A[2]; } o.polyArea[P.kind==='j'?0:1]+=Math.round(Math.abs(a)/2); }); o.fTris=fm?fm.geometry.index.count/3:0;
   /* Gelände unter der Fläche? Hauptband darüber? */ const DF=[]; let n=0, terUp=0, terMax=-9, mainLow=0, mainN=0, worst=null;
   JP.polys.forEach(P=>{ for (let x=Math.ceil(P.bb[0]); x<P.bb[2]; x+=1.5) for (let z=Math.ceil(P.bb[1]); z<P.bb[3]; z+=1.5){ const y0=jpYAt(P,x,z); if (y0==null) continue; const y=P.kind==='j'?jpH(P,y0,x,z):y0; n++; const top=y+(P.kind==='j'?0.03:0.015), t=terrainMeshH(x,z); if (t>top-0.02){ terUp++; if (t-top>terMax){ terMax=t-top; worst=[x,z]; } }
       const c=courseNear(x,z,12); if (c.i>=0 && c.d<ROADW[c.i]/2-0.3){ mainN++; const df=top-(c.y+roadCrown(0.5-c.d/ROADW[c.i])); DF.push(df); if (df>-0.01) mainLow++; } } });
   DF.sort((a,b)=>a-b); o.df=[0.1,0.5,0.9,0.99,1].map(q=>+(DF[Math.min(DF.length-1,Math.floor(q*DF.length))]||0).toFixed(3)); Object.assign(o,{samp:n, terUp, terMax:+terMax.toFixed(3), worst, mainN, mainLow});
   const D=gnData(); o.plan={J:JP.polys.map(P=>({k:P.kind, x:P.x, z:P.z, ring:P.ring.map(q=>[+q[0].toFixed(2),+q[1].toFixed(2),+q[2].toFixed(2)])})), cut:[...JP.cut]};
   return o; });
 const plan=r.plan; delete r.plan; console.log(JSON.stringify(r)); console.log('Seitenfehler', errs.length?errs:'none');
 if (process.env.OUT && plan) require('fs').writeFileSync(process.env.OUT, JSON.stringify(plan)); await b.close(); })();
