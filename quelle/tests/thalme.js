// 0.99.0 Grashalme Sonneninsel: Bilder (Fahrerkamera + Nahblick), Zeichenzeit mit/ohne Halme, Fehler.
// Aufruf: OUT=/pfad [TAG=neu] [PRE='window.OLD_HALME=1'] [GFX=0.7] node thalme.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ const t=m.text(); if ((m.type()==='error' && !/404|ERR_TUNNEL/.test(t)) || /grashalme|colNode/i.test(t)) errs.push(m.type()+' '+t.slice(0,300)); });
 const GFX=process.env.GFX||'0.7'; await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },GFX); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/halme', tag=process.env.TAG||'neu'; require('fs').mkdirSync(out,{recursive:true});
 await p.goto('http://127.0.0.1:8765/index.html?gl=1&ktx=uastc&gter=2'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='insel'; $('bots').value='0'; BIKE='road'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 console.log('INFO', await p.evaluate(()=>halmeInfo()+' | GTX '+GTX.on));
 await p.evaluate(()=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); window.__F0=FRC; });
 await p.waitForFunction(()=>FRC>=window.__F0+40,null,{timeout:1600000,polling:500}); await p.screenshot({path:out+'/'+tag+'_fahrer.jpg',quality:88,type:'jpeg'});
 const tm=async()=>p.evaluate(async()=>{ const f0=FRC, t0=performance.now(); await new Promise(r=>setTimeout(r,20000)); return ((performance.now()-t0)/Math.max(1,FRC-f0)).toFixed(0); });
if (!process.env.NOTIME){ console.log('MS je Bild', await tm()); if (await p.evaluate(()=>!!HALME.mesh)){ await p.evaluate(()=>{ HALME.mesh.visible=false; }); console.log('MS je Bild ohne Halme', await tm()); await p.evaluate(()=>{ HALME.mesh.visible=true; }); } }
 if (process.env.ARTEN){ const V=await p.evaluate(()=>{ const V=[]; for (let k=0;k<3;k++){ const dd=(k+0.5)*L/Math.max(3,Math.round(L/100)), q=posAt(dd), h=headingAt(dd), fx=Math.sin(h), fz=Math.cos(h), rx=-fz, rz=fx; const cx=q.x+rx*4-fx*6, cz=q.z+rz*4-fz*6, tx=q.x+rx*9+fx*8, tz=q.z+rz*9+fz*8;
     V.push(['art'+'ABC'[k], cx, terrainH(cx,cz)+1.5, cz, tx, terrainH(tx,tz), tz]); const sx=q.x-fx*48+rx*1, sz=q.z-fz*48+rz*1; V.push(['schild'+'ABC'[k], sx, terrainH(sx,sz)+1.7, sz, q.x+fx*10+rx*3, terrainH(q.x,q.z)+1, q.z+fz*10+rz*3]); } return V; });
   for (const v of V.filter(v=>!process.env.ONLY||v[0]===process.env.ONLY)){ await p.evaluate(c=>{ window._camFix=c; window.__F0=FRC; },v.slice(1)); await p.waitForFunction(()=>FRC>=window.__F0+30,null,{timeout:1600000,polling:500}); await p.screenshot({path:out+'/'+tag+'_'+v[0]+'.jpg',quality:88,type:'jpeg'}); console.log('BILD',v[0]); }
   console.log('INFO2', await p.evaluate(()=>halmeInfo())); }
 const views=await p.evaluate(()=>{ const P=me.g.position, d=headingAt?0:0; const V=[]; const x=P.x, z=P.z; for (const [n,dx,dz,h,tx,tz] of [['nah',6,6,1.2,16,14],['seite',-8,4,1.6,-20,16]]) V.push([n, x+dx, terrainH(x+dx,z+dz)+h, z+dz, x+tx, terrainH(x+tx,z+tz), z+tz]); return V; });
 for (const v of views){ await p.evaluate(c=>{ window._camFix=c; window.__F0=FRC; },v.slice(1)); await p.waitForFunction(()=>FRC>=window.__F0+30,null,{timeout:1600000,polling:500}); await p.screenshot({path:out+'/'+tag+'_'+v[0]+'.jpg',quality:88,type:'jpeg'}); console.log('BILD',v[0]); }
 console.log('ERR', errs.length?errs.join('\n'):'none'); await b.close(); })();
