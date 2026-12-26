/* 0.322.0 Schnellweg beim Zeichnen (FASTR) und Rad in wenigen Netzen: im laufenden Spiel (Sonneninsel, WebGL-Prüfsitzung, vorher snip_lib laden) alt gegen neu.
   zeit: Rechenzeit je Bild (ms), eigene Uniform-Schreibvorgänge und Puffer-Uploads je Bild, stehend und fahrend.
   bild: Bildvergleich an drei Orten; „neu_alt“ darf nicht schlechter sein als „alt_alt“ (Wind und Wolken bewegen sich zwischen zwei Bildern).
   rad: gezeichnete Netze am eigenen Rad mit Fahrer [Netze, davon im Schatten] */
(async()=>{ const R=renderer, B=R.backend, out={zeit:{}, bild:{}}, pr=R.getPixelRatio(), size=k=>{ R.setPixelRatio(k); R.setSize(innerWidth,innerHeight,false); }, ruhe=()=>new Promise(r=>setTimeout(r,20));
  const C={ub:0, ua:0}, ub=B.updateBinding, au=B.attributeUtils, u0=au.updateAttribute; B.updateBinding=function(){ C.ub++; return ub.apply(this,arguments); }; au.updateAttribute=function(){ C.ua++; return u0.apply(this,arguments); };
  const F=30, lauf=()=>{ const T=[]; for (let i=0;i<F;i++){ const t=performance.now(); __STEP(1); T.push(performance.now()-t); } return T.sort((a,b)=>a-b); };
  size(0.12);   /* kleine Auflösung: gemessen wird die Rechenzeit, nicht das Zeichnen */
  for (const fahrt of [false,true]) for (const neu of [false,true]){ FASTR.on=neu; __ride(900,12); S.paused=false; if (fahrt){ $('simW').value=250; meP.v=8; __STEP(12); }
    FASTR.st={voll:0,teil:0,frei:0,spar:0}; C.ub=C.ua=0; const T=lauf(), st={}; for (const k in FASTR.st) st[k]=Math.round(FASTR.st[k]/F);
    out.zeit[(fahrt?'fahrt ':'stand ')+(neu?'neu':'alt')]={mittel:+T[F/2].toFixed(1), min:+T[0].toFixed(1), uniform:Math.round(C.ub/F), puffer:Math.round(C.ua/F), st}; GFXR.lastF=performance.now(); await ruhe(); }
  B.updateBinding=ub; delete au.updateAttribute; $('simW').value=0; size(1);
  const W=R.domElement.width, H=R.domElement.height, c=document.createElement('canvas'); c.width=W; c.height=H; const x=c.getContext('2d',{willReadFrequently:true});
  const bild=n=>{ for (let i=0;i<n;i++) __STEP(1,0.0001); x.drawImage(R.domElement,0,0); return x.getImageData(0,0,W,H).data; };
  const psnr=(p,q)=>{ let s=0; for (let i=0;i<p.length;i++) if (i%4!==3){ const e=p[i]-q[i]; s+=e*e; } return +(10*Math.log10(65025/(s/(p.length*0.75)+1e-9))).toFixed(1); };
  for (const d of [300,900,1800]){ FASTR.on=true; __ride(d,10); S.paused=true; GFXR.lastF=performance.now(); const n1=bild(9); FASTR.on=false; const a1=bild(2), a2=bild(2); FASTR.on=true; const n2=bild(9); out.bild['km '+d/1000]={neu_alt:psnr(n1,a1), alt_alt:psnr(a1,a2), alt_neu:psnr(a2,n2)}; S.paused=false; await ruhe(); }
  let n=0, s=0; me.g.traverseVisible(o=>{ if (o.isMesh||o.isLine){ n++; if (o.castShadow) s++; } }); out.rad=[n,s]; out.err=GFXR.rerr; size(pr); return out; })()
