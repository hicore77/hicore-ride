// 0.436.0 Ziehende Wolken blitzen nicht mehr auf: Schnipsel für tbau.js (DIR=/tmp/w1 W=insel GFX=0.7 node tbau.js; nach BEREIT cp twolkenblitz_snip.js /tmp/w1/in/), ca. 20 s
// Lässt den Himmel je Wetterlage 4 min mit 30 Bildern/s laufen (ohne Zeichnen) und vergleicht für jede Wolke das Bild davor: `blitze` = Bilder, in denen die Helligkeit sichtbarer Wolken um mehr als 3 % springt
// und im nächsten Bild zurück; `je_min`, `sprung` = größter Sprung in %; `deckung` = größter Sprung der Deckkraft einer Wolke (alte und neue Beleuchtung zusammen) in Prozentpunkten, `plopp_je_min` = Sprünge über 4 Punkte.
// alt = window.OLD_CLDBLITZ. Soll neu: blitze 0, plopp 0
(()=>{ const o={}, dt=1/30, sv=[ATMO.wx,ATMO.tod,SZN.sel,SZN.day,SZN.W,SZN.act,window.SZN_DAY]; if (!ATMO.spray) ATMO.setup(); if (!ATMO.base) ATMO.capture(); camera.position.set(0,terrainH(0,0)+3,0);
 const lum=c=>c.r*0.3+c.g*0.59+c.b*0.11;
 for (const [jz,tag,lage] of [['sommer',1,'quell'],['herbst',3,'aufgelockert'],['herbst',4,'bedeckt'],['herbst',4,'regen'],['winter',2,'bedeckt']]){ const T=o[jz+' '+lage]={}; for (const alt of [1,0]){ window.OLD_CLDBLITZ=alt; window.SZN_DAY=tag; SZN.sel=jz; SZN.resolve(WORLD.id); SZN.newDay(); window.WK_LAGE=lage; ATMO.apply();
   for (let i=0;i<120;i++) ATMO.update(0.25); for (const c of CLD.L) CLD.spawn(c,true); for (let i=0;i<20;i++) ATMO.update(0.25);
   let ap=0; const a0=ATMO.apply; ATMO.apply=function(){ ap++; return a0.apply(this,arguments); }; let P=new Map(), bl=0, mx=0, dk=0, pl=0, prev=0, wer=null, vis=0; const N=240*30;
   for (let i=0;i<N;i++){ ATMO.update(dt); let s=0, n=0; const Q=new Map(); for (const c of CLD.L) c.sl.forEach((q,j)=>{ const A=q.sp&&q.sp.visible?q.sp.material.opacity:0, B=q.nx&&q.nx.visible?q.nx.material.opacity:0, a=1-(1-A)*(1-B), l=q.sp?lum(q.sp.material.color):0, k=c.tb+'_'+c.ph+'_'+j; Q.set(k,[a,l]); const p=P.get(k); if (p){ if (a>0.1 && p[0]>0.1){ s+=l/Math.max(p[1],1e-4)-1; n++; } const d=Math.abs(a-p[0]); if (d>dk) dk=d; if (d>0.04) pl++; } }); P=Q; vis+=n;
     const m=n?s/n:0; if (Math.abs(m)>Math.abs(mx)) mx=m; if (m>0.03) bl++; }
   ATMO.apply=a0; T[alt?'alt':'neu']={blitze:bl, je_min:+(bl/4).toFixed(1), sprung_prozent:+(mx*100).toFixed(1), wetter_neu_gesetzt_je_min:+(ap/4).toFixed(1), deckung_punkte:+(dk*100).toFixed(1), plopp_je_min:+(pl/4).toFixed(1), wolken_sichtbar:Math.round(vis/N/2)}; } }
 window.OLD_CLDBLITZ=0; window.WK_LAGE=null; [ATMO.wx,ATMO.tod,SZN.sel,SZN.day,SZN.W,SZN.act,window.SZN_DAY]=sv; SZN.resolve(WORLD.id); ATMO.apply(); return o; })()
