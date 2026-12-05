// 0.71.0 Flüsse und Bäche im Zittauer Gebirge: Zahlen (ZGFLUSS), Bauzeit je Zelle, Prüfungen und Bilder.
// Aufruf: OUT=/pfad/ordner [AT='[1629,-7474]'] [VIEWS='fluss,bruecke,bach,oben,teich'] [PRE='window.OLD_ZGFLUSS=1'] [GFX=0.7] node tfluss.js
// Kamera steht jeweils am nächsten Fluss/Bach bzw. an der nächsten Brücke zum Punkt AT (Standard Mittelherwigsdorf).
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682},userAgent:'Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1', hasTouch:true}); await serve(ctx); const p=await ctx.newPage(); const errs=[];
 p.on('pageerror',e=>errs.push('PE '+(e.stack||e.message).slice(0,400))); p.on('console',m=>{ const t=m.text(); if ((m.type()==='error' && !/404/.test(t)) || /flüsse|fluss|durchlass/i.test(t)) errs.push(m.type()+' '+t.slice(0,300)); });
 const GFX=process.env.GFX||'0.7'; await p.addInitScript(g=>{ try{ localStorage.setItem('hicoreRide.gfx',g); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} },GFX); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 const AT=JSON.parse(process.env.AT||'[1629,-7474]'), out=process.env.OUT; if (out) require('fs').mkdirSync(out,{recursive:true});
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'+(process.env.QS||'')); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(([x,z])=>{ START_PICK={x,z,n:'Fluss'}; selWorld='zittau'; $('bots').value='0'; BIKE='road'; $('bSim').click(); },AT); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 console.log('STAT', JSON.stringify(await p.evaluate(()=>({fluss:window.ZGFLUSS||null, teiche:window.ZGTEICHE||null, seen:window.ZGLAKES||null, loch:ZF.ho, tex:ZF.mt&&ZF.mt.tex, gebaut:ZF.built.size}))));
 if (!(await p.evaluate(()=>ZF.on))){ console.log('Flüsse aus'); if (out){ await p.waitForTimeout(4000); await p.screenshot({path:out+'/aus.jpg',quality:85,type:'jpeg'}); } console.log(errs.length?errs.slice(0,10).join('\n'):'Fehler: none'); await b.close(); return; }
 // Prüfungen: Wege, die einen Fluss ohne Brücke queren; Straßenpunkte, die im abgesenkten Bett liegen
 console.log('CHECK', JSON.stringify(await p.evaluate(()=>{ const R=gnRG(); let noBr=0, br=0, ex=[]; const seen=new Set(); R.edges.forEach(E=>{ if (E.kind==='r' || !E.xz) return; const xz=E.xz; for (let j=0;j+1<xz.length;j+=2){ const q=dlBedQ(xz[j],xz[j+1]); if (!q || q.e>0 || q.t>1e3 || q.hw<2.1) continue; if (seen.has(E.k)) break; seen.add(E.k); if (E.br) br++; else { noBr++; if (ex.length<10) ex.push([Math.round(xz[j]),Math.round(xz[j+1]),E.kind,E.c]); } break; } });
   const D=gnData(); let dip=0, dmax=0; D.edges.forEach(E=>{ E.P.forEach(P=>{ const h=terrainH(P.x,P.z); if (P.y-h>1.2){ dip++; dmax=Math.max(dmax,P.y-h); } }); });
   return {wegUeberFlussMitBruecke:br, ohneBruecke:noBr, bsp:ex, strassenpunkteUeber1_2m:dip, max:+dmax.toFixed(1)}; })));
 const VIEWS=(process.env.VIEWS||'fluss,bruecke,bach,oben').split(',');
 for (const v of VIEWS){ const info=await p.evaluate(([v,AT])=>{ TRAFFIC.nextT=1e9; $('simW').value=0; meP.v=0; document.querySelectorAll('body>div').forEach(e=>{if(!e.querySelector('canvas'))e.style.visibility='hidden'});
    const near=(riv,flag)=>{ let bd=1e18, bs=-1, bi=0; ZF.S.forEach((s,si)=>{ if (s.riv!==riv) return; for (let i=2;i<s.n-2;i+=2){ if (s.FL[i]&4) continue; if (flag && !(s.FL[i]&flag)) continue; const d=(s.X[i]-AT[0])**2+(s.Z[i]-AT[1])**2; if (d<bd){ bd=d; bs=si; bi=i; } } }); return [bs,bi]; };
    if (v==='teich'){ let b=null, bd=1e18; Object.values(ZW.ex||{}).forEach(e=>{ if (e.n>40) return; const d=(e.x-AT[0])**2+(e.z-AT[1])**2; if (d<bd){ bd=d; b=e; } }); if (!b) return null; const y=terrainH(b.x,b.z); window._camFix=[b.x-22,y+9,b.z-22,b.x,y,b.z]; window.__F0=FRC; return {v, x:b.x, z:b.z, zellen:b.n, wy:+y.toFixed(1)}; }
    let si, i, cam; if (v==='bruecke'){ [si,i]=near(true,8); } else if (v==='bach'){ [si,i]=near(false,0); } else [si,i]=near(true,0); if (si<0) return null; const s=ZF.S[si], j=Math.min(s.n-1,i+8), k=Math.max(0,i-8), dx=s.X[j]-s.X[k], dz=s.Z[j]-s.Z[k], l=Math.hypot(dx,dz)||1, ux=dx/l, uz=dz/l, y=s.WY[i];
    if (v==='bruecke') cam=[s.X[i]-ux*26-uz*5, y+3.2, s.Z[i]-uz*26+ux*5, s.X[i], y+1.6, s.Z[i]];
    else if (v==='oben') cam=[s.X[i]-ux*60-uz*40, y+55, s.Z[i]-uz*60+ux*40, s.X[i]+ux*60, y, s.Z[i]+uz*60];
    else if (v==='bach') cam=[s.X[i]-ux*9-uz*4, y+2.4, s.Z[i]-uz*9+ux*4, s.X[i]+ux*10, y, s.Z[i]+uz*10];
    else cam=[s.X[i]-ux*16-uz*(s.HW[i]+6), y+4.5, s.Z[i]-uz*16+ux*(s.HW[i]+6), s.X[i]+ux*30, y, s.Z[i]+uz*30];
    window._camFix=cam; window.__F0=FRC; return {v, name:s.nm, x:Math.round(s.X[i]), z:Math.round(s.Z[i]), wy:+y.toFixed(1), boden:+terrainH(s.X[i]+uz*30,s.Z[i]-ux*30).toFixed(1), hw:+s.HW[i].toFixed(1)}; },[v,AT]);
  if (!info){ console.log('VIEW', v, 'nichts gefunden'); continue; }
  await p.waitForFunction(()=>FRC>=window.__F0+70 && !ZF.q.length,null,{timeout:1600000,polling:500});
  console.log('VIEW', JSON.stringify(info), JSON.stringify(await p.evaluate(()=>({zellen:ZF.built.size, gebaut:ZF.nb, msMax:+(ZF.msMax||0).toFixed(1), msMittel:+((ZF.msSum||0)/(ZF.nb||1)).toFixed(1), segs:DLH.segs?DLH.segs.length/8:0, tris:(()=>{ let t=0; ZF.grp.children.forEach(m=>{ t+=(m.geometry.index?m.geometry.index.count:m.geometry.attributes.position.count)/3; }); return Math.round(t); })(), netze:ZF.grp.children.length}))));
  if (out) await p.screenshot({path:out+'/'+v+'.jpg',quality:88,type:'jpeg'}); }
 console.log(errs.length?errs.slice(0,20).join('\n'):'Fehler: none'); await b.close(); })();
