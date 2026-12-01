// 0.55.0 Straßenbild Dresdner/Äußere Weberstraße: Profil-Zuordnung je Haus, Kosten (Dreiecke neu vs. OLD_SBILD) und Geometrie-Export für Prüfbilder ohne GPU
// OUT=datei.json node tsbild.js   (danach python3 ../werkzeuge/strassenbild_bild.py datei.json bild.png KAMERA)
const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message)); p.on('console',m=>{ if (m.type()==='error') errs.push(m.type()+' '+m.text().slice(0,300)); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.evaluate(()=>{ try{ kcTick({x:3800,z:-5500},true); }catch(e){} });
 await p.waitForTimeout(25000);
 const r=await p.evaluate(()=>{ const X0=3000, X1=4400, Z0=-5700, Z1=-5250, out={tiles:[], tri:{}, triOld:{}, houses:[], cams:{}};
   const keys=[]; for (let i=Math.floor(X0/GT.S);i<=Math.floor(X1/GT.S);i++) for (let j=Math.floor(Z0/GT.S);j<=Math.floor(Z1/GT.S);j++) keys.push([i,j]);
   const geo={}; const t0=performance.now();
   for (const old of [1,0]){ window.OLD_SBILD=!!old; const T=old?out.triOld:out.tri;
     for (const [i,j] of keys){ const g=gtHouses(i,j); if (!g) continue; g.traverse(o=>{ if (!o.isMesh || !o.material || !o.geometry.attributes.uv) return; const k=Object.keys(GT.hm).find(q=>GT.hm[q]===o.material)||o.name||'x'; const P=o.geometry.attributes.position; T[k]=(T[k]||0)+P.count/3;
         if (!old){ const C=o.geometry.attributes.color, U=o.geometry.attributes.uv, G=geo[k]||(geo[k]={p:[],c:[],u:[]}); for (let v=0;v<P.count;v+=3){ let cx=0,cz=0; for (let q=0;q<3;q++){ cx+=P.getX(v+q)/3; cz+=P.getZ(v+q)/3; } if (cx<X0||cx>X1||cz<Z0||cz>Z1) continue;
             for (let q=0;q<3;q++){ G.p.push(+P.getX(v+q).toFixed(2),+P.getY(v+q).toFixed(2),+P.getZ(v+q).toFixed(2)); G.c.push(+C.getX(v+q).toFixed(3),+C.getY(v+q).toFixed(3),+C.getZ(v+q).toFixed(3)); G.u.push(+U.getX(v+q).toFixed(4),+U.getY(v+q).toFixed(4)); } } } });
       g.parent && g.parent.remove(g); } }
   out.ms=Math.round(performance.now()-t0); window.OLD_SBILD=false;
   const BI=gtBldIndex(); keys.forEach(([i,j])=>{ const L=BI.get(i+','+j); if (L) L.forEach(b=>{ if (b.cx<X0||b.cx>X1||b.cz<Z0||b.cz>Z1) return; const s=sbProf(b); if (s) out.houses.push([Math.round(b.cx),Math.round(b.cz),s.haus?'haus':'zone',s.t||'',s.mans?1:0,JSON.stringify(s.c||s.pal&&s.pal[0]||'')]); }); });
   const cams={d16:[4175,-5482,3900,-5520], d30:[4000,-5505,3800,-5530], tong:[3770,-5527,3960,-5515], d46:[3800,-5527,3600,-5540], d52:[3720,-5534,3550,-5540], d88:[3330,-5520,3150,-5480], aw83:[3070,-5468,3070,-5400]};
   for (const k in cams){ const c=cams[k], n=gnNear(c[0],c[1],40), n2=gnNear(c[2],c[3],60); out.cams[k]=[c[0],(n.k>=0?n.y:terrainH(c[0],c[1]))+1.7,c[1],c[2],(n2.k>=0?n2.y:terrainH(c[2],c[3]))+3,c[3]]; }
   const T=facadeTextures(); const du=t=>{ const im=t.image; if (im.toDataURL) return im.toDataURL('image/png'); const c=document.createElement('canvas'); c.width=im.width; c.height=im.height; c.getContext('2d').drawImage(im,0,0); return c.toDataURL('image/png'); };
   out.tex={wall:du(T.atlasFn()), roof:du(T.roof), roofS:du(T.slate)}; out.geo=geo; return out; });
 const sum=o=>Object.values(o).reduce((a,b)=>a+b,0);
 console.log('Dreiecke neu',JSON.stringify(r.tri),sum(r.tri),'alt',JSON.stringify(r.triOld),sum(r.triOld),'ms (beide Läufe)',r.ms);
 console.log('Häuser mit Profil',r.houses.length,'Einzelhäuser',r.houses.filter(h=>h[2]==='haus').length); r.houses.filter(h=>h[2]==='haus').forEach(h=>console.log(' ',h.join(' ')));
 if (process.env.OUT) fs.writeFileSync(process.env.OUT, JSON.stringify(r));
 console.log(errs.slice(0,8).join('\n')||'no errors'); await b.close(); })();
