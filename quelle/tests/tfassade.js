// 0.44.0: Fassaden-Atlas (Hausbaukasten) als Bild speichern, z. B. um neue Zellen anzusehen. Aufruf: OUT=/pfad/atlas.png node tfassade.js
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const p=await (await b.newContext({viewport:{width:640,height:360}})).newPage(); await serve(p);
 const errs=[]; p.on('pageerror',e=>errs.push(e.message.slice(0,200)));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; }); await p.waitForTimeout(3000);
 const d=await p.evaluate(()=>{ const t=facadeTextures().atlasFn(); const c=t.image; return c.toDataURL('image/png'); });
 fs.writeFileSync(process.env.OUT||'atlas.png', Buffer.from(d.split(',')[1],'base64')); console.log(errs.join('\n')||'keine Seitenfehler'); await b.close(); })();
