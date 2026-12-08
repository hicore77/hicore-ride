// 0.123.0 Startkarte: Wegenetz je Rad (Kanten/km), Bilder Menü-Karte je Rad, Pinch per Touch-Ereignissen, Tipp auf Weg, Start von einem Weg (Startrunde gebaut?).
// OUT Ordner für Bilder; START=0 überspringt den Weltstart. PRE='window.OLD_MAPALL=1' = alt
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:820}, hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,500))); p.on('console',m=>{ if (m.type()==='error' && !/404|ERR_TUNNEL/.test(m.text())) errs.push(m.text().slice(0,300)); });
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/k123'; fs.mkdirSync(out,{recursive:true});
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; try{ spRender(); }catch(e){} });
 for (const bike of ['road','gravel','mtb']){
   const r=await p.evaluate(async bk=>{ BIKE=bk; BM.rl=null; const t0=performance.now(); await $('bPickStart').onclick(); const t1=performance.now(); BM.cx=3150; BM.cz=-4200; BM.sc=0.35; BM.fast=false; bmDraw(); const L=BM.rl; return {bike:bk, key:L&&L.key, kanten:L&&L.nE, km:L&&+L.km.toFixed(0), oeffnenMs:Math.round(t1-t0), hint:$('bmHint').textContent}; },bike);
   console.log('NETZ', JSON.stringify(r)); await p.waitForTimeout(400); await p.screenshot({path:out+'/karte_'+bike+'.jpg',type:'jpeg',quality:85});
   await p.evaluate(()=>{ BM.cx=0; BM.cz=-5000; BM.sc=0.06; BM.fast=false; bmDraw(); }); await p.waitForTimeout(300); await p.screenshot({path:out+'/fern_'+bike+'.jpg',type:'jpeg',quality:85});
   await p.evaluate(()=>bmClose()); }
 // Pinch: zwei Zeiger per CDP-Touch
 await p.evaluate(()=>{ BIKE='mtb'; }); await p.evaluate(async()=>{ await $('bPickStart').onclick(); BM.cx=3150; BM.cz=-4200; BM.sc=0.2; BM.fast=false; bmDraw(); });
 const cdp=await ctx.newCDPSession(p); const T=(type,pts)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:pts.map((q,i)=>({x:q[0],y:q[1],id:i}))});
 const before=await p.evaluate(()=>{ const r=$('bmCv').getBoundingClientRect(); const mx=700-r.width/2, my=400-r.height/2; return {sc:BM.sc, wx:BM.cx+mx/BM.sc, wz:BM.cz+my/BM.sc}; });
 await T('touchStart',[[650,400],[750,400]]); for (let i=1;i<=8;i++){ await T('touchMove',[[650-i*12,400],[750+i*12,400]]); await p.waitForTimeout(30); } await T('touchEnd',[]); await p.waitForTimeout(400);
 const after=await p.evaluate(()=>{ const r=$('bmCv').getBoundingClientRect(); const mx=700-r.width/2, my=400-r.height/2; return {sc:BM.sc, wx:BM.cx+mx/BM.sc, wz:BM.cz+my/BM.sc, fast:BM.fast, bk:BM.bk===null}; });
 console.log('PINCH vorher', JSON.stringify(before), 'nachher', JSON.stringify(after), 'Faktor', (after.sc/before.sc).toFixed(2), '(soll 2,92), Mittelpunkt verschoben m', Math.hypot(after.wx-before.wx,after.wz-before.wz).toFixed(1));
 await p.screenshot({path:out+'/pinch.jpg',type:'jpeg',quality:85});
 // Zeitmessung Zeichnen
 const tm=await p.evaluate(()=>{ const f=()=>{ const t=performance.now(); for (let i=0;i<5;i++){ BM.bk=null; BM.fast=false; bmDraw(); } return ((performance.now()-t)/5).toFixed(1); }; BM.sc=0.06; BM.cx=0; BM.cz=-5000; const fern=f(); BM.sc=0.3; BM.cx=3150; BM.cz=-4200; const nah=f(); const t=performance.now(); for (let i=0;i<10;i++){ BM.cx+=3; BM.fast=true; bmDraw(); } const schnell=((performance.now()-t)/10).toFixed(2); BM.fast=false; return {grundFern:fern, grundNah:nah, gesteBild:schnell}; });
 console.log('ZEIT ms', JSON.stringify(tm));
 // Tipp auf einen Weg (MTB): nächsten Weg (kind w) zum Mittelpunkt suchen, dorthin tippen
 const tap=await p.evaluate(()=>{ const R=GN.rg; let best=null; R.edges.forEach(E=>{ if (E.kind!=='w' || !BM.rl.on[E.k] || E.c===15) return; const m=(E.xz.length>>2)*2, x=E.xz[m], z=E.xz[m+1], d=Math.hypot(x-3150,z+4200); if (!best||d<best.d) best={d,x,z,k:E.k}; }); BM.cx=best.x; BM.cz=best.z; BM.sc=0.6; BM.fast=false; bmDraw(); const r=$('bmCv').getBoundingClientRect(); return {x:r.left+r.width/2, y:r.top+r.height/2, k:best.k}; });
 await p.mouse.click(tap.x, tap.y); await p.waitForTimeout(300);
 const sel=await p.evaluate(()=>({sel:BM.sel, title:$('bmTitle').textContent, go:$('bmGo').style.display})); console.log('TIPP', JSON.stringify(sel));
 await p.screenshot({path:out+'/tipp.jpg',type:'jpeg',quality:85});
 if (process.env.START!=='0'){
   await p.evaluate(()=>{ $('bmGo').click(); $('bots').value='0'; }).catch(()=>{});
   await p.evaluate(b2=>{ BIKE=b2; $('bSim').click(); }, process.env.SB||'gravel'); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:500});
   const st=await p.evaluate(()=>{ const r=NET.main, a=posAt(S.dist); const kinds={}; r.ents.forEach(en=>{ const E=GN.rg.edges[en.e]; kinds[E.kind]=(kinds[E.kind]||0)+(en.r1-en.r0); }); for (const k in kinds) kinds[k]=Math.round(kinds[k]); return {sp:START_PICK, startW:GN.rg.stat.startW, abstandStartM:+Math.hypot(a.x-START_PICK.x,a.z-START_PICK.z).toFixed(1), rundeKm:+(r.len/1000).toFixed(2), mJeArt:kinds, ersteKante:GN.rg.edges[r.ents[0].e].kind}; });
   console.log('START', JSON.stringify(st));
   await p.evaluate(()=>{ bmOpen(false); }); await p.waitForTimeout(800); await p.screenshot({path:out+'/fahrt_karte.jpg',type:'jpeg',quality:85});
 }
 console.log(errs.length?errs.slice(0,20).join('\n'):'Fehler: none'); await b.close(); })();
