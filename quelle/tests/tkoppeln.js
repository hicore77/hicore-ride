// 0.578.0 Handy-Code gehört zum Konto: drei Spielgeräte und eine Handy-Seite in getrennten Browser-Kontexten (eigener Speicher), Konto über fake_auth, Kanal über Node verteilt. node tkoppeln.js (rund 1,5 min, ohne Welt)
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs'); const AUTH=fs.readFileSync(__dirname+'/fake_auth.js','utf8'), SRV=require('./fake_auth_srv')();
/* Realtime-Ersatz über mehrere Kontexte: Seiten melden sich im Node-Teil an, der verteilt Broadcast und Presence */
const RT=`window.supabase={ createClient(){ return { channel(name,cfg){ const key=cfg.config.presence.key, L=[], id=Math.random().toString(36).slice(2); let P={}; const fire=(t,ev,a)=>L.filter(l=>l.t===t&&l.ev===ev).forEach(l=>l.cb(a));
  (window.__rtC=window.__rtC||new Map()).set(id,m=>{ if (m.t==='b') fire('broadcast',m.ev,{payload:m.pl}); else { P=m.P; fire('presence','sync'); } });
  const ch={ on(t,f,cb){ L.push({t,ev:f.event,cb}); return ch; }, subscribe(cb){ window.__rt(JSON.stringify({op:'auf',id,name,key})).then(()=>cb('SUBSCRIBED')); return ch; }, track(v){ return window.__rt(JSON.stringify({op:'da',id,v})); }, presenceState(){ return P; },
    send(m){ return window.__rt(JSON.stringify({op:'b',id,ev:m.event,pl:m.payload})).then(()=>'ok'); }, _zu(){ window.__rtC.delete(id); window.__rt(JSON.stringify({op:'zu',id})); } }; return ch; }, removeChannel(ch){ ch._zu(); } }; } };`;
