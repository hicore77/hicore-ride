// 0.68.0 Eiern nach dem Einscheren: Fahrer rollt mit RV m/s, Autos überholen. Zeichnet je Auto nahe am Fahrer Spur, Spurziel, Seitentempo,
// Gierwinkel, Wanken, Lenkung auf und zählt nach dem Ende des Überholens Richtungswechsel (Eiern). SIM=Sekunden, RV=Fahrertempo, PRE=JS vorab
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message));
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.waitForFunction(()=>{ try{ TRAFFIC.nvReset(); TRAFFIC.reset(); TRAFFIC.prebuild(true); return TRAFFIC.pool.every(q=>q._mk||q.police); }catch(e){ return false; } },null,{timeout:300000,polling:2000}).catch(()=>console.log('modelle fehlen'));
 const res=await p.evaluate(async([SIM,RV,FPS])=>{ window.requestAnimationFrame=()=>0; window.TRAIN=1; setRoute(NET.main); S.dist=L*0.3; S.dir=1; TRAFFIC.reset(); TRAFFIC.prebuild(true); const dt=1/FPS, rec=new Map(); let n=0;
   for (let t=0;t<SIM;t+=dt){ meP.v=RV; S.dist+=RV*dt; if (S.dist>=L) S.dist-=L; placeRider(me,S.dist,TRAFFIC.rLane,false); const mp=me.g.position; const h=headingAt(S.dist); camera.position.set(mp.x-Math.sin(h)*6, mp.y+2.5, mp.z-Math.cos(h)*6); camera.lookAt(mp.x,mp.y+1,mp.z); camera.updateMatrixWorld();
     TRAFFIC.step(dt,true);
     for (const c of TRAFFIC.nv.cars){ const q=c.o.position, dR=Math.hypot(q.x-mp.x,q.z-mp.z); if (dR>90 && !rec.has(c)) continue; let r=rec.get(c); if (!r) rec.set(c,r={id:n++, ti:c.ti, a:[]}); if (dR>160) continue;
       r.a.push([+t.toFixed(3), +c.lat.toFixed(3), +c.latT.toFixed(3), +(c.lv||0).toFixed(3), +((c.yo||0)*57.3).toFixed(3), +((c.rl||0)*57.3).toFixed(3), +((c.st||0)*57.3).toFixed(2), c.passing?1:0, +c.v.toFixed(2), +(c.o.rotation.y*57.3).toFixed(2), +q.x.toFixed(2), +q.z.toFixed(2)]); } }
   return [...rec.values()].filter(r=>r.a.some(x=>x[7])); }, [+(process.env.SIM||300), +(process.env.RV||7), +(process.env.FPS||30)]);
 // Auswertung: ab Ende des Überholens 8 s
 const sc=(arr,i,th)=>{ let n=0, s=0; for (const q of arr){ const x=q[i]; if (Math.abs(x)<th) continue; const sg=Math.sign(x); if (s && sg!==s) n++; s=sg; } return n; };
 let tot={n:0, lv:0, ltj:0, rl:0, st:0, rlMax:0, over:0};
 for (const r of res){ const a=r.a; for (let i=1;i<a.length;i++){ if (a[i-1][7] && !a[i][7]){ const w=a.slice(i, i+8*(+(process.env.FPS||30))); if (w.length<60) continue; const lt=w[w.length-1][2];
     let ltj=0; for (let k=1;k<w.length;k++) if (Math.abs(w[k][2]-w[k-1][2])>0.02) ltj++;
     // Querbeschleunigung aus der Lage (zweite Ableitung): Richtungswechsel
     const dv=[]; for (let k=1;k<w.length;k++) dv.push([(w[k][3]-w[k-1][3])*(+(process.env.FPS||30))]);
     const o={id:r.id, ti:r.ti, t:w[0][0], v:w[0][8], lvW:sc(w,3,0.04), ltj, rlW:sc(w,5,0.05), stW:sc(w,6,0.25), accW:sc(dv,0,0.25), rlMax:Math.max(...w.map(q=>Math.abs(q[5]))).toFixed(2), over:(Math.min(...w.map(q=>q[1]))-Math.min(...w.map(q=>q[2]))).toFixed(2)};
     console.log(JSON.stringify(o)); tot.n++; tot.lv+=o.lvW; tot.ltj+=ltj; tot.rl+=o.rlW; tot.st+=o.stW; tot.acc=(tot.acc||0)+o.accW;
     if (process.env.V && tot.n<=+process.env.V) for (let k=0;k<w.length;k+=3) console.log(' ',w[k].slice(0,10).join(' ')); } } }
 console.log('SUMME', JSON.stringify(tot), 'errs', errs.slice(0,3)); require('fs').writeFileSync(process.env.OUT||'/tmp/w/teier.json', JSON.stringify(res)); await b.close(); })();
