// 0.31.0 Bewegte Badegäste (ZAN): lädt Zittau, baut den Olbersdorfer See um V0 (Kamera [x,z,h,lx,lz]), sucht dann Figuren (Art ST='swim,lie,...')
// und stellt die Kamera nah davor (D Abstand, H Höhe); je Figur NB Bilder im Abstand DT Spielbilder. OUT Ordner, PRE/QS wie tzo, EV nach dem Aufbau.
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:+(process.env.VW||800),height:+(process.env.VH||450)}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ if (m.type()==='error'||(m.type()==='warning'&&/zgobj|zs|zoanim|Prop/.test(m.text()))) errs.push(m.type()+' '+m.text().slice(0,300)); });
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; $('bots').value='0'; BIKE='road'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='mittag'; ATMO.apply(); $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 const out=process.env.OUT; require('fs').mkdirSync(out,{recursive:true}); await p.evaluate(()=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); });
 const [x,z,h,lx,lz]=JSON.parse(process.env.V0||'[2453,-4700,5,2480,-4675]');
 await p.evaluate(([x,z,h,lx,lz])=>{ window._camFix=[x,terrainH(x,z)+h,z,lx,terrainH(lx,lz),lz]; },[x,z,h,lx,lz]);
 try{ await p.evaluate(([x,z])=>kcWait([{x,z}],700,240000),[x,z]); }catch(e){ console.log('kcWait', String(e).slice(0,100)); }
 await p.waitForFunction(([x,z])=>{ let zo=true; ZO.cells.forEach(c=>{ if (Math.hypot((c.i+0.5)*ZO.CS-x,(c.j+0.5)*ZO.CS-z)<450 && (!c.g||c.rebuild)) zo=false; }); return zo && (ZAN.st>=2); },[x,z],{timeout:900000,polling:2000});
 await p.waitForFunction(([x,z])=>{ let zo=true; ZO.cells.forEach(c=>{ if (Math.hypot((c.i+0.5)*ZO.CS-x,(c.j+0.5)*ZO.CS-z)<450 && (!c.g||c.rebuild)) zo=false; }); return zo; },[x,z],{timeout:900000,polling:2000});
 if (process.env.EV){ try{ console.log('EV', JSON.stringify(await p.evaluate(process.env.EV))); }catch(e){ console.log('EV Fehler', String(e).slice(0,300)); } }
 const ST=(process.env.ST||'swim,lie').split(','), D=+(process.env.D||5), H=+(process.env.H||1.6), NB=+(process.env.NB||3), DT=+(process.env.DT||3);
 for (const st of ST){ const ok=await p.evaluate(([st,x,z,D,H])=>{ let best=null, bd=1e9; ZO.cells.forEach(c=>{ if (c.anim) for (const q of c.anim){ if (q.st!==st && !(st==='walk'&&q.wk)) continue; const d=Math.hypot(q.x-x,q.z-z); if (d<bd){ bd=d; best=q; } } }); if (!best) return null; window.__P=best; return [best.st,Math.round(best.x),Math.round(best.z)]; },[st,x,z,D,H]);
  console.log('figur', st, JSON.stringify(ok)); if (!ok) continue;
  for (let i=0;i<NB;i++){ await p.evaluate(([D,H])=>{ const q=window.__P, a=q.yaw+(window.CAMA||0.9), y=q.y; window._camFix=[q.x+Math.sin(a)*D, y+H, q.z+Math.cos(a)*D, q.x, y+0.3, q.z]; window.__F0=FRC; },[D,H]);
   await p.waitForFunction(dt=>FRC>=window.__F0+dt,DT,{timeout:600000}); await p.screenshot({timeout:180000,path:out+'/'+st+'_'+i+'.jpg',quality:82});
   console.log('bild', st, i, JSON.stringify(await p.evaluate(()=>{ const q=window.__P; return [q.st, +(q.u||0).toFixed(2), Math.round(q.x*10)/10, Math.round(q.z*10)/10, +(q.y).toFixed(2), ZAN.used]; }))); } }
 console.log(errs.length?errs.slice(0,30).join('\n'):'Fehler: none'); await b.close(); })();
