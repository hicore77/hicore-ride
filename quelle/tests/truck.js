// 0.36.0 Ruckler-Messung: fährt die Strecke Bild für Bild ab (ohne Zeichnen, Software-Rendering wäre zu langsam) und misst je Bild,
// welche Funktion wie lange rechnet und wie viele Bytes zum Hochladen markiert werden (Puffer/Texturen).
// 0.36.1: RND=n zeichnet jedes n-te Bild (langsam, Software) und listet neu entstandene Pipelines; synchron (async false) = Haken beim Zeichnen.
// Aufruf: W=dolo D0=0 KM=4 V=12 node truck.js   (W Welt, D0 Start in m, KM Strecke, V m/s, TOP Anzahl längster Bilder, PRE JS vor dem Laden, GFX Stufe 0..3, BOTS Anzahl Mitfahrer)
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:+(process.env.VW||480),height:+(process.env.VH||270)}}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ if (m.type()==='error') errs.push(m.type()+' '+m.text().slice(0,300)); });
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 const t0=Date.now();
 await p.evaluate(([w,g,bn])=>{ selWorld=w; $('bots').value=bn; BIKE='road'; if (g!=='') { $('gfx').value=g; try{ applyGfx(+g); }catch(e){} } $('bSim').click(); },[process.env.W||'dolo', process.env.GFX||'', process.env.BOTS||'0']);
 await p.waitForFunction(()=>S.running,null,{timeout:1500000});
 console.log('geladen nach', Math.round((Date.now()-t0)/1000),'s, Stufe', await p.evaluate(()=>$('gfx').value+' LITE='+LITE+' MINI='+MINI));
 await p.evaluate(()=>{
  const P=window.PRF={st:[], cur:null, F:[]};
  const lab=()=>P.st.length?P.st[P.st.length-1]:'rest';
  const W=(o,k,l)=>{ const f=o[k]; if (typeof f!=='function' || f.__w) return; const g=function(){ P.st.push(l); const a=performance.now(); try{ return f.apply(this,arguments); } finally{ const d=performance.now()-a; P.st.pop(); if (P.cur){ P.cur.t[l]=(P.cur.t[l]||0)+d; P.cur.c[l]=(P.cur.c[l]||0)+1; } } }; g.__w=1; o[k]=g; };
  for (const k of ['kcTick','gtStep','gtFinishStep','gtMask','gtHouseStep','gtForestRange','gtForestLOD','fvStep','fvFill','updateTreeLOD','dlHoleStep','animateCritters','zoStep','captureWaterEnv','drawProfile','hudStack','netStep','placeRider','animRider','dlFaunaStep','dlWildStep','hikeStep','updateGrassField','stairStep','wayFeelStep','gestStep','zoDecal','zoCamp','zaBatch','placeInstanced','zoMesh','zoSpiel','zoSteg','zoGeo','zoMats','zanLoad','gtSideMesh','stairsMesh','signMerge','buildSign','gtRockMesh','gtFenceMesh','zoBuildGen','lateWarm','lwFar','pbrApply']) W(window,k,k);
  [[ZK,'step','ZK'],[window,'gtStream','gtStream'],[window,'litVis','litVis'],[window,'gtStart','gtStart'],[window,'rgKcApply','rgKcApply'],[TRAFFIC,'step','TRAFFIC'],[ZSB,'step','ZSB'],[ATMO,'update','ATMO'],[LEAVES,'update','LEAVES'],[AMB,'update','AMB'],[RLOD,'step','RLOD'],[MP,'frame','MP'],[CMP,'frame','CMP']].forEach(([o,k,l])=>W(o,k,l));
  /* Hochladen: markierte Bytes je Bild und Verursacher */
  const BA=THREE.BufferAttribute.prototype, d1=Object.getOwnPropertyDescriptor(BA,'needsUpdate');
  Object.defineProperty(BA,'needsUpdate',{configurable:true, set(v){ if (v && P.cur){ let by=0; const ur=this.updateRanges; const bpe=this.array?this.array.BYTES_PER_ELEMENT:4; if (ur && ur.length){ for (const r of ur) by+=r.count*bpe; } else by=this.array?this.array.byteLength:0; const l=lab(); P.cur.u[l]=(P.cur.u[l]||0)+by; } d1.set.call(this,v); }});
  const TX=THREE.Texture.prototype, d2=Object.getOwnPropertyDescriptor(TX,'needsUpdate');
  Object.defineProperty(TX,'needsUpdate',{configurable:true, set(v){ if (v && P.cur){ const im=this.image||{}; const by=im.data?im.data.byteLength:(im.width||0)*(im.height||0)*4; const l='TEX:'+lab(); P.cur.u[l]=(P.cur.u[l]||0)+by; if (window.__STK && l==='TEX:rest' && !(P.stk=P.stk||{})[by]) P.stk[by]=new Error().stack.split('\n').slice(2,6).join(' | '); } d2.set.call(this,v); }});
  /* neue Meshes im Bild (deren Puffer beim ersten Zeichnen hochgeladen werden) */
  const add0=THREE.Object3D.prototype.add; THREE.Object3D.prototype.add=function(...a){ if (P.cur) for (const o of a){ if (!o||!o.traverse) continue; o.traverse(m=>{ const g=m.geometry; if (!g||!g.attributes) return; let by=0; for (const n in g.attributes){ const A=g.attributes[n]; by+=(A.array?A.array.byteLength:0); } if (g.index) by+=g.index.array.byteLength; const l='NEW:'+lab(); P.cur.u[l]=(P.cur.u[l]||0)+by; P.cur.nm=(P.cur.nm||0)+1; }); } return add0.apply(this,a); };
  const fr=window.frame; window.__fr=fr; window.frame=function(){ };   /* rAF-Kette anhalten */
 });
 const D0=+(process.env.D0||0), KM=+(process.env.KM||4), V=+(process.env.V||12), DT=1/30, N=Math.round(KM*1000/V/DT), CH=150;
 await p.evaluate(d=>{ S.dist=d; snapCam=true; TRAFFIC.nextT=TRAFFIC.nextT; },D0);
 // einschwingen: 60 Bilder stehend
 const RND=+(process.env.RND||0);
 if (RND) await p.evaluate(()=>{ const B=renderer.backend, o=B.createRenderPipeline.bind(B); window.__pl=[]; B.createRenderPipeline=function(ro){ try{ const ob=ro.object, m=ro.material; let pth=[], q=ob; while (q && pth.length<4){ pth.push(q.name||q.type); q=q.parent; } __pl.push({f:window.__fi||0, d:Math.round(S.dist), o:pth.join('<'), m:(m.name||'')+':'+m.type, a:Object.keys(ro.geometry.attributes).join(','), i:!!ob.isInstancedMesh, async:!!arguments[1], w:(()=>{ try{ const k=warmKey(ob); return WARMK.has(k)?(LW.pend.has(k)?'läuft':'vorgewärmt'):'neu'; }catch(e){ return '?'; } })()}); }catch(e){} return o.apply(this,arguments); }; });
 const drive=async (n,v)=>p.evaluate(([n,v,DT,RND])=>{ const P=PRF; let now=window.__now||performance.now(); for (let q=0;q<n;q++){ now+=DT*1000; meP.v=v; S.power=v>0?250:0; P.cur={t:{},u:{},c:{},d:S.dist}; const a=performance.now(); const k0=new Set(GT.tiles.keys()); window.__fi=(window.__fi||0)+1; window.__fr(now,!(RND && window.__fi%RND===0)); P.cur.T=performance.now()-a; let ad=0, rm=0; GT.tiles.forEach((t,k)=>{ if (!k0.has(k)) ad++; }); k0.forEach(k=>{ if (!GT.tiles.has(k)) rm++; }); P.add=(P.add||0)+ad; P.rm=(P.rm||0)+rm; P.F.push(P.cur); P.cur=null; } window.__now=now; GFXR.lastF=performance.now(); return S.dist; },[n,v,DT,RND]);
 await drive(60,0); await p.evaluate(()=>{ PRF.F.length=0; });
 let done=0; const tA=Date.now(); while (done<N){ const k=Math.min(CH,N-done); await drive(k,V); done+=k; }
 console.log('Bilder', N, 'in', Math.round((Date.now()-tA)/1000),'s');
 const r=await p.evaluate(top=>{ const F=PRF.F, n=F.length; const sumC={}, sumT={}, maxT={}, sumU={}, maxU={}; let tot=0; const Ts=F.map(f=>f.T).sort((a,b)=>a-b);
  F.forEach(f=>{ tot+=f.T; for (const k in f.c) sumC[k]=(sumC[k]||0)+f.c[k]; for (const k in f.t){ sumT[k]=(sumT[k]||0)+f.t[k]; maxT[k]=Math.max(maxT[k]||0,f.t[k]); } for (const k in f.u){ sumU[k]=(sumU[k]||0)+f.u[k]; maxU[k]=Math.max(maxU[k]||0,f.u[k]); } });
  const r1=x=>Math.round(x*100)/100, MB=x=>Math.round(x/1048576*100)/100;
  const perT=Object.keys(sumT).map(k=>[k, r1(sumT[k]/n), r1(maxT[k]), sumC[k]]).sort((a,b)=>b[2]-a[2]);
  const perU=Object.keys(sumU).map(k=>[k, MB(sumU[k]), MB(maxU[k])]).sort((a,b)=>b[2]-a[2]);
  const q=x=>r1(Ts[Math.min(n-1,Math.floor(n*x))]);
  const big=F.map((f,i)=>({i,f})).filter(o=>o.i>=(window.__SKIP||0)).sort((a,b)=>b.f.T-a.f.T).slice(0,top).map(({i,f})=>({i, d:Math.round(f.d), T:r1(f.T), t:Object.entries(f.t).filter(e=>e[1]>0.5).sort((a,b)=>b[1]-a[1]).slice(0,5).map(e=>e[0]+' '+r1(e[1])).join(', '), u:Object.entries(f.u).filter(e=>e[1]>65536).map(e=>e[0]+' '+MB(e[1])+'MB').join(', ')}));
  const upBig=F.map((f,i)=>({i,d:Math.round(f.d),u:Object.values(f.u).reduce((s,x)=>s+x,0),k:Object.entries(f.u).filter(e=>e[1]>65536).map(e=>e[0]+' '+MB(e[1])).join(', ')})).sort((a,b)=>b.u-a.u).slice(0,top).map(o=>({i:o.i,d:o.d,MB:MB(o.u),k:o.k}));
  const over=th=>F.filter(f=>f.T>th).length;
  return {n, avg:r1(tot/n), p50:q(0.5), p90:q(0.9), p99:q(0.99), max:r1(Ts[n-1]), over8:over(8), over16:over(16), over33:over(33), perT, perU, big, upBig, tiles:GT.tiles.size, stk:PRF.stk, add:PRF.add, rm:PRF.rm, ev:process_ev()}; function process_ev(){ try{ return window.__EV?eval(window.__EV):null; }catch(e){ return String(e); } } }, +(process.env.TOP||15));
 console.log(JSON.stringify({n:r.n, avg:r.avg, p50:r.p50, p90:r.p90, p99:r.p99, max:r.max, over8:r.over8, over16:r.over16, over33:r.over33, tiles:r.tiles, stk:r.stk, add:r.add, rm:r.rm, ev:r.ev}));
 console.log('== Zeit je Funktion [Name, Mittel ms/Bild, Max ms, Aufrufe] =='); r.perT.forEach(x=>console.log('  '+x.join('  ')));
 console.log('== Hochladen [Verursacher, MB gesamt, max MB/Bild] =='); r.perU.forEach(x=>console.log('  '+x.join('  ')));
 console.log('== längste Bilder =='); r.big.forEach(x=>console.log('  '+JSON.stringify(x)));
 console.log('== meiste Upload-Bytes =='); r.upBig.forEach(x=>console.log('  '+JSON.stringify(x)));
 if (RND){ const pl=await p.evaluate(()=>window.__pl); console.log('== neue Pipelines unterwegs:', pl.length, '(async = im Hintergrund übersetzt)'); pl.forEach(x=>console.log('  '+JSON.stringify(x))); }
 console.log(errs.length?errs.slice(0,20).join('\n'):'Fehler: none'); await b.close(); })();
