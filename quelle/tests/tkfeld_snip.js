// 0.374.0 Feldbestand in den Kachelwelten (KBD) und im alten Elbsandstein: sucht je Pflanzenart eine Straßenstelle mit Feld daneben, fährt hin und macht Bilder.
// Vorher in der Welt setzen (alles freiwillig): window.__OR = Suchumkreis in m um die Kamera (Standard 1300, 99999 = ganze Welt), window.__ZIEL=[x,z] = erst dorthin und Kacheln bauen, window.__ARTEN=['mais',…], window.__JZ='herbst'
// Ergebnis: Dreiecke, Zeichenaufrufe und ms je Blick, Kennzahlen KBD.st; st.angehoben = Geländeknoten im Mähdrescher- oder Traktorschlag, muss 0 sein (0.517.0 bei ganzen Schlägen nur der gedroschene Teil)
(async()=>{ const o={ort:{},st:{},imgs:{}}, warte=ms=>new Promise(r=>setTimeout(r,ms)); if (!KBD.on) return {fehler:'KBD aus', welt:WORLD&&WORLD.id};
  if (window.__JZ){ $('jz').value=window.__JZ; $('jz').onchange(); __STEP(4); while (KBD.tq) __STEP(4); }
  if (window.__ZIEL && !KBD.lu){ const [X,Z]=window.__ZIEL, y=terrainH(X,Z)+3; window._camFix=[X,y,Z,X+20,y,Z]; __STEP(2); gtStream(camera.position,999); __STEP(4); }
  const best={}, cx=camera.position.x, cz=camera.position.z, R=window.__OR||1300, L=[];
  if (KBD.lu){ const n=pts.length; for (let i=0;i<n;i++) L.push([pts[(i+n-1)%n],pts[i],pts[(i+1)%n],7]); } else for (const E of gnData().edges) for (let i=1;i<E.P.length-1;i++) if (Math.hypot(E.P[i].x-cx,E.P[i].z-cz)<R) L.push([E.P[i-1],E.P[i],E.P[i+1],E.w||6]);
  for (const [a,p,c,w] of L){ const l=Math.hypot(c.x-a.x,c.z-a.z)||1, tx=(c.x-a.x)/l, tz=(c.z-a.z)/l; for (const s of [-1,1]) for (const q0 of KBD.lu?[14,24,40]:[w/2+5,w/2+12]){ const x=p.x-tz*s*q0, z=p.z+tx*s*q0; if (!feldAt(x,z) || !FA.art || FA.d<1.5) continue; const art=FA.art, v=FA.v; let n=-q0*0.15;
    for (let q=12;q<=132;q+=15) for (const u of [-60,-30,0,30,60]) if (feldAt(p.x-tz*s*q+tx*u,p.z+tx*s*q+tz*u)===v) n++; if (!best[art] || n>best[art].n+0.5) best[art]={n,p,tx,tz,s}; break; } }
  const H=(x,z)=>Math.max(terrainH(x,z),kbdBoden(x,z));
  for (const [art,b] of Object.entries(best)){ o.ort[art]=[Math.round(b.p.x),Math.round(b.p.z),+b.n.toFixed(1)]; if (window.__ARTEN && !window.__ARTEN.includes(art)) continue; const {p,tx,tz,s}=b, x=p.x-tz*s*1.2, z=p.z+tx*s*1.2, X=p.x-tz*s*12+tx*34, Z=p.z+tx*s*12+tz*34;
    __view([x,H(x,z)+2,z,X,H(X,Z)+0.9,Z],4); if (!KBD.lu && Math.hypot(x-cx,z-cz)>600){ gtStream(camera.position,999); __STEP(2); } for (let w=0;w<60;w++){ if (w>8 && !FBS.ms.some(m=>m.geometry.instanceCount>0&&!m.visible)) break; await warte(60); if (w%3===2) __STEP(1); }
    o.imgs['kf_'+art]=__pic(0.92); o.st[art]={dreiecke:FBS.st.dreiecke, rufe:FBS.st.rufe, ms:FBS.st.ms, sicht:Object.assign({},FBS.st.sicht)}; }
  let hub=0; if (!KBD.lu) GT.tiles.forEach(t=>{ const p=t.m.geometry.attributes.position, A=t.m.geometry.attributes.luk.array; for (let k=0;k<p.count;k++) if (A[k]>0 && (mdrInR(p.getX(k),p.getZ(k),5) || (FTR.on && ftrInR(p.getX(k),p.getZ(k),5)) || (MDR.F && MDR.F.slg && slgFertig(MDR.F,p.getX(k),p.getZ(k))))) hub++; });
  o.kbd=Object.assign({},KBD.st); o.netzKB=FBS.st.kb; o.zfr=SXF.win?{pakete:ZFR.n, ms:Math.round(ZFR.ms)}:null; o.angehoben=hub; return o; })()
