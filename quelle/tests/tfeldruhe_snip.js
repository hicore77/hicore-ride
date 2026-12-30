// 0.474.0 Feldarbeit ruht im Winter und bei Schnee: Schnipsel für sitzung.js, in jeder Welt gleich.
// W=insel|elbe|zittau|sax PRE="localStorage.setItem('hicoreRide.jz','sommer');window.SZN_DAY=0;window.MDR_FORCE=1;window.MDR_T0=0" node sitzung.js; nach BEREIT: cp tfeldruhe_snip.js /tmp/sess/in/f.js (oder tbau.js, 35 s)
// Wechselt Sommer → Winter (alt, neu) → Sommer → Handauswahl „Schnee“ und zählt sichtbare Maschinen und Feldteile. In Kachelwelten wird die Feldsuche entlang der Strecke durchprobiert.
(async()=>{ const out={welt:WORLD.id, v:HR_VER}, st0=S.dist, zz=!!(FTR.zg||MDR.zg);
 const vis=o=>{ for (let q=o;q;q=q.parent){ if (!q.visible) return false; if (q===scene) return true; } return false; };
 const zahl=()=>{ const r={feldtraktor:0, egge:0, furchen:0, maehdrescher:0, korn:0, schwad:0, alterTraktor:0};
   for (const F of FTR.list){ if (F.tr&&vis(F.tr)) r.feldtraktor++; if (F.eg&&vis(F.eg)) r.egge++; if (F.so?vis(F.so):F.slg&&F.uk!=null&&SLG.U.S[F.uk].f.value.x>0) r.furchen++; }   /* 0.517.0 ganzer Schlag: Furchen malt der Boden-Shader */
   const M=MDR.F; if (M&&M.tr){ if (vis(M.tr)) r.maehdrescher++; if (vis(M.gt)||vis(M.gw)||vis(M.at)) r.korn++; if (vis(M.gs)) r.schwad++; }
   r.alterTraktor=critters.filter(c=>c.kind==='traktor'&&vis(c.o)).length;
   /* verwaiste Teile: Mähdrescher-/Traktorgruppen, die niemand mehr führt */ r.fahrend=(FTR.list.some(F=>F.vNow>0)?1:0)+(M&&M.vNow>0?1:0); return r; };
 const suche=n=>{ if (!zz){ for (let i=0;i<20;i++) animateCritters(0.1); return; } if (typeof slgKw==='function' && slgKw()){ window._ftrNear=window._mdrNear=1; for (let i=0;i<n;i++){ S.dist=(Math.floor(i/40)*577)%Math.max(1000,L-1000); const p=posAt(S.dist); me.g.position.set(p.x,p.y,p.z); if (FTR.zg) FTR.zg.t=Math.min(FTR.zg.t,0.1); if (MDR.zg) MDR.zg.t=Math.min(MDR.zg.t,0.1); ftrStep(0.1); mdrStep(0.1); if (FTR.list.length && MDR.F) break; } window._ftrNear=window._mdrNear=0; S.dist=st0; return; }   /* 0.517.0 Suche läuft über mehrere Bilder */
   for (let i=0;i<n;i++){ S.dist=(i*97)%Math.max(1000,L-1000); if (FTR.zg) FTR.zg.t=0; if (MDR.zg) MDR.zg.t=0; ftrStep(0.1); mdrStep(0.1); if (FTR.list.length && MDR.F) break; } S.dist=st0; };
 const jz=v=>{ const e=$('jz'); if (![...e.options].some(o=>o.value===v)){ const o=document.createElement('option'); o.value=v; e.appendChild(o); } e.value=v; e.onchange(); };
 const far=[window.ZG_FTR_FAR,window.ZG_MDR_FAR]; window.ZG_FTR_FAR=window.ZG_MDR_FAR=1e9; const N=+(window.FR_N||2500);
 jz('sommer'); suche(N); out.sommer=zahl();
 window.OLD_FELDRUHE=1; jz('winter'); suche(N); out.winterAlt=zahl(); window.OLD_FELDRUHE=0;
 suche(400); out.winterNeu=zahl(); out.klang=[!!FTR.au,!!MDR.au]; out.gebaut=[FTR.zg&&FTR.zg.n,MDR.zg&&MDR.zg.n];
 jz('sommer'); suche(N); out.wiederSommer=zahl();
 try{ jz('genau'); ATMO.sn='viel'; ATMO.apply(); suche(400); out.handSchnee=zahl(); ATMO.sn='keine'; ATMO.apply(); suche(N); out.handOhne=zahl(); ATMO.sn='viel'; }catch(e){ out.handFehler=String(e); }
 jz('sommer'); suche(N); out.sommerNachHandSchnee=zahl(); ATMO.sn='keine';
 [window.ZG_FTR_FAR,window.ZG_MDR_FAR]=far; const t0=performance.now(); for (let i=0;i<1e5;i++) feldRuhe(); out.usJeAufruf=+((performance.now()-t0)/100).toFixed(3); return out; })()
