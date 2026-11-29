// 0.30.1 Karte/Minikarte mit Wegen und Gewässern + Zählung Wege unter Wasser / Bäume im Wasser (ohne 3D-Warten).
// OUT Ordner, BMX/BMZ/BMS Mittelpunkt und Maßstab der großen Karte, ROOT anderer gpu-Ordner (Vergleich)
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:820}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ if (m.type()==='error' && !/404/.test(m.text())) errs.push(m.text().slice(0,300)); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ START_PICK={x:3190,z:-4140,n:'See'}; selWorld='zittau'; $('bots').value='0'; BIKE='mtb'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 const out=process.env.OUT; require('fs').mkdirSync(out,{recursive:true});
 const st=await p.evaluate(()=>{ const W=waysData()||[]; let n=0, wet=0, deep=0, wl=[]; for (const w of W){ if (w.fl&24) continue; for (let j=0;j<w.P.length;j+=2){ const x=w.P[j], z=w.P[j+1], q=zwAt(x,z); if (!q || q.wf<0.02) continue; n++; const y=terrMeshY(x,z)+0.08; if (y<q.L+0.02){ wet++; if (y<q.L-0.2) deep++; if (wl.length<8) wl.push([Math.round(x),Math.round(z),+(q.L-y).toFixed(2)]); } } }
   return {wegpunkteAmWasser:n, unterWasser:wet, tiefer20cm:deep, bsp:wl, lakes:window.ZGLAKES}; });
 console.log('STAT', JSON.stringify(st));
 await p.waitForTimeout(1500); await p.screenshot({path:out+'/mini.png', clip:{x:1180-180,y:40,width:180,height:180}});
 await p.evaluate(([x,z,s])=>{ bmOpen(false); BM.cx=x; BM.cz=z; BM.sc=s; bmDraw(); },[+(process.env.BMX||2786),+(process.env.BMZ||-4382),+(process.env.BMS||0.25)]);
 await p.waitForTimeout(800); await p.screenshot({path:out+'/karte.png'});
 const t=await p.evaluate(()=>{ const t0=performance.now(); for (let i=0;i<10;i++){ BM.bk=null; bmDraw(); } const a=(performance.now()-t0)/10, t1=performance.now(); for (let i=0;i<10;i++) bmDraw(); const c=(performance.now()-t1)/10, t2=performance.now(); for (let i=0;i<10;i++) mmDraw(); return {grundNeu:a.toFixed(1), nurStrecke:c.toFixed(1), mini:((performance.now()-t2)/10).toFixed(2), nbg:MM.nbg}; });
 console.log('ZEIT ms', JSON.stringify(t));
 await p.evaluate(()=>{ BM.sc=0.06; BM.cx=0; BM.cz=-5000; bmDraw(); }); await p.waitForTimeout(500); await p.screenshot({path:out+'/karte_fern.png'});
 console.log(errs.length?errs.slice(0,20).join('\n'):'Fehler: none'); await b.close(); })();
