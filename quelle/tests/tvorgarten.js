// 0.247.0 Gärtner nur in echten Vorgärten: je Ort ATS ein Stück fahren (ohne Zeichnen, wie tdorf.js) und jedes Grundstück der Zittau-Welt (zgVlbScan) prüfen.
// Je Grundstück 16 Gartenplätze (alt: Zufall wie altJob bis 0.244; neu: altGardenOk-Plätze ±0,6 m) gegen: Fahrbahnrand <2 m, Kreuzungsfläche, Parkplatz/Platz (zoBare),
// Weg, befestigt (zgPaved), Gebäude 0,8 m, Wasser. Ausgabe je Ort: Grundstücke, davon mit Gartenarbeit, Treffer (bad) nur bei Grundstücken mit Gartenarbeit.
// Aufruf: ATS='[[x,z],…]' KM=2 [OUT=ordner SHOT=n] [PRE='window.OLD_VGARTEN=1'] node tvorgarten.js   (SHOT: je Ort n Bilder mit erzwungener Gartenarbeit, Name …_ok/_nein)
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs');
const ATS=JSON.parse(process.env.ATS||'[[-3529,-188]]'), OUT=process.env.OUT||'', SHOT=+(process.env.SHOT||0), KM=+(process.env.KM||2);
(async()=>{ const tot={lots:0,garten:0,flagAlt:0,flagNeu:0,kid:0};
 for (const AT of ATS){ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
  const ctx=await b.newContext({viewport:{width:960,height:540}}); await serve(ctx); const p=await ctx.newPage(); p.on('pageerror',e=>console.log('PE '+(e.message||'').slice(0,200)));
  await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
  await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
  await p.evaluate(([x,z])=>{ START_PICK={x,z,n:'Test'}; selWorld='zittau'; $('bots').value='0'; BIKE='road'; $('bSim').click(); },AT); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
  await p.evaluate(()=>{ TRAFFIC.nextT=1e9; window.ALT_LATE=1;
    window.__vg={seen:new Map(), st:{lots:0,garten:0,flagAlt:0,flagNeu:0,kid:0,bad:{}}, ex:[]};
    window.__vgChk=function(){ const BI=gtBldIndex(), V=window.__vg;
      const bldM=(x,z)=>{ const i0=Math.floor(x/GT.S), j0=Math.floor(z/GT.S); for (let i=i0-1;i<=i0+1;i++) for (let j=j0-1;j<=j0+1;j++){ const L=BI.get(i+','+j); if (L) for (const o of L) if (o.P && bldNearP(o,x,z,0.8)) return true; } return false; };
      const test=(l,u,v)=>{ const [x,z]=vlaLW(l,u,v), g=gnNear(x,z,30), rd=g.k>=0?g.d-(g.w||6)/2:99, t=[];
        if (rd<2.0) t.push('rand'); if (JP && jpLook(x,z,0.5)) t.push('kreuzung'); if (zoBare(x,z)) t.push('platz'); if (waysNear(x,z,0.5)) t.push('weg'); if (zgPaved(x,z)) t.push('befestigt'); if (bldM(x,z)) t.push('haus'); if (altWet(x,z,0.5)) t.push('wasser'); return t; };
      for (const o of VLB.lots){ if (!o.pp) continue; const l=o.l, key=Math.round(l.cx)+','+Math.round(l.cz); if (V.seen.has(key)) continue; V.seen.set(key,1); V.st.lots++;
        const ok=typeof altGardenOk!=='function' || altGardenOk(o); if (ok) V.st.garten++; try{ o.altDone=0; altLot(o); if (o.kid) V.st.kid++; }catch(e){}
        const W2=l.W/2-1.6; let fa=[], fn=[];
        for (let k=0;k<16;k++){ const u=Math.max(-W2,Math.min(W2,(Math.random()-0.5)*l.W*0.7)), v=Math.max(1.4,Math.min(l.sb-1.3, l.sb-1.3-Math.random()*Math.max(0,l.sb-3.5))); fa=fa.concat(test(l,u,v));
          if (ok && o.gsp){ const s=o.gsp[k%o.gsp.length]; fn=fn.concat(test(l,s[0]+(Math.random()-0.5)*1.2,s[1]+(Math.random()-0.5)*1.2)); } }
        if (fa.length) V.st.flagAlt++; if (fn.length){ V.st.flagNeu++; fn.forEach(q=>V.st.bad[q]=(V.st.bad[q]||0)+1); }
        if (V.ex.length<12 && (fa.length||fn.length)) V.ex.push({c:[Math.round(l.cx),Math.round(l.cz)], sb:+l.sb.toFixed(1), ok, alt:[...new Set(fa)].join(','), neu:[...new Set(fn)].join(',')}); } };
    const fr=window.frame; window.__fr=fr; window.frame=function(){}; });
  const t0=Date.now(); let km=0;
  while (Date.now()-t0<1500000){ km=await p.evaluate(()=>{ let now=window.__now||performance.now(); for (let q=0;q<60;q++){ now+=1000/30; meP.v=9; S.power=200; window.__fr(now,true); } window.__now=now; GFXR.lastF=performance.now(); for (let i=0;i<4;i++){ VLB.zg.t=0; zgVlbScan(0.1,me.g.position); } window.__vgChk(); return S.real?S.dist/1000:S.dist/1000; });
    if (km>=KM) break; await p.waitForTimeout(30); }
  const r=await p.evaluate(()=>Object.assign({dorf:(dorfNow()||{}).n, km:+(S.dist/1000).toFixed(2), vg:ALT.st.vg}, window.__vg.st, {ex:window.__vg.ex}));
  r.AT=AT; console.log(JSON.stringify(r)); for (const k in tot) tot[k]+=r[k]||0;
  if (OUT && SHOT){ fs.mkdirSync(OUT,{recursive:true}); await p.evaluate(()=>{ window.frame=window.__fr; window.ALT_JOB='garten'; vlbOut=()=>true; });
    const idx=await p.evaluate(()=>{ const L=[]; VLB.lots.forEach((o,i)=>{ if (o.pp) L.push(i); }); return L; }); let n=0;
    for (const i of idx){ if (n>=SHOT) break; n++; const info=await p.evaluate(i=>{ const o=VLB.lots[i], l=o.l; const [x,z]=vlaLW(l,0,-7), [tx,tz]=vlaLW(l,0,l.sb/2); window._camFix=[x, vlaGH(x,z)+3.0, z, tx, vlaGH(tx,tz)+0.8, tz]; if (o.pp.J){ o.pp.J=null; } return {ok:typeof altGardenOk!=='function'||altGardenOk(o)}; }, i);
      await p.evaluate(()=>{ window.__F0=FRC; }); await p.waitForFunction(()=>FRC>=window.__F0+45,null,{timeout:900000,polling:500}).catch(()=>{});
      const job=await p.evaluate(i=>{ const pp=VLB.lots[i].pp; return pp&&pp.J?pp.J.k:'-'; }, i);
      await p.screenshot({path:`${OUT}/${AT[0]}_${AT[1]}_${i}_${job}_${info.ok?'ok':'nein'}.jpg`,quality:80,type:'jpeg'}); } }
  await b.close(); }
 console.log('GESAMT '+JSON.stringify(tot)); })();
