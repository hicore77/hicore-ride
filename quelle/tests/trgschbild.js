// 0.209.0 Bilder Dreiländereck: Ampel (Region), Wegweisertafel, sorbische Ortstafel, blaue Tafel in CZ/PL. WHAT=amp|tw|ort|blau|pfeil (0.210.0 Abbiegepfeile Region), NEAR='[x,z]' (nächstes Objekt dazu), OUT=Präfix
// Kamera über window._camFix; Schilder entstehen erst beim Kachelbau, deshalb wird der Fahrer erst dorthin gesetzt und gewartet.
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:1000,height:600}}); await serve(ctx);
 const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='mittag'; ATMO.apply(); $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 const WHAT=process.env.WHAT||'amp', NEAR=JSON.parse(process.env.NEAR||'[17642,-34099]');
 const info=await p.evaluate(([WHAT,NEAR])=>{ const dd=o=>Math.hypot(o.x-NEAR[0],o.z-NEAR[1]); let T=null;
   if (WHAT==='amp'){ const L=AMP.inst.filter(I=>I.kind==='k' && !rgInZ(I.x,I.z)).sort((a,b)=>dd(a)-dd(b)); const I=L[0], a=I.ap.slice().sort((p,q)=>(p.E.c-q.E.c))[0]; T={x:a.x, z:a.z, hx:a.hx, hz:a.hz, back:-42, h:3.2, look:16, side:0}; }
   else if (WHAT==='pfeil'){ const W=TRAFFIC.lnTLIdx().filter(w=>!rgInZ(w.x,w.z)).sort((a,b)=>dd(a)-dd(b)); const w=W[0]; T={x:w.x-w.dx*40, z:w.z-w.dz*40, hx:w.dx, hz:w.dz, back:-14, h:2.6, look:20, side:0, L:w.L}; }
   else { const st=gnSigns().filter(o=>!rgInZ(o.x,o.z)); const L=st.filter(o=>WHAT==='ort'?(o.t==='ort'&&o.sorb):WHAT==='blau'?(o.t==='tw'&&o.land):WHAT==='vz'?(o.t==='vz'):(o.t==='tw'&&!o.land&&o.blocks.length>=2)).sort((a,b)=>dd(a)-dd(b)); const o=L[0];
     if (o.res){ const ok=o.res(); o.res=null; o.dead=!ok; } const fx=-Math.sin(o.rot), fz=-Math.cos(o.rot); T={x:o.x, z:o.z, hx:-fx, hz:-fz, back:o.t==='ort'?9:13, h:1.9, look:0, side:-2.5, o:{t:o.t, name:o.name, sorb:o.sorb, kr:o.kr, blocks:o.blocks, land:o.land}};
     T.hx=-T.hx; T.hz=-T.hz; }
   zgApplyStart({x:T.x-T.hx*60, z:T.z-T.hz*60}); $('simW').value=0; TRAFFIC.nextT=1e9; document.querySelectorAll('body>div').forEach(e=>{ if (!e.querySelector('canvas')) e.style.visibility='hidden'; }); return T; },[WHAT,NEAR]);
 console.log(JSON.stringify(info)); await p.waitForTimeout(4000);
 const views=(WHAT==='amp'||WHAT==='pfeil')?[['fahrer',info.back,2.2,0,4],['oben',-30,24,10,0]]:[['nah',0,0,0,0]];
 for (const [nm,back,h,side,lift] of views){
   await p.evaluate(([i,nm,back,h,side,lift])=>{ let X,Z,y,tx,tz,ty; if (nm==='nah'){ const rx=-i.hz, rz=i.hx; X=i.x-i.hx*i.back+rx*i.side; Z=i.z-i.hz*i.back+rz*i.side; y=gdemH(X,Z)+i.h; tx=i.x; tz=i.z; ty=gdemH(tx,tz)+2.2; }
     else { const rx=-i.hz, rz=i.hx; X=i.x+i.hx*back+rx*side; Z=i.z+i.hz*back+rz*side; y=gdemH(X,Z)+h; tx=i.x+i.hx*14; tz=i.z+i.hz*14; ty=gdemH(tx,tz)+lift; }
     window._camFix=[X,y,Z,tx,ty,tz]; zgApplyStart({x:X,z:Z}); $('simW').value=0; window.__F0=FRC; },[info,nm,back,h,side,lift]);
   await p.waitForFunction(()=>FRC>=window.__F0+60,null,{timeout:1600000}); await p.screenshot({timeout:300000,path:(process.env.OUT||'/tmp/rg')+'_'+WHAT+'_'+nm+'.jpg',quality:84}); console.log('shot',nm); }
 await b.close(); })();
