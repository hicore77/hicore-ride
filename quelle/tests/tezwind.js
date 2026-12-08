// 0.110.0 Bäume im Wind (Sonneninsel): zwei Bilder im Abstand (Bewegung sichtbar?), Bildzeit im Software-Renderer alt gegen neu.
// Aufruf: OUT=/ordner TAG=neu [PRE='window.OLD_EZWIND=1'] [K=2] node tezwind.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ const t=m.text(); if (m.type()==='error' && !/404|ERR_TUNNEL/.test(t)) errs.push(t.slice(0,300)); });
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 if (process.env.STEP) await p.addInitScript(s=>{ window.__ST=s; },+process.env.STEP);
 if (process.env.K) await p.addInitScript(k=>{ window.EZW_K=k; },+process.env.K);
 const out=process.env.OUT||'/tmp/ezw', tag=process.env.TAG||'neu'; require('fs').mkdirSync(out,{recursive:true});
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='insel'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.tod='mittag'; try{ ATMO.apply(); }catch(e){} $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; }); await p.waitForTimeout(3000);
 /* Kamera in der Nähe des Fahrers lassen: die 3D-Stufe der Bäume richtet sich nach der echten Kamera, weit weg stünden nur (starre) Bildbäume */
 const v=await p.evaluate(()=>{ const P=me.g.position, c=[]; TREE_LOD.types.forEach(ty=>{ if (/spruce|pine|palm/.test(ty.st.k)) return; for (let i=0;i<ty.st.c;i++){ const x=ty.pos[i*2], z=ty.pos[i*2+1], d=Math.hypot(x-P.x,z-P.z); if (d>8&&d<40) c.push([d,x,ty.st.mats[i].elements[13],z,ty.st.k]); } }); c.sort((a,b)=>a[0]-b[0]); const t=c.find(q=>!/bush/.test(q[4]))||c[0]; const [,x,y,z]=t, dx=P.x-x, dz=P.z-z, l=Math.hypot(dx,dz)||1; return [x+dx/l*13, y+3, z+dz/l*13, x, y+5.5, z]; });
 await p.evaluate(v=>{ window._camFix=v; },v); await p.waitForTimeout(4000);
 const tm=await p.evaluate(async()=>{ const f0=FRC, t0=performance.now(); await new Promise(r=>{ const q=()=>{ if (FRC>=f0+30) r(); else setTimeout(q,20); }; q(); }); return (performance.now()-t0)/30; });
 console.log('BILDZEIT ms', tm.toFixed(1), 'k', await p.evaluate(()=>WIND.k.value.toFixed(2)));
 for (let i=0;i<+(process.env.FR||3);i++){ await p.screenshot({path:out+'/wind_'+tag+'_'+i+'.jpg',quality:88}); await p.evaluate(()=>{ const st=+(window.__ST||1.3); WIND.t.value+=st; WIND.tr.value+=st; window.__F0=FRC; }); await p.waitForFunction(()=>FRC>=window.__F0+3,null,{timeout:600000}); }   /* Software-Renderer: Zeit je Bild ist gekappt, daher Windzeit von Hand weiterstellen */
 console.log('FEHLER', errs.length?errs.slice(0,6).join('\n'):'none'); await b.close(); })();
