// 0.281.0 Alltagsradler auf schmalen Wegen: Weg der Radler (spzPath wie cyrStep, beide Seiten) gegen Strecke: Abstand zur Mitte, Anteil außerhalb der Fahrbahn; alt (OLD_CYRWEG) gegen neu in einem Lauf.
// Aufruf: [RUNDE=r_neissetal] [STEP=40] node tcyweg.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage();
 p.on('pageerror',e=>console.log('PE '+(e.stack||e.message).slice(0,300))); p.on('crash',()=>console.log('CRASH'));
 await p.addInitScript(()=>{ window.SHOW_ALL_WORLDS=1; try{ localStorage.setItem('hicoreRide.gfx','0.5'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); await p.addInitScript(r=>{ try{ localStorage.setItem('hicoreRide.runde_zittau_road',JSON.stringify(r)); }catch(e){} }, process.env.RUNDE||'r_neissetal');
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; $('bots').value='0'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:500});
 await p.evaluate(()=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; });
 const r=await p.evaluate(STEP=>{ const out={L, len:0}; const st={}; const D0=S.dist;
   const lat=(x,z,d)=>{ const q=posAt(d), h=headingAt(d); return (x-q.x)*Math.cos(h)-(z-q.z)*Math.sin(h); };
   for (const mode of ['alt','neu']){ window.OLD_CYRWEG=mode==='alt'?1:0; const A={n:0, aus:0, gras:0, sum:0, max:0, schmal:0, schmalAus:0, bsp:[]};
     for (let a=0; a<L-300; a+=STEP){ for (const side of [1,-1]){ const H=spzPath(a, a+8, side, -0.65, D0, 1); if (!H) continue; const [x,z]=H.P[1]||H.P[0], d=D0+a+2;
         const hw=roadWAt(d)/2, o=Math.abs(lat(x,z,d)); A.n++; A.sum+=o; A.max=Math.max(A.max,o); const aus=o>hw-0.25; if (aus) A.aus++; if (o>hw+0.5) A.gras++;
         if (hw<2.1){ A.schmal++; if (aus){ A.schmalAus++; if (A.bsp.length<6) A.bsp.push({km:+(a/1000).toFixed(2), breite:+(2*hw).toFixed(1), abst:+o.toFixed(2)}); } } } }
     A.mittel=+(A.sum/Math.max(1,A.n)).toFixed(2); delete A.sum; st[mode]=A; }
   window.OLD_CYRWEG=0; out.st=st; return out; }, +(process.env.STEP||40));
 console.log(JSON.stringify(r,null,1)); await b.close(); })();
