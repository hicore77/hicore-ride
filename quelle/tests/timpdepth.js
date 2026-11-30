// 0.38.0: Bildatlas der Bäume ohne dauerhaften Tiefenpuffer. Vergleicht den zeilenweise gezeichneten Atlas (neu) mit dem alten Ganzbild (OLD_IMPDEPTH)
// in derselben Seite: beide auslesen, Pixel vergleichen; dazu Tiefenpuffer am Atlas ja/nein. Aufruf: node timpdepth.js  (W=insel, WGPU=1 für SwiftShader-WebGPU)
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const wg=!!process.env.WGPU; const b=await chromium.launch(wg?{channel:'chromium', args:['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--enable-features=Vulkan']}:{args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await serve(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+(e.message||'').slice(0,200)));
 p.on('console',m=>{ const t=m.text(); if (/impRows|impostor/.test(t)) errs.push('C '+t.slice(0,200)); });
 await p.goto('http://127.0.0.1:8765/index.html?'+(wg?'':'gl=1')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 if (process.env.START!=='0'){ await p.evaluate((w)=>{ selWorld=w; $('bots').value='0'; $('bSim').click(); }, process.env.W||'insel'); await p.waitForFunction(()=>S.running,null,{timeout:1500000}); }
 else { await p.waitForFunction(()=>GPU_READY===true && typeof impAtlas==='function',null,{timeout:300000}); await p.evaluate(()=>{ if (!IMP.info) impAtlas(null); }); }   /* START=0: ohne Fahrt, nur Atlas (schnell, z. B. für WGPU=1) */
 const r=await p.evaluate(async()=>{ const rd=async rt=>await renderer.readRenderTargetPixelsAsync(rt,0,0,rt.width,rt.height);
   const be=renderer.backend.isWebGPUBackend?'WebGPU':'WebGL'; const keep={rt:IMP.rt,tex:IMP.tex,info:IMP.info};
   const bake=async old=>{ IMP.rt=null; IMP.info=null; window.OLD_IMPDEPTH=old?1:0; impAtlas(IMP.def||null); const o=IMP.rt, dep=!!o.depthBuffer, X=await rd(o); try{ o.dispose(); }catch(e){} return {X,dep,W:o.width,H:o.height}; };
   /* zweimal alt, einmal neu: Unterschied alt/alt = Zufall in den Blatt-Texturen, alt/neu muss gleich klein sein */
   const O1=await bake(1), O2=await bake(1), Nn=await bake(0); const N=IMP.N, S=IMP.S, W=O1.W;
   const rowDiff=(A,B)=>{ const r=[]; for (let k=0;k<N;k++){ let d=0; for (let i=k*S*W*4;i<(k+1)*S*W*4;i++) if (A[i]!==B[i]) d++; r.push(d); } return r; };
   const rows=(X)=>{ const r=[]; for (let k=0;k<N;k++){ let s=0; for (let y=k*S;y<(k+1)*S;y++) for (let x=0;x<W;x+=7) s+=X[(y*W+x)*4+3]; r.push(s); } return r.join(','); };
   IMP.rt=keep.rt; IMP.tex=keep.tex; IMP.info=keep.info; window.OLD_IMPDEPTH=0;
   return {be, size:[W,O1.H], tiefeAlt:O1.dep, tiefeNeu:Nn.dep, diffAltAlt:rowDiff(O1.X,O2.X).join(','), diffAltNeu:rowDiff(O2.X,Nn.X).join(','), alphaAlt:rows(O2.X), alphaNeu:rows(Nn.X)}; });
 console.log(JSON.stringify(r,null,1)); console.log(errs.slice(0,8).join('\n')||'keine Seitenfehler'); await b.close(); })();
