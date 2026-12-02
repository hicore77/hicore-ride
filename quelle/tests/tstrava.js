// 0.57.0 Strava: Edge Function (supabase/functions/strava/index.ts) läuft hier in Node, Supabase-REST/Speicher und Strava sind nachgebaut.
// Teil 1: Funktion allein (Rechte, Token-Erneuerung, Fehler). Teil 2: Spiel im Browser (Verbinden über Strava-Login und handy/strava.html, Rücksprung, Upload nach der Fahrt).
// Aufruf: node tstrava.js   (TEIL=1 nur Funktion; OUT=Ordner für Bilder)
const fs=require('fs'), path=require('path');
const SRV=require('./fake_auth_srv')(); SRV.db.strava_links=[]; SRV.db.strava_states=[];
const ENV={SUPABASE_URL:'https://snpmmskruuzqrvvsdztz.supabase.co', SUPABASE_SERVICE_ROLE_KEY:'svc-key', STRAVA_CLIENT_ID:'12345', STRAVA_CLIENT_SECRET:'geheim-xyz'};
globalThis.Deno={env:{get:k=>ENV[k]}};
const res=[]; const ok=(n,c,x)=>{ res.push((c?'OK   ':'FEHLER ')+n+(x!==undefined?' · '+JSON.stringify(x).slice(0,300):'')); };
// ---- nachgebautes Strava ----
const ST={codes:{'gut':{athlete:{id:777,firstname:'Heiko',lastname:'K'}}}, tokens:{}, uploads:{}, nUp:0, refreshes:0, polls:0, seen:[], dupNext:false, revoked:false};
function stravaFetch(u,o){ const url=new URL(u), b=o&&o.body;
  ST.seen.push((o&&o.method||'GET')+' '+url.pathname);
  if (url.pathname==='/oauth/token'){ const p=new URLSearchParams(b); if (p.get('client_secret')!=='geheim-xyz') return J({message:'Bad Request'},400);
    if (p.get('grant_type')==='authorization_code'){ const c=ST.codes[p.get('code')]; if (!c) return J({message:'Bad Request',errors:[{code:'invalid'}]},400); return J(tok(c.athlete)); }
    if (p.get('grant_type')==='refresh_token'){ ST.refreshes++; if (ST.revoked || !ST.tokens['r:'+p.get('refresh_token')]) return J({message:'Bad Request'},400); return J(tok(null)); } }
  if (url.pathname==='/oauth/deauthorize'){ ST.deauth=new URLSearchParams(b).get('access_token'); return J({}); }
  const auth=(o.headers&&o.headers.Authorization)||''; const t=auth.replace('Bearer ',''); const T=ST.tokens['a:'+t];
  if (!T || T.exp<Date.now()/1000) return J({message:'Authorization Error'},401);
  if (url.pathname==='/api/v3/uploads' && o.method==='POST'){ return (async()=>{ const f=b.get('file'); const buf=Buffer.from(await f.arrayBuffer()); ST.nUp++; const id=9000+ST.nUp;
      ST.lastUp={size:buf.length, fit:buf.slice(8,12).toString(), name:b.get('name'), type:b.get('data_type'), trainer:b.get('trainer'), ext:b.get('external_id'), desc:b.get('description')};
      ST.uploads[id]={n:0, dup:ST.dupNext}; ST.dupNext=false; return J({id, id_str:String(id), external_id:b.get('external_id'), error:null, status:'Your activity is still being processed.', activity_id:null},201); })(); }
  const m=/^\/api\/v3\/uploads\/(\d+)$/.exec(url.pathname); if (m){ ST.polls++; const U=ST.uploads[m[1]]; U.n++;
    if (U.dup) return J({id:+m[1], error:"hicore.fit duplicate of <a href='/activities/5551'>Morgenrunde</a>", status:'There was an error processing your activity.', activity_id:null});
    return J(U.n>=2?{id:+m[1], error:null, status:'Your activity is ready.', activity_id:4440+ +m[1]}:{id:+m[1], error:null, status:'Your activity is still being processed.', activity_id:null}); }
  return J({message:'not found'},404); }
