// 0.231.0 Figuren als GLB+Meshopt: Fingerabdruck jeder Figur (Eckpunkte unabhängig von der Reihenfolge, Skelett-Bindematrizen) neu gegen alt (OLD_FIGGLB=1, Base64-Skript).
const {chromium}=require('playwright');
const run=async(b,old)=>{ const ctx=await b.newContext({viewport:{width:320,height:200}}); await require('./serve')(ctx); const p=await ctx.newPage(); const err=[]; p.on('pageerror',e=>err.push(e.message));
  const req=[]; p.on('request',r=>{ if (/figuren\//.test(r.url())) req.push(r.url().split('/').pop()); });
  if (old) await p.addInitScript(()=>{ window.OLD_FIGGLB=1; });
  await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
  const r=await p.evaluate(async()=>{ const names=Object.keys(window.FIG_H||{}), out={};
    for (const n of names){ out[n]=await new Promise(res=>{ const t=setTimeout(()=>res('zeit'),60000); WALK.make(W=>{ clearTimeout(t);  let h=0, nv=0, nb=0; const v=new THREE.Vector3();
        W.G.traverse(o=>{ if (o.isMesh){ const g=o.geometry, K=Object.keys(g.attributes).sort(); nv+=g.index?g.index.count:0; let sv=0; for (let v=0; v<g.attributes.position.count; v++){ let hv=0; for (const k of K){ const a=g.attributes[k]; for (let c=0;c<a.itemSize;c++) hv=(hv*31+Math.round(a.getComponent(v,c)*1e4))|0; } sv=(sv+hv)|0; } h=(h*31+sv)|0; nv+=g.attributes.position.count; } if (o.isSkinnedMesh){ for (const m of o.skeleton.boneInverses){ nb++; for (const e of m.elements) h=(h*31+Math.round(e*1e4))|0; } } });
        res([nv,nb,h]); }, {fig:n}); }); }
    return out; });
  await ctx.close(); return {r, req:[...new Set(req)].length, glb:req.filter(x=>/\.glb/.test(x)).length, err}; };
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
  const N=await run(b,false), A=await run(b,true); let diff=0; for (const k in A.r) if (JSON.stringify(A.r[k])!==JSON.stringify(N.r[k])){ diff++; console.log('UNGLEICH',k,A.r[k],N.r[k]); }
  console.log('Figuren', Object.keys(A.r).length, 'ungleich', diff, '· neu Dateien', N.req, 'davon glb', N.glb, '· alt glb', A.glb, '· Fehler', N.err.concat(A.err).slice(0,3).join(' | ')||'keine');
  await b.close(); process.exit(diff?1:0); })();
