// 0.34.2 Steiles Seeufer: steilste Uferwege suchen, schwebende Instanzen (Gras, Blumen, Deko) über dem sichtbaren Gelände zählen, Bilder. OUT Ordner, V0 [x,z] optional
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1000,height:600}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ if (m.type()==='error' && !/404/.test(m.text())) errs.push(m.text().slice(0,300)); });
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ START_PICK={x:3190,z:-4140,n:'See'}; selWorld='zittau'; $('bots').value='0'; BIKE='gravel'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='mittag'; ATMO.apply(); $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 const out=process.env.OUT; require('fs').mkdirSync(out,{recursive:true});
 await p.evaluate(()=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'}); });
 const st=await p.evaluate(()=>{ const r=[]; ZW.ws.forEach(l=>{ for (let i=0;i<l.length;i+=5){ const ax=l[i],az=l[i+1],bx=l[i+2],bz=l[i+3]; const dx=bx-ax,dz=bz-az,L=Math.hypot(dx,dz)||1, nx=-dz/L, nz=dx/L, mx=(ax+bx)/2, mz=(az+bz)/2; const y0=terrMeshY(mx,mz); let s=0; for (const d of [4,7]){ s=Math.max(s,Math.abs(terrMeshY(mx+nx*d,mz+nz*d)-y0)/d, Math.abs(terrMeshY(mx-nx*d,mz-nz*d)-y0)/d); } if (Math.hypot(mx-2786,mz+4300)<900) r.push([+s.toFixed(2),Math.round(mx),Math.round(mz)]); } }); r.sort((a,b)=>b[0]-a[0]); return {n:r.length, steil:r.filter(q=>q[0]>0.5).length, top:r.slice(0,12)}; });
 console.log('STEIL', JSON.stringify(st));
 const hs=await p.evaluate(()=>{ const a=[]; let ex=[]; for (let x=2786-800;x<=2786+800;x+=4) for (let z=-4300-800;z<=-4300+800;z+=4){ const g=zwSD(x,z); if (!g || Math.abs(g.s)>20) continue; const d=1.5, T=window.HM==="m"?terrainMeshH:terrMeshY, gx=(T(x+d,z)-T(x-d,z))/(2*d), gz=(T(x,z+d)-T(x,z-d))/(2*d), sl=Math.atan(Math.hypot(gx,gz))*57.3; a.push(sl); if (sl>45 && ex.length<6) ex.push([x,z,Math.round(sl)]); } a.sort((p,q)=>p-q); const pc=f=>+a[Math.floor(a.length*f)].toFixed(1); return {n:a.length, p50:pc(0.5), p90:pc(0.9), p99:pc(0.99), max:+a[a.length-1].toFixed(1), ueber40:a.filter(v=>v>40).length, ueber50:a.filter(v=>v>50).length, ex}; });
 console.log('UFERNEIGUNG Grad (±20 m ums Ufer)', JSON.stringify(hs));
 const wt=await p.evaluate(()=>{ const W=waysData()||[]; let n=0, wet=0; for (const w of W){ if (w.fl&24) continue; for (let j=0;j<w.P.length;j+=2){ const x=w.P[j], z=w.P[j+1], q=zwAt(x,z); if (!q || q.wf<0.02) continue; n++; if (terrMeshY(x,z)+0.08<q.L+0.02) wet++; } } return {wegpunkteAmWasser:n, unterWasser:wet}; });
 console.log('WEGE', JSON.stringify(wt));
 if (process.env.NOSHOT){ console.log('Fehler: none'); await b.close(); return; }
 const V=process.env.V0?JSON.parse(process.env.V0):[st.top[0][1],st.top[0][2]];
 await p.evaluate(([x,z])=>{ zgApplyStart({x,z}); },V);
 try{ await p.evaluate(([x,z])=>kcWait([{x,z}],500,240000),V); }catch(e){ console.log('kcWait', String(e).slice(0,100)); }
 await p.waitForTimeout(8000);
 await p.evaluate(([x,z])=>{ me.g.position.set(x,terrMeshY(x,z),z); },V); await p.waitForTimeout(6000); const fl=await p.evaluate(([x,z])=>{ const o={}; const m=new THREE.Matrix4(), v=new THREE.Vector3(), ex=[]; scene.traverse(ob=>{ if (!ob.isInstancedMesh) return; const nm=(ob.name||'?')+'/'+(ob.parent&&ob.parent.name||''); for (let i=0;i<ob.count;i++){ ob.getMatrixAt(i,m); v.setFromMatrixPosition(m).applyMatrix4(ob.matrixWorld); if (Math.hypot(v.x-x,v.z-z)>150) continue; const d=v.y-terrMeshY(v.x,v.z); const k=o[nm]||(o[nm]={n:0,hoch:0,tief:0,max:0}); k.n++; if (d>0.5){ k.hoch++; if (d>k.max) k.max=+d.toFixed(1); if (ex.length<15) ex.push([nm,Math.round(v.x),Math.round(v.z),+d.toFixed(1)]); } if (d<-0.6) k.tief++; } }); return {o,ex}; },V);
 console.log('INST', JSON.stringify(fl));
 const shots=JSON.parse(process.env.SH||'[[0,8,3],[90,8,3],[180,8,3],[270,8,3]]');
 for (const [a,D,H] of shots){ await p.evaluate(([x,z,a,D,H])=>{ const r=a*Math.PI/180, cx=x+Math.sin(r)*D, cz=z+Math.cos(r)*D; window._camFix=[cx,terrMeshY(cx,cz)+H,cz,x,terrMeshY(x,z)+0.5,z]; window.__F0=FRC; },[V[0],V[1],a,D,H]);
  await p.waitForFunction(()=>FRC>=window.__F0+4,null,{timeout:600000}); await p.screenshot({timeout:180000,path:out+'/h_'+a+'.jpg',quality:80}); console.log('bild',a); }
 console.log(errs.length?errs.slice(0,20).join('\n'):'Fehler: none'); await b.close(); })();
