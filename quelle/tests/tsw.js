// 0.192.0 Service Worker / Dauer-Cache: drei Starts mit demselben Browserprofil gegen einen echten HTTP-Server (ETag, max-age wie GitHub Pages).
// Lauf 1 = erster Start (alles aus dem Netz), Lauf 2 = zweiter Start (Browser-HTTP-Cache geleert, Welt-Dateien müssen aus dem Dauer-Cache kommen),
// Lauf 3 = „halber Pages-Deploy“ (UPD=1: zittau.js geändert, index.html nennt einen Hash, der nicht zum Inhalt passt): Datei wird geliefert, aber NICHT im Dauer-Cache gespeichert (md5-Prüfung, 0.193.1).
// Server: ROOT=/tmp/site PORT=8766 node tswserver.js (Seite unter /hicore-ride/webgpu-spiel/). Aufruf: W=dolo node tsw.js
const {chromium}=require('playwright'); const fs=require('fs');
const BASE=process.env.BASE||'http://127.0.0.1:8766/hicore-ride/webgpu-spiel/', SITE=process.env.SITE||'/tmp/site/webgpu-spiel/', W=process.env.W||'dolo', PROF=process.env.PROF||'/tmp/swt/prof';
const get=u=>new Promise(r=>require('http').get(u,s=>{ let d=''; s.on('data',c=>d+=c); s.on('end',()=>r(d)); }));
async function run(n){ await get('http://127.0.0.1:8766/_reset');
  const ctx=await chromium.launchPersistentContext(PROF,{args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'],viewport:{width:480,height:270}});
  const p=ctx.pages()[0]||await ctx.newPage(); const cdp=await ctx.newCDPSession(p); await cdp.send('Network.clearBrowserCache');
  await p.addInitScript('window.SHOW_ADMIN=1'); const errs=[]; p.on('pageerror',e=>errs.push(e.message.slice(0,160)));
  const t0=Date.now(); await p.goto(BASE+'index.html?gl=1&sw=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:600000}); const tm=Date.now()-t0;
  await p.waitForFunction(()=>navigator.serviceWorker && navigator.serviceWorker.controller,null,{timeout:60000}).catch(()=>{});
  await p.waitForTimeout(+(process.env.MENU||8)*1000);
  const a=Date.now(); await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; $('bSim').click(); },W); await p.waitForFunction(()=>S.running,null,{timeout:1500000}); const tw=Date.now()-a;
  await p.waitForTimeout(6000); await p.evaluate(()=>SWC.pull()); await p.waitForTimeout(500);
  const box=await p.evaluate(()=>{ const e=document.getElementById('ldpBox'); return e?e.innerText:'(kein Kasten)'; });
  const info=await p.evaluate(async()=>({st:SWC.st, ctl:!!(navigator.serviceWorker&&navigator.serviceWorker.controller), test:window.__SWTEST||0, keys:(await (await caches.open('hr-dat-2')).keys()).map(r=>r.url.replace(/^.*webgpu-spiel\//,''))}));
  const L=JSON.parse(await get('http://127.0.0.1:8766/_log')); const by=L.reduce((s,e)=>s+e[2],0), n200=L.filter(e=>e[1]===200), n304=L.filter(e=>e[1]===304);
  console.log(`\n=== Lauf ${n}: Menü ${(tm/1000).toFixed(1)} s, Weltstart ${(tw/1000).toFixed(1)} s, Server ${n200.length}×200 (${(by/1048576).toFixed(1)} MB), ${n304.length}×304`);
  console.log('SW', JSON.stringify({st:info.st, ctl:info.ctl, test:info.test, cacheEintraege:info.keys.length}));
  console.log('vom Server (200):', n200.map(e=>e[0].replace('/hicore-ride/webgpu-spiel/','')+' '+(e[2]/1048576).toFixed(2)).slice(0,40).join(' | '));
  if (n304.length) console.log('304:', n304.map(e=>e[0].replace('/hicore-ride/webgpu-spiel/','')).join(' | '));
  const zs=info.keys.filter(k=>k.startsWith('data/zittau.js')); console.log('zittau.js im Cache:', zs.join(', '));
  console.log(box.split('\n').filter(l=>/Version|Dauer|Gesamt|Warten|Welt bauen|geladen/.test(l)).join('\n'));
  if (errs.length) console.log('FEHLER', errs.slice(0,5).join(' / ')); await ctx.close(); }
(async()=>{ fs.rmSync(PROF,{recursive:true,force:true});
  await run(1); await run(2);
  if (process.env.UPD!=='0'){ const ix=SITE+'index.html', h=fs.readFileSync(ix,'utf8'), m=h.match(/data\/zittau\.js\?h=([0-9a-f]{8})/); fs.appendFileSync(SITE+'data/zittau.js','\nwindow.__SWTEST=1;\n');
    fs.writeFileSync(ix,h.replace(m[0],'data/zittau.js?h=5e5e5e5e')); console.log('\n(Update: zittau.js geändert, Hash '+m[1]+' → 5e5e5e5e)'); await run(3); }
})();
