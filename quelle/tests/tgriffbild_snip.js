/* 0.506.0 Bremsschaltgriffe von nah ohne Weltstart (über tradlicht.js, Aufruf in docs/TESTS.md). window.__F fehlt: nur das Rad; {}: mit Händen; {bk:1} Hebel gezogen; {gw:[Oberlenker,Bremsgriffe,Unterlenker,tief,Bogen], low} Griff */
(()=>{ try{ BKF.late(me); if (BKF.on()) me.bikeG.userData.netz=true; }catch(e){ console.log('error',e.message); } const F=window.__F||{}; S.running=true; me.gw=F.gw||[0,1,0,0]; me.gwS=null; me.low=F.low==null?0.33:F.low;
  if (F.bk!=null){ BRE.k[0]=BRE.k[1]=F.bk; BRE.f=1; BRE.marke(me); BRE.stell(me); } for (let i=0;i<4;i++) poseRider(me,0.3); me.g.updateMatrixWorld(true);
  if (!window.__F) me.g.traverse(o=>{ if (o.isMesh||o.isSkinnedMesh){ let p=o, b=false; while(p){ if (p===me.bikeG) b=true; p=p.parent; } if (!b) o.layers.set(5); } }); })();
