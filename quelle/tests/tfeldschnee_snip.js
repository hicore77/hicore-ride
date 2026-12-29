// 0.492.0 Winterfelder: Pflanzenreihen gehen unter dem Schnee bis in die Ferne weiter (fbsSchnee). Schnipsel für thalt.js (JZ=winter, OLD_PREROLL=1), vorher thalt_lib_snip.js, tschneespur_snip.js und tfeldfarbe_snip.js laden.
//   __winter({}); await __sn('saat',{h:3.4}) = Profil je Entfernung im Verhältnis zum reinen Schnee: „pflanzen“ nur echte Pflanzen, „nur_boden“ nur gemalte Reihen, „neu“ beides wie im Spiel.
//   Soll: „neu“ ohne Sprung über alle Entfernungen (vor 0.492.0 bei 28–33 m schlagartig 1,0 = Kante, die vor dem Fahrer herlief). Erster Aufruf nach dem Laden ist nur Vorwärmen, Werte erst ab dem zweiten nehmen.
//   Stellschrauben FBS_SN: s Stärke der gemalten Reihen je Art, c Farbe, D Übergang, FERN Ausblenden ganz weit weg. Alt: window.OLD_FELDSCHNEE
(()=>{  const f=v=>+v.toFixed(3);
 window.__sn=async(art,o)=>{ o=o||{}; const q=__ff.ort(art,o.R); if (!q) return null; const az=(o.az||q.az.slice(0,1).map(a=>a[0])), aus={}; const KAN=[8,11,14,17,20,24,28,33,38,45,60,84,110,170];
  for (const w of az){ const v=__ff.sicht(q,w,o.h||3.4), M={}; let K=null; for (const [n,u,st] of [['schnee',0,9],['nur_boden',1,9],['pflanzen',0,null],['neu',1,null]]){ FBS_SN.u.value=u; GURtouch(); const im=await __ff.bild(v,st); K=K||__ff.karte(art,im.width,im.height); M[n]=__ff.messe(im,K,KAN); }
   aus[w]=KAN.slice(1).map((d,i)=>{ const s=M.schnee[i], r=[KAN[i]+'-'+d]; for (const n of ['pflanzen','nur_boden','neu']){ const m=M[n][i]; r.push(m&&s?n+' '+[f(m.r/s.r),f(m.g/s.g),f(m.b/s.b)].join('/')+' sd '+f(m.sd/m.L):'-'); } return r.join('  '); }); }
  __ff.stufe(null); FBS_SN.u.value=1; GURtouch(); return aus; };
 return 1; })()
