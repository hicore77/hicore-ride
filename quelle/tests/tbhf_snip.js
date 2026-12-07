// 0.80.0 Bahnhofsviertel Zittau (Bahnhof, Schmalspurbahnhof, Wasserturm, Hochbehälter-Terrasse, Eckhaus Bahnhofstraße 28, Villa Nr. 21, Robur-Werk):
// Schnipsel für sitzung.js (AT='[4640,-5960]' node sitzung.js; cp tbhf_snip.js /tmp/sess/in/x.js).
// Prüft: Gebäude gebaut, Kachel-Kästen weg, keine bodennahe Ecke auf einer Fahrbahn (alle Kanten aus gnRG breiter als 2 m, Rand M=0,3 m; Fußwege bis 2 m getrennt gezählt),
// Abstand zum Schmalspurgleis (Gleismitte, bodennah bis 4 m Höhe).
(()=>{ const M=0.3, RX=/^(bhfz|bhfbus|ssb|wturm|hbeh|bhf28|bhf21|robur)$/, out={RINGBAU:window.RINGBAU, bau:[], kasten:[]}; const E=gnRG().edges.filter(e=>e.P&&e.P.some(p=>p.x>4380&&p.x<4840&&p.z>-6120&&p.z<-5660));
 const dist=(x,z)=>{ let best={over:-1e9}; for (const e of E){ const P=e.P; for (let i=1;i<P.length;i++){ const A=P[i-1], B=P[i], dx=B.x-A.x, dz=B.z-A.z, l2=dx*dx+dz*dz||1; let t=((x-A.x)*dx+(z-A.z)*dz)/l2; t=Math.max(0,Math.min(1,t)); const d=Math.hypot(x-A.x-dx*t,z-A.z-dz*t), over=(e.w||3)/2+M-d; if (over>best.over) best={over, w:e.w, s:e.street||'', k:e.k}; } } return best; };
 const G=ZSB.lines?ZSB.lines.filter(l=>l.P.some(p=>p.x>4380&&p.x<4840&&p.z>-6120&&p.z<-5660)).map(l=>l.P.filter(p=>p.x>4380&&p.x<4840&&p.z>-6120&&p.z<-5660)):[];
 const gl=(x,z)=>{ let d=1e9; for (const P of G) for (const p of P) d=Math.min(d,Math.hypot(p.x-x,p.z-z)); return d; };
 RB_GEO(terrainH).filter(F=>RX.test(F.name)).forEach(F=>{ const P=F.w.p, seen=new Set(); let n=0, nw=0, worst={over:-1e9}, at=null, hi=-1e9, gmin=1e9, gat=null, wn={}, wl=[];
   for (let i=0;i<P.length;i+=3){ const x=P[i], y=P[i+1], z=P[i+2]; hi=Math.max(hi,y); const key=Math.round(x*2)+','+Math.round(z*2); if (seen.has(key)) continue; seen.add(key); const th=terrainH(x,z); if (y>th+4) continue; const gd=gl(x,z); if (gd<gmin){ gmin=gd; gat=[+x.toFixed(1),+z.toFixed(1)]; } if (y>th+2.5) continue;
     const g=dist(x,z); if (g.over>0){ if ((g.w||3)>2){ n++; if (wl.length<6) wl.push([+x.toFixed(1),+z.toFixed(1),g.k,+g.over.toFixed(2)]); } else { nw++; wn[g.k]=(wn[g.k]||0)+1; } } if (g.over>worst.over){ worst=g; at=[+x.toFixed(1),+z.toFixed(1)]; } }
   out.bau.push({n:F.name, tri:(F.w.p.length+F.g.p.length)/9, y0:+F.y0.toFixed(1), sockel:+(F.y0-F.yG).toFixed(1), hoehe:+(hi-F.y0).toFixed(1), aufFahrbahn:n, wo:wl, aufFussweg:nw, fusswege:wn, naechste:{abstandZumRand:+(-worst.over).toFixed(1), w:worst.w, k:worst.k, at}, gleis:{abstand:+gmin.toFixed(1), at:gat}}); });
 const KA=[[4620.42,-6036.72],[4648.56,-6002.63],[4637.63,-6002.75],[4625.25,-5998.94],[4614.69,-5999.13],[4604.13,-5999.63],[4594.38,-5999.5],[4682.75,-6000.56],[4685.25,-5991.69],[4724.69,-5993.94],[4718.63,-5829.99],[4657.81,-5828.59],[4651.43,-5799.72],[4594.75,-5732.81],[4496.56,-5922.03]];
 if (GT.bi) GT.bi.forEach(l=>l.forEach(b=>{ for (const t of KA) if (Math.hypot(b.cx-t[0],b.cz-t[1])<3) out.kasten.push([b.cx,b.cz,!!b.gone]); }));
 out.kastenSichtbar=0; scene.traverse(o=>{ if (o.isMesh && /^ringbau_(p|q|r)/.test(o.name)) (out.netze=out.netze||[]).push([o.name,o.geometry.attributes.position.count/3]); });
 return out; })()
