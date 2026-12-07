// 0.78.0 Schilder nach OSM: Tabellenwegweiser je Zufahrt, Verkehrszeichen mit Richtung, Ortstafeln. Zahlen über die ganze Karte Zittau:
// wie viele, stehen sie auf Fahrbahn oder Kreuzungsfläche, rechts der Fahrtrichtung, Gesicht zum Ankommenden. [OUT=liste.json] schreibt alle Tafeln mit Zielen.
// Alt: PRE='window.OLD_SCH78=1'
const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE '+e.message));
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:300000}).catch(()=>{});
 const r=await p.evaluate(()=>{ const d=gnData(); d.signs=null; const t0=performance.now(), st=gnSigns(), o={ms:Math.round(performance.now()-t0), an:schOn(), stat:d.schStat||null, n:{}}; st.forEach(s=>{ o.n[s.t]=(o.n[s.t]||0)+1; });
   const onRoad=(x,z,m)=>{ const g=zoPath(x,z,25); return g.d<g.w+m; }, onJp=(x,z)=>!!(JP&&jpLook(x,z,0.2));
   const T=st.filter(s=>s.t==='tw'), V=st.filter(s=>s.t==='vz'), O=st.filter(s=>s.t==='ort');
   o.tafel={n:T.length, aufFahrbahn:T.filter(s=>onRoad(s.x,s.z,0.3)).length, aufFlaeche:T.filter(s=>onJp(s.x,s.z)).length, zeilen:T.reduce((a,s)=>a+s.blocks.reduce((q,b)=>q+b.rows.length,0),0), ohneKm:T.reduce((a,s)=>a+s.blocks.reduce((q,b)=>q+b.rows.filter(r=>r.km==null).length,0),0), maxZeilen:Math.max(0,...T.map(s=>s.blocks.reduce((q,b)=>q+b.rows.length,0)))};
   /* Tafel steht rechts der Zufahrt und zeigt zum Ankommenden: Kreuzung liegt in Fahrtrichtung hinter der Tafel */
   o.tafel.falschRum=T.filter(s=>{ const N=d.nodes[s.node], fx=-Math.sin(s.rot), fz=-Math.cos(s.rot); return (N.x-s.x)*fx+(N.z-s.z)*fz<0; }).length;
   o.zeichen={n:V.length, aufFahrbahn:V.filter(s=>onRoad(s.x,s.z,0.1)).length, aufFlaeche:V.filter(s=>onJp(s.x,s.z)).length, arten:{}}; V.forEach(s=>{ const k=s.cs.map(c=>c.z+(c.v?'['+c.v+']':'')).join('+'); o.zeichen.arten[k]=(o.zeichen.arten[k]||0)+1; });
   /* rechts der Fahrtrichtung (außer side=left) und Abstand vom OSM-Punkt */
   let li=0, far=0; V.forEach(s=>{ const fx=-Math.sin(s.rot), fz=-Math.cos(s.rot), rx=-fz, rz=fx; if ((s.x-s.x0)*rx+(s.z-s.z0)*rz<0) li++; if (Math.hypot(s.x-s.x0,s.z-s.z0)>9) far++; }); o.zeichen.links=li; o.zeichen.weiterAls9m=far;
   o.ort={n:O.length, aufFahrbahn:O.filter(s=>onRoad(s.x,s.z,0.1)).length, mitNaechstem:O.filter(s=>s.next).length, namen:[...new Set(O.map(s=>s.name))].length};
   o.liste=T.map(s=>[Math.round(s.x),Math.round(s.z),s.node,s.blocks.map(b=>b.a+': '+b.rows.map(r=>r.n+(r.km!=null?' '+r.km:'')).join(', ')).join(' | ')]);
   o.ortListe=O.map(s=>[Math.round(s.x),Math.round(s.z),s.name,s.pre||'',s.next?s.next.name+' '+Math.round(s.next.km):'']);
   return o; });
 if (process.env.OUT) fs.writeFileSync(process.env.OUT,JSON.stringify(r,null,1)); const {liste,ortListe,...k}=r; console.log(JSON.stringify(k)); await b.close(); })();
