/* Trinkgeste ansehen und messen (ohne Weltstart): Aufruf über tradlicht.js mit JS="window.TL=[{t:1.2},…];$(cat ttrink_snip.js)" und je Eintrag eine Kamera in CAM.
   {t Zeit in der Geste, k Kamera: seite|nah|vorn|innen|mund|kaefig, ik=1 Ich-Perspektive (y,p Blick), low, stand, gw} – Bildnummer = Reihenfolge */
try{ BKF.late(me); if (BKF.on()) me.bikeG.userData.netz=true; }catch(e){} S.running=true; S.paused=false; S.power=195; S.speed=5; S.cadence=85;
window.__tk=0; (async()=>{ for (let i=0;i<60;i++) await new Promise(r=>setTimeout(r,20)); try{ (BOTG&&0); }catch(e){}
  const lk=camera.lookAt.bind(camera), KA={ seite:[[2.3,1.25,0.35],[0,1.02,0.25],34], links:[[2.3,1.25,0.35],[0,1.02,0.25],34], rechts:[[-2.3,1.25,0.35],[0,1.02,0.25],34], vorn:[[-0.9,1.35,2.2],[0,1.15,0.2],30] };
  camera.lookAt=function(x,y,z){ if (typeof x!=='number') return lk(x,y,z); const c=TL[window.__tk++]||{}; me.stand=c.stand||0; me.low=c.low!=null?c.low:0.33; me.gw=c.gw||[0,1,0,0]; me.stopK=c.stop||0; me.gwS=null; me.crankAng=c.kr!=null?c.kr:0.6; GEST.id='drink'; GEST.dur=GEST_DUR.drink; GEST.t=c.t; me.glb._trJ=null;
    for (let i=0;i<4;i++){ poseRider(me,0.016); me.g.updateMatrixWorld(true); } const W=n=>me.glb.B[n].getWorldPosition(new THREE.Vector3());
    let P,Z,f; if (c.P){ P=new THREE.Vector3(...c.P); Z=new THREE.Vector3(...c.Z); f=c.f||30; } else if (KA[c.k]){ [P,Z,f]=KA[c.k]; P=new THREE.Vector3(...P); Z=new THREE.Vector3(...Z); } else { const h=c.k==='kopf'?W('Head').add(new THREE.Vector3(0,0.05,0.08)):W('RightHand'), d=c.d||[-0.6,0.12,0.45]; Z=h; P=h.clone().add(new THREE.Vector3(...d)); f=c.f||34; }
    camera.position.copy(P); camera.fov=f; camera.updateProjectionMatrix(); lk(Z); camera.updateMatrixWorld(); }; })();
