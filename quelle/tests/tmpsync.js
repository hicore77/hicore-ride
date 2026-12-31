// 0.63.0 Gruppenfahrt synchron: misst, wie weit der Mitfahrer auf meinem Gerät von seiner echten Position abweicht (Verzögerung 100/300/800 ms, ±20 % Schwankung),
// alt (OLD_MPSYNC: 1 Nachricht/s, feste Spur links) gegen neu. Szenarien: gleicher Start, anderer Startpunkt, Wenden. Läuft ohne Zeichnen mit virtueller Uhr (60 s je Lauf, 30 Bilder/s).
// Dazu Überhol-/Windschatten-Regeln (passFor/draftFor). Aufruf: node tmpsync.js   (DL=100,300,800  SC=same,start,wenden)
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:480,height:270}}); await serve(ctx);
 const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; $('bots').value='0'; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.apply(); $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:1500000}); console.log('Welt geladen');
 const DL=(process.env.DL||'100,300,800').split(',').map(Number), SC=(process.env.SC||'same,start,wenden').split(',');
 const out=await p.evaluate(([DL,SC])=>{ window.requestAnimationFrame=()=>0; $('simW').value=0; TRAFFIC.nextT=1e9; window.toast=()=>{};
  const rnd=(()=>{ let s=7; return ()=>((s=(s*16807)%2147483647)/2147483647); })();
  const M0=NET.main, rc0=NET.rc, real=performance.now.bind(performance); let VT=real();
  const otherStart=()=>{ const V=GN.d.vill||[], v=V.find(q=>q.name==='Olbersdorf')||V[3]; zgApplyStart0({x:v.x,z:v.z}); const r=NET.cur; NET.main=M0; NET.rc=rc0; NET.revMain=null; setRoute(M0); return r; };
  const RS={same:M0}; try{ RS.start=otherStart(); }catch(e){ RS.start=null; }
  function run(mode, D, sc){ window.OLD_MPSYNC=mode==='alt'?1:0; [...MP.peers.keys()].forEach(k=>MP.drop(k)); MP.rcache.clear(); MP.on=false; const sent=[]; MP.ch={presenceState:()=>({}), send:m=>{ sent.push(m); return Promise.resolve(); }};
    performance.now=()=>VT; const dt=1/30, Q=[], TX=mode==='alt'?1.0:0.33, jit=()=>D*(0.8+0.4*rnd());
    let R=sc==='start'?RS.start:M0; if (!R) return null; let d=withCourse(R,()=>R.L*0.3), lane=-1.5, laneT=-1.5, sT=0, rT=null, rArr=0, eT=0, revDone=false, st={n:0,s:0,lat:0,mx:0,a:[]};
    const enc=()=>MP.routeEnc(R), key=()=>R.key||'';
    if (mode!=='alt'){ const e=enc(); Q.push({at:VT+jit(), f:()=>MP.rxRoute({id:'SND', wd:builtWorld, rs:e.rs, re:e.re, rev:e.rev?1:0})}); }
    for (let i=0;i<60*30;i++){ const t=i*dt; VT+=dt*1000; const v=9+2.5*Math.sin(t/6);
      d+=v*dt; laneT=(t>12&&t<22)||(t>40&&t<48)?1.0:-1.5; lane+=Math.sign(laneT-lane)*Math.min(Math.abs(laneT-lane),0.9*dt);
      if (sc==='wenden' && !revDone && t>25){ revDone=true; const old=withCourse(R,()=>posAt(d).clone()), nr=R===NET.main?gRevMain():gRevOf(R); let bi=0,bd=1e9; withCourse(nr,()=>{ for (let k=0;k<N;k++){ const q=pts[k], dd=Math.hypot(q.x-old.x,q.z-old.z); if (dd<bd){ bd=dd; bi=k; } } d=cum[bi]; }); R=nr; }
      sT-=dt; if (sT<=0 || (mode!=='alt' && Math.abs(laneT-(st.lts||0))>0.5)){ sT=TX; st.lts=laneT;
        const pl={id:'SND', n:'Test', c:0x00bcd4, j:'eyb', rb:'road', wd:builtWorld, bk:0, rt:key(), d:+d.toFixed(1), v:+v.toFixed(2), w:200, cd:90, run:true};
        if (mode!=='alt'){ const c=withCourse(R,()=>posAt(d).clone()), h=withCourse(R,()=>headingAt(d)), e=enc(); Object.assign(pl,{t:Math.round(VT+12345678), ln:+lane.toFixed(2), lt:laneT, x:+c.x.toFixed(1), y:+c.y.toFixed(1), z:+c.z.toFixed(1), h:+h.toFixed(3), rs:e.rs});
          if (st.rsS!==e.rs){ st.rsS=e.rs; Q.push({at:VT+jit(), f:()=>MP.rxRoute({id:'SND', wd:builtWorld, rs:e.rs, re:e.re, rev:e.rev?1:0})}); }
          if (rT!=null) pl.a={[MP.id]:[rT, Math.round(VT-rArr)]}; }
        const pc=JSON.parse(JSON.stringify(pl)); Q.push({at:VT+jit(), f:()=>MP.rx(pc)}); }
      if (mode!=='alt'){ eT-=dt; if (eT<=0){ eT=0.33; const tt=Math.round(VT); Q.push({at:VT+jit(), f:()=>{ rT=tt; rArr=VT; }}); } }
      sent.splice(0).forEach(m=>{ if (m.event==='rq'){ const e=enc(); Q.push({at:VT+2*jit(), f:()=>MP.rxRoute({id:'SND', wd:builtWorld, rs:e.rs, re:e.re, rev:e.rev?1:0})}); } });
      Q.sort((a,b)=>a.at-b.at); while (Q.length && Q[0].at<=VT) Q.shift().f();
      MP.frame(dt, VT, true);
      const q=MP.peers.get('SND'); if (!q || !q.r || t<4) continue;
      const tr=withCourse(R,()=>{ const c=posAt(d).clone(), h=headingAt(d); return {x:c.x+Math.cos(h)*lane, z:c.z-Math.sin(h)*lane, h}; }), g=q.r.g.position;
      if (!q.r.g.visible){ st.inv=(st.inv||0)+1; continue; }
      const ex=g.x-tr.x, ez=g.z-tr.z, e=Math.hypot(ex,ez), la=Math.abs(ex*Math.cos(tr.h)-ez*Math.sin(tr.h)); st.n++; st.s+=e; st.lat+=la; st.mx=Math.max(st.mx,e); st.a.push(e); }
    st.a.sort((a,b)=>a-b); const r={mittel:+(st.s/Math.max(1,st.n)).toFixed(2), p95:+(st.a[Math.floor(st.a.length*0.95)]||0).toFixed(2), max:+st.mx.toFixed(1), seitlich:+(st.lat/Math.max(1,st.n)).toFixed(2), unsichtbar:st.inv||0, n:st.n};
    const q=MP.peers.get('SND'); if (q) r.lat_ms=q.lat!=null?Math.round(q.lat*1000):null; return r; }
  const res=[]; for (const sc of SC) for (const D of DL) for (const mode of ['alt','neu']) res.push({sc, D, mode, ...run(mode,D,sc)});
  // Regeln Überholen / Windschatten
  window.OLD_MPSYNC=0; [...MP.peers.keys()].forEach(k=>MP.drop(k)); performance.now=real;
  const H=0.7, rp={x:0,z:0}, Fx=Math.sin(H), Fz=Math.cos(H), Lx=Math.cos(H), Lz=-Math.sin(H), mk=(rel,lat,v)=>({id:'T', r:{g:{visible:true}}, wx:Fx*rel, wz:Fz*rel, wh:H, lane:lat, v});
  const pf=(q,myL,rv)=>{ MP.peers.clear(); MP.peers.set('T',q); return MP.passFor(rp,H,myL,-1.5,rv); }, df=(q,myL)=>{ MP.peers.clear(); MP.peers.set('T',q); MP._S=0; let r=1; for (let i=0;i<200;i++) r=MP.draftFor(rp,H,myL); return +r.toFixed(3); }   /* seit 0.535.0 stellt sich der Windschatten allmählich ein */;
  const rules={ 'langsamer 8 m vor mir rechts → ausscheren':pf(mk(8,-1.5,6),-1.5,10)===true, 'gleich schnell vor mir → nicht ausscheren':pf(mk(8,-1.5,10),-1.5,10)===false,
    'langsamer 40 m vor mir → noch nicht':pf(mk(40,-1.5,6),-1.5,10)===false, 'hinter mir → nicht':pf(mk(-5,-1.5,6),-1.5,10)===false,
    'neben mir rechts, ich draußen → draußen bleiben':pf(mk(0.5,-1.5,10),1.0,10)===true, 'vorbei (4 m hinter mir) → wieder rechts':pf(mk(-4,-1.5,8),1.0,10)===false,
    'Windschatten 3 m dahinter gleiche Spur':df(mk(3,-1.5,9),-1.5)<0.8, 'kein Windschatten versetzt 1,5 m':df(mk(3,0,9),-1.5)===1, 'kein Windschatten 12 m dahinter':df(mk(12,-1.5,9),-1.5)===1,
    'Gegenrichtung zählt nicht':(()=>{ const q=mk(8,-1.5,6); q.wh=H+Math.PI; return pf(q,-1.5,10)===false; })() };
  MP.peers.clear(); MP.ch=null; return {res, rules, rsLen:(MP.routeEnc(M0)||{}).re.length}; },[DL,SC]);
 console.log('Strecken-Kodierung Hauptrunde:', out.rsLen, 'Zeichen');
 console.log('Szenario  Verz.  Version  Abweichung mittel / 95 % / max (m)  seitlich mittel  gemessene Laufzeit');
 for (const r of out.res) console.log(r.sc.padEnd(8), String(r.D).padStart(4)+' ms', r.mode.padEnd(4), String(r.mittel).padStart(7), String(r.p95).padStart(7), String(r.max).padStart(7), '   '+r.seitlich, '  ', r.lat_ms!=null?r.lat_ms+' ms':'', r.unsichtbar?'unsichtbar '+r.unsichtbar:'');
 let bad=0; for (const [k,v] of Object.entries(out.rules)){ console.log((v?'OK    ':'FEHLER ')+k); if (!v) bad++; }
 console.log('Fehler:', errs.length?errs.join('\n'):'none', '· Regeln falsch:', bad); await b.close(); })();
