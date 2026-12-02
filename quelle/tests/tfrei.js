// 0.60.0 Fahren nur mit freigegebenem Konto: Gate im Menü, Status wartet/frei/abgelehnt, Admin gibt frei. Supabase nachgebaut.
// Supabase ist nachgebaut (fake_auth.js + world_access/app_admins/is_admin hier in Node). Aufruf: node tfrei.js
const fs=require('fs');
const SRV=require('./fake_auth_srv')();
const URL0='https://snpmmskruuzqrvvsdztz.supabase.co';
const DB={setup:true, down:false, wa:[{world:'insel',open:true},{world:'zittau',open:false},{world:'dolo',open:false},{world:'elbe',open:false}], admins:new Set(), writes:0, users:{}, noSql:false};
const res=[]; const ok=(n,c,x)=>{ res.push((c?'OK   ':'FEHLER ')+n+(x!==undefined?' · '+JSON.stringify(x).slice(0,300):'')); };
// is_admin + world_access-Schreiben mit RLS-Regel "nur Admin"
const EXTRA=`(()=>{ const C=window.HC_SB.createClient; window.HC_SB.createClient=function(u,k,o){ const c=C.call(this,u,k,o);
  const uid=async()=>{ const {data}=await c.auth.getSession(); return data&&data.session&&data.session.user&&data.session.user.id; };
  c.rpc=async (n,a)=>{ const r=JSON.parse(await window.__wa(JSON.stringify({op:'rpc', n, a, uid:await uid()}))); return r; };
  const F=c.from; c.from=t=>{ if (t!=='world_access') return F(t); return { upsert(row){ return { then(a,b){ return uid().then(id=>window.__wa(JSON.stringify({op:'up', row, uid:id}))).then(r=>JSON.parse(r)).then(a,b); } }; } }; };
  return c; }; })();`;
function wa(j){ const o=JSON.parse(j);
  if (DB.down) return {data:null, error:{message:'Failed to fetch'}};
  if (o.op==='rpc' && ['my_status','admin_users','admin_set_user'].includes(o.n)){ if (DB.noSql) return {data:null, error:{code:'PGRST202', message:'Could not find the function public.'+o.n}};
    if (!o.uid) return {data:null, error:{message:'nicht angemeldet'}}; if (!DB.users[o.uid]) DB.users[o.uid]={status:'wartet', email:o.uid.slice(0,8)+'@x.de'}; const adm=DB.admins.has(o.uid);
    if (o.n==='my_status') return {data:adm?'admin':DB.users[o.uid].status, error:null};
    if (!adm) return {data:null, error:{message:'keine Admin-Rechte'}};
    if (o.n==='admin_users') return {data:Object.entries(DB.users).map(([id,u])=>({user_id:id, email:u.email, status:u.status, is_admin:DB.admins.has(id)})), error:null};
    DB.users[o.a.uid].status=o.a.st; return {data:null, error:null}; }
  if (o.op==='rpc'){ if (!DB.setup) return {data:null, error:{code:'PGRST202', message:'Could not find the function public.is_admin'}}; return {data:!!o.uid && DB.admins.has(o.uid), error:null}; }
  if (o.op==='up'){ if (!o.uid || !DB.admins.has(o.uid)) return {data:null, error:{code:'42501', message:'new row violates row-level security policy for table "world_access"'}};
    DB.writes++; const r=DB.wa.find(x=>x.world===o.row.world); if (r) r.open=o.row.open; else DB.wa.push({world:o.row.world, open:o.row.open}); return {data:null, error:null}; } }
