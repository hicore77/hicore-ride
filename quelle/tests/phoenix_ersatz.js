// 0.564.0 Nachgebauter Supabase-Realtime-Server (Phoenix-Protokoll 2.0.0) für Playwright: Die echte supabase.js der Seite spricht über page.routeWebSocket mit ihm. Kann Verzögerung, Stau (alles kommt später gesammelt),
// tote Leitung (nichts kommt an, Verbindung bleibt scheinbar offen) und Abbruch (Verbindung zu). Aufruf: const srv=require('./phoenix_ersatz')(); await srv.an(page,'Name');  srv.stau('Name',ms)  srv.tot('Name',ms)  srv.zu('Name')
module.exports=(o={})=>{ const V=o.ms==null?60:o.ms, T=new Map(), P=new Map(), log=[]; let ref=1; const nun=()=>Date.now();
  const top=t=>{ let x=T.get(t); if (!x) T.set(t,x={L:new Map()}); return x; };
  const jb=(b)=>{ const u=new Uint8Array(b), d=new TextDecoder(); let m=7; const [k,jl,rl,tl,el,ml]=u, s=n=>{ const r=d.decode(u.slice(m,m+n)); m+=n; return r; }; if (k!==3) return null; const j=s(jl), r=s(rl), t=s(tl), e=s(el); s(ml); return [j||null,r||null,t,'broadcast',{type:'broadcast',event:e,payload:JSON.parse(d.decode(u.slice(m)))}]; };
  return { log, tab:P, verb:n=>P.get(n)&&!P.get(n).zu,
    async an(page, name){ await page.routeWebSocket(/\/realtime\/v1\/websocket/, ws=>{ const alt=P.get(name)||{}, c={name, ws, frei:0, topics:new Map(), zu:false, tot:alt.tot||0, sperr:alt.sperr||0, n:0}; P.set(name,c); log.push([nun(),name,'verbunden']);
        if (nun()<c.sperr){ c.zu=true; setTimeout(()=>ws.close({code:1011}),20); return; }
        const raus=(m)=>{ const s=JSON.stringify(m); if (c.zu || nun()<c.tot) return; const t=Math.max(nun()+V, c.frei); c.frei=t; setTimeout(()=>{ if (!c.zu && nun()>=c.tot) try{ ws.send(s); }catch(e){} }, Math.max(0,t-nun())); }; c.raus=raus;
        const diff=(t,joins,leaves,ohne)=>{ for (const [q,x] of top(t).L) if (q!==ohne) q.raus([x.jr,null,t,'presence_diff',{joins,leaves}]); };
        c.ab=(grund)=>{ if (c.zu) return; c.zu=true; log.push([nun(),name,'getrennt '+(grund||'')]); for (const [t,x] of c.topics){ top(t).L.delete(c); if (x.meta) diff(t,{},{[x.key]:{metas:[x.meta]}}); } c.topics.clear(); };
        const rein=(m)=>{ const [jr,r,t,ev,p]=m, ok=(resp={})=>raus([jr,r,t,'phx_reply',{status:'ok',response:resp}]); if (c.zu) return; if (t==='phoenix') return ok();
          if (ev==='phx_join'){ const x={jr, key:(p.config&&p.config.presence&&p.config.presence.key)||'k'+(++ref), meta:null}; c.topics.set(t,x); top(t).L.set(c,x); ok({postgres_changes:[]}); const st={}; for (const [,y] of top(t).L) if (y.meta) st[y.key]={metas:[y.meta]}; raus([jr,null,t,'presence_state',st]); return; }
          const x=c.topics.get(t); if (!x) return; if (ev==='phx_leave'){ ok(); c.topics.delete(t); top(t).L.delete(c); if (x.meta) diff(t,{},{[x.key]:{metas:[x.meta]}}); raus([jr,jr,t,'phx_close',{}]); return; }
          if (ev==='presence' && p.event==='track'){ const vor=x.meta; x.meta={...p.payload, phx_ref:'F'+(++ref)}; if (vor) x.meta.phx_ref_prev=vor.phx_ref; ok(); diff(t,{[x.key]:{metas:[x.meta]}}, vor?{[x.key]:{metas:[vor]}}:{}); return; }
          if (ev==='broadcast'){ c.n++; for (const [q,y] of top(t).L) if (q!==c) q.raus([y.jr,null,t,'broadcast',p]); return; } ok(); };
        let ein=0; ws.onMessage(d=>{ if (nun()<c.tot) return; let m=null; try{ m=typeof d==='string'?JSON.parse(d):jb(d); }catch(e){ log.push([nun(),name,'unlesbar '+e.message]); } if (!m) return; const t=Math.max(nun()+V, ein, c.frei0||0); ein=t; setTimeout(()=>{ if (nun()>=c.tot) rein(m); }, Math.max(0,t-nun())); });
        ws.onClose(()=>c.ab('von der Seite')); }); },
    stau(name, ms){ const c=P.get(name); c.frei=c.frei0=nun()+ms; }, tot(name, ms){ const c=P.get(name); c.tot=nun()+ms; }, zu(name, ms){ const c=P.get(name), w=c.ws; c.sperr=ms?nun()+ms:0; c.ab('Abbruch'); w.close({code:1006>3000?1006:1011}).catch(()=>{}); } }; };
