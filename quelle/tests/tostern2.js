// 0.172.2 Blumenbüsche (busch_blumen): Anzahl in der Szene je Welt + Bilder an denselben Stellen. Vorher: PRE='window.OLD_OSTER=1' (schreibt VIEWS-Datei), nachher liest sie.
// W=insel TAG=vorher PRE='window.OLD_OSTER=1' node tostern2.js; W=insel TAG=nachher node tostern2.js
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400)));
 await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },process.env.GFX||'0.5'); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/ostern', tag=process.env.TAG||'x', W=process.env.W||'insel', vf=out+'/views_'+W+'.json';
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate((w)=>{ selWorld=w; $('bots').value='0'; ATMO.wx='sonne'; ATMO.tod='mittag'; try{ ATMO.apply(); }catch(e){} $('bSim').click(); },W); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; me.g.visible=false; });
 await p.waitForTimeout(3000);
 const r=await p.evaluate(()=>{ const L=PROP_LIB.busch_blumen, geos=new Set((L||[]).map(q=>q.geo)); let n=0; const pos=[]; const M=new THREE.Matrix4(), v=new THREE.Vector3(); const P=me.g.position;
   scene.traverse(o=>{ if (o.isInstancedMesh && geos.has(o.geometry)){ n+=o.count; if (o.geometry===L[0].geo) for (let i=0;i<o.count;i++){ o.getMatrixAt(i,M); v.setFromMatrixPosition(M); o.localToWorld(v); pos.push([Math.hypot(v.x-P.x,v.z-P.z),v.x,v.y,v.z]); } } });
   pos.sort((a,b)=>a[0]-b[0]); return {geladen:!!L, instanzen:n, naechste:pos.slice(0,6), villen:window.VLA&&VLA.st?VLA.st.blumen:null}; });
 console.log(W, tag, 'busch_blumen geladen', r.geladen, 'Instanzen', r.instanzen, 'Villen-Blumen', r.villen);
 let V; if (fs.existsSync(vf) && tag!=='vorher') V=JSON.parse(fs.readFileSync(vf)); else { V=r.naechste.filter((q,i)=>i===0||i===3).map((q,i)=>{ const [,x,y,z]=q; return ['busch'+i, x+4.5, y+2.2, z+4.5, x, y+0.5, z]; }); fs.writeFileSync(vf,JSON.stringify(V)); }
 for (const v of V){ await p.evaluate(v=>{ window._camFix=v.slice(1); window.__F0=FRC; },v); await p.waitForFunction(()=>FRC>=window.__F0+8,null,{timeout:1600000}); await p.screenshot({timeout:300000,path:out+'/'+W+'_'+v[0]+'_'+tag+'.jpg',quality:85}); }
 console.log('FEHLER', errs.length?errs.slice(0,8).join('\n'):'none'); await b.close(); })();
