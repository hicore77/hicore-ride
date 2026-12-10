// 0.194.0 Jahreszeiten/Wetter/Wolken in anderen Welten: W=zittau SEL=herbst|winter|fruehling|sommer DAY=Index OUT=bild (2 Bilder: Fahrersicht, Blick zur Seite/hoch). PRE='window.OLD_SZALL=1' = alt
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:800,height:450}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{ if (m.type()==='warning' && /jahreszeit|laub|wolken|winter/.test(m.text())) errs.push('W '+m.text()); });
 const W=process.env.W||'zittau', SEL=process.env.SEL||'herbst';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.evaluate(([SEL,PRE,DAY])=>{ localStorage.setItem('hicoreRide.jz',JSON.stringify(SEL)); if (DAY!=='') window.SZN_DAY=+DAY; if (PRE) eval(PRE); }, [SEL, process.env.PRE||'', process.env.DAY||'']);
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(([W,SEL])=>{ SZN.sel=SEL; selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, [W,SEL]);
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 if (process.env.AT) await p.evaluate(AT=>{ const a=JSON.parse(AT); try{ S.dist=a; placeRider(me,S.dist,TRAFFIC.rLane,false); }catch(e){} }, process.env.AT);
 await p.waitForTimeout(+(process.env.WT||25000));
 const info=await p.evaluate(()=>({ver:HR_VER, world:WORLD.id, szOn:SZN.on, act:SZN.act, opt:SZN.opt, day:SZN.day&&SZN.day.n, wx:ATMO.wx, wk:WK.on, wkm:CLD.wkm, domeR:WK.dome&&WK.dome.geometry.parameters.radius, lm:SZLM.rc?{x:Math.round(SZLM.rc.x),n:SZLM.rn, sum:Math.round(SZLM.f.reduce((a,b)=>a+b,0))}:null, sn:ATMO.snowSt(), far:camera.far, nfo:(()=>{ let n=0,m=0; try{ GT.tiles.forEach(t=>{ m++; if (t.fo) n++; }); }catch(e){} return n+"/"+m; })()}));
 console.log(JSON.stringify(info));
 if (process.env.OUT){ await p.screenshot({path:process.env.OUT+'_a.jpg', quality:85}); 
   if (!process.env.ONE){ await p.evaluate(()=>{ const q=me.g.position, h=headingAt(S.dist); window._camFix=[q.x-Math.sin(h)*6+Math.cos(h)*3, q.y+4, q.z-Math.cos(h)*6-Math.sin(h)*3, q.x+Math.sin(h)*80, q.y+30, q.z+Math.cos(h)*80]; }); await p.waitForTimeout(4000); await p.screenshot({path:process.env.OUT+'_b.jpg', quality:85}); } }
 console.log(errs.slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
