// 0.58.0 Welten freischalten: Admin sieht alle Welten, alle anderen nur die in world_access offenen (Start: Sonneninsel).
// Supabase ist nachgebaut (fake_auth.js + world_access/app_admins/is_admin hier in Node). Aufruf: node twa.js
const fs=require('fs');
const SRV=require('./fake_auth_srv')();
const URL0='https://snpmmskruuzqrvvsdztz.supabase.co';
const DB={setup:true, down:false, wa:[{world:'insel',open:true},{world:'zittau',open:false},{world:'dolo',open:false},{world:'elbe',open:false}], admins:new Set(), writes:0};
const res=[]; const ok=(n,c,x)=>{ res.push((c?'OK   ':'FEHLER ')+n+(x!==undefined?' · '+JSON.stringify(x).slice(0,300):'')); };
// is_admin + world_access-Schreiben mit RLS-Regel "nur Admin"
const EXTRA=`(()=>{ const C=window.HC_SB.createClient; window.HC_SB.createClient=function(u,k,o){ const c=C.call(this,u,k,o);
  const uid=async()=>{ const {data}=await c.auth.getSession(); return data&&data.session&&data.session.user&&data.session.user.id; };
  c.rpc=async n=>{ const r=JSON.parse(await window.__wa(JSON.stringify({op:'rpc', n, uid:await uid()}))); return r; };
  const F=c.from; c.from=t=>{ if (t!=='world_access') return F(t); return { upsert(row){ return { then(a,b){ return uid().then(id=>window.__wa(JSON.stringify({op:'up', row, uid:id}))).then(r=>JSON.parse(r)).then(a,b); } }; } }; };
  return c; }; })();`;
