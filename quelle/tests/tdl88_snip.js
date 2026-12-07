/* 0.88.0 Dolomiten-Bäche: je Bach Spiegel nie steigend (OSM-Richtung), Stufen, Hindernisse, Deko-Netze, Wassermaterial. In sitzung.js mit W=dolo; alt PRE='window.OLD_DL88=1' */
(()=>{ const P=DL88.pl||[], r={an:dl88On(), det:zfDet(), baeche:P.length, steigend:0, steigendBaeche:0, maxStufe:0, stufenOhneFall:0, hindernisseAufStrasse:0, st:DL88.st};
 P.forEach(s=>{ let up=0; for (let i=1;i<s.n;i++) if (s.WY[i]>s.WY[i-1]+1e-4) up++; r.steigend+=up; if (up) r.steigendBaeche++;
   s.WR.forEach(([i,h])=>{ r.maxStufe=Math.max(r.maxStufe,+h.toFixed(2)); if (s.WY[i]-s.WY[i+1]<0.2) r.stufenOhneFall++; });
   s.FE.forEach(f=>{ const g=gnNear(s.X[f[1]],s.Z[f[1]],30); if (g.k>=0 && g.d<g.w/2+s.HW[f[1]]+2) r.hindernisseAufStrasse++; }); });
 dl88Step(true); let tri=0, nm={}; DL88.ch.forEach(ch=>(ch.ms||[]).forEach(m=>{ const g=m.geometry; tri+=(g.index?g.index.count:g.attributes.position.count)/3; nm[m.name]=(nm[m.name]||0)+1; })); r.decoNetze=nm; r.decoDreiecke=Math.round(tri); r.felder=DL88.ch.length; r.gebaut=DL88.ch.filter(c=>c.ms).length;
 const wb=worldGroup.getObjectByName('bergbach'); if (wb){ const a=wb.geometry.attributes; r.wasser={vert:a.position.count, fl4:!!a.fl4, ed:!!a.ed, mat:wb.material.type}; }
 return r; })()
