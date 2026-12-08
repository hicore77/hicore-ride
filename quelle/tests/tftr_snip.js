// 0.118.0 Feldtraktor Sonneninsel: Schnipsel für sitzung.js (W=insel node sitzung.js; cp tftr_snip.js /tmp/sess/in/x.js).
// Liefert Felder (Bahnen, Länge, Abstand zur Strecke), Modell, Zeitraffer über ein ganzes Feld (Egge immer hinter dem Traktor, Streifen wächst nur, Gerät nie auf der Straße).
// Bild: window._camFix=[x,y,z,zx,zy,zz] setzen und {shot:'datei.jpg',wait:30} zurückgeben. Alt: PRE='window.OLD_FTR=1'.
(()=>{ if (!FTR.on) return {ftr:'aus', alt:critters.filter(c=>c.kind==='traktor').length};
 const out={st:FTR.st, felder:[]};
 for (const F of FTR.list){ const D0=F.D; let maxEg=0, minRoad=1e9, shrink=0, last=0, work=0, n=0; F.D=0; F.rv.fill(0); F.I=null;
   for (let t=0;t<F.len/FTR.vT+40;t+=0.1){ ftrStep1(F,0.1); const tp=F.tr.position, ep=F.eg.position; maxEg=Math.max(maxEg, Math.hypot(tp.x-ep.x,tp.z-ep.z)); minRoad=Math.min(minRoad, roadD(tp.x,tp.z), roadD(ep.x,ep.z));
     const c=F.so.geometry.drawRange.count; if (c<last) shrink++; last=c; if (F.work) work++; n++; if (F.D>=F.len) break; }
   const total=F.N*F.NR*F.rowI; F.D=D0; F.I=null; ftrStep1(F,0.01,true);
   out.felder.push({N:F.N, Lf:+F.Lf.toFixed(1), weg:+F.len.toFixed(0), C:F.C.map(v=>+v.toFixed(0)), modell:F.c && TRAFFIC.typesN[F.c.ti] ? (F.tr.children.length+' Teile') : '?', raeder:(F.c.wh||[]).length, hb:+F.hb.toFixed(2), maxAbstandEgge:+maxEg.toFixed(2), minStrasse:+minRoad.toFixed(1), schrumpft:shrink, streifenAmEnde:+(last/total).toFixed(3), arbeitAnteil:+(work/n).toFixed(2), sekunden:+(n/10).toFixed(0)}); }
 return out; })()
