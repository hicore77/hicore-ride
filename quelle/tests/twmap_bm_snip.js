// 0.127.1 große Karte (wie Tipp auf die Minikarte) in der laufenden Welt: Quelle, Netzgröße, Bild
(()=>{ bmOpen(false); const b=BM.bb; BM.cx=(b[0]+b[1])/2; BM.cz=(b[2]+b[3])/2; BM.sc=Math.min(innerWidth/(b[1]-b[0]),innerHeight/(b[3]-b[2]))*0.8; BM.fast=false; bmDraw(); const s=bmSrc();
  return {key:s&&s.key, nE:s&&s.E.length, img:!!(s&&s.img), bb:BM.bb.map(v=>Math.round(v)), mmNet:!!MM.net, gnd:!!GN.d, shot:'/tmp/bm_'+WORLD.id+'.jpg', wait:3}; })()
