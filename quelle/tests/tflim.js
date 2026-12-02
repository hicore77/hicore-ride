// Flackern messen: feste Kamera, 2 Bilder mit 3 cm Versatz, Pixel mit großer Abweichung zählen (Z-Fighting). QS, Q (Grafikstufe), W
const {chromium}=require('playwright'); const serve=require('./serve'); const PNG=null;
(async()=>{ const WG=!!process.env.WGPU; const b=await chromium.launch(WG?{channel:'chromium', args:['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--enable-features=Vulkan']}:{args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:900,height:520}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.message).slice(0,300)));
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html'+(WG?'?x=1':'?gl=1')+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(([w,q])=>{ $('gfx').value=q; selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },[process.env.W||'dolo',process.env.Q||'1']);
 await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 if (process.env.EVS) await p.evaluate(process.env.EVS);
 if (process.env.SN) await p.evaluate(sn=>{ ATMO.wx='sonne'; ATMO.sn=sn; ATMO.apply(); },process.env.SN);
 await p.evaluate(()=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; S.dist=+(window.DD||150); snapCam=true;});
 const out=process.env.OUT||'/tmp/claude-0/fl/m'; require('fs').mkdirSync(out,{recursive:true});
 const views=process.env.V?JSON.parse(process.env.V):await p.evaluate(()=>{ const M=gtBldIndex(), B=[]; M.forEach(l=>l.forEach(o=>B.push([o.cx,o.cz]))); const r=[]; for (let d=100; d<Math.min(L,20000); d+=100){ const a=posAt(d); let n=0; for (const q of B){ const dd=Math.hypot(q[0]-a.x,q[1]-a.z); if (dd>40 && dd<300) n++; } r.push([d,n]); } r.sort((x,y)=>y[1]-x[1]); const o=[]; for (const q of r){ if (o.every(z=>Math.abs(z[0]-q[0])>1500)) o.push(q); if (o.length>=3) break; } return o; });
 console.log('views', JSON.stringify(views));
 const tiles=()=>p.waitForFunction(()=>{ const c=posAt(S.dist), Sz=GT.S; let ok=GT.tiles.size>0, n=0; GT.tiles.forEach(t=>{ const dd=Math.hypot((t.i+0.5)*Sz-c.x,(t.j+0.5)*Sz-c.z); if (dd<900){ n++; if (t.hs===undefined||!(t.fo||t.noFo)) ok=false; } }); return ok&&n>0&&!GT.job&&!GT.hj; },null,{timeout:400000}).catch(()=>console.log('Kacheln Zeit abgelaufen'));
 for (const [d] of views){
  await p.evaluate(d=>{ window._camFix=null; S.dist=d; snapCam=true; },d); await tiles(); await p.evaluate(()=>{ window.__F0=FRC; });
  await p.waitForFunction(()=>FRC>=window.__F0+120,null,{timeout:1600000});
  const ST=+(process.env.STEP||0); const sh=[]; for (let i=0;i<4;i++){ await p.evaluate(([d,i,ST])=>{ S.dist=d+ST*i; window.__F0=FRC; },[d,i,ST]); await p.waitForFunction(()=>FRC>=window.__F0+4,null,{timeout:1600000}); sh.push((await p.screenshot({path:out+'/v'+d+'_'+i+'.png'})).toString('base64')); }
  const r=await p.evaluate(async(sh)=>{ const ld=s=>new Promise(r=>{ const i=new Image(); i.onload=()=>r(i); i.src='data:image/png;base64,'+s; }); const D=[]; let W,H; for (const s of sh){ const im=await ld(s); const c=document.createElement('canvas'); W=c.width=im.width; H=c.height=im.height; const g=c.getContext('2d'); g.drawImage(im,0,0); D.push(g.getImageData(0,0,W,H).data); }
    const cnt=(a,b)=>{ let n=0; for (let y=140;y<H;y++) for (let x=160;x<W-180;x++){ if (x>330&&x<570&&y>230) continue; const i=(y*W+x)*4; if (Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])>60) n++; } return n; }; return [cnt(D[0],D[1]),cnt(D[1],D[2]),cnt(D[2],D[3])]; },sh);
  console.log('view',d,'diff',JSON.stringify(r),'snow',JSON.stringify(await p.evaluate(()=>({wx:ATMO.wx,sn:ATMO.sn,a:SNOW.a.value,d:SNOW.d.value,m:SNOW.m.value,cap:SNOWCAP.v,th:SNOWCAP.th.value,vis:SNOWCAP.mat&&SNOWCAP.mat.visible,rwx:window.RWX&&RWX.SN}))),'be', await p.evaluate(()=>window.GPU_BACKEND), 'pbr', await p.evaluate(()=>PBR.std), 'q', await p.evaluate(()=>$('gfx').value)); }
 console.log(errs.slice(0,10).join('\n')||'Fehler: none'); await b.close(); })();
