// 0.47.1: parkende Autos als vereinfachte Modelle der fahrenden Autos (zpkStep), Zählung, Dreiecke, Zeichenaufrufe, Rechenzeit
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); if (process.env.OLD) await p.addInitScript(()=>{ window.OLD_PARKBOX=1; }); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message)); p.on('console',m=>{ if (/parkautos|zgobj/i.test(m.text())) console.log('C',m.text().slice(0,300)); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.waitForFunction(()=>PROP_LIB.zs_pkw_suv_f && PROP_LIB.zs_paar,null,{timeout:300000});
 const pos=(process.env.POS||'4330,-4930').split(',').map(Number);
 const r=await p.evaluate(async(pos)=>{ window.requestAnimationFrame=()=>0; window._camFix=[pos[0],30,pos[1],pos[0]+10,0,pos[1]];
   for (let i=0;i<400;i++){ zoStep(0.5); if (!ZO.job && i>20 && ![...ZO.cells.values()].some(c=>!c.g && Math.hypot((c.i+0.5)*ZO.CS-pos[0],(c.j+0.5)*ZO.CS-pos[1])<700)) break; }
   if (window.OLD_PARKBOX){ let boxTri=0, nc=0; ZO.cells.forEach(c=>{ const m=c.g&&c.g.getObjectByName('zoautos'); if (m){ boxTri+=m.geometry.attributes.position.count/3; nc++; } }); return {boxTri, nc}; }
   const B=ZO.pk; if (!B) return {err:'kein Pool', err2:window._zpkErr};
   const t0=performance.now(); for (let i=0;i<50;i++) zpkStep({x:pos[0],z:pos[1]}, zoRad()); const ms=(performance.now()-t0)/50;
   const tri=bm=>{ let n=0; for (let k=0;k<bm._instanceInfo.length;k++){ const I=bm._instanceInfo[k]; if (!I.visible || !I.active) continue; const G=bm._geometryInfo[I.geometryIndex]; n+=G.reservedIndexCount/3; } return n; };
   let T=0; B.grp.children.forEach(o=>{ T+=tri(o); });
   const fc=(g,k)=>{ const c=g.attributes.color.array; let s=[0,0,0]; for (let i=0;i<c.length;i+=3){ s[0]+=c[i]; s[1]+=c[i+1]; s[2]+=c[i+2]; } return s.map(v=>+(v/(c.length/3)).toFixed(2)); };
   const anyBox=[...ZO.cells.values()].some(c=>c.g && c.g.getObjectByName('zoautos'));
   let best=null, bn=0; ZO.cells.forEach(c=>{ if (!c.cars||!c.cars.park) return; for (const q of c.cars.park){ let n=0; for (const w of c.cars.park) if (Math.hypot(w.x-q.x,w.z-q.z)<40) n++; if (n>bn){ bn=n; best=q; } } });
   let near=null; if (best){ zpkStep({x:best.x+15,z:best.z}, zoRad()); let T2=0; B.grp.children.forEach(o=>{ T2+=tri(o); }); near={at:[Math.round(best.x),Math.round(best.z)], n:B.n.slice(), tri:Math.round(T2)}; }
   let boxTri=0; if (window.OLD_PARKBOX) ZO.cells.forEach(c=>{ const m=c.g&&c.g.getObjectByName('zoautos'); if (m) boxTri+=m.geometry.attributes.position.count/3; });
   return {near, boxTri, cnt:B.cnt, n:B.n, tri:Math.round(T), draws:B.grp.children.length, ms:+ms.toFixed(3), boxes:anyBox, farCol:{silber:fc(B.far.bm.geometry), }, mats:B.grp.children.map(o=>o.material.type+(o.material.map?'+map':'')+(o.material.vertexColors?'+vc':'')), cells:[...ZO.cells.values()].filter(c=>c.cars&&c.cars.park).length};
 }, pos);
 console.log(JSON.stringify(r)); console.log(errs.slice(0,5).join('\n')||'keine Fehler'); await b.close(); })();
