// Hilfen für thalt.js (zuerst laden): __ride(m,Bilder) Fahrer an Streckenmeter, __pic(q) Bild, __view([x,y,z,tx,ty,tz]) freie Kamera, __stat() Zeichenaufrufe/Dreiecke je Durchlauf
(()=>{
 const R=renderer, tri=(ob,g)=>{ const dr=g.drawRange, cnt=Math.min(isFinite(dr.count)?dr.count:1e12, g.index?g.index.count:(g.attributes.position?g.attributes.position.count:0)); return cnt/3*(ob.isInstancedMesh?ob.count:(g.isInstancedBufferGeometry?Math.min(g.instanceCount,1e9):1)); };
 const names=new Map();
 window.__nm=o=>{ let q=o, nm=''; while (q && !nm){ nm=q.name||(q.userData&&q.userData.nm)||''; q=q.parent; } return nm; };
 window.__stat=(steps)=>{ const o=R.renderObject, shc=sun.shadow.camera; const acc={sh:[],main:[],other:[]}; let cur=null; const rr=R.render;
   R.render=function(s,c){ const prev=cur; cur=(c===shc)?acc.sh:(c===camera?acc.main:acc.other); try{ return rr.apply(this,arguments); } finally{ cur=prev; } };
   R.renderObject=function(ob,s,c,g,m){ (c===shc?acc.sh:c===camera?acc.main:acc.other).push([ob,g,m,tri(ob,g)]); return o.apply(this,arguments); };
   try{ __STEP(steps||1); } finally{ R.render=rr; R.renderObject=o; } return acc; };
 window.__pic=(q)=>{ __STEP(1); return renderer.domElement.toDataURL('image/jpeg',q||0.85); };
 window.__view=(v,n)=>{ window._camFix=v; __STEP(n||6); };
 window.__road=(d,back,h,side,ah)=>{ const p=posAt(d), hd=headingAt(d), fx=Math.sin(hd), fz=Math.cos(hd), rx=Math.cos(hd), rz=-Math.sin(hd); const x=p.x-fx*(back||0)+rx*(side||0), z=p.z-fz*(back||0)+rz*(side||0); return [x,Math.max(p.y,terrainH(x,z))+(h||2),z,p.x+fx*(ah||30),p.y+1.2,p.z+fz*(ah||30)]; };
 window.__ride=(d,n)=>{ window._camFix=null; S.dist=d; S.dir=1; S.paused=false; meP.v=0; $('simW').value=0; snapCam=true; __STEP(n||8); };
 return {L, N, minY, maxY, EXT, G, types:TREE_LOD.types.length, ver:HR_VER};
})()
