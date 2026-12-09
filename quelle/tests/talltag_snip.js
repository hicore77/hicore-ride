// 0.161.0 Alltag am Straßenrand: Schnipsel für sitzung.js (W=insel). Liefert Grundstücke mit Mensch/Tätigkeit/Tonne/Schaukel, Haltestellen, ALT.st.
// Bild: window.__ALT={lot:i, job:'fegen', cam:[du,dh,dv]} setzt Fahrer 40 m vor Grundstück i, schickt den Menschen raus mit Tätigkeit job und stellt die Kamera auf das Grundstück.
(()=>{ const A=window.__ALT; if (A){ const o=VLB.lots[A.lot], l=o.l, p=o.pp; window.ALT_JOB=A.job||null; if (A.kid) window.ALT_KID=1;
   if (A.d!=null) S.dist=A.d; else if (l.d!=null) S.dist=((l.d-40)%L+L)%L;
   if (p){ const T=VLB.t, k=Math.floor((T+p.s*600)/(120+p.s*120)); p.seen=k; p.out=true; p.J=null; p.jk=null; }
   const c=A.cam||[6,4,-6], [x,z]=vlaLW(l,c[0],c[2]), [tx,tz]=vlaLW(l,A.tu!=null?A.tu:0,A.tv!=null?A.tv:l.sb/2); window._camFix=[x,vlaGH(x,z)+c[1],z,tx,vlaGH(tx,tz)+0.9,tz];
   if (A.shot || A.wait) return {shot:A.shot||'/tmp/_alt_wait.jpg', wait:A.wait||60}; }
 const r={on:altOn(), mode:altMode(), st:ALT.st, nP:VLB.nP, nD:VLB.nD, stops:(ALT.stops||[]).length, grp:ALT.grp.map(g=>({n:g.m.length, an:g.m.filter(m=>m.W).length, x:Math.round(g.c[0]), z:Math.round(g.c[1])}))};
 r.lots=VLB.lots.map(o=>({i:o.i, d:o.l.d!=null?Math.round(o.l.d):null, sb:+o.l.sb.toFixed(1), W:+o.l.W.toFixed(1), zaun:o.l.st, hund:o.dog?o.dog.r.n+' '+o.dog.st:'', mensch:o.pp?(o.pp.W?'*':'')+(o.pp.J?o.pp.J.k+'/'+o.pp.J.ph:o.pp.mode):'', tonne:o.bin?(o.bin.out?'draussen':'drin'):'', kind:o.kid?(o.kid.W?'schaukelt':'leer'):''}));
 return r; })()
