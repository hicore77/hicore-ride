// 0.104.0 Felsen Sonneninsel prozedural: Zahlen (Felsen, Kiesel, Dreiecke nah/fern, Bauzeit), Speicher, Bildzeit je Szene, Bilder nah/mittel/Strecke.
// Aufruf: OUT=/pfad/ordner [TAG=neu] [PRE='window.OLD_RK=1'] [GFX=0.7] [SHOTS=0] node tfels.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ const t=m.text(); if (/felsen/i.test(t)) console.log('LOG',t.slice(0,300)); if (m.type()==='error' && !/404|ERR_TUNNEL/.test(t)) errs.push(m.type()+' '+t.slice(0,300)); });
 const GFX=process.env.GFX||'0.7'; await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },GFX); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/fels', tag=process.env.TAG||'neu'; require('fs').mkdirSync(out,{recursive:true});
 const t0=Date.now(); await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000}); const tm=Date.now();
 await p.evaluate(()=>{ selWorld='insel'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.tod='mittag'; try{ ATMO.apply(); }catch(e){} $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 console.log('Ladezeit Menü', ((tm-t0)/1000).toFixed(1),'s, Weltstart', ((Date.now()-tm)/1000).toFixed(1),'s');
 await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; });
 const st=await p.evaluate(()=>{ const tri=g=>(g.index?g.index.count:g.attributes.position.count)/3; let fi=0, ft=0, fn=0; worldGroup.traverse(o=>{ if (o.isInstancedMesh && (/^fels_rk/.test(o.name) || (PROP_LIB.fels_1&&o.geometry===PROP_LIB.fels_1[0].geo) || (PROP_LIB.fels_3&&o.geometry===PROP_LIB.fels_3[0].geo))){ fn++; fi+=o.count; ft+=o.count*tri(o.geometry); } });
   return {fls:FLS.st, on:FLS.on, netze:fn, instanzen:fi, dreieckeJetzt:Math.round(ft), mem:JSON.stringify(renderer.info.memory||{})}; });
 console.log('STAT', JSON.stringify(st));
 // Felsen-Orte (neu: aus FLS.v, alt: aus den Instanzen)
 const rocks=await p.evaluate(()=>{ const R=[], m=new THREE.Matrix4(), P=new THREE.Vector3(); if (FLS.on) FLS.v.forEach(g=>g.L.forEach(q=>{ P.setFromMatrixPosition(q.M); R.push([P.x,P.y,P.z]); }));
   else worldGroup.traverse(o=>{ if (o.isInstancedMesh && PROP_LIB.fels_1 && (o.geometry===PROP_LIB.fels_1[0].geo||o.geometry===PROP_LIB.fels_3[0].geo)) for (let i=0;i<o.count;i++){ o.getMatrixAt(i,m); P.setFromMatrixPosition(m); R.push([P.x,P.y,P.z]); } });
   R.sort((a,b)=>a[0]-b[0]||a[2]-b[2]); return R; });
 const views=[]; const pick=[4,10,17].map(i=>rocks[Math.min(i,rocks.length-1)]).filter(Boolean);
 pick.forEach((r,i)=>{ views.push(['fels'+i+'_nah', r[0]+5, r[1]+1.6, r[2]+3.5, r[0], r[1]+0.5, r[2]]); views.push(['fels'+i+'_mittel', r[0]+16, r[1]+4, r[2]+11, r[0], r[1]+0.5, r[2]]); });
 const sf=[]; for (const v of views){ await p.evaluate(v=>{ window._camFix=v.slice(1); window.__F0=FRC; },v); await p.waitForFunction(()=>FRC>=window.__F0+8,null,{timeout:1600000});
   const ms=await p.evaluate(async()=>{ const t=[]; for (let i=0;i<6;i++){ const a=performance.now(), f=FRC; await new Promise(r=>{ const w=()=>FRC>f?r():requestAnimationFrame(w); w(); }); t.push(performance.now()-a); } t.sort((a,b)=>a-b); return t[3]; });
   sf.push([v[0],Math.round(ms)]); if (process.env.SHOTS!=='0') await p.screenshot({timeout:300000,path:out+'/'+v[0]+'_'+tag+'.jpg',quality:85}); }
 console.log('BILDZEIT ms (Median, SwiftShader)', JSON.stringify(sf));
 console.log('FEHLER', errs.length?errs.slice(0,8).join('\n'):'none'); await b.close(); })();
