// 0.45.0 Kontrollbilder Ampelanlage: I = Anlagen-Nr (AMP.inst Index), AP = Zufahrt, Bilder: Fahrersicht und schräg von oben. OUT=Präfix
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:900,height:560}}); await serve(ctx);
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='nachm'; ATMO.apply(); $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 const II=+(process.env.I||1), AP=+(process.env.AP||0);
 const info=await p.evaluate(([II,AP])=>{ const I=AMP.inst[II], a=I.ap[AP]; zgApplyStart({x:a.x+a.hx*-60,z:a.z+a.hz*-60}); $('simW').value=0; TRAFFIC.nextT=1e9; document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); return {x:a.x,z:a.z,hx:a.hx,hz:a.hz,st:gStreet(a.E)}; },[II,AP]);
 console.log(JSON.stringify(info)); await p.waitForTimeout(2000);
 const views=[['fahrer',-38,2.2,0,6],['oben',-30,26,8,0]];
 for (const [nm,back,h,side,lift] of views){
   await p.evaluate(([i,back,h,side,lift])=>{ const rx=-i.hz, rz=i.hx, X=i.x+i.hx*back+rx*side, Z=i.z+i.hz*back+rz*side, y=gdemH(X,Z); const tx=i.x+i.hx*14, tz=i.z+i.hz*14; window._camFix=[X,y+h,Z,tx,gdemH(tx,tz)+lift,tz]; window.__F0=FRC; },[info,back,h,side,lift]);
   await p.waitForFunction(()=>FRC>=window.__F0+10,null,{timeout:1600000}); await p.screenshot({timeout:300000,path:(process.env.OUT||'amp')+'_'+nm+'.jpg',quality:82}); console.log('shot',nm); }
 await b.close(); })();
