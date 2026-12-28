// 0.443.1 siehe docs/TESTS.md: Grenze 240 → 296 und der Rückfall
(async()=>{ const g=k=>localStorage.getItem('hicoreRide.'+k), st=()=>[GSP.B,g('gspB'),g('gspB296')], o={start:st(),R:GT.R,lvl:GSP.lvl,info:gspShort()}, L=localStorage, e0=gspEst; const neu=()=>{ GSP.B=296; L.setItem('hicoreRide.gspB','296'); L.setItem('hicoreRide.gspB296','1'); };
 const r0=S.running; S.running=true; window.gspEst=()=>({geo:150,tex:100,rt:0,sum:250}); gspPanic(); o.voll1=st(); gspPanic(); o.gleich=st(); GSP.tz-=60000; gspPanic(); o.spaeter=st(); window.gspEst=e0;
 neu(); o.zurueck=[gspZurueck('Test'),gspZurueck('Test'),...st()]; S.running=r0; o.log=(GFXR.log||[]).slice(-4); return o; })()
