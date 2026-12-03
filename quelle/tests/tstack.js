// 0.64.1 Stapeltiefe: Lädt eine Welt mit künstlich kleinem JS-Stapel (Chromium --stack-size, Ersatz für den kleineren Stapel von Safari/WebKit am iPad)
// und meldet, wo beim Zeichnen/Shader-Übersetzen "Maximum call stack size exceeded" entsteht (Stapel gekürzt, Wiederholungsmuster gezählt).
// W0=insel fährt vorher kurz eine andere Welt (Weltwechsel in einer Sitzung).
// Aufruf: W=dolo STACK=300 IPAD=1 GFX=0.7 QS='&ktx=uastc&gter=2' [WGPU=1] [SEC=120] node tstack.js    (ROOT=../../webgpu-spiel prüft die veröffentlichte Fassung)
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const WG=!!process.env.WGPU, ST=process.env.STACK||'';
 const args=(WG?['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--enable-features=Vulkan']:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']).concat(ST?['--js-flags=--stack-size='+ST]:[]);
 const b=await chromium.launch(WG?{channel:'chromium',args}:{args});
 const ctx=await b.newContext(Object.assign({viewport:{width:+(process.env.VW||480),height:+(process.env.VH||270)}}, process.env.IPAD?{userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}:{}));
 await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,600))); p.on('console',m=>{ const t=m.text(); if (/call stack|Zeichnen|feinT|nachkompilieren|verloren|Neustart/i.test(t)) errs.push(m.type()+' '+t.slice(0,300)); });
 const gfx=process.env.GFX||'0.7';
 await p.addInitScript((g)=>{ try{ localStorage.setItem('hicoreRide.gfx',JSON.stringify(g)); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){}
   Error.stackTraceLimit=400; window.__SO=[]; window.__depth=function(){ let n=0; const f=()=>{ n++; f(); }; try{ f(); }catch(e){} return n; };
   const rec=(wo,e)=>{ if (!e || !/call stack/i.test(e.message||'') || __SO.length>=6) return; const L=(e.stack||'').split('\n').slice(1).map(l=>((l.match(/at (?:new )?([\w$.<>\[\] ]+?) \(/)||[])[1]||l.trim().slice(0,60))); const cnt={}; L.forEach(x=>cnt[x]=(cnt[x]||0)+1); __SO.push({wo, n:L.length, oben:L.slice(0,14), unten:L.slice(-40), haeufig:Object.entries(cnt).sort((a,b)=>b[1]-a[1]).slice(0,14)}); };
   window.__rec=rec;
   let T0; Object.defineProperty(window,'THREE',{configurable:true, get(){ return T0; }, set(v){ T0=v; try{ const R0=v.WebGPURenderer; if (R0){ const P=R0.prototype; ['render','compileAsync','compile','renderAsync'].forEach(k=>{ let o=P[k]; let own=Object.getPrototypeOf(P); while(!o && own){ o=own[k]; own=Object.getPrototypeOf(own); } if (!o) return; P[k]=function(){ if (!window.__d0) window.__d0={}; if (!(k in __d0)) __d0[k]=__depth(); try{ const r=o.apply(this,arguments); if (r && r.catch) r.catch(e=>rec(k+' (async)',e)); return r; }catch(e){ rec(k,e); throw e; } }; }); } }catch(e){ console.warn('wrap',e); } } });
 }, gfx);
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html'+(WG?'?x=1':'?gl=1')+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 console.log('Stapel frei im Leerlauf (Rahmen einer Minifunktion):', await p.evaluate(()=>__depth()), 'STACK='+ST, WG?'WebGPU':'WebGL');
 if (process.env.W0){ await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },process.env.W0); await p.waitForFunction(()=>S.running,null,{timeout:1500000}); await p.evaluate(()=>{ $('simW').value=180; }); await p.waitForTimeout(+(process.env.SEC0||20)*1000);
   console.log('erste Welt', process.env.W0, JSON.stringify(await p.evaluate(()=>({d:Math.round(S.dist), so:__SO.length, rerr:GFXR.rerr})))); await p.evaluate(()=>{ endRide(); }); await p.waitForTimeout(3000); await p.evaluate(()=>{ try{ document.querySelectorAll('#sum button, #summary button').forEach(b=>{}); }catch(e){} }); }
 const t0=Date.now();
 await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },process.env.W||'dolo');
 await p.waitForFunction(()=>S.running,null,{timeout:1500000}); console.log('gestartet nach', Math.round((Date.now()-t0)/1000),'s');
 await p.evaluate(()=>{ $('simW').value=180; });
 const SEC=+(process.env.SEC||120); for (let s=0;s<SEC;s+=20){ await p.waitForTimeout(20000); const r=await p.evaluate(()=>({d:Math.round(S.dist), so:__SO.length, rerr:GFXR.rerr, lw:[LW.n,LW.ok,LW.to,LW.err], d0:window.__d0, lost:(()=>{ try{ return localStorage.getItem('hicoreRide.gpuLost'); }catch(e){ return null; } })()})); console.log(s+20,'s', JSON.stringify(r)); }
 const so=await p.evaluate(()=>__SO); so.forEach(x=>console.log('== Überlauf in', x.wo, 'Tiefe', x.n, '\n oben: '+x.oben.join(' < ')+'\n häufig: '+x.haeufig.map(e=>e[0]+'×'+e[1]).join(', ')+'\n unten: '+x.unten.join(' < ')));
 console.log(errs.length?errs.slice(0,30).join('\n'):'Fehler: none'); await b.close(); })();
