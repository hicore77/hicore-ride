// 0.59.0 Einfache Einstellungen: Prüf-/Versuchsschalter (class admOnly) nur für den Admin, sonst Standardwerte. Erkennung wie 0.58.0 (WA.admin).
// Supabase ist nachgebaut (fake_auth.js + world_access/app_admins/is_admin hier in Node). Aufruf: node tadm.js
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
  if (o.op==='rpc' && o.n==='my_status') return {data:DB.admins.has(o.uid)?'admin':'frei', error:null};   /* 0.60.0: Konten hier freigegeben */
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

 const SIMPLE=['bSim','log','unlockAll','bloom','dres','fpsShow','wxForceSel','aiKey'], ALLV=['gfx','rgTabs','mass','diff','bots','trainMode','tod','jz','bikeSeg','bGo','vHud','sndOn'];
 const ui=p=>p.evaluate(([S,A])=>{ const v=id=>{ let x=$(id); if (!x) return false; while (x && x!==document.body){ if (x.classList.contains('admOnly') && getComputedStyle(x).display==='none' && !document.body.classList.contains('isAdm')) return false; if (getComputedStyle(x).display==='none' && !x.classList.contains('pane') && !x.classList.contains('spage') && !x.classList.contains('wp') && !['menu','accModal','accOut','accIn'].includes(x.id)) return false; x=x.parentElement; } return true; };
   return { adm:document.body.classList.contains('isAdm'), hid:S.filter(v), shown:A.filter(id=>!v(id)), kz:KZ.on, ktx:VERS.ktx, tex:window.TEX_NEU, post:POST.on, ua:$('unlockAll').checked, bl:$('bloom').value, fps:$('fpsShow').value, prog:$('prog').textContent, ub:(showSub('sUeber'),$('ubInfo').textContent),
     lsKz:localStorage.getItem('hicoreRide.ktxz'), lsBl:localStorage.getItem('hicoreRide.bloom'), lsUa:localStorage.getItem('hicoreRide.unlockAll'), lsTx:localStorage.getItem('hicoreRide.tex') }; },[SIMPLE,ALLV]);
 const PRESET=()=>{ try{ if (!sessionStorage.getItem('x')){ localStorage.setItem('hicoreRide.ktxz','0'); localStorage.setItem('hicoreRide.bloom','0'); localStorage.setItem('hicoreRide.unlockAll','true'); localStorage.setItem('hicoreRide.vers',JSON.stringify({ktx:'uastc',gter:2})); localStorage.setItem('hicoreRide.tex','"alt"'); localStorage.setItem('hicoreRide.tex21','1'); sessionStorage.setItem('x',1); } }catch(e){} };

 // 1) Besucher: einfache Oberfläche, gespeicherte Prüfwerte wirken nicht, bleiben aber gespeichert
 DB.setup=true; let {ctx:c1,p:p1}=await mk(); await p1.addInitScript(PRESET); await go(p1); let u=await ui(p1);
 ok('Besucher: kein Admin', !u.adm, u);
 ok('Besucher: Prüfschalter ausgeblendet', u.hid.length===0, u.hid);
 ok('Besucher: Trikot, Welt, Grafikstufe usw. sichtbar (im jeweiligen Reiter)', u.shown.length===0, u.shown);
 ok('Besucher: Standardwerte (komprimiert an, neue Technik, Poly Haven, Bloom aus, nicht alles freigeschaltet)', u.kz===true && u.ktx==='uastc' && u.tex===true && u.post===false && u.ua===false && u.bl==='0', u);
 ok('Besucher: FPS-Anzeige standardmäßig aus', u.fps==='0', u.fps);
 ok('Besucher: gespeicherte Werte unangetastet, Werte entfernter Schalter gelöscht', u.lsKz===null && u.lsTx===null && u.lsBl==='0' && u.lsUa==='true', u);
 ok('Besucher: Kopfzeile ohne Technik', /Version 0\.\d+\.\d+ Beta$/.test(u.prog), u.prog);
 const fpsTxt=await p1.evaluate(()=>{ S.running=true; return new Promise(r=>setTimeout(()=>r($('fps').title+'|'+getComputedStyle($('fps')).display),1300)); });
 ok('Besucher: keine FPS-Anzeige', fpsTxt==='|none', fpsTxt);
 await p1.evaluate(()=>{ S.running=false; });
 const mp0=await p1.evaluate(()=>{ $('mpName').value='Test'; $('mpRoom').value='ABC'; MP.join(); return {box:getComputedStyle($('mpBox')).display, ch:!!MP.ch, st:$('mpStat').textContent}; });
 ok('Besucher: Gruppenfahrt ausgeblendet und gesperrt', mp0.box==='none' && !mp0.ch, mp0);
 // 2) normaler Nutzer angemeldet: bleibt einfach
 await login(p1,'freund@test.de'); u=await ui(p1); ok('Nutzer: weiter einfach', !u.adm && u.hid.length===0, u);
 await p1.waitForTimeout(500); const mp1=await p1.evaluate(()=>({d:getComputedStyle($('mpBox')).display, st:GATE.st, can:GATE.can(), off:GATE.off(), u:!!ACC.user})); ok('Nutzer: Gruppenfahrt sichtbar', mp1.d!=='none', mp1);
 await p1.evaluate(()=>ACC.logout()); await p1.waitForTimeout(800); const mp2=await p1.evaluate(()=>getComputedStyle($('mpBox')).display); ok('abgemeldet: Gruppenfahrt wieder weg', mp2==='none', mp2);
 await c1.close();

 // 3) Admin: alles sichtbar, eigene gespeicherte Werte zurück
 let {ctx:c3,p:p3}=await mk(); await p3.addInitScript(PRESET); await go(p3); await login(p3,'admin@test.de'); DB.admins.add(await p3.evaluate(()=>ACC.user.id));
 await p3.evaluate(()=>WA.check()); await p3.waitForTimeout(500); u=await ui(p3);
 ok('Admin: erkannt', u.adm, u);
 ok('Admin: Prüfschalter sichtbar', u.hid.length===SIMPLE.length, u.hid);
 ok('Admin: gespeicherte Werte in den Schaltern', u.bl==='0' && u.ua===true && u.post===false, u);
 ok('Admin: FPS-Anzeige an', u.fps==='1', u.fps);
 ok('Über das Spiel: Version und Grafik', /Version 0\.\d+\.\d+ Beta/.test(u.ub) && /Grafik: \S/.test(u.ub), u.ub);
 // Neuladen als Admin: Versuchswerte greifen (Merker wadm)
 await go(p3); u=await ui(p3); ok('Admin nach Neuladen: alte gespeicherte Schalterwerte wirken nicht mehr (komprimiert an, neue Technik, Poly Haven)', u.adm && u.kz===true && u.ktx==='uastc' && u.tex===true, u);
 // 4) Admin meldet sich ab: wieder einfach
 await p3.evaluate(()=>ACC.logout()); await p3.waitForTimeout(800); u=await ui(p3);
 ok('Admin abgemeldet: einfach, Standardwerte', !u.adm && u.hid.length===0 && u.post===false && u.ktx==='uastc' && u.fps==='0' && u.ua===false, u);
 await c3.close();

 // 5) SQL nicht ausgeführt: alles sichtbar wie bisher; 6) SHOW_ADMIN
 DB.setup=false; let {ctx:c5,p:p5}=await mk(); await go(p5); u=await ui(p5); ok('ohne Tabelle: alles sichtbar', u.adm && u.hid.length===SIMPLE.length, u); await c5.close();
 DB.setup=true; let {ctx:c6,p:p6}=await mk(); await p6.addInitScript(()=>{ window.SHOW_ADMIN=1; }); await go(p6); u=await ui(p6); ok('SHOW_ADMIN: alles sichtbar', u.adm && u.hid.length===SIMPLE.length, u); await c6.close();
 ok('keine Seitenfehler', errs.length===0, errs.slice(0,5));
 console.log(res.join('\n')); await b.close(); process.exit(res.some(x=>x.startsWith('FEHLER'))?1:0);
})().catch(e=>{ console.error(e); console.log(res.join('\n')); process.exit(1); });
