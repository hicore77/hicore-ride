// 0.107.0 Holzzäune Sonneninsel: Zahlen (Felder, Endpfähle, Dreiecke nah/fern, Bauzeit), Speicher, Lücken zwischen Feldern, Bildzeit je Szene, Bilder nah/Straße/weit.
// Aufruf: OUT=/pfad/ordner [TAG=neu] [PRE='window.OLD_HZ=1'] [GFX=0.7] [SHOTS=0] node tzaun.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ const t=m.text(); if (/holzzaun/i.test(t)) console.log('LOG',t.slice(0,300)); if (m.type()==='error' && !/404|ERR_TUNNEL/.test(t)) errs.push(m.type()+' '+t.slice(0,300)); });
 const GFX=process.env.GFX||'0.7'; await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },GFX); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const out=process.env.OUT||'/tmp/zaun', tag=process.env.TAG||'neu'; require('fs').mkdirSync(out,{recursive:true});
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='insel'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.tod='mittag'; try{ ATMO.apply(); }catch(e){} $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 await p.evaluate(()=>{ document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); TRAFFIC.nextT=1e9; $('simW').value=0; });
 const st=await p.evaluate(()=>{ const tri=g=>(g.index?g.index.count:g.attributes.position.count)/3; let n=0, inst=0, t=0; const zl=PROP_LIB.zaun||[];
   worldGroup.traverse(o=>{ if (o.isInstancedMesh && (o.name==='holzzaun' || zl.some(q=>q.geo===o.geometry))){ n++; inst+=o.count; t+=o.count*tri(o.geometry); } });
   /* Lücken: Abstand vom Ende jedes Feldes zum nächsten Pfahl (neu), sollte 0 sein */
   let gap=0; if (HZ.on){ const P=[], E=[], v=new THREE.Vector3(); HZ.v.forEach((g,i)=>g.L.forEach(q=>{ const post=i===HZ.v.length-1; v.set(post?0:-1.525,0,0).applyMatrix4(q.M); P.push([v.x,v.y,v.z]); if (!post){ v.set(1.525,0,0).applyMatrix4(q.M); E.push([v.x,v.y,v.z]); } }));
     E.forEach(e=>{ let m=1e9; P.forEach(q=>{ m=Math.min(m,Math.hypot(q[0]-e[0],q[1]-e[1],q[2]-e[2])); }); gap=Math.max(gap,m); }); }
   return {hz:HZ.st, on:HZ.on, netze:n, instanzen:inst, dreieckeJetzt:Math.round(t), groessteLuecke:+gap.toFixed(3), mem:JSON.stringify(renderer.info.memory||{})}; });
 console.log('STAT', JSON.stringify(st));
 // feste Blickpunkte an der Runde (Zaun bei d≈2096 m, rechte Seite): nah, von der Straße, weit
 const views=await p.evaluate(()=>{ const d=2096, q=posAt(d), hd=headingAt(d), nx=Math.cos(hd), nz=-Math.sin(hd), tx=Math.sin(hd), tz=Math.cos(hd), y=profileH(d,-1,7.5), at=(o,a,h)=>[q.x+nx*o+tx*a, y+h, q.z+nz*o+tz*a];
   let side=-1, best=1e9; if (HZ.on) HZ.v.forEach(g=>g.L.forEach(l=>{ const dd=Math.hypot(l.x-q.x,l.z-q.z); if (dd<best){ best=dd; side=((l.x-q.x)*nx+(l.z-q.z)*nz)>0?1:-1; } })); else side=window.__ZS||-1;
   const A=(o,a,h)=>at(o*side,a,h); return [['nah',...A(4.9,-1.2,1.0),...A(7.4,1.6,0.6)], ['strasse',...A(0.5,-6,1.5),...A(7.5,3,0.7)], ['weit',...A(-3,-45,2.2),...A(7.5,10,0.6)], ['pfahl',...A(6.2,-0.6,1.25),...A(7.5,0.2,1.0)]]; });
 const sf=[]; for (const v of views){ await p.evaluate(v=>{ window._camFix=v.slice(1); window.__F0=FRC; },v); await p.waitForFunction(()=>FRC>=window.__F0+25,null,{timeout:1600000});
   const ms=await p.evaluate(async()=>{ const t=[]; for (let i=0;i<8;i++){ const a=performance.now(), f=FRC; await new Promise(r=>{ const w=()=>FRC>f?r():requestAnimationFrame(w); w(); }); t.push(performance.now()-a); } t.sort((a,b)=>a-b); return t[4]; });
   sf.push([v[0],Math.round(ms)]); if (process.env.SHOTS!=='0') await p.screenshot({timeout:300000,path:out+'/'+v[0]+'_'+tag+'.jpg',quality:88}); }
 console.log('BILDZEIT ms (Median, SwiftShader)', JSON.stringify(sf));
 console.log('FEHLER', errs.length?errs.slice(0,8).join('\n'):'none'); await b.close(); })();
