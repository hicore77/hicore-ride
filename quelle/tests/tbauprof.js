// 0.66.0 Weltaufbau-Profil: CPU-Profil (Chromium) vom Klick auf Start bis zur laufenden Fahrt. Gibt je Funktion Eigenzeit und Gesamtzeit (mit allem Aufgerufenen) aus,
// dazu das Ladeprotokoll (LOADT). Aufruf: W=dolo IPAD=1 GFX=0.7 QS='&ktx=uastc&gter=2' TOP=45 node tbauprof.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext(Object.assign({viewport:{width:480,height:270}}, process.env.IPAD?{userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}:{}));
 await serve(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300)));
 const gfx=process.env.GFX||'0.7'; await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',JSON.stringify(g)); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },gfx);
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000}); await p.evaluate(async()=>{ await (window.PROPS_READY||0); await (window.KZ_READY||0); }); await p.waitForTimeout(3000);
 const cdp=await ctx.newCDPSession(p); await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval',{interval:500}); await cdp.send('Profiler.start');
 const t0=Date.now(); await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },process.env.W||'dolo'); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:100});
 const {profile}=await cdp.send('Profiler.stop'); const wall=Date.now()-t0; if (process.env.PROF_OUT) require('fs').writeFileSync(process.env.PROF_OUT, JSON.stringify(profile));
 const lt=await p.evaluate(()=>({L:window.LOADT?Object.fromEntries(Object.entries(LOADT).filter(e=>typeof e[1]==='number').map(e=>[e[0],Math.round(e[1])])):null, vor:window.PREROLL||null}));
 const N=new Map(); profile.nodes.forEach(n=>N.set(n.id,n)); const par=new Map(); profile.nodes.forEach(n=>(n.children||[]).forEach(c=>par.set(c,n.id)));
 const self=new Map(), tot=new Map(); const dts=profile.timeDeltas, sm=profile.samples; const key=n=>{ const c=n.callFrame; return (c.functionName||'(anonym)')+':'+(c.lineNumber+1); };
 for (let i=0;i<sm.length;i++){ const dt=(dts[i]||0)/1000; let n=N.get(sm[i]); const k=key(n); self.set(k,(self.get(k)||0)+dt); const seen=new Set(); while (n){ const kk=key(n); if (!seen.has(kk)){ seen.add(kk); tot.set(kk,(tot.get(kk)||0)+dt); } n=N.get(par.get(n.id)); } }
 const top=+(process.env.TOP||40), f=m=>[...m.entries()].filter(e=>!/^\((root|program|idle)\)/.test(e[0])).sort((a,b)=>b[1]-a[1]).slice(0,top).map(e=>'  '+Math.round(e[1])+' ms  '+e[0]);
 console.log('Wanduhr', wall, 'ms · Ladeprotokoll', JSON.stringify(lt)); console.log('idle', Math.round(self.get('(idle):1')||0), 'program', Math.round(self.get('(program):1')||0), 'gc', Math.round(self.get('(garbage collector):1')||0));
 console.log('== Gesamtzeit (mit Aufgerufenem) =='); console.log(f(tot).join('\n')); console.log('== Eigenzeit =='); console.log(f(self).join('\n'));
 console.log(errs.length?errs.slice(0,10).join('\n'):'Fehler: none'); await b.close(); })();
