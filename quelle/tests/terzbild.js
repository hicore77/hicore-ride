// 0.260.0 Runden-Welt Osterzgebirge (ERZTALER 100 km): Fahrerblick an mehreren Stellen der Runde + Menükarte „Runden“.
// Aufruf: OUT=/ordner KM='[0,20,45,60,80,94]' node terzbild.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext(Object.assign(process.env.IPAD?{userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}:{},{viewport:{width:+(process.env.VW||960),height:+(process.env.VH||540)}})); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300))); p.on('crash',()=>console.log('CRASH'));
 await p.addInitScript(()=>{ window.SHOW_ALL_WORLDS=1; try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/erzb'; require('fs').mkdirSync(out,{recursive:true});
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ try{ const t=[...document.querySelectorAll('button,div')].find(e=>/^Welt$/.test((e.textContent||'').trim())); if (t) t.click(); }catch(e){} }); await p.waitForTimeout(800);
 const card=await p.$('#rwCard'); if (card){ await card.scrollIntoViewIfNeeded(); await p.waitForTimeout(400); await card.screenshot({path:out+'/menue_runden.png'}); console.log('BILD menue'); }
 await p.evaluate(()=>{ selWorld='erz'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.tod='mittag'; try{ ATMO.apply(); }catch(e){} $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:500});
 await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; });
 const KM=JSON.parse(process.env.KM||'[0,20,45,60,80,94]');
 for (const km of KM){ await p.evaluate(d=>{ S.dist=d; snapCam=true; },km*1000); await p.waitForTimeout(+(process.env.WAIT||12000)); await p.evaluate(()=>{ window.__F0=FRC; }); await p.waitForFunction(()=>FRC>=window.__F0+8,null,{timeout:1600000});
   const info=await p.evaluate(()=>({y:+(me.g.position.y+300).toFixed(0), e:(typeof curEdgeName==='function'?curEdgeName():'')}));
   await p.screenshot({timeout:300000,path:out+'/km'+String(km).padStart(3,'0')+'.jpg',quality:85}); console.log('BILD km',km,JSON.stringify(info));
   const CAMS=JSON.parse(process.env.CAMS||'[]'); for (let ci=0;ci<CAMS.length;ci++){ await p.evaluate(c=>{ const P=me.g.position; window._camFix=[P.x+c[0],P.y+c[1],P.z+c[2],P.x,P.y,P.z]; window.__F0=FRC; },CAMS[ci]); await p.waitForTimeout(2000); await p.waitForFunction(()=>FRC>=window.__F0+5,null,{timeout:1600000}); await p.screenshot({path:out+'/km'+String(km).padStart(3,'0')+'_c'+ci+'.jpg',quality:85}); console.log('BILD cam',ci); }
   await p.evaluate(()=>{ window._camFix=null; }); }
 console.log('FEHLER', errs.length?errs.join('\n'):'none'); await b.close(); })();
