(()=>{ window.__ll=()=>{ if (!window.llJob||!LL.job) return 0; const t0=performance.now(); while(!LL.job.next().done); LL.job=null; GURtouch(); return performance.now()-t0; };
 window.__quiet=(n,ms)=>{ const o=POST.gpuRender; POST.gpuRender=()=>{}; const t0=performance.now(); let k=0; try{ while(k<n && performance.now()-t0<(ms||20000)){ __STEP(1); k++; } } finally{ POST.gpuRender=o; } return [k,Math.round(performance.now()-t0)]; };
 window.__go=(d,ms)=>{ __ride(d,2); const a=__quiet(900,ms||9000); __ll(); const b=__quiet(60,2000); __ll(); __STEP(4); return [a,b]; };
 window.__sum=()=>{ const f=l=>[l.length,Math.round(l.reduce((s,x)=>s+(isFinite(x[3])?x[3]:0),0)/1000)], a=__stat(1); return {main:f(a.main),sh:f(a.sh)}; }; return 'ok'; })()
