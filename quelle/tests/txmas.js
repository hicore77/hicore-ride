// 0.202.0 Weihnachtsbeleuchtung Sonneninsel: TOD=nacht|abend|nachm, K=Index des Sterns/Tanne (Kamera), WHAT=stern|tanne|strasse, OUT=bild. Gibt Zähler aus.
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:900,height:520}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if (m.type()==='warning' && /weihnacht|laternen|villen/.test(m.text())) errs.push('W '+m.text()); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(PRE=>{ localStorage.setItem('hicoreRide.jz',JSON.stringify('winter')); if (PRE) eval(PRE); }, process.env.PRE||'');
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ SZN.sel='winter'; selWorld='insel'; buildWorld(WORLDS.find(w=>w.id==='insel')); builtWorld='insel'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 await p.evaluate(TOD=>{ ATMO.tod=TOD; ATMO.apply(); }, process.env.TOD||'nacht');
 await p.waitForTimeout(+(process.env.WT||20000));
 const info=await p.evaluate(()=>({szn:SZN.opt, on:XMAS.on, built:XMAS.built, st:XMAS.st, win:(VLA.win||[]).length, f:+(LAMP.f||0).toFixed(2), row:$('xmasRow').style.display}));
 console.log(JSON.stringify(info));
 const at=await p.evaluate(([WHAT,K])=>{ let t=null; if (WHAT==='bogen' && XMAS.swbL){ const L=XMAS.swbL.filter(w=>w.w<1.5)[K]; if (L){ window._camFix=[L.x+L.nx*(window.XM_DIST||4)-L.nz*1.2, L.y+0.5, L.z+L.nz*(window.XM_DIST||4)+L.nx*1.2, L.x, L.y+0.2, L.z]; return {bogen:L.w}; } } if (WHAT==='tanne' && XMAS.firs){ const m=new THREE.Matrix4(); XMAS.firs.getMatrixAt(K,m); const v=new THREE.Vector3().setFromMatrixPosition(m); t={x:v.x,y:v.y+1.5,z:v.z}; } else if (XMAS.starL){ const L=WHAT==='strasse'?XMAS.starL[XMAS.starL.length-1]:WHAT==='gross'?XMAS.starL.filter(t=>!t.sm)[K]:WHAT==='klein'?XMAS.starL.filter(t=>t.sm)[K]:XMAS.starL[K]; t={x:L.x,y:L.y,z:L.z}; }
   if (!t) return null; let best=null, bd=1e9; for (let d=0; d<L; d+=4){ const q=posAt(d), dd=Math.hypot(q.x-t.x,q.z-t.z); if (dd<bd){ bd=dd; best=d; } } const q=posAt(best), h=headingAt(best), dir=[Math.sin(h),Math.cos(h)];
   const DI=+(window.XM_DIST||14), cx=q.x-dir[0]*DI, cz=q.z-dir[1]*DI; window._camFix=[cx, q.y+2.0, cz, t.x, t.y-0.5, t.z]; return {t, d:Math.round(bd)}; }, [process.env.WHAT||'stern', +(process.env.K||0)]);
 console.log(JSON.stringify(at));
 if (process.env.OUT){ await p.waitForTimeout(4000); await p.screenshot({path:process.env.OUT+'.jpg', quality:85}); }
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
