// 0.211.0 Dreiländereck Teil 4: Region-Objekte (Parkplätze, Laternen, Haltestellen, Bänke, Tankstellen, Zäune, Hecken).
// Zahlen: WHAT=zahl (Standard) setzt den Fahrer an NEAR (Standard Löbau) und zählt, was gebaut wurde. PRE='window.OLD_RGOBJ=1' = alter Stand.
// Bilder: WHAT=park|halt|tank|zaun|leit|nacht, NEAR='[x,z]' (nächstes Objekt dazu), OUT=Präfix. Kamera über window._camFix.
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:1000,height:600}}); await serve(ctx);
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message)); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const WHAT=process.env.WHAT||'zahl', NEAR=JSON.parse(process.env.NEAR||'[-4550,-26700]');
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate((nacht)=>{ selWorld='zittau'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod=nacht?'nacht':'mittag'; ATMO.apply(); $('bSim').click(); }, WHAT==='nacht');
 await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 const T=await p.evaluate(([WHAT,NEAR])=>{ const R=window.RGOBJ, dd=(x,z)=>Math.hypot(x-NEAR[0],z-NEAR[1]); const o={on:typeof rgObjOn==='function'&&rgObjOn()};
   if (R) o.daten={p:Object.fromEntries(Object.entries(R.p).map(([k,v])=>[k,v.length])), flaechen:R.a.length, hecken:R.l.length, zaeune:R.fn.length, tank:R.fuel.length};
   o.zo=window.ZGOBJN; o.lamp={...LAMP.st}; o.stops=altStops().length;
   let T=null; const near=(L,f)=>{ let b=null, bd=1e9; for (const q of L){ const [x,z]=f(q); const d=dd(x,z); if (d<bd){ bd=d; b=q; } } return b; };
   const cen=f=>{ let x=0,z=0,n=f.length/2; for (let i=0;i<f.length;i+=2){ x+=f[i]; z+=f[i+1]; } return [x/n,z/n]; };
   if (WHAT==='zahl') T={x:NEAR[0], z:NEAR[1]};
   else if (WHAT==='park'){ const a=near(R.a.filter(a=>a[0]==='parking' && a[1].length>=10), a=>cen(a[1])); const [x,z]=cen(a[1]); T={x,z,back:28,h:14}; }
   else if (WHAT==='halt'){ const q=near(R.p.haltestelle,q=>q); T={x:q[0],z:q[1],back:12,h:3,nm:q[2]}; }
   else if (WHAT==='tank'){ const f=near(R.fuel.filter(f=>f[6]),f=>f); T={x:f[0],z:f[1],back:34,h:9,f}; }
   else if (WHAT==='zaun'||WHAT==='leit'){ const f=near(R.fn.filter(f=>WHAT==='leit'?f[0]===4:f[0]<2),f=>[f[1],f[2]]); const k=Math.max(1,Math.floor((f.length-1)/4))*2-1; T={x:f[k],z:f[k+1],back:14,h:3,ty:f[0]}; }
   else if (WHAT==='nacht'){ const q=near(R.p.laterne,q=>q); T={x:q[0],z:q[1],back:30,h:6}; }
   zgApplyStart({x:T.x+8, z:T.z+8}); $('simW').value=0; TRAFFIC.nextT=1e9; window.__F0=FRC; o.T=T; return o; },[WHAT,NEAR]);
 console.log(JSON.stringify(T));
 if (WHAT==='zahl'){ await p.waitForTimeout(20000); await p.waitForFunction(()=>FRC>=window.__F0+200,null,{timeout:1600000});
   const r=await p.evaluate(()=>{ const o={rgo:typeof RGO!=='undefined'?{...RGO.st}:null}; const cp=camera.position; let fnN=0, fnRg=0;
     if (GT.fn) GT.fn.forEach((L,k)=>{ fnN+=L.length; }); o.gtfn=fnN; let zc=0, zr=0; ZO.cells.forEach(c=>{ if (c.g){ zc++; if (!rgInZ((c.i+0.5)*ZO.CS,(c.j+0.5)*ZO.CS)) zr++; } }); o.zoZellen={gebaut:zc, region:zr};
     let tk=0; worldGroup.traverse(m=>{ if (m.name==='tankstellen_rg') tk++; }); o.tankGruppen=tk; o.lampListe=LAMP.list?LAMP.list.length:null; o.lamp={...LAMP.st}; o.heap=Math.round(performance.memory.usedJSHeapSize/1e6); o.pos=[Math.round(cp.x),Math.round(cp.z)]; return o; });
   console.log(JSON.stringify(r)); await b.close(); return; }
 await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{ if (!e.querySelector('canvas')) e.style.visibility='hidden'; }); });
 await p.waitForTimeout(8000);
 await p.evaluate((T)=>{ const a=T.ang, X=T.x+Math.sin(a)*T.back, Z=T.z+Math.cos(a)*T.back; window._camFix=[X,gdemH(X,Z)+T.h,Z,T.x,gdemH(T.x,T.z)+1,T.z]; zgApplyStart({x:X,z:Z}); $('simW').value=0; window.__F0=FRC; }, {...T.T, ang:parseFloat(process.env.ANG||'0.7')});
 await p.waitForFunction(()=>FRC>=window.__F0+120,null,{timeout:1600000});
 await p.waitForFunction((T)=>{ const S=GT.S, t=GT.tiles&&GT.tiles.get(Math.floor(T.x/S)+','+Math.floor(T.z/S)); return !!(t&&t.fo); },T.T,{timeout:600000,polling:2000}).catch(()=>console.log('fo fehlt')); await p.waitForTimeout(5000);
 await p.screenshot({timeout:300000,path:(process.env.OUT||'/tmp/rgobj')+'_'+WHAT+'.jpg',quality:84}); console.log('shot');
 if (WHAT==='zaun'||WHAT==='leit') console.log(JSON.stringify(await p.evaluate((T)=>{ const S=GT.S, k=Math.floor(T.x/S)+','+Math.floor(T.z/S), L=GT.fn&&GT.fn.get(k), t=GT.tiles&&GT.tiles.get(k), g=gnNear(T.x,T.z,30); let fz=0; if (t&&t.fo&&t.fo.grp) t.fo.grp.traverse(m=>{ if (m.isMesh && m.userData.fence) fz++; });
   return {key:k, fn:L?L.map(o=>o.ty):null, tile:!!t, fo:!!(t&&t.fo), foKids:t&&t.fo&&t.fo.grp?t.fo.grp.children.length:null, fz, gn:{d:+g.d.toFixed(1), w:g.w, k:g.k}, rgo:RGO.st, flog:(window.FENCE_LOG||[]).length}; }, T.T)));
 await b.close(); })();
