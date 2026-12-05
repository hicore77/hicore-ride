// 0.68.0 Schilder auf Kreuzungsflächen: zählt über die ganze Karte Zittau Wegweiser/Ortstafeln (gnSigns) und OSM-Punktobjekte, die auf einer Kreuzungs-/Asphaltfläche stehen, alt und neu.
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE '+e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const r=await p.evaluate(()=>{ const out={jp:JP?JP.polys.length:0}; const d=gnData();
   const cnt=()=>{ const st=gnSigns(), o={jw:0,ort:0,jwOn:0,ortOn:0,jwRoad:0}; st.forEach(q=>{ o[q.t]++; if (jpLook(q.x,q.z,0.3)) o[q.t+'On']++; if (q.t==='jw'){ const g=gnNear(q.x,q.z,20); if (g.d<g.w/2+0.3) o.jwRoad++; } }); return o; };
   window.OLD_JPSIGN=1; d.signs=null; out.alt=cnt(); window.OLD_JPSIGN=0; d.signs=null; JPS.mv=JPS.drop=0; JPS.list=[]; out.neu=cnt(); out.ortJPS=[JPS.mv,JPS.drop];
   /* OSM-Punktobjekte: Lage wie face() alt, dann neu */
   const K={laterne:0.5,haltestelle:0.6,hydrant:0.5,briefkasten:0.6,vorfahrt:0.6,stopp:0.6,container:1.2,automat:0.6,ladesaeule:0.6,bench:0.9,wegweiser:0.7,waste:0.5,tafel:0.8,info:0.8}; const zo={}; JPS.mv=JPS.drop=0; JPS.list=[];
   const bad=(x,z)=>{ if (jpLook(x,z,0.3)) return 1; const g=zoPath(x,z,25); return g.d<g.w-0.1?2:0; };
   for (const L of ZO.idx.values()) for (const o of L){ if (o.t!=='p' || K[o.k]==null) continue; const clr=K[o.k]; let x=o.x, z=o.z; const pp=zoPath(x,z,25); if (pp.d<25 && pp.d<pp.w+clr && pp.d>0.05){ const k=(pp.w+clr)/pp.d; x=pp.px+(x-pp.px)*k; z=pp.pz+(z-pp.pz)*k; }
     else if (pp.d<=0.05 && gnNear(x,z,25).k>=0){ const g=gnNear(x,z,25), E=GN.d.edges[g.k], P=E.P, i=Math.min(P.length-2,Math.max(0,g.i)); let fx=P[i+1].x-P[i].x, fz=P[i+1].z-P[i].z; const fl=Math.hypot(fx,fz)||1; fx/=fl; fz/=fl; if (i<P.length/2){ fx=-fx; fz=-fz; } var nx=pp.px-fz*(pp.w+clr), nz=pp.pz+fx*(pp.w+clr); }
     const e=zo[o.k]=zo[o.k]||{n:0,altFlaeche:0,altStrasse:0,neuSchlecht:0,weg:0}; e.n++; const b0=bad(x,z); if (b0===1) e.altFlaeche++; if (b0===2) e.altStrasse++;
     if (pp.d<=0.05 && gnNear(x,z,25).k>=0){ x=nx; z=nz; } const q=jpOff(x,z,Math.max(0.35,clr*0.6),clr,'zo:'+o.k); if (!q){ e.weg++; e.neuSchlecht++; } else if (bad(q[0],q[1])) e.neuSchlecht++; }
   out.zo=zo; out.bsp=JPS.list.slice(0,12); return out; });
 console.log(JSON.stringify(r)); await b.close(); })();
