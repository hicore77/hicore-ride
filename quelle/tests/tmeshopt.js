// 0.229.0 Meshopt-Prüfung: nach dem Weltstart Zittau Fingerabdruck jedes Modells (Dreiecke, Hülle, Summen der Eckwerte über alle Dreiecke,
// unabhängig von der Ecken-Reihenfolge) und der Autos (Achsen, Lampenpositionen). OUT=datei. Vergleich alt/neu: Spiel einmal mit
// OLD_MESHOPT=1 python3 build_gpu.py bauen (OUT=/tmp/alt.json), einmal normal (OUT=/tmp/neu.json), dann CMP='/tmp/alt.json,/tmp/neu.json' node tmeshopt.js
const fs=require('fs');
if (process.env.CMP){ const [a,b]=process.env.CMP.split(',').map(f=>JSON.parse(fs.readFileSync(f))); let d=0, n=0; for (const k of new Set([...Object.keys(a),...Object.keys(b)])){ n++; if (JSON.stringify(a[k])!==JSON.stringify(b[k])){ d++; if (d<15) console.log('ANDERS', k, JSON.stringify(a[k]).slice(0,300), '|', JSON.stringify(b[k]).slice(0,300)); } } console.log('verglichen', n, 'abweichend', d); process.exit(0); }
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:480,height:270}}); await serve(ctx);
 const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message.slice(0,200))); p.on('console',m=>{ if (m.type()==='warning'||m.type()==='error') errs.push(m.type()+' '+m.text().slice(0,200)); });
 await p.addInitScript('window.OLD_BAUC=1');
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:600000});
 await p.evaluate(()=>{ selWorld='zittau'; $('bots').value='0'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000}); await p.waitForTimeout(8000);
 const r=await p.evaluate(()=>{ const R=v=>Math.round(v*1000)/1000, out={};
   for (const n of Object.keys(PROP_LIB).sort()){ out['m:'+n]=PROP_LIB[n].map(({geo,mat})=>{ const P=geo.attributes.position, N=geo.attributes.normal, U=geo.attributes.uv, I=geo.index?geo.index.array:null, c=I?I.length:P.count; const s=[0,0,0,0,0,0,0,0,0]; let q=0;
       for (let j=0;j<c;j++){ const i=I?I[j]:j; s[0]+=P.getX(i); s[1]+=P.getY(i); s[2]+=P.getZ(i); q+=P.getX(i)**2+P.getY(i)**2+P.getZ(i)**2; if (N){ s[3]+=N.getX(i); s[4]+=N.getY(i); s[5]+=N.getZ(i); } if (U){ s[6]+=U.getX(i); s[7]+=U.getY(i); } }
       geo.computeBoundingBox(); const bb=geo.boundingBox; return {mat:mat&&mat.name, tri:c/3, bb:[...bb.min.toArray(),...bb.max.toArray()].map(R), s:s.map(x=>Math.round(x)), q:Math.round(q)}; }); }
   (TRAFFIC.types||[]).forEach(T=>{ out['t:'+T.m]={lp:T._lp===undefined?'-':JSON.stringify(T._lp,(k,v)=>typeof v==='number'?R(v):v), ax:T._sp?T._sp.axles.length:'-'}; });
   return out; });
 if (process.env.OUT) fs.writeFileSync(process.env.OUT, JSON.stringify(r)); console.log('Modelle', Object.keys(r).filter(k=>k[0]==='m').length, 'Autotypen', Object.keys(r).filter(k=>k[0]==='t').length);
 console.log(errs.filter(e=>!/supabase|TUNNEL/.test(e)).slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
