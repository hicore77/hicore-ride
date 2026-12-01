// 0.54.0: Kreuzungsflächen offline aus dem Graph-Dump (tjpdump.js) rechnen und Prüfstellen als JSON für werkzeuge/jp_bild.py ausgeben
const fs=require('fs'), {jpBuild}=require('./jp_algo.js');
const R=JSON.parse(fs.readFileSync(process.env.NET||'/tmp/jp_net.json'));
const D={nodes:R.nodes.map(([x,z,y])=>({x,z,y})), adj:R.adj, edges:R.edges.map(E=>Object.assign({},E,{P:E.P.map(([x,z,y])=>({x,y,z}))}))};
const rbAt=(x,z,m)=>R.RB.some(B=>Math.hypot(x-B.x,z-B.z)<B.ro+m);
const t0=Date.now(); const J=jpBuild(D, ni=>rbAt(D.nodes[ni].x,D.nodes[ni].z,2)); console.log('Flächen', J.list.length, 'ms', Date.now()-t0);
const want=[['Klienebergerplatz',['Theaterring','Rosa-Luxemburg','Karl-Liebknecht']],['Theaterring/Schiller/Goethe',['Theaterring','Schiller']],['Töpferberg/Bahnhofstraße',['Töpferberg','Bahnhofstr']],['Dresdner/Töpferberg',['Dresdner','Töpferberg']],['Äußere Weber/Neusalzaer',['Äußere Weber','Neusalzaer']],['Zirkusallee',['Zirkus']],['Friedensstraße',['Friedensstr']]];
const sites=[]; want.forEach(([lab,ns])=>{ let best=-1; D.nodes.forEach((n,ni)=>{ const nm=(D.adj[ni]||[]).map(k=>D.edges[k].nm||'').join(' '); if (ns.every(s=>nm.includes(s)) && (best<0 || D.adj[ni].length>D.adj[best].length)) best=ni; }); if (best>=0) sites.push({lab,ni:best,x:D.nodes[best].x,z:D.nodes[best].z}); else console.log('nicht gefunden',lab); });
if (process.env.XY) process.env.XY.split(';').forEach(s=>{ const [l,x,z]=s.split(','); sites.push({lab:l,x:+x,z:+z}); });
fs.writeFileSync(process.env.OUT||'/tmp/jp_plan.json', JSON.stringify({sites, J:J.list, cut:[...J.cut], edges:R.edges.map(E=>({k:E.k,w:E.w,mk:E.mk,nm:E.nm,P:E.P})), onLoop:R.onLoop, RB:R.RB}));
sites.forEach(s=>console.log(s.lab, s.ni, s.x.toFixed(1), s.z.toFixed(1)));
{ const {jpFaces}=require('./jp_algo.js'); for (const amax of [400,1500]){ const F=jpFaces(D,amax); console.log('Flächen <',amax, F.length, F.map(f=>Math.round(f.area)+'@'+Math.round(f.ring[0][0])+','+Math.round(f.ring[0][2])).join(' ')); }
  const F=jpFaces(D,1500); const pl=JSON.parse(fs.readFileSync(process.env.OUT||'/tmp/jp_plan.json')); pl.F=F; fs.writeFileSync(process.env.OUT||'/tmp/jp_plan.json', JSON.stringify(pl)); }
