// Schritt 1 Umbau Zittau: Prüfsummen, die mit und ohne Umbau gleich sein müssen (Gewässer-Raster, Geländehöhe, Wegpunkte mit Höhe, Fahrbahn-Raster zsRoad, Seenetz)
(()=>{ let h=0x811c9dc5; const add=v=>{ const f=new Float64Array([v]), u=new Uint32Array(f.buffer); for (const x of u){ h^=x; h=Math.imul(h,16777619)>>>0; } };
 let seed=12345; const rnd=()=>{ seed=(seed*1103515245+12345)&0x7fffffff; return seed/0x7fffffff; }; const out={};
 const hz=()=>{ const r=h>>>0; h=0x811c9dc5; return r; };
 for (let i=0;i<200000;i++){ const x=ZW.x0+rnd()*ZW.W*ZW.c, z=ZW.z0+rnd()*ZW.H*ZW.c; const a=zwAt(x,z), b=zwSD(x,z); if (a){ add(a.wf); add(a.L); add(a.d); } else add(-1); if (b){ add(b.s); add(b.L); } else add(-2); } out.zw=hz();
 for (let k=0;k<ZW.W*ZW.H;k+=7){ add(ZW.lab.g(k)); add(ZW.lvl.g(k)); add(ZW.dep.g(k)); add(ZW.near.g(k)); add(ZW.sf.g(k)); add(ZW.lx.g(k)); } out.zwAll=hz();
 for (let i=0;i<100000;i++){ const x=-9000+rnd()*15000, z=-13000+rnd()*19000; add(terrainH(x,z)); } out.terr=hz();
 for (let i=0;i<60000;i++){ const x=-9000+rnd()*15000, z=-13000+rnd()*19000; add(zsRoad(x,z,rnd()*8)?1:0); } out.zsRoad=hz();
 const R=GN.rg; let nP=0, nLazy=0; R.edges.forEach((e,i)=>{ if (e instanceof RGE && !e._P) nLazy++; }); out.lazyVorher=nLazy;
 R.edges.forEach((e,i)=>{ if (i%5) return; const P=e.P; if (!P) return; nP++; P.forEach(p=>{ add(p.x); add(p.y); add(p.z); }); }); out.wegP=hz(); out.nP=nP;
 let nl=0; scene.traverse(o=>{ if (o.name==='zgseeWellen' || (o.parent&&o.parent.name==='zgseen')){ const a=o.geometry.attributes.position.array; for (let i=0;i<a.length;i+=3) add(a[i+1]); nl++; } }); out.seen=hz(); out.nSee=nl;
 out.zwBytes=['lab','lvl','dep','near','sf','lx'].reduce((s,k)=>s+ZW[k].bytes,0)/1048576; out.bmrl=!!BM.rl; { let t=performance.now(), q=0; for (let i=0;i<1500000;i++){ const x=ZW.x0+rnd()*ZW.W*ZW.c, z=ZW.z0+rnd()*ZW.H*ZW.c; if (zwSD(x,z)) q++; if (zwAt(x,z)) q++; } out.msZw=Math.round(performance.now()-t); t=performance.now(); for (let i=0;i<200000;i++) terrainH(-9000+rnd()*15000,-13000+rnd()*19000); out.msTerr=Math.round(performance.now()-t); } return out; })()
