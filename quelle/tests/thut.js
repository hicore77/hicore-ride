// 0.225.0 Kopfbedeckungen: stellt Alltagsfiguren im Winter nebeneinander und macht Nahbilder der Köpfe.
// FIGS=alltag_00,alltag_06,…  R=0.1,0.3,… (wgR je Figur = Mützenart)  VIEW=vorn|seite|hinten|schraeg  DIST  OUT  PRE='window.OLD_HAT=1'  RAIN=1 (Regenkleidung)
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1100,height:520}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if (m.type()==='warning' && /winterkleidung|regen|alltag/.test(m.text())) errs.push('W '+m.text()); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(([PRE,PRE_CY])=>{ localStorage.setItem('hicoreRide.jz',JSON.stringify('winter')); window.WINT_KL=1; window.__CY=+(PRE_CY||1.62); if (PRE) eval(PRE); }, [process.env.PRE||'', process.env.CY||'']);
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ SZN.sel='winter'; selWorld='insel'; buildWorld(WORLDS.find(w=>w.id==='insel')); builtWorld='insel'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 await p.evaluate(()=>{ ATMO.tod='tag'; ATMO.apply(); }); await p.waitForTimeout(+(process.env.WT||12000));
 const FIGS=(process.env.FIGS||'alltag_00,alltag_01,alltag_03,alltag_06,alltag_07,alltag_10').split(','), RR=(process.env.R||'').split(',').filter(Boolean).map(Number);
 const info=await p.evaluate(async([FIGS,RR,VIEW,DIST,D0])=>{ const q=posAt(D0), h=headingAt(D0), dx=Math.sin(h), dz=Math.cos(h), sx=dz, sz=-dx, out=[]; window.__HW=[];
   const yaw=VIEW==='hinten'?h:VIEW==='seite'?h+Math.PI/2:VIEW==='schraeg'?h+Math.PI*0.8:h+Math.PI;
   await Promise.all(FIGS.map((f,i)=>new Promise(res=>{ let done=false; setTimeout(()=>{ if (!done) res(); },60000); WALK.make(W=>{ done=true; if (RR[i]!=null) W.wgR=RR[i]; W.altN=f; W.G.name='alltag_mensch'; const kid=(ALT_NFI[f]||[])[2]==='k'; 
     const o=(i-(FIGS.length-1)/2)*0.62, x=q.x+sx*o, z=q.z+sz*o; W.G.position.set(x, groundAt(x,z), z); W.G.rotation.y=yaw; worldGroup.add(W.G); W.G.traverse(m=>{ if (m.isMesh){ m.castShadow=true; m.frustumCulled=false; } }); WALK.idle(W,0.01); window.__HW.push(W);
     const B=W.R.B, a=B.Head.getWorldPosition(new THREE.Vector3()), e=B.head_end.getWorldPosition(new THREE.Vector3()); out.push({f, d:+a.distanceTo(e).toFixed(3), y:+(e.y-W.G.position.y).toFixed(2), art:W.wg&&W.wg.hut&&W.wg.hut.art}); res(); }, {fig:f, idle:true}); })));
   const hy=+(window.__CY||1.62); window._camFix=[q.x-dx*DIST, q.y+hy+0.12, q.z-dz*DIST, q.x, q.y+hy-0.02, q.z]; return out; }, [FIGS,RR,process.env.VIEW||'vorn',+(process.env.DIST||2.6),+(process.env.D0||80)]);
 console.log(JSON.stringify(info));
 if (process.env.RAIN) await p.evaluate(()=>{ try{ window.RAIN_KL=1; }catch(e){} });
 if (process.env.OUT){ await p.waitForTimeout(5000); await p.evaluate(()=>{ (window.__HW||[]).forEach(W=>{ W.G.visible=true; W.G.traverse(m=>m.visible=true); WALK.idle(W,0.01); }); }); await p.waitForTimeout(1500); await p.screenshot({path:process.env.OUT+'.jpg', quality:90}); }
 console.log(JSON.stringify(await p.evaluate(()=>(window.__HW||[]).map(W=>{ const v=new THREE.Vector3(); W.G.getWorldPosition(v); const c=window._camFix; const sx=(v.x-c[0])*(c[4+1]-c[1]); return {n:W.altN, art:W.wg&&W.wg.hut&&W.wg.hut.art, kids:W.R.B.Head.children.filter(o=>o.name==='alltag_hut').length, x:+v.x.toFixed(2), z:+v.z.toFixed(2)}; }))));
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
