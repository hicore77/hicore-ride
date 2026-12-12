// 0.241.0 Bildbäume weiter in die Ferne: Bilder (Herbst/Sommer) + Zahlen (Bildbäume, Minikronen, Zeit gtForestLOD, Dreiecke). PRE='window.OLD_FWIMP=1' = alt
// W=zittau, OUT=bildpräfix, CAM='[dx,dy,dz,tx,ty,tz]' relativ zum Fahrer (wie tfwszn), AT='[x,z]' Startpunkt optional (setzt S.dist nicht, nur Kamera)
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:820}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if ((m.type()==='warning'||m.type()==='error') && !/Canvas2D/.test(m.text())) errs.push(m.type()+' '+m.text().slice(0,200)); });
 const W=process.env.W||'zittau';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(PRE=>{ localStorage.setItem('hicoreRide.jz',JSON.stringify('herbst')); localStorage.setItem('hicoreRide.gfx',JSON.stringify('0.7')); if (PRE) eval(PRE); }, process.env.PRE||'');
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(W=>{ SZN.sel='herbst'; selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, W);
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 if (process.env.KM) { await p.evaluate(km=>{ S.dist=km*1000; }, +process.env.KM); }
 await p.evaluate(CAM=>{ S.paused=true; meP.v=0; const q=me.g.position, h=headingAt(S.dist), c=JSON.parse(CAM||'[0,3,-6,0,2,600]'); const R=(a,b)=>[Math.cos(h)*a+Math.sin(h)*b, -Math.sin(h)*a+Math.cos(h)*b];
   const [ax,az]=R(c[0],c[2]), [bx,bz]=R(c[3],c[5]); window._camFix=[q.x+ax,q.y+c[1],q.z+az,q.x+bx,q.y+c[4],q.z+bz]; }, process.env.CAM||'');
 await p.waitForTimeout(+(process.env.WT||60000));
 const info=await p.evaluate(()=>{ const cp=camera.position.clone(); const ts=[]; for (let i=0;i<6;i++){ GT.flast=null; const t=performance.now(); gtForestLOD(cp); ts.push(performance.now()-t); }
   let mini=0; GT.tiles.forEach(t=>{ const C=t.fo&&t.fo.m2; if (C) mini+=C.con.count+C.br.count; });
   const info=renderer.info&&renderer.info.render; return {ver:HR_VER, fi:GT.fi, imp:GT.imp?GT.imp.n:0, impCap:GT.imp?GT.imp.cap:0, mini, lodMs:ts.map(v=>+v.toFixed(1)), tris:info&&info.triangles, calls:info&&info.calls, tiles:GT.tiles.size}; });
 console.log(JSON.stringify(info));
 const ft=await p.evaluate(async()=>{ const a=[]; let l=performance.now(); for (let i=0;i<20;i++){ await new Promise(r=>requestAnimationFrame(r)); const n=performance.now(); a.push(n-l); l=n; } a.sort((x,y)=>x-y); return {med:+a[10].toFixed(1), tris:renderer.info.render.triangles}; });
 console.log('Bildzeit (SwiftShader, nur relativ)', JSON.stringify(ft));
 const set=async(n,v)=>{ await p.evaluate(v=>{ SZ_U.value.set(...v); GURtouch(); }, v); await p.waitForTimeout(6000); if (process.env.OUT) await p.screenshot({path:process.env.OUT+'_'+n+'.jpg', quality:85}); };
 const views=JSON.parse(process.env.VIEWS||'[]');
 for (let i=0;i<views.length;i++){ await p.evaluate(c=>{ const q=me.g.position, h=headingAt(S.dist); const R=(a,b)=>[Math.cos(h)*a+Math.sin(h)*b, -Math.sin(h)*a+Math.cos(h)*b]; const [ax,az]=R(c[0],c[2]), [bx,bz]=R(c[3],c[5]); window._camFix=[q.x+ax,q.y+c[1],q.z+az,q.x+bx,q.y+c[4],q.z+bz]; }, views[i]); await p.waitForTimeout(20000); await p.evaluate(()=>{ GT.flast=null; }); await set('v'+i,[0,0,1,0]); }
 if (!views.length){ await set('herbst',[0,0,1,0]); if (!process.env.ONLYH) await set('sommer',[0,1,0,0]); }
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
