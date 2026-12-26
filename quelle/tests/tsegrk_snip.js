// 0.296.0 Bestenliste + Gegenrichtung + Trikot (Schnipsel für W=insel node sitzung.js; cp tsegrk_snip.js /tmp/sess/in/k.js, erst nach BEREIT).
// Fährt jede Wertung (auch _r) ganz durch: einmal gültig (real), einmal Test. Prüft: Panel sichtbar, Inhalt, eigene Liste wächst nur bei gültig, Trikot frisch nur nach gültig.
// Ohne Server (Cloud): Gesamtliste = Raum, Führung = eigene Bestzeit. Mit window.__RKSHOT='sprint_r' bleibt das Panel für ein Bildschirmfoto stehen.
(()=>{ const out={segs:SEG.segs().map(sg=>({id:sg.id, rev:!!sg.rev, len:Math.round(sg.cu[sg.cu.length-1]), p0:[Math.round(sg.P[0].x),Math.round(sg.P[0].z)], p1:[Math.round(sg.P[sg.P.length-1].x),Math.round(sg.P[sg.P.length-1].z)], dy:+(sg.P[sg.P.length-1].y-sg.P[0].y).toFixed(1)})), fall:[]};
 const tst=window.toast, toasts=[]; window.toast=m=>toasts.push(m); const oReal=SEG.real, B0=JSON.stringify(SEG.bests()), X0=JSON.stringify(store.get(SEGRK.key(),{})); store.set(SEG.key(),{}); store.set(SEGRK.key(),{}); LEAD.fresh={};
 const V=10, DT=0.4;
 const ride=(sg, real)=>{ SEG.real=()=>real; const len=sg.cu[sg.cu.length-1]; // Startpunkt finden: Strecke absuchen, wo die Startlinie in Fahrtrichtung überquert wird
   let found=null; for (const dir of [1,-1]){ for (let d=0; d<L && !found; d+=4){ const q0=posAt(d), q1=posAt(d+dir*4); if (SEG.cross(sg,0,q0,q1)>=0) found={d,dir}; } if (found) break; }
   if (!found) return {id:sg.id, fehler:'Start nicht gefunden'};
   S.running=true; S.ut=null; S.paused=false; S.dir=found.dir; meP.dir=found.dir; S.dist=found.d-found.dir*60; SEG._pp=null; SEG._pt=null; SEG.act=SEG.act.filter(a=>!a.pos); SEGRK.d=null; SEGRK.T=0;
   let odo=0, k=0; while (odo<len+140 && k<20000){ S.speed=V; S.segT=(S.segT||0)+DT; S.dist+=S.dir*V*DT; if (S.dist<0) S.dist+=L; if (S.dist>=L) S.dist-=L; odo+=V*DT; SEG.step(DT); k++; if (SEGRK.d) break; }
   const el=$('segrk'), d=SEGRK.d; return {id:sg.id, real, dir:found.dir, t:d?d.t:null, soll:+(len/V).toFixed(1), ok:d?d.ok:null, panel:el.style.display, txt:el.textContent.replace(/\s+/g,' ').slice(0,260), mine:SEGRK.mineList().length, fresh:Object.assign({},LEAD.fresh), jersey:LEAD.jerseyFor('me',$('jersey').value)}; };
 try{ for (const sg of SEG.segs()){ out.fall.push(ride(sg,false)); out.fall.push(ride(sg,true)); out.fall.push(ride(sg,true)); }
   // Trikot-Menü ohne Server: nicht wählbar
   out.opts=[...$('jersey').options].map(o=>o.value);
   // Weltwechsel-Ersatz: build() löscht fresh
   const f0=Object.assign({},LEAD.fresh); LEAD.fresh={}; out.nachWelt=LEAD.jerseyFor('me',$('jersey').value); LEAD.fresh=f0;
   // hold simuliert: Sprint führt -> Option da; verloren -> Option weg, Auswahl zurück
   LEAD.hold={'insel|sprint':true}; LEAD.opts(); out.optsHold=[...$('jersey').options].map(o=>o.value); $('jersey').value='sprint'; out.mitHold=LEAD.jerseyFor('me','sprint');
   LEAD.hold={}; LEAD.opts(); out.optsLost=[...$('jersey').options].map(o=>o.value); out.selLost=$('jersey').value; out.lostFor=LEAD.jerseyFor('me','sprint');
 }catch(e){ out.fehler=String(e.stack).slice(0,900); }
 out.toasts=toasts.slice(0,20); window.toast=tst; SEG.real=oReal; store.set(SEG.key(),JSON.parse(B0)); store.set(SEGRK.key(),JSON.parse(X0)); LEAD.fresh={};
 if (window.__RKSHOT){ const sg=SEG.segs().find(x=>x.id===window.__RKSHOT); SEGRK.done(sg, 31.4, true); SEGRK.T=1e9; document.querySelectorAll('body>div').forEach(e=>{ e.style.visibility=''; }); out.shot='/tmp/rk.jpg'; out.wait=3; }
 return out; })()
