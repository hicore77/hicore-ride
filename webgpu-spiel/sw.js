/* Hicore Ride Service Worker (0.192.0): Welt-Dateien dauerhaft im Cache Storage, damit der zweite Start nichts mehr herunterlädt.
   Regeln (kein Ausliefern alter Spielversionen):
   - Nur Dateien, deren Adresse einen Inhalts-Hash trägt (?h=8 Hex-Zeichen, erzeugt von build_gpu.py), kommen aus dem Cache.
     Ändert sich eine Datei, ändert sich ihr Hash und damit die Adresse: sie wird neu geladen, die alte Fassung derselben Datei gelöscht.
   - Die Spielseite selbst (index.html) wird immer beim Server nachgefragt (If-None-Match/ETag). Nur bei 304 „unverändert“ kommt sie
     aus dem Cache, ohne Netz ganz ohne Verbindung auch die zuletzt geladene Fassung.
   - Alles andere (Supabase, Wetter, Handy-Seite, Ruderwelt, Dateien ohne Hash) geht unverändert an den Browser.
   Abschalten: Seite mit ?nosw=1 öffnen (meldet ab und löscht den Cache). */
const SWV='0.193.1', CN='hr-dat-2', CP='hr-page-1';
const HRE=/[?&]h=[0-9a-f]{8}(&|$)/;
/* 0.193.1 Inhalt prüfen, bevor er dauerhaft gespeichert wird: md5 der Datei muss zum ?h= passen (build_gpu.py/Kachel-Werkzeuge nehmen md5[:8]).
   Während GitHub Pages eine neue Version ausrollt, kann der Server kurz die alte Datei unter der neuen Adresse liefern; die darf nie im Dauer-Cache landen. */
function md5hex(u8){ const K=new Int32Array(64), S=[7,12,17,22,5,9,14,20,4,11,16,23,6,10,15,21]; for (let i=0;i<64;i++) K[i]=(Math.abs(Math.sin(i+1))*4294967296)|0;
  const n=u8.length, nb=((n+8)>>>6)+1, M=new Int32Array(nb*16); for (let i=0;i<n;i++) M[i>>2]|=u8[i]<<((i%4)*8); M[n>>2]|=0x80<<((n%4)*8); M[nb*16-2]=(n*8)|0; M[nb*16-1]=Math.floor(n/536870912)|0;
  let a0=0x67452301, b0=0xefcdab89|0, c0=0x98badcfe|0, d0=0x10325476;
  for (let o=0;o<M.length;o+=16){ let A=a0,B=b0,C=c0,D=d0;
    for (let i=0;i<64;i++){ let F,g; if (i<16){ F=(B&C)|(~B&D); g=i; } else if (i<32){ F=(D&B)|(~D&C); g=(5*i+1)&15; } else if (i<48){ F=B^C^D; g=(3*i+5)&15; } else { F=C^(B|~D); g=(7*i)&15; }
      const s=S[(i>>4)*4+(i&3)], x=(A+F+K[i]+M[o+g])|0; A=D; D=C; C=B; B=(B+((x<<s)|(x>>>(32-s))))|0; }
    a0=(a0+A)|0; b0=(b0+B)|0; c0=(c0+C)|0; d0=(d0+D)|0; }
  let h=''; for (const v of [a0,b0,c0,d0]) for (let i=0;i<4;i++) h+=((v>>>(i*8))&255).toString(16).padStart(2,'0'); return h; }
