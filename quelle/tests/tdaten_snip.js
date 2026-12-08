// Grobe CPU-Datenmenge je globalem Objekt (Typed Arrays + Zahlen/Strings in Arrays, geteilte Objekte nur einmal gezählt, ohne three-Objekte).
// Aufruf in sitzung.js nach BEREIT: cp tdaten_snip.js /tmp/sess/in/d.js
(()=>{ const names='NET GN GT KC TERR TRAFFIC SIDE_IDX JP JPS MK85 MK85J ZO ZOG ZW ZF ZSB AMP ZG_AMP ZG_AMP2 SBR UF WA_STR HW IMP RD RDG RDMAP RDZ BM MM MINI SEG LU WAYS_ON SIGS STAIR DATA HULLC LANDMARKS VILL ZGP ZPK SCH_SHOW YLD GTX GTW DLC WMAP SEE'.split(' ');
 const seen=new WeakSet(); let budget=6e6;
 const size=(v,d)=>{ if (v==null) return 0; const t=typeof v; if (t==='number') return 8; if (t==='string') return 2*v.length+16; if (t!=='object'||budget--<0) return 0; if (seen.has(v)) return 0; seen.add(v);
   if (v.isObject3D||v.isMaterial||v.isTexture||v.isBufferGeometry||v instanceof Node) return 0;
   if (ArrayBuffer.isView(v)) return v.byteLength; if (v instanceof ArrayBuffer) return v.byteLength; let s=16;
   if (v instanceof Map){ for (const [k,x] of v){ s+=size(k,d+1)+size(x,d+1)+16; } return s; } if (v instanceof Set){ for (const x of v) s+=size(x,d+1)+8; return s; }
   if (Array.isArray(v)){ for (let i=0;i<v.length;i++) s+=size(v[i],d+1)+8; return s; } for (const k in v){ let x; try{ x=v[k]; }catch(e){ continue; } if (typeof x==='function') continue; s+=size(x,d+1)+8; } return s; };
 const out={}; for (const n of names){ let v; try{ v=eval(n); }catch(e){ continue; } const b=size(v,0); if (b>200000) out[n]=+(b/1048576).toFixed(2); }
 const w={}; for (const k of Object.keys(window)){ if (!/^(ZG|ZS|DL|DEM|LCD|PARKD|DOPMD)/.test(k)) continue; let v; try{ v=window[k]; }catch(e){ continue; } const b=size(v,0); if (b>200000) w[k]=+(b/1048576).toFixed(2); }
 return {global:Object.entries(out).sort((a,b)=>b[1]-a[1]), roh:Object.entries(w).sort((a,b)=>b[1]-a[1]), mem:performance.memory?+(performance.memory.usedJSHeapSize/1048576).toFixed(0):null}; })()
