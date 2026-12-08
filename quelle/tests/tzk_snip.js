/* 0.140.0 Prüfung Kachel-Verwalter: alle Kacheln zusammen ergeben dieselben Dreiecke wie der bisherige Gesamtbau (Reihenfolge egal).
   Aufruf in einer Sitzung (sitzung.js): Ergebnis {arten:{name:{alt,neu,gleich}}, ok}. Baut zum Vergleich alles einmal komplett. */
(()=>{ const R=v=>Math.round(v*1000);
 const key=(o)=>{ const m=o.material, g=o.geometry; return (o.name||'')+'|'+Object.keys(g.attributes).sort().join(',')+'|'+(g.index?'i':'n'); };   /* ohne Material: pbrApply tauscht Texturen/Farben im Spiel */
 let IGN=[]; const acc=(grp)=>{ const T={}; grp.updateMatrixWorld(true); grp.traverse(o=>{ if (!o.isMesh || !o.geometry) return; const g=o.geometry, k=key(o), A=Object.keys(g.attributes).sort().filter(n=>!IGN.includes(n)).map(n=>g.attributes[n]), ix=g.index?g.index.array:null, n=ix?ix.length:g.attributes.position.count;
   const e=o.matrixWorld.elements, P=g.attributes.position; let t=T[k]||(T[k]={n:0,h1:0,h2:0});
   const vh=(i)=>{ let h=2166136261>>>0; const x=P.getX(i), y=P.getY(i), z=P.getZ(i), wx=e[0]*x+e[4]*y+e[8]*z+e[12], wy=e[1]*x+e[5]*y+e[9]*z+e[13], wz=e[2]*x+e[6]*y+e[10]*z+e[14];
     for (const v of [wx,wy,wz]) h=Math.imul(h^R(v),16777619)>>>0; for (const a of A){ if (a===P) continue; for (let c=0;c<a.itemSize;c++) h=Math.imul(h^R(a.array[i*a.itemSize+c]),16777619)>>>0; } return h; };
   for (let q=0;q+2<n;q+=3){ const a=ix?ix[q]:q, b=ix?ix[q+1]:q+1, c=ix?ix[q+2]:q+2; let h=Math.imul(vh(a)^Math.imul(vh(b),31)^Math.imul(vh(c),961),2654435761)>>>0; t.n++; t.h1=(t.h1+h)>>>0; t.h2=(t.h2^Math.imul(h,40503))>>>0; } }); return T; };
 if (!ZK.kinds.length) return {fehler:'ZK nicht aktiv'};
 /* Vergleichsbau je Art wie vor dem Kachel-Verwalter */
 const REF={strassen:G=>{ const rmat=(t)=>new THREE.MeshLambertMaterial({map:t, vertexColors:true, side:THREE.DoubleSide, polygonOffset:true, polygonOffsetFactor:0, polygonOffsetUnits:-2}); const it=xrGen(G, asphaltTexture(), rmat, XR, null); while (!it.next().done); },
   bauten:G=>rbMerge(G, RB_GEO(terrainH)),
   markierung:G=>{ const sv=MK85.stat; window.OLD_ZKMK=1; try{ mk85Build(G); } finally{ window.OLD_ZKMK=0; MK85.stat=sv; } },
   wegbruecken:G=>{ window.OLD_ZKWB=1; try{ G.add(buildWayBridges()); } finally{ window.OLD_ZKWB=0; } },
   bahn:G=>{ const ch=ZSB.chunks.slice(); try{ ZSB.lines.forEach(l=>{ for (let c0=0;c0<l.P.length-1;c0+=36) ZSB._mkCh(l,c0,G); }); } finally{ ZSB.chunks=ch; } },
   seen:G=>{ const sv=SEEW.st; window.OLD_ZKSEE=1; try{ buildZgLakes(G); } finally{ window.OLD_ZKSEE=0; SEEW.st=sv; } }};
 /* Seen: Streichlänge f je See kommt im Kachelbau aus dem ganzen See (ohne Land-/Straßenprüfung), Normalen an Kachelrändern können abweichen */
 const IGNK={seen:['f','normal']};
 const out={}; let ok=true, zel=0;
 for (const K of ZK.kinds){ IGN=IGNK[K.name]||[]; zel+=K.cells.size; K.cells.forEach(c=>zkFree(c)); const sv=[K.rin,K.rout]; K.rin=K.rout=1e9; const others=ZK.kinds.filter(q=>q!==K), so=others.map(q=>q.rin); others.forEach(q=>q.rin=-1); ZK.sync({x:0,z:0}); others.forEach((q,i)=>q.rin=so[i]); [K.rin,K.rout]=sv;
   const NEU={}; K.cells.forEach(c=>{ if (!c.g) return; const T=acc(c.g); for (const k in T){ const a=NEU[k]||(NEU[k]={n:0,h1:0,h2:0}); a.n+=T[k].n; a.h1=(a.h1+T[k].h1)>>>0; a.h2=(a.h2^T[k].h2)>>>0; } });
   if (!REF[K.name]){ let n=0; K.cells.forEach(c=>{ if (c.g) n+=c.g.children.length; }); let it=0; K.cells.forEach(c=>it+=c.items.length); out[K.name]={teile:it, gebaut:n, gleich:n===it}; if (n!==it) ok=false; continue; }
   const G=new THREE.Group(); REF[K.name](G); const ALT=acc(G); G.traverse(o=>{ if (o.geometry) o.geometry.dispose(); });
   const ks=new Set([...Object.keys(ALT),...Object.keys(NEU)]); ks.forEach(k=>{ const a=ALT[k]||{n:0}, b=NEU[k]||{n:0}, gl=a.n===b.n&&a.h1===b.h1&&a.h2===b.h2; if (!gl) ok=false; out[K.name+' '+k.slice(0,70)]={alt:a.n, neu:b.n, gleich:gl}; }); }
 return {ok, arten:out, kacheln:zel, info:ZK.info()}; })()
