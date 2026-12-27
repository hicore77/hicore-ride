/* 0.337.0 Anker + Schnellweg in Kachelwelten (thalt.js, vorher thalt_lib_snip.js und tueb_snip.js). Zwei Läufe vergleichen: ohne und mit PRE='window.OLD_ANKER=1'.
   zeit: Rechenzeit je Bild ohne das eigentliche Zeichnen (Zeichenaufrufe ausgelassen), stehend und fahrend, dazu Wert- und Puffer-Uploads. Bilder an festen Stellen mit angehaltener Fahrt. */
(async()=>{ const R=renderer, B=R.backend, out={imgs:{}, zeit:{}}, C={ub:0, ua:0}, dr=B.draw, ub=B.updateBinding, au=B.attributeUtils, u0=au&&au.updateAttribute, D=window.__AD||[600,3000,20000];
  for (const d of D){ if (d>=L) continue; __go(d,3000); S.paused=true; __STEP(3,0.0001); out.imgs['a'+d]=__pic(0.92); S.paused=false; GFXR.lastF=performance.now();
    B.draw=()=>{}; B.updateBinding=function(){ C.ub++; return ub.apply(this,arguments); }; if (u0) au.updateAttribute=function(){ C.ua++; return u0.apply(this,arguments); };
    for (const f of [0,1]){ if (f){ $('simW').value=250; meP.v=8; } __STEP(15); C.ub=C.ua=0; FASTR.st={voll:0,teil:0,frei:0,spar:0}; const T=[]; for (let i=0;i<60;i++){ const t=performance.now(); __STEP(1); T.push(performance.now()-t); } T.sort((a,b)=>a-b);
      out.zeit[d+(f?' fahrt':' stand')]={med:+T[30].toFixed(2), min:+T[0].toFixed(2), wert:Math.round(C.ub/60), puffer:Math.round(C.ua/60), voll:Math.round(FASTR.st.voll/60), frei:Math.round((FASTR.st.frei+FASTR.st.teil)/60)}; GFXR.lastF=performance.now(); }
    $('simW').value=0; meP.v=0; B.draw=dr; B.updateBinding=ub; if (u0) delete au.updateAttribute; await new Promise(r=>setTimeout(r,20)); }
  out.err=GFXR.rerr; out.anker=camera._ank; return out; })()
