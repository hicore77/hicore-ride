// 0.162.0 Jahreszeiten: Menü-Box „Tageszeit & Wetter“ je Welt (insel: Jahreszeit, zittau: alte Knöpfe) und mit Admin (Genaues Wetter). OUT=ordner
const {chromium}=require('playwright'); const serve=require('./serve'); const OUT=process.env.OUT||'/tmp';
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:1180,height:820}}); await serve(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message));
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>typeof MEN!=='undefined' && document.querySelector('#worlds .wcard'),null,{timeout:60000}); await p.waitForTimeout(1500);
 const r=[]; for (const [w,adm] of [['insel',0],['zittau',0],['insel',1]]){
   const st=await p.evaluate(([w,adm])=>{ window.SHOW_ADMIN=adm; try{ ADMUI.apply(); }catch(e){} selWorld=w; renderWorlds(); MEN.seite('wpFahrt'); const box=$('jz').closest('.mpbox'); box.scrollIntoView(); return {w, adm, jzRow:$('jzRow').style.display, old:$('wxOld').style.display, opts:[...$('jz').options].map(o=>o.value), info:$('jzInfo').textContent}; },[w,adm]);
   r.push(st); const el=await p.$('#jz'); const box=await el.evaluateHandle(e=>e.closest('.mpbox')); await box.asElement().screenshot({path:OUT+'/jzmenu_'+w+(adm?'_admin':'')+'.png'}); }
 const ch=await p.evaluate(()=>{ selWorld='insel'; renderWorlds(); $('jz').value='herbst'; $('jz').onchange(); return {sel:SZN.sel, wx:ATMO.wx, stored:localStorage.getItem('hicoreRide.jz')}; });
 console.log(JSON.stringify({r, ch, errs},null,1)); await b.close(); })();
