// 0.68.0 Kontrollbild Autotypen und Farben: stellt alle Typen (ohne Polizei) in Reihen neben die Strecke, je Reihe eine Farbe. OUT=Ordner, COLS=hex,hex
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:1400,height:800}}); await serve(ctx);
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message)); p.on('console',m=>{ if(/verkehr|auto/.test(m.text())) console.log('CE',m.text().slice(0,300)); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='sonne'; $('bots').value='0'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 const OUT=process.env.OUT||'.'; const cols=(process.env.COLS||'c4c8cc,777c83,26282c,f2f2f0,24479a,b81a22,86202a,2b6344,d6a81c').split(',').map(x=>parseInt(x,16));
 const info=await p.evaluate((cols)=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); $('simW').value=0; TRAFFIC.step=()=>{}; S.paused=true;
   const mp=me.g.position, h=headingAt(S.dist), f=[Math.sin(h),Math.cos(h)], sd=[f[1],-f[0]], out=[]; const tis=TRAFFIC.types.map((T,i)=>i).filter(i=>!TRAFFIC.types[i].police);
   cols.forEach((col,r)=>tis.forEach((ti,k)=>{ const c={id:900+r*20+k, ti, col, lat:0, v:0}; let g=null; try{ g=TRAFFIC.make0(c); }catch(e){ out.push('ERR '+TRAFFIC.types[ti].m+' '+e.message); } if (!g) return;
     const x=mp.x+f[0]*(8+r*3.6)+sd[0]*((k-tis.length/2+0.5)*6.4), z=mp.z+f[1]*(8+r*3.6)+sd[1]*((k-tis.length/2+0.5)*6.4); g.position.set(x, mp.y+60, z); g.rotation.set(0, h+Math.PI/2+(TRAFFIC.types[ti].rot||0), 0); scene.add(g);
     if (!r){ const bb=new THREE.Box3().setFromObject(g), s=bb.getSize(new THREE.Vector3()); out.push(TRAFFIC.types[ti].m+' '+s.x.toFixed(2)+'x'+s.y.toFixed(2)+'x'+s.z.toFixed(2)+' achsen '+(TRAFFIC.split(TRAFFIC.types[ti]).axles||[]).length); } }));
   const E=[mp.x-f[0]*9+sd[0]*6, mp.y+60+13, mp.z-f[1]*9+sd[1]*6], T=[mp.x+f[0]*17, mp.y+60, mp.z+f[1]*17]; window._camFix=[...E,...T]; window.__F0=FRC; return out; }, cols);
 info.forEach(l=>console.log(l));
 await p.waitForFunction(()=>FRC>=window.__F0+6,null,{timeout:1600000}); await p.screenshot({timeout:180000,path:OUT+'/autos.jpg',quality:88}); console.log('shot');
 for (const [nm,o] of [['l',-16],['r',16]]){ await p.evaluate((o)=>{ const mp=me.g.position, h=headingAt(S.dist), f=[Math.sin(h),Math.cos(h)], sd=[f[1],-f[0]]; window._camFix=[mp.x-f[0]*10+sd[0]*o, mp.y+66, mp.z-f[1]*10+sd[1]*o, mp.x+f[0]*9+sd[0]*o, mp.y+60, mp.z+f[1]*9+sd[1]*o]; window.__F0=FRC; },o);
   await p.waitForFunction(()=>FRC>=window.__F0+6,null,{timeout:1600000}); await p.screenshot({timeout:180000,path:OUT+'/autos_'+nm+'.jpg',quality:88}); }
 await b.close(); })();
