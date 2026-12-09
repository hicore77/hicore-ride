// 0.161.0 Klang: Motorschleifen nahtlos (Naht-Sprung, Länge), Abfall mit Entfernung alt/neu, Lebensraum (Stadt/Dorf/Wiese) und Schmetterlingszahl entlang der Hauptrunde Zittau.
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require('./serve')(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message));
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 await p.waitForFunction(()=>{ try{ return AMB && AMB.ctx && AMB.buf && AMB.buf.e_klein && AMB.buf.e_mrenn; }catch(e){ return false; } },null,{timeout:120000,polling:1000}).catch(()=>console.log('Ton nicht bereit'));
 const r=await p.evaluate(async()=>{ const out={seam:{}, fall:[], hab:[], err:[]};
   for (const k of Object.keys(AMB.buf).filter(k=>/^e_/.test(k))){ const b=AMB.buf[k], o=AMB.seam(b); if (!o){ out.seam[k]='null'; continue; } const d=o.getChannelData(0), n=d.length; let mx=0; for (let i=1;i<n;i++) mx=Math.max(mx,Math.abs(d[i]-d[i-1]));
     const sq=(a,c)=>{ let q=0; for (let i=a;i<a+c;i++) q+=d[i]*d[i]; return Math.sqrt(q/c); }; const w=Math.round(o.sampleRate*0.05);
     const s0=b.getChannelData(0); out.seam[k]={dur:+o.duration.toFixed(2), orig:+b.duration.toFixed(2), seamStep:+Math.abs(d[0]-d[n-1]).toFixed(4), origStep:+Math.abs(s0[0]-s0[s0.length-1]).toFixed(4), maxStepInside:+mx.toFixed(4), rmsEnd:+sq(n-w,w).toFixed(3), rmsStart:+sq(0,w).toFixed(3)}; }
   S.speed=8.3; for (const far of [1,2.2]) for (const d of [10,25,50,100,200,300]){ window.OLD_CARSND=1; const a=TRAFFIC.sndFall(d,far); window.OLD_CARSND=0; const n=TRAFFIC.sndFall(d,far); out.fall.push([far,d,(20*Math.log10(a)).toFixed(1),n>1e-6?(20*Math.log10(n)).toFixed(1):'-inf']); }
   setRoute(NET.main); const cnt={stadt:0,dorf:0,land:0}; let bfSum=0, N=0;
   for (let d=0; d<L; d+=250){ const q=posAt(d); FHAB.t=-9; const h=faunaHab(q.x,q.z); N++; bfSum+=h.bf; if (h.urb>0.5) cnt.stadt++; else if (h.vill) cnt.dorf++; else cnt.land++; { let ni=0,nn=0; for (const rr of [120,250,400,600]) for (let a=0;a<8;a++){ nn++; if (gnInner(q.x+Math.cos(a*0.785)*rr, q.z+Math.sin(a*0.785)*rr)) ni++; } h.inn=ni/nn; } if (out.hab.length<400) out.hab.push([Math.round(d), +h.urb.toFixed(2), +(h.s4||0).toFixed(2), +h.mead.toFixed(2), h.vill?1:0, h.bf, +h.inn.toFixed(2)]); }
   out.sum={L:Math.round(L), punkte:N, ...cnt, bfMittel:+(bfSum/N).toFixed(1), bfAlt:16};
   out.orte=[['Ring',5512,-5425],['Bergstr',4222,-5884],['Weinauallee',5900,-5440],['Bahnhof',4640,-5960],['Markt?',5373,-5300],['Neustadt',5085,-5965],['Mittelherwigsdorf',1411,-7230],['Olbersdorf',3914,-5509]].map(([n,x,z])=>{ FHAB.t=-9; const h=faunaHab(x,z); let ni=0,nn=0; for (const rr of [120,250,400,600]) for (let a=0;a<8;a++){ nn++; if (gnInner(x+Math.cos(a*0.785)*rr, z+Math.sin(a*0.785)*rr)) ni++; } return [n,+h.urb.toFixed(2),+(h.s4||0).toFixed(2),+h.mead.toFixed(2),h.vill?1:0,h.bf,'inner',+(ni/nn).toFixed(2), gnInner(x,z)?1:0]; });
   return out; });
 console.log(JSON.stringify(r)); console.log('errs',errs.slice(0,5)); await b.close(); })();
