// 0.46.0/0.47.0/0.48.0: Ring-Gebäude und Haberkornplatz (zgRingBau) – entstehen, ersetzen die Kachel-Kästen, Kosten (Dreiecke, Bauzeit, Netze)
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message)); p.on('console',m=>{ if (m.type()==='error' || /ringbau/i.test(m.text())) errs.push(m.type()+' '+m.text().slice(0,300)); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.evaluate(()=>{ try{ kcTick({x:4900,z:-5100},true); kcTick({x:4600,z:-5460},true); }catch(e){} });
 await p.waitForTimeout(20000);
 const r=await p.evaluate(()=>{ const out={RINGBAU:window.RINGBAU||null, meshes:[]};
   scene.traverse(o=>{ if (o.isMesh && /^ringbau/.test(o.name)){ const P=o.geometry.attributes.position; let lo=1e9; for (let i=1;i<P.count*3;i+=3) lo=Math.min(lo,P.array[i]); o.geometry.computeBoundingSphere(); const s=o.geometry.boundingSphere; out.meshes.push({n:o.name, tri:P.count/3, c:[Math.round(s.center.x),Math.round(s.center.z)], r:Math.round(s.radius), yMin:+lo.toFixed(1), ter:+terrainH(s.center.x,s.center.z).toFixed(1)}); } });
   const T=[[5020.32,-4870.83],[5070.55,-4978.70],[4913.20,-5446.66],[4862.01,-5503.07],[4710.47,-4758.81],[4648.12,-5500.29],[4571.57,-5496.84],[4547.82,-5497.11],[4533.31,-5491.75],[4508.30,-5490.40],[4675.92,-5427.42],[4301.44,-5332.20],[4282.08,-5269.37],[4299.50,-5391.19],[4238.38,-5274.62],[4229.75,-5251.31],[4211.18,-5202.61],[4212.93,-5180.36],[4214.12,-5146.55],[4219.47,-5113.83],[4453.85,-5409.04],[4551.95,-5432.28],[4855.78,-4819.81],[4956.85,-4795.27],[4947.75,-4774.32],[4952.25,-4764.62],[4895.21,-4852.00],[4929.55,-4864.17],[4852.62,-4845.95],[4459.12,-4843.57],[4313.19,-4860.56],[4293.17,-4833.95],[4358.12,-4863.71],[4379.00,-4885.25],[4401.34,-4874.89],[3614.00,-5551.36],[3605.11,-5521.45],[3245.69,-5468.94],[2883.65,-5415.40],[4744.09,-5512.53]]; out.left=[]; out.near=[];
   if (GT.bi) GT.bi.forEach(l=>l.forEach(b=>{ T.forEach(t=>{ const d=Math.hypot(b.cx-t[0],b.cz-t[1]); if (d<3) out.left.push([b.cx,b.cz]); else if (d<14) out.near.push([Math.round(b.cx),Math.round(b.cz),+d.toFixed(1)]); }); }));
   out.kc=[...KC.st.keys()].filter(k=>KC.st.get(k).ok).length; return out; });
 console.log(JSON.stringify(r,null,1)); console.log(errs.slice(0,8).join('\n')||'no errors'); await b.close(); })();
