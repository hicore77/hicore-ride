// 0.300.0 Tiergang Sonneninsel: Schnipsel für sitzung.js (W=insel PRE='window.RTR_T0=3;window.KUT_T0=0;window.KUT_ANY=1' node sitzung.js; cp ttiergang_snip.js /tmp/sess/in/a.js).
// Rechnet ohne Zeichnen (60 Schritte je Sekunde) Reiter, Spaziergänger-Hund, Katzen, Weidetiere, Wild und Kutschpferde durch und misst: neues Skelett aktiv?, Rutschen stehender Füße (cm je Bild),
// Fuß unter/über dem Gelände, Sattel zu Reiter, Zeit je Tier und Bild. Alt zum Vergleich: PRE='window.OLD_ANIM2=1'.
(async()=>{ const pr0=POST.render, rr0=renderer.render; POST.render=()=>{}; renderer.render=()=>{};   /* Zeichnen aus: Cloud schafft sonst nur ein Bild je Sekunden */
  const out={rig:window.ANI2ST, fehler:[]}, DT=1/60;
  const feet=o=>{ const an=o.userData.an; o.updateMatrixWorld(true); return an.R.legs.map((l,k)=>{ const q=an.R.bp[l.bi+3].p; const P=l.P[4]; return a2World(an,l.bi+3,new THREE.Vector3(P[0],P[1],P[2])); }); };
  const run=(name, o, step, n, gh)=>{ const an=o&&o.userData.an; if (!an){ out[name]='kein Skelett'; return; } if (!an.v2){ out[name]='altes Skelett'; return; } let last=null, slip=0, c=0, mx=0, hoch=0, tief=0, ms=0, g={};
    for (let i=0;i<n;i++){ const t0=performance.now(); step(DT); ms+=performance.now()-t0; const F=feet(o), st=an.F.map(f=>f.s<0); g[an.gait]=(g[an.gait]||0)+1; if (i>30) F.forEach((p,k)=>{ if (!isFinite(p.x+p.y+p.z)) out.fehler.push(name+' NaN'); if (st[k]){ const dy=p.y-gh(p.x,p.z); hoch=Math.max(hoch,dy); tief=Math.min(tief,dy); if (last && last.st[k]){ const d=Math.hypot(p.x-last.F[k].x,p.z-last.F[k].z)*100; slip+=d; c++; mx=Math.max(mx,d); } } }); last={F,st}; }
    out[name]={rutschCm:+(slip/Math.max(1,c)).toFixed(2), max:+mx.toFixed(2), ueberBoden:+(hoch*100).toFixed(1), imBoden:+(tief*100).toFixed(1), msJeSchritt:+(ms/n).toFixed(3), gang:g}; };
  const old=window._camFix;
  /* Weidetiere: auf der Insel stehen je nach Grafikstufe keine, dann hier welche dazustellen */
  const P0=me.g.position, hd0=me.g.rotation.y, dazu=[]; ['pferd','kuh','schaf','ziege'].forEach((n,i)=>{ if (!PROP_LIB[n] || critters.some(c=>c.kind===n)) return; const o=propObject(n), x=P0.x+Math.cos(hd0)*(14+i*4), z=P0.z-Math.sin(hd0)*(14+i*4); o.position.set(x,terrainH(x,z),z); worldGroup.add(o); const c={o,kind:n,base:o.position.clone(),yaw:0,t:0,phase:0}; critters.push(c); dazu.push(c); });
  try{ /* Reiter */
    for (let i=0;i<200 && !RTR.pool.length;i++) await new Promise(r=>setTimeout(r,200));
    if (!RTR.G){ for (let i=0;i<40 && !RTR.G;i++) RTR.G=rtrTry(); }
    if (RTR.G){ const G=RTR.G, m=G.M[0], q=G.P[Math.floor(G.P.length/3)]; window._camFix=[q.x+8,rtrH(q.x,q.z)+3,q.z+8,q.x,rtrH(q.x,q.z)+1,q.z]; G.u=Math.max(G.u,8); run('reiterSchritt', m.h, dt=>rtrStep(dt), 400, rtrH); G.trot=1; G.tT=99; run('reiterTrab', m.h, dt=>rtrStep(dt), 400, rtrH);
      if (m.W){ const s=a2World(m.h.userData.an,1,m.h.userData.saddle.clone()); out.sattelAbstand=+s.distanceTo(m.W.G.position).toFixed(3); } } else out.reiter=RTR.st.why;
  }catch(e){ out.fehler.push('reiter '+(e.stack||e).slice(0,400)); }
  try{ const P=me.g.position; for (const kind of ['reh','hirsch','fuchs','wildschwein','hund_sch']){ if (!PROP_LIB[kind]) continue; const hd=me.g.rotation.y, x=P.x+Math.cos(hd)*25, z=P.z-Math.sin(hd)*25; const o=propObject(kind); o.position.set(x,terrainH(x,z),z); o.rotation.y=hd; worldGroup.add(o); const an=o.userData.an; let t=0;
      run(kind, o, dt=>{ t+=dt; const v=t<2?1.2:t<4?3.2:7; o.rotation.y+=Math.sin(t)*0.3*dt; o.position.x+=Math.sin(o.rotation.y)*v*dt; o.position.z+=Math.cos(o.rotation.y)*v*dt; o.position.y=terrainH(o.position.x,o.position.z); animUpdate(an,dt,v,{gh:terrainH}); }, 360, terrainH); worldGroup.remove(o); }
  }catch(e){ out.fehler.push('wild '+(e.stack||e).slice(0,400)); }
  try{ const L={}; for (const c of critters){ const an=c.o.userData.an; if (an && !L[c.kind]){ L[c.kind]=1; c.m='walk'; c.st=9; c.wy=c.o.rotation.y; window._camFix=[c.o.position.x+4,c.o.position.y+2,c.o.position.z+4,c.o.position.x,c.o.position.y,c.o.position.z]; camera.position.set(c.o.position.x+4,c.o.position.y+2,c.o.position.z+4); run('weide_'+c.kind, c.o, dt=>critterAnim(c,dt), 200, terrainH); } }
  }catch(e){ out.fehler.push('weide '+(e.stack||e).slice(0,400)); }
  try{ const o=propObject('katze'); if (o) { const P=me.g.position; o.position.set(P.x+3,altGY(P.x+3,P.z),P.z); worldGroup.add(o); const c={o, mode:'sitz', t:0, T:3, sp:0}; for (const md of ['sitz','lieg','streun']){ c.mode=md; c.st='geh'; c.T=99; run('katze_'+md, o, dt=>{ c.t+=dt; katMove(c,dt,{x:P.x+500,y:0,z:P.z},50); }, 200, altGY); } worldGroup.remove(o); } else out.katze='Modell fehlt';
  }catch(e){ out.fehler.push('katze '+(e.stack||e).slice(0,400)); }
  try{ const T=TRAFFIC, ti=T.types.findIndex(t=>t.proc==='kutsche'), p=T.pool.concat(T.act).find(c=>T.types[c.ti].proc==='kutsche'); if (p){ const Q=(p.o||T.make0(p)).userData.proc, h=Q.horses[0], an=h.userData.an; p.v=2.2; if (!p.o) p.o=h.parent.parent; p.o.position.copy(camera.position); let F0=null, s=0, c=0; for (let i=0;i<300;i++){ landProcStepRel(p,DT,0); const F=an.F.map(f=>f.l.z); if (F0) F.forEach((z,k)=>{ if (an.F[k].s<0 && F0.s[k]){ s+=Math.abs((F0.F[k]-z)*h.scale.x/DT-an.v*h.scale.x); c++; } }); F0={F,s:an.F.map(f=>f.s<0)}; } out.kutsche={v2:!!an.v2, gang:an.gait, fussGegenBodenMs:+(s/c).toFixed(3)}; } else out.kutsche='nicht im Vorrat '+ti;
  }catch(e){ out.fehler.push('kutsche '+(e.stack||e).slice(0,400)); }
  dazu.forEach(c=>{ worldGroup.remove(c.o); critters.splice(critters.indexOf(c),1); }); window._camFix=old; POST.render=pr0; renderer.render=rr0; return out; })()
