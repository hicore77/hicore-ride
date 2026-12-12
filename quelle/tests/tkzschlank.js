// 0.228.0 Prüfung schlanke GLB + kleinere KTX2: nach dem Laden der Zittau-Modelle hat jedes Modell mit KTX-Schlüssel eine Farbtextur
// (komprimiert mit erwarteter Breite, oder im Rückfall &ktxz=0 das JPG aus props/kzj_*.jpg). Aufruf: node tkzschlank.js; QS='&ktxz=0' node tkzschlank.js
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:480,height:270}}); await serve(ctx);
 const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push('PE '+e.message.slice(0,200))); p.on('console',m=>{ if (m.type()==='warning'||m.type()==='error') errs.push(m.type()+' '+m.text().slice(0,200)); });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:600000});
 const r=await p.evaluate(async()=>{ await propsFor('zittau'); await new Promise(r=>setTimeout(r,3000)); const out=[]; let ok=0, bad=0;
   for (const n of Object.keys(PROP_LIB)){ for (const {mat} of PROP_LIB[n]){ const t=mat&&mat.map; if (!t) continue; const w=t.isCompressedTexture?(t.mipmaps[0]||{}).width:(t.image&&(t.image.width||t.image.naturalWidth)); const src=t.userData.ktxSrc||(t.image&&t.image.src)||'';
       if (!w) bad++; else ok++; if (/oybin|gruft|kreuzhaus|veh_n_polo|hase|zsb_lok/.test(n)) out.push([n, t.isCompressedTexture?'KTX':'Bild', w, String(src).replace(/^.*\//,'').slice(0,40)]); } }
   return {ok, bad, out, kz:{files:KZ.files, kb:Math.round(KZ.kb), capN:KZ.capN||0, want:KZ.want}}; });
 console.log(JSON.stringify(r,null,0)); console.log(errs.filter(e=>!/supabase|TUNNEL|Tunnel/.test(e)).slice(0,8).join('\n')||'keine Fehler'); await b.close(); })();
