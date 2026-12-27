(()=>{ const D=gnRG(), inR=new Set(); for (const r of RD_DEF.sax){ const l=rdgBuild(r.wp||r.w||r.p||r.pts||r.wps, r.b||'road'); if (l) for (const x of l) inR.add(x.e); }
 const K=rdgComp('gravel'); const out=[]; D.edges.forEach((E,i)=>{ const big=K.lab[E.a]===K.big||K.lab[E.b]===K.big; const p=[]; let lx=1e9,lz=1e9; E.P.forEach((q,j)=>{ if (Math.hypot(q.x-lx,q.z-lz)>4||j===E.P.length-1){ p.push(Math.round(q.x*4)/4,Math.round(q.z*4)/4); lx=q.x; lz=q.z; } }); out.push([inR.has(i)?2:big?1:0, E.kind, +(E.w||3).toFixed(1), p]); });
 return JSON.stringify(out); })()