let idx=null;   // Pfad -> Adresse im Cache (je Datei nur die neueste Fassung)
const ev=[];    // [Zeit ms, Treffer 1/0, Bytes, Art] für das Ladeprotokoll
const log=(hit,by,k)=>{ ev.push([Date.now(),hit,by,k]); if (ev.length>6000) ev.splice(0,1000); };
self.addEventListener('install',e=>{ self.skipWaiting(); });
self.addEventListener('activate',e=>{ e.waitUntil((async()=>{ for (const k of await caches.keys()) if (k.startsWith('hr-') && k!==CN && k!==CP) await caches.delete(k); await self.clients.claim(); })()); });
async function index(c){ if (idx) return idx; const m=new Map(); for (const r of await c.keys()){ const u=new URL(r.url); m.set(u.pathname,r.url); } return idx=m; }
async function hashed(req){
  const c=await caches.open(CN); let hit=null; try{ hit=await c.match(req.url,{ignoreVary:true}); }catch(e){}
  if (hit){ log(1,+(hit.headers.get('x-hr-len')||0),'d'); return hit; }
  const res=await fetch(req);
  if (res.ok && res.status===200 && res.type==='basic'){
    const put=(async()=>{ try{ const b=await res.clone().blob(); const want=(new URL(req.url).search.match(/[?&]h=([0-9a-f]{8})/)||[])[1]; if (md5hex(new Uint8Array(await b.arrayBuffer())).slice(0,8)!==want){ log(0,b.size,'x'); return; } const h=new Headers(res.headers); h.set('x-hr-len',String(b.size)); h.delete('content-encoding'); h.delete('content-length');
        await c.put(req.url,new Response(b,{status:200,statusText:'OK',headers:h})); log(0,b.size,'d');
        const I=await index(c), p=new URL(req.url).pathname, old=I.get(p); I.set(p,req.url); if (old && old!==req.url) await c.delete(old,{ignoreVary:true}); }catch(e){ log(0,0,'f'); } })();
    return [res,put]; }
  return res; }
async function page(req){
  const c=await caches.open(CP), key=new URL('index.html',self.registration.scope).href; let old=null; try{ old=await c.match(key); }catch(e){}
  const et=old&&old.headers.get('etag'); const h=new Headers(); if (et) h.set('If-None-Match',et);
  let res; try{ res=await fetch(new Request(req.url,{headers:h,cache:'no-store',credentials:'same-origin',redirect:'follow'})); }
  catch(e){ if (old){ log(1,+(old.headers.get('x-hr-len')||0),'p'); return old; } throw e; }
  if (res.status===304 && old){ log(1,+(old.headers.get('x-hr-len')||0),'p'); return old; }
  if (res.ok && res.status===200 && res.type==='basic' && res.headers.get('etag')){
    const put=(async()=>{ try{ const b=await res.clone().blob(); const hh=new Headers(res.headers); hh.set('x-hr-len',String(b.size)); hh.delete('content-encoding'); hh.delete('content-length');
        await c.put(key,new Response(b,{status:200,statusText:'OK',headers:hh})); log(0,b.size,'p'); }catch(e){} })();
    return [res,put]; }
  return res; }
self.addEventListener('fetch',e=>{
  const req=e.request; if (req.method!=='GET' || req.headers.has('range')) return;
  const u=new URL(req.url); if (u.origin!==self.location.origin) return;
  const sc=new URL(self.registration.scope).pathname; if (!u.pathname.startsWith(sc)) return;
  const rel=u.pathname.slice(sc.length);
  let job=null;
  if (req.mode==='navigate'){ if ((rel==='' || rel==='index.html') && !/[?&]nosw=1/.test(u.search)) job=page(req); }
  else if (HRE.test(u.search) && (rel.startsWith('data/') || rel.startsWith('props/') || rel.startsWith('figuren/'))) job=hashed(req);
  if (!job) return;
  e.respondWith(job.then(r=>{ if (Array.isArray(r)){ e.waitUntil(r[1]); return r[0]; } return r; }).catch(()=>fetch(req)));
});
self.addEventListener('message',e=>{ const d=e.data||{}, p=e.ports&&e.ports[0]; if (!p) return;
  if (d.t==='ev') p.postMessage({v:SWV, ev:ev.filter(x=>x[0]>=(d.since||0))});
  else if (d.t==='usage') (async()=>{ let n=0, by=0; try{ const c=await caches.open(CN); for (const r of await c.keys()){ n++; const m=await c.match(r); by+=+(m&&m.headers.get('x-hr-len')||0); } }catch(e){} p.postMessage({v:SWV,n,by}); })();
  else if (d.t==='clear') (async()=>{ for (const k of await caches.keys()) if (k.startsWith('hr-')) await caches.delete(k); idx=null; p.postMessage({ok:1}); })();
});
