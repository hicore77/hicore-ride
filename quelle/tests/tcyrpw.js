// 0.229.0 Alltagsradler nach Leistung: Tempo/Schieben je Steigung (ohne Browser, Funktionen aus src.html). Alt: window.OLD_CYRPW
const fs=require('fs'), src=fs.readFileSync(__dirname+'/../gpu/src.html','utf8');
const grab=n=>{ const i=src.indexOf('function '+n+'('); let d=0,j=src.indexOf('{',i); for(;j<src.length;j++){ if(src[j]=='{')d++; else if(src[j]=='}'){ d--; if(!d) break; } } return src.slice(i,j+1); };
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)); eval(grab('cyrPwInit')+grab('cyrVP')+grab('cyrPwV'));
const kmh=v=>(v*3.6).toFixed(1);
console.log('Steigung | 65 W | 100 W | E-Bike  (km/h fahrend, nur Leistung)');
for (const g of [0,0.02,0.04,0.06,0.08,0.10]) console.log((g*100).toFixed(0).padStart(3)+' %   ', kmh(cyrVP(65,97,g)).padStart(5), kmh(cyrVP(100,97,g)).padStart(6), kmh(cyrVP(250,118,g)).padStart(6));
// Simulation: 200 Radler, je Steigung 30 s
for (const g of [0.03,0.05,0.06,0.07,0.08,0.09,0.11]){ let push=0, vs=[], vmax=0; for (let i=0;i<200;i++){ const c={v:3.4+Math.random()*1.6}; cyrPwInit(c); let v=0; for (let t=0;t<30;t+=0.1) v=cyrPwV(c,g,0.1); if (c.push) push++; vs.push(v); vmax=Math.max(vmax,v); }
  console.log(`${(g*100).toFixed(0)} %: schieben ${Math.round(push/2)} %, Tempo Mittel ${kmh(vs.reduce((a,b)=>a+b,0)/vs.length)} km/h, max ${kmh(vmax)} km/h`); }
// Hysterese: 8 % -> 3 %
{ const c={v:4.5}; cyrPwInit(c); c.pw=100; c.thr=0.08; let log=[]; for (let t=0;t<40;t+=0.1){ const g=t<15?0.09:0.03; const v=cyrPwV(c,g,0.1); if (Math.abs(t%5)<0.05) log.push(`${t.toFixed(0)}s ${(g*100)|0}% ${c.push?'schiebt':'fährt'} ${kmh(v)}`); } console.log(log.join(' | ')); }
