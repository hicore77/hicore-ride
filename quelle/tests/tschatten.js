// 0.65.0 Schattenkosten: zählt, was der Schattendurchlauf der Sonne zeichnet (Objekte, Dreiecke, je Art) im Vergleich zum Hauptbild.
// Aufruf: W=dolo D=300 IPAD=1 GFX=0.7 [PRE='window.OLD_SHCULL=1'] [SHOT=bild.png] node tschatten.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext(Object.assign({viewport:{width:+(process.env.VW||640),height:+(process.env.VH||360)}}, process.env.IPAD?{userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}:{}));
 await serve(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300)));
 const gfx=process.env.GFX||'0.7'; await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',JSON.stringify(g)); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },gfx);
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; ATMO.wx='sonne'; ATMO.tod='mittag'; try{ ATMO.apply(); }catch(e){} $('bSim').click(); },process.env.W||'dolo'); await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 await p.evaluate(d=>{ $('simW').value=0; S.dist=d; snapCam=true; TRAFFIC.nextT=1e9; },+(process.env.D||300)); await p.waitForTimeout(+(process.env.WAIT||45)*1000);
 const r=await p.evaluate(()=>new Promise(res=>{ const R=renderer, o=R.renderObject, sc=sun.shadow.camera; const acc={sh:{n:0,tri:0,k:{}}, main:{n:0,tri:0,k:{}}}; let cur=null;
   const rr=R.render; R.render=function(s,c){ const prev=cur; cur=(c===sc)?acc.sh:(c===camera?acc.main:null); try{ return rr.apply(this,arguments); } finally{ cur=prev; } };
   const tri=(ob,g)=>{ const dr=g.drawRange, cnt=Math.min(isFinite(dr.count)?dr.count:1e12, g.index?g.index.count:(g.attributes.position?g.attributes.position.count:0)); return cnt/3*(ob.isInstancedMesh?ob.count:1); };
   R.renderObject=function(ob,s,c,g,m){ if (cur){ const t=tri(ob,g); cur.n++; cur.tri+=t; let q=ob, nm=''; while (q && !nm){ nm=q.name; q=q.parent; } const k=(nm||ob.type)+(ob.isInstancedMesh?' [I]':'')+(m.alphaTest>0||m.alphaMap?' α':''); const e=cur.k[k]||(cur.k[k]={n:0,tri:0}); e.n++; e.tri+=t; } return o.apply(this,arguments); };
   let f=0; const tick=()=>{ if (++f<4) return requestAnimationFrame(tick); R.render=rr; R.renderObject=o; const top=a=>Object.entries(a.k).sort((x,y)=>y[1].tri-x[1].tri).slice(0,14).map(([k,v])=>k+': '+v.n+' Obj, '+Math.round(v.tri/1000)+'k');
     res({frames:f, sh:{n:Math.round(acc.sh.n/f), tri:Math.round(acc.sh.tri/f), top:top(acc.sh)}, main:{n:Math.round(acc.main.n/f), tri:Math.round(acc.main.tri/f), top:top(acc.main)}, map:sun.shadow.mapSize.x, on:R.shadowMap.enabled, box:[sc.left,sc.right,sc.near,sc.far]}); }; requestAnimationFrame(tick); }));
 console.log(JSON.stringify(r,null,1)); if (process.env.SHOT) await p.screenshot({path:process.env.SHOT});
 console.log(errs.length?errs.slice(0,10).join('\n'):'Fehler: none'); await b.close(); })();
