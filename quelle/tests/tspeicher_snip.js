// Speicher je Bereich in der laufenden Welt (für Planung Kachel-Streaming): Geometrie-Bytes je benannter Gruppe und je Entfernung zur Kamera,
// Instanzen, Texturen grob, JS-Heap. Aufruf: W=zittau node sitzung.js; nach BEREIT cp tspeicher_snip.js /tmp/sess/in/s.js
(()=>{ const cam=camera.position.clone(); const G={}, B={'<1km':0,'1-3km':0,'3-6km':0,'>6km':0}, BN={'<1km':0,'1-3km':0,'3-6km':0,'>6km':0}; let tot=0, tri=0, nMesh=0, nInst=0; const seenGeo=new Set();
 const grp=o=>{ let x=o, path=[]; while (x && x!==scene){ if (x.name) path.push(x.name); x=x.parent; } return path.length? path[path.length-1] + (path.length>1?'/'+path[path.length-2]:'') : '(ohne Namen:'+(o.isInstancedMesh?'inst':o.isPoints?'pts':o.isLine||o.isLineSegments?'line':'mesh')+')'; };
 const geoBytes=g=>{ let b=0; for (const k in g.attributes){ const a=g.attributes[k]; const arr=a.array||(a.data&&a.data.array); if (arr) b+=arr.byteLength; } if (g.index) b+=g.index.array.byteLength; return b; };
 const ws=new THREE.Vector3(); const box=new THREE.Box3();
 scene.traverse(o=>{ if (!(o.isMesh||o.isLine||o.isPoints)||!o.geometry) return; nMesh++; const g=o.geometry; let b=0; if (!seenGeo.has(g.uuid)){ seenGeo.add(g.uuid); b+=geoBytes(g); }
   if (o.isInstancedMesh){ nInst++; b+=o.instanceMatrix.array.byteLength + (o.instanceColor?o.instanceColor.array.byteLength:0); }
   const t=(g.index?g.index.count:(g.attributes.position?g.attributes.position.count:0))/3*(o.isInstancedMesh?o.count:1); tri+=t;
   let d=0; try{ if (!g.boundingSphere) g.computeBoundingSphere(); ws.copy(g.boundingSphere.center).applyMatrix4(o.matrixWorld); d=Math.max(0,Math.hypot(ws.x-cam.x,ws.z-cam.z)-g.boundingSphere.radius*o.matrixWorld.getMaxScaleOnAxis()); }catch(e){}
   const band=d<1000?'<1km':d<3000?'1-3km':d<6000?'3-6km':'>6km'; B[band]+=b; BN[band]++;
   const k=grp(o); const e=G[k]||(G[k]={mb:0,n:0,tri:0,vis:0}); e.mb+=b; e.n++; e.tri+=t; if (o.visible) e.vis++; tot+=b; });
 const top=Object.entries(G).map(([k,v])=>[k,+(v.mb/1048576).toFixed(2),v.n,Math.round(v.tri)]).sort((a,b)=>b[1]-a[1]).slice(0,45);
 const mem=performance.memory?{used:+(performance.memory.usedJSHeapSize/1048576).toFixed(1), total:+(performance.memory.totalJSHeapSize/1048576).toFixed(1)}:null;
 const info=renderer.info?{geo:renderer.info.memory&&renderer.info.memory.geometries, tex:renderer.info.memory&&renderer.info.memory.textures}:null;
 const gt={ on:!!GT.on, tiles:GT.tiles?GT.tiles.size:null, S:GT.S, kc:KC&&KC.st?KC.st.size:null };
 return {geoMB:+(tot/1048576).toFixed(1), tri:Math.round(tri), nMesh, nInst, band:Object.fromEntries(Object.entries(B).map(([k,v])=>[k,+(v/1048576).toFixed(1)])), bandN:BN, top, mem, info, gt, cam:[Math.round(cam.x),Math.round(cam.z)], EXT, G:typeof G_!=='undefined'?G_:null}; })()
