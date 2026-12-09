// 0.162.0 Radwege Dreiländereck: Schnipsel für sitzung.js (cp trad_snip.js /tmp/sess/in/r.js nach BEREIT). Netz (km je Art, Anteil im großen Netz je Rad),
// feste Runden (km, Anteil auf Radwegen), Wegweiser auf der Fahrbahn?, gezeichnete Stücke um den Berzdorfer See, Beispielnamen.
(()=>{ const o={}; try{ const D=gnRG(), RL=rgRadLines(); o.linien=RL?RL.length:0; o.stat=D.stat;
  const km={}; let n=0; D.edges.forEach(E=>{ if (!(isRadE(E))) return; n++; const k=E.kind+E.c; km[k]=(km[k]||0)+E.len/1000; }); o.kanten=n; o.km=Object.fromEntries(Object.entries(km).map(([k,v])=>[k,+v.toFixed(1)]));
  o.netz={}; for (const b of ['road','gravel','mtb']){ const A=rdgAdj(b), K=rdgComp(b); let tot=0, big=0, inA=0; const cnt=new Map(); D.edges.forEach(E=>{ if (!(isRadE(E))) return; if (!(A[E.a]||[]).includes(E.k)) return; inA+=E.len; if (K.lab[E.a]===K.big) big+=E.len; else cnt.set(K.lab[E.a],(cnt.get(K.lab[E.a])||0)+E.len); });
    D.edges.forEach(E=>{ if (isRadE(E)) tot+=E.len; }); o.netz[b]={radKm:+(tot/1000).toFixed(1), imNetzKm:+(inA/1000).toFixed(1), grossKm:+(big/1000).toFixed(1), inseln:cnt.size, groessteInselM:Math.round(Math.max(0,...cnt.values()))}; }
  o.runden=RD_DEF.zittau.filter(r=>/berzdorf|neissetal|talsperre/.test(r.id)).map(r=>{ const t0=performance.now(), L=rdgBuild(r.w,r.b,r.keep); if (!L) return {id:r.id, fehler:'keine Runde'}; const st=rdgStat(L); let rad=0, tot=0, road=0; L.forEach(x=>{ const E=D.edges[x.e]; tot+=E.len; if (isRadE(E)) rad+=E.len; if (E.kind==='r') road+=E.len; });
    return {id:r.id, km:st.km, up:st.up, radPct:Math.round(rad/tot*100), strassePct:Math.round(road/tot*100), ms:Math.round(performance.now()-t0)}; });
  const [SG,PL]=window.RGRAD.sg; let on=0, onP=0; const onL=[]; SG.forEach(s=>{ const g=gnNear(s[0],s[1],30); if (g.k>=0 && g.d<g.w/2+0.4){ on++; onL.push([s[0],s[1],+g.d.toFixed(1)]); } }); PL.forEach(s=>{ const g=gnNear(s[0],s[1],30); if (g.k>=0 && g.d<g.w/2+0.4) onP++; });
  o.schilder={wegweiser:SG.length, zwischen:PL.length, aufFahrbahn:on, zwischenAufFahrbahn:onP, bsp:onL.slice(0,8)};
  let pieces=0, pts=0; const t0=performance.now(); for (let i=Math.floor(12500/GT.S);i<=Math.floor(17200/GT.S);i++) for (let j=Math.floor(-29200/GT.S);j<=Math.floor(-24300/GT.S);j++){ const L=rgSideTile(i+','+j); if (L) L.forEach(e=>{ if (e.rg===undefined){ pieces++; pts+=e.P.length; } }); }
  o.zeichnenBerzdorf={stuecke:pieces, punkte:pts, ms:Math.round(performance.now()-t0)};
  const nm=new Set(); D.edges.forEach(E=>{ if (isRadE(E) && nm.size<12){ const s=gWayName(E); if (/·.*·/.test(s)) nm.add(s); } }); o.namen=[...nm];
  if (performance.memory) o.heapMB=Math.round(performance.memory.usedJSHeapSize/1048576);
 }catch(e){ o.fehler=String(e.stack).slice(0,900); } return o; })()
