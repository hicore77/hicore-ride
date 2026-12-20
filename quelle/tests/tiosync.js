// 0.275.0 Baum-Aufblitzen: zählt Bilder, in denen die Baummitte iO ohne die Matrizen hochging (bad). Aufruf: OUT=/tmp/x PRE="window.FL_MS=0.05;" KM=0 N=16 ST=6 EVAL="JSON.stringify(window.__MM)" node tiosync.js (alt: PRE+="window.OLD_IOSYNC=1;")
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300))); p.on('crash',()=>console.log('CRASH'));
 await p.addInitScript(j=>{ try{ localStorage.setItem('hicoreRide.jz',JSON.stringify(j)); }catch(e){} }, process.env.JZ||'herbst'); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/blz'; require('fs').mkdirSync(out,{recursive:true});
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(([W,SEL])=>{ SZN.sel=SEL; selWorld=W; $('bots').value='0'; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, [process.env.W||'sax', process.env.JZ||'herbst']); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:500});
 await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; });
 await p.evaluate(()=>{ window.__MM={bad:0,ok:0,fr:0}; const V=new Map(); const tick=()=>{ try{ const W=GT.w||{}; for (const k in W) for (const S of [W[k], W[k].old].filter(Boolean)) for (const im of [...S.near,...S.far]){ const o=im.geometry.attributes.iO, a=im.instanceMatrix; if (!o) continue; const pv=V.get(im)||[a.version,o.version]; const da=a.version!==pv[0], dO=o.version!==pv[1]; if (dO&&!da) __MM.bad++; else if (dO) __MM.ok++; V.set(im,[a.version,o.version]); } __MM.fr++; }catch(e){} requestAnimationFrame(tick); }; requestAnimationFrame(tick); });
 const km0=+(process.env.KM||3), N=+(process.env.N||60), ST=+(process.env.ST||3);
 await p.evaluate(d=>{ S.dist=d; snapCam=true; },km0*1000); await p.waitForTimeout(+(process.env.WAIT||60000));
 for (let i=0;i<N;i++){ await p.evaluate(d=>{ S.dist=d; window.__F0=FRC; },km0*1000+i*ST); if (process.env.SNAP) await p.evaluate(()=>{ snapCam=true; }); if (process.env.STW) await p.waitForTimeout(+process.env.STW); await p.waitForFunction(()=>FRC>=window.__F0+2,null,{timeout:600000});
   if (process.env.EVAL) console.log('EVAL',i,JSON.stringify(await p.evaluate(process.env.EVAL)));
   await p.screenshot({path:out+'/f'+String(i).padStart(3,'0')+'.png'}); }
 console.log('FEHLER', errs.length?errs.join('\n'):'none'); await b.close(); })();
