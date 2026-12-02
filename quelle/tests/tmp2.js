// 0.63.0: zwei Spielseiten im selben Browser, Supabase durch fake_supabase.js ersetzt. Prüft echten Sende-/Empfangsweg: Strecke (rs/'r'), Spur, Laufzeit, Trikot, Sichtbarkeit.
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs'); const FAKE=fs.readFileSync(__dirname+'/fake_supabase.js','utf8');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:400,height:240}}); await serve(ctx);
 await ctx.addInitScript(()=>{ window.OLD_MPANY=1; }); const errs=[]; const P=[];
 for (const nm of ['Anna','Bert']){ const p=await ctx.newPage(); p.on('pageerror',e=>errs.push(nm+' PE '+e.message)); await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
   await p.evaluate(([F,nm])=>{ eval(F); selWorld='zittau'; $('bots').value='0'; $('jersey').value=nm==='Anna'?'eyb':'petz'; $('bSim').click(); },[FAKE,nm]); P.push(p); }
 for (const p of P) await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 console.log('beide gestartet');
 for (const [i,p] of P.entries()) await p.evaluate(([i])=>{ TRAFFIC.nextT=1e9; window.toast=()=>{}; $('simW').value=i?120:0; $('mpName').value=i?'Bert':'Anna'; $('mpRoom').value='TEST1'; MP.join(); },[i]);
 await P[0].waitForTimeout(60000);
 for (const [i,p] of P.entries()){ const r=await p.evaluate(()=>{ const q=[...MP.peers.values()][0]; if (!q) return {peer:false, tx:MP.nTx, rx:MP.nRx}; return {peer:true, tx:MP.nTx, rx:MP.nRx, sichtbar:!!(q.r&&q.r.g.visible), strecke:!!q.R&&!q.rsWant, rs:q.rs, lat:q.lat, ln:q.ln, laneAnzeige:+(q.lane||0).toFixed(2), trikot:q.j, glb:!!(q.r&&q.r.glb), jer:q.r&&q.r.jer, d:q.d&&+q.d.toFixed(1), meinD:+S.dist.toFixed(1), meineSpur:+MP.myLane().toFixed(2)}; }); console.log(i?'Bert':'Anna', JSON.stringify(r)); }
 console.log('Fehler:', errs.length?errs.join('\n'):'none'); await b.close(); })();
