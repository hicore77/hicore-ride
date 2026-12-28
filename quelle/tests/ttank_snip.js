// 0.397.0: Tankstellen (Modul TNK) und Ampeln (ampBau) prüfen: Bilder der straßennächsten Tankstellen und je Bauart einer Ampel, Masten auf Asphalt, Bauzeit, Fehlerzähler.
// Aufruf über thalt.js: cp thalt_lib_snip.js ttank_snip.js <DIR>/in/   (Welten zittau, sax, erz, dolo). Erwartet: err "0/0", amp.auf <= 2 (zwei Maste auf breiten Einmündungen), n > 0.
// __TL=[Nummern] wählt Tankstellen, __AN Zahl der Orte, __NACHT=1 zusätzlich bei Nacht (Boden und Säulen müssen warm aufgehellt sein, keine harte Kante am Hofrand).
(async()=>{ window.NO_LWHIDE=1; const imgs={}, out={}, gy=window.__gy||((x,z)=>terrainH(x,z));
 const L=TNK.L.map((T,i)=>{ let R=null; try{ R=zgRoadAt(T.f[0],T.f[1]); }catch(e){} return {T,i,d:R?Math.hypot(R.x-T.f[0],R.z-T.f[1]):999}; }).sort((a,b)=>a.d-b.d);
 const W=window.__TL?L.filter(w=>window.__TL.includes(w.i)):L.slice(0,window.__AN||2);
 for (const {T,i,d} of W){ const f=T.f, x=f[0], z=f[1], c=Math.cos(f[4]), s=Math.sin(f[4]), v=T.vs||1, at=(u,w)=>[x+u*c-w*s,z+u*s+w*c], A=at(f[2]*0.75+4,v*(f[3]*0.5+11)), B=at(-3,v*(f[3]*0.5+3.5));
  const a=[A[0],gy(A[0],A[1])+1.9,A[1],x,gy(x,z)+2.1,z]; imgs['weit'+i]=await __shot(a,14000); imgs['nah'+i]=await __shot([B[0],gy(B[0],B[1])+1.7,B[1],x+c*2,gy(x,z)+1.7,z+s*2],4000);
  if (window.__NACHT){ ATMO.tod='nacht'; ATMO.apply(); imgs['nacht'+i]=await __shot(a,6000); ATMO.tod='tag'; ATMO.apply(); } out[i]=[+x.toFixed(1),+z.toFixed(1),+d.toFixed(1)]; }
 const seen=new Set(); for (const I of (typeof AMP!=='undefined'&&AMP.inst||[])){ const a=I.ap[0]; if (!a||seen.has(I.kind)||seen.size>=3) continue; seen.add(I.kind); const rx=-a.hz, rz=a.hx, cx=a.x-a.hx*11+rx*a.w*0.22, cz=a.z-a.hz*11+rz*a.w*0.22;
  imgs['ampel_'+I.kind]=await __shot([cx,gy(cx,cz)+1.8,cz,a.x+a.hx*2+rx*a.w*0.45,gy(a.x,a.z)+2.6,a.z+a.hz*2+rz*a.w*0.45],9000); }
 return {n:TNK.L.length, orte:out, st:TNK.st, amp:AMP.st, err:(window._smbE||0)+'/'+(window._tnkE||0), imgs}; })()
