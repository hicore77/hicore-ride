(async()=>{ const c=camera.position; let b=null;
 for(let i=ZF.n0;i<ZF.S.length;i++){const s=ZF.S[i]; if(!s||!s.rg||!s.riv||!s.WR) continue; for(const w of s.WR){ const k=w[0]; if(k<8||k>s.n-9) continue; const d=Math.hypot(s.X[k]-c.x,s.Z[k]-c.z); if(!b||d<b.d) b={d,i,k,drop:w[1],nm:s.nm}; } }
 if(!b) return {fehler:'kein Wehr', st:RW.st};
 const s=ZF.S[b.i], k=b.k, k2=Math.min(s.n-1,k+9); let tx=s.X[k2]-s.X[k], tz=s.Z[k2]-s.Z[k]; const l=Math.hypot(tx,tz); tx/=l; tz/=l;
 const px=s.X[k2]+tz*s.HW[k2]*1.8, pz=s.Z[k2]-tx*s.HW[k2]*1.8, y=s.WY[k2]+7;
 window._camFix=[px,y,pz,s.X[k],s.WY[k]+0.5,s.Z[k]];
 return {shot:'/tmp/rw/p_wehr.jpg',wait:220,b,st:RW.st}; })()
