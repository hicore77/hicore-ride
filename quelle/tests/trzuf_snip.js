// 0.127.0/0.129.0 Zufallsrunde (0.129.0: neue Längen, Bergziele): Schnipsel für sitzung.js (W=zittau; cp trzuf_snip.js /tmp/sess/in/z.js, erst nach BEREIT).
// Je Rad × Profil × 2 Längen: 30 Kandidaten würfeln (Zeit, km, Hm, Profil getroffen?, Doppelstücke, Spitzkehren); dann je Rad eine Zufallsrunde als Hauptrunde setzen und ohne Zeichnen abfahren.
(()=>{ const out=[], def=WORLDS.find(w=>w.id==='zittau'), T=[], tst=window.toast, B0=BIKE, SP0=START_PICK; window.toast=m=>{ T.push(m); };
 const starts=[null,{x:4672,z:-5131,n:'Zittau'},{x:-5532,z:-5180,n:'Großschönau'}];
 try{ for (const b of ['road','gravel','mtb']) for (const prof of RD_ZPROF) { const Ls=RD_ZLEN[b]; for (const len of [Ls[1],Ls[Ls.length-1]]) { START_PICK=starts[(out.length)%3]; BIKE=b; const t0=performance.now(); const G=rdZInit({b,prof,len}); while (G.n<30) rdZTry(G); const ms=Math.round(performance.now()-t0), B=G.best;
   out.push({b,prof,len,st:G.s.n,ms,ok:G.ok,f:+G.f.toFixed(2),km:B&&B.km,up:B&&B.up,hit:B?rdProfil(b,B.km,B.up):null,dup:B&&Math.round(B.dup*100),zig:B&&B.zig,berg:B&&B.berg}); } }
  for (const b of ['road','gravel','mtb']){ BIKE=b; START_PICK=null; store.set('rdZuf_'+b,{prof:'hügelig',len:RD_ZLEN[b][1]}); store.set(rdKey('zittau'),'zufall'); resetRide(); const t0=performance.now(); rdApply(def); const o={sim:b, ms:Math.round(performance.now()-t0), act:!!RD.act, km:+(L/1000).toFixed(2), toast:T.slice(-1)[0]};
   const main=NET.main; let steps=0, changed=0; S.running=true; S.ut=null; S.paused=false; while (steps<20000 && S.dist<L-6){ S.speed=9; S.dist+=5; netStep(); if (NET.cur!==main) changed++; steps++; } o.changed=changed; o.left=RD.left; o.rdDef=rdGet('zittau').w?'gespeichert':'fehlt'; out.push(o); }
 }catch(e){ out.push({fehler:String(e.stack).slice(0,900)}); }
 BIKE=B0; START_PICK=SP0; window.toast=tst; return out; })()
