// 0.362.0 Bilder der Gravelwege Sonneninsel: nach thalt_lib_snip.js laden. Aufruf der Sitzung: DIR=/tmp/h1 W=insel PRE='window.__BIKE="gravel"' node thalt.js
// __iwbild(Name,[[Weg,Meter,Art],…]) Bilder: q von der Straße in den Weg (Anfang/Ende je nach Meter), w auf dem Weg in Laufrichtung, r gegen die Laufrichtung, o schräg von oben, f hinter dem Fahrer (setzt ihn auf den Weg)
(()=>{
 const bod=(x,z)=>Math.max(terrainH(x,z),(iwY(x,z)||{y:-1e9}).y), at=(w,s,la)=>{ const c=iwAt(w,s); return [c.x-c.tz*(la||0),c.y,c.z+c.tx*(la||0),c]; };
 const V={ w:(w,s)=>{ const a=at(w,s), b=at(w,s+12); return [a[0],a[1]+1.75,a[2],b[0],b[1]+0.2,b[2]]; }, r:(w,s)=>{ const a=at(w,s), b=at(w,s-12); return [a[0],a[1]+1.75,a[2],b[0],b[1]+0.2,b[2]]; },
  n:(w,s)=>{ const a=at(w,s,0.3), b=at(w,s+4); return [a[0],a[1]+1.1,a[2],b[0],b[1],b[2]]; },
  o:(w,s)=>{ const a=at(w,s-16,7), b=at(w,s+4); return [a[0],bod(a[0],a[2])+7.5,a[2],b[0],b[1],b[2]]; },
  q:(w,s)=>{ const e=s<w.len/2?w.A:w.B, x=e.x-e.nx*7+e.tx*3, z=e.z-e.nz*7+e.tz*3, t=at(w,s<w.len/2?16:w.len-16); return [x,iwLAt(e.t,e.k,e.s).y+2.6,z,t[0],t[1]+0.3,t[2]]; },
  k:(w,s)=>{ const A=s<w.len/2, e=A?w.A:w.B, x=e.x-e.nx*0.5+e.tx*13, z=e.z-e.nz*0.5+e.tz*13, t=at(w,A?6:w.len-6); return [x,iwLAt(e.t,e.k,e.s).y+2.2,z,t[0],t[1]+0.2,t[2]]; } };
 window.__iwsicht=V;
 window.__iwwarm=async n=>{ for (let i=0;i<n;i++){ __STEP(1); await new Promise(r=>setTimeout(r,60)); } };
 /* Fahrer auf den Weg w bei Meter s setzen (ri = Richtung), Strecke wie nach dem Abbiegen */
 window.__iwfahr=(k,s,ri)=>{ const G=iwGraph(), w=IW.W[k], e=G.ED.findIndex(q=>q.l===w.l), de=2*e+(ri<0?1:0), aus=iwWahl(de)[0], R=iwAbzweig(de,aus); BIKE='gravel'; S.running=true; setRoute(R); S.dir=1; meP.dir=1; const c=iwAt(w,s); let b=1e9; for (let d=0;d<L;d+=0.5){ const p=posAt(d), q=Math.hypot(p.x-c.x,p.z-c.z)+(Math.cos(headingAt(d)-Math.atan2(c.tx,c.tz)-(ri<0?Math.PI:0))<0?50:0); if (q<b){ b=q; S.dist=d; } } NET.iwDone=null; NET.pend=null; TRAFFIC.rLane=-0.7; snapCam=true; return +b.toFixed(2); };
 window.__iwbild=async(name,L0,warm)=>{ const imgs={}; for (const [k,s,a,ri] of L0){ const w=IW.W[k]; if (a==='f'){ __iwfahr(k,s,ri||1); __view(null,2); } else __view(V[a](w,s),2); await __iwwarm(warm||10); imgs[name+'_'+w.n+'_'+a+Math.round(s)]=__pic(0.92); } return {imgs}; };
 return {on:IW.on, st:IW.st}; })()
