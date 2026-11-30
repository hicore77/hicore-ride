// 0.36.1: prüft, ob unterwegs eingehängte neue Materialien vorab (asynchron) kompiliert werden und beim Zeichnen keine synchrone Pipeline mehr entsteht.
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:320,height:180}}); await serve(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400)));
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; $('bSim').click(); },process.env.W||'dolo'); await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 const r=await p.evaluate(async()=>{ const B=renderer.backend, o=B.createRenderPipeline.bind(B), log=[]; B.createRenderPipeline=function(ro){ const rt=ro.context&&ro.context.renderTarget; log.push((ro.object.name||ro.object.type)+(arguments[1]?' async':' SYNC')+' rt='+(rt?(rt.texture&&rt.texture.name||'rt')+(rt.depthTexture&&!rt.textures?'':'')+':'+rt.width+'x'+rt.height+':s'+rt.samples:'canvas')+' mat='+ro.material.type+' F'+FRC); return o.apply(this,arguments); };
   const m=new THREE.MeshLambertMaterial({color:0x884422}); m.name='testmat'; const g=new THREE.BoxGeometry(2,2,2); const me=new THREE.Mesh(g,m); me.name='testbox'; me.castShadow=true; me.receiveShadow=true;
   const cp=camera.position; me.position.set(cp.x+Math.sin(camHd)*30, cp.y, cp.z+Math.cos(camHd)*30); worldGroup.add(me);
   const res={LWon:LW.on, q:LW.q.length};
   if (window.__DIRECT){ LW.q=[]; const G=new THREE.Group(); warmProxy(me,G,WARMK); G.updateMatrixWorld(true); res.gch=G.children.length; res.pt=!!POST.passTarget(); const pr=gpuCompile(G,scene); res.sync=log.slice(); try{ await pr; }catch(e){ res.err=String(e); } res.after=log.slice(); } await new Promise(r=>setTimeout(r,8000)); res.log=log.slice(); res.lw=LW.n; res.busy=LW.busy; return res; });
 console.log(JSON.stringify(r)); console.log(errs.join('\n')||'Fehler: none'); await b.close(); })();
