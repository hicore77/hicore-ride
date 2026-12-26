(()=>{ const M=NET.main, res={}; const nd=(Q,x,z)=>xjNear(Q,x,z).d;
 // Asphaltrand an Einmündung: Fillet-Kurve als dichte Punkte aus Netz? -> analytisch: innerhalb Runde, XR oder zwischen den Ausrundungen
 const marg=(x,z)=>{ let m=-9; for(const J of XJ){ if(Math.hypot(x-J.x,z-J.z)>24) continue; const g=nd(J.G,x,z), q=nd(J.X,x,z); let v=Math.max(J.hr-g,J.hx-q); const u=g-J.hr, w=q-J.hx; if(u>=0&&w>=0&&u<XJ_R&&w<XJ_R) v=Math.hypot(XJ_R-u,XJ_R-w)-XJ_R; else if(u>-3&&w>-3&&u<XJ_R&&w<XJ_R) v=Math.max(v,Math.hypot(XJ_R-u,XJ_R-w)-XJ_R); m=Math.max(m,v);} return m; };
 const alt=qs=>{ const o=window.OLD_XJ; window.OLD_XJ=1; let cur=M; const keep=M.qs; for(const k of qs) cur=buildRoute(cur,routeD(cur,XR[k].d1),XR[k]); window.OLD_XJ=o; return cur; };
 for (const qs of [[0],[1],[0,1]]) for (const [nm,R] of [['ALT',alt(qs)],['NEU',rdRouteQs(qs)]]) for (const dir of [1,-1]){
  const o=withCourse(R,()=>{ const st=0.25; let lane=TRAFFIC.rRight(roadWAt(dir>0?0:L)), pr=null, ph=null, k1=null, out={rueck:0,maxKrummung:0,maxSprungKr:0,minRand:9,dyMax:0,km:+(L/1000).toFixed(3)}, py=null, hist=[];
    for(let i=0;i<L/st;i++){ const d=dir>0?i*st:L-i*st, t=TRAFFIC.rRight(roadWAt(d)); lane+=clamp(t-lane,-0.05,0.05); const p=posAt(d), h=headingAt(d)+(dir<0?Math.PI:0), x=p.x+Math.cos(h)*lane, z=p.z-Math.sin(h)*lane;
     const nj=XJ.some(J=>Math.hypot(x-J.x,z-J.z)<22); if(!nj){ pr=null; ph=null;k1=null; py=null; continue; }
     const oy=xjY(x,z); let y=p.y+roadCrown(clamp(0.5-lane/roadWAt(d),0,1)); if(oy) y+=(oy.h+0.012-y)*oy.w; if(py!=null){ if(Math.abs(y-py)>out.dyMax){out.dyMax=Math.abs(y-py); out.wo=[+d.toFixed(1),+y.toFixed(2),+py.toFixed(2),+p.y.toFixed(2),oy&&+oy.w.toFixed(2)].join("|")+" j"+XJ.map(J=>Math.hypot(x-J.x,z-J.z).toFixed(1));} } py=y;
     out.minRand=Math.min(out.minRand,marg(x,z)); hist.push([x,z,h]); const n=hist.length; if(pr){ const dx=x-pr[0],dz=z-pr[1]; if(dx*Math.sin(h)+dz*Math.cos(h)<0) out.rueck+=st; }
     pr=[x,z]; if(n>8){ const a=hist[n-9],b=hist[n-5],c=hist[n-1]; const cr=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]), l=Math.hypot(b[0]-a[0],b[1]-a[1])*Math.hypot(c[0]-b[0],c[1]-b[1])*Math.hypot(c[0]-a[0],c[1]-a[1]); if(l>1e-6&&Math.hypot(c[0]-a[0],c[1]-a[1])<3){ out.maxKrummung=Math.max(out.maxKrummung,2*Math.abs(cr)/l); } } }
    out.minRadius=+(1/out.maxKrummung).toFixed(1); for(const k in out) if(typeof out[k]==='number') out[k]=+out[k].toFixed(3); delete out.maxSprungKr; return out; });
  if(nm==='NEU') o.sprung=(()=>{ let mx=0; const tst=(A,B,ds)=>ds.forEach(d=>{ const p=withCourse(A,()=>posAt(d)); const q=withCourse(B,()=>{ let b=1e9; for(let i=0;i<N;i++){const a=pts[i],c=pts[(i+1)%N]; const ex=c.x-a.x,ez=c.z-a.z,t=clamp(((p.x-a.x)*ex+(p.z-a.z)*ez)/(ex*ex+ez*ez||1),0,1); b=Math.min(b,Math.hypot(p.x-a.x-ex*t,p.z-a.z-ez*t));} return b;}); mx=Math.max(mx,q); }); const j=XR[qs[0]]; if(qs.length===1) tst(M,R,[j.d1-XJ_T-7,j.d2+XJ_T+7]); return +mx.toFixed(3); })();
  if(nm==='NEU') o.segFehler=withCourse(R,()=>R.segs.filter(s=>s.s0>0).map(s=>{ const a=posAt(s.r0+30), b=withCourseM(s.s0+30); return +Math.hypot(a.x-b.x,a.z-b.z).toFixed(2); }));
  res['q'+qs.join('')+' '+nm+(dir>0?' vor':' rück')]=o; }
 function withCourseM(d){ const P=M.pts,c=M.cum; let i=0; while(c[i+1]<d) i++; const t=(d-c[i])/(c[i+1]-c[i]); return {x:P[i].x+(P[(i+1)%N].x-P[i].x)*t, z:P[i].z+(P[(i+1)%N].z-P[i].z)*t}; }
 return res; })()
