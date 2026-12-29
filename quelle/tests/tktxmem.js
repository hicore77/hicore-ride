// 0.37.0 Versuch Texturkompression: Wie viel Grafikspeicher würden komprimierte Texturen (KTX2/Basis -> ASTC/ETC2/BC) sparen?
// Lädt eine Welt (Standard Zittau am Olbersdorfer See, Kamera V0 wie tzan/tgfx), sammelt alle Texturen der Szene und schätzt je Textur:
//  - jetzt: Breite*Höhe*4 Byte (bzw. 1 Byte bei R8/Rot-Format, 16/8 bei Float/Half) * 1,33 mit Mipmaps
//  - komprimiert: 1 Byte/px (ASTC 4x4, ETC2 RGBA, BC7) oder 0,5 Byte/px (ETC2 RGB/BC1 ohne Alpha, nur ETC1S-Quelle)
//  - Herkunft (aus dem Aufrufstapel beim Anlegen): direkt aus Datei (Foto/GLB) = offline umwandelbar; zur Laufzeit gemalt/gemischt = nur mit Umbau
//    (Atlas vorab bauen) oder gar nicht (Masken, Bildatlas der Bäume, Datentexturen).
// Aufruf: W=zittau V0='[2453,-4700,5,2480,-4675]' GFX=0.5 node tktxmem.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const WG=!!process.env.WGPU; const b=await chromium.launch(WG?{channel:'chromium', args:['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--enable-features=Vulkan']}:{args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});   /* WGPU=1: echter WebGPU-Pfad (SwiftShader, kann ASTC) */
 const ctx=await b.newContext(Object.assign({viewport:{width:+(process.env.VW||800),height:+(process.env.VH||450)}}, process.env.IPAD?{userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}:{}));   /* IPAD=1: wie am iPad (IS_MOBILE: Autos/Züge 1024 px, Pixelverhältnis 1) */ await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,300)));
 const gfx=process.env.GFX||'0.5';
 await p.addInitScript((g)=>{ try{ localStorage.setItem('hicoreRide.gfx',JSON.stringify(g)); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){}
   /* Herkunft jeder Textur merken: Konstruktoren von THREE beim Setzen von window.THREE umwickeln */
   let T0; Object.defineProperty(window,'THREE',{configurable:true, get(){ return T0; }, set(v){ T0=v; try{ ['Texture','CanvasTexture','DataTexture','CompressedTexture'].forEach(n=>{ const O=v[n]; if (!O) return; const W=class extends O{ constructor(...a){ super(...a); const s=(new Error().stack||'').split('\n').slice(2,9).map(l=>(l.match(/at (?:new )?([\w$.]+)/)||[])[1]).filter(x=>x&&!/^(Object|Array|Promise|new|Function|Module)/.test(x)); this.userData._src=s.slice(0,4).join('<'); } }; v[n]=W; }); const R0=v.WebGPURenderer; if (R0) v.WebGPURenderer=class extends R0{ constructor(...a){ super(...a); const I=this.info, c=I.createTexture.bind(I), d=I.destroyTexture.bind(I); window.__TX=new Map(); I.createTexture=t=>{ c(t); window.__TX.set(t, I.memoryMap.get(t)||0); }; I.destroyTexture=t=>{ window.__TX.delete(t); d(t); }; } }; }catch(e){ console.warn('wrap',e); } } });
 }, gfx);
 if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html'+(WG?'?x=1':'?gl=1')+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000}); const tProps=await p.evaluate(async()=>{ const t0=performance.now(); await (window.PROPS_READY||0); await (window.KZ_READY||0); return [Math.round(performance.now()), Math.round(performance.now()-t0)]; });
 const W=process.env.W||'zittau';
 await p.evaluate(([w,bk])=>{ selWorld=w; $('bots').value='0'; BIKE=bk; ATMO.wx='sonne'; ATMO.sn='keine'; ATMO.tod='mittag'; ATMO.apply(); $('bSim').click(); },[W,process.env.BIKE||'road']); const tS0=Date.now(); await p.waitForFunction(()=>S.running,null,{timeout:1500000}); const tStart=Date.now()-tS0; await p.evaluate(([a,b,c])=>{ window.__LT={propsBereitMs:a, propsWarteMs:b, weltStartMs:c, geladen:window.LOADT?{welt:Math.round(LOADT.b), shader:Math.round(LOADT.c||0), vorb:Math.round(LOADT.v||0), bild:Math.round(LOADT.w||0)}:null}; },[tProps[0],tProps[1],tStart]);
 await p.evaluate(()=>{ TRAFFIC.nextT=1e9; $('simW').value=0; });
 if (W==='zittau'){ const [x,z,h,lx,lz]=JSON.parse(process.env.V0||'[2453,-4700,5,2480,-4675]');
   await p.evaluate(([x,z,h,lx,lz])=>{ window._camFix=[x,terrainH(x,z)+h,z,lx,terrainH(lx,lz),lz]; },[x,z,h,lx,lz]);
   try{ await p.evaluate(([x,z])=>kcWait([{x,z}],700,240000),[x,z]); }catch(e){ console.log('kcWait', String(e).slice(0,100)); } }
 await p.waitForTimeout(+(process.env.WAIT||40)*1000);
 const r=await p.evaluate(()=>{ const seen=new Set(), rows=[];
   const add=(t,owner)=>{ if (!t || !t.isTexture || seen.has(t) || t.isRenderTargetTexture) return; seen.add(t); const im=t.image||{}; let w=im.width||0, h=im.height||0, d=1; if (t.isDataArrayTexture||t.isData3DTexture) d=im.depth||1;
     const red=t.format===THREE.RedFormat||t.format===THREE.AlphaFormat||t.format===THREE.LuminanceFormat, rg=t.format===THREE.RGFormat; const bpc=(t.type===THREE.FloatType?4:t.type===THREE.HalfFloatType?2:1);
     const mip=(t.generateMipmaps!==false && t.minFilter!==THREE.LinearFilter && t.minFilter!==THREE.NearestFilter)?4/3:1;
     let now=w*h*d*(red?1:rg?2:4)*bpc*mip; if (t.isCompressedTexture && t.mipmaps && t.mipmaps.length) now=t.mipmaps.reduce((a,m)=>a+(m.data?m.data.byteLength:0),0);   /* 0.39.0: komprimiert = echte Bytes */
     const src=t.userData&&t.userData._src||'', isImg=(typeof HTMLImageElement!=='undefined'&&im instanceof HTMLImageElement)||(typeof ImageBitmap!=='undefined'&&im instanceof ImageBitmap);
     const isData=!!(t.isDataTexture||t.isDataArrayTexture||t.isData3DTexture||im.data), isCv=(typeof HTMLCanvasElement!=='undefined'&&im instanceof HTMLCanvasElement)||(typeof OffscreenCanvas!=='undefined'&&im instanceof OffscreenCanvas);
     let kind; if (t.isCompressedTexture) kind='schon komprimiert'; else if (isData||bpc>1||red||rg) kind='Daten/Maske'; else if (isImg) kind='Datei (Bild/GLB)'; else if (/photoTex/.test(src)) kind='Foto 1:1 (photoTex)'; else if (isCv) kind='Leinwand (gemalt/Atlas)'; else kind='sonst';
     /* Alpha geschätzt: Materialien mit transparent/alphaTest, sonst ohne */
     const alpha=!!(owner && (owner.transparent || owner.alphaTest>0 || owner.alphaMap===t));
     const comp=(kind==='Daten/Maske')?now:w*h*d*(alpha?1:1)*mip;   /* ASTC 4x4 / BC7 / ETC2-RGBA: 1 B/px; konservativ ohne 0,5-B-Formate */
     const comp5=(kind==='Daten/Maske')?now:w*h*d*(alpha?1:0.5)*mip; /* ETC1S -> ETC2 RGB/BC1 für Texturen ohne Alpha */
     rows.push({n:String(t.name||(im.src||'').split('/').pop()||'').slice(0,28), w, h, kind, src:src.slice(0,70), alpha, now, comp, comp5, on:(owner&&owner.__on)||''}); };
   scene.traverse(o=>{ let q=o, nm=''; while(q && !nm){ nm=q.name; q=q.parent; } const ms=o.material?(Array.isArray(o.material)?o.material:[o.material]):[];
     ms.forEach(m=>{ m.__on=nm; for (const k in m){ const v=m[k]; if (v && v.isTexture) add(v,m); } const fx=m.userData; if (fx) try{ JSON.stringify(fx,(kk,v)=>{ if (v && v.isTexture){ add(v,m); return 0; } if (v && (v.isNode||v.isObject3D)) return 0; return v; }); }catch(e){} }); });
   const MB=x=>+(x/1048576).toFixed(1); const by={}; rows.forEach(r=>{ const k=r.kind; by[k]=by[k]||{n:0,now:0,comp:0,comp5:0}; by[k].n++; by[k].now+=r.now; by[k].comp+=r.comp; by[k].comp5+=r.comp5; });
   Object.values(by).forEach(v=>{ v.now=MB(v.now); v.comp=MB(v.comp); v.comp5=MB(v.comp5); });
   /* Texturen auf der GPU, die nicht an Materialien der Szene hängen (Renderziele, Knoten-Texturen, Reste) */
   const off={}; let offB=0; if (window.__TX) window.__TX.forEach((sz,t)=>{ if (seen.has(t)) return; const im=t.image||{}; const k=(t.isRenderTargetTexture?'RT ':t.isDepthTexture?'Tiefe ':'')+(t.constructor&&t.constructor.name||'')+' '+(im.width||0)+'x'+(im.height||0)+(im.depth>1?'x'+im.depth:'')+' {'+String(t.userData&&t.userData._src||t.name||'').slice(0,60)+'}'; off[k]=(off[k]||0)+sz; offB+=sz; });
   const tot=rows.reduce((a,r)=>a+r.now,0); const ri=renderer.info.memory;
   /* 0.39.0: three zählt komprimierte Texturen falsch -> Summe aller hochgeladenen Texturen selbst rechnen */
   let gpuB=0, kzN=0, kzB=0; if (window.__TX) window.__TX.forEach((sz,t)=>{ if (t.isCompressedTexture && t.mipmaps && t.mipmaps.length){ const b=t.mipmaps.reduce((a,m)=>a+(m.data?m.data.byteLength:0),0); gpuB+=b; kzN++; kzB+=b; } else gpuB+=sz; });
   const kz=(typeof KZ!=='undefined')?{on:KZ.on, want:KZ.want, n:KZ.n, MB:MB(KZ.bytes), rawMB:MB(KZ.raw), dateienMB:MB(KZ.kb*1024), fmt:KZ.fmt, fb:KZ.fb, err:KZ.err, initMs:Math.round(KZ.ms.init), tcMs:Math.round(KZ.ms.tc), fertigS:+((KZ.t1-KZ.t0)/1000).toFixed(2), tsc:Math.round(KTXV.ms.script+KTXV.ms.init)}:null;
   const grp={}; rows.forEach(r=>{ const k=r.kind[0]+' '+r.w+'x'+r.h+' {'+r.src.split('<').slice(0,2).join('<')+'}'; grp[k]=grp[k]||[0,0]; grp[k][0]++; grp[k][1]+=r.now; });
   return {gruppen:Object.entries(grp).filter(e=>e[1][0]>1).sort((a,b)=>b[1][1]-a[1][1]).slice(0,25).map(([k,v])=>v[0]+'x '+MB(v[1])+' MB '+k), offSceneMB:MB(offB), offScene:Object.entries(off).sort((a,b)=>b[1]-a[1]).slice(0,30).map(([k,v])=>MB(v)+' MB '+k), n:rows.length, nowMB:MB(tot), infoTexMB:MB(ri.texturesSize||0), infoTotalMB:MB(ri.total||0), gpuTexMB:MB(gpuB), komprimiert:{n:kzN, MB:MB(kzB)}, kz, load:window.__LT||null, rk:(typeof RK!=='undefined')?RK.log.slice(0,6):null, by,
     top:rows.sort((a,b)=>b.now-a.now).slice(0,+(window.__TOP||45)).map(r=>MB(r.now)+' MB '+r.kind+' '+r.w+'x'+r.h+(r.alpha?' A':'')+' '+r.n+' {'+r.src+'} @'+r.on.slice(0,24))}; });
 console.log(JSON.stringify(r,null,1));
 try{ console.log('VERS', JSON.stringify(await p.evaluate(()=>({info:versInfo(), ktx:VERS.ktx, gter:VERS.gter, mode:KTXV.mode, n:KTXV.n, files:KTXV.files, kb:Math.round(KTXV.kb), mb:+(KTXV.bytes/1048576).toFixed(1), raw:+(KTXV.raw/1048576).toFixed(1), ms:KTXV.ms, err:KTXV.err, used:[...KTXV.used], unused:Object.keys(KTXV.tex).filter(k=>!KTXV.used.has(k)), fein:!!(GT.mat&&GT.mat.userData.feinT), load:window.LOADT||null})))); }catch(e){ console.log('VERS Fehler',String(e).slice(0,200)); }
 { const u={}; errs.forEach(e=>u[e]=(u[e]||0)+1); console.log(Object.entries(u).slice(0,10).map(([k,v])=>v+'x '+k).join('\n')||'keine Seitenfehler'); } await b.close(); })();
