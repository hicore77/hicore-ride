// 0.523.0 Ausreißer-Flächen: sucht in allen Netzen der Szene (auch Instanzen) Punkte weit außerhalb der Welt, NaN und lange dünne Dreiecke (Streifen quer durch die Welt). Schnipsel für thalt.js, Aufruf in docs/TESTS.md. weit und nan müssen leer sein
(()=>{ const weit=[], nan=[], duenn=[], A=new THREE.Vector3(), B=new THREE.Vector3(), C=new THREE.Vector3(), GR=window.__GR||60000; let netze=0, drei=0; scene.updateMatrixWorld(true);
 scene.traverse(o=>{ const g=o.geometry; if (!g||!g.attributes||!g.attributes.position) return; netze++; const P=g.attributes.position, I=g.index, n=I?I.count:P.count, N=[]; for (let q=o;q&&N.length<3;q=q.parent) N.push(q.name||q.type); const nm=N.join('<')+' '+[].concat(o.material).map(m=>m&&(m.name||m.type)).join();
  if (o.isInstancedMesh){ const a=o.instanceMatrix.array; let w=0, x=0; for (let i=0;i<Math.min(o.count,a.length/16);i++) for (const k of [12,13,14]){ const v=a[i*16+k]; if (v!==v) x++; else if (Math.abs(v)>GR) w++; } if (x) nan.push([nm,'inst',x]); if (w) weit.push([nm,'inst',w]); }
  let w=0, x=0, d=0, bsp=null; const get=(k,V)=>V.fromBufferAttribute(P,I?I.getX(k):k).applyMatrix4(o.matrixWorld);
  if (!o.isMesh){ for (let i=0;i<P.count;i++){ const v=P.getX(i)+P.getY(i)+P.getZ(i); if (v!==v) x++; else if (Math.abs(P.getX(i))>GR||Math.abs(P.getZ(i))>GR) w++; } }
  else for (let k=0;k+2<n;k+=3){ get(k,A); get(k+1,B); get(k+2,C); drei++; const m=Math.max(A.distanceTo(B),B.distanceTo(C),C.distanceTo(A)); if (m!==m){ x++; continue; } if (Math.max(Math.abs(A.x),Math.abs(A.z),Math.abs(B.x),Math.abs(B.z),Math.abs(C.x),Math.abs(C.z))>GR){ w++; bsp=bsp||[A.x|0,A.z|0]; continue; }
   if (m>60 && !o.isInstancedMesh){ const h=B.clone().sub(A).cross(C.clone().sub(A)).length()/m; if (h>0.02 && h<2){ d++; bsp=bsp||[m|0,+h.toFixed(2),A.x|0,A.y|0,A.z|0]; } } }
  if (x) nan.push([nm,x]); if (w) weit.push([nm,w,o.visible,bsp]); if (d) duenn.push([nm,d,o.visible,bsp]); });
 return {ver:HR_VER, welt:WORLD.id, netze, drei, weit, nan, duenn}; })()
