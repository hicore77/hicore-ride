// 0.214.0 Fahrplanzug in Fahrt von der Seite (Räder/Gleis); PX/PZ statt ORT = Punkt, DMIN/DMAX Abstand, ALT=1 alter Stand: sucht ab UHR eine Minute, in der ein Regionalzug nahe ORT fährt, hält die Uhr an, Bilder OUT_nah/_weit.jpg
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1100,height:620}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message));
 await p.addInitScript(`window.BUS_CLOCK=${process.env.UHR||420};window.BUS_DAY=1;window.PX=${process.env.PX||null};window.PZ=${process.env.PZ||null};window.DMAX=${process.env.DMAX||700};window.OLD_DBTIEF=${process.env.ALT?1:0};`);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='mittag'; ATMO.apply(); $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:1200000});
 await p.evaluate((ORT)=>{ const s=window.PX!==null?[window.PX,window.PZ]:ZUGFP.S.find(q=>q[2]===ORT); window.__st=s; zgApplyStart({x:s[0],z:s[1]}); $('simW').value=0; document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); }, process.env.ORT||'Zittau');
 await p.waitForTimeout(3000);
 const info=await p.evaluate(async(DMIN)=>{ const wait=ms=>new Promise(r=>setTimeout(r,ms)), s=window.__st; for (let i=0;i<60 && !(RBN.on&&RBN.grp);i++) await wait(1000);
   for (let tm=window.BUS_CLOCK; tm<1380; tm+=0.25){ window.BUS_CLOCK=tm; BUSFPS.sim=0; meP.v=0; ZFP._cd=0; ZFP.step(1.2); ZFP.step(1.2); RBN.trStep&&0;
     const T=RBN.tr.find(t=>{ if (!t.fp) return false; const w=ZFP.where(ZUGFP.T[t.fp.ti],t.fp.pc,t.fp.P,tm-t.fp.sh); if (!w||w.halt||w.v<8) return false; const q=RBN.trAt(t.fp.P,w.s), d=Math.hypot(q.x-s[0],q.z-s[1]); return d>DMIN && d<window.DMAX; });
     if (T){ BUSFPS.clock=()=>tm; window.__T=T; const cp=T.cars[0].o.position; try{ zgApplyStart({x:cp.x,z:cp.z}); }catch(e){} meP.v=0; await wait(1500); return {linie:T.fp.nm, uhr:tm, s:Math.round(T.s), ci:(()=>{ const P=T.fp.P; let lo=0; for (let i=0;i<P.n;i++) if (P.S[i]<=T.s) lo=i; return P.CI[lo]; })(), pos:T.cars[0].o.position.toArray().map(Math.round)}; }
     if ((tm*4)%40===0) await wait(0); } return {fehler:'kein Zug'}; }, +(process.env.DMIN||150));
 console.log(JSON.stringify(info)); if (info.fehler){ await b.close(); return; }
 await p.waitForTimeout(20000);
 for (const [nm,cp,tp] of [['nah',[-7,1.2,3],[0,0.8,0]],['weit',[-16,3.5,14],[0,1.5,-6]]]){
   await p.evaluate(([cp,tp])=>{ const c=window.__T.cars[0].o, a=c.localToWorld(new THREE.Vector3(...cp)), t=c.localToWorld(new THREE.Vector3(...tp)); window._camFix=[a.x,a.y,a.z,t.x,t.y,t.z]; window.__F0=FRC; },[cp,tp]);
   await p.waitForFunction(()=>FRC>=window.__F0+10,null,{timeout:1600000}); await p.screenshot({timeout:300000,path:(process.env.OUT||'/tmp/zfp/seite')+'_'+nm+'.jpg',quality:84}); console.log('shot',nm); }
 await b.close(); })();
