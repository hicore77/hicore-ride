// 0.516.0 Feedback: Formular (Einstellungen) und Postfach (Konto-Fenster, nur Admin). Supabase ist nachgebaut (fake_auth.js, Funktionen aus feedback.sql hier in Node; das SQL selbst prüft tfbk_sql.sh).
// Aufruf: node tfbk.js (ca. 1 min, ohne Weltstart). OUT=Ordner legt Bilder ab (iPad- und Handygröße)
const fs=require('fs'), SRV=require('./fake_auth_srv')(), URL0='https://snpmmskruuzqrvvsdztz.supabase.co', OUT=process.env.OUT||'';
const DB={setup:true, down:false, rows:[], id:0, limit:20, st:{}, admins:new Set(), calls:[]};
const res=[]; const ok=(n,c,x)=>{ res.push((c?'OK   ':'FEHLER ')+n+(c||x===undefined?'':' · '+JSON.stringify(x).slice(0,400))); };
const mail=id=>(Object.values(SRV_USERS()).find(u=>u.id===id)||{}).email, SRV_USERS=()=>users; const users={};
const EXTRA=`(()=>{ const C=window.HC_SB.createClient; window.HC_SB.createClient=function(u,k,o){ const c=C.call(this,u,k,o); c.rpc=async (n,a)=>{ const {data}=await c.auth.getSession(); const id=data&&data.session&&data.session.user; return JSON.parse(await window.__rpc(JSON.stringify({n, a:a||{}, u:id||null}))); }; return c; }; })();`;
function rpc(j){ const {n,a,u}=JSON.parse(j), uid=u&&u.id, E=(m,c)=>({data:null,error:{message:m,code:c||'P0001'}}), D=d=>({data:d===undefined?null:d,error:null}); if (u) users[uid]=u; DB.calls.push(n);
  if (DB.down) return E('Failed to fetch',''); const adm=DB.admins.has(u&&u.email), st=adm?'admin':(DB.st[u&&u.email]||'frei');
  if (n==='my_status') return D(st); if (n==='is_admin') return D(adm); if (n==='admin_users') return adm?D([]):E('keine Admin-Rechte');
  if (/feedback/.test(n)){ if (!DB.setup) return E('Could not find the function public.'+n+' in the schema cache','PGRST202'); if (/^admin/.test(n) && !adm) return E('keine Admin-Rechte'); }
  const mine=()=>DB.rows.filter(r=>r.uid===uid).length, frei=st==='frei'||adm;
  if (n==='feedback_left') return D(frei?Math.max(0,DB.limit-mine()):0);
  if (n==='feedback_send'){ if (!frei) return E('feedback: konto nicht freigegeben'); if (mine()>=DB.limit) return E('feedback: tagesgrenze'); DB.rows.push({id:++DB.id, uid, name:'Berta', email:u.email, kind:a.p_kind, body:a.p_text, info:a.p_info, created_at:new Date(Date.now()+DB.id).toISOString(), read_at:null, done_at:null}); return D(); }
  if (n==='admin_feedback') return D(DB.rows.slice().sort((x,y)=>(!!x.done_at-!!y.done_at)||(y.created_at<x.created_at?-1:1)).map(({uid,...r})=>r));
  if (n==='admin_feedback_read'){ DB.rows.forEach(r=>{ if (a.p_ids.includes(r.id)) r.read_at=r.read_at||new Date().toISOString(); }); return D(); }
  if (n==='admin_feedback_done'){ const r=DB.rows.find(r=>r.id===a.p_id); r.done_at=a.p_done?new Date().toISOString():null; return D(); }
  if (n==='admin_feedback_del'){ DB.rows=DB.rows.filter(r=>r.id!==a.p_id); return D(); }
  return E('unknown '+n); }
