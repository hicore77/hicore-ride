// 0.96.0 Laubbäume Sonneninsel (EZ-Tree-Verfahren): Zahlen je Baumart (Dreiecke nah/fern, Instanzen), Bauzeit, Grafikspeicher, Bilder.
// Aufruf: OUT=/pfad/ordner [TAG=neu] [PRE='window.OLD_EZT=1'] [GFX=0.7] [SHOTS=1] node tez.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ const t=m.text(); if (/^EZT/.test(t)) console.log(t); if (m.type()==='error' && !/404|ERR_TUNNEL/.test(t)) errs.push(m.type()+' '+t.slice(0,300)); });
 const GFX=process.env.GFX||'0.7'; await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },GFX); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/ez', tag=process.env.TAG||'neu'; require('fs').mkdirSync(out,{recursive:true});
 const t0=Date.now();
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 const tm=Date.now();
 await p.evaluate((w)=>{ selWorld=w; $('bots').value='0'; ATMO.wx='sonne'; ATMO.tod='mittag'; try{ ATMO.apply(); }catch(e){} $('bSim').click(); },process.env.WORLD||'insel'); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 console.log('Ladezeit Menü', ((tm-t0)/1000).toFixed(1),'s, Weltstart', ((Date.now()-tm)/1000).toFixed(1),'s');
 const st=await p.evaluate(()=>{ const o={types:[], ez:window.EZT?EZT.stat:null}; let tn=0, tf=0;
   const tri=g=>{ return (g.index?g.index.count:g.attributes.position.count)/3; };
   (TREE_LOD&&TREE_LOD.types||[]).forEach(t=>{ const n=t.near.reduce((a,im)=>a+tri(im.geometry),0), f=t.far.reduce((a,im)=>a+tri(im.geometry),0); o.types.push([t.st.k,t.st.c,Math.round(n),Math.round(f),t.near.length,!!t.imp]); });
   const ri=renderer.info; o.mem=JSON.stringify(ri.memory||{}); o.ldp=window.LDP?JSON.stringify(LDP).slice(0,600):''; return o; });
 console.log('TYPES [art, anzahl, dreiecke nah, dreiecke fern, teile, bildbaum]'); st.types.forEach(t=>console.log('  '+JSON.stringify(t))); console.log('EZ', JSON.stringify(st.ez)); console.log('MEM', st.mem);
 if (process.env.SHOTS!=='0'){
   await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; });
   await p.waitForTimeout(2000);
   // Laubbäume nahe der Strecke suchen
   const views=await p.evaluate(()=>{ const P=me.g.position, V=[]; const cand=[];
     TREE_LOD.types.forEach(ty=>{ if (/bush|spruce|pine|palm/.test(ty.st.k)) return; for (let i=0;i<ty.st.c;i++){ const x=ty.pos[i*2], z=ty.pos[i*2+1], d=Math.hypot(x-P.x,z-P.z); if (d>15 && d<400) cand.push([d,x,ty.st.mats[i].elements[13],z,ty.st.k]); } });
     cand.sort((a,b)=>a[0]-b[0]); const s=sun.position.clone().normalize();
     const c=cand[0]; if (c){ const [,x,y,z]=c; V.push(['nah', x+s.z*18, y+3, z-s.x*18, x, y+6, z]); V.push(['gegenlicht', x-s.x*16, y+2.5, z-s.z*16, x, y+7, z]); }
     const c2=cand[Math.min(cand.length-1,8)]; if (c2){ const [,x,y,z]=c2; V.push(['mittel', x+s.x*45, y+6, z+s.z*45, x, y+5, z]); }
     const bc=[]; TREE_LOD.types.forEach(ty=>{ if (!/bush/.test(ty.st.k)) return; for (let i=0;i<ty.st.c;i++){ const x=ty.pos[i*2], z=ty.pos[i*2+1], d=Math.hypot(x-P.x,z-P.z); if (d>8 && d<300) bc.push([d,x,ty.st.mats[i].elements[13],z,ty.st.k]); } }); bc.sort((a,b)=>a[0]-b[0]);
     ['bushA','bushB'].forEach(k=>{ const c=bc.find(q=>q[4]===k); if (c){ const [,x,y,z]=c; V.push(['strauch_'+k, x+s.z*6, y+1.6, z-s.x*6, x, y+0.8, z]); V.push(['straeucher_'+k, x+s.z*16, y+3, z-s.x*16, x, y+0.6, z]); } });
     V.push(['strecke', P.x, P.y+2.2, P.z, P.x+Math.cos(me.g.rotation.y)*40, P.y+2, P.z-Math.sin(me.g.rotation.y)*40]);
     V.push(['ueberblick', P.x-60, P.y+30, P.z-60, P.x+60, P.y, P.z+60]);
     return {V, n:cand.length, first:cand.slice(0,3)}; });
   console.log('Laubbaeume <400 m', views.n, JSON.stringify(views.first));
   for (const v of views.V){ await p.evaluate(v=>{ window._camFix=v.slice(1); window.__F0=FRC; },v); await p.waitForFunction(()=>FRC>=window.__F0+6,null,{timeout:1600000}); await p.screenshot({timeout:300000,path:out+'/'+v[0]+'_'+tag+'.jpg',quality:85}); { const tt=await p.evaluate(()=>{ const tri=g=>(g.index?g.index.count:g.attributes.position.count)/3; let all=0, inst=0; scene.traverseVisible(o=>{ if (!o.isMesh||!o.geometry) return; const c=o.isInstancedMesh?o.count:1; const t=c*tri(o.geometry); all+=t; if (o.isInstancedMesh) inst+=t; }); return [Math.round(all),Math.round(inst)]; }); console.log('SZENE', v[0], 'alle', tt[0], 'instanziert', tt[1]); } const ri=await p.evaluate(()=>{ const tri=g=>(g.index?g.index.count:g.attributes.position.count)/3; let n3=0, nS=0, nF=0, i3=0; TREE_LOD.types.forEach(t=>{ t.near.forEach(im=>{ if (im.visible){ n3+=im.count*tri(im.geometry); } }); if (t.nearS) t.nearS.forEach(im=>{ if (im.visible) nS+=im.count*tri(im.geometry); }); t.far.forEach(im=>{ if (im.visible) nF+=im.count*tri(im.geometry); }); i3+=(t.near[0]?t.near[0].count:0)+(t.nearS&&t.nearS[0]?t.nearS[0].count:0); }); return {baeume3D:i3, dreieckeNah:Math.round(n3), dreieckeNahMitSchatten:Math.round(nS), dreieckeFern:Math.round(nF), bildbaeume:TREE_LOD.I?TREE_LOD.I.n:0}; }); console.log('Bild', v[0], 'Dreiecke/Aufrufe', JSON.stringify(ri)); }
 }
 console.log('FEHLER', errs.length?errs.slice(0,8).join('\n'):'none'); await b.close(); })();
