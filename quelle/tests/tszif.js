// 0.272.0 Shader nur aktive Jahreszeit: Welt starten, Shader-/Seitenfehler sammeln, Bild. W=insel SEL=herbst|winter|fruehling|sommer WG=1 (WebGPU/Dawn, prüft WGSL) MODE=neu|alt OUT=bild.jpg CAM='[x,y,z,tx,ty,tz]' WX=regen
const {chromium}=require('playwright');
(async()=>{ const WG=!!process.env.WG; const b=await chromium.launch({args:WG?['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--enable-features=Vulkan']:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:640,height:360}}); await require("./serve")(ctx); const p=await ctx.newPage(); const errs=[];
 if (WG) await p.addInitScript(()=>{ window.__SM={n:0,err:[],szif:0}; const P=window.GPUDevice&&GPUDevice.prototype; if (!P) return; const o=P.createShaderModule; P.createShaderModule=function(d){ const m=o.call(this,d); const st=window.__SM; st.n++; if (st.n%25===0) console.log('SMN '+st.n+' gated '+st.szif); if (/szGate|nodeVar/.test('')) 0; if (d&&d.code&&/if \( \( render\.|if \( \( object\./.test(d.code)) st.szif++; try{ m.getCompilationInfo().then(ci=>{ ci.messages.forEach(x=>{ if (x.type==='error') console.error('WGSLERR '+x.lineNum+':'+x.message+' | '+(d.code.split('\n')[x.lineNum-1]||'').trim().slice(0,160)); }); }); }catch(e){} return m; }; });
 p.on('pageerror',e=>errs.push('PE '+e.message.slice(0,300))); p.on('console',m=>{ const t=m.text(); if (/^SMN /.test(t)) { console.log(t); return; } if (/supabase|ERR_TUNNEL|Failed to load resource/.test(t)) return; if (m.type()==='error' || (m.type()==='warning' && /GPU-Material|jahreszeit|laub|WGSL|GLSL|shader|Shader|Node|TSL/.test(t))) errs.push(m.type()+' '+t.slice(0,600)); });
 const W=process.env.W||'insel', SEL=process.env.SEL||'herbst', MODE=process.env.MODE||'neu';
 if (process.env.SEED) await p.addInitScript(sd=>{ let a=+sd>>>0; Math.random=function(){ a|=0; a=a+0x6D2B79F5|0; let t=Math.imul(a^a>>>15,1|a); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; }; }, process.env.SEED);
 await p.addInitScript(([SEL,MODE])=>{ try{ localStorage.setItem('hicoreRide.jz',JSON.stringify(SEL)); localStorage.setItem('hicoreRide.szif',MODE); }catch(e){} }, [SEL,MODE]);
 await p.goto('http://127.0.0.1:8765/index.html'+(WG?'':'?gl=1')); await p.evaluate(([SEL,MODE,PRE])=>{ localStorage.setItem('hicoreRide.jz',JSON.stringify(SEL)); localStorage.setItem('hicoreRide.szif',MODE); window.SZN_DAY=0; if (PRE) eval(PRE); }, [SEL, MODE, process.env.PRE||'']);
 await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(([W,SEL])=>{ SZN.sel=SEL; selWorld=W; buildWorld(WORLDS.find(w=>w.id===W)); builtWorld=W; $('bSim').click(); }, [W,SEL]);
 await p.waitForFunction(()=>S.running,null,{timeout:400000}).catch(()=>{});
 if (process.env.EVAL) await p.evaluate(process.env.EVAL);
 if (process.env.CAM) await p.evaluate(c=>{ window._camFix=JSON.parse(c); }, process.env.CAM);
 await p.waitForTimeout(+(process.env.WT||20000));
 const info=await p.evaluate(()=>({ver:HR_VER, world:WORLD.id, mode:szIfMode(), opt:SZN.opt, backend:window.GPU_BACKEND, snowA:SNOW.a.value, wet:WET.w.value,  sm:window.__SM||null}));
 console.log(JSON.stringify(info));
 if (process.env.BENCH){ const r=await p.evaluate(async()=>{ window.__PAUSE=1; const gl=renderer.backend&&renderer.backend.gl, px=new Uint8Array(4), t=[]; const one=()=>{ const a=performance.now(); renderer.render(scene,camera); if (gl) gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px); return performance.now()-a; }; for (let i=0;i<3;i++) one(); for (let i=0;i<+(window.BN||12);i++) t.push(one()); t.sort((a,b)=>a-b); return {med:Math.round(t[t.length>>1]), min:Math.round(t[0]), max:Math.round(t[t.length-1])}; }); console.log('BENCH '+JSON.stringify(r)); }
 if (process.env.OUT) await p.screenshot({path:process.env.OUT, quality:85, type:'jpeg'});
 console.log(errs.slice(0,10).join('\n')||'keine Fehler'); await b.close(); })();
