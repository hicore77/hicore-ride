// 0.484.0 Ich-Arme in der Welt (thalt.js, vorher thalt_lib_snip.js): Ladezeit, Bilder geradeaus/links/rechts/unten, Rechenzeit je Bild neu/alt
(async()=>{ const out={imgs:{},z:[]}, w=ms=>new Promise(r=>setTimeout(r,ms)), nm=window.__PN||'w', d=window.__PD||Math.round(0.37*L);
 const step=async(n,v)=>{ for (let i=0;i<n;i++){ S.speed=meP.v=v; __STEP(1); await w(60); } };
 ATMO.wx=window.__WX||'sonne'; ATMO.tod=window.__TOD||'abend'; try{ ATMO.apply&&ATMO.apply(); }catch(e){ out.ae=String(e); }
 camMode=0; window._camFix=null; S.dist=d; S.dir=1; S.paused=false; $('simW').value=230; snapCam=true; await step(14,8); const alt={lay:me.glb._gh?Object.keys(me.glb._gh).length:0, tex:renderer.info.memory.textures, geo:renderer.info.memory.geometries, prog:renderer.info.programs?renderer.info.programs.length:0};
 const t0=performance.now(); camMode=4; snapCam=true; __STEP(1); for (let i=0;i<80&&ICH.st===1;i++) await w(50); out.lade=[ICH.st,Math.round(performance.now()-t0)]; const t1=performance.now(); __STEP(1); out.erst=Math.round(performance.now()-t1); await w(1500); await step(8,8);
 out.imgs[nm+'0']=__pic(0.9); orbYaw=-0.75; orbPitch=-0.12; await step(2,8); out.imgs[nm+'1']=__pic(0.9); orbYaw=0.75; await step(2,8); out.imgs[nm+'2']=__pic(0.9); orbYaw=0; orbPitch=-0.5; orbZoom=0.7; await step(2,8); out.imgs[nm+'3']=__pic(0.9); orbPitch=0; orbZoom=1;
 out.txt=RCO.txt; out.grade=S.grade; out.zahl=[S.speed,S.power,S.cadence,S.odo,S.dist,S.time]; out.alt=alt; out.neu={tex:renderer.info.memory.textures, geo:renderer.info.memory.geometries};
 /* Rechenzeit je Bild */
 const A=POV.arme, t={n:0,s:0}; POV.arme=function(){ const a=performance.now(); const r=A.apply(this,arguments); t.s+=performance.now()-a; t.n++; return r; }; for (let i=0;i<60;i++) __STEP(1); const neu=t.s/t.n; t.n=t.s=0; window.OLD_POVARM=1; for (let i=0;i<40;i++) __STEP(1); out.ms={neu:+neu.toFixed(3),alt:+(t.s/t.n).toFixed(3)}; out.imgs[nm+'4']=__pic(0.9); window.OLD_POVARM=0; POV.arme=A; await step(2,8); out.imgs[nm+'5']=__pic(0.9);
 out.err=[POV._e||0]; return out; })()
