// 0.260.0 Runden-Welt Osterzgebirge (ERZTALER 100 km): Fahrerblick an mehreren Stellen der Runde + Menükarte „Runden“.
// Aufruf: OUT=/ordner KM='[0,20,45,60,80,94]' node terzbild.js   (0.286.0: andere Runde mit PRE='window.__TW="erz40"')
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext(Object.assign(process.env.IPAD?{userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}:{},{viewport:{width:+(process.env.VW||960),height:+(process.env.VH||540)}})); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300))); p.on('crash',()=>console.log('CRASH')); p.on('console',m=>{ const t=m.text(); if (/haeuser|atlas|Error/i.test(t)) console.log('CONSOLE',t.slice(0,400)); });
 await p.addInitScript(()=>{ window.SHOW_ALL_WORLDS=1; window.HTCNT={}; window.FLDBG=[]; try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/erzb'; require('fs').mkdirSync(out,{recursive:true});
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ try{ const t=[...document.querySelectorAll('button,div')].find(e=>/^Welt$/.test((e.textContent||'').trim())); if (t) t.click(); }catch(e){} }); await p.waitForTimeout(800);
 await p.evaluate(()=>MEN.seite('wpRunde')); const card=await p.$('#menu .card'); if (card){ await card.scrollIntoViewIfNeeded(); await p.waitForTimeout(400); await card.screenshot({path:out+'/menue_runden.png'}); console.log('BILD menue'); }
 await p.evaluate(()=>{ selWorld=window.__TW||'erz'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.tod='mittag'; try{ ATMO.apply(); }catch(e){} $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:500});
 await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; });
 if (process.env.ATLAS){ const d=await p.evaluate(()=>facadeTextures().atlasFn().image.toDataURL('image/png')); require('fs').writeFileSync(out+'/atlas.png',Buffer.from(d.split(',')[1],'base64')); console.log('BILD atlas'); }
 const KM=JSON.parse(process.env.KM||'[0,20,45,60,80,94]');
 for (const km of KM){ await p.evaluate(d=>{ S.dist=d; snapCam=true; },km*1000); await p.waitForTimeout(+(process.env.WAIT||12000)); await p.evaluate(()=>{ window.__F0=FRC; }); await p.waitForFunction(()=>FRC>=window.__F0+8,null,{timeout:1600000});
   if (process.env.EVAL) console.log('EVAL',JSON.stringify(await p.evaluate(process.env.EVAL)));
   const info=await p.evaluate(()=>({y:+(me.g.position.y+300).toFixed(0), e:(typeof curEdgeName==='function'?curEdgeName():'')}));
   await p.screenshot({timeout:300000,path:out+'/km'+String(km).padStart(3,'0')+'.jpg',quality:85}); console.log('BILD km',km,JSON.stringify(info));
   const CAMS=JSON.parse(process.env.CAMS||'[]'); for (let ci=0;ci<CAMS.length;ci++){ await p.evaluate(c=>{ const P=me.g.position; window._camFix=[P.x+c[0],P.y+c[1],P.z+c[2],P.x,P.y,P.z]; window.__F0=FRC; },CAMS[ci]); await p.waitForTimeout(2000); await p.waitForFunction(()=>FRC>=window.__F0+5,null,{timeout:1600000}); await p.screenshot({path:out+'/km'+String(km).padStart(3,'0')+'_c'+ci+'.jpg',quality:85}); console.log('BILD cam',ci); }
   const CA=JSON.parse(process.env.CAMABS||'[]'); for (let ci=0;ci<CA.length;ci++){ await p.evaluate(c=>{ const y=me.g.position.y; window._camFix=[c[0],y+c[1],c[2],c[3],y+c[4],c[5]]; window.__F0=FRC; },CA[ci]); await p.waitForTimeout(+(process.env.CAMWAIT||3000)); await p.waitForFunction(()=>FRC>=window.__F0+5,null,{timeout:1600000}); await p.screenshot({path:out+'/km'+String(km).padStart(3,'0')+'_a'+ci+'.jpg',quality:85}); console.log('BILD abs',ci); }
   await p.evaluate(()=>{ window._camFix=null; }); }
 console.log('TYPEN',JSON.stringify(await p.evaluate(()=>({HT:window.HTCNT||null, UG:window.UGST&&UGST.n, HST:window.HST, FL:window.FLDBG})))); console.log('FEHLER', errs.length?errs.join('\n'):'none'); await b.close(); })();
