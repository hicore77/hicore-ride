// 0.214.0 Fahrplanzüge: Fahrweghöhe gegen das gezeichnete Gleis (Strahl von oben auf RBN.grp/ZSB.grp), Stichprobe alle STEP m (Standard 700) je Fahrweg. Ausgabe JSON.
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message));
 await p.addInitScript(`window.BUS_CLOCK=200;window.BUS_DAY=1;`);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running && typeof RBN!=='undefined' && RBN.H && RBN.on,null,{timeout:400000,polling:2000});
 const res=await p.evaluate(async(STEP)=>{ window.requestAnimationFrame=()=>0; const wait=ms=>new Promise(r=>setTimeout(r,ms)); await wait(2000); ZFP.reset(); ZFP.graph(); ZFP.matchAll();
   const pts=[], seen=new Set(); for (const [k,pcs] of ZFP.M){ const ri=k%1000; if (ZFP.gauge(ri)!=='s') continue; for (const pc of pcs){ const P=ZFP.path(pc,0.17); let nx=0; for (let i=0;i<P.n;i++){ if (P.S[i]<nx) continue; nx=P.S[i]+STEP; const kk=P.CI[i]+':'+Math.round(P.II[i]/8); if (seen.has(kk)) continue; seen.add(kk); pts.push({x:P.X[i], y:P.Y[i], z:P.Z[i], ci:P.CI[i], nm:ZUGFP.R[ri][0]}); } } }
   pts.sort((a,b)=>Math.round(a.x/1000)-Math.round(b.x/1000)||a.z-b.z); const rc=new THREE.Raycaster(), dn=new THREE.Vector3(0,-1,0), out=[]; const t0=performance.now();
   for (const q of pts){ if (performance.now()-t0>900000) break; window._camFix=[q.x+30,q.y+10,q.z+30,q.x,q.y,q.z]; me.g.position.set(q.x,q.y,q.z); for (let i=0;i<14;i++){ RBN.step(0.5); ZSB.step(0.5); if (i%4===3) await wait(0); }
     rc.set(new THREE.Vector3(q.x,q.y+2.5,q.z),dn); rc.far=12; let hy=null, nmh=''; for (const G of [RBN.grp, ZSB.grp]){ if (!G) continue; const H=rc.intersectObject(G,true); for (const h of H){ if (hy===null || h.point.y>hy){ hy=h.point.y; nmh=(G===RBN.grp?'R':'Z'); } } }
     out.push([q.nm,q.ci,Math.round(q.x),Math.round(q.z),hy===null?null:+(q.y-hy).toFixed(2),nmh]); }
   return {n:pts.length, out}; }, +(process.env.STEP||700));
 console.log(JSON.stringify(res)); console.log('errs',errs.slice(0,5)); await b.close(); })();
