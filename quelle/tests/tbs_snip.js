(()=>{ const o={stat:window.ZGBS||null, on:BS.on, veg:0, meshes:{}, haus:[], spiegel:BS.spiegel?[Math.round(BS.spiegel.x),Math.round(BS.spiegel.z)]:null};
  BS.veg.forEach(l=>o.veg+=l.length);
  const g=worldGroup.getObjectByName('bs_mauer'), grp=g?g.parent:null;
  if (grp) grp.children.forEach(c=>{ const P=c.geometry.attributes.position; let bad=0; if (!/rinne|weiss|rad|gehweg|bord/.test(c.name)) for (let v=0;v<P.count;v++){ if (waysNear(P.getX(v),P.getZ(v),0.15)) bad++; } o.meshes[c.name]=[P.count,bad]; });
  RB_GEO(terrainH).filter(F=>/^berg/.test(F.name)).forEach(F=>{ const P=F.w.p; let n=0, bad=0; for (let i=0;i<P.length;i+=3){ if (P[i+1]>terrainH(P[i],P[i+2])+2.5) continue; n++; if (waysNear(P[i],P[i+2],0.3)) bad++; } o.haus.push([F.name,n,bad]); });
  return o; })()