let tn=0; function tok(ath){ tn++; const a='acc'+tn, r='ref'+tn; ST.tokens['a:'+a]={exp:Math.floor(Date.now()/1000)+(ST.shortNext?60:21600)}; ST.tokens['r:'+r]=1; ST.shortNext=false; return Object.assign({token_type:'Bearer', access_token:a, refresh_token:r, expires_at:ST.tokens['a:'+a].exp, expires_in:21600}, ath?{athlete:ath}:{}); }
function J(o,st){ return Promise.resolve(new Response(JSON.stringify(o),{status:st||200, headers:{'Content-Type':'application/json'}})); }
// ---- nachgebautes Supabase (Service-Schlüssel = alles; Nutzer-Token tok:<id>) ----
function sbFetch(u,o){ const url=new URL(u), h=o&&o.headers||{}; const svc=(h.apikey==='svc-key' && h.Authorization==='Bearer svc-key');
  if (url.pathname==='/auth/v1/user'){ const id=String(h.Authorization||'').replace('Bearer tok:',''); const usr=Object.values(SRV.users).find(x=>x.id===id); return usr?J(usr):J({msg:'invalid JWT'},401); }
  if (!svc) return J({message:'no'},401);
  if (url.pathname.startsWith('/storage/v1/object/fit/')){ const d=SRV.files['fit:'+decodeURIComponent(url.pathname.slice(23))]; if (!d) return J({error:'not found'},400); return Promise.resolve(new Response(Buffer.from(d,'base64'),{status:200})); }
  const t=url.pathname.replace('/rest/v1/',''), T=SRV.db[t]; if (!T) return J({message:'relation "public.'+t+'" does not exist'},404);
  const flt=[]; let oc=null; url.searchParams.forEach((v,k)=>{ if (k==='select'||k==='limit') return; if (k==='on_conflict'){ oc=v; return; } const [op,...rest]=v.split('.'); flt.push([k,op,rest.join('.')]); });
  const match=x=>flt.every(([k,op,v])=>op==='eq'?String(x[k])===v:op==='lt'?String(x[k])<v:true);
  const m=o&&o.method||'GET';
  if (m==='GET') return J(T.filter(match));
  if (m==='POST'){ const row=JSON.parse(o.body); if (t==='strava_states' && !row.created_at) row.created_at=new Date().toISOString(); if (oc){ const i=T.findIndex(x=>x[oc]===row[oc]); if (i>=0){ T[i]=Object.assign({},T[i],row); return J(null,201); } } T.push(row); return Promise.resolve(new Response('',{status:201})); }
  if (m==='PATCH'){ const p=JSON.parse(o.body); T.forEach(x=>{ if (match(x)) Object.assign(x,p); }); return Promise.resolve(new Response(null,{status:204})); }
  if (m==='DELETE'){ SRV.db[t]=T.filter(x=>!match(x)); return Promise.resolve(new Response(null,{status:204})); }
}
const realFetch=globalThis.fetch;
globalThis.fetch=(u,o)=>{ u=String(u); if (u.startsWith('https://www.strava.com/')) return stravaFetch(u,o||{}); if (u.startsWith(ENV.SUPABASE_URL)) return sbFetch(u,o||{}); return realFetch(u,o); };
const call=async(body,tk)=>{ const r=await FN.serve(new Request(ENV.SUPABASE_URL+'/functions/v1/strava',{method:'POST', headers:Object.assign({'content-type':'application/json'}, tk?{authorization:'Bearer '+tk}:{}), body:JSON.stringify(body)})); return {s:r.status, j:await r.json()}; };
let FN;
(async()=>{
 FN=await import(path.join(__dirname,'..','..','supabase','functions','strava','index.ts'));
 // ---- Teil 1: Funktion allein ----
 const u1={id:'u-a-1', email:'heiko@example.org'}, u2={id:'u-b-2', email:'freund@example.org'}; SRV.users[u1.email]=u1; SRV.users[u2.email]=u2;
 let r=await call({a:'ping'}); ok('ping: alles eingerichtet', r.j.ok===true, r.j);
 r=await call({a:'status'}); ok('ohne Anmeldung abgelehnt', r.s===401, r);
 r=await call({a:'status'},'sb_publishable_x'); ok('Publishable-Key ist keine Anmeldung', r.s===401);
 r=await call({a:'status'},'tok:u-a-1'); ok('status: nicht verbunden', r.s===200 && r.j.linked===false, r.j);
 r=await call({a:'start', cb:'https://evil.example/x', ret:''},'tok:u-a-1'); ok('fremde Rücksprung-Adresse abgelehnt', r.s===400, r.j);
 r=await call({a:'start', cb:'https://hicore77.github.io/hicore-ride/webgpu-spiel/handy/strava.html', ret:'https://hicore77.github.io/hicore-ride/webgpu-spiel/'},'tok:u-a-1');
 const au=new URL(r.j.url||'http://x/'); const state=au.searchParams.get('state');
 ok('start: Strava-Adresse mit Client-ID, Scope activity:write, state', au.host==='www.strava.com' && au.searchParams.get('client_id')==='12345' && au.searchParams.get('scope')==='activity:write' && state && state.length>=24 && !r.j.url.includes('geheim'), r.j.url);
 r=await call({a:'finish', state, code:'gut', scope:'read'}); ok('ohne Haken „Aktivitäten hochladen“ abgelehnt', r.s===400 && r.j.code==='scope', r.j);
 r=await call({a:'finish', state, code:'gut', scope:'read,activity:write'}); ok('state nur einmal gültig', r.s===400 && r.j.code==='state', r.j);
 r=await call({a:'start', cb:'https://hicore77.github.io/hicore-ride/webgpu-spiel/handy/strava.html', ret:'https://hicore77.github.io/hicore-ride/webgpu-spiel/'},'tok:u-a-1'); const st2=new URL(r.j.url).searchParams.get('state');
 r=await call({a:'finish', state:st2, code:'gut', scope:'read,activity:write'}); ok('finish ohne Anmeldung verbindet über state', r.s===200 && r.j.ok && r.j.name==='Heiko K' && /webgpu-spiel/.test(r.j.ret), r.j);
 ok('Tokens nur in strava_links, nicht in der Antwort', SRV.db.strava_links.length===1 && SRV.db.strava_links[0].user_id==='u-a-1' && !JSON.stringify(r.j).includes('acc'), SRV.db.strava_links.map(x=>x.user_id));
 r=await call({a:'status'},'tok:u-a-1'); ok('status: verbunden mit Name', r.j.linked===true && r.j.name==='Heiko K' && !('access_token' in r.j), r.j);
 r=await call({a:'status'},'tok:u-b-2'); ok('anderes Konto sieht keine Verbindung', r.j.linked===false, r.j);
 // Fahrt + FIT im "Konto"
 const fit=Buffer.concat([Buffer.from([14,16,0,0,0,0,0,0]),Buffer.from('.FIT'),Buffer.alloc(3000,7)]);
 const rid='11111111-2222-4333-8444-555555555555'; SRV.db.rides.push({id:rid, user_id:'u-a-1', world:'zittau', world_name:'Zittauer Gebirge', km:23.4, elev_m:310, fit_path:'u-a-1/'+rid+'.fit'}); SRV.files['fit:u-a-1/'+rid+'.fit']=fit.toString('base64');
 r=await call({a:'upload', ride:rid},'tok:u-b-2'); ok('fremde Fahrt nicht hochladbar', r.s===404, r.j);
 r=await call({a:'upload', ride:rid},'tok:u-a-1');
 ok('Upload: Strava bekommt die FIT-Datei, Name, Trainer', ST.lastUp && ST.lastUp.size===fit.length && ST.lastUp.fit==='.FIT' && ST.lastUp.type==='fit' && ST.lastUp.trainer==='1' && ST.lastUp.name==='Hicore Ride: Zittauer Gebirge', ST.lastUp);
 ok('Upload: wartet auf Verarbeitung, Aktivität gemerkt', r.j.status==='done' && r.j.activity===9001+4440 && SRV.db.rides[0].strava_activity_id===13441 && SRV.db.rides[0].strava_status==='done', {j:r.j, row:SRV.db.rides[0].strava_status});
 const nUp=ST.nUp; r=await call({a:'upload', ride:rid},'tok:u-a-1'); ok('zweiter Upload derselben Fahrt schickt nichts', ST.nUp===nUp && r.j.activity===13441, r.j);
 // Token läuft ab → Erneuerung
 SRV.db.strava_links[0].expires_at=Math.floor(Date.now()/1000)+60; const rid2='11111111-2222-4333-8444-666666666666';
 SRV.db.rides.push({id:rid2, user_id:'u-a-1', world:'zittau', world_name:'Zittauer Gebirge', fit_path:'u-a-1/'+rid2+'.fit'}); SRV.files['fit:u-a-1/'+rid2+'.fit']=fit.toString('base64'); ST.dupNext=true;
 r=await call({a:'upload', ride:rid2},'tok:u-a-1'); ok('abgelaufenes Token wird erneuert', ST.refreshes===1 && SRV.db.strava_links[0].expires_at>Date.now()/1000+3600, {ref:ST.refreshes});
 ok('Duplikat bei Strava = erledigt mit vorhandener Aktivität', r.j.status==='duplicate' && r.j.activity===5551, r.j);
 // widerrufen → neu verbinden
 SRV.db.strava_links[0].expires_at=0; ST.revoked=true; const rid3='11111111-2222-4333-8444-777777777777'; SRV.db.rides.push({id:rid3, user_id:'u-a-1', fit_path:'u-a-1/'+rid3+'.fit'}); SRV.files['fit:u-a-1/'+rid3+'.fit']=fit.toString('base64');
 r=await call({a:'upload', ride:rid3},'tok:u-a-1'); ok('widerrufene Verbindung: Hinweis neu verbinden, Verbindung gelöscht', r.s===400 && r.j.code==='relink' && SRV.db.strava_links.length===0, r.j);
 ST.revoked=false;
 // 0.60.2: Trennen mit abgelaufenem Token, Admin trennt andere, Verbinden nur freigegeben
 { const t0=tok(null); SRV.db.strava_links.push({user_id:'u-a-1', access_token:t0.access_token, refresh_token:t0.refresh_token, expires_at:0}); ST.deauth=null; ST.refreshes=0;
   r=await call({a:'disconnect'},'tok:u-a-1'); ok('Trennen mit abgelaufenem Token: erst erneuern, dann bei Strava abmelden (Platz frei)', r.s===200 && ST.refreshes===1 && !!ST.deauth && ST.deauth!==t0.access_token && SRV.db.strava_links.length===0, {ref:ST.refreshes, d:ST.deauth});
   const OTHER='22222222-3333-4444-8555-666666666666'; const t1=tok(null); SRV.db.strava_links.push({user_id:OTHER, athlete_name:'Freund', access_token:t1.access_token, refresh_token:t1.refresh_token, expires_at:Math.floor(Date.now()/1000)+9999});
   r=await call({a:'admin_strava'},'tok:u-a-1'); ok('Nicht-Admin: Strava-Liste verweigert', r.s===403, r.j);
   r=await call({a:'admin_disconnect', uid:OTHER},'tok:u-a-1'); ok('Nicht-Admin: fremde Verbindung nicht trennbar', r.s===403 && SRV.db.strava_links.length===1, r.j);
   SRV.db.app_admins=[{user_id:'u-a-1'}];
   r=await call({a:'admin_strava'},'tok:u-a-1'); ok('Admin: Liste der Strava-Verbindungen', r.s===200 && r.j.links.length===1 && r.j.links[0].name==='Freund', r.j);
   ST.deauth=null; r=await call({a:'admin_disconnect', uid:OTHER},'tok:u-a-1'); ok('Admin: fremde Verbindung bei Strava aufgehoben', r.s===200 && r.j.removed===true && ST.deauth===t1.access_token && SRV.db.strava_links.length===0, r.j);
   SRV.db.app_admins=[]; SRV.db.app_users=[{user_id:'u-a-1', status:'wartet'}];
   r=await call({a:'start', cb:'https://hicore77.github.io/x/handy/strava.html'},'tok:u-a-1'); ok('wartendes Konto: Verbinden verweigert', r.s===403 && r.j.code==='wartet', r.j);
   SRV.db.app_users[0].status='frei'; r=await call({a:'start', cb:'https://hicore77.github.io/x/handy/strava.html'},'tok:u-a-1'); ok('freigegebenes Konto: Verbinden geht', r.s===200 && /oauth\/authorize/.test(r.j.url||''), r.j);
   delete SRV.db.app_users; delete SRV.db.app_admins; }
 // fehlende Secrets / Tabellen
 delete ENV.STRAVA_CLIENT_SECRET; r=await call({a:'start', cb:'https://hicore77.github.io/x/handy/strava.html'},'tok:u-a-1'); ok('fehlendes Secret: klare Meldung', r.s===500 && /Secrets/.test(r.j.error), r.j); ENV.STRAVA_CLIENT_SECRET='geheim-xyz';
 const keep=SRV.db.strava_links; delete SRV.db.strava_links; r=await call({a:'status'},'tok:u-a-1'); ok('fehlende Tabelle: klare Meldung', r.s===500 && /strava.sql/.test(r.j.error), r.j); SRV.db.strava_links=keep;
 r=await call({a:'ping'}); ok('ping nach Reparatur ok', r.j.ok===true);
 if (process.env.TEIL==='1'){ console.log(res.join('\n')); process.exit(res.some(x=>x.startsWith('FEHLER'))?1:0); }

 // ---- Teil 2: Spiel im Browser ----
 const {chromium}=require('playwright'); const serve=require('./serve'); const FAKE=fs.readFileSync(__dirname+'/fake_auth.js','utf8'); const OUT=process.env.OUT||'';
 SRV.db.rides=[]; SRV.files={}; SRV.db.strava_links=[]; SRV.db.strava_states=[]; ST.seen=[]; ST.nUp=0;
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const errs=[];
 const ctx=await b.newContext({viewport:{width:1000,height:760}}); await serve(ctx); await ctx.addInitScript(FAKE); await ctx.addInitScript(()=>{ window.SHOW_ADMIN=1; }); /* 0.59.0: „Code per E-Mail“ nur für Admin */ await ctx.exposeFunction('__srv', j=>JSON.stringify(SRV.handle(j)));
 await ctx.route(ENV.SUPABASE_URL+'/functions/v1/strava', async rt=>{ const q=rt.request(); if (q.method()==='OPTIONS') return rt.fulfill({status:200, headers:{'access-control-allow-origin':'*','access-control-allow-headers':'*'}});
   const h=q.headers(); const r=await FN.serve(new Request(q.url(),{method:'POST', headers:{'content-type':'application/json', authorization:h.authorization||''}, body:q.postData()}));
   rt.fulfill({status:r.status, headers:{'content-type':'application/json','access-control-allow-origin':'*'}, body:await r.text()}); });
 // Strava-Login: Nutzer erlaubt → Rücksprung mit code/state/scope auf redirect_uri
 await ctx.route('https://www.strava.com/oauth/authorize**', rt=>{ const u=new URL(rt.request().url()); ST.authUrl=u.href; const cb=new URL(u.searchParams.get('redirect_uri'));
   cb.searchParams.set('state',u.searchParams.get('state')); cb.searchParams.set('code','gut'); cb.searchParams.set('scope','read,activity:write'); rt.fulfill({status:200, contentType:'text/html', body:'<script>location.replace('+JSON.stringify(cb.href)+')</script>'}); });
 const p=await ctx.newPage(); p.on('pageerror',e=>errs.push('PE '+e.message)); p.on('console',m=>{ if (m.type()==='error' && !/WebGL|GPU|404|Failed to load/.test(m.text())) errs.push('CE '+m.text().slice(0,200)); });
 const load=async()=>{ await p.waitForFunction(()=>typeof ACC!=='undefined' && ACC.sb && typeof STV!=='undefined',null,{timeout:900000}); await p.waitForTimeout(500); };
 const t0=Date.now(); await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await load(); ok('Spiel geladen ('+Math.round((Date.now()-t0)/1000)+' s)', true);
 await p.evaluate(()=>{ ACC.show(); $('accMail').value='heiko@example.org'; document.querySelector('#accSend').closest('details').open=true; }); await p.click('#accSend'); await p.fill('#accCode','123456'); await p.click('#accVerify');
 await p.waitForFunction(()=>ACC.user && !ACC.syncing && STV.linked===false,null,{timeout:20000}).catch(()=>{});
 ok('angemeldet: Knopf „Mit Strava verbinden“ sichtbar', await p.evaluate(()=>STV.linked===false && $('stvGo').offsetParent!==null && $('stvOff').style.display==='none'), await p.evaluate(()=>({l:STV.linked, st:$('accStat').textContent})));
 if (OUT) await p.screenshot({path:OUT+'/strava_verbinden.png'});
 // Fahrt vor dem Verbinden speichern (soll später per Knopf nachgeladen werden)
 const mkRide=()=>p.evaluate(()=>{ S.sim=false; track=[]; const t=Date.now()-200000; for (let i=0;i<150;i++) track.push({t:t+i*1000, lat:50.85+i*1e-5, lon:14.7, alt:400+i*0.1, hr:130+i%10, cad:88, dist:i*8, v:8, pw:200+(i%20)}); S.time=150; S.energy=150*205; S.dist=1200; S.odo=1200; S.climb=15; $('summary').style.display='flex'; ACC.saveRide(); });
 await mkRide(); await p.waitForFunction(()=>/gespeichert/.test($('sumAcc').textContent),null,{timeout:20000}).catch(()=>{});
 ok('ohne Strava: nur im Konto gespeichert, kein Upload', SRV.db.rides.length===1 && ST.nUp===0 && !/Strava/.test(await p.evaluate(()=>$('sumAcc').textContent)), await p.evaluate(()=>$('sumAcc').textContent));
 await p.evaluate(()=>{ $('summary').style.display='none'; ACC.show(); });
 // Verbinden: Seite geht zu Strava, kommt über handy/strava.html zurück ins Spiel
 const nav=p.waitForURL(/handy\/strava\.html/,{timeout:30000}).catch(()=>null); await p.click('#stvGo'); await nav;
 ok('Strava-Login mit Rücksprung handy/strava.html', ST.authUrl && /127\.0\.0\.1:8765\/handy\/strava\.html/.test(new URL(ST.authUrl).searchParams.get('redirect_uri')), ST.authUrl);
 const stTx=await p.waitForFunction(()=>{ const e=document.getElementById('st'); return e && /Verbunden|Fehler|nicht/.test(e.textContent) && e.textContent; },null,{timeout:20000}).then(h=>h.jsonValue()).catch(()=>'');
 const uR=p.url(); if (OUT && /strava\.html/.test(uR)) await p.screenshot({path:OUT+'/strava_ruecksprung.png'}).catch(()=>{});
 ok('Rücksprung-Seite: verbunden', /Verbunden als Heiko K/.test(stTx), stTx);
 ok('Adresse ohne code/state', !/code=|state=/.test(uR), uR);
 await p.waitForURL(/index\.html/,{timeout:20000}).catch(()=>{}); ok('zurück im Spiel', /index\.html\?gl=1/.test(p.url()), p.url());
 await load(); await p.waitForFunction(()=>STV.linked===true,null,{timeout:30000}).catch(()=>{});
 ok('im Spiel verbunden, Merker gelöscht', await p.evaluate(()=>STV.linked===true && STV.name==='Heiko K' && !localStorage.getItem('hicoreRide.stvPend')), await p.evaluate(()=>({l:STV.linked, n:STV.name})));
 await p.evaluate(()=>ACC.show()); await p.waitForTimeout(800);
 ok('Konto: verbunden, Trennen + Automatik sichtbar, Fahrt hat „→ Strava“', await p.evaluate(()=>/Verbunden mit Strava \(Heiko K\)/.test($('stvTx').textContent) && $('stvOff').style.display==='' && $('stvAutoL').style.display==='flex' && document.querySelectorAll('#accRides button[data-a=stv]').length===1), await p.evaluate(()=>$('stvTx').textContent));
 if (OUT) await p.screenshot({path:OUT+'/strava_konto.png'});
 // alte Fahrt per Knopf hochladen
 await p.click('#accRides button[data-a=stv]'); await p.waitForFunction(()=>document.querySelectorAll('#accRides a.stvL').length===1,null,{timeout:30000}).catch(()=>{});
 ok('alte Fahrt per Knopf zu Strava, Link „Auf Strava ansehen“', ST.nUp===1 && await p.evaluate(()=>document.querySelector('#accRides a.stvL')&&document.querySelector('#accRides a.stvL').href)==='https://www.strava.com/activities/13441', {n:ST.nUp, st:await p.evaluate(()=>$('accStat').textContent)});
 // neue Fahrt: automatisch
 await p.evaluate(()=>ACC.hide()); await mkRide();
 await p.waitForFunction(()=>/Auf Strava ansehen/.test($('sumAcc').textContent),null,{timeout:40000}).catch(()=>{});
 ok('neue Fahrt automatisch hochgeladen, Meldung im Abschluss', ST.nUp===2 && /Fahrt im Konto gespeichert\. Bei Strava/.test(await p.evaluate(()=>$('sumAcc').textContent)), await p.evaluate(()=>$('sumAcc').textContent));
 if (OUT) await p.screenshot({path:OUT+'/strava_abschluss.png'});
 // Automatik aus
 await p.evaluate(()=>{ $('summary').style.display='none'; ACC.show(); $('stvAuto').checked=false; $('stvAuto').dispatchEvent(new Event('change')); ACC.hide(); }); await mkRide(); await p.waitForTimeout(3000);
 ok('Automatik aus: kein Upload', ST.nUp===2 && SRV.db.rides.length===3, {n:ST.nUp, rides:SRV.db.rides.length});
 ok('Automatik-Einstellung im Profil', (SRV.db.profiles[0].settings||{}).stvAuto===false || await p.evaluate(()=>store.get('stvAuto',true)===false));
 // Trennen
 await p.evaluate(()=>{ $('summary').style.display='none'; ACC.show(); }); await p.click('#stvOff'); await p.click('#stvOff'); await p.waitForTimeout(800);
 ok('Trennen: Verbindung gelöscht, bei Strava abgemeldet', SRV.db.strava_links.length===0 && !!ST.deauth && await p.evaluate(()=>STV.linked===false && $('stvGo').style.display===''), {deauth:ST.deauth});
 ok('Hochgeladene Fahrt behält Link nach Trennen', await p.evaluate(()=>document.querySelectorAll('#accRides a.stvL').length)===2, await p.evaluate(()=>document.querySelectorAll('#accRides a.stvL').length));
 ok('keine Seitenfehler', errs.length===0, errs.slice(0,5));
 console.log(res.join('\n')); await b.close(); process.exit(res.some(x=>x.startsWith('FEHLER'))?1:0);
})().catch(e=>{ console.log(res.join('\n')); console.error(e); process.exit(2); });
