// 0.572.0 Vollbild (Modul VB): Knopf im Menü, Handy-Knopf (aus geht vom Handy, an braucht das Tippen am Spielgerät), „Losfahren“, selbst verlassen, Neuladen, Browser ohne Vollbild. Spiel und echte Handy-Seite im selben Browser.
// node tvoll.js (rund 2 min, ohne Welt); START=1 startet zusätzlich die Sonneninsel mit echtem Klick auf „Losfahren“ (6 bis 12 min)
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs'); const FAKE=fs.readFileSync(__dirname+'/fake_supabase.js','utf8');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:900,height:520}}); await serve(ctx);
 await ctx.route('http://127.0.0.1:8765/handy/supabase.js', r=>r.fulfill({status:200, contentType:'application/javascript', body:FAKE}));
 const errs=[], res=[], ok=(n,c,x)=>{ res.push(c?1:0); console.log((c?'OK     ':'FEHLER ')+n+(x!==undefined?' · '+JSON.stringify(x):'')); };
 const auf=async(p)=>{ await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:300000}); };
 const g=await ctx.newPage(); g.on('pageerror',e=>errs.push('Spiel '+e.message)); await auf(g);
 const voll=p=>p.evaluate(()=>!!document.fullscreenElement), W=ms=>g.waitForTimeout(ms), frei=()=>g.waitForTimeout(5400);   /* Chrome merkt sich einen Klick 5 s lang */
 ok('Browser kann Vollbild, Seite startet ohne', await g.evaluate(()=>VB.ok()) && !await voll(g));
 await g.click('#bVoll'); await W(500); ok('Menü-Knopf schaltet ein', await voll(g)); await g.click('#bVoll'); await W(500); ok('Menü-Knopf schaltet aus', !await voll(g));
 // Handy
 const code=await g.evaluate(F=>{ eval(F); CMP.start(); return CMP.code; },FAKE); const h=await ctx.newPage(); await h.setViewportSize({width:393,height:800}); h.on('pageerror',e=>errs.push('Handy '+e.message));
 await h.goto('http://127.0.0.1:8765/handy/index.html?c='+code);
 const sende=async()=>{ await g.evaluate(()=>{ const f=()=>{ CMP.phone=1; CMP.sendT=0; CMP.frame(0.05,false); }; clearInterval(window.__iv); window.__iv=setInterval(f,200); }); }; await sende();
 await h.waitForFunction(()=>H.st&&H.st.vb===0,null,{timeout:20000}); const text=()=>h.evaluate(()=>[document.querySelector('#bV .bt').textContent,$('msg').textContent]); ok('Handy unten links: Vollbild', (await text())[0]==='Vollbild' && await h.evaluate(()=>document.querySelector('.tools .b').id==='bV' && !document.querySelector('#main [data-a=X]')), await text());
 await g.bringToFront(); await frei(); const druck=()=>h.evaluate(()=>document.querySelector('#bV').click());
 await druck(); await W(1200); ok('Handy an: Spiel zeigt den großen Hinweis, noch kein Vollbild', await g.evaluate(()=>!!$('vbTip')) && !await voll(g), await text()); if (process.env.OUT) await g.screenshot({path:process.env.OUT+'/tvoll_hinweis.png'});
 await g.mouse.click(450,120); await W(700); ok('Ein Klick irgendwo: Vollbild an, Hinweis weg', await voll(g) && !await g.evaluate(()=>!!$('vbTip'))); await W(400); ok('Handy zeigt „Vollbild aus“', (await text())[0]==='Vollbild aus');
 await frei(); await druck(); await W(900); ok('Handy aus: geht ohne Tippen am Spielgerät', !await voll(g), await text());
 await druck(); await W(600); await g.keyboard.press('k'); await W(700); ok('Beliebige Taste statt Klick', await voll(g)); await g.evaluate(()=>VB.aus()); await frei();
 await druck(); await W(600); await g.keyboard.press('Escape'); await W(300); ok('Esc schließt nur den Hinweis', !await voll(g) && !await g.evaluate(()=>!!$('vbTip')));
 ok('„Grafik neu“ hinter „Design“', await h.evaluate(()=>{ wahl(); const b=!!$('mGfx'); $('mGfx').click(); const q=$('qT').textContent; $('qN').click(); return b&&/Grafik neu/.test(q); }));
 // Browser ohne Vollbild
 await g.evaluate(()=>{ window.__ok=VB.ok; VB.ok=()=>false; }); await W(500); await druck(); await W(700); ok('Browser ohne Vollbild: ehrliche Meldung', /erlaubt Webseiten hier kein Vollbild/.test((await text())[1]) && !await g.evaluate(()=>!!$('vbTip')), await text()); await g.evaluate(()=>{ VB.ok=window.__ok; });
 // Losfahren, verlassen, Weiterfahren (start() ersetzt)
 await g.evaluate(()=>{ window.__st=start; window.__n=0; start=async()=>{ window.__n++; }; $('menu').style.display='flex'; }); const klick=id=>g.evaluate(i=>{ const r=$(i).getBoundingClientRect(); return [r.left+r.width/2,r.top+r.height/2]; },id).then(([x,y])=>g.mouse.click(x,y));
 await klick('bGo'); await W(600); ok('„Losfahren“ schaltet ein', await voll(g) && await g.evaluate(()=>window.__n)===1);
 await g.evaluate(()=>{ S.running=true; return document.exitFullscreen(); }); await W(400); await klick('bGo'); await W(600); ok('Selbst verlassen: „Weiterfahren“ schaltet nicht wieder ein', !await voll(g) && await g.evaluate(()=>VB.raus));
 await g.evaluate(()=>{ S.running=false; }); await klick('bGo'); await W(600); ok('Nächste Fahrt: wieder an', await voll(g)); await g.evaluate(()=>document.exitFullscreen()); await W(300);
 await g.evaluate(()=>{ $('vVoll').value='0'; $('vVoll').onchange(); }); await klick('bGo'); await W(600); ok('Schalter aus: „Losfahren“ bleibt im Fenster', !await voll(g)); await g.evaluate(()=>{ $('vVoll').value='1'; $('vVoll').onchange(); });
 // zweite Fahrt: Seite lädt sich neu und startet in der Simulation von allein
 await g.evaluate(()=>{ clearInterval(window.__iv); VB.merk(1); localStorage.setItem('hicoreRide.startGo',JSON.stringify({at:Date.now(),sim:true,w:'insel'})); }); await auf(g); ok('Nach dem Neuladen: Hinweis steht über dem Ladebild', await g.evaluate(()=>!!$('vbTip')&&+$('vbTip').style.zIndex>30)); await g.mouse.click(300,300); await W(700); ok('Antippen: Vollbild an', await voll(g));
 if (process.env.START){ const p=await ctx.newPage(); p.on('pageerror',e=>errs.push('Start '+e.message)); await g.close(); await auf(p); await p.evaluate(()=>{ selWorld='insel'; $('bots').value='0'; }); await p.click('#bGo'); await p.waitForTimeout(3000); ok('Echter Start: Vollbild an', await voll(p)); await p.waitForFunction(()=>S.running&&!window.LOADING,null,{timeout:1200000}); await p.waitForTimeout(4000); ok('Fahrt läuft im Vollbild', await voll(p), await p.evaluate(()=>[innerWidth,innerHeight,renderer.domElement.clientWidth,S.running])); if (process.env.OUT) await p.screenshot({path:process.env.OUT+'/tvoll_fahrt.jpg',quality:80,timeout:240000}); }
 console.log(errs.length?'Seitenfehler '+errs.join(' | '):'keine Seitenfehler'); console.log(res.filter(x=>!x).length+' Fehler von '+res.length); await b.close(); process.exit(0); })().catch(e=>{ console.error('ABBRUCH',e); process.exit(1); });
