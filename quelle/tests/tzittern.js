// 0.234.0 Zittern fern vom Ursprung: Fahrerfigur (rider.glb, Skinning) + Kamera gemeinsam in kleinen Schritten verschieben.
// Bei exakter Rechnung bleibt das Bild gleich; Abweichung = Rundungszittern der GPU (32 bit). Aufruf: [OFF='[-20000,300,-40000]'] [MODE=alt|neu] node tzittern.js
const {chromium}=require('playwright'); const fs=require('fs'), path=require('path');
const Q=path.join(__dirname,'..');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:480},deviceScaleFactor:1});
 await ctx.route('http://127.0.0.1:8799/**', r=>{ const u=new URL(r.request().url()).pathname;
   if (u==='/t.html') return r.fulfill({contentType:'text/html',body:`<!doctype html><canvas id=c width=640 height=480></canvas><script src="three187gpu.js"></script><script src="hp.js"></script>`});
   if (u==='/three187gpu.js') return r.fulfill({contentType:'application/javascript',body:fs.readFileSync(Q+'/gpu/three187gpu.js')});
   if (u==='/hp.js') return r.fulfill({contentType:'application/javascript',body:(()=>{ const s=fs.readFileSync(Q+'/gpu/src.html','utf8'); return s.slice(s.indexOf('/*HPREC>*/'), s.indexOf('/*<HPREC*/')); })()});
   if (u==='/rider.glb') return r.fulfill({contentType:'model/gltf-binary',body:fs.readFileSync(Q+'/rider.glb')});
   r.fulfill({status:404,body:''}); });
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message)); p.on('console',m=>{ if (m.type()==='error') console.log('ERR',m.text().slice(0,200)); });
 await p.goto('http://127.0.0.1:8799/t.html');
 const OFFS=JSON.parse(process.env.OFFS||'[[0,300,0],[-20000,300,-40000]]'), MODES=(process.env.MODES||'alt,neu').split(',');
 for (const mode of MODES) for (const off of OFFS){
  if (process.env.SAVE){ fs.mkdirSync(process.env.SAVE,{recursive:true}); await p.evaluate(()=>{ window.SAVE=1; }); }
  const r=await p.evaluate(async([mode,off])=>{ window.OLD_HPREC=mode==='alt'; const T=THREE;
    const cv=document.getElementById('c'); const nc=cv.cloneNode(); cv.replaceWith(nc);
    const ren=new T.WebGPURenderer({canvas:nc, forceWebGL:true, antialias:false}); await ren.init(); if (mode!=='alt') hpPrec(ren);
    hpSkinPatch(mode!=='alt');
    const sc=new T.Scene(); sc.background=new T.Color(0x88aacc); sc.add(new T.HemisphereLight(0xffffff,0x444444,2.5));
    const gl=await new Promise((ok,no)=>new T.GLTFLoader().load('rider.glb',ok,undefined,no));
    const G=new T.Group(); G.add(gl.scene); sc.add(G); let sk=null; gl.scene.traverse(o=>{ if (o.isSkinnedMesh&&!sk) sk=o; });
    // Pose: Arme/Beine leicht drehen, damit viele Knochen nicht in Ruhelage sind
    sk.skeleton.bones.forEach((bn,i)=>{ bn.rotation.x+=0.15*Math.sin(i); bn.rotation.z+=0.1*Math.cos(i*1.3); });
    const bike=new T.Mesh(new T.BoxGeometry(0.05,0.05,1.2), new T.MeshStandardMaterial({color:0xcc2222})); bike.position.set(0.3,0.8,0); G.add(bike);
    const cam=new T.PerspectiveCamera(50,640/480,0.1,5000);
    const shots=[]; const N=24;
    for (let k=0;k<N;k++){ const d=k*0.0137;   /* 1,37 cm je Bild entlang der Fahrrichtung */
      G.position.set(off[0]+d, off[1], off[2]+d*0.7); cam.position.set(G.position.x+0.6, G.position.y+1.6, G.position.z+3.2); cam.lookAt(G.position.x, G.position.y+1.0, G.position.z);
      await new Promise(r=>requestAnimationFrame(()=>r())); ren.render(sc,cam); const c2=document.createElement('canvas'); c2.width=640; c2.height=480; const x=c2.getContext('2d'); x.drawImage(nc,0,0); shots.push(x.getImageData(0,0,640,480).data); }
    let maxD=0, sumD=0, px=0; const ref=shots[2];   /* Bild 0/1: Knochen/Hüllkugel erst nach dem ersten Zeichnen fertig */
    for (let k=3;k<N;k++){ const s=shots[k]; let pk=0; for (let i=0;i<s.length;i+=4){ const dd=Math.abs(s[i]-ref[i])+Math.abs(s[i+1]-ref[i+1])+Math.abs(s[i+2]-ref[i+2]); if (dd>30) pk++; sumD+=dd; if (dd>maxD) maxD=dd; } px+=pk; }
    const png=window.SAVE?(()=>{ const c2=document.createElement('canvas'); c2.width=640; c2.height=480; const x=c2.getContext('2d'); const id=x.createImageData(640,480); id.data.set(ref); x.putImageData(id,0,0); return c2.toDataURL('image/png'); })():null;
    let fig=0; for (let i=0;i<ref.length;i+=4) if (Math.abs(ref[i]-0x88)+Math.abs(ref[i+1]-0xaa)+Math.abs(ref[i+2]-0xcc)>20) fig++;
    ren.dispose(); return {figurPx:fig, geaendertePxJeBild:Math.round(px/(N-3)), mittlAbw:+(sumD/(N-3)/ref.length*4).toFixed(4), max:maxD, png};
  },[mode,off]);
  if (r.png){ fs.writeFileSync(`${process.env.SAVE}/${mode}_${off[0]}.png`, Buffer.from(r.png.split(',')[1],'base64')); } delete r.png; console.log(mode.padEnd(4), JSON.stringify(off).padEnd(20), JSON.stringify(r)); }
 await b.close(); })();