(async()=>{
 const {chromium}=require('playwright'); const serve=require('./serve'); const FAKE=fs.readFileSync(__dirname+'/fake_auth.js','utf8');
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const errs=[];
 const mk=async()=>{ const ctx=await b.newContext({viewport:{width:1000,height:760}}); await serve(ctx); await ctx.addInitScript(FAKE); await ctx.addInitScript(EXTRA);
   await ctx.exposeFunction('__srv', j=>JSON.stringify(SRV.handle(j))); await ctx.exposeFunction('__wa', j=>JSON.stringify(wa(j)));
   await ctx.route(URL0+'/rest/v1/world_access**', rt=>{ if (DB.down) return rt.abort('failed'); if (!DB.setup) return rt.fulfill({status:404, contentType:'application/json', headers:{'access-control-allow-origin':'*'}, body:JSON.stringify({code:'PGRST205', message:"Could not find the table 'public.world_access' in the schema cache"})});
     rt.fulfill({status:200, contentType:'application/json', headers:{'access-control-allow-origin':'*'}, body:JSON.stringify(DB.wa)}); });
   const p=await ctx.newPage(); p.on('pageerror',e=>errs.push('PE '+e.message)); return {ctx,p}; };
 const go=async(p,pre)=>{ await p.goto('http://127.0.0.1:8765/?gl=1'+(pre?'&'+pre:'')); await p.waitForFunction(()=>{ try{ return !!(ACC.sb && WA); }catch(e){ return false; } },null,{timeout:900000}); await p.waitForTimeout(1500); };
 const login=async(p,mail)=>{ await p.evaluate(m=>{ ACC.show(); $('accMail').value=m; },mail); await p.evaluate(()=>ACC.sendCode()); await p.evaluate(()=>{ $('accCode').value='123456'; return ACC.verify(); }); await p.waitForTimeout(1500); };

 const GT=()=>{ window.GATE_TEST=1; };
 const st=p=>p.evaluate(()=>({gated:$('menu').classList.contains('gated'), box:getComputedStyle($('gateBox')).display, tx:$('gateTx').textContent, go:getComputedStyle($('bGo')).display!=='none' && getComputedStyle($('bGo').closest('.row2')).display!=='none',
   st:GATE.st, ok:GATE.ok(), accGate:getComputedStyle($('accGate')).display, full:getComputedStyle($('accFull')).display, mp:getComputedStyle($('mpBox')).display, usr:getComputedStyle($('accUsr')).display, btn:$('accBtn').textContent, nUsr:document.querySelectorAll('#accUsrL .usrRow').length }));
 // 1) Besucher: gesperrt, Losfahren startet nicht
 let {ctx:c1,p:p1}=await mk(); await p1.addInitScript(GT); await go(p1); let s=await st(p1);
 ok('Besucher: Menü gesperrt mit Anmelde-Hinweis', s.gated && (s.box==='block'||s.box==='flex') && /Konto/.test(s.tx) && !s.go, s);
 const ran=await p1.evaluate(async()=>{ await start(); return S.running; }); ok('Besucher: start() fährt nicht los', ran===false);
 // 2) neues Konto: wartet
 await login(p1,'neu@test.de'); await p1.waitForTimeout(800); s=await st(p1);
 ok('neues Konto: wartet, weiter gesperrt', s.st==='wartet' && s.gated && /wartet/.test(s.tx), s);
 ok('neues Konto: Hinweis im Konto-Fenster, Strava/Fahrten aus, keine Gruppenfahrt', s.accGate==='block' && s.full==='none' && s.mp==='none', s);
 const nuid=await p1.evaluate(()=>ACC.user.id);
 // 3) Admin gibt frei
 let {ctx:c3,p:p3}=await mk(); await p3.addInitScript(GT); await go(p3); await login(p3,'admin@test.de'); DB.admins.add(await p3.evaluate(()=>ACC.user.id));
 await p3.evaluate(()=>{ WA.check(); GATE.check(); }); await p3.waitForTimeout(800); s=await st(p3);
 ok('Admin: frei, Liste mit wartendem Konto, Hinweis am Konto-Knopf', s.ok && !s.gated && s.usr==='block' && s.nUsr>=1 && /1 neu/.test(s.btn), s);
 await p3.evaluate(uid=>{ const r=[...document.querySelectorAll('#accUsrL .usrRow')].find(x=>x.textContent.includes(uid.slice(0,8))); r.querySelector('button.pri').click(); }, nuid); await p3.waitForTimeout(800);
 ok('Admin: Freigeben gespeichert', DB.users[nuid].status==='frei', DB.users[nuid]); s=await st(p3); ok('Admin: Hinweis „neu“ weg', !/neu/.test(s.btn), s.btn);
 await p1.evaluate(()=>$('gateRe').click()); await p1.waitForTimeout(800); s=await st(p1);
 ok('Nutzer nach Freigabe: Losfahren da, Konto voll', s.st==='frei' && !s.gated && s.go && s.full!=='none' && s.mp!=='none', s);
 // 4) Server weg: Freigegebener und Admin bleiben drin (Merker)
 DB.down=true; await go(p1); s=await st(p1); ok('Server weg: freigegebenes Konto fährt weiter', s.ok && !s.gated, s);
 await go(p3); s=await st(p3); ok('Server weg: Admin fährt weiter', s.ok && !s.gated, s); DB.down=false;
 // 5) abgelehnt
 DB.users[nuid].status='abgelehnt'; await go(p1); await p1.evaluate(()=>GATE.check()); await p1.waitForTimeout(500); s=await st(p1); ok('abgelehnt: gesperrt mit Hinweis', s.gated && /nicht freigegeben/.test(s.tx), s);
 // 6) abmelden: wieder gesperrt
 await p1.evaluate(()=>ACC.logout()); await p1.waitForTimeout(800); s=await st(p1); ok('abgemeldet: gesperrt', s.gated && /Konto/.test(s.tx), s);
 await c1.close(); await c3.close();
 // 7) SQL fehlt: Anmeldung reicht
 DB.noSql=true; let {ctx:c4,p:p4}=await mk(); await p4.addInitScript(GT); await go(p4); await login(p4,'x@test.de'); await p4.waitForTimeout(800); s=await st(p4); ok('ohne SQL: angemeldet reicht', s.st==='nosql' && !s.gated, s); await c4.close(); DB.noSql=false;
 // 8) lokale Prüfläufe ohne GATE_TEST: nicht gesperrt
 let {ctx:c5,p:p5}=await mk(); await go(p5); s=await st(p5); ok('Cloud-Prüflauf (127.0.0.1): nicht gesperrt', !s.gated && s.go, s); await c5.close();
 // 9) 0.61.1: freigegebenes Konto meldet sich an → Profil vom Server ohne „Jetzt abgleichen“
 { let {ctx:c6,p:p6}=await mk(); await p6.addInitScript(GT); await go(p6); await login(p6,'auto@test.de'); const id=await p6.evaluate(()=>ACC.user&&ACC.user.id);
   DB.users[id].status='frei'; SRV.db.profiles.push({id, name:'Serverwert', mass:71, settings:{mpName:'Serverwert', mass:'71', _t:Date.now()}, total_km:42});
   await p6.evaluate(()=>ACC.logout()); await p6.waitForTimeout(500); await p6.evaluate(()=>{ $('accModal').style.display='none'; });
   await login(p6,'auto@test.de'); await p6.waitForTimeout(2500);
   const v=await p6.evaluate(()=>({name:store.get('mpName',''), mass:$('mass').value, km:totalKm, btn:$('accBtn').textContent, st:GATE.st}));
   ok('Anmelden lädt Profil automatisch (Name, Gewicht, km)', v.name==='Serverwert' && v.mass==='71' && v.km===42 && /Serverwert/.test(v.btn), v);
   await p6.reload(); await p6.waitForFunction(()=>{ try{ return !!(ACC.sb && ACC.user); }catch(e){ return false; } },null,{timeout:900000}); await p6.waitForTimeout(2500);
   const w=await p6.evaluate(()=>({name:store.get('mpName',''), btn:$('accBtn').textContent, sy:ACC.syncedFor===ACC.user.id}));
   ok('Neuladen: abgeglichen ohne Knopf', w.name==='Serverwert' && w.sy, w); await c6.close(); }
 ok('keine Seitenfehler', errs.length===0, errs.slice(0,5));
 console.log(res.join('\n')); await b.close(); process.exit(res.some(x=>x.startsWith('FEHLER'))?1:0);
})().catch(e=>{ console.error(e); console.log(res.join('\n')); process.exit(1); });
