// 0.494.1 Ladebalken ohne Zeitangabe: schreibt beim Laden jede Änderung von Balkenbreite, Schritt und Hinweiszeile mit. Prüft: keine Zeitangabe im Ladebildschirm, Balken läuft nie zurück, größter Sprung.
// Aufruf: W=insel N=2 BILD=/tmp/lade.png node tladebalken.js   (N=2 = zweiter Start mit gemerkten Dauern; Vergleich mit anderer Fassung: ROOT=Ordner)
const {chromium}=require('playwright'); const path=require('path'), serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:900,height:640}, deviceScaleFactor:process.env.BILD?2:1}); await serve(ctx, process.env.ROOT);
 await ctx.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){}
  window.__LB=[]; let l=''; const f=()=>{ const x=document.getElementById('loadbox'); if (x && x.style.display!=='none'){ const w=x.querySelector('.lbar').style.width, s=document.getElementById('loadstep').textContent, e=document.getElementById('loadeta').textContent, k=w+s+e; if (k!==l){ l=k; __LB.push([Math.round(performance.now()), parseFloat(w)||0, s, e]); } } };
  document.addEventListener('DOMContentLoaded',()=>{ const x=document.getElementById('loadbox'); if (x) new MutationObserver(f).observe(x,{subtree:true,childList:true,attributes:true,characterData:true}); }); });
 if (process.env.PRE) await ctx.addInitScript(process.env.PRE);
 for (let run=1; run<=+(process.env.N||1); run++){ const p=await ctx.newPage(), errs=[]; p.on('pageerror',e=>errs.push(e.message.slice(0,200)));
  await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
  await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },process.env.W||'insel');
  if (process.env.BILD){ await p.waitForFunction(()=>LETA.cur==='warm' || S.running,null,{timeout:1500000,polling:200}); await p.screenshot({path:process.env.BILD.replace(/(\.\w+)$/,'_'+run+'$1'),timeout:600000}).catch(e=>console.log('Bild:',e.message.slice(0,80))); }
  await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:500}); const L=await p.evaluate(()=>__LB), B=L.filter(x=>x[1]>0);
  let back=0, bm=0, hop=0; for (let i=1;i<B.length;i++){ const d=B[i][1]-B[i-1][1]; if (d<-0.01){ back++; bm=Math.min(bm,d); } hop=Math.max(hop,d); }
  const zeit=L.filter(x=>/noch ca|\d+\s*(s|min|Sek|Min)\b|gleich geschafft/.test(x[2]+' | '+x[3]));
  console.log('Lauf '+run+': '+B.length+' Balkenschritte, '+((L[L.length-1][0]-L[0][0])/1000).toFixed(0)+' s, Ende '+B[B.length-1][1]+' %, zurück '+back+'× (größter '+bm.toFixed(1)+'), größter Schritt vor '+hop.toFixed(1)+' %, Zeitangaben '+zeit.length+(zeit[0]?' z. B. „'+zeit[0][3]+'“':'')+', Fehler '+(errs.length?errs.join(' / '):'none'));
  console.log('  Hinweise: '+JSON.stringify([...new Set(L.map(x=>x[3]))].slice(0,6))+'\n  Schritte: '+JSON.stringify([...new Set(L.map(x=>x[2].replace(/\d+ von \d+/,'k von N')))])); console.log('  Verlauf: '+B.filter((x,i)=>i%Math.ceil(B.length/24)===0).map(x=>((x[0]-L[0][0])/1000).toFixed(0)+'s:'+Math.round(x[1])+'%').join(' '));
  await p.close(); }
 await b.close(); })();
