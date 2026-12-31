// App-Symbole der Handy-Seite zeichnen: node handy_icon.js ZIELORDNER
const {chromium}=require('playwright'); const fs=require('fs');
// Zeichen: Laufrad als Sonne hinter den Kuppen des Zittauer Gebirges, davor die Straße. s=Anteil der sicheren Zone (maskable kleiner)
function svg(k){ const sp=[]; for(let i=0;i<12;i++){ const a=i*Math.PI/6+0.13; sp.push(`<path d="M${(26*Math.cos(a)).toFixed(1)} ${(26*Math.sin(a)).toFixed(1)}L${(146*Math.cos(a)).toFixed(1)} ${(146*Math.sin(a)).toFixed(1)}"/>`); }
 return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" fill="#0b1016"/><g transform="translate(256 256) scale(${k}) translate(-256 -256)">
 <g transform="translate(256 214)"><circle r="158" fill="none" stroke="#ff7a1a" stroke-width="30"/><g stroke="#ff7a1a" stroke-width="7" stroke-linecap="round">${sp.join('')}</g><circle r="26" fill="#ff7a1a"/></g></g>
 <path d="M-40 ${352} C60 276 118 268 186 318 C250 250 330 236 400 300 C452 262 500 262 552 300 V552 H-40Z" fill="#1f4a3c"/>
 <path d="M-40 420 C80 352 170 352 262 388 C352 344 452 344 552 392 V552 H-40Z" fill="#12302a"/>
 <path d="M196 552 C214 470 330 456 292 398 C288 391 280 387 268 385 C300 402 232 446 128 552Z" fill="#f2f5f7"/></svg>`; }
module.exports=svg;
(async()=>{ const b=await chromium.launch(); const out=process.argv[2]; fs.mkdirSync(out,{recursive:true});
 for (const [n,s,k] of [['icon-512.png',512,1],['icon-192.png',192,1],['icon-maskable-512.png',512,.82],['apple-touch-icon.png',180,1],['favicon-32.png',32,1]]){
  const p=await b.newPage({viewport:{width:s,height:s}}); await p.setContent(`<style>body{margin:0}svg{display:block;width:${s}px;height:${s}px}</style>`+svg(k)); await p.screenshot({path:out+'/'+n}); await p.close(); }
 const p=await b.newPage({viewport:{width:900,height:300}}); await p.setContent(`<body style="margin:0;background:#888;display:flex;gap:20px;padding:20px">`+[512,192].map(()=>'').join('')+`<div style="width:240px;height:240px;border-radius:54px;overflow:hidden">${svg(1)}</div><div style="width:240px;height:240px;border-radius:50%;overflow:hidden">${svg(.82)}</div><div style="width:60px;height:60px;border-radius:14px;overflow:hidden">${svg(1)}</div>`); await p.screenshot({path:out+'/schau.png'}); await b.close(); })();
