// Studio-Bilder vom eigenen Rad + Fahrer im Menü (ohne Welt), 0.16.0. OUT Ordner, BIKES z. B. road,gravel,mtb, VIEWS side,front,top,hands,q34, GRIPS 0,1,2
// 0.69.1: NORIDER=1 nur das Rad; Nahansichten sattel,sattelS,sattelT,antrieb,antriebQ,hebel,hebelS
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const W=+(process.env.W||900), H=+(process.env.H||620);
 const ctx=await b.newContext({viewport:{width:W,height:H}}); await serve(ctx);
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message)); p.on('console',m=>{ if (m.type()==='error'||m.type()==='warning') console.log('C',m.text().slice(0,200)); });
 const t0=Date.now(); await p.addInitScript(s=>{ window.__STAND=s; }, process.env.STAND||'0'); if (process.env.PRE) await p.addInitScript(process.env.PRE); await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady && GPU_READY,null,{timeout:800000});
 console.log('bereit', (Date.now()-t0)/1000);
 await p.evaluate(()=>{ const cv=renderer.domElement; document.querySelectorAll('body *').forEach(e=>{ if(e!==cv && !e.contains(cv)) e.style.visibility='hidden'; }); cv.style.visibility='visible'; cv.style.zIndex=99999;
   const st=new THREE.Scene(); st.background=new THREE.Color(0xc8d4de); scene.remove(me.g); st.add(me.g); me.g.position.set(0,0,0); me.g.rotation.set(0,0,0);
   const gr=new THREE.Mesh(new THREE.PlaneGeometry(20,20).rotateX(-Math.PI/2), new THREE.MeshStandardMaterial({color:0x9a9a90, roughness:1})); gr.receiveShadow=true; st.add(gr);
   st.add(new THREE.HemisphereLight(0xffffff,0x606050,1.6)); const d=new THREE.DirectionalLight(0xffffff,2.2); d.position.set(3,6,4); st.add(d); st.environment=scene.environment;
   window._ST=st; window._SC=new THREE.PerspectiveCamera(30, innerWidth/innerHeight, 0.05, 50); });
 const bikes=(process.env.BIKES||'road').split(','), views=(process.env.VIEWS||'side,q34,front,top,hands').split(','), grips=(process.env.GRIPS||'1').split(',').map(Number);
 const CAM={ side:[[3.6,0.95,0.1],[0,0.85,0.05]], side2:[[-3.6,0.95,0.1],[0,0.85,0.05]], q34:[[2.6,1.5,2.6],[0,0.8,0.1]], front:[[0,1.15,3.4],[0,0.95,0.2]], top:[[0.01,3.2,0.6],[0,0.8,0.45]],
   sattel:[[0.75,1.25,-0.85],[0,0.93,-0.27]], sattelS:[[1.1,0.98,-0.27],[0,0.94,-0.27]], sattelT:[[0.01,1.9,-0.27],[0,0.94,-0.26]], antrieb:[[1.25,0.42,-0.3],[0,0.3,-0.28]], antriebQ:[[0.8,0.55,0.35],[0.05,0.28,-0.2]], schaltwerk:[[0.42,0.3,-0.58],[0.07,0.26,-0.5]], schaltwerkS:[[0.5,0.26,-0.5],[0.07,0.26,-0.5]], schaltwerkH:[[0.3,0.3,-1.05],[0.07,0.27,-0.5]], umwerfer:[[0.4,0.48,-0.32],[0.05,0.39,-0.1]], umwerferS:[[0.5,0.39,-0.1],[0.05,0.39,-0.1]], umwerferT:[[0.25,0.85,-0.2],[0.05,0.39,-0.1]], hebel:[[0.75,0.95,0.75],[0.2,0.84,0.62]], hebelS:[[1.0,0.84,0.62],[0.2,0.84,0.62]],
   hands:[[0.9,1.25,1.25],[0.1,0.9,0.5]], handsF:[[0,1.05,1.45],[0,0.9,0.5]], back:[[1.5,1.4,-2.6],[0,0.8,0]], fork:[[0.9,0.75,1.3],[0,0.6,0.45]], forkS:[[1.3,0.6,0.45],[0,0.6,0.45]] };
 for (const bk of bikes) for (const gi of grips){
   const ok=await p.evaluate(([bk,gi,STOP,DRINK])=>{ if (window.setRiderBike) setRiderBike(me,bk); window.GRIP_FORCE=gi; window.STOP_FORCE=+(STOP||0); if (DRINK){ GEST.id="drink"; GEST.t=+DRINK; GEST.dur=4.6; S.running=true; } const ST=+(window.__STAND||0); if (ST) me.gr=0.13; for (let i=0;i<40;i++) animRider(me, ST?70:85, ST?3:8, 0.05, ST?260:200); return !!me.g; },[bk,gi,process.env.STOP,process.env.DRINK]);
   if (process.env.FORKX){ console.log('gabel', JSON.stringify(await p.evaluate(x=>{ const F=me.fork; if (!F) return null; const o={max:0,min:1,avg:0,n:0}; WF.rough=0.7; meP.v=5; S.dist=0; let T=1000; const pn=performance.now; performance.now=()=>T; for (let i=0;i<600;i++){ T+=1000/60; S.dist+=5/60; forkStep(me); if (i>120){ o.max=Math.max(o.max,F.x); o.min=Math.min(o.min,F.x); o.avg+=F.x; o.n++; } } performance.now=pn; o.avg/=o.n; WF.rough=0; F.x=+x; F.g.position.copy(F.ax).multiplyScalar(F.x); return {rau:{max:+o.max.toFixed(4),min:+o.min.toFixed(4),avg:+o.avg.toFixed(4)}, kinder:F.g.children.length}; }, process.env.FORKX))); }
   if (process.env.TRI) console.log('dreiecke',bk, await p.evaluate(()=>{ let t=0,n=0; me.bikeG.traverse(o=>{ if (o.isMesh&&o.geometry){ const g=o.geometry, c=(g.index?g.index.count:g.attributes.position.count)/3; t+=c*(o.isInstancedMesh?o.count:1); n++; } }); return {dreiecke:Math.round(t), netze:n}; }));
   if (process.env.NORIDER) await p.evaluate(()=>{ me.g.children.forEach(c=>{ c.visible=(c===me.bikeG); }); });
   for (const v of views){ await p.evaluate(([c])=>{ _SC.position.set(...c[0]); _SC.lookAt(...c[1]); renderer.setRenderTarget(null); renderer.render(_ST,_SC); },[CAM[v]]);
     await p.waitForTimeout(300); await p.screenshot({path:(process.env.OUT||'.')+`/${bk}_${gi}_${v}.jpg`,quality:88}); console.log('bild',bk,gi,v); }
 }
 await b.close(); })();
