/* 0.557.0 Fährt ein normales Konto dasselbe wie der Admin? (Heiko 31.12.2026: mit einem anderen Konto ruckelt es.) In thalt.js laden (WG=1), einmal mit PRE bloom=1 (Admin) und einmal mit MITGLIED=1, dann vergleichen (Aufruf in docs/TESTS.md).
   a) alles, was das Bild bestimmt, b) 40 s Fahrt mit Verkehr: Shader-Einstellungen, die mitten im Bild gebaut werden (Soll: je Konto gleich viele, höchstens ein paar Dutzend), davon je Bild höchstens,
   c) Bloom mitten in der Fahrt aus und wieder an (Speichergrenze am iPad): Soll fast 0, d) der Bildraten-Regler mit einer nachgestellten Grafikkarte: was kommt heraus? */
(async()=>{ const W=t=>new Promise(r=>setTimeout(r,t)), o={ver:HR_VER, webgpu:!!renderer.backend.isWebGPUBackend, admin:ADMUI.on(), welt:WORLD.id};
 o.bild={bloom:POST.on, aufloesungAuto:DRES.on(), gfx:$('gfx').value, dpr:renderer.getPixelRatio(), basis:DRES.base, k:DRES.k, schatten:[sun.shadow.mapSize.x,sun.shadow.mapSize.y], lite:LITE, baeumeR:GFX_TREE_R, ktx:VERS.sig(), kz:KZ.on, grenzeMB:GSP.B, regler:RUHE.on(), bots:bots.length, tod:$('tod').value};
 /* b) */
 const B=renderer.backend, P=B.createRenderPipeline, I=renderer.info, L=[], F={}; let bi=0, z=0, dz=0; const pt=q=>{ const a=[]; while (q&&a.length<3){ a.push(q.name||q.type); q=q.parent; } return a.join('<'); };
 B.createRenderPipeline=function(ro,pr){ if (!pr){ L.push(bi+' '+pt(ro.object)+' '+ro.material.type); F[bi]=(F[bi]||0)+1; } return P.apply(this,arguments); }; const dr=B.draw; B.draw=function(){ dz++; return dr.apply(this,arguments); };
 const fahr=async(N,z0)=>{ const e=z0+N; let cp=0, autos=0, sp=0; dz=0; for (bi=z0;bi<e;bi++){ const t=performance.now(); __STEP(1,33.3); cp+=performance.now()-t; autos=Math.max(autos,[...TRAFFIC.act].filter(c=>c.o&&c.o.visible).length); if (SPG.ia!=null) sp++; if (bi%10===9){ GFXR.lastF=performance.now(); await W(1); } } return {bilder:N, m:Math.round(S.dist), zeichenaufrufe:Math.round(dz/N), cpuMs:+(cp/N).toFixed(1), autos, bilderMitSpiegel:sp}; };
 try{ $('simW').value=250; TRAFFIC.nextT=0; meP.v=9; await fahr(40,0); L.length=0; for (const k in F) delete F[k];
  o.fahrt=await fahr(window.__KN||1200,40); o.fahrt.imBildGebaut=L.length; o.fahrt.jeBildHoechstens=Math.max(0,...Object.values(F)); o.fahrt.liste=L.slice(0,25);
  /* c) */ if (!window.__KKURZ){ const b0=POST.on; L.length=0; POST.on=!b0; const c=await fahr(12,5000); o.bloomUmschalten={gebaut:L.length, erste:L.slice(0,5)}; L.length=0; POST.on=b0; await fahr(12,6000); o.bloomZurueck={gebaut:L.length}; } }
 finally{ B.createRenderPipeline=P; B.draw=dr; }
 /* d) Grafikkarte nachstellen: Bildzeit = (fest + Pixel × k²) × (Bäume 60 m spart t), Bildschirm 60 Hz. voll = FPS bei 100 % */
 const regler=(voll,mehr)=>{ const T=100000, k0='hicoreRide.ruheMem.'+selWorld, K=RUHE.key(), alt=localStorage.getItem(K), sv={k:DRES.k, st:RUHE.st, cap:FCAP.cap, nx:FCAP.next, run:RUHE.run}; localStorage.removeItem(K); const ms=1000/voll, V=[]; let now=T; RUHE.start(now); RUHE.lw=now;
  const fps=(t)=>{ let m=ms*(0.45+0.55*DRES.k*DRES.k)*(LAST.st?0.94:1)*(mehr&&t>60?mehr:1); let f=1000/m; if (FCAP.cap) f=Math.min(30,f); return Math.min(60,f); };
  for (let i=0;i<150;i++){ now+=2000; const f=fps((now-T)/1000); V.push([Math.round(f),Math.round(DRES.k*100),LAST.st,FCAP.cap?30:0]); RUHE.win(f,20,now); } const E=V.slice(90), m=E.reduce((a,b)=>a+b[0],0)/E.length;
  if (alt==null) localStorage.removeItem(K); else localStorage.setItem(K,alt); FCAP.cap=sv.cap; FCAP.next=sv.nx; RUHE.setSt(sv.st); DRES.set(sv.k); RUHE.run=sv.run; return {fpsBei100:voll, mehrlast:mehr||1, nach1min:V[29].join('/'), nach3bis5min_fps:Math.round(m), ende:V[149].join('/')}; };
 o.regler=['FPS / Auflösung % / Bäume 60 m / Grenze'].concat([56,50,46,42,34].map(v=>regler(v)),[regler(34,1.35)]); return o; })()
