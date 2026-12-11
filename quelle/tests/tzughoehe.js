// 0.214.0 Fahrplanzüge: Höhe der Fahrwege gegen Gelände/Gleis (terrainH enthält rbH), getrennt nach RBN-Kette / ZSB-Linie, dazu Zufalls-Fahrwege (RBN.trPath) als Vergleich. Ausgabe JSON.
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message));
 await p.addInitScript(`window.BUS_CLOCK=${process.env.UHR||420};window.BUS_DAY=1;window.LO=${process.env.LO||-0.4};`);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running && typeof RBN!=='undefined' && RBN.H && RBN.on,null,{timeout:400000,polling:2000});
 const res=await p.evaluate(async()=>{ window.requestAnimationFrame=()=>0; await new Promise(r=>setTimeout(r,2000)); ZFP.reset(); ZFP.graph(); ZFP.matchAll();
   const H={rbn:{}, zsb:{}}, bad=[]; const bin=(o,d)=>{ const k=d<-1?'<-1':d<-0.4?'-1..-0.4':d<-0.1?'-0.4..-0.1':d<0.4?'ok':d<1.5?'0.4..1.5':'>1.5'; o[k]=(o[k]||0)+1; };
   let np=0; for (const [k,pcs] of ZFP.M){ const ri=k%1000; if (ZFP.gauge(ri)!=='s') continue; for (const pc of pcs){ const P=ZFP.path(pc,0.17); np++; let run=null;
       for (let i=0;i<P.n;i++){ const d=P.Y[i]-terrainH(P.X[i],P.Z[i]); bin(P.CI[i]>=0?H.rbn:H.zsb,d); const lo=d<(+window.LO||-0.4);
         if (lo){ if (!run) run={nm:ZUGFP.R[ri][0], ci:P.CI[i], x:Math.round(P.X[i]), z:Math.round(P.Z[i]), min:d, n:0, s0:P.S[i]}; run.min=Math.min(run.min,d); run.n++; run.s1=P.S[i]; } else if (run){ bad.push(run); run=null; } } if (run) bad.push(run); } }
   const key=r=>r.ci+':'+Math.round(r.x/50)+':'+Math.round(r.z/50), seen=new Map(); for (const r of bad){ const q=seen.get(key(r)); if (!q || r.min<q.min) seen.set(key(r),r); }
   const list=[...seen.values()].sort((a,b)=>a.min-b.min).slice(0,40).map(r=>[r.nm,r.ci,r.x,r.z,+r.min.toFixed(2),r.n,Math.round(r.s1-r.s0)]);
   /* Vergleich: alle RBN-Ketten roh */ const C={}; let fl={}; for (const c of RBN.C){ if (c.dis) continue; for (let i=0;i<c.n;i+=3){ bin(C,c.Y[i]-terrainH(c.X[i],c.Z[i])); } }
   const zl=ZSB.lines.map((l,li)=>{ const d=l.P.map(p=>p.y-terrainH(p.x,p.z)).sort((a,b)=>a-b); return [li,l.g,l.side?1:0,Math.round(l.L),+d[0].toFixed(2),+d[d.length>>1].toFixed(2),+d[d.length-1].toFixed(2), Object.keys(l).join(',')]; }); const use={}; for (const [k,pcs] of ZFP.M){ if (ZFP.gauge(k%1000)!=='s') continue; for (const pc of pcs){ const P=ZFP.path(pc,0.17); for (let i=0;i<P.n;i++) if (P.CI[i]<0) use[-1-P.CI[i]]=(use[-1-P.CI[i]]||0)+1; } } return {np, H, roh:C, stellen:seen.size, list, zl, use}; });
 console.log(JSON.stringify(res)); console.log('errs',errs.slice(0,5)); await b.close(); })();
