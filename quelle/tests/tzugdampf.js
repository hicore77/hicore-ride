// 0.206.0 Dampfzug nach Fahrplan: Wagenlagen gegen Gelände/Gleis (Zeitraffer ohne Zeichnen). UHR (Standard 545.4), SIM (120)
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message));
 await p.addInitScript(`window.BUS_CLOCK=${process.env.UHR||545.4};window.BUS_DAY=1;`);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running && typeof RBN!=='undefined' && RBN.H && RBN.on,null,{timeout:400000,polling:2000});
 const res=await p.evaluate(async(SIM)=>{ window.requestAnimationFrame=()=>0; const wait=ms=>new Promise(r=>setTimeout(r,ms)); await wait(2000); const st=ZUGFP.S.find(s=>s[2]==='Zittau'); const y=terrainH(st[0],st[1]);
   window._camFix=[st[0]+40,y+12,st[1]+40,st[0],y,st[1]]; me.g.position.set(st[0],y,st[1]); ZFP.reset(); const out=[]; let n=0;
   for (let t=0;t<SIM;t+=0.1){ BUSFPS.sim+=0.1; RBN.step(0.1); ZSB.step(0.1); ZFP.step(0.1); n++;
     if (n%100===0){ const T=ZSB.train; if (!T){ out.push([Math.round(t),'kein']); continue; } const l=T.l; out.push([Math.round(t), +BUSFPS.clock().toFixed(2), Math.round(T.s), +T.v.toFixed(1), !!T.fp, Math.round(l.L), [Math.round(l.P[0].x),Math.round(l.P[0].z),+l.P[0].y.toFixed(1)], T.cars.map(c=>{ const q=c.o.position; return [Math.round(q.x),Math.round(q.z),+(q.y-terrainH(q.x,q.z)).toFixed(1), !!c.o.parent]; }), ZSB.lines.slice(0,3).map(L=>[Math.round(L.P[0].x),Math.round(L.P[0].z),+L.P[0].y.toFixed(1)])]); }
     if (n%50===0) await wait(0); }
   const pc=ZFP.M.get([...ZFP.M.keys()].find(k=>ZUGFP.R[k%1000][0]==='DRB')); return {out, pc:pc&&pc.map(q=>({L:Math.round(q.L), st:q.st, segs:q.segs.length, P:q.P?{n:q.P.n, L:Math.round(q.P.L), pre:Math.round(q.P.pre), st:q.P.st}:null}))}; }, +(process.env.SIM||120));
 console.log(JSON.stringify(res)); console.log('errs',errs.slice(0,5)); await b.close(); })();
