// 0.162.1 Radweg-Inseln: je Rad die Teilnetze mit Radkanten außerhalb des großen Netzes. OUT: /tmp/rad_inseln.json wird per Rückgabe geschrieben (Knoten der Insel + Knoten des großen Netzes).
(()=>{ const o={}; try{ const D=gnRG(); o.typ={};
  for (const b of ['road','gravel','mtb']){ const A=rdgAdj(b), K=rdgComp(b); const isl=new Map();
    D.edges.forEach(E=>{ if (!isRadE(E) || !(A[E.a]||[]).includes(E.k)) return; const l=K.lab[E.a]; if (l===K.big) return; let I=isl.get(l); if (!I){ I={m:0,n:new Set()}; isl.set(l,I); } I.m+=E.len; I.n.add(E.a); I.n.add(E.b); });
    o.typ[b]=[...isl.values()].map(I=>({m:Math.round(I.m), n:[...I.n].map(i=>[Math.round(D.nodes[i].x),Math.round(D.nodes[i].z)])}));
    if (b==='mtb'){ const big=[]; D.nodes.forEach((N,i)=>{ if (K.lab[i]===K.big && (A[i]||[]).length) big.push([Math.round(N.x),Math.round(N.z)]); }); o.big=big; } }
 }catch(e){ o.fehler=String(e.stack).slice(0,900); } return o; })()
