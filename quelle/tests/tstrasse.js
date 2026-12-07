// 0.50.1: Ragen Ring-Gebäude (Treppen, Vorbauten, Sockel) in den Fahrbahnraum? Prüft jede bodennahe Ecke aller RB_GEO-Gebäude gegen gnNear (Fahrbahn + Rand)
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.waitForTimeout(5000);
 const r=await p.evaluate((M)=>{ const O=RB_GEO(terrainH), out=[];
   O.forEach(F=>{ if (F.name==="wa_str") return;   /* 0.90.0: Parkstreifen/Bordstein der Weinauallee liegen absichtlich am Fahrbahnrand */ const P=F.w.p, seen=new Set(); let n=0, worst=0, at=null;
     for (let i=0;i<P.length;i+=3){ const x=P[i], y=P[i+1], z=P[i+2], key=Math.round(x*2)+','+Math.round(z*2); if (seen.has(key)) continue; seen.add(key);
       const th=terrainH(x,z); if (y>th+2.5) continue; const g=gnNear(x,z,30); if (g.k<0) continue; const over=g.w/2+M-g.d; if (over>0){ n++; if (over>worst){ worst=over; at=[+x.toFixed(1),+z.toFixed(1)]; } } }
     out.push({n:F.name, sockel:+(F.y0-F.yG).toFixed(1), hits:n, worst:+worst.toFixed(1), at}); });
   return out; }, +(process.env.M||0.5));
 r.forEach(o=>console.log(JSON.stringify(o))); console.log('BAD', r.filter(o=>o.hits).map(o=>o.n).join(' ')||'keine'); errs.forEach(e=>console.log(e)); await b.close(); })();
