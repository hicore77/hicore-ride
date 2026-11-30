// 0.40.0: gelber Diagnose-Balken nur bei echtem Startabbruch und nur einmal; Menü-Neuladen und GPU-Verlust ohne Balken
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const p=await (await b.newContext()).newPage(); await serve(p);
 const U='http://127.0.0.1:8765/index.html?gl=1'; const bar=async()=>{ await p.waitForTimeout(1500); return p.evaluate(()=>[...document.querySelectorAll('div')].some(d=>/^Diagnose:/.test(d.textContent||'')&&d.style.position==='fixed')); };
 const set=async v=>p.evaluate(v=>{ localStorage.setItem('hicoreRideGPU.stage',v); localStorage.setItem('hicoreRide.stage',v); },v);
 await p.goto(U); await p.waitForTimeout(3000);
 const r={};
 await set('Menü bereit'); await p.goto(U,{waitUntil:'commit'}).catch(()=>{}); await set('Menü bereit'); await p.evaluate(()=>{}); 
 // pagehide setzt ok; Abbruch simulieren: Wert nach dem Verlassen schreiben geht nicht, daher per addInitScript vor dem Spielskript
 await p.addInitScript(()=>{ const v=sessionStorage.getItem('T_STAGE'); if (v){ localStorage.setItem('hicoreRideGPU.stage',v); localStorage.setItem('hicoreRide.stage',v); sessionStorage.removeItem('T_STAGE'); } });
 for (const [name,v] of [['Menü bereit','Menü bereit'],['GPU verloren','GPU verloren: Unable to make command encoder'],['Weltaufbau 1.','Weltaufbau 3'],['Weltaufbau 2.','Weltaufbau 3']]){ await p.evaluate(v=>sessionStorage.setItem('T_STAGE',v),v); await p.goto(U); r[name]=await bar(); }
 r.diag=await p.evaluate(()=>diagInfo());
 console.log(JSON.stringify(r)); const ok=!r['Menü bereit'] && !r['GPU verloren'] && r['Weltaufbau 1.'] && !r['Weltaufbau 2.']; console.log(ok?'OK':'FEHLER'); await b.close(); })();
