// 0.75.1 Geprüfte Asphalt-Zufahrten außerorts als Verbindung (ZUF_OK): „Zum Feierabendheim“ → Hörnitzer Straße (Heiko 06.12.: Fahrer wendete auf der Wiese).
// Zahlen alt (OLD_ZUFOK) gegen neu, Ketten ohne Sackgasse, und die Fahrt Feierabendheim nach Norden: durchgehend bis zur Hörnitzer Straße, keine Kehrtwende, kein Sprung, Abbiegehinweis an beiden Enden.
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.stack.slice(0,400)));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:300000});
 await p.evaluate(()=>{ selWorld='zittau'; WORLD=WORLDS.find(x=>x.id==='zittau'); });
 const r=await p.evaluate(()=>{ window.requestAnimationFrame=()=>0; BIKE='road'; const D=gnData(); nearD=new Float32Array((G+1)*(G+1)); nearY=new Float32Array((G+1)*(G+1)); EXT=2*Math.max(...D.reg.map(Math.abs))+1200; CELL=EXT/G; OFF=-EXT/2;
   window.OLD_ZUFOK=1; GN.rg=null; const old=new Set(gnRG().edges.filter(E=>E.pv).map(E=>E.k)); window.OLD_ZUFOK=0; GN.rg=null;
   const R=gnRG(), A=gAdj(R); const neu=R.edges.filter(E=>E.pv && !old.has(E.k)); const st={neuKanten:neu.length, neuKm:+(neu.reduce((s,E)=>s+E.len,0)/1000).toFixed(2), nurZufahrt:neu.every(E=>E.c===27), sackgassen:[]};
   /* Enden der neuen Ketten müssen an anderen befestigten Kanten hängen */
   neu.forEach(E=>[E.a,E.b].forEach(n=>{ if (A[n].length<2) st.sackgassen.push([Math.round(R.nodes[n].x),Math.round(R.nodes[n].z)]); }));
   const main=gRoute(R.loop.map(([e,dir])=>({e,dir})),''); NET={main, cur:main, graph:true, appl:new Set(), rc:{'':main}};
   const near=(x,z)=>{ let b=-1,bd=1e9; R.nodes.forEach((n,i)=>{ if (!A[i]||!A[i].length) return; const d=Math.hypot(n.x-x,n.z-z); if (d<bd){ bd=d; b=i; } }); return b; };
   const nS=near(540,-6763), nM=near(436,-6499), nH=near(541,-6049), why=[];
   const offer=(n,k)=>{ const rb=!!gnRBAt(R.nodes[n].x,R.nodes[n].z,25); return !gHideOpt(R.edges[k],rb) && gOfferable(R,k,n) && R.canGo(k,n); };
   /* Fahrt: von Süden (Viadukt) nach Norden bis zur Hörnitzer Straße */
   const pre=gPath(nS,new Set([nH]),new Set()); if (!pre){ why.push('kein Weg Feierabendheim → Hörnitzer Straße'); return {st,why}; }
   const ks=pre.path.map(q=>q.e), len=ks.reduce((s,k)=>s+R.edges[k].len,0); st.fahrt={kanten:ks.length, m:Math.round(len), zufahrtM:Math.round(ks.filter(k=>R.edges[k].c===27).reduce((s,k)=>s+R.edges[k].len,0))};
   if (len>900) why.push('Umweg '+Math.round(len)+' m statt ca. 750 m'); if (!ks.some(k=>!old.has(k))) why.push('Weg nutzt die Verbindung nicht');
   /* echte Strecke: an der Stelle der früheren Wende (Knoten bei 451,-6420) fährt die Route geradeaus weiter */
   const i0=pre.path.findIndex(q=>{ const E=R.edges[q.e]; return (q.dir?E.a:E.b)===nM; }); const cur=gRoute(pre.path.slice(0,i0+1),'x'), i=cur.ents.length-1, at={i,node:nM,rd:cur.ents[i].r1}; const nxt=pre.path[i0+1].e;
   const RT=gTurn(cur,at,nxt), E=RT.ents; let reach=false; for (let k=i+1;k<E.length;k++){ if (E[k].n1===nH || E[k].n0===nH){ reach=true; break; } if (E[k].e===E[k-1].e){ why.push('Kehrtwende bei '+Math.round(R.nodes[E[k].n0].x)+','+Math.round(R.nodes[E[k].n0].z)); break; } if (E[k-1].n1!==E[k].n0){ why.push('Lücke'); break; } }
   if (!reach && !why.length) why.push('Route erreicht die Hörnitzer Straße nicht'); st.geradeaus=reach;
   const P=RT.pts, C=RT.cum; let dy=0; for (let q=1;q<P.length;q++){ if (C[q]<at.rd-20 || C[q]>at.rd+520) continue; const l=Math.hypot(P[q].x-P[q-1].x,P[q].z-P[q-1].z); if (l>2) dy=Math.max(dy,Math.abs(P[q].y-P[q-1].y)/l); if (l>25) why.push('Sprung '+l.toFixed(1)+' m'); } st.maxSteigung=+dy.toFixed(2); if (dy>0.25) why.push('Höhenstufe '+Math.round(dy*100)+' %');
   /* Hinweis an der Hörnitzer Straße in die Verbindung hinein */
   const kH=A[nH].find(k=>R.edges[k].c===27); st.hinweisHoernitzer=kH!=null && offer(nH,kH); if (!st.hinweisHoernitzer) why.push('kein Abbiegehinweis an der Hörnitzer Straße');
   return {st,why}; });
 console.log(JSON.stringify(r.st)); console.log('fehler', r.why.length, r.why.join(' | ')); console.log(errs.slice(0,5).join('\n')||'no errors'); await b.close(); })();
