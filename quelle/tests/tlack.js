// 0.103.0 Autolack: Nahbilder einzelner Autotypen (3/4 von vorn, Augenhöhe Radfahrer). OUT=Ordner, TYPES=veh_kombi,veh_limo, COLS=hex,hex, TAG=Dateizusatz, PRE=JS vor dem Laden, W=Welt
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:960,height:600}}); await serve(ctx);
 if (process.env.PRE) await ctx.addInitScript(process.env.PRE);
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message)); p.on('console',m=>{ if(/verkehr|auto|lack|GPU-Material|Fehler/i.test(m.text())) console.log('CE',m.text().slice(0,300)); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate((w)=>{ selWorld=w; $('bots').value='0'; $('bSim').click(); }, process.env.W||'sonne');
 await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 const OUT=process.env.OUT||'.', TAG=process.env.TAG||''; const types=(process.env.TYPES||'veh_kombi,veh_limo,veh_suv,veh_sport').split(','); const cols=(process.env.COLS||'b81a22,24479a,26282c,f2f2f0').split(',').map(x=>parseInt(x,16));
 const info=await p.evaluate(([types,cols,D])=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); $('simW').value=0; TRAFFIC.step=()=>{}; S.paused=true;
   const mp=me.g.position, h=headingAt(S.dist), f=[Math.sin(h),Math.cos(h)], sd=[f[1],-f[0]], out=[]; window.__SH=[];
   types.forEach((m,k)=>{ const ti=TRAFFIC.types.findIndex(T=>T.m===m); if (ti<0) return; const col=cols[k%cols.length]; const c={id:950+k, ti, col, lat:0, v:0}; const g=TRAFFIC.make0(c); if (!g) return; if (c.lk){ TRAFFIC.lackWarm(c.lk); c.lk.forEach(q=>{ q.m.material=q.l; }); out.push(m+' Lackteile '+c.lk.length); }
     const x=mp.x+f[0]*30+sd[0]*(k*14), z=mp.z+f[1]*30+sd[1]*(k*14), y=mp.y+40; g.position.set(x,y,z); g.rotation.set(0,h+Math.PI*0.75+(TRAFFIC.types[ti].rot||0),0); scene.add(g);
     const fl=new THREE.Mesh(new THREE.PlaneGeometry(12,12), new THREE.MeshStandardMaterial({color:0x55585c, roughness:0.9})); fl.rotation.x=-Math.PI/2; fl.position.set(x,y+0.005,z); fl.receiveShadow=true; scene.add(fl);
     let tri=0; g.traverse(o=>{ if (o.isMesh){ const gg=o.geometry; tri+=(gg.index?gg.index.count:gg.attributes.position.count)/3; } }); out.push(m+' Dreiecke '+tri);
     const a=h+Math.PI*0.75+0.6, d=D; window.__SH.push([m, [x+Math.sin(a)*d, y+1.55, z+Math.cos(a)*d, x, y+0.6, z]]); });
   return out; }, [types,cols,+(process.env.D||4.8)]);
 info.forEach(l=>console.log(l));
 const n=await p.evaluate(()=>window.__SH.length);
 for (let i=0;i<n;i++){ const nm=await p.evaluate(i=>{ const s=window.__SH[i]; window._camFix=s[1]; window.__F0=FRC; return s[0]; }, i);
   await p.waitForFunction(()=>FRC>=window.__F0+8,null,{timeout:1600000}); await p.screenshot({timeout:180000,path:OUT+'/lack_'+nm+TAG+'.jpg',quality:88}); console.log('shot',nm); }
 await b.close(); })();
