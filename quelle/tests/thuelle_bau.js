// 0.193.0: Geländehülle der Dolomiten vorberechnen. Echter Weltstart Dolomiten ohne mitgelieferte Hülle (window.HULL_FILE weg), danach Schlüssel + Höhen als quelle/dolo/huelle.bin (gzip)
// schreiben und quelle/build_gpu.py laufen lassen. Nötig, wenn das Ladeprotokoll „Geländehülle: … neu gerechnet“ statt „vorberechnet eingesetzt“ zeigt (eine Funktion im Schlüssel wurde geändert).
// Aufruf: node thuelle_bau.js   (gibt die Funktionen im Schlüssel aus: INFO=1)
const {chromium}=require('playwright'); const fs=require('fs'), zlib=require('zlib'), path=require('path'), cp=require('child_process');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:480,height:270},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await require('./serve')(ctx);
 const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} Object.defineProperty(window,'HULL_FILE',{get(){return undefined;},set(){} }); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000}); await p.evaluate(async()=>{ await (window.PROPS_READY||0); await (window.KZ_READY||0); }); await p.waitForTimeout(2000);
 await p.evaluate(()=>{ selWorld='dolo'; $('bots').value='0'; BIKE='road'; $('bSim').click(); }); await p.waitForFunction(()=>HULLC.last||S.running,null,{timeout:1500000,polling:200});   // 0.380.0: die Hülle steht nach dem Weltbau, das langsame Zeichnen bis zum Start ist nicht nötig
 const r=await p.evaluate(()=>{ const L=HULLC.last; if (!L) return {st:HULLC.info()}; const E=HULLC.enc(L.y,L.h0), te=new TextEncoder().encode(L.k), o=(8+te.length+3)&~3, o2=(o+8+L.y.length+3)&~3, buf=new Uint8Array(o2+E.v.byteLength), dv=new DataView(buf.buffer);
   dv.setUint32(0,0x324c5548,true); dv.setUint32(4,te.length,true); buf.set(te,8); dv.setUint32(o,L.y.length,true); dv.setUint32(o+4,E.v.length,true); buf.set(E.c,o+8); buf.set(new Uint8Array(E.v.buffer),o2);
   const y2=HULLC.dec({n:L.y.length,c:E.c,v:E.v},L.h0); let same=!!y2; if (y2) for (let k=0;k<y2.length;k++) if (Object.is(y2[k],L.y[k])===false){ same=false; break; }
   return {k:L.k, bytes:Array.from(buf), n:L.y.length, m:E.v.length, same, st:HULLC.info(), info:BAUPRE.info}; });
 if (!r.k){ console.log('keine Hülle gerechnet:', r.st, errs.slice(0,3)); process.exit(1); } if (!r.same){ console.log('FEHLER: Kodierung nicht bitgleich'); process.exit(1); }
 const out=Buffer.from(r.bytes);
 const f=path.join(__dirname,'../dolo/huelle.bin'); fs.writeFileSync(f, zlib.gzipSync(out,{level:9}));
 const I=Object.values(r.info)[0]; console.log('Schlüssel', r.k, '· Punkte', r.n, 'davon eigene Werte', r.m, '· Datei', fs.statSync(f).size, 'Byte · Funktionen im Schlüssel', I.n, '('+I.kb+' KB Quelltext, '+I.fl+' Schalter, '+I.ms+' ms)');
 if (process.env.INFO) console.log(I.fn.join(' ')); console.log(errs.length?errs.slice(0,5).join('\n'):'Fehler: none');
 await b.close(); cp.execSync('python3 build_gpu.py',{cwd:path.join(__dirname,'..'),stdio:'inherit'}); })();
