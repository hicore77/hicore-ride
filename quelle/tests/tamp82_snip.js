// 0.82.0 Schnipsel für sitzung.js: Bericht je OSM-Ampelpunkt (Anlage oder Grund), Anlagen mit Zufahrten, Kontrollen (Haltelinie auf Fahrbahn, Abstand Signal-Haltelinie)
(()=>{ const out={n:AMP.n, sl:AMP.sl.length, lamps:AMP.lamps?AMP.lamps.im.count:0, G:!!AMP.G};
 out.inst=AMP.inst.map(I=>({id:I.id, k:I.kind, x:Math.round(I.x), z:Math.round(I.z), nax:I.nax, T:I.prog.T, ap:I.ap.map(a=>[(a.E.street||gWayName(a.E)||'?'), a.ax, a.E.kind+a.E.c, a.ow?1:0, Math.round(a.sd||0)])}));
 out.rep=AMP.rep.map(r=>[r.id, r.k, Math.round(r.x), Math.round(r.z), r.st, r.inst!=null?r.inst:null, r.why||'']);
 const G=AMP.G; let off=0; if (G) for (const s of AMP.sl){ const q=G.roadAt(s.x,s.z,30); if (!q || q.d>1.5) off++; } out.slOffRoad=off;
 return out; })()
