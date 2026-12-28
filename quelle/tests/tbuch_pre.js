/* Vorspann für thalt.js mit WG=1 (0.406.0): kleine Leinwand, Zeichenbefehle überspringen, Buchführung von WebKit nachbauen (window.__V) */
Object.defineProperty(window,"devicePixelRatio",{get:()=>window.__DP||0.25});
/* Nachbau der WebKit-Buchführung (Fehler 329399): jede TextureView merkt sich jeden Befehlspuffer, der sie benutzt, bis sie weg ist (Tabelle 8 B je Platz, höchstens halb voll) */
(()=>{ if (typeof GPUDevice==='undefined') return; const V=window.__V={v:new Map(),n:0,cnt:0,gc:0,des:0}; let eid=0;
 const tab=n=>{ let s=8; while (n*2>=s) s*=2; return s*8; }; V.bytes=()=>{ let b=0; V.v.forEach(e=>{ if (e.n) b+=tab(e.n); }); return b; }; V.max=()=>{ let m=0; V.v.forEach(e=>m=Math.max(m,e.n)); return m; };
 const FR=new FinalizationRegistry(h=>{ if (V.v.delete(h)) V.gc++; });
 const cv=GPUTexture.prototype.createView; GPUTexture.prototype.createView=function(){ const r=cv.apply(this,arguments), h=++V.n; r.__e={h,n:0,l:0,t:this.label}; V.v.set(h,r.__e); FR.register(r,h); (this.__vs||(this.__vs=[])).push(h); return r; };
 const dt=GPUTexture.prototype.destroy; GPUTexture.prototype.destroy=function(){ if (this.__vs){ for (const h of this.__vs) if (V.v.delete(h)) V.des++; this.__vs=null; } return dt.call(this); };
 const bg=GPUDevice.prototype.createBindGroup; GPUDevice.prototype.createBindGroup=function(o){ const r=bg.call(this,o); let L=null; for (const e of o.entries){ const q=e.resource&&e.resource.__e; if (q) (L||(L=[])).push(q); } r.__vl=L; return r; };
 const use=(q,id)=>{ if (q.l!==id){ q.l=id; q.n++; V.cnt++; } };
 const ce=GPUDevice.prototype.createCommandEncoder; GPUDevice.prototype.createCommandEncoder=function(){ const r=ce.apply(this,arguments); r.__id=++eid; return r; };
 const br=GPUCommandEncoder.prototype.beginRenderPass; GPUCommandEncoder.prototype.beginRenderPass=function(d){ const p=br.call(this,d); p.__id=this.__id; for (const c of d.colorAttachments||[]) if (c){ if (c.view&&c.view.__e) use(c.view.__e,p.__id); if (c.resolveTarget&&c.resolveTarget.__e) use(c.resolveTarget.__e,p.__id); } const z=d.depthStencilAttachment; if (z&&z.view&&z.view.__e) use(z.view.__e,p.__id); return p; };
 for (const C of [GPURenderPassEncoder,GPUComputePassEncoder]){ const sb=C.prototype.setBindGroup; C.prototype.setBindGroup=function(i,g){ if (g&&g.__vl) for (const q of g.__vl) use(q,this.__id); return sb.apply(this,arguments); }; }
})();
window.__ND=1; (()=>{ const P=window.GPURenderPassEncoder&&GPURenderPassEncoder.prototype; if (!P) return; for (const k of ['draw','drawIndexed','drawIndirect','drawIndexedIndirect']){ const f=P[k]; P[k]=function(){ if (!window.__ND) return f.apply(this,arguments); }; } })();
