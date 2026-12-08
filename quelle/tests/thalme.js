// 0.102.0 Gras Sonneninsel (FluffyGrass): Bilder (Fahrerkamera + Blicke nah/seite/weit), Zeichenzeit mit/ohne Gras, Fehler.
// Aufruf: OUT=/pfad [TAG=neu] [QS='&halme=100'] [ONLY=seite] [NOTIME=1] [PRE='window.OLD_HALME=1'] [GFX=0.7] node thalme.js
// Kamerasprünge einzeln fahren (ONLY), SwiftShader verliert sonst das Gerät.
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ const t=m.text(); if ((m.type()==='error' && !/404|ERR_TUNNEL/.test(t)) || /grashalme|colNode/i.test(t)) errs.push(m.type()+' '+t.slice(0,300)); });
 const GFX=process.env.GFX||'0.7'; await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },GFX); if (process.env.PRE) await p.addInitScript(process.env.PRE); if (process.env.DIST) await p.addInitScript('window.__DIST='+process.env.DIST);
 const out=process.env.OUT||'/tmp/halme', tag=process.env.TAG||'neu'; require('fs').mkdirSync(out,{recursive:true});
 await p.goto('http://127.0.0.1:8765/index.html?gl=1&ktx=uastc&gter=2'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='insel'; $('bots').value='0'; BIKE='road'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 console.log('INFO', await p.evaluate(()=>halmeInfo()+' | GTX '+GTX.on));
 await p.evaluate(()=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); window.__F0=FRC; if (window.__DIST){ S.dist=+window.__DIST; snapCam=true; } });
 await p.waitForFunction(()=>FRC>=window.__F0+40,null,{timeout:1600000,polling:500}); await p.screenshot({path:out+'/'+tag+'_fahrer.jpg',quality:88,type:'jpeg'});
 const tm=async()=>p.evaluate(async()=>{ const f0=FRC, t0=performance.now(); await new Promise(r=>setTimeout(r,20000)); return ((performance.now()-t0)/Math.max(1,FRC-f0)).toFixed(0); });
if (!process.env.NOTIME){ console.log('MS je Bild', await tm()); if (await p.evaluate(()=>!!HALME.mesh)){ await p.evaluate(()=>{ HALME.mesh.visible=false; }); console.log('MS je Bild ohne Gras', await tm()); await p.evaluate(()=>{ HALME.mesh.visible=true; }); } }
 const views=await p.evaluate(()=>{ const P=me.g.position, d=headingAt?0:0; const V=[]; const x=P.x, z=P.z; for (const [n,dx,dz,h,tx,tz] of [['nah',6,6,1.2,16,14],['seite',-8,4,1.6,-20,16],['weit',0,-10,2.2,40,60]]) V.push([n, x+dx, terrainH(x+dx,z+dz)+h, z+dz, x+tx, terrainH(x+tx,z+tz), z+tz]); const f=new THREE.Vector3(); camera.getWorldDirection(f); f.y=0; f.normalize(); for (const [n,b,h,a] of [['oben',-25,32,70],['hoch',-8,9,45]]) V.push([n, x+f.x*b, terrainH(x,z)+h, z+f.z*b, x+f.x*a, terrainH(x+f.x*a,z+f.z*a), z+f.z*a]); return V; });
 for (const v of views.filter(v=>!process.env.ONLY||v[0]===process.env.ONLY)){ await p.evaluate(c=>{ window._camFix=c; window.__F0=FRC; },v.slice(1)); await p.waitForFunction(()=>FRC>=window.__F0+30,null,{timeout:1600000,polling:500}); await p.screenshot({path:out+'/'+tag+'_'+v[0]+'.jpg',quality:88,type:'jpeg'}); console.log('BILD',v[0]); }
 console.log('ERR', errs.length?errs.join('\n'):'none'); await b.close(); })();
