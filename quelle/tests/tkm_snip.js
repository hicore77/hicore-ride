// 0.165.0 Kloster St. Marienthal: Schnipsel für sitzung.js (AT='[12880,-16462]' node sitzung.js; cp tkm_snip.js /tmp/sess/in/k.js).
// Prüft: Bauten gebaut (Dreiecke, Sockel, Höhe), Region-Kästen weg, keine bodennahe Ecke auf einer Fahrbahn/einem Radweg (alle Kanten aus gnRG im Umkreis, Rand M=0,3 m), Netze in der Szene.
(()=>{ const M=0.3, C=[13020,-16450], out={bau:[], kasten:[], netze:[]}; const E=gnRG().edges.filter(e=>e.P&&e.P.some(p=>Math.hypot(p.x-C[0],p.z-C[1])<260));
 out.kanten=E.length;
 const dist=(x,z)=>{ let best={over:-1e9}; for (const e of E){ const P=e.P; for (let i=1;i<P.length;i++){ const A=P[i-1], B=P[i], dx=B.x-A.x, dz=B.z-A.z, l2=dx*dx+dz*dz||1; let t=((x-A.x)*dx+(z-A.z)*dz)/l2; t=Math.max(0,Math.min(1,t)); const d=Math.hypot(x-A.x-dx*t,z-A.z-dz*t), over=(e.w||3)/2+M-d; if (over>best.over) best={over, w:e.w, k:e.k, id:e.id}; } } return best; };
 const keys=['kmkirche','kmabtei','kmkonvent','kmkapelle','kmjoseph','kmpropst','kmgesinde','kmbrau','kmhof'];
 keys.forEach(k=>RB_GEO(terrainH,k).forEach(F=>{ const P=F.w.p, seen=new Set(); let n=0, worst={over:-1e9}, at=null, hi=-1e9;
   for (let i=0;i<P.length;i+=3){ const x=P[i], y=P[i+1], z=P[i+2]; hi=Math.max(hi,y); const key=Math.round(x*2)+','+Math.round(z*2); if (seen.has(key)) continue; seen.add(key); const th=terrainH(x,z); if (y>th+2.5) continue; const g=dist(x,z); if (g.over>0) n++; if (g.over>worst.over){ worst=g; at=[+x.toFixed(1),+z.toFixed(1)]; } }
   out.bau.push({k, n:F.name, tri:Math.round((F.w.p.length+F.g.p.length)/9), sockel:+(F.y0-F.yG).toFixed(1), hoehe:+(hi-F.y0).toFixed(1), aufFahrbahn:n, naechste:{rand:+(-worst.over).toFixed(1), w:worst.w, k:worst.k, at}}); }));
 if (GT.bi) GT.bi.forEach(l=>l.forEach(b=>{ if (Math.hypot(b.cx-C[0],b.cz-C[1])<200) out.kasten.push([+b.cx.toFixed(1),+b.cz.toFixed(1),b.k,!!b.rg]); }));
 scene.traverse(o=>{ if (o.isMesh && /^ringbau_/.test(o.name) && /km/.test(o.name)) out.netze.push([o.name,o.geometry.attributes.position.count/3]); });
 out.zk=window.ZK&&ZK.info?ZK.info:null; out.gelaende=[terrainH(13060,-16420),terrainH(12960,-16450),terrainH(13060,-16540),terrainH(13000,-16380)].map(v=>+v.toFixed(1));
 return out; })()
