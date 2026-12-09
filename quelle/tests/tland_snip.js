// 0.162.0 Landleben Sonneninsel: Schnipsel für sitzung.js (W=insel PRE='window.MDR_FORCE=1;window.RTR_T0=3;window.KUT_T0=0;window.KUT_ANY=1' node sitzung.js; cp tland_snip.js /tmp/sess/in/x.js).
// Liefert: Schläge (Größe), Feldtraktor-/Mähdrescherfeld (ha, Abstand Straße), Reiter, Verkehrstypen mit Anhänger/Kutsche. Bild: window._camFix setzen und {shot,wait} zurückgeben.
// Alt: PRE='window.OLD_LAND=1' (oder Admin-Schalter „Landleben Sonneninsel“ = alt). Weitere Schalter: MDR_D (Fortschritt 0–1), RTR_DT, KUT_T0/KUT_DT, LAND_ON.
(()=>{ try{ if (!landOn(WORLD)) return {land:'aus'};
 const sz=LU.B.filter(b=>b.t>=2&&b.t<=5).map(b=>(b.iu1-b.iu0+1)*(b.iv1-b.iv0+1)*LU.CS[0]*LU.CS[1]/1e4).sort((a,b)=>b-a);
 const T=TRAFFIC, land=T.types.map((t,i)=>t.land?i:-1).filter(i=>i>=0);
 return { schlaegeHa:{n:sz.length, max:+sz[0].toFixed(1), median:+sz[sz.length>>1].toFixed(1), ueber6:sz.filter(x=>x>=6).length},
   ftr:FTR.st, mdr:{on:MDR.on, st:MDR.st, wetter:mdrWetter()}, rtr:{on:RTR.on, st:RTR.st, aktiv:!!RTR.G},
   verkehr:{typen:land.map(i=>T.types[i].m+':'+(T.types[i].anh||T.types[i].proc)), imVorrat:T.pool.filter(p=>T.types[p.ti].land).length, selten:T.rareTypes().map(i=>T.types[i].m), kutAt:Math.round(T.kutAt-(T.clk||0))} }; }catch(e){ return {fehler:String(e)}; } })()
