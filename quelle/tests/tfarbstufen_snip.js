/* 0.556.0 Farben je Grafikstufe: dieselben Orte und Blicke auf Mittel, Hoch und Ultra. Nach thalt_lib_snip.js in Sitzungen mit MAC=1 GFX=0.7|1|1.25 (thalt.js) laden, danach die Bilder mit tfarbstufen.py vergleichen.
   window.__FS=[[Meter,Blick],…] feste Stellen, sonst window.__FN Orte gleichmäßig über die Strecke. Blick: h hinter dem Fahrer, l/r Blick links/rechts ins Land, n nah am Rad, o von oben. Gleiche Bildpunktzahl auf allen Stufen, damit nur die Farbe verglichen wird. */
(async()=>{ const T0=performance.now(), imgs={}, o={welt:WORLD.id,ver:HR_VER,stufe:$('gfx').value,std:PBR.std,hemi:+hemi.intensity.toFixed(3),orte:[]}, w=ms=>new Promise(r=>setTimeout(r,ms)), rr=renderer.render, nm=window.__FNAME||'f';
 const leer=async(n)=>{ renderer.render=()=>{}; try{ for (let i=0;i<n;i+=10){ __STEP(10,33.4); await w(4); } }finally{ renderer.render=rr; } };
 renderer.setPixelRatio(1); DRES.base=1; try{ DRES.set(1); }catch(e){} renderer.setSize(innerWidth,innerHeight); $('simW').value=0; window.CLD_OCC=0; /* keine Wolke vor der Sonne, sonst ist das Licht je Sitzung zufällig heller oder dunkler */
 const FS=window.__FS||Array.from({length:window.__FN||4},(_,i)=>[Math.round(L*((i+0.35)/(window.__FN||4))),'hlr'[i%3]]);
 let letzt=-1; for (const [d,b] of FS){ if (d!==letzt){ __ride(d,2); await leer(window.__FLEER||60); letzt=d; }
   const p=posAt(d), hd=headingAt(d), fx=Math.sin(hd), fz=Math.cos(hd), rx=-fz, rz=fx, H=(x,z)=>Math.max(p.y,terrainH(x,z));
   const V={h:null, l:[p.x-fx*2+rx*-1,p.y+2.2,p.z-fz*2+rz*-1,p.x+fx*22-rx*30,p.y+3,p.z+fz*22-rz*30], r:[p.x-fx*2+rx,p.y+2.2,p.z-fz*2+rz,p.x+fx*22+rx*30,p.y+3,p.z+fz*22+rz*30], n:[p.x+fx*2.2+rx*2,p.y+1.5,p.z+fz*2.2+rz*2,p.x,p.y+0.8,p.z], o:[p.x-fx*18,p.y+26,p.z-fz*18,p.x+fx*20,p.y,p.z+fz*20]}[b];
   window._camFix=V; for (let i=0;i<5;i++){ __STEP(1); await w(60); } const k=nm+'_'+d+b; imgs[k]=__pic(0.92); o.orte.push([k,+(p.x).toFixed(1),+(p.z).toFixed(1),Math.round((performance.now()-T0)/1000)]); }
 window._camFix=null; o.imgs=imgs; o.ms=Math.round(performance.now()-T0); return o; })()
