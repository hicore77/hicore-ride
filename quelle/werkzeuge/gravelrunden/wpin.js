// node wpin.js <wahl.json> <aus.json>: Kantenlisten für wp_snip.js
const fs=require('fs'), R=JSON.parse(fs.readFileSync(process.argv[2])), S=JSON.parse(fs.readFileSync('/tmp/gr/se.json')).se, ST=fs.existsSync('/tmp/gr/start.json')?JSON.parse(fs.readFileSync('/tmp/gr/start.json')):{};
const D=JSON.parse(fs.readFileSync('/tmp/gr/out/dump.json')), E=new Map(D.edges.map(e=>[e[0],e]));
fs.writeFileSync(process.argv[3],JSON.stringify(R.map(o=>{ const ids=[]; for (const [i,d] of o.L){ const s=S[i], ch=s.ch; if (!d) ch.forEach(([k,f])=>ids.push([k,f])); else { const en=[...ch.slice(1).map(x=>x[1]),s.b]; for (let j=ch.length-1;j>=0;j--) ids.push([ch[j][0],en[j]]); } }
  let bad=0; for (let j=0;j<ids.length;j++){ const [k,f]=ids[j], e=E.get(k), t=e[1]===f?e[2]:e[1], n=ids[(j+1)%ids.length][1]; if (t!==n) bad++; } if (bad) console.log(o.g,'Lücken',bad); const g=o.g||('x_'+o.km); return {id:g,ids,st:ST[g]||null}; })));
