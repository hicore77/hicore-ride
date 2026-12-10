// Kleiner Pages-Nachbau: /hicore-ride/ -> ROOT, ETag + max-age=600, Zähler je Anfrage
const http=require('http'),fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=process.env.ROOT, PORT=+process.env.PORT||8766;
const T={'.html':'text/html','.js':'application/javascript','.jpg':'image/jpeg','.png':'image/png','.glb':'model/gltf-binary','.mp3':'audio/mpeg','.json':'application/json','.wasm':'application/wasm','.ktx2':'image/ktx2'};
let log=[]; const etc={};
http.createServer((q,r)=>{ const u=new URL(q.url,'http://x');
  if (u.pathname==='/_log'){ r.end(JSON.stringify(log)); return; } if (u.pathname==='/_reset'){ log=[]; r.end('ok'); return; }
  if (!u.pathname.startsWith('/hicore-ride/')){ r.statusCode=404; r.end(); return; }
  let f=path.join(ROOT,decodeURIComponent(u.pathname.slice(12))); if (f.endsWith('/')) f+='index.html';
  if (!fs.existsSync(f)||fs.statSync(f).isDirectory()){ r.statusCode=404; r.end('nf'); log.push([u.pathname,404,0]); return; }
  const st=fs.statSync(f), k=f+st.mtimeMs; let et=etc[k]; if (!et) et=etc[k]='"'+crypto.createHash('md5').update(fs.readFileSync(f)).digest('hex')+'"';
  r.setHeader('ETag',et); r.setHeader('Cache-Control','max-age=600'); r.setHeader('Content-Type',T[path.extname(f)]||'application/octet-stream');
  if (q.headers['if-none-match']===et){ r.statusCode=304; r.end(); log.push([u.pathname+u.search,304,0]); return; }
  const b=fs.readFileSync(f); log.push([u.pathname+u.search,200,b.length]); r.end(b);
}).listen(PORT,'127.0.0.1',()=>console.log('bereit',PORT));
