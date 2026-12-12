/* 0.227.0 Online-Sicherung mit nachgebautem Speicherfach (Cloud kommt nicht an Supabase) */
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext(); await serve(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300)));
  const ok=(c,m)=>console.log((c?'OK   ':'FEHLER ')+m);
  await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForTimeout(8000);
  await p.evaluate(()=>{ selWorld='insel'; document.getElementById('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:120000});
  const r=await p.evaluate(async()=>{ const F=window.__F={}; const st={ upload:async(pa,bl)=>{ F[pa]=bl; return {error:null}; }, remove:async(a)=>{ a.forEach(x=>delete F[x]); return {error:null}; },
      list:async(d)=>({data:Object.keys(F).filter(k=>k.startsWith(d+'/')).map(k=>({name:k.slice(d.length+1)})), error:null}), download:async(pa)=>({data:F[pa], error:null}) };
    ACC.user={id:'u1'}; ACC.sb=Object.assign(ACC.sb||{}, {storage:{from:()=>st}}); GATE.can=()=>true; S.real=true; ACC.flushQ=async()=>0;
    const t0=Date.now(); track.length=0; for (let i=0;i<80;i++) track.push({t:t0+i*1000, lat:-27.05+i*1e-5, lon:-128.4, alt:21, dist:i*7, v:7, pw:150, cad:80, hr:120});
    const out={}; OBK.last=0; OBK.step(); while (OBK.busy) await new Promise(r=>setTimeout(r,50)); out.a=Object.keys(F);
    for (let i=80;i<100;i++) track.push({t:t0+i*1000, lat:-27.05, lon:-128.4, alt:21, dist:i*7, v:7, pw:150, cad:80, hr:120});
    await new Promise(r=>setTimeout(r,5)); OBK.last=0; OBK.step(); while (OBK.busy) await new Promise(r=>setTimeout(r,50)); out.b=Object.keys(F); out.err=OBK.err;
    out.size=F[out.b[0]].size; S.running=false; RSV.last=null; OBK.prev=null; OBK.scanned=false; ACC.rides=[]; await OBK.scan(); const bt=document.querySelector('[id^=bObk]'); out.btn=bt&&bt.textContent;
    const tl=[]; const T0=toast; window.toast=m=>{ tl.push(m); T0(m); }; bt.click(); await new Promise(r=>setTimeout(r,5000)); out.tl=tl; out.q=JSON.parse(localStorage.getItem('hicoreRide.accQ')||'[]').map(x=>x.row.km+' '+x.row.world_name+' '+x.row.dur_s); out.after=Object.keys(F); out.btn2=!!document.querySelector('[id^=bObk]'); out.toast=document.getElementById('toast').textContent;
    return out; });
  console.log(JSON.stringify(r)); ok(r.a.length===1 && r.b.length===1 && r.a[0]!==r.b[0] && !r.err, 'eine Datei je Fahrt, vorige gelöscht'); ok(/Online-Sicherung/.test(r.btn||''), 'Knopf: '+r.btn); ok(r.q.some(x=>/Sonneninsel/.test(x)) && !r.after.length && !r.btn2, 'gerettet + Datei weg');
  console.log(errs.join('\n')||'keine Seitenfehler'); await b.close(); })();
