/* Handy-App (0.559.0): damit Chrome den Installieren-Knopf in der Seite anbietet und die App auch ohne Netz aufgeht.
   Immer zuerst das Netz, der Cache nur als Rückfall: nie eine alte Fassung, solange Netz da ist. login.html und strava.html bleiben unberührt.
   Cache-Name bewusst ohne „hr-“: den Vorsatz räumt der Service Worker des Spiels auf. */
const CN='handy-7', F=['index.html','design.css','design.js','supabase.js','manifest.webmanifest','logo-192.png',...['barlow-condensed-latin-500','barlow-condensed-latin-600','barlow-condensed-latin-700','overpass-latin-600','overpass-latin-700','overpass-latin-800'].map(f=>'schrift/'+f+'.woff2')];
self.addEventListener('install',e=>{ self.skipWaiting(); e.waitUntil(caches.open(CN).then(c=>c.addAll(F)).catch(()=>{})); });
self.addEventListener('activate',e=>{ e.waitUntil((async()=>{ for (const k of await caches.keys()) if (k.startsWith('handy-') && k!==CN) await caches.delete(k); await self.clients.claim(); })()); });
self.addEventListener('fetch',e=>{ const r=e.request; if (r.method!=='GET') return; const u=new URL(r.url), sc=new URL(self.registration.scope).pathname;
  if (u.origin!==self.location.origin || !u.pathname.startsWith(sc)) return; const n=u.pathname.slice(sc.length)||'index.html'; if (!F.includes(n)) return;
  e.respondWith((async()=>{ const c=await caches.open(CN); try{ const a=await fetch(r); if (a.ok && a.type==='basic') e.waitUntil(c.put(n,a.clone()).catch(()=>{})); return a; }catch(x){ const h=await c.match(n); if (h) return h; throw x; } })()); });
