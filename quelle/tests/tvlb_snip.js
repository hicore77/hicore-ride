// 0.121.0/0.123.0 Leben an den Villen (Sonneninsel): Schnipsel für sitzung.js (W=insel node sitzung.js; cp tvlb_snip.js /tmp/sess/in/a.js). Rassen je Haus in st.rassen.
// Liefert je Grundstück Hund (Rasse, Zaun offen?) und Mensch (Figur, stehen/gehen), dazu aktive Modelle. Mit window.__VLB_GO=i wird der Fahrer 35 m vor Grundstück i gestellt.
(()=>{ const r={on:VLB.on, st:VLB.st, nD:VLB.nD, nP:VLB.nP, houses:(AMB.houses||[]).length};
 r.lots=VLB.lots.map(o=>({i:o.i, d:Math.round(o.l.d), side:o.l.side, zaun:o.l.st, hund:o.dog?o.dog.r.n+(o.dog.o?'*':'')+' '+o.dog.st:'', mensch:o.pp?o.pp.fig+' '+o.pp.mode+(o.pp.W?'*':''):''}));
 r.ampel=(AMB.houses||[]).map(h=>(h.dog?'d':'')+(h.ppl?'p':'')+(h.kids?'k':'')+(h.vlb?'v':'')).join(',');
 return r; })()
