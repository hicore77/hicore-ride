// 0.139.0 Wertungen nur am Stück (Sprint/Berg/KOM): Schnipsel für sitzung.js (W=insel|elbe|dolo|zittau node sitzung.js; cp tseg_snip.js /tmp/sess/in/s.js).
// Je Runde der Welt 2 Umläufe ohne Zeichnen: Starts/Ziele (Zeit gegen Länge/Tempo), Abbrüche mit Grund, Hinweise „in … m“ (wo der erste kam).
// Dazu Fehlfälle: mitten in eine Wertung setzen (darf nicht zählen, kein Hinweis), in der Wertung umdrehen (Abbruch), in der Wertung abbiegen (Graph-Welten).
(()=>{ const W=WORLD.id, def=WORLDS.find(w=>w.id===W), V=10, DT=0.4, out={W, segs:SEG.segs().map(sg=>({id:sg.id, len:Math.round(sg.cu[sg.cu.length-1]), hw:+sg.hw.toFixed(1), p0:[Math.round(sg.P[0].x),Math.round(sg.P[0].z)]})), runs:[]};
 const tst=window.toast; window.toast=()=>{}; const oReal=SEG.real; SEG.real=()=>true; const B0=JSON.stringify(SEG.bests()); const fin=[]; const of=SEG.finish.bind(SEG); SEG.finish=(a,t)=>{ fin.push({id:a.sg.id, t:+t.toFixed(2), soll:+((a.sg.cu?a.sg.cu[a.sg.cu.length-1]:a.sg.len)/V).toFixed(2), km:+(S.odo/1000).toFixed(3)}); };
 const drive=(m, hook)=>{ const ev=[]; let odo=0, lastWhy=SEG.why, lastNext=null, k=0; S.running=true; S.ut=null; S.paused=false; SEG._pp=null; SEG._pt=null;
   while (odo<m && k<60000){ S.speed=V; S.segT=(S.segT||0)+DT; S.dist+=(S.dir||1)*V*DT; odo+=V*DT; S.odo=odo; if (!NET || !NET.graph){ if (S.dist<0) S.dist+=L; if (!NET && S.dist>=L) S.dist-=L; } try{ netStep(); }catch(e){} if (NET && NET.graph && (S.dist>L-2)) break;
     if (hook) hook(odo, ev); SEG.step(DT);
     for (const a of SEG.act) if (a.pos && !a.seen){ a.seen=1; ev.push('start '+a.sg.id+' @'+Math.round(odo)); }
     if (SEG.why!==lastWhy){ lastWhy=SEG.why; ev.push('ende '+SEG.why+' @'+Math.round(odo)); }
     const n=SEG.next&&SEG.next.ah<250?SEG.next.sg.id:null; if (n!==lastNext){ lastNext=n; if (n) ev.push('hinweis '+n+' '+Math.round(SEG.next.ah)+'m @'+Math.round(odo)); }
     k++; }
   return ev; };
 const runs=(RD_DEF[W]||[]).filter(r=>!r.zuf).filter((r,i)=>!window.SEGN||i%window.SEGN===0), gr=!!(NET&&NET.graph), where={};
 const apply=(r)=>{ if (r&&r.b) BIKE=r.b; store.set(rdKey(W), r?r.id:''); resetRide(); if (gr && !r){ zgApplyStart(gr&&W==='dolo'?{x:5877.5, z:-5542.8}:{x:NET.base?NET.base.pts[0].x:0, z:NET.base?NET.base.pts[0].z:0}); } try{ rdApply(def); }catch(e){} };
 try{
  for (const r of runs.concat(gr?[null]:[])){ apply(r); /* wo liegen die Startlinien auf dieser Strecke (für die Fehlfälle) */ const d0=S.dist, dir=S.dir||1; let q0=posAt(d0);
    for (let k=4; k<(gr?L-d0:L); k+=4){ const q1=posAt(d0+dir*k); for (const sg of SEG.segs()) if (!where[sg.id] && SEG.cross(sg,0,q0,q1)>=0) where[sg.id]={r, dS:d0+dir*(k-4), dir}; q0=q1; }
    fin.length=0; const ev=drive(gr?Math.min(L,window.SEGKM||45000):L*2.02); out.runs.push({r:r?r.id:'start', L:Math.round(L), dir:S.dir, ev:ev.slice(0,40), fin:fin.slice()}); }
  out.ohne=SEG.segs().filter(sg=>!where[sg.id]).map(sg=>sg.id);
  for (const sg of SEG.segs()){ const w=where[sg.id]; if (!w) continue; const len=sg.cu[sg.cu.length-1];
    const place=(u)=>{ apply(w.r); S.dist=w.dS+w.dir*u; return 0; };
    // a) mitten hinein (40 % der Länge): kein Ziel, kein Hinweis auf dieselbe Wertung
    fin.length=0; place(len*0.4); let ev=drive(Math.min(len*0.8, 3000)); out.runs.push({fall:'mitten '+sg.id, ev:ev.slice(0,12), fin:fin.slice()});
    // b) 60 m vor dem Start los, nach 45 % umdrehen
    fin.length=0; place(-60); let turned=false; ev=drive(Math.min(len*0.45,3000)+60+80, (o,e)=>{ if (!turned && o>60+Math.min(len*0.45,3000)){ turned=true; if (gr){ S.ut=null; S.dir=-1; try{ gReverse(); }catch(x){ e.push('gReverse '+x.message); } } else S.dir=-(S.dir||1); meP.dir=S.dir; e.push('umgedreht @'+Math.round(o)); } }); out.runs.push({fall:'umdrehen '+sg.id, ev:ev.slice(0,12), fin:fin.slice()});
    // c) 60 m vor dem Start los, ganz durch (muss zählen, Zeit ≈ Länge/Tempo)
    fin.length=0; place(-60); ev=drive(len*1.03+120); out.runs.push({fall:'ganz '+sg.id, ev:ev.slice(0,12), fin:fin.slice()});
  }
 }catch(e){ out.fehler=String(e.stack).slice(0,900); }
 SEG.finish=of; window.toast=tst; SEG.real=oReal; store.set(SEG.key(), JSON.parse(B0)); return out; })()
