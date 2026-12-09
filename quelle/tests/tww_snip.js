// 0.175.0 Wildwechsel Sonneninsel: Schnipsel für sitzung.js (W=insel node sitzung.js; nach BEREIT: cp tww_snip.js /tmp/sess/in/w.js).
// Liefert: Waldstellen auf der Runde (Anzahl, km), je Art eine durchgespielte Querung ohne Zeichnen (Fahrer 8 m/s): kleinster Abstand Fahrer–Tier auf der Fahrbahn,
// Dauer, Höchsttempo, Autos gebremst. Mit window.WW_SHOT='reh'|'sau'|'fuchs' (und WW_SHT Sekunden nach Start): Querung bis dahin spielen und Bild vom Fahrer aus.
(()=>{ try{ const out={on:WW.on, armed:WW.armed, t:Math.round(WW.t), modelle:['reh','wildschwein','frischling','fuchs'].map(n=>n+':'+(PROP_LIB[n]?'ja':'nein')).join(' ')};
 const spots=[]; for (let d=0; d<L; d+=25){ S.dist=d; const sp=wwSpot(1,0,0); if (sp) spots.push(Math.round(d)); } out.wald={stellen:spots.length, km:+(L/1000).toFixed(1), ersteKm:spots.slice(0,12).map(d=>+(d/1000).toFixed(2))};
 if (!spots.length) return out; const run=(kind, v, shotT)=>{ window.WW_KIND=kind; S.dist=spots[Math.floor(spots.length/2)]-260; S.dir=1; WW.done=false; WW.armed=true; WW.t=0; wwDrop(); const vv=meP.v; meP.v=v; let G=null, k=0;
   while (!G && k++<40){ wwStep(0.1); G=WW.G; if (!G){ WW.t=0; S.dist+=30; } } if (!G) return {fehler:'keine Stelle', why:WW.st.why};
   let t=0, minD=1e9, onT=0, vmax=0, maxOn=0, hw=(WORLD.roadW||7)/2, ph=0; const pos=new THREE.Vector3();
   while (t<70 && WW.G){ S.dist+=v*0.05; posAt(S.dist,pos); me.g.position.copy(pos); wwStep(0.05); t+=0.05; if (WW.G && WW.G.ph==='run'){ if (!ph){ ph=1; out['start_'+kind]=Math.round(TRAFFIC.rel(G.sp.d)); }
       let on=0; for (const a of G.A){ if (!a.o.visible) continue; vmax=Math.max(vmax,a.v||0); const lat=-a.lat0+a.s; if (Math.abs(lat)<hw+0.5){ on++; minD=Math.min(minD, a.o.position.distanceTo(pos)); } } if (on) onT+=0.05; maxOn=Math.max(maxOn,on);
       if (shotT!=null && G.t>=shotT){ window.WW_HOLD=1; break; } } }
   meP.v=vv; return {n:G.A.length, dauer:+t.toFixed(1), aufStrasse_s:+onT.toFixed(1), minAbstandFahrer:+minD.toFixed(1), vmax:+vmax.toFixed(1), zugleichAufStrasse:maxOn, fertig:WW.done, G}; };
 if (window.WW_SHOT){ const r=run(window.WW_SHOT, 7, window.WW_SHT||2.5); const G=r.G; delete r.G; out.shot=r; if (!G) return out; const sp=G.sp; const hx=Math.sin(sp.h), hz=Math.cos(sp.h), back=window.WW_BACK||22; const tg=posAt(sp.d), c=[tg.x-hx*back, tg.y+1.9, tg.z-hz*back];   /* Blick des Fahrers ca. 22 m vor der Querung */
   window._camFix=[c[0],c[1],c[2],tg.x,tg.y+0.7,tg.z]; if (window.WW_TOP){ const sd=G.side; window._camFix=[tg.x+sp.cx*sd*35-hx*15, tg.y+22, tg.z+sp.cz*sd*35-hz*15, tg.x-sp.cx*sd*20, tg.y, tg.z-sp.cz*sd*20]; }   /* WW_TOP: von der Zielseite schräg oben auf die Herkunftsseite */ out.cam=window._camFix.map(Math.round); return Object.assign(out,{shot:'ww_'+window.WW_SHOT+'.jpg', wait:30}); }
 for (const [k,v] of [['reh',8],['sau',8],['fuchs',8],['reh',13],['sau',13]]){ const r=run(k,v); delete r.G; out[k+'_'+v]=r; }
 WW.done=true; return out; }catch(e){ return {fehler:String(e.stack||e)}; } })()
