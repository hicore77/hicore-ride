// 0.386.0 Waldart und Farne im Wald (nach thalt_lib_snip.js in thalt.js laden). Sucht auf der Strecke Stellen in reinem Nadelwald, reinem Laubwald und Mischwald (Waldkarte NADD),
// fährt sie an und zählt gepflanzte Baumarten im Umkreis 120 m, Waldpflanzen (WFN), Dreiecke und Päckchen (cap = Obergrenze in wrpBuild), Rechenzeit je Bild und Lage über dem Boden. Dazu Bilder aus Fahrersicht und in den Wald.
// Vorher setzbar: window.__WO=[[Name,Strecke m,Seite],…], window.__VOR='alt_', window.__LEER=Leerbilder zum Vorwärmen. Vergleich mit vorher: PRE='window.OLD_WALDART=1;window.OLD_FARN=1' beim Start von thalt.js
(async()=>{ const W=t=>new Promise(r=>setTimeout(r,t)), R=renderer, o={welt:WORLD.id, karte:!!window.NADD, wo:[], p:[], imgs:{}}, dir=(d,s)=>{ const h=headingAt(d); return [Math.cos(h)*s,-Math.sin(h)*s]; };
 const wald=(x,z)=>WORLD.graph?gnForest(x,z):(bdkWald(Math.round(x/8),Math.round(z/8))>>8)>140;
 const leer=async n=>{ const q=R.renderObject; R.renderObject=()=>{}; try{ for (let i=0;i<n;i+=10){ __STEP(10); await W(1); } } finally{ R.renderObject=q; } };
 let wo=window.__WO; if (!wo){ const B={}; for (let d=60;d<L-60;d+=20){ for (const s of [1,-1]){ let n=0, q=0, c=0; for (const e of [-40,-20,0,20,40]) for (const a of [9,18,30]){ const p=posAt(d+e), [u,v]=dir(d+e,s), x=p.x+u*a, z=p.z+v*a; if (wald(x,z)) n++; const k=typeof nadelAt==='function'?nadelAt(x,z):-1; if (k>=0){ q+=k; c++; } }
     if (n<14) continue; const m=c?q/c:-1, art=m<0?'wald':m>0.85?'nadel':m<0.12?'laub':m>0.4&&m<0.6?'misch':''; if (!art) continue; const w=(B[art]||(B[art]=[])); w.push([d,s,+m.toFixed(2)]); } }
   o.gefunden=Object.fromEntries(Object.entries(B).map(([k,l])=>[k,l.length])); wo=Object.entries(B).map(([k,l])=>{ const q=l[Math.floor(l.length*0.4)]; return [k,q[0],q[1],q[2]]; }); }
 o.wo=wo;
 for (const [n,d,s] of wo){ __ride(d-8,4); await leer(window.__LEER||700); await W(1500); await leer(60); const p=posAt(d), [u,v]=dir(d,s), nm=(window.__VOR||'')+n;
   __STEP(2); o.imgs[nm+'_fahrt']=__pic(0.92); const st1={dr:WRP.st.dreiecke, sicht:WRP.st.sicht, cn:WRP.st.cn, cull:+WRP.st.cullMs.toFixed(2)}; const a=__stat(1), sum=l=>Math.round(l.reduce((q,e)=>q+e[3],0)); st1.haupt=sum(a.main); st1.rufe=a.main.length;
   const x=p.x+u*5, z=p.z+v*5, X=p.x+u*24, Z=p.z+v*24; window._camFix=[x,Math.max(terrMeshY(x,z),p.y)+1.6,z,X,terrMeshY(X,Z)+1.2,Z]; await leer(30); __STEP(2); o.imgs[nm+'_seite']=__pic(0.92); const st2={dr:WRP.st.dreiecke, sicht:WRP.st.sicht, cn:WRP.st.cn}; window._camFix=null;
   const by={}; for (const T of GT.tiles?GT.tiles.values():[]){ const ty=(T.fo&&T.fo.types)||[]; for (const t of ty) for (const [m] of t.L){ const e=m.elements; if (Math.hypot(e[12]-p.x,e[14]-p.z)<120) by[t.k]=(by[t.k]||0)+1; } }
   const pf={}, H=[]; for (const f of WRP.F) for (const q of f.L) if (Math.hypot(q.x-p.x,q.z-p.z)<120){ pf[q.k]=(pf[q.k]||0)+1; if (q.q===-1) H.push(q.y-Math.max(WORLD.graph?gtMeshH(q.x,q.z):terrainMeshH(q.x,q.z),corrTop(q.x,q.z))); } H.sort((q,w)=>q-w);
   o.p.push({n,d,s,baeume:by,pflanzen:pf,fahrt:st1,seite:st2,ueberBoden:H.length?[H[0],H[H.length>>1],H[H.length-1]].map(q=>+q.toFixed(2)):null}); }
 o.wfn=typeof WFN==='undefined'?null:{...WFN.st, leer:WFN.leer.size, an:WFN.on}; return o; })()
