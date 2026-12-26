// 0.287.0 Baumvarianten Sonneninsel: Zahlen je Art (Instanzen, Dreiecke nah/fern, Bildbaum, Jahreszeiten-Teile), Grafikspeicher, Bilder je Art.
// Aufruf: OUT=/pfad [TAG=neu] [JZ=sommer|fruehling|herbst|winter] [KEYS=oak3,pine2,...] [NAH=1] [PRE='window.OLD_BAUMV=1'] [SHOTS=0] node tbv.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>{ errs.push('PE '+(e.stack||e.message).slice(0,400)); console.log('PE', (e.stack||e.message).slice(0,600)); }); p.on('console',m=>{ const t=m.text(); if (m.type()==='error' && !/404|ERR_TUNNEL/.test(t)){ errs.push(m.type()+' '+t.slice(0,300)); console.log('ERR', t.slice(0,600)); } if (m.type()==='warning') console.log('WARN', t.slice(0,300)); });
 const JZ=process.env.JZ||'sommer';
 await p.addInitScript(([g,jz])=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); localStorage.setItem('hicoreRide.jz',JSON.stringify(jz)); }catch(e){} window.BV_NEU=1; },[process.env.GFX||'0.7',JZ]); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/bv', tag=process.env.TAG||'neu'; require('fs').mkdirSync(out,{recursive:true});
 const t0=Date.now(); await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000}); const tm=Date.now();
 if (process.env.ZEIT) await p.evaluate(()=>{ window.__Z={}; ['treeKit','impAtlas','setupTreeLOD','ezGrow','vlaTrees','startPreroll','buildWorld','mergeGeoC'].forEach(n=>{ const f=window[n]; if (typeof f!=='function') return; window[n]=function(){ const t=performance.now(); try{ return f.apply(this,arguments); } finally{ const z=__Z[n]||(__Z[n]=[0,0]); z[0]+=performance.now()-t; z[1]++; } }; }); });
 await p.evaluate((jz)=>{ SZN.sel=jz; selWorld='insel'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.tod='mittag'; try{ ATMO.apply(); }catch(e){} $('bSim').click(); },JZ); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 if (process.env.ZEIT) console.log('ZEIT', await p.evaluate(()=>JSON.stringify(Object.fromEntries(Object.entries(__Z).map(([k,v])=>[k,[Math.round(v[0]),v[1]]]))))+' LDP '+await p.evaluate(()=>localStorage.getItem('hicoreRide.ldp')));
 console.log('Weltstart', ((Date.now()-tm)/1000).toFixed(1),'s, Jahreszeit', JZ, 'opt', await p.evaluate(()=>SZN.opt));
 const st=await p.evaluate(()=>{ const tri=g=>(g.index?g.index.count:g.attributes.position.count)/3; const o={bw:[BWU.on,BWU.n,BWU.big], types:[], bv:BV.on, deco:BV.st&&BV.st.deco, heap:performance.memory?Math.round(performance.memory.usedJSHeapSize/1e6):0};
   (TREE_LOD&&TREE_LOD.types||[]).forEach(t=>{ const n=t.near.reduce((a,im)=>a+tri(im.geometry),0), f=t.far.reduce((a,im)=>a+tri(im.geometry),0), dk=t.near.filter(im=>im.material&&im.material.userData&&im.material.userData.szSeas).map(im=>im.material.userData.szSeas+':'+Math.round(tri(im.geometry))+(im.material.visible?'':'(aus)')); o.types.push([t.st.k,t.st.c,Math.round(n),Math.round(f),t.near.length,t.imp?(t.imp.row+'/'+t.imp.H.toFixed(1)):'-',dk.join(' ')]); });
   o.mem=JSON.stringify(renderer.info.memory||{}); o.imp=IMP.info?Object.keys(IMP.info).length:0; return o; });
 console.log('BW', JSON.stringify(st.bw)); console.log('BV', st.bv, 'Teile-Dreiecke gesamt', st.deco, 'Heap', st.heap, 'MB, Bildbaum-Zeilen', st.imp); console.log('TYPES [art, anzahl, nah, fern, teile, bildbaum zeile/H, jahreszeiten-teile]'); st.types.forEach(t=>console.log('  '+JSON.stringify(t))); console.log('MEM', st.mem);
 if (process.env.TRI){ const R=[]; for (const [dx,dz,a] of [[0,0,0],[60,60,0.8],[-100,30,2.2],[150,-80,4],[-60,-140,5.5],[220,40,1.5]]){
     const v=await p.evaluate(([dx,dz,a])=>{ const P=me.g.position, x=P.x+dx, z=P.z+dz, y=terrainH(x,z)+2; return [x,y,z,x+Math.sin(a)*50,y,z+Math.cos(a)*50]; },[dx,dz,a]);
     await p.evaluate(v=>{ window._camFix=v; window.__F0=FRC; },v); await p.waitForFunction(()=>FRC>=window.__F0+5,null,{timeout:600000});
     if (process.env.TRISHOT) await p.screenshot({timeout:300000,path:out+'/blick'+R.length+'_'+tag+'.jpg',quality:85});
     R.push(await p.evaluate(()=>{ const tri=g=>(g.index?g.index.count:g.attributes.position.count)/3; let n=0, f=0, ns=0; (TREE_LOD.types||[]).forEach(t=>{ (t.nearS||[]).forEach(m=>{ if (m.visible&&m.material.visible) ns+=tri(m.geometry)*m.count; }); t.near.forEach(m=>{ if (m.visible&&m.material.visible) n+=tri(m.geometry)*m.count; }); t.far.forEach(m=>{ if (m.visible&&m.material.visible) f+=tri(m.geometry)*m.count; }); }); return [Math.round(ns/1000), Math.round(n/1000), Math.round(f/1000)]; })); }
   console.log('TRI Baum-Dreiecke Tsd. [bis 80 m (nearS), nah, fern] je Blickpunkt', JSON.stringify(R)); }
 if (process.env.SHOTS!=='0'){
   await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; });
   await p.waitForTimeout(1500);
   const keys=(process.env.KEYS||'oak3,beech3,linden3,maple2,birch3,ash2,pine2,spruce2,bushC,bushD,obstApfel,obstKirsche').split(','), nah=!!process.env.NAH;
   const V=await p.evaluate(([keys,nah])=>{ const P=me.g.position, s=sun.position.clone().normalize(), V=[], A=[];
     TREE_LOD.types.forEach(t=>{ for (let i=0;i<t.st.c;i++) A.push(t.pos[i*2],t.pos[i*2+1]); });
     const free=(x,z,r,ox,oz)=>{ for (let i=0;i<A.length;i+=2){ const dx=A[i]-x, dz=A[i+1]-z; if (dx*dx+dz*dz<r*r && (Math.abs(A[i]-ox)>0.01||Math.abs(A[i+1]-oz)>0.01)) return false; } return true; };
     const sa=Math.atan2(-s.x,s.z);
     keys.forEach(k=>{ const ty=TREE_LOD.types.find(t=>t.st.k===k); if (!ty) { V.push([k,null]); return; } const C=[]; for (let i=0;i<ty.st.c;i++){ const x=ty.pos[i*2], z=ty.pos[i*2+1]; C.push([Math.hypot(x-P.x,z-P.z),i]); } C.sort((a,b)=>a[0]-b[0]);
       let got=null; for (const [d0,i] of C.slice(0,600)){ const e=ty.st.mats[i].elements, x=e[12], y=e[13], z=e[14], hs=Math.hypot(e[4],e[5],e[6]), H=(ty.imp?ty.imp.H:10)*hs;
         const D=nah?Math.max(3.5,H*0.75):Math.max(5,H*1.25), r=Math.max(2.2,H*0.3);
         for (let a=0;a<12;a++){ const an=sa+(a%2?1:-1)*Math.ceil(a/2)*0.5236, dx=Math.sin(an), dz=Math.cos(an), cx=x+dx*D, cz=z+dz*D;
           if (free(cx,cz,r,x,z) && free(x+dx*D*0.5,z+dz*D*0.5,r*0.8,x,z) && free(x+dx*D*0.75,z+dz*D*0.75,r*0.8,x,z)){ const cy=nah?y+H*0.6:y+H*0.45; got=[k,cx,nah?y+H*0.55:y+Math.max(1.6,H*0.35),cz,x,cy,z,Math.round(d0)]; break; } }
         if (got) break; }
       V.push(got||[k,null]); }); return V; },[keys,nah]);
   for (const v of V){ if (!v[1]){ console.log('keine Instanz', v[0]); continue; } await p.evaluate(v=>{ window._camFix=v.slice(1,7); window.__F0=FRC; },v); await p.waitForFunction(()=>FRC>=window.__F0+6,null,{timeout:1600000}); await p.screenshot({timeout:300000,path:out+'/'+v[0]+'_'+JZ+(nah?'_nah':'')+'_'+tag+'.jpg',quality:85}); console.log('Bild', v[0], 'Abstand zum Start', v[7]); }
 }
 console.log('FEHLER', errs.length?errs.slice(0,8).join('\n'):'none'); await b.close(); })();
