// 0.112.0 neue Fahrzeugmodelle: je Typ ein Bild von vorn links und hinten rechts, Lichter und Blinker an (Lampenlage prüfen). OUT=Ordner, I0/I1 = Typbereich, COLS=hex,…, PRE, W=Welt (insel)
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:+(process.env.VW||640),height:+(process.env.VH||400)}}); await serve(ctx);
 if (process.env.PRE) await ctx.addInitScript(process.env.PRE);
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message)); p.on('console',m=>{ if(/verkehr|lampen|lack|GPU-Material|Fehler/i.test(m.text())) console.log('CE',m.text().slice(0,300)); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate((w)=>{ selWorld=w; $('bots').value='0'; $('bSim').click(); }, process.env.W||'insel');
 await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 const OUT=process.env.OUT||'.', I0=+(process.env.I0||0), I1=+(process.env.I1||49), cols=(process.env.COLS||'b81a22,24479a,26282c,aab0b6,f2f2f0,2b6344').split(',').map(x=>parseInt(x,16));
 const info=await p.evaluate(([I0,I1,cols,LI,SIDE])=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); $('simW').value=0; TRAFFIC.step=()=>{}; S.paused=true;
   const mp=me.g.position, h=headingAt(S.dist), f=[Math.sin(h),Math.cos(h)], sd=[f[1],-f[0]], out=['useN '+TRAFFIC._useN+' Typen '+TRAFFIC.types.length]; window.__SH=[];
   for (let ti=I0; ti<=I1 && ti<TRAFFIC.types.length; ti++){ const T=TRAFFIC.types[ti], k=ti-I0, col=T.cols?T.cols[0]:cols[ti%cols.length]; const c={id:950+k, ti, col, lat:0, v:0, police:T.police}; const g=TRAFFIC.make0(c); if (!g){ out.push(T.m+' FEHLT'); continue; } if (c.lk){ TRAFFIC.lackWarm(c.lk); c.lk.forEach(q=>{ q.m.material=q.l; }); }
     if (LI){ if (c.lights) c.lights.visible=true; if (c.bl) [...c.bl.L,...c.bl.R].forEach(q=>q.visible=true); }
     const x=mp.x+f[0]*40+sd[0]*(k*16), z=mp.z+f[1]*40+sd[1]*(k*16), y=mp.y+60; g.position.set(x,y,z); const ry=h+Math.PI*0.75; g.rotation.set(0,ry+(T.rot||0),0); scene.add(g);
     const fl=new THREE.Mesh(new THREE.PlaneGeometry(13,13), new THREE.MeshStandardMaterial({color:0x55585c, roughness:0.9})); fl.rotation.x=-Math.PI/2; fl.position.set(x,y+0.005,z); fl.receiveShadow=true; scene.add(fl);
     let tri=0; g.traverse(o=>{ if (o.isMesh){ const gg=o.geometry; tri+=(gg.index?gg.index.count:gg.attributes.position.count)/3; } }); out.push(ti+' '+T.m+' Dreiecke '+Math.round(tri)+' Räder '+(c.wh||[]).length+' Lack '+(c.lk?c.lk.length:0)+' Lichter '+(c.lights?c.lights.children.length:0)+' Blinker '+(c.bl?c.bl.L.length+c.bl.R.length:0));
     const d=Math.max(4.6,T.len*1.12), a=ry+0.62, a2=ry+0.62+Math.PI; window.__SH.push([T.m+'_v', [x+Math.sin(a)*d, y+1.5, z+Math.cos(a)*d, x, y+0.6, z]]); window.__SH.push([T.m+'_h', [x+Math.sin(a2)*d, y+1.5, z+Math.cos(a2)*d, x, y+0.6, z]]); if (SIDE){ const a3=ry+Math.PI/2+0.25; window.__SH.push([T.m+'_s', [x+Math.sin(a3)*d*0.8, y+0.9, z+Math.cos(a3)*d*0.8, x, y+0.6, z]]); } }
   return out; }, [I0,I1,cols,process.env.LI!=='0',process.env.SIDE==='1']);
 info.forEach(l=>console.log(l));
 const n=await p.evaluate(()=>window.__SH.length);
 for (let i=0;i<n;i++){ const nm=await p.evaluate(i=>{ const s=window.__SH[i]; window._camFix=s[1]; window.__F0=FRC; return s[0]; }, i);
   await p.waitForFunction(()=>FRC>=window.__F0+6,null,{timeout:1600000}); await p.screenshot({timeout:180000,path:OUT+'/'+nm+'.jpg',quality:80}); console.log('shot',nm); }
 await b.close(); })();
