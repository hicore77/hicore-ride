// 0.137.0 Ladeumbau Schritt 2: Prüfsummen über alles, was vorberechnet bzw. schneller gerechnet wird. Alt und neu müssen gleich sein.
// W=zittau AFTER=tnetpre_snip.js node tstartprobe.js ; alt: PRE='window.OLD_ZWGROW=1;window.OLD_NETPRE=1'
(()=>{ let h=0x811c9dc5; const f64=new Float64Array(1), u32=new Uint32Array(f64.buffer); const num=v=>{ f64[0]=v; h^=u32[0]; h=Math.imul(h,16777619)>>>0; h^=u32[1]; h=Math.imul(h,16777619)>>>0; };
 const str=s=>{ s=String(s); for (let i=0;i<s.length;i++){ h^=s.charCodeAt(i); h=Math.imul(h,16777619)>>>0; } num(s.length); };
 const val=v=>{ if (v===undefined) str('U'); else if (v===null) str('N'); else if (typeof v==='number') num(v); else if (typeof v==='boolean') str(v?'T':'F'); else if (typeof v==='string') str(v);
   else if (ArrayBuffer.isView(v)){ str(v.constructor.name); for (let i=0;i<v.length;i++) num(v[i]); } else if (Array.isArray(v)){ str('A'+v.length); v.forEach(val); }
   else if (v && v.isVector3){ num(v.x); num(v.y); num(v.z); } else if (typeof v==='object'){ str('O'); } };
 const hz=()=>{ const r=h>>>0; h=0x811c9dc5; return r.toString(16); }; const out={}, T0=performance.now();
 for (const g of ['lab','lvl','dep','near','sf','lx']){ const G=ZW[g]; for (let k=0;k<ZW.W*ZW.H;k++) num(G.g(k)); out['zw_'+g]=hz(); }
 val([ZW.nL,ZW.nR,JSON.stringify(ZW.ex)]); const ws=[...ZW.ws.entries()]; ws.forEach(([k,l])=>{ str(k); val(l); }); out.zw_rest=hz();
 const R=GN.rg; out.nN=R.nodes.length; out.nE=R.edges.length;
 R.nodes.forEach(n=>{ val(n.x); val(n.z); val(n.y); val(n.road); }); out.rg_nodes=hz();
 const EK=['k','a','b','c','nm','w','len','ref','street','ow','lanes','dup','kind','src','i0','i1','sf','tt','inf','br','wid','stS0','stS1','nv','pv'];
 R.edges.forEach(E=>{ EK.forEach(k=>val(E[k])); val(E.xz); if (E.st) num(STAIRS.indexOf(E.st)); }); out.rg_edges=hz();
 R.edges.forEach(E=>{ if (E.kind==='r') val(E.P); }); out.rg_roadP=hz();
 const shared=R.edges.reduce((s,E)=>{ if (E.kind!=='r' || !R.split[E.src]) return s; return s+(E.P[0]===R.edges[R.split[E.src][0]].P[0]?1:0); },0); out.splitSharedFirst=shared;
 Object.keys(R.split).forEach(k=>{ str(k); val(R.split[k]); }); out.rg_split=hz();
 [...R.roots.entries()].forEach(([k,l])=>{ str(k); l.forEach(r=>val(r.slice(0,5).concat([r[6]]))); }); out.rg_roots=hz();
 str(JSON.stringify(Object.keys(R.stat).sort().map(k=>[k,R.stat[k]]).filter(e=>e[0]!=='ms'))); out.rg_stat=hz();
 ['adjR','adjS','adjW','adjG'].forEach(a=>R[a].forEach(l=>val(l))); out.rg_adj=hz(); val(R.loop.flat()); out.rg_loop=hz();
 R.edges.forEach(E=>{ if (E.kind!=='r') val(E.P); }); out.rg_wayP=hz();
 if (window.STAIRS) STAIRS.forEach(T=>{ ['y0','y1','s0','s1','nv','R','h','up'].forEach(k=>val(T[k])); }); out.stairs=hz();
 [...SIDE_IDX.entries()].forEach(([k,l])=>{ str(k); l.forEach(o=>{ val(o.P.flat()); val(o.w); val(o.sf); val(o.ly); val(o.rut); val(o.fine); }); }); out.side=hz();
 [...WAYS_H.entries()].forEach(([k,l])=>{ str(k); val(l); }); out.waysH=hz();
 if (typeof MK85J!=="undefined" && MK85J){ MK85J.J.list.forEach(p=>{ val(p.ring.flat()); val(p.bb); p.arms.forEach(a=>val([a.e,a.end,a.d,a.ri,a.ux,a.uz,a.tx,a.tz])); }); out.mk85=hz(); }
 if (typeof JP!=="undefined" && JP && JP.polys){ JP.polys.forEach(p=>{ val(p.ring.flat()); }); out.jp=hz(); }
 out.pre=(typeof NETPRE!=="undefined")?NETPRE.info():'-'; out.msHash=Math.round(performance.now()-T0); return out; })()