function wa(j){ const o=JSON.parse(j);
  if (DB.down) return {data:null, error:{message:'Failed to fetch'}};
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
 const vis=p=>p.evaluate(()=>[...document.querySelectorAll('#worlds .wcard b')].map(e=>e.textContent.replace(/ 🔒/,'')));
 const st=p=>p.evaluate(()=>({sel:selWorld, adm:WA.admin, setup:WA.setup, box:getComputedStyle($('accAdm')).display, n:document.querySelectorAll('#accAdmL input').length, hint:/Vorbereitung/.test($('worlds').textContent)}));
 const login=async(p,mail)=>{ await p.evaluate(m=>{ ACC.show(); $('accMail').value=m; },mail); await p.evaluate(()=>ACC.sendCode()); await p.evaluate(()=>{ $('accCode').value='123456'; return ACC.verify(); }); await p.waitForTimeout(1500); };
 const ALL=['Sonneninsel','Dreiländereck','Dolomiten','Osterzgebirge','Sächsische Schweiz','Gravelparadies','Elbsandstein'];   /* 0.582.0 Kacheln der ersten Seite, ERZTALER als eine */

 // 1) SQL noch nicht ausgeführt: alles wie bisher
 DB.setup=false; let {ctx:c1,p:p1}=await mk(); await go(p1);
 ok('ohne Tabelle: alle Welten außer den reinen Admin-Welten', JSON.stringify(await vis(p1))===JSON.stringify(['Sonneninsel','Dreiländereck','Dolomiten','Elbsandstein']), await vis(p1));
 await c1.close();

 // 2) Besucher ohne Anmeldung, gespeicherte Welt Dolomiten → nur Sonneninsel
 DB.setup=true; let {ctx:c2,p:p2}=await mk(); await p2.addInitScript(()=>{ try{ if (!sessionStorage.getItem('x')){ localStorage.setItem('hicoreRide.world',JSON.stringify('dolo')); sessionStorage.setItem('x',1); } }catch(e){} });
 await go(p2); let s=await st(p2);
 ok('Besucher: nur Sonneninsel', JSON.stringify(await vis(p2))===JSON.stringify(['Sonneninsel']), await vis(p2));
 ok('Besucher: gewählte Welt fällt auf Sonneninsel', s.sel==='insel', s); ok('Besucher: Hinweis weitere Welten', s.hint);
 // 3) normaler Nutzer angemeldet: weiter nur Sonneninsel, kein Admin-Bereich, Schreiben verboten
 await login(p2,'freund@test.de'); s=await st(p2);
 ok('Nutzer: nur Sonneninsel', JSON.stringify(await vis(p2))===JSON.stringify(['Sonneninsel']), await vis(p2)); ok('Nutzer: kein Admin-Bereich', s.box==='none' && !s.adm, s);
 const wr=await p2.evaluate(async()=>{ const r=await ACC.sb.from('world_access').upsert({world:'dolo',open:true}); return r.error&&r.error.message; });
 ok('Nutzer: Freigabe schreiben abgelehnt (RLS)', /row-level/.test(wr||'') && DB.wa.find(x=>x.world==='dolo').open===false, wr);

 // 4) Admin: alle Welten, Admin-Bereich, Zittau freischalten
 let {ctx:c3,p:p3}=await mk(); await go(p3); await login(p3,'admin@test.de'); const auid=await p3.evaluate(()=>ACC.user.id); DB.admins.add(auid);
 await p3.evaluate(()=>WA.check()); await p3.waitForTimeout(500); s=await st(p3);
 ok('Admin: alle Welten', JSON.stringify(await vis(p3))===JSON.stringify(ALL), await vis(p3)); ok('Admin: Bereich mit allen Welten', s.box==='block' && s.n===await p3.evaluate(()=>WORLDS.filter(w=>!w.hidden).length) && s.adm, s);
 await p3.evaluate(()=>{ const cb=document.querySelector('#accAdmL input[data-w="zittau"]'); cb.checked=true; cb.onchange(); }); await p3.waitForTimeout(800);
 ok('Admin: Zittau gespeichert', DB.wa.find(x=>x.world==='zittau').open===true, await p3.evaluate(()=>$('accStat').textContent));
 // letzte offene Welt nicht abschaltbar
 const tog=async(w,v)=>{ await p3.evaluate(([w,v])=>{ const cb=document.querySelector('#accAdmL input[data-w="'+w+'"]'); cb.checked=v; cb.onchange(); },[w,v]); await p3.waitForTimeout(700); };
 await tog('zittau',false); await tog('insel',false);
 ok('Admin: letzte offene Welt bleibt', DB.wa.filter(x=>x.open).map(x=>x.world).join()==='insel', DB.wa);
 await tog('zittau',true); ok('Admin: Haken stimmen', await p3.evaluate(()=>[...document.querySelectorAll('#accAdmL input')].filter(c=>c.checked).map(c=>c.dataset.w).join())==='insel,zittau');
 // Nutzer sieht nach Neuladen die neue Freigabe
 await go(p2); ok('Nutzer nach Freigabe: Sonneninsel + Zittau', JSON.stringify((await vis(p2)).sort())===JSON.stringify(['Sonneninsel','Dreiländereck'].sort()), await vis(p2));
 // Nutzer fälscht den Admin-Merker im Browser: Server sagt nein → wieder gesperrt
 await p2.evaluate(()=>{ localStorage.setItem('hicoreRide.wadm',JSON.stringify(ACC.user.id)); }); await go(p2); await p2.waitForTimeout(1000);
 ok('gefälschter Admin-Merker wird vom Server korrigiert', !(await st(p2)).adm && (await vis(p2)).length===2, await vis(p2));

 // 5) Server weg: Admin bleibt Admin (Merker), Besucher ohne Merker nur Sonneninsel
 DB.down=true; await go(p3); s=await st(p3);
 ok('Server weg: Admin sieht weiter alle', JSON.stringify(await vis(p3))===JSON.stringify(ALL), s);
 let {ctx:c4,p:p4}=await mk(); await go(p4); ok('Server weg, neuer Besucher: nur Sonneninsel', JSON.stringify(await vis(p4))===JSON.stringify(['Sonneninsel']), await vis(p4));
 DB.down=false;
 // 6) Admin meldet sich ab: nur noch freigegebene
 await p3.evaluate(()=>ACC.logout()); await p3.waitForTimeout(800); s=await st(p3);
 ok('Admin abgemeldet: nur freigegebene', !s.adm && (await vis(p3)).length===2, {s, v:await vis(p3)});
 // 7) Fahrt läuft in einer Welt, Freigaben ändern sich: selWorld bleibt
 const keep=await p3.evaluate(()=>{ $('menu').style.display='none'; selWorld='dolo'; renderWorlds(); const r=selWorld; $('menu').style.display=''; return r; });
 ok('während Laden/Fahrt wird die Welt nicht umgestellt', keep==='dolo');
 ok('keine Seitenfehler', errs.length===0, errs.slice(0,5));
 console.log(res.join('\n')); await b.close(); process.exit(res.some(x=>x.startsWith('FEHLER'))?1:0);
})().catch(e=>{ console.error(e); console.log(res.join('\n')); process.exit(1); });
