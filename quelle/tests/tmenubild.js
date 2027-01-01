// Menü-Bilder fürs Layout (iPad quer, Chrome ≈1180×760): Welten, Runden, Deine Fahrt, Fahrer & Rad, Geräte, Einstellungen (0.582.0; alle Unterseiten ohne Konto: tmenu.js); Zustand „Konto wartet“ nachgestellt. dazu Einstellungen › Grafik (_grafik, HG=Bildhöhe). WAIT=adm Admin. OUT=Ordner, PFX=Präfix, W/H Größe
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs'); const FAKE=fs.readFileSync(__dirname+'/fake_auth.js','utf8'); const SRV=require('./fake_auth_srv')();
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const OUT=process.env.OUT||'.', P=process.env.PFX||'m', W=+process.env.W||1180, H=+process.env.H||760;
 const ctx=await b.newContext({viewport:{width:W,height:H}, deviceScaleFactor:+process.env.DSF||1}); await serve(ctx); await ctx.addInitScript(FAKE); await ctx.addInitScript(()=>{ window.GATE_TEST=1; }); await ctx.exposeFunction('__srv', j=>JSON.stringify(SRV.handle(j)));
 const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>typeof ACC!=='undefined' && ACC.sb,null,{timeout:600000}); await p.waitForTimeout(800);
 if (process.env.WAIT==='adm'){ await p.evaluate(()=>{ ACC.user={id:'u-adm',email:'a@example.org'}; WA.admin=true; GATE.st='admin'; store.set('mpName','Heiko'); ADMUI.apply(); ACC.ui(); GATE.ui(); try{ MP.ui&&MP.ui(); }catch(e){} selWorld='zittau'; try{ renderWorlds(); }catch(e){} try{ $('mpBox').style.display=''; }catch(e){} }); }
 else if (process.env.WAIT!=='0'){ await p.evaluate(()=>{ ACC.user={id:'u-test',email:'test@example.org'}; GATE.st='wartet'; store.set('mpName','Test'); ACC.ui(); GATE.ui(); try{ MP.ui&&MP.ui(); }catch(e){} }); }
 await p.waitForTimeout(300);
 await p.screenshot({path:`${OUT}/${P}_welt.png`}); for (const [s,n] of [['wpRunde','runden'],['wpFahrt','fahrt']]){ await p.evaluate(s=>MEN.seite(s),s); await p.waitForTimeout(300); await p.screenshot({path:`${OUT}/${P}_${n}.png`}); }
 for (const [t,n] of [['tRad','rad'],['tDev','geraete'],['tSet','einst']]){ await p.click(`.tab[data-t=${t}]`); await p.waitForTimeout(250); await p.screenshot({path:`${OUT}/${P}_${n}.png`}); }
 await p.click('#snav button[data-s=sGfx]'); await p.waitForTimeout(250); await p.setViewportSize({width:W,height:+process.env.HG||H}); await p.waitForTimeout(200); await p.screenshot({path:`${OUT}/${P}_grafik.png`}); await p.setViewportSize({width:W,height:H});
 const info=await p.evaluate(()=>{ const c=document.querySelector('#menu .card'); return {cardH:c.scrollHeight, vh:innerHeight}; }); console.log(JSON.stringify(info), errs.length?errs:'');
 await b.close(); })().catch(e=>{ console.error(e); process.exit(1); });
