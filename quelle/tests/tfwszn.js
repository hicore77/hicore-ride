// 0.229.0 Fernwald je Jahreszeit: W=zittau|dolo, Bilder Blick über die Landschaft mit szU Sommer/Herbst/Winter/Frühling (gleiche Sitzung). OUT=bild, CAM='[dx,dy,dz,tx,ty,tz]' relativ zum Fahrer
// PRE='window.OLD_FWSZN=1' = alt (Fernwald immer Sommer)
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:960,height:540}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if (m.type()==='warning'||m.type()==='error') errs.push(m.type()+' '+m.text().slice(0,200)); });
 const W=process.env.W||'zittau';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(PRE=>{ localStorage.setItem('hicoreRide.jz',JSON.stringify('herbst')); if (PRE) eval(PRE); }, process.env.PRE||'');
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(W=>{ SZN.sel='herbst'; selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, W);
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 await p.evaluate(CAM=>{ S.paused=true; meP.v=0; const q=me.g.position, h=headingAt(S.dist), c=JSON.parse(CAM||'[0,40,-30,0,-20,900]'); const R=(a,b)=>[Math.cos(h)*a+Math.sin(h)*b, -Math.sin(h)*a+Math.cos(h)*b];
   const [ax,az]=R(c[0],c[2]), [bx,bz]=R(c[3],c[5]); window._camFix=[q.x+ax,q.y+c[1],q.z+az,q.x+bx,q.y+c[4],q.z+bz]; }, process.env.CAM||'');
 await p.waitForTimeout(+(process.env.WT||45000));
 const info=await p.evaluate(()=>{ let mini=0, dec=0; try{ GT.tiles.forEach(t=>{ const C=t.fo&&t.fo.m2; if (!C) return; for (const im of [C.con,C.br]){ mini+=im.count; const a=im.geometry.attributes.iSz; if (a) for (let i=0;i<im.count;i++) dec+=a.array[i*4]; } }); }catch(e){} const avg=(im,f)=>{ const a=im.instanceColor.array, A=f&&im.geometry.attributes.iSz; let s=[0,0,0], n=0; for (let i=0;i<im.count;i++){ if (A && !A.array[i*4]) continue; s[0]+=a[i*3]; s[1]+=a[i*3+1]; s[2]+=a[i*3+2]; n++; } return n?s.map(v=>+(v/n).toFixed(3)).concat(n):null; };
  let cb=null, cc=null; try{ GT.tiles.forEach(t=>{ const C=t.fo&&t.fo.m2; if (C && C.br.count>50 && !cb) cb=avg(C.br,1); if (C && C.con.count>50 && !cc) cc=avg(C.con,1); }); }catch(e){}
  return {ver:HR_VER, world:WORLD.id, szU:SZ_U&&SZ_U.value.toArray(), fv:FV.fw, mini, dec, miniBr:cb, miniConDec:cc, fvBall:FV.mk&&avg(FV.mk[1])}; });
 console.log(JSON.stringify(info));
 const set=async(n,v)=>{ await p.evaluate(v=>{ SZ_U.value.set(...v); GURtouch(); }, v); await p.waitForTimeout(5000); if (process.env.OUT) await p.screenshot({path:process.env.OUT+'_'+n+'.jpg', quality:85}); };
 await set('herbst', info.szU); await set('sommer',[0,1,0,0]); await set('winter',[0,0,0,1]); await set('herbst2',[0,0,1,0]);
 if (process.env.DBG){ await p.evaluate(()=>{ SZ_U.value.set(0,0,0,1); GURtouch(); FV.mk.forEach(m=>{ m.userData._v=m.visible; m.visible=false; }); }); await p.waitForTimeout(4000); await p.screenshot({path:process.env.OUT+'_ohneFV.jpg',quality:85});
   await p.evaluate(()=>{ FV.mk.forEach(m=>m.visible=m.userData._v); GT.tiles.forEach(t=>{ const C=t.fo&&t.fo.m2; if (C){ C.con.visible=false; C.br.visible=false; } }); window._noMini=1; }); await p.waitForTimeout(1500); await p.screenshot({path:process.env.OUT+'_ohneMini.jpg',quality:85}); }
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
