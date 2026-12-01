// 0.45.0: Einbahnstraßen-Prüfung: Runde/Gegenrunde/Routing gegen Einbahn? Verkehr gegen Einbahn?
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE',e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const r=await p.evaluate((code)=>{ window.requestAnimationFrame=()=>0; return eval(code); }, process.env.CODE||`(()=>{ const D=GN.rg, out={nOw:0, ring:[], main:[], rev:[]};
   D.edges.forEach(E=>{ if (E.ow) out.nOw++; if (/Ring|Theaterring|Zirkusallee|Töpferberg|Heine/.test(E.street||'')) out.ring.push([E.k,E.street,E.ow||0,Math.round(E.len)]); });
   const chk=(R,arr)=>R.ents.forEach(en=>{ const E=D.edges[en.e]; if (!E.ow) return; const ok=E.ow>0?en.n0===E.a:en.n0===E.b; if (!ok) arr.push([E.street,Math.round(en.r0)]); });
   chk(NET.main,out.main); chk(gRevMain(),out.rev); out.L=L; return out; })()`);
 console.log(JSON.stringify(r)); await b.close(); })();
