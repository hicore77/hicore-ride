// 0.209.0 Dreiländereck Ampeln/Schilder: Zahlen für die Region (außerhalb des Zittau-Rechtecks) gegen Zittau.
// Ampeln: Anlagen, Zufahrten, Bericht je OSM-Punkt (an/aus mit Grund). Schilder: Tafeln, Zeichen, Ortstafeln; die erst beim Kachelbau gestellten Regionsschilder
// werden hier alle aufgelöst (res) und auf Fahrbahn/Kreuzungsfläche geprüft. Vorfahrtzeichen an Knoten (yldSigns). Zeiten gnSigns/ampBuild.
// OUT=datei.json schreibt Listen (Ampelbericht, Tafeln, Ortstafeln). Alt: PRE='window.OLD_RGSCH=1'
const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270}}); await require("./serve")(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE '+e.message));
 p.on('console',m=>{ const t=m.text(); if (/schild|ampel|vorfahrt|Fehler/i.test(t)) console.log('LOG '+t.slice(0,300)); });
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(()=>{ selWorld='zittau'; buildWorld(WORLDS.find(w=>w.id==='zittau')); builtWorld='zittau'; $('bSim').click(); });
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 await p.waitForTimeout(3000);
 const r=await p.evaluate(()=>{ const o={rg:rgOn(), rgsch:rgSchOn(), heap:Math.round(performance.memory.usedJSHeapSize/1e6)}; const inZ=(x,z)=>rgInZ(x,z);
   /* Ampeln neu bauen und messen */
   const g=new THREE.Group(); let t0=performance.now(); ampBuild(g); o.ampMs=Math.round(performance.now()-t0);
   const IR=AMP.inst.filter(I=>!inZ(I.x,I.z)), IZ=AMP.inst.filter(I=>inZ(I.x,I.z));
   o.amp={anlagen:AMP.inst.length, zittau:IZ.length, region:IR.length, regionKreuzung:IR.filter(I=>I.kind==='k').length, regionFuss:IR.filter(I=>I.kind==='f').length, zufahrtenRegion:IR.reduce((a,I)=>a+I.ap.length,0), lampenFelder:(AMP.lamps&&AMP.lamps.ims||[]).length, meshes:g.children[0]?g.children[0].children.length:0};
   const RR=AMP.rep.filter(q=>!inZ(q.x,q.z)); o.ampRep={punkte:RR.length, an:RR.filter(q=>q.st==='an').length, aus:RR.filter(q=>q.st==='aus').length, gruende:{}}; RR.filter(q=>q.st==='aus').forEach(q=>{ o.ampRep.gruende[q.why]=(o.ampRep.gruende[q.why]||0)+1; });
   o.ampListe=RR.map(q=>[q.id, Math.round(q.x), Math.round(q.z), q.k, q.st, q.why||('Anlage '+q.inst)]);
   /* Schilder */
   const d=gnData(); d.signs=null; d.sch=null; t0=performance.now(); const st=gnSigns(); o.signMs=Math.round(performance.now()-t0); o.stat=d.schStat; o.schMs=d.schMs;
   const onRoad=(x,z,m)=>{ const q=zoPath(x,z,25); return q.d<q.w+m; }, onJp=(x,z)=>!!(JP&&jpLook(x,z,0.2));
   let res=0, weg=0; t0=performance.now(); st.forEach(s=>{ if (s.res){ const ok=s.res(); s.res=null; s.dead=!ok; res++; if (!ok) weg++; } }); o.resMs=Math.round(performance.now()-t0); o.res={n:res, weg};
   const live=st.filter(s=>!s.dead), R=live.filter(s=>!inZ(s.x0!==undefined?s.x0:s.x, s.z0!==undefined?s.z0:s.z)), Z=live.filter(s=>!R.includes(s));
   const cnt=L=>{ const c={}; L.forEach(s=>c[s.t]=(c[s.t]||0)+1); return c; }; o.n={zittau:cnt(Z), region:cnt(R)};
   const T=R.filter(s=>s.t==='tw'), V=R.filter(s=>s.t==='vz'), O=R.filter(s=>s.t==='ort');
   o.tafel={n:T.length, aufFahrbahn:T.filter(s=>onRoad(s.x,s.z,0.3)).length, aufFlaeche:T.filter(s=>onJp(s.x,s.z)).length, blau:T.filter(s=>s.land).length,
     falschRum:T.filter(s=>{ const N=d.nodes[s.node], fx=-Math.sin(s.rot), fz=-Math.cos(s.rot); return (N.x-s.x)*fx+(N.z-s.z)*fz<0; }).length};
   o.zeichen={n:V.length, aufFahrbahn:V.filter(s=>onRoad(s.x,s.z,0.1)).length, aufFlaeche:V.filter(s=>onJp(s.x,s.z)).length, arten:{}}; V.forEach(s=>{ const k=s.cs.map(c=>c.z+(c.v?'['+c.v+']':'')).join('+'); o.zeichen.arten[k]=(o.zeichen.arten[k]||0)+1; });
   let far=0; V.forEach(s=>{ if (Math.hypot(s.x-s.x0,s.z-s.z0)>9) far++; }); o.zeichen.weiterAls9m=far;
   o.ort={n:O.length, aufFahrbahn:O.filter(s=>onRoad(s.x,s.z,0.1)).length, sorbisch:O.filter(s=>s.sorb).length, weiss:O.filter(s=>s.cz).length, bautzen:O.filter(s=>s.kr==='Kreis Bautzen').length, mitNaechstem:O.filter(s=>s.next).length};
   YLD._sg=null; t0=performance.now(); const M=yldSigns(); o.vorfahrt={ms:Math.round(performance.now()-t0), zuordnung:YLD.sgStat, regionKnoten:[...M.keys()].filter(k=>{ const n=d.nodes? null:null; return true; }).length};
   o.tafelListe=T.map(s=>[Math.round(s.x),Math.round(s.z),s.node,s.land||'',s.blocks.map(b=>b.a+': '+b.rows.map(r=>r.n+(r.km!=null?' '+r.km:'')).join(', ')).join(' | ')]);
   o.zListe=Z.filter(s=>s.t==='tw').map(s=>[Math.round(s.x),Math.round(s.z),s.node,s.blocks.map(b=>b.a+': '+b.rows.map(r=>r.n+(r.km!=null?' '+r.km:'')).join(', ')).join(' | ')]);
   o.ortListe=O.map(s=>[Math.round(s.x),Math.round(s.z),s.name,s.sorb||'',s.kr,s.next?s.next.name+' '+Math.round(s.next.km):'']);
   o.heap2=Math.round(performance.memory.usedJSHeapSize/1e6); return o; });
 if (process.env.OUT) fs.writeFileSync(process.env.OUT,JSON.stringify(r,null,1)); const {ampListe,tafelListe,ortListe,zListe,...k}=r; console.log(JSON.stringify(k,null,1)); await b.close(); })();
