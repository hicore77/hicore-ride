// 0.82.0 Lampen/Blinker je Modell exportieren (Netz in Fahrzeug-Koordinaten, Lampenlage). Platzhalter TI_ im Code = Typindex (ersetzen). Auswertung: werkzeuge/lampen_pruef.py, Bild: werkzeuge/lampen_bild.py
(()=>{ const ti=TI_; const T=TRAFFIC.types[ti]; if (!PROP_LIB[T.m]) return {m:T.m, fehlt:1};
 const c={ti, col:0xaab0b6, pick:null}; const g=TRAFFIC.make0(c); if (!g) return {m:T.m, fehlt:2};
 g.position.set(0,0,0); g.rotation.set(0,0,0); g.updateMatrixWorld(true); const inv=g.matrixWorld.clone().invert(), mw=new THREE.Matrix4(), v=new THREE.Vector3();
 const b64=a=>{ const u=new Uint8Array(a.buffer); let s=''; for (let i=0;i<u.length;i+=32768) s+=String.fromCharCode.apply(null,u.subarray(i,i+32768)); return btoa(s); };
 const mats=[], mi=new Map(), meshes=[]; const isLight=m=>m.material && (m.material.isMeshBasicMaterial || m.material.isSpriteMaterial || m.isSprite);
 const inLights=new Set(); if (c.lights) c.lights.traverse(o=>inLights.add(o)); if (c.bl) [...c.bl.L,...c.bl.R].forEach(q=>q.traverse(o=>inLights.add(o))); (c.fl||[]).forEach(o=>inLights.add(o)); (c.blue||[]).forEach(o=>inLights.add(o));
 g.traverse(m=>{ if (!m.isMesh || inLights.has(m) || isLight(m)) return; const geo=m.geometry.index?m.geometry.toNonIndexed():m.geometry; const pa=geo.attributes.position; mw.multiplyMatrices(inv,m.matrixWorld);
   const P=new Float32Array(pa.count*3); for (let i=0;i<pa.count;i++){ v.fromBufferAttribute(pa,i).applyMatrix4(mw); P[i*3]=v.x; P[i*3+1]=v.y; P[i*3+2]=v.z; }
   const uv=geo.attributes.uv?new Float32Array(geo.attributes.uv.array):null; const col=geo.attributes.color?new Float32Array(geo.attributes.color.array):null;
   let k=mi.get(m.material); if (k==null){ k=mats.length; mi.set(m.material,k); const mt=m.material; let img=null; try{ const src=mt.map&&texPx(mt.map); if (src){ const cv=document.createElement('canvas'); cv.width=cv.height=512; cv.getContext('2d').drawImage(src,0,0,512,512); img=cv.toDataURL('image/png'); } }catch(e){} mats.push({c:mt.color?mt.color.getHex():0xffffff, img, fy:mt.map?mt.map.flipY!==false:true, vc:!!mt.vertexColors}); }
   meshes.push({n:pa.count, mat:k, P:b64(P), uv:uv?b64(uv):null, col:col?b64(col):null}); });
 const W=o=>{ o.updateMatrixWorld(true); const p=new THREE.Vector3().setFromMatrixPosition(o.matrixWorld).applyMatrix4(inv); return [+p.x.toFixed(3),+p.y.toFixed(3),+p.z.toFixed(3)]; };
 const L={head:[],tail:[],tailTri:null,blL:[],blR:[],fl:[],plate:[]};
 if (c.lights) c.lights.children.forEach(o=>{ if (o.isSprite) return; if (o.geometry && o.geometry.type==='PlaneGeometry') return; const col=o.material.color.getHex(); if (o.geometry.type==='SphereGeometry'){ (col===0xfff3d6?L.head:L.tail).push(W(o)); } else if (o.geometry.attributes.position){ L.tailTri=b64(new Float32Array(o.geometry.attributes.position.array)); } });
 if (c.bl){ c.bl.L.forEach(q=>L.blL.push(W(q))); c.bl.R.forEach(q=>L.blR.push(W(q))); }
 (c.fl||[]).forEach(o=>L.fl.push(W(o)));
 g.children.forEach(o=>{ if (o.isMesh && o.geometry.type==='PlaneGeometry' && o.material.map) L.plate.push(W(o)); });
 return {m:T.m, ti, rot:T.rot||0, moto:!!T.moto, mats, meshes, L};
})()
