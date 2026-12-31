// 0.484.0 Kamerawechsel: Lenker, Hände und Körper der Figur kommen zurück (lenkAlt true, char 1, hand 1, near/fov wie vorher)
(async()=>{ const out={imgs:{}}, w=ms=>new Promise(r=>setTimeout(r,ms)), nm=(window.__PN||'w')+'k'; const step=async(n,v)=>{ for (let i=0;i<n;i++){ S.speed=meP.v=v; __STEP(1); await w(50); } };
 const st=()=>{ const K=ICH.lk, G=me.glb._gh, r={cam:camMode, sicht:!!ICH.sicht, szene:!!(ICH.g&&ICH.g.parent), lenkNeu:!!(K&&K.neu.parent), lenkAlt:K?K.alt.geometry===K.g0:null, hand:G?Object.keys(G).map(s=>G[s].g.layers.mask):0, near:+camera.near.toFixed(2), fov:camera.fov, lk:K?K.b===me.bikeG:null, typ:me.type}; me.glb.root.traverse(o=>{ if (o.name==='char1') r.char=o.layers.mask; }); return r; };
 out.z=[]; camMode=4; snapCam=true; await step(3,8); out.z.push(st()); for (const c of [0,1,2,3,4,0]){ camMode=c; snapCam=true; await step(3,8); out.z.push(st()); if (c===0||c===1) out.imgs[nm+'c'+c+out.z.length]=__pic(0.88); }
 return out; })()
