// 0.95.0 Wiese ohne Kachelmuster: Blick auf eine Wiese (gnLC==2, keine Straße in 25 m) nahe AT, Bilder für Vergleich alt/neu.
// Aufruf: OUT=/pfad/ordner [AT='[1440,-7366]'] [PRE='window.OLD_GRASSPAT=1'] [TAG=alt] [GFX=0.7] node tgras.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ const t=m.text(); if (m.type()==='error' && !/404|ERR_TUNNEL/.test(t)) errs.push(m.type()+' '+t.slice(0,300)); });
 const GFX=process.env.GFX||'0.7'; await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },GFX); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const AT=JSON.parse(process.env.AT||'[1440,-7366]'), out=process.env.OUT||'/tmp/gras', tag=process.env.TAG||'neu'; require('fs').mkdirSync(out,{recursive:true});
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(([x,z])=>{ START_PICK={x,z,n:'Gras'}; selWorld='zittau'; $('bots').value='0'; BIKE='road'; $('bSim').click(); },AT); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 console.log('VERS', await p.evaluate(()=>JSON.stringify({ktx:VERS.ktx,gter:VERS.gter,ktxMode:KTXV.mode,fein:!!(GT.mat&&GT.mat.userData.feinT),texNeu:!!window.TEX_NEU})));
 const views=await p.evaluate(([ax,az])=>{ const V=[]; for (let r=20;r<300 && V.length<2;r+=10) for (let a=0;a<6.28 && V.length<2;a+=0.4){ const x=ax+Math.cos(a)*r, z=az+Math.sin(a)*r; let ok=true;
     for (let k=0;k<=40 && ok;k+=5){ const px=x+k*0.8, pz=z+k*0.6; if (gnLC(px,pz)!==2 || gnNear(px,pz,30).d<22) ok=false; } if (!ok) continue;
     const y=terrMeshY(x,z); V.push([V.length?'flach':'schraeg', x, y+(V.length?6:2.2), z, x+24, terrMeshY(x+24,z+18), z+18]); } if (V.length){ const [,x,,z]=V[0]; V.push(['hoch', x, terrMeshY(x,z)+14, z, x+64, terrMeshY(x+64,z+48), z+48]); } return V; },AT);
 for (const v of views){ await p.evaluate(c=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); window._camFix=c; window.__F0=FRC; },v.slice(1));
   await p.waitForFunction(()=>FRC>=window.__F0+45 && !ZF.q.length,null,{timeout:1600000,polling:500}); await p.screenshot({path:out+'/'+tag+'_'+v[0]+'.jpg',quality:88,type:'jpeg'}); console.log('BILD', tag, v[0], JSON.stringify(v.slice(1).map(Math.round))); }
 console.log('ERR', errs.length?errs.join('\n'):'none'); await b.close(); })();
