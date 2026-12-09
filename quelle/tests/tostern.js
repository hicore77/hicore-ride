// Ostereier-Suche: Nahbilder je Baum-/Strauchart (Obstbäume mit Früchten, Sträucher) in einer Welt.
// Aufruf: W=zittau OUT=ordner TAG=vorher [PRE=...] [TYPES=apple,pear] node tostern.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ const t=m.text(); if (m.type()==='error' && !/404|ERR_TUNNEL/.test(t)) errs.push(t.slice(0,300)); });
 await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },process.env.GFX||'0.7'); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/ostern', tag=process.env.TAG||'x'; require('fs').mkdirSync(out,{recursive:true});
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate((w)=>{ selWorld=w; $('bots').value='0'; ATMO.wx='sonne'; ATMO.tod='mittag'; try{ ATMO.apply(); }catch(e){} $('bSim').click(); },process.env.W||'zittau'); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; });
 await p.waitForTimeout(2500);
 const info=await p.evaluate((TY)=>{ const P=me.g.position, s=sun.position.clone().normalize(); const o={types:[],V:[]};
   (TREE_LOD.types||[]).forEach(ty=>{ let best=null; for (let i=0;i<ty.st.c;i++){ const x=ty.pos[i*2], z=ty.pos[i*2+1], d=Math.hypot(x-P.x,z-P.z); if (d>6 && (!best||d<best[0])) best=[d,x,ty.st.mats[i].elements[13],z,ty.st.mats[i].elements[5]]; }
     o.types.push([ty.st.k,ty.st.c,best?Math.round(best[0]):null]);
     if (best && (!TY || TY.includes(ty.st.k))){ const [,x,y,z,sc]=best; const r=Math.max(2.2,sc*3.2); o.V.push([ty.st.k, x+s.z*r, y+sc*2.2+0.8, z-s.x*r, x, y+sc*1.6, z]); } });
   return o; }, process.env.TYPES?process.env.TYPES.split(','):null);
 console.log('VLA', JSON.stringify(await p.evaluate(()=>window.VLA&&VLA.st))); console.log('ARTEN [art, anzahl, nächste m]'); info.types.forEach(t=>console.log('  '+JSON.stringify(t)));
 for (const v of info.V){ await p.evaluate(v=>{ if (!window.__lodW){ window.__lodW=1; const o=updateTreeLOD; updateTreeLOD=function(cp,f){ return o(window.__lodC||cp,f); }; } window.__lodC={x:v[4],z:v[6]}; try{ updateTreeLOD(window.__lodC,true); }catch(e){} window._camFix=v.slice(1); window.__F0=FRC; },v); await p.waitForFunction(()=>FRC>=window.__F0+6,null,{timeout:1600000}); await p.screenshot({timeout:300000,path:out+'/'+(process.env.W||'zittau')+'_'+v[0]+'_'+tag+'.jpg',quality:85}); }
 console.log('FEHLER', errs.length?errs.slice(0,8).join('\n'):'none'); await b.close(); })();
