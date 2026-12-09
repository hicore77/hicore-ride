// 0.172.1 Ostereier: Straßenrand nah (Wiesenblumen), alt PRE='window.OLD_OSTER=1'. W=zittau|dolo|insel OUT=ordner TAG=…
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400)));
 await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },process.env.GFX||'0.5'); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/ostern', tag=process.env.TAG||'x', W=process.env.W||'zittau';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate((w)=>{ selWorld=w; $('bots').value='0'; ATMO.wx='sonne'; ATMO.tod='mittag'; try{ ATMO.apply(); }catch(e){} $('bSim').click(); },W); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; });
 await p.waitForTimeout(2500);
 const V=await p.evaluate((K)=>{ me.g.visible=false; const P=me.g.position, V=[]; const M=new THREE.Matrix4(), v3=new THREE.Vector3();
   K.forEach(k=>{ const t=bloomTexture(k); const best=[]; scene.traverse(o=>{ if (!o.isInstancedMesh || !o.material || !(o.material.map===t || (o.material.userData&&o.material.userData.src&&o.material.userData.src.map===t) || (o.material.colorNode&&o.userData._bt===t))) return; for (let i=0;i<o.count;i++){ o.getMatrixAt(i,M); v3.setFromMatrixPosition(M); o.localToWorld(v3); const d=Math.hypot(v3.x-P.x,v3.z-P.z); best.push([d,v3.x,v3.y,v3.z]); } });
     best.sort((a,b)=>a[0]-b[0]); const c=best[Math.min(best.length-1,3)]; if (c){ const [,x,y,z]=c; V.push([k+'_nah', x+1.3, y+0.75, z+1.3, x, y+0.3, z]); V.push([k+'_mittel', x+4, y+1.6, z+4, x, y+0.2, z]); } else V.push([k+'_fehlt']); });
   return V; }, (process.env.K||'klee').split(','));
 console.log(JSON.stringify(V.map(v=>v[0])));
 for (const v of V.filter(v=>v.length>1)){ await p.evaluate(v=>{ window._camFix=v.slice(1); window.__F0=FRC; },v); await p.waitForFunction(()=>FRC>=window.__F0+6,null,{timeout:1600000}); await p.screenshot({timeout:300000,path:out+'/'+W+'_'+v[0]+'_'+tag+'.jpg',quality:85}); }
 console.log('FEHLER', errs.length?errs.slice(0,8).join('\n'):'none'); await b.close(); })();