(async()=>{ const {chromium}=require('playwright'), serve=require('./serve'), FAKE=fs.readFileSync(__dirname+'/fake_auth.js','utf8');
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}), errs=[];
 const mk=async(w,h)=>{ const ctx=await b.newContext({viewport:{width:w||1180,height:h||820}, deviceScaleFactor:OUT?2:1, permissions:['clipboard-read','clipboard-write']}); await serve(ctx); await ctx.addInitScript(FAKE); await ctx.addInitScript(EXTRA); await ctx.addInitScript(()=>{ window.GATE_TEST=1; });
   await ctx.exposeFunction('__srv', j=>JSON.stringify(SRV.handle(j))); await ctx.exposeFunction('__rpc', j=>JSON.stringify(rpc(j)));
   await ctx.route(URL0+'/rest/v1/world_access**', rt=>rt.fulfill({status:200, contentType:'application/json', headers:{'access-control-allow-origin':'*'}, body:'[{"world":"insel","open":true}]'})); await ctx.route(URL0+'/functions/**', rt=>rt.abort());
   const p=await ctx.newPage(); p.on('pageerror',e=>errs.push(e.message)); p.on('dialog',d=>{ errs.push('Dialog '+d.message()); d.dismiss(); }); return {ctx,p}; };
 const go=async p=>{ await p.goto('http://127.0.0.1:8765/?gl=1'); await p.waitForFunction(()=>{ try{ return !!(ACC.sb && FBK && $('fbkGo').onclick); }catch(e){ return false; } },null,{timeout:120000}); await p.waitForTimeout(500); };
 const login=async(p,m)=>{ await p.evaluate(async m=>{ $('accMail').value=m; $('accCode').value='123456'; await ACC.verify(); },m); await p.waitForFunction(m=>ACC.user && ACC.user.email===m && GATE.st, m); await p.waitForTimeout(500); };
 const set=async p=>{ await p.evaluate(()=>{ ACC.hide(); }); await p.click('.tab[data-t=tSet]'); await p.waitForTimeout(100); };
 const nav=p=>p.evaluate(()=>getComputedStyle($('fbkNav')).display!=='none');
 const txt=(p,i)=>p.evaluate(i=>$(i).textContent,i), shot=async(p,n,sel)=>{ if (OUT) await (sel?p.locator(sel):p).screenshot({path:OUT+'/'+n+'.png'}); };

 // 1) Mitglied
 const M=await mk(), p=M.p; DB.setup=false; DB.st['neu@test.de']='wartet'; await go(p); await set(p); ok('abgemeldet: keine Kachel', !(await nav(p)));
 await login(p,'berta@test.de'); await set(p); ok('SQL fehlt: keine Kachel, kein Postfach', !(await nav(p)) && await p.evaluate(()=>FBK.ok===false && $('accFbk').style.display==='none'));
 DB.setup=true; await p.evaluate(()=>GATE.check()); await p.waitForTimeout(300); ok('mit SQL: Kachel da, Postfach nicht', await nav(p) && await p.evaluate(()=>$('accFbk').style.display==='none' && FBK.items===null) && !DB.calls.includes('admin_feedback'));
 await shot(p,'1_kachel'); await p.click('#fbkNav'); let I=await txt(p,'fbkI'); ok('Angaben ohne Fahrt', /Version: 0\.\d+\.\d+ · Gerät: Linux, .+ · Grafik: .+ · Gewählte Welt: Sonneninsel/.test(I), I);
 await p.click('#fbkGo'); ok('leer: Hinweis, nichts gesendet', /kurz, worum/.test(await txt(p,'fbkSt')) && !DB.rows.length);
 // Fahrt nachgestellt: Angaben kommen aus dem laufenden Spiel
 await p.evaluate(()=>{ $('menu').style.display='none'; S.running=true; S.dist=3420; S.odo=5120; RD.act={n:'Waldrunde'}; RD.left=false; if (!me||!me.g) me={g:{position:{x:0,z:0}}}; me.g.position.x=-412.4; me.g.position.z=87.6; for (const f of [60,58,31]){ window.FPSINFO={fps:f}; FBK.tick(); } FBK.n=4; FBK.tick(); $('menu').style.display='flex'; }); await p.evaluate(()=>FBK.open()); I=await txt(p,'fbkI');
 ok('Angaben während der Fahrt', /Fahrt: .+, Runde „Waldrunde“, Kilometer 3,4, 5,1 km gefahren · Stelle: -412 \/ 88 · Rad: Rennrad · Zeit und Wetter: Nachmittag, \p{L}+ · Bilder pro Sekunde: 45 \(tiefster Wert 31\)/u.test(I), I);
 // Tippen: Leertaste, c, h und Ziffern steuern das Spiel nicht
 await p.click('#fbkK [data-k=idee]'); await p.click('#fbkT'); const v0=await p.evaluate(()=>JSON.stringify([S.paused,CAM_ID(),hudMode])).catch(()=>null); await p.keyboard.type('Bitte 1 Ruderboot am See, <img src=x onerror=alert(1)> geht c h u v?'); const T1=await p.evaluate(()=>[$('fbkT').value,S.paused,$('keysBox')?getComputedStyle($('keysBox')).display:'none']);
 ok('Tippen: Text vollständig, Fahrt läuft weiter', T1[0]==='Bitte 1 Ruderboot am See, <img src=x onerror=alert(1)> geht c h u v?' && !T1[1] && T1[2]==='none', T1);
 await p.evaluate(()=>{ S.running=false; }); await shot(p,'2_formular');
 DB.down=true; await p.click('#fbkGo'); await p.waitForTimeout(200); ok('kein Netz: Text bleibt', /Nicht abgeschickt: Keine Verbindung.*bleibt/.test(await txt(p,'fbkSt')) && (await p.evaluate(()=>$('fbkT').value.length))>20, await txt(p,'fbkSt')); DB.down=false;
 await go(p); await p.waitForTimeout(500); await set(p); await p.click('#fbkNav'); const T2=await p.evaluate(()=>[$('fbkT').value.length>20, FBK.k, $('fbkI').textContent]); ok('nach Neuladen: Entwurf, Art und letzte Fahrt da', T2[0] && T2[1]==='idee' && /Letzte Fahrt: .+Kilometer 3,4/.test(T2[2]), T2);
 await p.click('#fbkGo'); await p.waitForTimeout(200); let r=DB.rows[0]; ok('Idee gesendet, Feld leer', DB.rows.length===1 && r.kind==='idee' && r.info[0][0]==='Version' && /angekommen/.test(await txt(p,'fbkSt')) && await p.evaluate(()=>$('fbkT').value==='' && !sessionStorage.getItem('hicoreRide.fbkEntwurf')), r);
 await p.click('#fbkK [data-k=fehler]'); await p.fill('#fbkT','Am See ruckelt es kurz.\nImmer an derselben Stelle.'); await p.click('#fbkM'); await p.click('#fbkGo'); await p.waitForTimeout(200); r=DB.rows[1]; ok('Haken weg: ohne Angaben gesendet', r && r.kind==='fehler' && r.info.length===0 && /\n/.test(r.body), r); await p.click('#fbkM');
 DB.limit=2; await p.fill('#fbkT','Noch eine Meldung'); await p.click('#fbkGo'); await p.waitForTimeout(200); ok('Tagesgrenze verständlich', /schon 20 Meldungen/.test(await txt(p,'fbkSt')), await txt(p,'fbkSt')); DB.limit=20;
 await p.evaluate(()=>ACC.logout()); await p.waitForTimeout(400); await login(p,'neu@test.de'); await set(p); ok('anderes Konto (wartet): keine Kachel, fremder Entwurf und Fahrt weg', !(await nav(p)) && await p.evaluate(()=>$('fbkT').value==='' && !FBK.last && !sessionStorage.getItem('hicoreRide.fbkFahrt'))); await M.ctx.close();

 // 2) Admin
 DB.rows.push({id:++DB.id, uid:'x', name:'Karl', email:'karl@test.de', kind:'lob', body:'Die Sonneninsel im Abendlicht ist klasse.', info:[['Version','0.516.0'],['Gerät','iPad, Bluefy, 1180 × 820']], created_at:new Date(Date.now()+9e3).toISOString(), read_at:null, done_at:null});
 DB.admins.add('chef@test.de'); DB.setup=false; const A=await mk(), q=A.p; await go(q); await login(q,'chef@test.de'); await q.evaluate(()=>ACC.show()); await q.waitForTimeout(400);
 ok('Admin ohne SQL: Hinweis statt Postfach', await q.evaluate(()=>$('accFbk').style.display==='block' && /feedback\.sql/.test($('fbkHint').textContent) && $('fbkBox').style.display==='none'));
 DB.setup=true; await q.evaluate(()=>GATE.check()); await q.waitForTimeout(500); ok('Admin: Zahl am Konto-Knopf und am Postfach', /📬 3/.test(await txt(q,'accBtn')) && /3 neu/.test(await txt(q,'fbkSum')) && DB.rows.every(x=>!x.read_at), [await txt(q,'accBtn'),await txt(q,'fbkSum')]);
 await q.evaluate(()=>ACC.hide()); await shot(q,'3_menue_zahl'); await q.evaluate(()=>ACC.show()); await q.waitForTimeout(300);
 await q.click('#fbkSum'); await q.waitForTimeout(400); const P=()=>q.evaluate(()=>({n:document.querySelectorAll('#fbkL .fbkR').length, neu:document.querySelectorAll('#fbkL .fbkR.neu').length, img:document.querySelectorAll('#fbkL img').length, t:[...document.querySelectorAll('#fbkL .t')].map(e=>e.textContent), tabs:$('fbkF').textContent, sum:$('fbkSum').textContent, btn:$('accBtn').textContent}));
 let s=await P(); ok('geöffnet: 3 Meldungen, neueste oben, als neu markiert, danach gelesen', s.n===3 && s.neu===3 && /^Die Sonneninsel/.test(s.t[0]) && !/📬/.test(s.btn) && /3 offen/.test(s.sum) && DB.rows.every(x=>x.read_at), s); ok('fremder Text bleibt Text (kein Bild, kein Skript)', s.img===0 && s.t.some(t=>/<img src=x/.test(t)), s.t);
 await shot(q,'4_postfach','#accModal .accIn'); await q.locator('#fbkL .fbkR').nth(2).getByText('Kopieren').click(); await q.waitForTimeout(150); const cb=await q.evaluate(()=>navigator.clipboard.readText()); ok('Kopieren: Text und Angaben, ohne E-Mail', /^Idee von Berta, .+\n\nBitte 1 Ruderboot[^]+\n\nVersion: /.test(cb) && !/@/.test(cb), cb);
 await q.locator('#fbkL .fbkR').nth(0).getByText('Erledigt').click(); await q.waitForTimeout(400); s=await P(); ok('erledigt: aus „Offen“ raus', s.n===2 && /Offen \(2\)Erledigt \(1\)/.test(s.tabs), s);
 await q.click('#fbkF [data-f=erledigt]'); s=await P(); ok('Reiter Erledigt', s.n===1 && /^Die Sonneninsel/.test(s.t[0]), s); await q.locator('#fbkL .fbkR').getByText('Wieder öffnen').click(); await q.waitForTimeout(400); await q.click('#fbkF [data-f=offen]'); s=await P(); ok('wieder geöffnet', s.n===3, s);
 const del=q.locator('#fbkL .fbkR').nth(0).locator('button').nth(2); await del.click(); await q.waitForTimeout(150); ok('Löschen fragt erst nach', DB.rows.length===3 && /Löschen\?/.test(await del.textContent())); await del.click(); await q.waitForTimeout(400); s=await P(); ok('gelöscht', DB.rows.length===2 && s.n===2, s);
 DB.rows.push({id:++DB.id, uid:'x', name:'Karl', email:'karl@test.de', kind:'fehler', body:'Neue Meldung', info:'kaputt', created_at:new Date(Date.now()+2e4).toISOString(), read_at:null, done_at:null}); await q.click('#fbkSum'); await q.evaluate(()=>{ ACC.hide(); $('bMenu').onclick(); }); await q.waitForTimeout(400); ok('Menü während der Fahrt: neue Meldung wird gezählt', /📬 1/.test(await txt(q,'accBtn')), await txt(q,'accBtn'));
 await set(q); ok('Admin hat das Formular auch', await nav(q)); await q.evaluate(()=>ACC.logout()); await q.waitForTimeout(400); ok('abgemeldet: Postfach leer', await q.evaluate(()=>FBK.items===null && $('accFbk').style.display==='none' && !/📬/.test($('accBtn').textContent))); await A.ctx.close();

 // 3) Handygröße
 const H=await mk(390,780), h=H.p; await go(h); await login(h,'berta@test.de'); await set(h); await h.click('#fbkNav'); await h.fill('#fbkT','Am See ruckelt es kurz.'); await h.waitForTimeout(150); const W=await h.evaluate(()=>{ const c=document.querySelector('#menu .card'), g=$('fbkGo'); g.scrollIntoView({block:'center'}); const r=g.getBoundingClientRect(); return {over:c.scrollWidth-c.clientWidth, hit:document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===g}; }); ok('Handy: nichts ragt heraus, Abschicken antippbar', W.over<=0 && W.hit, W); await shot(h,'5_handy'); await H.ctx.close();
 ok('keine Seitenfehler', !errs.length, errs); console.log(res.join('\n')); await b.close(); process.exit(res.some(x=>/^FEHLER/.test(x))?1:0); })().catch(e=>{ console.log(res.join('\n')); console.error(e); process.exit(1); });
