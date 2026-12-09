/* 0.153.0: gnNear mit kachelweisem Regionsraster (shLazy) gegen volles Raster wie bisher (alle Kanten in Reihenfolge). In sitzung.js laufen lassen. Erwartet diff 0. */
(()=>{ const d=GN.d; if (!d || !d.sh || !d.sh.rc) return {fehler:'kein shLazy'}; const SC=40, full=new Map();
 d.edges.forEach(E=>{ for (let i=0;i<E.P.length-1;i++){ const a=E.P[i], b=E.P[i+1]; for (let x=Math.floor(Math.min(a.x,b.x)/SC);x<=Math.floor(Math.max(a.x,b.x)/SC);x++) for (let z=Math.floor(Math.min(a.z,b.z)/SC);z<=Math.floor(Math.max(a.z,b.z)/SC);z++){ const kk=hashKey(x,z); let l=full.get(kk); if(!l) full.set(kk,l=[]); l.push(E.k,i); } } });
 let seed=11; const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647; const Q=[]; for (let t=0;t<6000;t++){ const E=d.edges[Math.floor(rnd()*d.edges.length)]; const q=E.P[Math.floor(rnd()*E.P.length)]; Q.push([q.x+(rnd()-0.5)*120, q.z+(rnd()-0.5)*120, [40,80,20][t%3]]); }
 const A=Q.map(([x,z,R])=>gnNear(x,z,R)); const L=d.sh; d.sh=full; const B=Q.map(([x,z,R])=>gnNear(x,z,R)); d.sh=L;
 let diff=0, hit=0, ex=null; for (let t=0;t<Q.length;t++){ if (A[t].k>=0) hit++; if (A[t].k!==B[t].k || A[t].i!==B[t].i || Math.abs(A[t].d-B[t].d)>1e-9 || Math.abs(A[t].y-B[t].y)>1e-9){ diff++; if (!ex) ex=[Q[t],A[t],B[t]]; } }
 let fc=0; full.forEach(l=>fc+=l.length/2); let bc=0; L.base.forEach(l=>bc+=l.length/2); let rcn=0; L.rc.forEach(l=>rcn+=l.length/2);
 return {n:Q.length, hit, diff, ex, tiles:L.tl.size, fullEntries:fc, baseEntries:bc, lazyEntries:rcn}; })()
