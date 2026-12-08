// Weltaufbau nach Bauteilen ohne Überschneidung: umhüllt globale Funktionen und zählt Zeit nur für den äußersten umhüllten Aufruf
// (verschachtelte Teile werden zusätzlich als „innen“ gezählt). Aufruf: W=zittau node tbauteile.js   [FN='a,b' zusätzliche Funktionen]
const {chromium}=require('playwright'); const serve=require('./serve');
const L1='dataSwitch propsFor ezLoad ktxPrep buildWorld kcWait gtStream gpuFixInst gpuCompile warmShaders startPreroll'.split(' ');
const L2=('initRoadNet buildRealWorld buildCourse buildLandUse buildRiver buildZgLakes buildZgScenes buildLandmarks buildHochwaldTurm buildOybinFelsen buildHainFelsen buildFencesHedges buildWayBridges buildEdgeDecals buildRoadDecals buildCrossRoads buildVerge buildFauna buildCorridor buildZtMarks buildGrassField planVillages planCross setupTreeLOD gtInit gtxBuild halmeBuild zfInit zfBuild ufInit ufBuild sbrBuild zoInit bsInit bsBuild seePlan seeBuild vlaPlan pbrApply pbrEnv pbrWorldAO addProps gnData gnRG gtSideIdx mk85J zwInit stairInit zgRingBau ampGraph gnLC gnForest waysData gtForest gtBuildTile kcLoad'+(process.env.FN?' '+process.env.FN.replace(/,/g,' '):'')).split(' ');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-precise-memory-info','--js-flags=--expose-gc']});
 const ctx=await b.newContext({viewport:{width:480,height:270},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage();
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000}); await p.evaluate(async()=>{ await (window.PROPS_READY||0); await (window.KZ_READY||0); }); await p.waitForTimeout(3000);
 const miss=await p.evaluate(([l1,l2])=>{ const T=window.__BT={out:{},inn:{},n:{}}; let depth=0; const miss=[];
   const wrap=(n)=>{ const f=window[n]; if (typeof f!=='function'){ miss.push(n); return; } const w=function(){ const t0=performance.now(); depth++; let r; try{ r=f.apply(this,arguments); } finally{ depth--; }
       const fin=()=>{ const dt=performance.now()-t0; T.n[n]=(T.n[n]||0)+1; if (depth===0 && !T._async) T.out[n]=(T.out[n]||0)+dt; else T.inn[n]=(T.inn[n]||0)+dt; };
       if (r && typeof r.then==='function' && l1.includes(n)){ r.then(()=>{ const dt=performance.now()-t0; T.out[n]=(T.out[n]||0)+dt; T.n[n]=(T.n[n]||0)+1; },()=>{}); return r; } fin(); return r; }; window[n]=w; };
   l1.concat(l2).forEach(wrap); try{ gc&&gc(); }catch(e){} T.heap0=performance.memory.usedJSHeapSize; return miss; },[L1,L2]);
 const t0=Date.now(); await p.evaluate(w=>{ selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },process.env.W||'zittau'); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:100});
 await p.waitForTimeout(4000);
 const r=await p.evaluate(()=>{ const T=window.__BT; const R=o=>Object.entries(o).map(([k,v])=>[k,Math.round(v),T.n[k]]).sort((a,b)=>b[1]-a[1]); const h1=performance.memory.usedJSHeapSize; try{ gc&&gc(); }catch(e){} const h2=performance.memory.usedJSHeapSize;
   return {LOADT:Object.fromEntries(Object.entries(window.LOADT||{}).filter(e=>typeof e[1]==='number').map(e=>[e[0],Math.round(e[1])])), out:R(T.out), inn:R(T.inn), heapMenuMB:+(T.heap0/1048576).toFixed(0), heapFahrtMB:+(h2/1048576).toFixed(0), heapVorGcMB:+(h1/1048576).toFixed(0)}; });
 console.log('Wand', Date.now()-t0, 'ms; fehlend', miss.join(',')); console.log(JSON.stringify(r,null,0).replace(/\],\[/g,'],\n['));
 await b.close(); })();
