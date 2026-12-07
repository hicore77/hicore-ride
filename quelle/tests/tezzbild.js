// 0.101.0 Zittau: Bilder Laubwald nah (Kachelwald GT.w) und Strecke, alt gegen neu. Aufruf: OUT=/ordner TAG=neu [PRE='window.OLD_EZZ=1'] [D=0] node tezzbild.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300)));
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/ezzb', tag=process.env.TAG||'neu'; require('fs').mkdirSync(out,{recursive:true});
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.tod='mittag'; try{ ATMO.apply(); }catch(e){} $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 await p.evaluate(d=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; S.dist=d; snapCam=true; },+(process.env.D||0)); await p.waitForTimeout(9000);
 const V=await p.evaluate(()=>{ const P=me.g.position, s=sun.position.clone().normalize(), V=[]; const best={};
   Object.entries(GT.w||{}).forEach(([k,S])=>{ if (/spruce|pine|bush/.test(k)) return; const im=S.near[0]; if (!im) return; const e=new THREE.Matrix4(); for (let i=0;i<im.count;i++){ im.getMatrixAt(i,e); const x=e.elements[12], y=e.elements[13], z=e.elements[14], d=Math.hypot(x-P.x,z-P.z); if (!best[k]||d<best[k][0]) best[k]=[d,x,y,z]; } });
   const L=Object.entries(best).sort((a,b)=>a[1][0]-b[1][0]).slice(0,3); L.forEach(([k,[d,x,y,z]])=>{ V.push(['wald_'+k, x+s.z*20, y+4, z-s.x*20, x, y+6, z]); });
   if (L[0]){ const [,[,x,y,z]]=L[0]; V.push(['wald_oben', x+s.x*70, y+45, z+s.z*70, x, y, z]); } return V; });
 for (const v of V){ await p.evaluate(v=>{ window._camFix=v.slice(1); window.__F0=FRC; },v); await p.waitForTimeout(3000); await p.waitForFunction(()=>FRC>=window.__F0+6,null,{timeout:1600000}); await p.screenshot({timeout:300000,path:out+'/'+v[0]+'_'+tag+'.jpg',quality:85}); console.log('BILD', v[0]); }
 console.log('FEHLER', errs.length?errs.join('\n'):'none'); await b.close(); })();
