// 0.72.0 Nahbilder einzelner Fahrzeugtypen: je Typ zwei Stück (schräg von vorn, schräg von hinten). TYPES=veh_sport,veh_v8 (leer = alle n72), OUT=Ordner, N=4 je Bild, COL=hex
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:1500,height:760}}); await serve(ctx);
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message)); p.on('console',m=>{ if(/verkehr|lampen/.test(m.text())) console.log('CE',m.text().slice(0,200)); });
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='sonne'; $('bots').value='0'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 const OUT=process.env.OUT||'.', N=+(process.env.N||4), want=(process.env.TYPES||'').split(',').filter(Boolean), COL=process.env.COL?parseInt(process.env.COL,16):null;
 const names=await p.evaluate((want)=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); $('simW').value=0; TRAFFIC.step=()=>{}; S.paused=true; window.__G=[];
   return TRAFFIC.types.filter(T=>want.length?want.includes(T.m):T.n72).map(T=>T.m); }, want);
 for (let s=0; s*N<names.length; s++){ const grp=names.slice(s*N, s*N+N);
   const info=await p.evaluate(({grp,COL})=>{ window.__G.forEach(g=>scene.remove(g)); window.__G=[]; const mp=me.g.position, h=headingAt(S.dist), f=[Math.sin(h),Math.cos(h)], sd=[f[1],-f[0]], out=[], Y=mp.y+60;
     const pl=new THREE.Mesh(new THREE.PlaneGeometry(80,40), new THREE.MeshLambertMaterial({color:0x7a7d80})); pl.rotation.x=-Math.PI/2; pl.position.set(mp.x+f[0]*12, Y-0.01, mp.z+f[1]*12); pl.receiveShadow=true; scene.add(pl); window.__G.push(pl);
     grp.forEach((m,k)=>{ const ti=TRAFFIC.types.findIndex(T=>T.m===m), T=TRAFFIC.types[ti], cols=T.cols||[0xb81a22,0x24479a,0x8f949a,0x26282c];
       [0,1].forEach(r=>{ const c={id:900+k*2+r, ti, col:COL!=null?COL:cols[(k+r)%cols.length], lat:0, v:0}; let g=null; try{ g=TRAFFIC.make0(c); }catch(e){ out.push('ERR '+m+' '+e.message); } if (!g) return;
         const sx=(k-grp.length/2+0.5)*(+(window.__SP||6.2)), fz=(window.__FZ||10)+r*5.5; g.position.set(mp.x+f[0]*fz+sd[0]*sx, Y, mp.z+f[1]*fz+sd[1]*sx); g.rotation.set(0, h+(r?0.6:Math.PI+0.6)+(T.rot||0), 0); if (c.lights && window.__LI) c.lights.visible=true; scene.add(g); window.__G.push(g);
         if (!r){ const bb=new THREE.Box3(); g.children.forEach(o=>{ if (o.isMesh && o.material && o.material.isMeshStandardMaterial){ o.geometry.computeBoundingBox(); bb.union(o.geometry.boundingBox); } }); const z=bb.getSize(new THREE.Vector3()); out.push(m+' B '+z.x.toFixed(2)+' H '+z.y.toFixed(2)+' L '+z.z.toFixed(2)+' räder '+(c.wh||[]).length); } }); });
     window._camFix=window.__NAH?[mp.x+f[0]*0.5, Y+2.3, mp.z+f[1]*0.5, mp.x+f[0]*9, Y+0.6, mp.z+f[1]*9]:[mp.x-f[0]*1.5, Y+3.4, mp.z-f[1]*1.5, mp.x+f[0]*12, Y+0.5, mp.z+f[1]*12]; window.__F0=FRC; return out; }, {grp,COL});
   info.forEach(l=>console.log(l)); await p.waitForFunction(()=>FRC>=window.__F0+6,null,{timeout:1600000}); await p.screenshot({timeout:180000,path:OUT+'/fz_'+s+'.jpg',quality:90}); console.log('shot',s,grp.join(',')); }
 await b.close(); })();
