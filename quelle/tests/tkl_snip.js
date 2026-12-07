// 0.88.0 Klinikum Zittau + Schule an der Weinau: Schnipsel für sitzung.js (AT='[5700,-5500]' node sitzung.js; cp tkl_snip.js /tmp/sess/in/x.js).
// Prüft: Gebäude gebaut, Kachel-Kästen weg, keine bodennahe Ecke auf einer Fahrbahn (Kanten aus gnRG breiter als 2 m, Rand M=0,3 m; Fußwege bis 2 m getrennt gezählt),
// keine bodennahe Ecke in einer Kreuzungsfläche (JP.polys, Rand 0,3 m), Dreiecke je Netz.
(()=>{ const M=0.3, RX=/^kl_/, BB=[5560,-5620,5930,-5380], inB=p=>p.x>BB[0]&&p.x<BB[2]&&p.z>BB[1]&&p.z<BB[3], out={RINGBAU:window.RINGBAU, bau:[], kasten:[], kreuzung:[]};
 const E=gnRG().edges.filter(e=>e.P&&e.P.some(inB));
 const dist=(x,z)=>{ let best={over:-1e9}; for (const e of E){ const P=e.P; for (let i=1;i<P.length;i++){ const A=P[i-1], B=P[i], dx=B.x-A.x, dz=B.z-A.z, l2=dx*dx+dz*dz||1; let t=((x-A.x)*dx+(z-A.z)*dz)/l2; t=Math.max(0,Math.min(1,t)); const d=Math.hypot(x-A.x-dx*t,z-A.z-dz*t), over=(e.w||3)/2+M-d;
   if (over>best.over) best={over, w:e.w||3, k:e.street||e.name||'?'}; } } return best; };
 const JPL=(JP&&JP.polys||[]).filter(p=>p.kind==='j'&&p.x>BB[0]-20&&p.x<BB[2]+20&&p.z>BB[1]-20&&p.z<BB[3]+20);
 const inPoly=(R,x,z)=>{ let c=false; for (let i=0,j=R.length-1;i<R.length;j=i++){ const a=R[i], b=R[j]; if ((a[2]>z)!==(b[2]>z) && x<(b[0]-a[0])*(z-a[2])/(b[2]-a[2])+a[0]) c=!c; } return c; };
 const segD=(R,x,z)=>{ let d=1e9; for (let i=0,j=R.length-1;i<R.length;j=i++){ const A=R[j], B=R[i], dx=B[0]-A[0], dz=B[2]-A[2], l2=dx*dx+dz*dz||1; let t=((x-A[0])*dx+(z-A[2])*dz)/l2; t=Math.max(0,Math.min(1,t)); d=Math.min(d,Math.hypot(x-A[0]-dx*t,z-A[2]-dz*t)); } return d; };
 RB_GEO(terrainH).filter(F=>RX.test(F.name)).forEach(F=>{ const P=F.w.p, seen=new Set(); let n=0, nw=0, nj=0, worst={over:-1e9}, at=null, hi=-1e9, wn={}, wl=[], jl=[];
   for (let i=0;i<P.length;i+=3){ const x=P[i], y=P[i+1], z=P[i+2]; hi=Math.max(hi,y); const key=Math.round(x*2)+','+Math.round(z*2); if (seen.has(key)) continue; seen.add(key); const th=terrainH(x,z); if (y>th+4) continue;
     for (const p of JPL){ if (inPoly(p.ring,x,z) || segD(p.ring,x,z)<M){ nj++; if (jl.length<6) jl.push([+x.toFixed(1),+z.toFixed(1)]); break; } }
     const g=dist(x,z); if (g.over>0){ if (g.w>2){ n++; if (wl.length<6) wl.push([+x.toFixed(1),+z.toFixed(1),g.k,+g.over.toFixed(2)]); } else { nw++; wn[g.k]=(wn[g.k]||0)+1; } } if (g.over>worst.over){ worst=g; at=[+x.toFixed(1),+z.toFixed(1)]; } }
   out.bau.push({n:F.name, tri:(F.w.p.length+F.g.p.length+F.s4.p.length)/9, y0:+F.y0.toFixed(1), sockel:+(F.y0-F.yG).toFixed(1), hoehe:+(hi-F.y0).toFixed(1), aufFahrbahn:n, wo:wl, inKreuzung:nj, kwo:jl, aufFussweg:nw, fusswege:wn, naechste:{abstandZumRand:+(-worst.over).toFixed(1), w:worst.w, k:worst.k, at}}); });
 const KA=[[5635.78,-5510.16],[5662.03,-5507.22],[5660.13,-5544.38],[5649.38,-5531.5],[5692.81,-5570.63],[5727.38,-5571.19],[5727.75,-5528],[5699.25,-5541.84],[5682.88,-5510.94],[5769.5,-5532.25],[5766.04,-5508.54],[5709.94,-5451.94],[5680.5,-5464.06],[5659.38,-5438.5],[5667.13,-5459.25],[5611.9,-5485.85],[5741.23,-5480.72],[5776.16,-5475.59],[5877.54,-5504.37],[5849.86,-5475.84],[5895.34,-5547.62],[5880.29,-5561.67]];
 if (GT.bi) GT.bi.forEach(l=>l.forEach(b=>{ for (const t of KA) if (Math.hypot(b.cx-t[0],b.cz-t[1])<3) out.kasten.push([b.cx,b.cz,!!b.gone]); }));
 out.kreuzungen=JPL.length; scene.traverse(o=>{ if (o.isMesh && /^ringbau_(kl|schrift_kl)/.test(o.name)) (out.netze=out.netze||[]).push([o.name,o.geometry.attributes.position.count/3]); });
 return out; })()
