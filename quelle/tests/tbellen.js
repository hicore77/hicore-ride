// 0.341.0 Bellen passend zur Größe: jeder Hund der Welt bellt N-mal (echtes vlbBark), dann wird jeder Laut offline gerendert und der Grundton gemessen.
// Erwartet: je Hund immer dieselbe Aufnahme und dasselbe Tempo, größer = tiefer, Bellruck passt zu den Einsätzen im Ton. Vergleich alt: ROOT=<Ordner mit alter index.html>
// Aufruf: [W=insel|zittau] [ROOT=…] node tbellen.js
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']}), W=process.env.W||'insel';
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require('./serve')(ctx); const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} window.SHOW_ADMIN=1; window.SHOW_ALL_WORLDS=1; });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; buildWorld(WORLDS.find(q=>q.id===w)); builtWorld=w; $('bSim').click(); },W);
 await p.waitForFunction(()=>S.running&&AMB.ctx&&AMB.buf&&AMB.buf.hund&&AMB.buf.hund2&&VLB.lots.length,null,{timeout:1500000,polling:500});
 const r=await p.evaluate(async()=>{ const N=24, out=[], P=me.g.position; window.OLD_RUHIG=1; AMB.on=true;
   /* tiefster kräftiger Teilton des Lauts (geglättetes Spektrum 200–1800 Hz) */
   const ton=(x,sr)=>{ const F=[], st=8; for (let f=200;f<1800;f+=st){ const w=2*Math.PI*f/sr, c=2*Math.cos(w); let a=0,q=0; for (let i=0;i<x.length;i++){ const s=x[i]+c*a-q; q=a; a=s; } F.push(a*a+q*q-c*a*q); }
     const G=F.map((_,i)=>{ let s=0,n=0; for (let k=-3;k<=3;k++) if (F[i+k]!=null){ s+=F[i+k]; n++; } return s/n; }), m=Math.max(...G); for (let i=1;i<G.length-1;i++) if (G[i]>0.3*m && G[i]>=G[i-1] && G[i]>=G[i+1]) return 200+i*st; return 0; };
   const seen={}; for (const o of VLB.lots){ const D=o.dog; if (!D || seen[D.r.n]) continue; seen[D.r.n]=1; const ob=vlbDogObj(D.r); let h=0; if (ob){ ob.updateMatrixWorld(true); const bb=new THREE.Box3().setFromObject(ob); h=bb.max.y-bb.min.y; }
     D.x=P.x+3; D.z=P.z+3; D.y=P.y; const auf=new Set(), tempo=[], calls=[], ruck=[], v0=AMB.village; AMB.village=function(...a){ calls.push({a, rt:this.rateOv}); return v0.apply(this,a); };
     for (let i=0;i<N;i++){ vlbBark(o,true); auf.add(AMB.last.k); tempo.push(AMB.last.r); } AMB.village=v0;
     /* offline: Ton messen und Einsätze gegen die Bewegung prüfen */
     const c0=AMB.ctx, bus=AMB.animBus, hz=[]; for (const c of calls.slice(0,12)){ const oc=new OfflineAudioContext(1,44100*7,44100); AMB.ctx=oc; AMB.animBus=oc.destination; let L; try{ AMB.at=null; AMB.rateOv=c.rt; AMB.village('dog',1,0,0,c.a[4]); L=AMB.last; } finally { AMB.ctx=c0; AMB.animBus=bus; }
       const x=(await oc.startRendering()).getChannelData(0); hz.push(ton(x,44100)); let e=x.length; while (e>0 && Math.abs(x[e-1])<1e-6) e--; const cut=L.cut||[0,L.dur];
       const T=(VLB_ON[L.k].on).filter(t=>t>=cut[0]&&t<cut[1]).map(t=>L.t0+(t-cut[0])/L.r); const en=t=>{ let s=0; const i0=Math.round(t*44100); for (let i=0;i<4410;i++) s+=(x[i0+i]||0)**2; return Math.sqrt(s/4410); }; ruck.push({n:T.length, min:+Math.min(...T.map(en)).toFixed(3), ende:+(e/44100).toFixed(2), soll:+(L.t0+(cut[1]-cut[0])/L.r).toFixed(2)}); }
     out.push({hund:D.r.n, hoehe:+h.toFixed(2), aufnahmen:[...auf].join('+'), tempo:[+Math.min(...tempo).toFixed(3),+Math.max(...tempo).toFixed(3)], hz, laute:ruck.map(q=>q.n).join(''), leisesterEinsatz:Math.min(...ruck.map(q=>q.min)), ende:Math.max(...ruck.map(q=>Math.abs(q.ende-q.soll))).toFixed(2)}); }
   return out; });
 r.sort((a,b)=>b.hoehe-a.hoehe).forEach(q=>console.log(JSON.stringify(q)));
 const med=a=>a.slice().sort((x,y)=>x-y)[a.length>>1]; let ok=!errs.length && r.length>0; r.forEach((q,i)=>{ if (q.aufnahmen.includes('+') || q.tempo[0]!==q.tempo[1] || Math.max(...q.hz)/Math.min(...q.hz)>1.2) ok=false; if (i && med(q.hz)<med(r[i-1].hz)-10) ok=false; });
 console.log(ok?'OK':'FEHLER','Seitenfehler:',errs.slice(0,3)); await b.close(); process.exit(ok?0:1); })().catch(e=>{ console.error(e); process.exit(1); });
