// 0.153.0 Speicheranstieg auf langer Fahrt: Stichproben-Heapprofil nur über den mittleren Teil einer Kamerafahrt (Zittau → B178 → Löbau → Görlitz), nach GC.
// Was hier lebt, ist während der Fahrt angelegt und nicht wieder freigegeben worden. Aufruf: [PRE=…] [A=12] [B=55] TOP=40 node tleak.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--js-flags=--expose-gc','--enable-precise-memory-info']});
 const ctx=await b.newContext({viewport:{width:1180,height:682}}); await serve(ctx); const p=await ctx.newPage();
 await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },'0.7');
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ START_PICK={x:3941,z:-5778,n:'Leck'}; selWorld='zittau'; $('bots').value='0'; BIKE='road'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 await p.evaluate(()=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; });
 const W=process.env.LEAKW?JSON.parse(process.env.LEAKW):[[3941,-5778],[557,-12939],[-3718,-20797],[-5150,-27726],[2000,-31000],[10000,-33000],[17430,-34250]]; const pts=[];
 for (let s=1;s<W.length;s++){ const [ax,az]=W[s-1],[bx,bz]=W[s], L=Math.hypot(bx-ax,bz-az), n=Math.max(1,Math.round(L/1500)); for (let i=(s===1?0:1);i<=n;i++) pts.push([ax+(bx-ax)*i/n, az+(bz-az)*i/n]); }
 const A=+(process.env.A||8), B=+(process.env.B||40); const cdp=await ctx.newCDPSession(p); await cdp.send('HeapProfiler.enable');
 const heapGC=async()=>p.evaluate(async()=>{ for (let g=0;g<2;g++){ gc(); await new Promise(r=>setTimeout(r,100)); } return Math.round(performance.memory.usedJSHeapSize/1e6); });
 let h0=0; const fs=require('fs');
 const snap=async f=>{ const w=fs.createWriteStream(f); const on=e=>w.write(e.chunk); cdp.on('HeapProfiler.addHeapSnapshotChunk',on); await cdp.send('HeapProfiler.takeHeapSnapshot',{reportProgress:false}); cdp.off('HeapProfiler.addHeapSnapshotChunk',on); await new Promise(r=>w.end(r)); console.error('Abbild',f,fs.statSync(f).size); };
 for (let k=0;k<Math.min(B,pts.length);k++){ if (k===A){ h0=await heapGC(); if (process.env.SNAP) await snap(process.env.SNAP+'_a.heapsnapshot'); else await cdp.send('HeapProfiler.startSampling',{samplingInterval:16384}); }
   await p.evaluate(async([x,z,nx,nz])=>{ const dx=nx-x, dz=nz-z, l=Math.hypot(dx,dz)||1, y=gdemH(x,z); window.camAbs=[x,y+3,z,x+dx/l*50,y+1,z+dz/l*50]; const f0=FRC, t0=performance.now(); while ((FRC<f0+25 || GT.job || (GT.wk||'')) && performance.now()-t0<12000) await new Promise(r=>setTimeout(r,200)); }, [pts[k][0],pts[k][1],pts[Math.min(k+1,pts.length-1)][0],pts[Math.min(k+1,pts.length-1)][1]]);
   if (k%5===0) console.error('punkt',k,'heap',await heapGC()); }
 const h1=await heapGC(); if (process.env.SNAP){ await snap(process.env.SNAP+'_b.heapsnapshot'); console.log('Heap',h0,'->',h1); await b.close(); return; } const {profile}=await cdp.send('HeapProfiler.stopSampling');
 const self=new Map(), tot=new Map(); const key=n=>(n.callFrame.functionName||'(anonym)')+':'+(n.callFrame.lineNumber+1);
 (function w(n){ const k=key(n); self.set(k,(self.get(k)||0)+n.selfSize); for (const c of n.children||[]) w(c); })(profile.head);
 (function rec(n,anc){ const k=key(n); let s=n.selfSize; const a2=new Set([...anc,k]); for (const c of n.children||[]) s+=rec(c,a2); if (!anc.has(k)) tot.set(k,(tot.get(k)||0)+s); return s; })(profile.head,new Set());
 const top=+(process.env.TOP||40), f=m=>[...m.entries()].sort((a,b)=>b[1]-a[1]).slice(0,top).map(e=>'  '+(e[1]/1e6).toFixed(1)+' MB  '+e[0]);
 console.log('Heap', h0, '->', h1, 'MB über Punkte', A, 'bis', B); console.log('== Gesamt =='); console.log(f(tot).join('\n')); console.log('== Eigen =='); console.log(f(self).join('\n')); await b.close(); })();
