// MITGLIED=1: Sicht eines Mitglieds (alle Admin-Neuerungen aus, nur Standards).
// 0.301.0 Hecken der Villen Sonneninsel (abgeleitet von tue.js): Zahlen, Dreiecke je Stufe an den Hecken, Bilder. Aufruf: OUT=/pfad TAG=neu [JZ=..] [PRE='window.OLD_HECKE=1'] [NUR='thuja_nah|laub'] node thecke.js
// 0.287.0 Baumvarianten Sonneninsel: Zahlen je Art (Instanzen, Dreiecke nah/fern, Bildbaum, Jahreszeiten-Teile), Grafikspeicher, Bilder je Art.
// Aufruf: OUT=/pfad [TAG=neu] [JZ=sommer|fruehling|herbst|winter] [KEYS=oak3,pine2,...] [NAH=1] [PRE='window.OLD_BAUMV=1'] [SHOTS=0] node tbv.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>{ errs.push('PE '+(e.stack||e.message).slice(0,400)); console.log('PE', (e.stack||e.message).slice(0,600)); }); p.on('console',m=>{ const t=m.text(); if (m.type()==='error' && !/404|ERR_TUNNEL/.test(t)){ errs.push(m.type()+' '+t.slice(0,300)); console.log('ERR', t.slice(0,600)); } if (m.type()==='warning') console.log('WARN', t.slice(0,300)); });
 const JZ=process.env.JZ||'sommer';
 await p.addInitScript(([g,jz,ad])=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); localStorage.setItem('hicoreRide.jz',JSON.stringify(jz)); }catch(e){} window.BV_NEU=ad; },[process.env.GFX||'0.7',JZ,process.env.MITGLIED?0:1]); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/bv', tag=process.env.TAG||'neu'; require('fs').mkdirSync(out,{recursive:true});
 const t0=Date.now(); await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000}); const tm=Date.now();
 if (process.env.MITGLIED) console.log('MITGLIED', await p.evaluate(()=>{ WA.admin=false; WA.setup=true; ADMUI.apply(); return JSON.stringify({admin:ADMUI.on(), hk:hkMode(), bv:bvMode(), uee:ueMode(), sp:spMode()}); }));
 if (process.env.ZEIT) await p.evaluate(()=>{ window.__Z={}; ['treeKit','impAtlas','setupTreeLOD','ezGrow','vlaTrees','startPreroll','buildWorld','mergeGeoC'].forEach(n=>{ const f=window[n]; if (typeof f!=='function') return; window[n]=function(){ const t=performance.now(); try{ return f.apply(this,arguments); } finally{ const z=__Z[n]||(__Z[n]=[0,0]); z[0]+=performance.now()-t; z[1]++; } }; }); });
 await p.evaluate((jz)=>{ SZN.sel=jz; selWorld='insel'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.tod='mittag'; try{ ATMO.apply(); }catch(e){} $('bSim').click(); },JZ); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 if (process.env.ZEIT) console.log('ZEIT', await p.evaluate(()=>JSON.stringify(Object.fromEntries(Object.entries(__Z).map(([k,v])=>[k,[Math.round(v[0]),v[1]]]))))+' LDP '+await p.evaluate(()=>localStorage.getItem('hicoreRide.ldp')));
 console.log('Weltstart', ((Date.now()-tm)/1000).toFixed(1),'s, Jahreszeit', JZ, 'opt', await p.evaluate(()=>SZN.opt));

 const tri=()=>p.evaluate(()=>{ const T=g=>(g.index?g.index.count:g.attributes.position.count)/3, R={alle:[0,0,0], hecke:[0,0,0]}; TREE_LOD.types.forEach(t=>[t.nearS||[],t.near,t.far].forEach((S,i)=>S.forEach(m=>{ if (!m.visible||!m.material.visible) return; const n=T(m.geometry)*m.count; R.alle[i]+=n; if (t.st.k.startsWith('hk')) R.hecke[i]+=n; }))); for (const k in R) R[k]=R[k].map(v=>Math.round(v/100)/10); return JSON.stringify(R); });
 console.log('HK', await p.evaluate(()=>JSON.stringify({hk:HK.st, vla:VLA.st, thuja:UEE.thuja, stile:VLA.lots.map(l=>l.st|0), je:TREE_LOD.types.filter(t=>t.st.k.startsWith('hk')).map(t=>[t.st.k,t.st.c,...[t.nearS,t.near,t.far].map(S=>S.map(m=>(m.geometry.index?m.geometry.index.count:m.geometry.attributes.position.count)/3).join('+'))]), mem:renderer.info.memory})));
 await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; });
 await p.waitForTimeout(1500);
 const shot=async(name,v)=>{ await p.evaluate(v=>{ window._camFix=v; window.__F0=FRC; },v); await p.waitForFunction(()=>FRC>=window.__F0+6,null,{timeout:1600000}); await p.screenshot({timeout:300000,path:out+'/'+name+'_'+JZ+'_'+tag+'.jpg',quality:85}); console.log('Bild',name); };
 const V=await p.evaluate(()=>{ const R=[], done={}, g=(l,u,v,h)=>{ const [x,z]=vlaLW(l,u,v); return [x,terrainH(x,z)+h,z]; };
   VLA.lots.forEach((l,i)=>{ const st=l.st|0, art=l.thu?'thuja':st===0?'laub0':st===2?'laub2':null; if (!art || done[art]) return; done[art]=1; const W=l.W/2;
     R.push([art+'_nah',[...g(l,W+2.6,l.D*0.45,1.6),...g(l,W-0.3,l.D*0.62,1.0)]]); R.push([art+'_ecke',[...g(l,-W-5,l.D+6,2.4),...g(l,0,l.D*0.6,1.0)]]); R.push([art+'_strasse',[...g(l,-W-6,-7,1.8),...g(l,0,l.D*0.5,1.2)]]); R.push([art+'_weit',[...g(l,W+70,l.D+50,9),...g(l,0,l.D*0.6,1.0)]]); });
   return R; });
 for (const [n,v] of V.filter(v=>!process.env.NUR || new RegExp(process.env.NUR).test(v[0]))){ await shot(n,v); console.log('TRI Tsd. [bis 80 m, mittel, fern]', n, await tri()); }
 console.log('FEHLER', errs.length?errs.slice(0,8).join('\n'):'none'); await b.close(); })();
