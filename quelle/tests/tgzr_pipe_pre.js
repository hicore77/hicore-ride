// 0.428.0 siehe docs/TESTS.md
(()=>{ if (typeof GPUDevice==='undefined') return; const F=window.__PF||{}, P=GPUDevice.prototype, ca=P.createRenderPipelineAsync, cs=P.createRenderPipeline; const Z=window.__PZ={n:0,a:0,s:0,fa:0,fs:0,tx:0,ok:[],bad:[]};
 const kaputt=d=>({label:d.label,layout:d.layout,vertex:{module:d.vertex.module,entryPoint:'gibtsnicht',buffers:d.vertex.buffers},primitive:d.primitive,depthStencil:d.depthStencil,multisample:d.multisample,fragment:d.fragment});
 const zu=l=>{ if (!/^renderPipeline_/.test(l||'') || (F.nur && !new RegExp(F.nur).test(l))) return false; Z.n++; const t=F.n!=null && Z.n>F.n; (t?Z.bad:Z.ok).push(l||''); return t; };
 P.createRenderPipelineAsync=function(d){ Z.a++; if (zu(d.label)){ Z.fa++; return Promise.reject(new Error('Pipeline (nachgestellt) fehlgeschlagen')); } return ca.apply(this,arguments); };
 P.createRenderPipeline=function(d){ Z.s++; if (zu(d.label)){ Z.fs++; return cs.call(this,kaputt(d)); } return cs.apply(this,arguments); };
 if (F.tx!=null){ const Q=GPUQueue.prototype; for (const k of ['writeTexture','copyExternalImageToTexture']){ const f=Q[k]; Q[k]=function(){ if (++Z.tx>F.tx) return; return f.apply(this,arguments); }; } } })();