const K=new Map(); const an=(k,m)=>k.page.evaluate(([i,m])=>{ const f=window.__rtC&&window.__rtC.get(i); if (f) f(m); },[k.id,m]).catch(()=>{});
const da=n=>{ const g=[...K.values()].filter(k=>k.name===n), P={}; g.forEach(k=>{ if (k.v) P[k.key]=[k.v]; }); g.forEach(k=>an(k,{t:'p',P})); };
const rt=page=>j=>{ const o=JSON.parse(j); if (o.op==='auf'){ K.set(o.id,{id:o.id,name:o.name,key:o.key,page}); return; } const k=K.get(o.id); if (!k) return; if (o.op==='da'){ k.v=o.v; da(k.name); } else if (o.op==='zu'){ K.delete(o.id); da(k.name); } else for (const q of K.values()) if (q!==k && q.name===k.name) an(q,{t:'b',ev:o.ev,pl:o.pl}); };
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const errs=[], res=[], ok=(n,c,x)=>{ res.push(c?1:0); console.log((c?'OK     ':'FEHLER ')+n+(x!==undefined?' · '+JSON.stringify(x):'')); };
 const ctxs=[]; const geraet=async(n,vor)=>{ const c=await b.newContext({viewport:{width:1000,height:700}}); ctxs.push(c); await serve(c); await c.addInitScript(AUTH); await c.addInitScript(RT+`{ const f=window.supabase; Object.defineProperty(window,'supabase',{get:()=>f,set(){}}); }`); await c.exposeFunction('__srv',j=>JSON.stringify(SRV.handle(j))); const p=await c.newPage(); p.on('pageerror',e=>errs.push(n+' '+e.message)); await p.exposeFunction('__rt',rt(p));
   if (vor) await p.addInitScript(v=>{ if (!localStorage.getItem('__v')){ localStorage.setItem('__v','1'); for (const k in v) localStorage.setItem('hicoreRide.'+k,JSON.stringify(v[k])); } },vor); await laden(p); return p; };
 const laden=async p=>{ await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>typeof ACC!=='undefined'&&ACC.sb,null,{timeout:300000}); await p.evaluate(()=>{ clearInterval(window.__iv); window.__iv=setInterval(()=>{ try{ CMP.frame(0.2,false); }catch(e){} },200); }); };   /* die Seite zeichnet im Menü kaum Bilder, darum Takt von Hand */
 const fertig=p=>p.waitForFunction(()=>ACC.user&&!ACC.syncing&&/Abgeglichen|Gespeichert/.test($('accStat').textContent),null,{timeout:20000}).catch(()=>{});
 const an1=async(p,m,neu)=>{ await p.evaluate(([m,neu])=>{ $('accStat').textContent=''; $('accMail').value=m; $('accPw').value='rad12345'; if (neu) ACC.register(); else ACC.pwLogin(); },[m,neu]); await p.waitForFunction(m=>ACC.user&&ACC.user.email===m,m,{timeout:10000}); await fertig(p); await p.waitForTimeout(700); };
 const st=p=>p.evaluate(()=>({code:store.get('cmpCode',''), an:CMP.on, ph:CMP.phone, knopf:$('cmpOpen').textContent, kt:$('cmpKt').textContent.slice(0,24), fenster:$('cmpModal').style.display==='flex'}));
 const konto=m=>{ const u=SRV.users[m], r=u&&SRV.db.profiles.find(x=>x.id===u.id); return r&&r.settings&&r.settings.cmp; }; const W=ms=>new Promise(r=>setTimeout(r,ms));
 const A='a@example.org', B='b@example.org';
 const [mac,pad,neu]=await Promise.all([geraet('Mac'),geraet('iPad',{cmpCode:'ZZZZZZ',cmpOn:1}),geraet('Neu')]);
 await an1(mac,A,true); let s=await st(mac); ok('Neues Konto ohne Handy: nichts läuft, Knopf „Handy koppeln“', !s.an && !s.code && s.knopf==='Handy koppeln' && !konto(A), s);
 await mac.evaluate(()=>$('cmpOpen').click()); await W(900); s=await st(mac); const C=s.code; ok('Koppeln: Fenster mit Code, Code liegt im Konto', s.fenster && s.an && (konto(A)||{}).c===C && /^✓ In deinem Konto/.test(s.kt), [s,konto(A)]); if (process.env.OUT) await mac.screenshot({path:process.env.OUT+'/tkoppeln_fenster.png'}); await mac.evaluate(()=>{ $('cmpModal').style.display='none'; });
 // Handy
 const hc=await b.newContext({viewport:{width:393,height:800}}); await serve(hc); await hc.route('http://127.0.0.1:8765/handy/supabase.js',r=>r.fulfill({status:200,contentType:'application/javascript',body:RT})); const h=await hc.newPage(); h.on('pageerror',e=>errs.push('Handy '+e.message)); await h.exposeFunction('__rt',rt(h));
 const hs=()=>h.evaluate(()=>({t:($('stT')||{}).textContent, code:H.code, src:H.src, msg:$('msg').textContent}));
 // Handy hängt am alten Code des iPads, dann meldet sich das iPad an
 await h.goto('http://127.0.0.1:8765/handy/index.html?c=ZZZZZZ'); await pad.evaluate(()=>CMP.start()); await W(1200); ok('Vorher: iPad hat eigenen Code, Handy hängt daran', (await st(pad)).ph===1 && (await st(mac)).ph===0, await hs());
 await an1(pad,A); await W(1500); s=await st(pad); ok('iPad angemeldet: nimmt den Code des Kontos', s.code===C && s.an && (konto(A)||{}).c===C, s); let q=await hs(); ok('Verbundenes Handy zieht mit um', q.code===C && s.ph===1 && (await st(mac)).ph===1, q);
 // zwei Spiele zugleich
 const id=p=>p.evaluate(()=>CMP.id); const ma=await id(mac), pa=await id(pad); const lauf=(p,v)=>p.evaluate(v=>{ S.running=!!v; S.paused=v===1; CMP.sendT=0; },v);
 const ruf=p=>p.evaluate(()=>{ window.__c=0; camNext=()=>{ window.__c++; return ''; }; }); await ruf(mac); await ruf(pad); await lauf(pad,2); await W(900); q=await hs(); ok('Beide offen: Handy zeigt das Gerät, auf dem gefahren wird', q.src===pa, [q.src,pa]);
 await h.evaluate(()=>document.querySelector('#main button.C').click()); await W(700); ok('Nur dieses Gerät reagiert auf die Knöpfe', await pad.evaluate(()=>window.__c)===1 && await mac.evaluate(()=>window.__c)===0);
 await lauf(pad,1); await lauf(mac,2); await W(1800); /* 0.595.0: 1 Nachricht je s, kommt die erste vor der Pause des iPads an, gilt erst die zweite */ ok('iPad in Pause, Mac fährt: Handy wechselt', (await hs()).src===ma); await lauf(pad,0); await lauf(mac,0); await W(700);
 // neues Gerät
 await an1(neu,A); await W(900); s=await st(neu); ok('Drittes Gerät: anmelden genügt, verbunden ohne Tippen', s.code===C && s.an && s.ph===1 && !s.fenster && s.knopf==='Code zeigen', s);
 await neu.evaluate(()=>CMP.stop()); await laden(neu); await fertig(neu); await W(2300); s=await st(neu); ok('„Trennen“ gilt weiter nach dem Neuladen, Knopf „Verbinden“', !s.an && s.code===C && s.knopf==='Verbinden', s); await neu.evaluate(()=>$('cmpOpen').click()); await W(700); s=await st(neu); ok('Ein Tippen auf „Verbinden“ genügt, kein Fenster', s.an && s.ph===1 && !s.fenster, s);
 // Handy neu öffnen ohne Code in der Adresse
 await h.goto('http://127.0.0.1:8765/handy/index.html'); await W(1500); q=await hs(); ok('Handy-App neu geöffnet: verbindet sich von selbst', q.code===C && q.t==='Verbunden', q);
 // neuer Code
 await mac.evaluate(()=>{ CMP.show(); $('cmpNew').click(); }); await W(300); ok('„Neuer Code“ fragt erst nach', (await st(mac)).code===C, await mac.evaluate(()=>$('cmpNew').textContent)); await mac.evaluate(()=>$('cmpNew').click()); await W(900); s=await st(mac); const D=s.code; ok('Zweites Tippen: neuer Code, auch im Konto', D!==C && (konto(A)||{}).c===D, [C,D,konto(A)]);
 await pad.evaluate(()=>ACC.pushProf()); await W(900); s=await st(pad); ok('iPad speichert etwas: übernimmt den neuen Code statt den alten zurückzuschreiben', s.code===D && (konto(A)||{}).c===D && s.an, [s.code,konto(A)]);
 await h.evaluate(c=>connect(c),D); await W(1200); ok('Handy mit neuem Code verbunden', (await st(mac)).ph===1);
 // alte Spielversion schreibt das Profil ohne Code
 const u=SRV.users[A].id, r=SRV.db.profiles.find(x=>x.id===u); r.settings=Object.assign({},r.settings); delete r.settings.cmp; await mac.evaluate(()=>ACC.sync(true)); await W(900); ok('Alte Spielversion hat den Code aus dem Konto geworfen: kommt beim Abgleich zurück', (konto(A)||{}).c===D);
 // Konten getrennt
 await mac.evaluate(()=>ACC.logout()); await W(500); s=await st(mac); ok('Abmelden: Code weg, getrennt', !s.code && !s.an, s); await an1(mac,B,true); s=await st(mac); ok('Anderes Konto erbt den Code nicht', !s.code && !s.an && !konto(B), s);
 await mac.evaluate(()=>ACC.logout()); await W(300); await an1(mac,A); await W(900); s=await st(mac); ok('Wieder im ersten Konto: Code zurück und verbunden', s.code===D && s.an && s.ph===1, s);
 console.log(errs.length?'Seitenfehler '+errs.join(' | '):'keine Seitenfehler'); console.log(res.filter(x=>!x).length+' Fehler von '+res.length); await b.close(); process.exit(0); })().catch(e=>{ console.error('ABBRUCH',e); process.exit(1); });
