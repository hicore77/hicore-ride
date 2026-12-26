// 0.289.0 uralte Eiche + Thuja-Hecke Sonneninsel (abgeleitet von tbv.js). Aufruf: OUT=/pfad TAG=neu [JZ=..] [PRE=..] node tue.js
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

 const st=await p.evaluate(()=>{ const tri=g=>(g.index?g.index.count:g.attributes.position.count)/3; const t=(TREE_LOD.types||[]).find(t=>t.st.k==='uralteiche');
   return {uee:UEE.st, thuja:UEE.thuja, eiche:t?[t.st.c, t.near.map(im=>Math.round(tri(im.geometry))).join('+'), t.far.map(im=>Math.round(tri(im.geometry))).join('+'), t.imp?'bild':'-']:null, stat:JSON.stringify(Object.entries(EZT.stat||{}).filter(([k])=>/oak_large/.test(k))), mem:JSON.stringify(renderer.info.memory||{}), heap:performance.memory?Math.round(performance.memory.usedJSHeapSize/1e6):0}; });
 console.log('UEE', JSON.stringify(st));
 await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; });
 await p.waitForTimeout(1500);
 const shot=async(name,v)=>{ await p.evaluate(v=>{ window._camFix=v; window.__F0=FRC; },v); await p.waitForFunction(()=>FRC>=window.__F0+6,null,{timeout:1600000}); await p.screenshot({timeout:300000,path:out+'/'+name+'_'+JZ+'_'+tag+'.jpg',quality:85}); console.log('Bild',name); };
 const V=await p.evaluate(()=>{ const R=[]; if (UEE.on){ const x=UEE.x, z=UEE.z, h=terrainH(x,z), pp=new THREE.Vector3();
     for (const [dd,nm] of [[-140,'eiche_fern'],[-70,'eiche_anfahrt'],[-25,'eiche_nah']]){ posAt((UEE.d+dd+L)%L,pp); R.push([nm,[pp.x,pp.y+1.7,pp.z,x,h+8,z]]); }
     const dx=x-pp.x, dz=z-pp.z, dl=Math.hypot(dx,dz); R.push(['eiche_stamm',[x-dx/dl*13,h+2,z-dz/dl*13,x,h+4,z]]); R.push(['eiche_seite',[x+dz/dl*45,h+3,z-dx/dl*45,x,h+9,z]]); }
   (UEE.thuja||[]).forEach(i=>{ const l=VLA.lots[i]; if (!l) return; const [ax,az]=vlaLW(l,-l.W/2-6,-6), [bx,bz]=vlaLW(l,0,l.D*0.6), [cx,cz]=vlaLW(l,l.W/2+5,l.D+7), [ex,ez]=vlaLW(l,0,l.D/2);
     R.push(['thuja'+i+'_ecke',[ax,terrainH(ax,az)+1.8,az,bx,terrainH(bx,bz)+1.5,bz]]); R.push(['thuja'+i+'_hinten',[cx,terrainH(cx,cz)+2.2,cz,ex,terrainH(ex,ez)+1.2,ez]]); });
   return R; });
 for (const [n,v] of V) await shot(n,v);
 console.log('FEHLER', errs.length?errs.slice(0,8).join('\n'):'none'); await b.close(); })();
