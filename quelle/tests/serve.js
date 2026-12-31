// Liefert quelle/gpu direkt aus dem Dateisystem an Playwright (ohne eigenen HTTP-Server): page.route auf http://127.0.0.1:8765/
const fs=require('fs'), path=require('path');
const ROOT=process.env.ROOT||path.join(__dirname,'..','gpu');
const T={'.html':'text/html','.css':'text/css','.woff2':'font/woff2','.webmanifest':'application/manifest+json','.js':'application/javascript','.jpg':'image/jpeg','.png':'image/png','.glb':'model/gltf-binary','.mp3':'audio/mpeg','.json':'application/json','.webp':'image/webp'};
// 0.352.0: Zittau-Daten kommen erst mit der Wahl der Welt. Tests, die buildWorld direkt aufrufen oder Zittau-Daten im Menü lesen, bekommen sie wie früher schon im Seitenkopf (ZGS=0/1 erzwingt)
const zgs=()=>{ if (process.env.ZGS) return process.env.ZGS==='1'; try{ return /buildWorld\(|ZGNET|gnData|gnRG|rdZ|ZGKC/.test(fs.readFileSync(process.argv[1],'utf8')); }catch(e){ return false; } };
module.exports=async function(ctx){ if (zgs()) await ctx.addInitScript(()=>{ window.ZG_SOFORT=1; });
 await ctx.route('http://127.0.0.1:8765/**', async r=>{ const u=new URL(r.request().url()); let f=path.join(ROOT, decodeURIComponent(u.pathname)); if (f.endsWith('/')) f+='index.html'; if (process.env.HTML && f===path.join(ROOT,'index.html')) return r.fulfill({status:200, contentType:'text/html', body:fs.readFileSync(process.env.HTML)});   /* andere Spielversion mit denselben Daten, z. B. git show origin/main:webgpu-spiel/index.html > /tmp/alt.html */
  if (!f.startsWith(ROOT) || !fs.existsSync(f)){ if (process.env.LOG404) console.log('404', u.pathname); return r.fulfill({status:404,body:'nf'}); } if (0) return r.fulfill({status:404,body:'nf'}); r.fulfill({status:200, contentType:T[path.extname(f)]||'application/octet-stream', body:fs.readFileSync(f)}); }); };
