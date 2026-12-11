// 0.208.0 Kastendurchlass Dolomiten: Zahlen (Querungen unter der Straße, alte Mauern) und Bilder einer Querung nahe Strecken-km. Aufruf: [PRE='window.OLD_DLCULV2=1'] [K=0] [OUT=/tmp/c.jpg] node tculv.js
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:960,height:540},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await require('./serve')(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.35'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1&ktx=uastc&gter=2'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='dolo'; $('bots').value='0'; BIKE='road'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:200});
 const st=await p.evaluate(()=>({st:DL88.st, alt:window.DLCULV, kasten:window.DLCULVBOX||0, n:(window.DLCBP||[]).length}));
 console.log(JSON.stringify(st)); if (process.env.EV) console.log('EV', JSON.stringify(await p.evaluate(process.env.EV)));
 // Querungen an der befahrenen Strecke: Abstand zur Strecke, Strecken-km
 const L=await p.evaluate(()=>{ const P=window.DLCBP||[], out=[]; const R=[]; let d=0; for (let i=0;i<pts.length;i++){ if (i) d+=Math.hypot(pts[i].x-pts[i-1].x,pts[i].z-pts[i-1].z); R.push([d,pts[i].x,pts[i].z]); }
   for (const c of P){ let best=1e9, bd=0; for (const r of R){ const q=Math.hypot(r[1]-c[0],r[2]-c[1]); if (q<best){ best=q; bd=r[0]; } } if (best<20) out.push([Math.round(bd),Math.round(best*10)/10,c.map(v=>Math.round(v*10)/10)]); } return out.sort((a,b)=>a[0]-b[0]); });
 console.log('an der Strecke', L.length, JSON.stringify(L.slice(0,40)));
 const POS=process.env.POS?JSON.parse(process.env.POS):(L[+(process.env.K||0)]||[])[2];
 if (POS && process.env.OUT){ for (const [nm,off] of [['a',[7,-1.2]],['b',[-7,-1.2]],['c',[14,4]]]){ await p.evaluate(([c,off])=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0;
      const x=c[0], z=c[1], ex=c[3]-c[0], ez=c[4]-c[1], l=Math.hypot(ex,ez)||1, fx=ex/l, fz=ez/l; // Flussrichtung unter der Straße
      const cx=x-fx*off[0], cz=z-fz*off[0]; window._camFix=[cx+fz*2, c[2]+off[1], cz-fx*2, x, c[2]-1.0, z]; window.__F0=FRC; },[POS,off]);
    await p.waitForFunction(()=>FRC>=window.__F0+40,null,{timeout:1600000,polling:500}); await p.screenshot({path:process.env.OUT.replace('.jpg','_'+nm+'.jpg'),quality:85,type:'jpeg'}); } }
 console.log(errs.length?errs.slice(0,5).join('\n'):'Fehler: none'); await b.close(); })();
