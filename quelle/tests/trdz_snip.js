// 0.126.0 Zittau feste Runden: Schnipsel für sitzung.js (node sitzung.js; cp trdz_snip.js /tmp/sess/in/z.js, erst nach BEREIT).
// Je Rad und Runde: bauen (km, Hm, Profil, doppelte Kanten, Kehrtwenden), als Hauptrunde setzen, eine Runde ohne Zeichnen abfahren (bleibt die Strecke? Kreuzungen mit Wahl),
// dann Verlassen-Test an der ersten Kreuzung mit Wahl (Hinweis, RD.left). Ergebnis je Runde eine Zeile.
(()=>{ const out=[], def=WORLDS.find(w=>w.id==='zittau'), T=[], tst=window.toast, B0=BIKE; window.toast=m=>{ T.push(m); };
 const one=(r,leave)=>{ BIKE=r.b; store.set(rdKey('zittau'), r.id); resetRide(); const t0=performance.now(); rdApply(def); const ms=Math.round(performance.now()-t0); T.length=0; S.running=true; S.ut=null; S.paused=false;
  const o={id:r.id, b:r.b, ok:RD.act===r, ms, km:+(L/1000).toFixed(2), kmDef:r.km}; if (!o.ok){ o.toasts=T.slice(); return o; }
  const D=gnRG(), cnt=new Map(); let ue=0; NET.main.ents.forEach((en,i)=>{ cnt.set(en.e,(cnt.get(en.e)||0)+1); const nx=NET.main.ents[(i+1)%NET.main.ents.length]; if (nx.e===en.e) ue++; }); let dup=0; cnt.forEach((c,e)=>{ if (c>1) dup+=D.edges[e].len; }); o.dupPct=Math.round(dup/L*100); o.kehr=ue;
  const st=rdgStat(NET.main.ents); o.up=st.up; o.prof=rdProfil(r.b,st.km,st.up);
  const main=NET.main; let steps=0, prompts=0, changed=0, lastTag='', left=false; while (steps<20000 && S.dist<L-6){ S.speed=9; S.dist+=5; netStep(); if (NET.cur!==main && !leave) changed++; if (NET.pend && NET.pend.tag!==lastTag){ lastTag=NET.pend.tag; prompts++; if (leave && !left){ const o2=NET.pend.opts.find(x=>x.e!==NET.pend.planned); if (o2){ NET.pick=o2.e; left=true; o.btn=gJunBtn(o2).replace(/<[^>]+>/g,' '); } } } if (leave && RD.left) break; steps++; }
  o.prompts=prompts; o.changed=changed; o.left=RD.left; o.toasts=T.slice(-2); return o; };
 try{ for (const r of RD_DEF.zittau) out.push(one(r,false)); out.push(one(RD_DEF.zittau[0],true)); out.push(one(RD_DEF.zittau[8],true)); }catch(e){ out.push({fehler:String(e.stack).slice(0,900)}); }
 BIKE=B0; window.toast=tst; return out; })()
