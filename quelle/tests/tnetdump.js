// Netz-Export (Straßen r + Nebenstraßen s) für Einbahn-Abgleich mit OSM: OUT=netz.json node tnetdump.js
const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.Q||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const r=await p.evaluate(()=>{ window.requestAnimationFrame=()=>0; const D=GN.rg, out={nodes:D.nodes.map(n=>[Math.round(n.x*10)/10,Math.round(n.z*10)/10]), edges:[]};
   D.edges.forEach(E=>{ if (E.kind==='w') return; const P=[]; let last=null; E.P.forEach((q,i)=>{ if (i===0||i===E.P.length-1||!last||Math.hypot(q.x-last.x,q.z-last.z)>8){ P.push([Math.round(q.x*10)/10,Math.round(q.z*10)/10]); last=q; } });
     out.edges.push({k:E.k,a:E.a,b:E.b,kind:E.kind,c:E.c,w:E.w,ow:E.ow||0,ln:E.lanes||0,st:E.street||'',nm:E.nm||'',dup:E.dup,id:E.id,sf:E.sf,len:Math.round(E.len),P}); });
   out.loop=D.loop; out.start=[posAt(S.dist).x,posAt(S.dist).z,S.dist,S.dir]; return out; });
 fs.writeFileSync(process.env.OUT||'netz.json', JSON.stringify(r)); console.log('edges',r.edges.length,'nodes',r.nodes.length); await b.close(); })();
