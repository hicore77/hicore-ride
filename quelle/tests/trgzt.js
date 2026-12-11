// 0.210.0 Abbiegespuren der Region: wie viele OSM-Wege mit turn:lanes liegen am befahrbaren Netz (ZTA), Pfeile (buildZtMarks) alt/neu, Einordnen-Einträge (lnTLIdx),
// und für jede Region-Abbiegespur: findet lnTL sie am Knoten (Kante + Knoten aus GN.rg)? OUT=datei.json schreibt die Liste. Alt: PRE='window.OLD_RGZT=1'
const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE '+e.message));
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 await p.waitForTimeout(3000);
 const r=await p.evaluate((ZG)=>{ const o={}; let t0=performance.now(); ZTA=null; const Z=ztAll(); o.ztMs=Math.round(performance.now()-t0); o.zt={gesamt:(Z||[]).length-1, region:ZTA?ZTA.n:0, regionAlle:ZTA?ZTA.alle:0};
   t0=performance.now(); const g=buildZtMarks(); o.marksMs=Math.round(performance.now()-t0); o.marks=g?g.userData.stat:null;
   const C=(typeof TRAFFIC!=='undefined' && TRAFFIC.lnTLIdx)?TRAFFIC:null; o.lnObj=!!C; if (!C) return o; C._tlD=null; const W=C.lnTLIdx(); o.tlEintraege=W.length;
   /* je Regions-Eintrag: Knoten in GN.rg in der Nähe des Wegendes, Kante dorthin in Fahrtrichtung, lnTL findet etwas? */
   const D=GN.rg, inZ=(x,z)=>rgInZ(x,z); const NG=new Map(); D.nodes.forEach((n,i)=>{ const k=Math.floor(n.x/30)+','+Math.floor(n.z/30); let l=NG.get(k); if (!l) NG.set(k,l=[]); l.push(i); });
   const A=gAdj(D); let ok=0, kein=0, nichtKnoten=0; const liste=[];
   (ZG?W.filter(w=>inZ(w.x,w.z)):W.filter(w=>!inZ(w.x,w.z))).forEach(w=>{ let bn=-1, bd=30; const cx=Math.floor(w.x/30), cz=Math.floor(w.z/30); for (let a=-1;a<=1;a++) for (let c=-1;c<=1;c++) for (const i of NG.get((cx+a)+','+(cz+c))||[]){ const d=Math.hypot(D.nodes[i].x-w.x,D.nodes[i].z-w.z); if (d<bd && (A[i]||[]).length>=3){ bd=d; bn=i; } }
     if (bn<0){ nichtKnoten++; { let m=1e9; D.nodes.forEach((n,i)=>{ if ((A[i]||[]).length>=3){ const d=Math.hypot(n.x-w.x,n.z-w.z); if (d<m) m=d; } }); liste.push([Math.round(w.x),Math.round(w.z),'kein Knoten ≥3 Arme in 30 m', Math.round(m), w.len|0]); } return; }
     let hit=null; for (const k of A[bn]){ const E=D.edges[k]; const t=C.lnTL(k,bn); if (t && t.L===w.L){ hit=k; break; } }
     if (hit!=null){ ok++; liste.push([Math.round(w.x),Math.round(w.z),'ok',w.L.map(x=>x.join(';')).join('|')]); } else { kein++; const dg=A[bn].map(k=>{ const E=D.edges[k], t=C.lnTL(k,bn); return [Math.round(E.w||6), t?t.L.map(x=>x.join(';')).join('|'):null]; }); liste.push([Math.round(w.x),Math.round(w.z),'Zufahrt nicht erkannt',w.L.map(x=>x.join(';')).join('|'), Math.round(bd), w.nT, dg]); } });
   o.region={eintraege:ok+kein+nichtKnoten, erkannt:ok, nichtErkannt:kein, keinKnoten:nichtKnoten}; o.liste=liste; o.heap=Math.round(performance.memory.usedJSHeapSize/1e6); return o; }, !!process.env.ZG);
 if (process.env.OUT) fs.writeFileSync(process.env.OUT, JSON.stringify(r,null,1)); delete r.liste; console.log(JSON.stringify(r,null,1)); await b.close(); })();
