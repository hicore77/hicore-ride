(()=>{ const R=NET.cur, D=gnRG(), A=gAdj(D), out=[]; for (let i=0;i<R.ents.length;i++){ const en=R.ents[i]; if (en.r1>+(window.MAXD||4500)) break; if ((A[en.n1]||[]).length<3) continue;
   let p=null; try{ p=gMakePend(R,{i, rd:en.r1, node:en.n1, tag:'t'+i, ah:0}); }catch(e){ out.push('err '+e); continue; } const n=D.nodes[en.n1];
   out.push(Math.round(en.r1)+'m @'+Math.round(n.x)+','+Math.round(n.z)+' deg'+A[en.n1].length+': '+(p?p.opts.map(o=>o.label+'['+(o.name||o.dest||'')+']').join(' | '):'(kein Angebot)')); }
 return {start:[Math.round(posAt(0).x),Math.round(posAt(0).z)], L:Math.round(L), out}; })()
