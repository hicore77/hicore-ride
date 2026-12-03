// 0.64.1: Zeichenfehler-Notiz prüfen. Lässt das Zeichnen 5 Bilder lang mit einer echten Endlosrekursion scheitern und prüft, dass der gekürzte Stapel samt Lage
// in hicoreRide.gfxErr steht, im Leistungstest-Text (diagInfo) erscheint und die Fahrt ohne Grafik-Neustart weiterläuft. Dazu das Safari-Stapelformat (Name@Adresse:Zeile:Spalte).
// Aufruf: node tgfxerr.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await serve(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300)));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='insel'; $('bots').value='0'; BIKE='road'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 await p.evaluate(()=>{ $('simW').value=180; const o=renderer.render.bind(renderer); let n=0; const rek=x=>rek2(x)+1, rek2=x=>rek(x)+1; window.__n=()=>n; renderer.render=function(){ if (n<5){ n++; return rek(1); } return o.apply(this,arguments); }; });
 await p.waitForFunction(()=>__n()>=5 && GFXR.rerr===0,null,{timeout:600000}); await p.waitForTimeout(3000);
 const r=await p.evaluate(()=>{ const o=JSON.parse(localStorage.getItem('hicoreRide.gfxErr')||'null');
   const saf=gfxStackTxt({stack:'a@https://x.y/hicore-ride/webgpu-spiel/index.html:428:1200\nb@https://x.y/hicore-ride/webgpu-spiel/index.html:428:1300\n'.repeat(40)+'frame@https://x.y/hicore-ride/webgpu-spiel/index.html:16000:5\n[native code]'});
   return {o, info:diagInfo(), saf, neu:GFXR.n, rerr:GFXR.rerr, lost:localStorage.getItem('hicoreRide.gpuLost'), d:Math.round(S.dist)}; });
 console.log(JSON.stringify(r.o)); console.log(r.info); console.log('Safari-Format:', JSON.stringify(r.saf));
 const ok=[['Notiz da', !!r.o], ['Meldung Stapelüberlauf', r.o && /call stack/i.test(r.o.msg)], ['Schleife erkannt (2)', r.o && r.o.per===2], ['Lage Welt', r.o && r.o.ctx.w==='insel'], ['im Leistungstest', /Zeichenfehler/.test(r.info) && /Schleife aus 2/.test(r.info)],
   ['kein Neustart', r.neu===0 && !r.lost], ['zeichnet wieder', r.rerr===0], ['Safari: Schleife 2', r.saf.per===2 && r.saf.top[0]==='a@428:1200' && /frame@16000:5/.test(r.saf.end.join(' '))]];
 ok.forEach(([n,v])=>console.log((v?'ok   ':'FEHL ')+n)); console.log(ok.every(x=>x[1])?'ALLES OK':'FEHLER'); console.log(errs.length?errs.slice(0,10).join('\n'):'Fehler: none'); await b.close(); })();
