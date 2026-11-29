// Zufahrten-Prüfung: lädt Zittau mit Rad BK (Standard mtb), führt EV (JS) aus und gibt das Ergebnis aus. Kein Bild.
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ if (m.type()==='error') errs.push(m.text().slice(0,300)); if (/wegenetz/.test(m.text())) errs.push(m.text().slice(0,300)); });
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 const bk=process.env.BK||'mtb'; if (process.env.SP) await p.evaluate(sp=>{ START_PICK=JSON.parse(sp); },process.env.SP);
 await p.evaluate(bk=>{ selWorld='zittau'; $('bots').value='0'; BIKE=bk; $('bSim').click(); },bk); await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 for (const f of (process.env.EVF||'').split(',').filter(Boolean)){ const js=require('fs').readFileSync(f,'utf8'); try{ console.log('EV', f, JSON.stringify(await p.evaluate(js))); }catch(e){ console.log('EV Fehler', String(e).slice(0,500)); } }
 console.log(errs.length?errs.slice(0,30).join('\n'):'Fehler: none'); await b.close(); })();
