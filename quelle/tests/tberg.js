// 0.67.0: Bergrücken prüfen. Bild aus der Fahrerkamera bei D (m) und Strahlprobe auf einem Raster: welches Netz liegt wo im Bild (Kachel, Grobgelände, Panorama), wie weit weg.
// Aufruf: D=750 OUT=/pfad/bild.png [PRE='window.X=1'] [YAW=grad] node tberg.js
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await require('./serve')(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1&ktx=uastc&gter=2'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='dolo'; $('bots').value='0'; BIKE='road'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:200});
 const s0=await p.evaluate(()=>S.dist); console.log('EXT', await p.evaluate(()=>Math.round(EXT))); const YAW=JSON.parse(process.env.YAW||'[0,60,120,180,240,300]');
 for (const d of JSON.parse(process.env.D||'[750]')){
  await p.evaluate(d=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; window._camFix=null; S.dist=d; snapCam=true; window.__F0=FRC; },s0+d); await p.waitForFunction(()=>FRC>=window.__F0+40,null,{timeout:1600000,polling:500});
  for (const yaw of YAW){ await p.evaluate(yaw=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); const a=posAt(S.dist), r=yaw*Math.PI/180, y=terrainH(a.x,a.z)+(window.CH||3); window._camFix=[a.x,y,a.z,a.x+Math.sin(r)*3000,y+(window.LY===undefined?450:window.LY),a.z-Math.cos(r)*3000]; window.__F0=FRC; },yaw);
   await p.waitForFunction(()=>FRC>=window.__F0+25,null,{timeout:1600000,polling:500}); if (process.env.OUT) await p.screenshot({path:process.env.OUT.replace('.png','_'+d+'_'+yaw+'.jpg'),quality:85,type:'jpeg'});
   if (!process.env.NORAY){ const r=await p.evaluate(()=>{ const rc=new THREE.Raycaster(); rc.far=60000; const out=[]; const nm=o=>(o.name||'')+' '+o.material.type.replace('Mesh','').replace('Material','')+' v'+o.geometry.attributes.position.count+' ['+Object.keys(o.geometry.attributes).join(',')+']'+(o.parent===worldGroup?' wG':'');
     for (const v of [0.3,0.25,0.2,0.15]){ const row=[]; for (const u of [-0.6,-0.4,-0.2,0,0.2,0.4]){ rc.setFromCamera(new THREE.Vector2(u,v),camera); const h=rc.intersectObjects(scene.children,true).filter(x=>x.object.isMesh&&x.object.visible&&!x.object.isSkinnedMesh&&!x.object.isInstancedMesh&&x.object.material.type!=='MeshBasicMaterial')[0]; row.push(h?Math.round(h.distance)+'m '+nm(h.object)+' @'+Math.round(h.point.x)+','+Math.round(h.point.y)+','+Math.round(h.point.z)+' ny'+(h.face?h.face.normal.y.toFixed(2):''):'-'); } out.push(' v='+v+': '+row.join(' | ')); } return out; });
    console.log('D='+d+' Blick '+yaw+'°\n'+r.join('\n')); } } }
 console.log(errs.length?errs.slice(0,5).join('\n'):'Fehler: none'); await b.close(); })();
