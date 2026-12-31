// 0.559.0 Handy-Seite installierbar? Manifest, Icons, Chromes eigene Prüfung, iOS-Fall ohne Manifest, gemerkter Code, Service Worker. OUT=Ordner für Bilder
const {chromium}=require('playwright'); const http=require('http'), fs=require('fs'), path=require('path');
const ROOT=process.env.ROOT||path.join(__dirname,'..','gpu'); const T={'.html':'text/html','.css':'text/css','.woff2':'font/woff2','.js':'application/javascript','.png':'image/png','.webmanifest':'application/manifest+json'};
const FAKE=fs.readFileSync(path.join(process.env.TESTS||__dirname,'fake_supabase.js'),'utf8');
const srv=http.createServer((q,r)=>{ const u=new URL(q.url,'http://x'); let f=path.join(ROOT,decodeURIComponent(u.pathname)); if (f.endsWith('/')) f+='index.html'; if (/supabase\.js$/.test(f)){ r.writeHead(200,{'content-type':T['.js']}); return r.end(FAKE); }
  if (!f.startsWith(ROOT)||!fs.existsSync(f)){ r.writeHead(404); return r.end(); } r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'}); r.end(fs.readFileSync(f)); });
(async()=>{ await new Promise(z=>srv.listen(0,'127.0.0.1',z)); const B='http://127.0.0.1:'+srv.address().port; const res=[]; const ok=(n,c,x)=>res.push((c?'OK     ':'FEHLER ')+n+(x!==undefined?' · '+JSON.stringify(x):''));
 const b=await chromium.launch({channel:'chromium'}); const ctx=await chromium.launchPersistentContext(fs.mkdtempSync(path.join(require('os').tmpdir(),'inst-')),{channel:'chromium', viewport:{width:393,height:780},isMobile:true,hasTouch:true,userAgent:'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0 Mobile Safari/537.36'}); const errs=[];
 const p=await ctx.newPage(); p.on('pageerror',e=>errs.push(e.message)); await p.goto(B+'/handy/?c=DCEV87'); await p.waitForTimeout(1500);
 const c=await ctx.newCDPSession(p); const m=await c.send('Page.getAppManifest'); ok('Manifest gelesen, ohne Fehler', !!m.data && !m.errors.length, m.errors);
 const i=await c.send('Page.getInstallabilityErrors'); ok('Chrome: installierbar', !i.installabilityErrors.length, i.installabilityErrors);
 const M=JSON.parse(m.data); for (const x of M.icons){ const im=await p.evaluate(async s=>{ const i=new Image(); i.src=s; await i.decode(); return i.naturalWidth; }, x.src); ok('Icon '+x.src, im===+x.sizes.split('x')[0], im); }
 ok('Adresse liegt im Bereich der App', new URL(p.url()).pathname.startsWith(new URL(M.scope,B+'/handy/').pathname), p.url());
 ok('Service Worker aktiv', await p.evaluate(async()=>!!(await navigator.serviceWorker.ready).active));
 await p.reload(); await p.waitForTimeout(800); await ctx.setOffline(true); await p.goto(B+'/handy/index.html').catch(()=>{}); await p.waitForTimeout(500); ok('Öffnet ohne Netz, Code gemerkt', await p.evaluate(()=>H.code==='DCEV87' && getComputedStyle(document.querySelector('.scr')).display==='grid'), await p.evaluate(()=>H.code+' '+document.getElementById('stT').textContent)); await ctx.setOffline(false);
 const e0=errs.length; await p.goto(B+'/handy/login.html?c=X').catch(()=>{}); await p.waitForTimeout(300); errs.length=e0; /* der Supabase-Ersatz kennt keine Anmeldung */ ok('login.html unberührt', /login\.html/.test(p.url()));
 // iOS: navigator.standalone vorhanden
 for (const [n,sa] of [['Safari',false],['Home-Bildschirm-App',true]]){ const cx=await b.newContext({viewport:{width:390,height:sa?844:664}}); await cx.addInitScript(sa=>{ Object.defineProperty(navigator,'standalone',{value:sa,configurable:true}); if (sa) localStorage.setItem('hicoreHandy.code','NEUER2'); },sa);
  const q=await cx.newPage(); q.on('pageerror',e=>errs.push('iOS '+e.message)); await q.goto(B+'/handy/index.html?c=ALTER2'); await q.waitForTimeout(500);
  const s=await q.evaluate(()=>({mf:document.querySelectorAll('link[rel=manifest]').length, inst:getComputedStyle(document.getElementById('inst')).display, code:H.code, url:location.search}));
  ok('iOS '+n, s.mf===0 && s.inst===(sa?'none':'flex') && s.code===(sa?'NEUER2':'ALTER2'), s);
  if (!sa){ if (process.env.OUT) await q.screenshot({path:process.env.OUT+'/ios1.png'}); await q.click('#instGo'); if (process.env.OUT) await q.screenshot({path:process.env.OUT+'/ios2.png'}); await q.click('#iosX'); await q.click('#instNo'); await q.reload(); await q.waitForTimeout(300); ok('Knopf bleibt weg nach ✕', await q.evaluate(()=>getComputedStyle(document.getElementById('inst')).display==='none')); } }
 console.log(res.join('\n')); console.log(errs.length?errs.join('\n'):'keine Seitenfehler'); await ctx.close(); await b.close(); srv.close(); process.exit(0); })();
