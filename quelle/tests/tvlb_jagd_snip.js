// 0.123.0 Spitz-Jagd ohne Zeichnen durchspielen (Schnipsel für sitzung.js, W=insel): Fahrer fährt mit 8,5 m/s an Villa 3 (Spitz) vorbei, vlbDog wird im 1/30-s-Takt gerufen.
// Liefert Dauer nebenher (tRun), kleinsten seitlichen Abstand (minLat), Zahl der Bell-Salven und den Ablauf alle 0,5 s.
(()=>{ const o=VLB.lots.find(q=>q.dog&&q.dog.r.jagd); if (!o) return {fehler:'kein Spitz'}; const D=o.dog, l=o.l; if (!D.o){ D.o=vlbDogObj(D.r); worldGroup.add(D.o); const [x,z]=vlaLW(l,D.u,D.v); D.x=x; D.z=z; D.y=vlaGH(x,z); }
 window.VLB_JAGD=1; D.away=true; D.st='idle'; const dt=1/30, v=8.5; let d=l.d-120; const P=new THREE.Vector3(), log=[]; const prev=posAt(d).clone(); let minLat=99, tRun=0, barks=0, lastBq=null;
 for (let k=0;k<30*30;k++){ d+=v*dt; posAt(d,P); VLB.vx=(P.x-prev.x)/dt; VLB.vz=(P.z-prev.z)/dt; prev.copy(P); VLB.t+=dt; vlbDog(o,D,Math.hypot(l.cx-P.x,l.cz-P.z),dt,P); if (D.bq && D.bq!==lastBq){ barks++; lastBq=D.bq; }
   if (D.st==='jrun'){ tRun+=dt; const ux=VLB.vx/v, uz=VLB.vz/v, rx=D.x-P.x, rz=D.z-P.z; minLat=Math.min(minLat,Math.abs(-uz*rx+ux*rz)); }
   if (k%15==0) log.push([(k*dt).toFixed(1), D.st, Math.hypot(D.x-P.x,D.z-P.z).toFixed(1)].join(' ')); }
 window.VLB_JAGD=0; return {lot:o.i, tRun:+tRun.toFixed(1), minLat:+minLat.toFixed(2), barks, end:D.st, log}; })()
