// 0.229.0 Alltagsradler schiebt bergauf: Bilder der Schiebe-Haltung (W=insel). OUT=bild (Seite/vorn/hinten), FIG=alltag_05, PH=Gangphase
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:400}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='insel'; buildWorld(WORLDS.find(w=>w.id==='insel')); builtWorld='insel'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const r=await p.evaluate(async(FIG)=>{ S.paused=true; meP.v=0; cyrClear(); CYR.t=1e9;
   const rs=-(S.dir||1), H=spzPath(30-120, 30+260, rs, -0.65); if (!H) return {err:'kein Pfad'};
   const c={H, s:120, dir:1, v:4, fig:{fig:FIG, W:null}, g:null, t:0, ca:0}; cyrPwInit(c); CYR.list.push(c); S.paused=false;
   for (let i=0;i<300 && !c.g;i++){ cyrStep(0.01); await new Promise(r=>setTimeout(r,50)); }
   if (!c.g) return {err:'keine Figur'}; CYR.list=[]; c.push=1; window._cyrC=c; for (let i=0;i<10;i++) cyrPush(c,1.1,0.05);
   const B=c.fig.W.R.B, g=c.g; g.updateMatrixWorld(true); const loc=n=>g.worldToLocal(B[n].getWorldPosition(new THREE.Vector3())).toArray().map(v=>+v.toFixed(2));
   return {hR:loc('RightHand'), hL:loc('LeftHand'), hip:loc('Hips'), sy:+g.userData.sy.toFixed(2), hz:+g.userData.hz.toFixed(2)}; }, process.env.FIG||'alltag_05');
 console.log(JSON.stringify(r));
 if (process.env.OUT){ const V=[['seite',3.2,0],['vorn',0,4],['hinten',-0.6,-4]];
   for (const [n,sx,sz] of V){ await p.evaluate(([sx,sz])=>{ const c=window._cyrC, g=c.g, q=g.position, h=g.rotation.y, fx=Math.sin(h), fz=Math.cos(h), rx=Math.cos(h), rz=-Math.sin(h);
       window._camFix=[q.x+rx*sx+fx*sz, q.y+1.1, q.z+rz*sx+fz*sz, q.x, q.y+0.8, q.z]; cyrPush(c,1.1,0.12); }, [sx,sz]); await p.waitForTimeout(1500);
     await p.screenshot({path:process.env.OUT+'_'+n+'.png'}); } }
 console.log(errs.slice(0,5).join('\n')||'keine Fehler'); await b.close(); })();
