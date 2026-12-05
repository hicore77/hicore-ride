// 0.68.0 Bedienung während der Fahrt (echte Bildschleife): Menü hält nicht an, Abfrage vor Beenden/Grafik, Wenden mit Schulterblick und Warten, Testfahrt zählt nicht.
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:480,height:270}}); await serve(ctx);
 const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message)); const T={timeout:600000,polling:500}; const ok=(n,v,x)=>console.log((v?'ok   ':'FEHLER ')+n+(x!==undefined?'  '+JSON.stringify(x):''));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; $('bots').value='0'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 await p.evaluate(()=>{ window.TRAIN=0; $('simW').value=200; window.__km0=totalKm; window.__toasts=[]; const t0=window.toast; window.toast=function(x){ window.__toasts.push(String(x)); return t0.apply(this,arguments); }; });
 await p.waitForFunction(()=>S.dist>3 && meP.v>1,null,T);
 // 1 Menü
 const d0=await p.evaluate(()=>{ $('bMenu').click(); return [S.dist, S.paused, getComputedStyle($('menu')).display]; });
 await p.waitForFunction((d)=>Math.abs(S.dist-d)>4,d0[0],T).then(()=>ok('Menü offen: Fahrt läuft weiter',true,d0)).catch(()=>ok('Menü offen: Fahrt läuft weiter',false,d0));
 const m1=await p.evaluate(()=>{ const d=S.dist; $('bGo').click(); return [d, S.paused, S.running, getComputedStyle($('menu')).display, TRAFFIC.pool.length]; }); ok('Weiterfahren schließt Menü ohne Neustart', !m1[1] && m1[2] && m1[3]==='none' && m1[0]>d0[0], m1);
 // 2 Abfragen
 const a1=await p.evaluate(()=>{ $('bEnd').click(); const v=getComputedStyle($('askBox')).display, r=S.running, t=$('askBox').innerText; $('askNo').click(); return [v, r, getComputedStyle($('askBox')).display, S.running, t.replace(/\s+/g,' ').slice(0,160)]; }); ok('Beenden fragt nach, Weiterfahren bricht ab', a1[0]!=='none' && a1[1] && a1[2]==='none' && a1[3], a1);
 const a2=await p.evaluate(()=>{ window.__gr=0; const g0=window.gfxRestart; window.gfxRestart=function(){ window.__gr++; }; $('bGfx').click(); const v=getComputedStyle($('askBox')).display, t=$('askBox').innerText; $('askNo').click(); const n1=window.__gr; $('bGfx').click(); $('askYes').click(); const n2=window.__gr; window.gfxRestart=g0; return [v, n1, n2, t.replace(/\s+/g,' ').slice(0,160)]; }); ok('Grafik fragt nach (Abbrechen 0, Ja 1 Neustart)', a2[0]!=='none' && a2[1]===0 && a2[2]===1, a2);
 // 3 Wenden: frei
 await p.evaluate(()=>{ TRAFFIC.nv.cars.forEach(c=>{ c.v=0; }); window.__t0=performance.now(); window.__dir=S.dir; turnAround(); window.__utw=!!S.utW; window.__ut0=!!S.ut; });
 await p.waitForFunction(()=>!!S.ut || S.dir!==window.__dir,null,T).catch(()=>{}); const w1=await p.evaluate(()=>[window.__utw, window.__ut0, !!S.ut || S.dir!==window.__dir, me.look]); ok('Wenden frei: erst Schulterblick, dann wenden', w1[0] && !w1[1] && w1[2], w1);
 await p.waitForFunction(()=>!S.ut,null,T).catch(()=>{}); await p.waitForFunction(()=>meP.v>1,null,T).catch(()=>{});
 // 4 Wenden: Auto von hinten
 await p.evaluate(()=>{ window.__fake={o:{position:{x:0,y:0,z:0}}, nv:1, onR:1, v:10, cd:S.dir, rr:-20, ti:0, B:null}; TRAFFIC.nv.cars.push(window.__fake); window.__dir=S.dir; turnAround(); });
 await p.waitForTimeout(6000); const w2=await p.evaluate(()=>{ const r=[!!S.utW, !!S.ut, S.dir===window.__dir, S.utW?+S.utW.t.toFixed(1):null, me.lookCmd, window.__toasts.filter(x=>/Wenden/.test(x)).length]; const i=TRAFFIC.nv.cars.indexOf(window.__fake); if (i>=0) TRAFFIC.nv.cars.splice(i,1); return r; }); ok('Wenden mit Auto hinten: wartet', w2[0] && !w2[1] && w2[2], w2);
 await p.waitForFunction(()=>!!S.ut || S.dir!==window.__dir,null,T).then(()=>ok('Auto vorbei: wendet',true)).catch(()=>ok('Auto vorbei: wendet',false));
 // 5 Trainingsmodus: sofort
 await p.waitForFunction(()=>!S.ut,null,T).catch(()=>{}); const w3=await p.evaluate(()=>{ window.TRAIN=1; turnAround(); const r=[!!S.utW, !!S.ut]; window.TRAIN=0; return r; }); ok('Trainingsmodus: wendet sofort', !w3[0] && w3[1], w3);
 // 6 Testfahrt beenden
 await p.waitForFunction(()=>!S.ut,null,T).catch(()=>{});
 const e1=await p.evaluate(async()=>{ const sv=[]; const o=ACC.saveRide; ACC.saveRide=function(){ sv.push(1); return o.apply(this,arguments); }; $('bEnd').click(); $('askYes').click(); await new Promise(r=>setTimeout(r,1500)); const txt=document.body.innerText; return [S.running, totalKm===window.__km0, /Testfahrt ohne Trainer/.test(txt), S.sim, sv.length]; }); ok('Testfahrt: beendet, Kilometer unverändert, Hinweis', !e1[0] && e1[1] && e1[2], e1);
 console.log('errs',errs.slice(0,5)); await b.close(); })();
