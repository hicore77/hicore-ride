// 0.176.0 Ruderwelt Logik: PM5-/FTMS-Pakete auswerten, Ziel mit Zwischenzeiten, Wende auf die Rückfahrbahn und zurück. Muss „OK“ ausgeben.
const {chromium}=require('playwright'); const serve=require('./serve.js');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const ctx=await b.newContext({viewport:{width:640,height:400}}); await serve(ctx);
  const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
  await p.goto('http://127.0.0.1:8765/rudern/index.html?gl=1&sim=1&cam=3'); await p.waitForFunction(()=>window.__READY,null,{timeout:300000});
  const r=await p.evaluate(()=>{ const out={}; SIM.on=false; const dv=a=>new DataView(new Uint8Array(a).buffer);
    const le=(v,n)=>{ const a=[]; for (let i=0;i<n;i++) a.push((v>>(8*i))&255); return a; };
    RW.dist=50; RW.pmDist=null; STK.lastCatch=0;
    pmGeneral(dv([...le(12345,3),...le(4321,3),1,0,1,1,2,...le(0,3),...le(0,3),0,120]),0);   // 123,45 s, 432,1 m, rudert, Schlagzustand 2 = Durchzug
    out.gen={dist:RW.dist, el:RW.el, catch:STK.lastCatch>0, rs:RW.pmRowState};
    pmGeneral(dv([...le(12400,3),...le(4400,3),1,0,1,1,4,...le(0,3),...le(0,3),0,120]),0);
    out.gen2=RW.dist;
    pmAdd(dv([...le(12345,3),...le(4123,2),26,140,...le(12130,2),...le(12500,2),0,0,0,0,0,0]),0); out.add={sp:RW.speed, spm:RW.spm, hr:RW.hr, pace:RW.pace};
    pmStroke(dv([...le(1,3),...le(1,3),140,82,...le(150,2),...le(1000,2),...le(0,2),...le(0,2),...le(0,2),...le(77,2)]),0); out.st={dt:RW.driveT, rt:RW.recT, n:RW.strokes};
    pmStroke2(dv([...le(1,3),...le(245,2),0,0,...le(77,2),0,0,0,0,0,0]),0); out.w=RW.watt;
    pmMux(dv([0x32,...le(1,3),...le(3000,2),22,0,...le(16667,2),0,0,0,0,0,0,0,0,0,0,0])); out.mux={sp:RW.speed, spm:RW.spm, hr:RW.hr};
    pmGeneral(dv([...le(1,3),...le(100,3),1,0,1,1,1,...le(0,3),...le(0,3),0,120]),0); out.reset=RW.dist;   // neues Training: PM5 zählt ab 10 m → weiterzählen
    // FTMS Rower: Flags bit2 Strecke, bit3 Pace, bit5 Leistung, bit9 Puls
    ftmsRower(dv([...le(4+8+32+512,2),52,...le(12,2),...le(900,3),...le(118,2),...le(210,2),150])); out.ftms={spm:RW.spm, d:RW.dist, pace:RW.pace, w:RW.watt, hr:RW.hr};
    return out; });
  console.log(JSON.stringify(r));
  const ok1=Math.abs(r.gen.dist-50)<0.01 && r.gen.catch && Math.abs(r.gen2-57.9)<0.01 && Math.abs(r.add.sp-4.123)<1e-6 && r.add.spm===26 && r.add.hr===140 && Math.abs(r.add.pace-121.3)<1e-6 && Math.abs(r.st.dt-0.82)<1e-6 && Math.abs(r.st.rt-1.5)<1e-6 && r.st.n===77 && r.w===245 && r.mux.spm===22 && Math.abs(r.mux.sp-3)<1e-6 && Math.abs(r.reset-(57.9+10))<0.01 && r.ftms.spm===26 && r.ftms.w===210 && r.ftms.hr===150 && r.ftms.pace===118;
  console.log('Pakete', ok1?'OK':'FEHLER');
  // Ziel + Zwischenzeiten: Teststeuerung, Boot kurz vor 2000 m
  await p.evaluate(()=>{ SIM.on=true; document.getElementById('sW').value=300; document.getElementById('sSpm').value=30; RW.speed=5; me.v=5; RACE.t0=RACE.now-400; RACE.sp=[{m:500,t:100,s:100},{m:1000,t:200,s:100},{m:1500,t:300,s:100}]; me.x=1993-BG.bow; });
  await p.waitForFunction(()=>RACE.done,null,{timeout:120000}); const fin=await p.evaluate(()=>({sp:RACE.sp, msg:document.getElementById('msg').textContent}));
  console.log(JSON.stringify(fin)); const ok2=fin.sp.length===4 && fin.sp[3].m===2000 && /Ziel/.test(fin.msg);
  await p.evaluate(()=>{ me.x=2233; }); await p.waitForFunction(()=>RACE.seg==='ret'&&!RACE.turning,null,{timeout:60000}); const ret=await p.evaluate(()=>({z:me.z,dir:me.dir,x:me.x}));
  await p.evaluate(()=>{ me.x=-148; }); await p.waitForFunction(()=>RACE.seg==='race'&&!RACE.turning,null,{timeout:60000}); const back=await p.evaluate(()=>({z:me.z,dir:me.dir,x:me.x,t0:RACE.t0}));
  console.log(JSON.stringify({ret,back})); const ok3=ret.z===-78&&ret.dir===-1&&back.dir===1&&Math.abs(back.z-(-6.75))<1e-6&&(back.t0===null||back.t0>0);
  console.log('Ziel', ok2?'OK':'FEHLER', '· Wende', ok3?'OK':'FEHLER'); console.log(errs.length?'Seitenfehler: '+errs.join(' | '):'keine Seitenfehler');
  console.log(ok1&&ok2&&ok3&&!errs.length?'OK':'FEHLER'); await b.close(); })();
