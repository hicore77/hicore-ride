// 0.54.0: Straßengraph Zittau (gnData nach allen Korrekturen) als JSON für Kreuzungsflächen-Prototyp/Lageplan
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; });
 const r=await p.evaluate(()=>{ const D=gnData(); const RB=gnRB().map(R=>({x:R.x,z:R.z,ri:R.ri,ro:R.ro}));
   const onLoop=[...new Set((NET.main.ents||[]).map(en=>en.e))];
   return {RB, onLoop, XR:XR.map(r=>r.e), nodes:D.nodes.map(n=>[+n.x.toFixed(2),+n.z.toFixed(2),+n.y.toFixed(3)]), adj:D.adj, edges:D.edges.map(E=>({k:E.k,a:E.a,b:E.b,c:E.c,w:E.w,ow:E.ow||0,nm:E.nm,mk:gMark(E)?1:0,P:E.P.map(q=>[+q.x.toFixed(2),+q.z.toFixed(2),+q.y.toFixed(3)])}))}; });
 require('fs').writeFileSync(process.env.OUT||'/tmp/jp_net.json', JSON.stringify(r)); console.log('ok', r.nodes.length, r.edges.length); await b.close(); })();
