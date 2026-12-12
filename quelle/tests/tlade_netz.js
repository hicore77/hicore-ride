// 0.228.0 wie tlade.js, dazu BW=Mbit/s: alle Dateien teilen sich eine Leitung dieser Breite (erster Start ohne Cache nachstellen)
// Ladeprotokoll: welche Dateien werden wann geladen (Menü / Weltstart), Bytes je Phase und Datei.
// Aufruf: W=insel node tlade.js   (ROOT=Pfad zu webgpu-spiel oder quelle/gpu; MENU=s Wartezeit im Menü; QS Zusatz)
const {chromium}=require('playwright'); const fs=require('fs'), path=require('path');
const ROOT=process.env.ROOT||path.join(__dirname,'..','gpu');
const T={'.html':'text/html','.js':'application/javascript','.jpg':'image/jpeg','.png':'image/png','.glb':'model/gltf-binary','.mp3':'audio/mpeg','.json':'application/json','.webp':'image/webp','.wasm':'application/wasm'};
/* BW=Mbit/s: Leitung nachstellen (Gesamtbandbreite, gzip-Anteil grob 0,8 für js/glb/bin) */
const BWM=+(process.env.BW||0); let busy=0; const bw=async n=>{ if (!BWM) return; const now=Date.now(); const dur=n*8/(BWM*1e6)*1000; busy=Math.max(busy,now)+dur; const w=busy-now; if (w>0) await new Promise(r=>setTimeout(r,w)); };
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); let phase='menu'; const L=[]; const t0=Date.now();
 await ctx.route('http://127.0.0.1:8765/**', async r=>{ const u=new URL(r.request().url()); let f=path.join(ROOT, decodeURIComponent(u.pathname)); if (f.endsWith('/')) f+='index.html';
   if (!fs.existsSync(f)) { L.push({ph:phase,f:u.pathname,by:0,t:Date.now()-t0,nf:1}); return r.fulfill({status:404,body:'nf'}); }
   const body=fs.readFileSync(f); await bw(body.length); L.push({ph:phase,f:u.pathname.replace(/^\/(data\/)?/,''),by:body.length,t:Date.now()-t0}); r.fulfill({status:200,contentType:T[path.extname(f)]||'application/octet-stream',body}); });
 ctx.on('request',q=>{ if (!q.url().startsWith('http://127.0.0.1')) L.push({ph:phase,f:'EXT '+q.url().slice(0,90),by:0,t:Date.now()-t0}); });
 const p=await ctx.newPage(); if (process.env.PRE) await p.addInitScript(process.env.PRE); const errs=[]; p.on('pageerror',e=>errs.push('PE '+(e.message).slice(0,200))); p.on('console',m=>{ if (/Prop|error/i.test(m.type()+m.text()) && m.type()!=='log') errs.push(m.type()+' '+m.text().slice(0,200)); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||''));
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:600000}); const tm=Date.now()-t0;
 if (process.env.SEL) await p.evaluate(w=>{ selWorld=w; renderWorlds(); },process.env.SEL); await p.waitForTimeout(+(process.env.MENU||20)*1000);
 const W=process.env.W; let tw=0;
 if (W){ phase='start:'+W; const a=Date.now(); await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; $('bSim').click(); },W);
   await p.waitForFunction(()=>S.running,null,{timeout:1500000}); tw=Date.now()-a; phase='fahrt'; console.log('LOADT', JSON.stringify(await p.evaluate(()=>{ const L=window.LOADT||{}; const o={}; for (const k in L) o[k]=typeof L[k]==='number'?Math.round(L[k]):L[k]; return o; }))); await p.waitForTimeout(+(process.env.RIDE||10)*1000); console.log('PROP_LIB', await p.evaluate(()=>Object.keys(PROP_LIB).length)); console.log('LDP-Kasten:\n'+await p.evaluate(()=>{ const e=document.getElementById('ldpBox'); return e?e.innerText:'(keiner)'; })); }
 const sum={}; L.forEach(e=>{ sum[e.ph]=(sum[e.ph]||0)+e.by; });
 console.log('Menü bereit nach', (tm/1000).toFixed(1),'s; Weltstart', (tw/1000).toFixed(1),'s');
 for (const k in sum) console.log('PHASE', k, (sum[k]/1048576).toFixed(2),'MB', L.filter(e=>e.ph===k).length,'Dateien');
 const MIN=+(process.env.MINKB||50)*1024;
 L.filter(e=>e.by>=MIN||e.f.startsWith('EXT')||e.nf).sort((a,b)=>a.ph<b.ph?-1:a.ph>b.ph?1:b.by-a.by).forEach(e=>console.log(e.ph.padEnd(12), (e.by/1048576).toFixed(2).padStart(6), e.f.slice(0,100)));
 if (process.env.OUT) fs.writeFileSync(process.env.OUT, JSON.stringify(L));
 console.log(errs.slice(0,5).join('\n')); await b.close(); })();
