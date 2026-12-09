// 0.161.0: Kamera auf Spaziergänger (__C2.k='spz'), Katze ('kat') oder Haltestellen-Grüppchen ('grp'): window.__C2={k, i, r, h, a, ty, shot, wait}
(()=>{ const C=window.__C2||{}; let q=null, yaw=0, info={};
 if (C.k==='spz'){ const w=SPZ.list[C.i||0], W=w&&(w.kind?w.m[0].W:w.fig.W); if (!W) return {fehler:'kein spz', n:SPZ.list.length, art:w&&w.kind}; q=W.G.position.clone(); yaw=W.G.rotation.y; info=w.kind?{art:w.kind, n:w.m.length}:{dog:w.dog.st, poop:w.poop&&w.poop.st, ds:+(w.ds-w.s).toFixed(2)}; }
 if (C.k==='cyr'){ const c=CYR.list[C.i||0]; if (!c||!c.g) return {fehler:'kein radler', n:CYR.list.length}; q=c.g.position.clone(); yaw=c.g.rotation.y; info={v:c.v, dir:c.dir}; }
 if (C.k==='kat'){ const c=KAT.list[C.i||0]; if (!c) return {fehler:'keine katze', n:KAT.list.length}; q=c.o.position.clone(); yaw=c.o.rotation.y; info={mode:c.mode, y:+(c.o.position.y-groundAt(c.o.position.x,c.o.position.z)).toFixed(2)}; }
 if (C.k==='grp'){ const g=ALT.grp[C.i||0]; if (!g) return {fehler:'keine gruppe', stops:(ALT.stops||[]).length}; q=new THREE.Vector3(g.c[0], groundAt(g.c[0],g.c[1]), g.c[1]); yaw=Math.atan2(g.s.nx,g.s.nz)+Math.PI; info={n:g.m.length, an:g.m.filter(m=>m.W).length}; }
 const a=yaw+(C.a||0), r=C.r||4; window._camFix=[q.x+Math.sin(a)*r, q.y+(C.h||1.6), q.z+Math.cos(a)*r, q.x, q.y+(C.ty||0.7), q.z]; return Object.assign({shot:C.shot, wait:C.wait||5}, info); })()
