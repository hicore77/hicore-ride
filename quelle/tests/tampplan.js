// 0.45.0: Lageplan der Ampelanlagen als JSON (Masten, Köpfe, Haltelinien, Lampen, Straßen) für eine Draufsicht in Python
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message));
 await p.addInitScript(()=>{ window.AMP_DBG=1; });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; });
 const r=await p.evaluate(()=>{ const D=gnData(); const roads=D.edges.filter(E=>E.P.some(q=>q.x>3100&&q.x<5300&&q.z>-6100&&q.z<-4000)).map(E=>({w:E.w||6, ow:E.ow||0, n:gStreet(E), P:E.P.map(q=>[+q.x.toFixed(1),+q.z.toFixed(1)])}));
   return {roads, dbg:AMP._dbg, inst:AMP.inst.map(I=>({id:I.id,x:I.x,z:I.z,k:I.kind, ap:I.ap.map(a=>[a.x,a.z,a.hx,a.hz,a.ax,gStreet(a.E)])}))}; });
 require('fs').writeFileSync(process.env.OUT||'/tmp/amp_plan.json', JSON.stringify(r)); console.log('ok', r.dbg&&r.dbg.p.length); await b.close(); })();
