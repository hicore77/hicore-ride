// 0.143.0 (Aufruf aus quelle/: node werkzeuge/rbfein.js gpu/src.html [120], braucht acorn; nach neuen Bauten in RB_GEN wieder laufen lassen, vorhandene yield bleiben): in RB_GEN feinere Zeitscheiben: yield vor jeder größeren Anweisung in Bau-Blöcken (nicht in Schleifen, nicht in verschachtelten Funktionen)
const acorn=require('acorn'); const fs=require('fs'); const P=process.argv[2]; let s=fs.readFileSync(P,'utf8');
const h='function* RB_GEN(TH, only, ext){'; const i0=s.indexOf(h); if (i0<0||s.indexOf(h,i0+1)>=0) throw new Error('kopf');
const e=s.indexOf('\n/* 0.141.0: Ring-/Wahrzeichen-Bauten', i0); if (e<0) throw new Error('ende'); const src=s.slice(i0,e);
const fn=acorn.parse(src,{ecmaVersion:2022}).body[0]; const ins=[]; const txt=n=>src.slice(n.start,n.end); const MIN=+(process.argv[3]||120);
const isY=st=>st && st.type==='ExpressionStatement' && st.expression.type==='YieldExpression';
function walk(node, inBau, inLoop){ if (!node || typeof node.type!=='string') return;
  if (node!==fn && /Function/.test(node.type)) return;
  if (/^(For|ForIn|ForOf|While|DoWhile)Statement$/.test(node.type)) inLoop=true;
  if (node.type==='IfStatement' && /\bonly\b/.test(txt(node.test))) { walk(node.test,inBau,inLoop); walk(node.consequent,true,inLoop); if (node.alternate) walk(node.alternate,inBau,inLoop); return; }
  if (node.type==='BlockStatement' && inBau && !inLoop){ node.body.forEach((st,i)=>{ if (isY(st) || isY(node.body[i-1]) || i===0 && false) return; if (st.end-st.start<MIN) return; if (st.type==='BlockStatement' || st.type==='IfStatement') return; ins.push(st.start); }); }
  for (const k in node){ if (k==='type'||k==='start'||k==='end') continue; const v=node[k]; if (Array.isArray(v)) v.forEach(c=>walk(c,inBau,inLoop)); else if (v && typeof v.type==='string') walk(v,inBau,inLoop); } }
walk(fn.body,false,false);
ins.sort((a,b)=>b-a); let out=src; for (const p of ins) out=out.slice(0,p)+'yield; '+out.slice(p);
acorn.parse(out,{ecmaVersion:2022}); s=s.slice(0,i0)+out+s.slice(e); fs.writeFileSync(P,s); console.log('yield eingefügt:', ins.length);
