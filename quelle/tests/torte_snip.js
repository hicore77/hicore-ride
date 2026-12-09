// 0.160.0 Ortsnamen große Karte: in sitzung.js nach BEREIT mit vorangestelltem window.__ORV=[cx,cz,sc,name]; kopieren. n = gezeichnete Namen, orte = Liste (ZGNET + RGORTE)
(()=>{ const V=window.__ORV; bmOpen(false); BM.cx=V[0]; BM.cz=V[1]; BM.sc=V[2]; BM.fast=false; bmDraw(); return {shot:'/tmp/sess/out/'+V[3]+'.jpg', wait:3, n:BM.orN, orte:(mapOrte()||[]).length}; })()
