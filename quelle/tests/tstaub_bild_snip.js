// 0.364.0 Bilder von Staub und Steinchen am Rad: nach thalt_lib_snip.js und tinselweg_bild_snip.js laden (Sitzung: DIR=/tmp/h1 W=insel PRE='window.__BIKE="gravel"' node thalt.js)
// __staub(Name,[[Weg,Meter,Ansicht]],{v,sek,nass,nz}) Ansicht: f hinter dem Fahrer (Spielkamera), s seitlich nah am Boden, h hinten nah; fährt erst sek Sekunden ohne Bild, damit der Staub steht. o.aus = ohne Staub (Vergleich)
(()=>{ const dt=1/60;
 window.__staub=async(name,L0,o)=>{ o=o||{}; const imgs={}, st=[]; for (const [k,s,a] of L0){ window.OLD_STAUB=!!o.aus; WET.w.value=WET.tw=o.nass||0; STAUB.tr=o.nass?0:1; STAUB.nz=o.nz||0; __iwfahr(k,s,1); S.running=true; S.paused=false; S.ut=null; $('simW').value=200; const v=o.v||7; if (STAUB.L) STAUB.L.fill(0); if (WF.fx) WF.fx.L.fill(0);
   if (!STAUB.ms&&!o.aus){ wayFeelStep(dt); STAUB.step(dt); __STEP(3); for (let i=0;i<40;i++){ await new Promise(r=>setTimeout(r,200)); if (i>5 && !STAUB.ms.__lwH) break; } }
   for (let i=0;i<(o.sek||2.2)/dt;i++){ meP.v=S.speed=v; S.dist=((S.dist+v*dt)%L+L)%L; wayFeelStep(dt); placeRider(me,S.dist,TRAFFIC.rLane+WF.add,false); me.g.updateMatrixWorld(true); RUT.fx(dt); FSP.fx(dt); STAUB.step(dt); wayFeelFx(dt); }
   meP.v=S.speed=v; const p=me.g.position, h=headingAt(S.dist), fx=Math.sin(h), fz=Math.cos(h); snapCam=true; setRiderBike(me,'gravel'); window._camFix=a==='s'?[p.x-fx*0.6+fz*2.6,p.y+0.75,p.z-fz*0.6-fx*2.6,p.x-fx*0.7,p.y+0.35,p.z-fz*0.7]:a==='h'?[p.x-fx*3.2+fz*0.9,p.y+0.9,p.z-fz*3.2-fx*0.9,p.x-fx*0.4,p.y+0.35,p.z-fz*0.4]:a==='n'?[p.x-fx*2.3+fz*0.5,p.y+0.85,p.z-fz*2.3-fx*0.5,p.x-fx*0.9,p.y,p.z-fz*0.9]:null;
   __STEP(o.n||2); imgs[name+'_'+IW.W[k].n+'_'+a]=__pic(0.92); st.push([IW.W[k].n,WF.sb,STAUB.L?STAUB.L.reduce((c,x)=>c+(x>0),0):0,WF.fx?WF.fx.L.reduce((c,x)=>c+(x>0),0):0,STAUB.ms&&STAUB.ms.visible,TRAFFIC.rLane,STAUB.f.map(q=>[q.q,q.sp,q.mi,q.e,q.w,q.u].map(x=>+x.toFixed(2))),FSP.m.map(m=>+m.a.toFixed(2))]); }
  return {imgs,st}; };
 return 1; })()
