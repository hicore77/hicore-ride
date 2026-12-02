// 0.60.3 Konten strikt trennen: Gerät mit Konto A (Name, Gewicht, FTP, Bestzeit, km, Fahrt) → Abmelden leert → neues Konto B erbt nichts → A wieder an = Daten zurück.
// Zweiter Fall: Sitzung wechselt ohne Abmelden (alte Version / abgelaufen) → beim Anmelden von B wird geleert. Supabase durch fake_auth.js ersetzt.
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs'); const FAKE=fs.readFileSync(__dirname+'/fake_auth.js','utf8'); const SRV=require('./fake_auth_srv')();
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const errs=[], res=[];
 const ok=(n,c,x)=>{ res.push((c?'OK   ':'FEHLER ')+n+(x!==undefined?' · '+JSON.stringify(x).slice(0,300):'')); };
 const ctx=await b.newContext({viewport:{width:1000,height:700}}); await serve(ctx); await ctx.addInitScript(FAKE); await ctx.exposeFunction('__srv', j=>JSON.stringify(SRV.handle(j)));
 const p=await ctx.newPage(); p.on('pageerror',e=>errs.push('PE '+e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>typeof ACC!=='undefined' && ACC.sb,null,{timeout:600000}); await p.waitForTimeout(500);
 const synced=()=>p.waitForFunction(()=>ACC.user && !ACC.syncing && /Abgeglichen/.test($('accStat').textContent),null,{timeout:20000}).catch(()=>{});
 const reg=async(m)=>{ await p.evaluate(m=>{ $('accStat').textContent=''; $('accMail').value=m; $('accPw').value='rad12345'; ACC.register? ACC.register(): $('accReg').click(); },m); await p.waitForFunction(m=>ACC.user&&ACC.user.email===m,m,{timeout:10000}).catch(()=>{}); await synced(); };
 const login=async(m)=>{ await p.evaluate(m=>{ $('accStat').textContent=''; $('accMail').value=m; $('accPw').value='rad12345'; ACC.pwLogin(); },m); await p.waitForFunction(m=>ACC.user&&ACC.user.email===m,m,{timeout:10000}).catch(()=>{}); await synced(); };
 const loc=()=>p.evaluate(()=>({diff:$('diff').value, mass:$('mass').value, name:store.get('mpName',''), ftp:store.get('ftp',0), jersey:$('jersey').value, best:Object.keys(store.get('seg_zittau',{})).length, km:totalKm, q:ACC.Q().length, own:localStorage.getItem('hicoreRide.accOwner')}));
 const def=await p.evaluate(()=>({diff:$('diff').value, mass:$('mass').defaultValue, jersey:$('jersey').value}));
 // Konto A mit Daten
 await reg('heiko@example.org');
 await p.evaluate(()=>{ $('mass').value=75; $('mass').dispatchEvent(new Event('change')); store.set('mpName','Hicore'); store.set('ftp',280); $('diff').value=$('diff').options[$('diff').options.length-1].value; $('diff').dispatchEvent(new Event('change')); store.set('seg_zittau',{testberg:{t:301.5,at:Date.now()}}); totalKm=123; store.set('totalKm',123); ACC.sync(true); });
 await p.waitForTimeout(500); await synced(); await p.evaluate(()=>ACC.pushProf()); await p.evaluate(()=>ACC.syncBests());
 const uA=await p.evaluate(()=>ACC.user.id); const PA=SRV.db.profiles.find(r=>r.id===uA)||{};
 ok('A im Konto gespeichert', PA.mass===75 && PA.name==='Hicore' && PA.ftp===280, {mass:PA.mass,name:PA.name,ftp:PA.ftp});
 ok('Besitzer = A', (await loc()).own===uA);
 // Fahrt von A in der Warteschlange (offline), dann abmelden
 await p.evaluate(()=>{ const q=ACC.Q(); q.push({u:ACC.user.id, row:{id:ACC.uuid(), km:1}, fit:''}); ACC.setQ(q); });
 await p.evaluate(()=>ACC.logout()); await p.waitForTimeout(300);
 let L=await loc(); ok('Abmelden leert persönliche Daten', L.mass===def.mass && L.name==='' && !L.ftp && L.best===0 && L.km===0 && !L.own, L);
 ok('Fahrt von A bleibt in der Warteschlange (gehört A)', L.q===1, L);
 // neues Konto B erbt nichts
 await reg('freund@example.org'); const uB=await p.evaluate(()=>ACC.user.id); const PB=SRV.db.profiles.find(r=>r.id===uB)||{};
 L=await loc(); ok('B lokal leer (auch Trainer-Schwierigkeit)', L.diff===def.diff && L.mass===def.mass && L.name==='' && L.best===0 && L.km===0 && L.own===uB, L);
 ok('B im Konto ohne Daten von A', PB.name==null && PB.mass!==75 && !PB.ftp && !SRV.db.segment_bests.some(r=>r.user_id===uB) && !SRV.db.rides.some(r=>r.user_id===uB), {name:PB.name,mass:PB.mass,ftp:PB.ftp});
 ok('Fahrt von A nicht bei B hochgeladen, weiter in Warteschlange', L.q===1 && !SRV.db.rides.length, L);
 // Wechsel ohne Abmelden (Sitzung direkt beendet) → A meldet sich an
 await p.evaluate(()=>{ store.set('mpName','Freund'); }); await p.evaluate(()=>ACC.sb.auth.signOut({scope:'local'})); await p.waitForTimeout(300);
 await login('heiko@example.org');
 L=await loc(); ok('A wieder an: eigene Daten zurück (auch Trainer)', L.diff!==def.diff && L.mass==='75' && L.name==='Hicore' && L.ftp===280 && L.best===1 && L.km===123 && L.own===uA, L);
 ok('Name von B nicht zu A gewandert', (SRV.db.profiles.find(r=>r.id===uA)||{}).name==='Hicore');
 ok('Fahrt von A jetzt hochgeladen', SRV.db.rides.length===1 && SRV.db.rides[0].user_id===uA && L.q===0, {rides:SRV.db.rides.map(r=>r.user_id), q:L.q});
 // Alt-Gerät: Daten ohne Besitzer werden vom ersten Konto übernommen (wie bisher)
 await p.evaluate(()=>ACC.logout()); await p.evaluate(()=>{ localStorage.removeItem('hicoreRide.accOwner'); store.set('mpName','Lokal'); });
 await login('freund@example.org'); ok('Ohne Besitzer: erstes Konto übernimmt lokale Daten', (await loc()).name==='Lokal' && (await loc()).own===uB);
 console.log(res.join('\n')); console.log('Seitenfehler:', errs.length?errs.join('\n'):'none'); await b.close(); })().catch(e=>{ console.error(e); process.exit(1); });
