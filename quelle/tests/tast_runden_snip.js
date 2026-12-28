// 0.433.0 Baumstämme je Runde (Modul AST, plan/setze): alle Gravel- und Mountainbike-Runden der Welt, für tbau.js (W=sax oder W=zittau, GFX=0).
// Ausgabe je Runde: Länge, Soll und Ist, Stämme [km, x, z, Stufe, Steigung %, 70 m davor %, Abstand Kreuzung, Weite, Waldseiten, uneben cm, Belag]. window.__ZF=n rechnet n Zufallsrunden je Rad mit.
(()=>{ const sv=[NET.cur,S.dist,S.dir,BIKE,NET.main,RD.act], f=(x,n)=>+x.toFixed(n||0), o={r:[],fehler:[],ms:0}, t0=performance.now();
 try{ for (const bk of ['gravel','mtb']){ BIKE=bk; const RL=rdList(WORLD.id).filter(r=>!r.std&&!r.zuf).filter(r=>bk==='gravel'||!o.r.some(q=>q.id===r.id)), Z=rdList(WORLD.id).find(r=>r.zuf); for (let i=0;i<(window.__ZF||0)&&Z;i++) RL.push(Object.assign({_z:i},Z));
   for (const r0 of RL){ let r=r0; if (r.zuf){ try{ r=Object.assign({},r0,rdZBest(r0,12)||{}); }catch(e){ o.fehler.push('zufall '+e.message); continue; } } let P=null; try{ P=rdgBuild(r.w,rdgRad(r),r.keep,r.lg); }catch(e){} if (!P){ o.fehler.push(bk+' '+r.n); continue; }
     const R=gRoute(P,'ta'+r.id+(r._z||0)); setRoute(R); AST.plan(r); const n=AST.zahl(L/1000); o.ms=Math.max(o.ms,AST.ms); let un=0; for (const en of R.ents){ const E=GN.rg.edges[en.e]; if (E.kind==='w'&&AST.BO.has(E.sf)) un+=en.r1-en.r0; }
     o.r.push({b:bk,id:r.id+(r._z!=null?r._z:''),n:r.n,km:f(L/1000,1),wg:f(un/L*100),soll:n,ist:AST.W.length,ms:AST.ms,kn:AST.kn,s:AST.W.map(w=>[f(w.d/1000,2),f(w.x,1),f(w.z,1),w.t,f(w.g*100,1),f(w.a*100,1),f(w.k),f(w.W,1),w.w,f(w.e*100),w.sf,f(w.h,2)])}); } } }
 finally{ AST.leer(); BIKE=sv[3]; setRoute(sv[0]); [,S.dist,S.dir]=sv; }
 o.sek=f((performance.now()-t0)/1000,1); return JSON.stringify(o); })()
