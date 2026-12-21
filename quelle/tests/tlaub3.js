// 0.283.0 Laub am Boden: Bilder Herbst aus Fahrersicht und schräg von oben. W=zittau OUT=/tmp/l/neu [PRE='window.OLD_SZLEAF3=1'] [AT=km-Meter]
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:960,height:540}}); await require("./serve")(ctx); if (process.env.PRE) await ctx.addInitScript(process.env.PRE); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if (m.type()==='warning' && /laub|jahreszeit/.test(m.text())) errs.push('W '+m.text()); });
 const W=process.env.W||'zittau';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(()=>{ localStorage.setItem('hicoreRide.jz',JSON.stringify('herbst')); });
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(W=>{ SZN.sel='herbst'; selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, W);
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 if (process.env.AT) await p.evaluate(AT=>{ try{ S.dist=+AT; placeRider(me,S.dist,TRAFFIC.rLane,false); }catch(e){} }, process.env.AT);
 await p.waitForTimeout(+(process.env.WT||45000));
 const info=await p.evaluate(()=>({ver:HR_VER, world:WORLD.id, opt:SZN.opt, laub3:typeof szLeaf3Mode==='function'?szLeaf3Mode():'-', pos:[Math.round(me.g.position.x),Math.round(me.g.position.z)], dist:Math.round(S.dist)}));
 console.log(JSON.stringify(info));
 const views={fahrer:[-5,2.2,0, 14,0,0], oben:[-1,7,2.5, 5,0,0], seite:[-2,1.6,-6, 8,0,10]};
 for (const [k,v] of Object.entries(views)){ await p.evaluate(v=>{ const q=me.g.position, h=headingAt(S.dist), fx=Math.sin(h), fz=Math.cos(h), rx=Math.cos(h), rz=-Math.sin(h);
     const P=(a,y,c)=>[q.x+fx*a+rx*c, q.y+y, q.z+fz*a+rz*c]; window._camFix=[...P(v[0],v[1],v[2]), ...P(v[3],v[4],v[5])]; me.g.visible=false; }, v);
   await p.waitForTimeout(5000); await p.screenshot({path:process.env.OUT+'_'+k+'.jpg', quality:88}); }
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
