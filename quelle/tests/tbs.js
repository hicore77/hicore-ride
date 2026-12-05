// 0.74.0 Bergstraße/Eisenbahnstraße: Zahlen (Böschungslänge, Bewuchs, Dreiecke), stehen Mauer/Zaun/Böschung/Häuser auf einer Fahrbahn (je Netz [Punkte, davon auf Straße/Weg])?
// Aufruf: node tbs.js; PRE='window.OLD_BSTR=1' node tbs.js = alter Stand (BS aus); OUT=ordner VIEWS='[["name",x,y,z,tx,ty,tz]]' für Bilder
const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message));
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ START_PICK={x:4222,z:-5884,n:'Test'}; selWorld='zittau'; $('bots').value='0'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300}); await p.waitForTimeout(4000);
 const r=await p.evaluate(fs.readFileSync(__dirname+'/tbs_snip.js','utf8')); console.log(JSON.stringify(r));
 const bad=Object.entries(r.meshes).filter(([k,v])=>v[1]).map(([k])=>k).concat(r.haus.filter(h=>h[2]).map(h=>h[0])); console.log('BAD', bad.join(' ')||'keine');
 if (process.env.OUT && process.env.VIEWS){ fs.mkdirSync(process.env.OUT,{recursive:true}); for (const v of JSON.parse(process.env.VIEWS)){ await p.evaluate(c=>{ window._camFix=c; window.__F0=FRC; },v.slice(1)); await p.waitForFunction(()=>FRC>=window.__F0+40,null,{timeout:900000,polling:400}); await p.screenshot({path:process.env.OUT+'/'+v[0]+'.jpg',type:'jpeg',quality:88}); } }
 errs.forEach(e=>console.log(e)); await b.close(); })();
