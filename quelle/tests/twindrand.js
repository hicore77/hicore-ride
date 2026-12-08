// 0.114.0 Büschel/Blumen am Straßenrand im Wind: zwei Bilder mit fester Kamera im Abstand von 1,5 s, Unterschied im Randbereich.
// Aufruf: OUT=/pfad [TAG=neu] [PRE='window.OLD_WINDT=1'] node twindrand.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300))); p.on('console',m=>{ const t=m.text(); if (m.type()==='error' && !/404|ERR_TUNNEL/.test(t)) errs.push(t.slice(0,200)); });
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} window.OLD_CLDMOVE=1; }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/wr', tag=process.env.TAG||'neu'; require('fs').mkdirSync(out,{recursive:true});
 await p.goto('http://127.0.0.1:8765/index.html?gl=1&ktx=uastc&gter=2&halme=100'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='insel'; $('bots').value='0'; BIKE='road'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 await p.evaluate(()=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); const P=me.g.position, h=headingAt(S.dist), fx=Math.sin(h), fz=Math.cos(h), rx=-fz, rz=fx;
   const cx=P.x+rx*1.5+fx*2, cz=P.z+rz*1.5+fz*2, tx=P.x+rx*6+fx*9, tz=P.z+rz*6+fz*9; window._camFix=[cx,terrainH(cx,cz)+1.3,cz,tx,terrainH(tx,tz)+0.2,tz]; window.__F0=FRC; });
 await p.waitForFunction(()=>FRC>=window.__F0+30,null,{timeout:1600000,polling:500});
 await p.screenshot({path:out+'/'+tag+'_a.png'}); const t0=await p.evaluate(()=>WIND.t.value);
 await p.evaluate(()=>{ window.__F0=FRC; }); await p.waitForFunction(()=>FRC>=window.__F0+2,null,{timeout:600000,polling:300});
 await p.screenshot({path:out+'/'+tag+'_b.png'}); const t1=await p.evaluate(()=>WIND.t.value); console.log('WIND.t', t0.toFixed(2), t1.toFixed(2));
 console.log('ERR', errs.length?errs.join('\n'):'none'); await b.close(); })();
