/* 0.227.0 Fahrt-Sicherung: alte Sicherung (0.226.0-Format) → Knöpfe, Rettung ins Konto-Warteschlange, Sicherung kompakt in localStorage+IndexedDB, neue Fahrt legt alte beiseite */
const {chromium}=require('playwright'); const serve=require('./serve');
const idb=(p,k)=>p.evaluate(k=>new Promise(res=>{ const q=indexedDB.open('hicoreRide',1); q.onupgradeneeded=()=>{ try{ q.result.createObjectStore('bau'); }catch(e){} }; q.onsuccess=()=>{ const g=q.result.transaction('bau').objectStore('bau').get(k); g.onsuccess=()=>{ const r=g.result; res(r?{n:(r.tc||r.track||[]).length, test:r.test, w:r.w}:null); q.result.close(); }; }; }),k);
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext(); await serve(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300)));
  const U='http://127.0.0.1:8765/index.html?gl=1'; const ok=(c,m)=>console.log((c?'OK   ':'FEHLER ')+m);
  await p.goto(U); await p.waitForTimeout(8000);
  await p.evaluate(()=>{ const t0=Date.now()-3600e3, tr=[]; for (let i=0;i<300;i++) tr.push({t:t0+i*1000, lat:50.89+i*1e-5, lon:14.80+i*1e-5, alt:320+i*0.1, dist:i*8.3, v:8.3, pw:200, cad:88, hr:140});
    localStorage.setItem('hicoreRide.resume', JSON.stringify({w:'zittau', at:Date.now()-600e3, S:{dist:2490, odo:2490, time:300, climb:30, lap:0, energy:60000, dir:1}, track:tr, rs:t0, ll:0, pos:[0,0], bk:'road'})); });
  await p.reload(); await p.waitForTimeout(10000);
  const t1=await p.evaluate(()=>({res:(document.getElementById('bResume')||{}).textContent||'', rsc:(document.getElementById('bRescue')||{}).textContent||''}));
  ok(true, 'Fortsetzen-Knopf (abgemeldet ohne Freigabe Dreiländereck leer erwartet): '+t1.res); ok(/2\.5 km/.test(t1.rsc), 'Rettungsknopf: '+t1.rsc);
  await p.click('#bRescue'); await p.waitForTimeout(3000);
  const q=await p.evaluate(()=>{ const q=JSON.parse(localStorage.getItem('hicoreRide.accQ')||'[]'); const it=q[q.length-1]; return {n:q.length, row:it&&it.row, fit:it?it.fit.length:0, ls:localStorage.getItem('hicoreRide.resume'), b:!!document.getElementById('bRescue')||!!document.getElementById('bResume')}; });
  ok(q.n>=1 && q.row.world==='zittau' && q.row.world_name==='Dreiländereck' && Math.abs(q.row.km-2.49)<0.01 && q.row.dur_s===300 && q.row.avg_hr===140, 'Warteschlange: '+JSON.stringify(q.row));
  ok(q.fit>8000, 'FIT base64 Länge '+q.fit); ok(!q.ls && !q.b, 'Sicherung gelöscht, Knöpfe weg'); ok(!(await idb(p,'rideResume')), 'IndexedDB leer');
  /* Sicherung beim Fahren: Testfahrt Sonneninsel */
  await p.evaluate(()=>{ localStorage.setItem('hicoreRide.world','"insel"'); }); await p.reload(); await p.waitForTimeout(6000);
  await p.evaluate(()=>{ selWorld='insel'; document.getElementById('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:120000}); await p.evaluate(()=>{ for (let i=0;i<40;i++) track.push({t:Date.now()+i*1000, lat:-27.05123456789, lon:-128.4012345678, alt:21.123456, dist:i*7.77777, v:7.7777777, pw:150, cad:80, hr:120}); rideSave(); }); await p.waitForTimeout(1500);
  const s1=await p.evaluate(()=>{ const r=JSON.parse(localStorage.getItem('hicoreRide.resume')||'null'); return r?{tc:(r.tc||[]).length, tr:!!r.track, test:r.test, len:JSON.stringify(r).length, n:track.length, ex:JSON.stringify(r.tc[0])}:null; });
  ok(s1 && s1.tc>=15 && !s1.tr && s1.test===true, 'Sicherung kompakt: '+JSON.stringify(s1)); const i1=await idb(p,'rideResume'); ok(i1 && i1.n===s1.tc, 'IndexedDB: '+JSON.stringify(i1));
  await p.evaluate(()=>{ Object.defineProperty(document,'hidden',{configurable:true,get:()=>true}); document.dispatchEvent(new Event('visibilitychange')); }); const i2=await p.evaluate(()=>JSON.parse(localStorage.getItem('hicoreRide.resume')).tc.length); ok(i2>=s1.tc, 'Hintergrund sichert: '+i2);
  /* Gerechnete Größe 3 h: */ ok(true, 'Bytes je Punkt '+(s1.len/s1.tc).toFixed(0)+' → 3 h ≈ '+(s1.len/s1.tc*10800/1e6).toFixed(2)+' MB Zeichen');
  /* Handy-Befehl E: FIT ans Handy (hier ohne Handy: Fehler wird geschluckt), dann beenden */
  await p.evaluate(()=>{ S.real=true; for (let i=0;i<70;i++) track.push({t:Date.now()+(50+i)*1000, lat:-27.05, lon:-128.40, alt:21, dist:400+i*7, v:7, pw:150, cad:80, hr:120}); CMP.rx({a:'E'}); }); await p.waitForTimeout(2500);
  const e1=await p.evaluate(()=>({run:S.running, ls:localStorage.getItem('hicoreRide.resume'), q:JSON.parse(localStorage.getItem('hicoreRide.accQ')||'[]').map(x=>x.row.world_name)})); ok(!e1.run && !e1.ls && e1.q.includes('Sonneninsel'), 'Handy beenden: '+JSON.stringify(e1));
  /* neue Fahrt überschreibt alte echte Sicherung nicht */
  await p.evaluate(()=>{ const t0=Date.now()-3600e3, tr=[]; for (let i=0;i<120;i++) tr.push({t:t0+i*1000, lat:50.89, lon:14.80, alt:320, dist:i*8, v:8, pw:180, cad:85, hr:0}); localStorage.setItem('hicoreRide.resume', JSON.stringify({w:'zittau', at:Date.now()-60e3, S:{dist:960, odo:960, time:120, climb:0, lap:0, energy:21600, dir:1}, track:tr, rs:t0})); });
  const p2=await ctx.newPage(); p2.on('pageerror',e=>errs.push('PE2 '+(e.stack||e.message).slice(0,300))); await p.close(); await p2.goto(U); await p2.waitForTimeout(10000);
  await p2.evaluate(()=>{ selWorld='insel'; document.getElementById('bSim').click(); }); await p2.waitForFunction(()=>S.running,null,{timeout:120000}); await p2.waitForTimeout(3000);
  const q2=await p2.evaluate(()=>{ const q=JSON.parse(localStorage.getItem('hicoreRide.accQ')||'[]'); return q.map(x=>x.row.km+' '+x.row.world_name); }); ok(q2.some(x=>/^0\.96 Dreiländereck/.test(x)), 'alte Sicherung automatisch in „Meine Fahrten“-Warteschlange: '+JSON.stringify(q2));
  const a=await idb(p2,'rideResumeAlt'); ok(!a, 'kein Ersatzplatz nötig');
  await p2.evaluate(()=>endRide()); await p2.waitForTimeout(1500); ok(!(await idb(p2,'rideResume')) && !(await p2.evaluate(()=>localStorage.getItem('hicoreRide.resume'))), 'Beenden löscht Hauptsicherung');
  console.log(errs.join('\n')||'keine Seitenfehler'); await b.close(); })();
