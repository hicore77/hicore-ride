// 0.189.0 Regenjacke Stoffsimulation: zeichnet die Fahrerfigur beim Anziehen Bild für Bild auf (Ruhelage, Dreiecke, UV einmal; je Bild alle Hautpunkte + Handgelenke in Fahrer-Koordinaten me.g).
// Aufruf: OUT=/tmp/jkcap FPS=30 node tjkcap.js   → OUT/rest.json, OUT/frames.bin (Float32: Bild × Punkte × 3), OUT/hands.json
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs');
(async()=>{ const OUT=process.env.OUT||'/tmp/jkcap', FPS=+(process.env.FPS||30); fs.mkdirSync(OUT,{recursive:true});
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:400}}); await serve(ctx); const p=await ctx.newPage();
 p.on('pageerror',e=>console.log('PE',e.message.slice(0,300)));
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.35'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ START_PICK={x:3941,z:-5778,n:'Cap'}; selWorld='insel'; $('bots').value='0'; BIKE='road'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 const info=await p.evaluate(()=>{ TRAFFIC.nextT=1e9; window.STOP_FORCE=0; window.LOOK_FORCE=0; window.KLEID_LVL=0; window.KLEID_RAIN=1; KLEID.wetT=100; KLEID.rs[0].st=1; KLEID.rs[0].rn=1;
   window.KLEID_TFIX=0; me._kg={id:'jkAn',t:0,dur:JK_T}; let M=null; me.glb.holder.traverse(o=>{ if (o.isSkinnedMesh) M=o; });
   const g=M.geometry, P=g.attributes.position, U=g.attributes.uv; window.__M=M;
   return {n:P.count, JK_T, rest:Array.from(P.array), uv:Array.from(U.array), idx:Array.from(g.index.array)}; });
 fs.writeFileSync(OUT+'/rest.json', JSON.stringify(info)); console.log('Punkte', info.n, 'JK_T', info.JK_T);
 const NF=Math.ceil(info.JK_T*FPS)+1, fd=fs.openSync(OUT+'/frames.bin','w'), hands=[];
 for (let f=0; f<NF; f++){ const t=f/FPS;
   await p.evaluate(t=>{ window.KLEID_TFIX=t; if (!me._kg) me._kg={id:'jkAn',t,dur:JK_T}; window.__F0=FRC; },t);
   await p.waitForFunction(()=>FRC>=window.__F0+2,null,{timeout:120000,polling:50});
   const r=await p.evaluate(()=>{ const M=window.__M, n=M.geometry.attributes.position.count, out=new Float32Array(n*3), v=new THREE.Vector3();
     me.g.updateMatrixWorld(true); M.skeleton.update(); const inv=me.g.matrixWorld.clone().invert(), T=inv.multiply(M.matrixWorld);
     for (let i=0;i<n;i++){ M.getVertexPosition(i,v); v.applyMatrix4(T); out[i*3]=v.x; out[i*3+1]=v.y; out[i*3+2]=v.z; }
     const u8=new Uint8Array(out.buffer); let s=''; for (let i=0;i<u8.length;i+=8192) s+=String.fromCharCode.apply(null,u8.subarray(i,i+8192));
     const w=me.glb._wr||{}; return {b:btoa(s), L:w.Left?w.Left.toArray():null, R:w.Right?w.Right.toArray():null, tt:me._kg?jkTT(me._kg):null}; });
   fs.writeSync(fd, Buffer.from(r.b,'base64')); hands.push({L:r.L, R:r.R, tt:r.tt});
   if (f%30===0) console.log('Bild', f, '/', NF, 'tt', r.tt&&r.tt.toFixed(2)); }
 fs.closeSync(fd); fs.writeFileSync(OUT+'/hands.json', JSON.stringify({FPS, NF, hands})); await b.close(); console.log('fertig'); })();
