// 0.380.0 Abbiegen auf den befahrbaren Wegen und Ortsstraßen der Region Nord (Kanten mit E.wid < 0), Schnipsel für tbau.js ohne Zeichnen: je Rad 700 Kreuzungen mit neuer Kante; Sprung, Lücke, Kehrtwende, Knick. fehler muss 0 sein
(()=>{ const NS=700, OUT={}, R=gnRG(); const neuN=new Uint8Array(R.nodes.length); R.edges.forEach(E=>{ if (E.wid<0) neuN[E.a]=neuN[E.b]=1; });
 for (const BK of ['mtb','gravel']){ BIKE=BK; const A=gAdj(R); const main=gRoute(R.loop.map(([e,dir])=>({e,dir})),''); NET={main, cur:main, graph:true, appl:new Set(), rc:{'':main}}; 
   let sd=12345; const rnd=()=>((sd=(sd*16807)%2147483647)/2147483647);
   const cand=[]; for (let n=0;n<R.nodes.length;n++){ const a=A[n]; if (a && a.length>=3 && (neuN[n]||window.OLD_RGFAHR)) cand.push(n); }
   const pick=[]; const nc=cand.length; while (pick.length<NS && cand.length){ const i=Math.floor(rnd()*cand.length); pick.push(cand.splice(i,1)[0]); }
   const st={kreuz:nc, nodes:0, pairs:0, ok:0, dead:0, maxJ:0, maxDy:0, ms:0, msMax:0}, bad=[], art={}; const t0=performance.now();
   for (const n of pick){ if (performance.now()-t0>9000) break; st.nodes++; const AA=A[n]; const a=AA[Math.floor(rnd()*AA.length)], Ea=R.edges[a]; if (Ea.a===Ea.b) continue; const far=Ea.a===n?Ea.b:Ea.a; if (!R.canGo(a,far)) continue;
     const path=[{e:a,dir:Ea.b===n?0:1}]; let cur; try{ cur=gRoute(path,'x'); }catch(e){ bad.push({n,why:'gRoute '+e}); continue; } const i=0, at={i,node:n,rd:cur.ents[i].r1};
     const e=AA.filter(e=>e!==a)[Math.floor(rnd()*(AA.length-1))]; { const Ee=R.edges[e]; if (Ee.a===Ee.b || !R.canGo(e,n)) continue; st.pairs++;
       let RT; const t1=performance.now(); try{ RT=gTurn(cur,at,e); }catch(err){ bad.push({n,a,e,why:'Fehler '+err}); continue; } const dt=performance.now()-t1; st.ms+=dt; if (dt>st.msMax) st.msMax=dt;
       const E=RT.ents, why=[]; const sd2=Math.max(0,at.rd-10), pA=withCourse(cur,()=>posAt(sd2)), pB=withCourse(RT,()=>posAt(gSnapDist(pA,sd2))), jmp=Math.hypot(pA.x-pB.x,pA.z-pB.z); st.maxJ=Math.max(st.maxJ,jmp); if (jmp>0.5) why.push('Sprung');
       if (!E[i+1] || E[i+1].e!==e) why.push('nimmt gewählte Kante nicht');
       for (let k=i+1;k<E.length-1;k++){ if (E[k].n1!==E[k+1].n0){ why.push('Lücke'); break; } }
       for (let k=i;k<Math.min(E.length-1,i+3);k++){ if (E[k].e===E[k+1].e){ if ((A[E[k].n1]||[]).length===1) st.dead++; else why.push('Kehrtwende'); break; } }
       const P=RT.pts, C=RT.cum, jn=E[i].r1; let dy=0; const ids=[]; for (let q=0;q<P.length&&C[q]<jn+31;q++) if (Math.abs(C[q]-jn)<30) ids.push(q);
       for (let k=1;k<ids.length;k++){ const q=ids[k], o=ids[k-1], l=Math.hypot(P[q].x-P[o].x,P[q].z-P[o].z); if (l>2) dy=Math.max(dy,Math.abs(P[q].y-P[o].y)/l); }
       st.maxDy=Math.max(st.maxDy,dy); if (dy>0.35) why.push('Höhensprung');
       if (why.length){ why.forEach(w=>art[w]=(art[w]||0)+1); bad.push({n, x:Math.round(R.nodes[n].x), z:Math.round(R.nodes[n].z), dy:+dy.toFixed(2), jmp:+jmp.toFixed(2), from:gWayName(Ea), to:gWayName(Ee), why:why.join(', ')}); } else st.ok++; } }
   st.ms=+(st.ms/Math.max(1,st.pairs)).toFixed(1); st.msMax=Math.round(st.msMax); st.maxJ=+st.maxJ.toFixed(2); st.maxDy=+st.maxDy.toFixed(2); OUT[BK]={st,art,nbad:bad.length,bad:bad.slice(0,25)}; } return OUT; })()
