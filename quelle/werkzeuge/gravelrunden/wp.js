// Eingabe window.__R=[{id,ids:[[kante,vonKnoten],...],st:[x,z]}]; liefert je Runde Wegpunkte, mit denen rdgBuild(w,'gx',0,lg) genau diese Runde baut.
// Wegpunkt [x,z] = nächster Knoten; [x,z,2,mx,mz] = verlässt den Knoten über die Kante, die am nächsten an (mx,mz) vorbeiführt (rdgVia)
(()=>{ const D=gnRG(), b='gx', out=[], A=rdgAdj(b), T0=performance.now();
 const nd=v=>D.nodes[v], tst=(v,x,z)=>rdgNode(x,z,b,false)===v, WPC=new Map(), wp=v=>{ if (WPC.has(v)) return WPC.get(v); const p=nd(v); let r=null; if ((A[v]||[]).length>=2) for (const f of [1,10]){ const x=Math.round(p.x*f)/f, z=Math.round(p.z*f)/f; if (tst(v,x,z)){ r=[x,z]; break; } } WPC.set(v,r); return r; };
 // deckungsgleiche Kanten (selbe Knoten, selbe Länge): die billigere nehmen, der Rundenbauer tut es auch
 const gleich=x=>{ const E=D.edges[x.e], a=x.dir?E.b:E.a, z=x.dir?E.a:E.b; let e=x.e, bf=1e9; for (const k of A[a]||[]){ const F=D.edges[k]; if ((F.a===a&&F.b===z||F.b===a&&F.a===z) && Math.abs(F.len-E.len)<0.5 && D.canGo(k,a) && rdgFac(F,b)<bf){ bf=rdgFac(F,b); e=k; } } return e===x.e?x:{e,dir:D.edges[e].a===a?0:1}; };
 for (const r of window.__R){ let L=r.ids.map(([k,f])=>({e:k,dir:D.edges[k].a===f?0:1})); L=L.map(gleich); const sN=x=>{ const E=D.edges[x.e]; return x.dir?E.b:E.a; };
  let bi=0, bd=1e18; for (let i=0;i<L.length;i++){ const v=sN(L[i]), p=nd(v), d=Math.hypot(p.x-r.st[0],p.z-r.st[1])+((A[v]||[]).length>2?0:80); if (d<bd && wp(v)){ bd=d; bi=i; } } L=[...L.slice(bi),...L.slice(0,bi)]; const n=L.length;
  const N=L.map(sN); N.push(N[0]); const W=[], used=new Set(); let i=0, last=null, bad=null, vias=0; const cum=[0]; L.forEach(x=>cum.push(cum[cum.length-1]+D.edges[x.e].len));
  const via=q=>{ const x=L[q], P=D.edges[x.e].P, a=N[q]; for (const f of [0.5,0.35,0.65,0.2,0.8,0.1,0.9]){ const p=P[Math.round((P.length-1)*f)]; for (const g of [1,10]){ const X=Math.round(p.x*g)/g, Z=Math.round(p.z*g)/g, v=rdgVia(a,b,X,Z); if (v&&v.e===x.e&&v.dir===x.dir) return [X,Z]; } } return null; };
  // weitester Knoten j, bis zu dem der Rundenbauer ab Knoten s (letzte Kante l) genau L[s..j-1] nimmt und der sich als Wegpunkt treffen lässt
  const weit=(s,l)=>{ const eq=j=>{ if (j===s) return true; if (N[j]===N[s]) return false; const p=rdgPath(N[s],N[j],b,used,l,1); return !!p && p.length===j-s && p.every((x,q)=>x.e===L[s+q].e); };
   let hi=s; while (hi<n && cum[hi+1]-cum[s]<=(r.maxl||6000)) hi++; let lo=s; if (hi>s && eq(hi)) lo=hi; else { let a=s+1, z=hi-1; while (a<=z){ const m=(a+z)>>1; if (eq(m)){ lo=m; a=m+1; } else z=m-1; } } let j=lo; while (j>s && j<n && !wp(N[j])) j--; return j; };
  while (i<n){ let j=weit(i,last), v=null; if (j<=i || cum[j]-cum[i]<700){ const q=via(i); if (q){ let jj=weit(i+1,L[i].e); if (jj===i+1 && jj<n && !wp(N[jj])) jj=i; if (jj>j && (j<=i || cum[jj]-cum[i]>2*(cum[j]-cum[i]))){ v=q; j=jj; } } }
   if (j<=i){ bad={i,e:L[i].e,at:[Math.round(nd(N[i]).x),Math.round(nd(N[i]).z)],wp:!!wp(N[i]),via:via(i),wn:wp(N[i+1])}; break; }
   const w0=wp(N[i]); W.push(v?[...w0,2,...v]:w0); if (v) vias++; for (let q=v?i+1:i;q<j;q++) used.add(L[q].e); last=L[j-1].e; i=j; }
  let same=false, st=null, ms=0; if (!bad){ const t0=performance.now(), B=rdgBuild(W,b,undefined,r.lg||1); ms=Math.round(performance.now()-t0); same=!!B&&B.length===n&&B.every((x,q)=>x.e===L[q].e&&x.dir===L[q].dir); if (B) st=rdgStat(B); if (!same) bad={gebaut:B&&B.length,soll:n,erste:B&&B.findIndex((x,q)=>x.e!==(L[q]||{}).e)}; }
  out.push({id:r.id,w:W,n:W.length,vias,same,bad,st,ms,ids:L.map(x=>[x.e,sN(x)]),start:[Math.round(nd(N[0]).x),Math.round(nd(N[0]).z)]}); }
 console.log('## Wegpunkte '+Math.round(performance.now()-T0)+' ms, genau '+out.filter(o=>o.same).length+' von '+out.length); return out; })()
