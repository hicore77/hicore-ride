// 0.124.0 Runden Sonneninsel: Schnipsel für sitzung.js (W=insel node sitzung.js; cp trd_snip.js /tmp/sess/in/a.js).
// Je Runde: Strecke, Länge, Start, simulierte 2 Runden ohne Zeichnen (Sprünge > 8 m, Kreuzungen, Abbiegen, Hinweise); dann Verlassen-Test (an der ersten Kreuzung anders wählen).
(()=>{ const out=[], def=WORLDS.find(w=>w.id==='insel'), T=[]; const tst=window.toast; window.toast=m=>{ T.push(m); };
 const sim=(r,leave)=>{ store.set('runde_insel',r.id); resetRide(); rdApply(def); T.length=0; const o={id:r.id, L:Math.round(L), qs:(NET.cur.qs||[]).join('.'), dir:S.dir, start:Math.round(S.dist), jumps:0, maxJ:0, junc:[], lapsOdo:0}; let prev=posAt(S.dist), steps=0, left=false, odo0=0; S.running=true; S.ut=null;
  while (steps<20000 && odo0<L*2.05){ S.speed=10; S.dist+=(S.dir||1)*4; odo0+=4; S.odo=odo0; if (S.dist<0) S.dist+=L; netStep();
    if (NET.pend && leave && !left){ NET.pick=NET.pick==='turn'?'gerade':'turn'; left=true; o.leftAt=Math.round(odo0); o.hint=document.querySelector('#junc .jb')?document.querySelector('#junc .jb').textContent:''; }
    if (NET.pend){ const t=NET.pend.name+'/'+NET.pick+'/'+jSide(NET.pend); if (o.junc[o.junc.length-1]!==t) o.junc.push(t); }
    const p=posAt(S.dist), d=Math.hypot(p.x-prev.x,p.z-prev.z); if (d>8){ o.jumps++; } o.maxJ=Math.max(o.maxJ,+d.toFixed(1)); prev=p; steps++; }
  o.toasts=T.slice(0,8); o.endQs=(NET.cur.qs||[]).join('.'); o.rdBase=!!NET.rdBase; o.left=RD.left; return o; };
 try{ for (const r of RD_DEF.insel){ out.push(sim(r,false)); } out.push(sim(RD_DEF.insel[2],true)); out.push(sim(RD_DEF.insel[3],true)); out.push(sim(RD_DEF.insel[1],true)); }catch(e){ out.push({fehler:String(e.stack).slice(0,800)}); }
 window.toast=tst; return {out, stat:store.get('rdStat_insel',{}), box:$('rdBox').innerText.slice(0,600)}; })()
