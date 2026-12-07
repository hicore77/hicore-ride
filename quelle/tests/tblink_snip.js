// 0.82.0 Blinker beim Abbiegen (Netzverkehr): für SIM s Zeitraffer jede Kreuzungsdurchfahrt aller Netzautos prüfen.
// unnoetigFolge = geradeaus geblinkt, aber die nächste Kreuzung (< 40 m) wird abgebogen; wende = 180-Grad-Kehre (Richtung nicht eindeutig). falschKombi = Gegenrichtung an einer Doppelkreuzung (zweiter Knoten < 22 m, dort abgebogen: meist richtig). Wahrheit = tatsächliche Drehung der Karosserie (c.hd 15 m vor bis 15 m nach dem Knoten). Gezählt: Abbiegen mit Blinker in Gegenrichtung (falsch),
// Abbiegen ohne Blinker (fehlt), Geradeaus mit Blinker (unnötig), Kreisel: links geblinkt / Ausfahrt ohne rechts.
// Aufruf in sitzung.js: cp tblink_snip.js /tmp/sess/in/x.js  (window.__BLOLD=1 vorher setzen = alte Logik)
(()=>{ const SIM=window.__BLSIM||400, dt=0.05, T=TRAFFIC; window.OLD_BLINK2=window.__BLOLD?1:0; const D=GN.rg; const res={unnoetigFolge:0, wende:0, falschKombi:0, durch:0, abb:0, ok:0, falsch:0, fehlt:0, unnoetig:0, gerade:0, rbN:0, rbLinks:0, rbAusOhne:0, bsp:[]};
  const st=new Map(); let t=0;
  for (let k=0;k<SIM/dt;k++){ t+=dt; try{ T.nvStep(dt, true); }catch(e){ res.fehler=String(e).slice(0,200); break; }
    for (const c of T.nv.cars){ if (!c.B || !c.o) continue; let S=st.get(c); if (!S){ S={j:new Map()}; st.set(c,S); }
      const bl=(c.blS && c.blT>0)?c.blS:0;
      for (let i=1;i<c.B.seg.length;i++){ const sg=c.B.seg[i]; if (T.nvDeg(sg.from)<3) continue; const ah=sg.s0-c.s; if (ah>30 || ah<-16) continue;
        let J=S.j.get(sg); if (!J){ if (ah<25) continue; J={L:0,R:0,h0:null,h1:null,node:sg.from,done:false,nb:c.B.seg.some((g2,i2)=>i2>0 && g2!==sg && T.nvDeg(g2.from)>=3 && Math.abs(g2.s0-sg.s0)<22), nx:c.B.seg.some((g2,i2)=>i2>0 && g2.s0>sg.s0+0.5 && g2.s0<sg.s0+40 && T.nvDeg(g2.from)>=3)}; S.j.set(sg,J); }
        if (J.done) continue; if (ah<=15 && J.h0==null) J.h0=c.hd; if (ah<=-15 && J.h1==null) J.h1=c.hd;
        if (ah<=25 && ah>=-5){ if (bl>0) J.L++; else if (bl<0) J.R++; }
        if (J.h1!=null){ J.done=true; if (J.h0==null) continue; let dh=J.h1-J.h0; dh=Math.atan2(Math.sin(dh),Math.cos(dh)); const nd=D.nodes[J.node], RB=gnRBAt(nd.x,nd.z,3); res.durch++;
          if (RB){ res.rbN++; if (J.L>0) res.rbLinks++; const q=T.nvAt(c.B,sg.s0+14); if (Math.hypot(q.x-RB.x,q.z-RB.z)>RB.ro+1.5 && J.R===0) res.rbAusOhne++; continue; }
          const tr=Math.abs(dh)>0.6?Math.sign(dh):(Math.abs(dh)<0.3?0:null); if (tr===null) continue;
          if (tr===0){ res.gerade++; if (J.L+J.R>8){ if (J.nx||J.nb) res.unnoetigFolge++; else res.unnoetig++; } continue; } if (Math.abs(dh)>2.8){ res.wende++; continue; } res.abb++;
          const same=tr>0?J.L:J.R, opp=tr>0?J.R:J.L; if (opp>3 && J.nb){ res.falschKombi++; } else if (opp>3){ res.falsch++; if (res.bsp.length<12) res.bsp.push({x:Math.round(nd.x),z:Math.round(nd.z),dh:+dh.toFixed(2),L:J.L,R:J.R,m:T.types[c.ti].m}); } else if (same<4) res.fehlt++; else res.ok++; } } } }
  res.simS=Math.round(t); res.autos=T.nv.cars.length; return res; })()
