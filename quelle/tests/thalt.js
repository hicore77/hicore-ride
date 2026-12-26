// 0.304.0 Sonneninsel mit angehaltener Bildschleife: jedes Bild wird einzeln ausgelöst (__STEP(n)), dadurch vergleichbare Bilder/Zahlen und schnelle Schnipsel (ein Weltstart, viele Messungen).
// Schnipsel DIR/in/*.js → DIR/out/<name>.json, {imgs:{name:dataURL}} → DIR/img/<name>.jpg, Ende: DIR/in/ENDE anlegen. Aufruf: DIR=/tmp/h1 [W=insel|sax|elbe|zittau] [JZ=sommer] [PRE=…] [GFX=0.7] [MITGLIED=1] node thalt.js, danach zuerst thalt_lib_snip.js laden
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs');
(async()=>{ const DIR=process.env.DIR||'/tmp/halt', JZ=process.env.JZ||'sommer', T0=Date.now(); for (const d of ['in','out','img']) fs.mkdirSync(DIR+'/'+d,{recursive:true}); fs.readdirSync(DIR+'/in').forEach(f=>fs.unlinkSync(DIR+'/in/'+f)); fs.writeFileSync(DIR+'/log.txt','');
 const log=t=>fs.appendFileSync(DIR+'/log.txt',((Date.now()-T0)/1000).toFixed(1)+' '+t+'\n');
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--js-flags=--expose-gc','--enable-precise-memory-info']});
 const ctx=await b.newContext({viewport:{width:+(process.env.VW||1180),height:+(process.env.VH||682)},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1',hasTouch:true}); await serve(ctx); const p=await ctx.newPage();
 p.on('pageerror',e=>log('PE '+(e.stack||e.message).slice(0,600))); p.on('console',m=>{ const t=m.text(); if (/404|ERR_TUNNEL|supabase|GL Driver Message/.test(t)) return; if (m.type()==='error'||m.type()==='warning'||/^##/.test(t)) log(m.type()+' '+t.slice(0,300)); });
 await p.addInitScript(([jz,seed,gfx])=>{ try{ const L=localStorage; L.setItem('hicoreRide.gfx',JSON.stringify(gfx)); L.setItem('hicoreRide.gfxUser','1'); L.setItem('hicoreRide.jz',JSON.stringify(jz)); L.setItem('hicoreRide.vers',JSON.stringify({ktx:'uastc',gter:2})); L.setItem('hicoreRide.bloom','0'); }catch(e){}
   window.SHOW_ADMIN=1; window.SHOW_ALL_WORLDS=1; window.BV_NEU=1; window.SP_NEU=1; window.NO_LDP=1;
   let a=+seed>>>0; Math.random=function(){ a|=0; a=a+0x6D2B79F5|0; let t=Math.imul(a^a>>>15,1|a); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; };
   const R=window.requestAnimationFrame.bind(window); let Q=[]; window.__HALT=false; window.requestAnimationFrame=cb=>window.__HALT?(Q.push(cb),0):R(cb);
   window.__CLK=0; window.__STEP=(n,ms)=>{ if (!window.__CLK) window.__CLK=performance.now(); for (let i=0;i<(n||1);i++){ window.__CLK+=ms||16.667; const q=Q; Q=[]; for (const c of q) c(window.__CLK); } };
   Object.defineProperty(document,'hidden',{configurable:true,get:()=>!!window.__HALT}); Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'visible'}); },[JZ,process.env.SEED||'7',process.env.GFX||'0.7']);
 if (process.env.MITGLIED) await p.addInitScript(()=>{ window.SHOW_ADMIN=window.BV_NEU=window.SP_NEU=0; const t=setInterval(()=>{ try{ if (S.running){ clearInterval(t); return; } if (WA.admin || !WA.setup){ WA.admin=false; WA.setup=true; ADMUI.apply(); } }catch(e){} },40); });   /* 0.324.0 Sicht eines Mitglieds */
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000}); log('Menü fertig');
 await p.evaluate(([jz,w])=>{ SZN.sel=jz; selWorld=w; $('bots').value=window.__BOTS||'0'; BIKE=window.__BIKE||'road'; $('bSim').click(); },[JZ,process.env.W||'insel']); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 await p.evaluate(()=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; document.querySelectorAll('body>div').forEach(e=>{ if (!e.querySelector('canvas')) e.style.visibility='hidden'; }); });
 await p.waitForTimeout(3000); await p.evaluate(()=>{ window.__HALT=true; }); await p.waitForTimeout(1500); await p.evaluate(()=>__STEP(2)); log('BEREIT'); const done=new Set();
 while (!fs.existsSync(DIR+'/in/ENDE')){ for (const f of fs.readdirSync(DIR+'/in').filter(f=>f.endsWith('.js')&&!done.has(f)).sort()){ done.add(f); const name=f.replace(/\.js$/,''); let r; try{ r=await p.evaluate(fs.readFileSync(DIR+'/in/'+f,'utf8')); }catch(e){ r={fehler:String(e.stack||e.message).slice(0,2500)}; }
   if (r&&r.imgs){ for (const [n,d] of Object.entries(r.imgs)) fs.writeFileSync(DIR+'/img/'+n+'.jpg',Buffer.from(d.split(',')[1],'base64')); r.imgs=Object.keys(r.imgs); }
   fs.writeFileSync(DIR+'/out/'+name+'.json',typeof r==='string'?r:JSON.stringify(r===undefined?null:r,null,1)); log('fertig '+name); } await new Promise(r=>setTimeout(r,250)); }
 await b.close(); })().catch(e=>{ console.error(e); process.exit(1); });
