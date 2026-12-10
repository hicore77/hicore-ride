// 0.192.0 Alltagsradler: treten sie (Knie beugt/streckt im Pedalkreis) statt Beine gestreckt zu pendeln? W=insel. PRE='window.OLD_CYRSAT=1' = alt. OUT=bild.png Seitenbild
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:400}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE '+e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); if (process.env.PRE) await p.evaluate(process.env.PRE); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='insel'; buildWorld(WORLDS.find(w=>w.id==='insel')); builtWorld='insel'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const res=await p.evaluate(async(FIG)=>{ const out=[]; S.paused=true; meP.v=0; cyrClear(); CYR.t=1e9;
   const rs=-(S.dir||1), H=spzPath(30-120, 30+260, rs, -0.65); if (!H) return {err:'kein Pfad'};
   const c={H, s:120, dir:1, v:4, fig:{fig:FIG, W:null}, g:null, t:0, ca:0}; CYR.list.push(c); S.paused=false;
   for (let i=0;i<300 && !c.g;i++){ cyrStep(0.01); await new Promise(r=>setTimeout(r,50)); }
   if (!c.g) return {err:'keine Figur'};
   const W=c.fig.W, B=W.R.B, L=W.R.L, leg=L.thigh+L.shin, u=c.g.userData; const rows=[];
   for (let k=0;k<24;k++){ u.ck.rotation.x=k/24*Math.PI*2; WALK.ride(W,0.016,c.g); c.g.updateMatrixWorld(true);
     const r=[]; for (const s of ['Left','Right']){ const h=B[s+'UpLeg'].getWorldPosition(new THREE.Vector3()), kn=B[s+'Leg'].getWorldPosition(new THREE.Vector3()), f=B[s+'Foot'].getWorldPosition(new THREE.Vector3());
       const a=kn.clone().sub(h).normalize(), bb=f.clone().sub(kn).normalize(); r.push([+(h.distanceTo(f)/leg).toFixed(3), +(Math.acos(Math.max(-1,Math.min(1,a.dot(bb))))*57.3).toFixed(0)]); }
     rows.push(r); }
   const ext=rows.map(r=>r[0][0]), kn=rows.map(r=>r[0][1]);
   out.push({fig:FIG, sy:+u.sy.toFixed(3), leg:+leg.toFixed(3), streckMin:Math.min(...ext), streckMax:Math.max(...ext), knieMin:Math.min(...kn), knieMax:Math.max(...kn), gestreckt:ext.filter(v=>v>0.985).length+'/24'});
   window._cyrC=c; return out; }, process.env.FIG||'alltag_05');
 console.log(JSON.stringify(res));
 if (process.env.OUT){ await p.evaluate(async()=>{ const c=window._cyrC, g=c.g, q=g.position, h=g.rotation.y, fx=Math.sin(h), fz=Math.cos(h), rx=Math.cos(h), rz=-Math.sin(h);
     window._camFix=[q.x+rx*3.2-fx*0.3, q.y+1.0, q.z+rz*3.2-fz*0.3, q.x, q.y+0.75, q.z]; c.v=0; }); 
   for (let i=0;i<3;i++){ await p.evaluate(()=>{ const c=window._cyrC; c.g.userData.ck.rotation.x+=Math.PI*2/3; WALK.ride(c.fig.W,0.016,c.g); }); await p.waitForTimeout(1500);
     await p.screenshot({path:process.env.OUT.replace('.png','_'+i+'.png')}); } }
 await b.close(); })();
