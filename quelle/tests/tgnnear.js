// 0.66.0: gnNear (schnell) gegen gnNear0 (alt) prüfen: gleiche Antwort in allen Feldern für Zufallspunkte, Rasterpunkte, Stützpunkte und Segmentmitten; dazu Rechenzeit beider.
// Aufruf: W=dolo N=300000 node tgnnear.js   (W=zittau geht auch)
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require('./serve')(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; $('bSim').click(); },process.env.W||'dolo'); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:200});
 const r=await p.evaluate(N=>{ const d=GN.d, pts=[]; let s=12345; const rnd=()=>{ s=(s*1664525+1013904223)>>>0; return s/4294967296; };
   const V=[]; d.edges.forEach(E=>E.P.forEach(q=>V.push(q)));
   for (let i=0;i<N;i++){ const q=V[Math.floor(rnd()*V.length)], m=i%5; let x,z;
     if (m===0){ x=q.x; z=q.z; } else if (m===1){ x=Math.round((q.x+(rnd()-0.5)*300)/2.5)*2.5; z=Math.round((q.z+(rnd()-0.5)*300)/2.5)*2.5; }
     else if (m===2){ x=Math.round((q.x+(rnd()-0.5)*900)/40)*40; z=Math.round((q.z+(rnd()-0.5)*900)/40)*40; } else { const R=m===3?120:1500; x=q.x+(rnd()-0.5)*R; z=q.z+(rnd()-0.5)*R; }
     pts.push(x,z); }
   d.edges.forEach(E=>{ for (let i=0;i<E.P.length-1;i+=7){ pts.push((E.P[i].x+E.P[i+1].x)/2,(E.P[i].z+E.P[i+1].z)/2); } });
   const Rs=[40,60,90,150,400], F=['d','y','w','k','i','px','pz']; let bad=0, n=0, hit=0; const ex=[];
   for (let i=0;i<pts.length;i+=2) for (const R of Rs){ const a=gnNear(pts[i],pts[i+1],R,(i>>1)&1), o=gnNear0(pts[i],pts[i+1],R); n++; if (o.k>=0) hit++; for (const f of F) if (!Object.is(a[f],o[f])){ bad++; if (ex.length<5) ex.push([pts[i],pts[i+1],R,f,a[f],o[f]]); break; } }
   let t=performance.now(), c=0; for (let i=0;i<pts.length;i+=2) c+=gnNear0(pts[i],pts[i+1],60).d; const t0=performance.now()-t; t=performance.now(); for (let i=0;i<pts.length;i+=2) c-=gnNear(pts[i],pts[i+1],60).d; const t1=performance.now()-t;
   return {vergleiche:n, mitTreffer:hit, abweichungen:bad, beispiele:ex, msAlt:Math.round(t0), msNeu:Math.round(t1), diff:c}; }, +(process.env.N||300000));
 console.log(JSON.stringify(r)); console.log(errs.length?errs.slice(0,5).join('\n'):'Fehler: none'); await b.close(); process.exit(r.abweichungen?1:0); })();
