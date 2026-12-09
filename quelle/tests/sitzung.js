// Interaktive Spielsitzung: Seite bleibt offen, JS-Schnipsel aus DIR/in/*.js werden nacheinander ausgeführt (Ergebnis DIR/out/<name>.json).
// Gibt ein Schnipsel {shot:'datei.jpg', wait:N} zurück, wird nach N Bildern ein Bildschirmfoto gemacht. Aufruf: [DIR=/tmp/sess] [AT='[x,z]'] [GFX=0.7] [PRE=..] node sitzung.js
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs'), path=require('path');
(async()=>{ const DIR=process.env.DIR||'/tmp/sess'; fs.mkdirSync(DIR+'/in',{recursive:true}); fs.mkdirSync(DIR+'/out',{recursive:true});
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'].concat(process.env.GC?['--js-flags=--expose-gc','--enable-precise-memory-info']:[])});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage();
 const log=t=>{ fs.appendFileSync(DIR+'/log.txt',t+'\n'); }; p.on('pageerror',e=>log('PE '+(e.stack||e.message).slice(0,600))); p.on('console',m=>{ const t=m.text(); if (m.type()==='error' && !/404|ERR_TUNNEL/.test(t)) log('ERR '+t.slice(0,300)); else if (/^##/.test(t)) log(t); });
 const GFX=process.env.GFX||'0.7'; await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },GFX); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const AT=JSON.parse(process.env.AT||'[3941,-5778]');
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(([x,z,process_W])=>{ if (process_W==='dolo') DL_PICK={x,z,n:'Sitzung'}; else START_PICK={x,z,n:'Sitzung'}; selWorld=(process_W||'zittau'); $('bots').value='0'; BIKE='road'; $('bSim').click(); },[AT[0],AT[1],process.env.W||'']); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 await p.evaluate(()=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); });
 const done=new Set(fs.readdirSync(DIR+'/in').filter(f=>f.endsWith('.js'))); log('BEREIT');   /* Schnipsel einer früheren Sitzung nicht wiederholen */
 for(;;){ const fsn=fs.readdirSync(DIR+'/in').filter(f=>f.endsWith('.js')&&!done.has(f)).sort(); if (fs.existsSync(DIR+'/in/ENDE')) break;
   for (const f of fsn){ done.add(f); const name=f.replace(/\.js$/,''); let r; try{ r=await p.evaluate(fs.readFileSync(DIR+'/in/'+f,'utf8')); }catch(e){ r={fehler:String(e.message).slice(0,1500)}; }
     if (r && r.shot){ try{ await p.evaluate(()=>{ window.__F0=FRC; }); await p.waitForFunction(n=>FRC>=window.__F0+n,r.wait||40,{timeout:1600000,polling:400}); await p.screenshot({path:r.shot,quality:88,type:'jpeg'}); }catch(e){ r.fehler=String(e.message).slice(0,500); } }
     fs.writeFileSync(DIR+'/out/'+name+'.json',JSON.stringify(r===undefined?null:r)); }
   await new Promise(r=>setTimeout(r,700)); }
 await b.close(); })();
