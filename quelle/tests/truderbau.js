// 0.403.0 Ruderwelt: Bauten (ufer.js) gegen Bahnen, Rückfahrbahn und Uferweg prüfen, dazu Bäume, Zuschauer, Dreiecke.
// node truderbau.js (prüft webgpu-spiel, anderer Ordner mit ROOT=)   -> alle Listen unter "auf" müssen leer sein
process.env.ROOT=process.env.ROOT||require('path').join(__dirname,'..','..','webgpu-spiel');
const {chromium}=require('playwright'); const serve=require('./serve.js');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:640,height:400}}); await serve(ctx);
  const p=await ctx.newPage(), L=[]; p.on('console',m=>{ if (m.type()==='error'||/Fehler|Bau .*:/.test(m.text())) L.push(m.text().slice(0,300)); }); p.on('pageerror',e=>L.push('pageerror '+e.message));
  await p.goto('http://127.0.0.1:8765/rudern/index.html?gl=1&sim=1&spm=0&cam=0'); await p.waitForFunction(()=>window.__READY,null,{timeout:120000});
  const r=await p.evaluate(()=>{ renderer.setAnimationLoop(null); const auf={bahn:{},rueck:{},weg:{}}, V=new THREE.Vector3(), hw=CRS.hw; let tri=0; const plus=(o,k)=>{ o[k]=(o[k]||0)+1; };
    scene.traverse(o=>{ if (!o.isMesh||!RUF.st.bau[o.name]) return; const P=o.geometry.attributes.position; tri+=o.geometry.index.count/3; for (let i=0;i<P.count;i++){ V.fromBufferAttribute(P,i).add(o.position); const {x,y,z}=V, a=Math.abs(z);
      if (y<6&&a<8*CRS.lane/2&&x>-8.0&&x<CRS.x1-20) plus(auf.bahn,o.name);                     /* acht Bahnen ab Bootsheck */
      if (y<4&&z>-84&&z<-72&&x>-150&&x<2300) plus(auf.rueck,o.name);                            /* Rückfahrbahn z = −78 */
      if (y-terrH(x,z)<2.3&&y>terrH(x,z)+0.12&&a>hw+6&&a<hw+10.5) plus(auf.weg,o.name); } });  /* Uferweg */
    let baum=0; for (const s of RUF.sitze) if (!isFinite(s[0]+s[1]+s[2])) baum++; return {auf,dreiecke:tri,st:RUF.st,kaputt:baum}; });
  console.log(JSON.stringify(r,null,1)); console.log('Meldungen',L); await b.close(); const leer=Object.values(r.auf).every(o=>!Object.keys(o).length); console.log(leer&&!L.length?'OK':'PRÜFEN'); process.exit(leer&&!L.length?0:1); })();
