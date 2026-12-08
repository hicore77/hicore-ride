// 0.145.0 Speicher-Profil Weltaufbau: Stichproben-Heapprofil (CDP HeapProfiler.startSampling) vom Klick auf Start bis 20 s Fahrt, nach GC.
// Gibt je Funktion den noch lebenden Speicher aus (Eigen = dort angelegt). Aufruf: W=zittau [PRE='window.OLD_RG=1'] TOP=40 node theapprof.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--js-flags=--expose-gc']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await serve(ctx); const p=await ctx.newPage();
 await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',JSON.stringify(g)); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },process.env.GFX||'0.7');
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000}); await p.waitForTimeout(3000);
 const cdp=await ctx.newCDPSession(p); await cdp.send('HeapProfiler.enable'); await cdp.send('HeapProfiler.startSampling',{samplingInterval:16384});
 await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },process.env.W||'zittau'); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:200});
 await p.waitForTimeout(20000); await p.evaluate(()=>{ window.gc&&gc(); }); await p.waitForTimeout(1000);
 const heap=await p.evaluate(()=>Math.round(performance.memory.usedJSHeapSize/1e6));
 const {profile}=await cdp.send('HeapProfiler.stopSampling');
 const self=new Map(), tot=new Map(); const key=n=>(n.callFrame.functionName||'(anonym)')+':'+(n.callFrame.lineNumber+1);
 const walk=(n,st)=>{ const k=key(n); self.set(k,(self.get(k)||0)+n.selfSize); let s=n.selfSize; for (const c of n.children||[]) s+=walk(c,st.concat(k)); return s; };
 const sum=(n,anc)=>{ let s=n.selfSize; for (const c of n.children||[]) s+=sum(c,anc); const k=key(n); if (!anc.has(k)) tot.set(k,(tot.get(k)||0)+s); return s; };
 walk(profile.head,[]); (function rec(n,anc){ const k=key(n); const a2=new Set(anc); let s=n.selfSize; for (const c of n.children||[]) s+=rec(c,new Set([...a2,k])); if (!anc.has(k)) tot.set(k,(tot.get(k)||0)+s); return s; })(profile.head,new Set());
 const top=+(process.env.TOP||40), f=m=>[...m.entries()].sort((a,b)=>b[1]-a[1]).slice(0,top).map(e=>'  '+(e[1]/1e6).toFixed(1)+' MB  '+e[0]);
 console.log('Heap', heap, 'MB'); console.log('== Gesamt =='); console.log(f(tot).join('\n')); console.log('== Eigen =='); console.log(f(self).join('\n')); await b.close(); })();
