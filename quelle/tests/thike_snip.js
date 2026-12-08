// 0.130.1 Wanderer weichen ruhig aus: Schnipsel für sitzung.js (AT='[-1957,-4694]' node sitzung.js; cp thike_snip.js /tmp/sess/in/h.js nach BEREIT).
// Fahrer fährt mit 9 m/s auf einem Weg auf einen Wanderer zu und vorbei; je Modus (neu / window.OLD_HIKECALM): ab welchem Abstand er ausweicht, wie schnell seitlich (m/s), Drehrate, wann er geht/steht.
(async()=>{ HIKE.t=1e9; hikeReset(); const D=gnRG(), P0=me.g.position; let E=null, bd=1e9;
 for (const e of D.edges){ if (!e || e.kind!=='w' || e.br || e.len<160 || !e.xz) continue; const x=e.xz[0], z=e.xz[1], d=Math.hypot(x-P0.x,z-P0.z); if (d<bd){ bd=d; E=e; } }
 const W=await new Promise((r,j)=>{ hikeFig(r); setTimeout(()=>j(new Error('Figur lädt nicht')),60000); }); worldGroup.add(W.G); const out={edge:E.k, len:Math.round(E.len), c:E.c};
 const run=(old)=>{ window.OLD_HIKECALM=old?1:undefined; const H=hikePts(E), h={W,E,H,s:H.L*0.3,dir:1,v:1.25,off:0.25,stop:0}; HIKE.list=[h]; W.G.rotation.y=0;
  const dt=1/30; let rs=H.L*0.3+90, t=0, react=null, maxV=0, maxYaw=0, lastOff=h.off, lastY=null, walkSide=0, idleT=0, frames=0; const tl=[];
  S.speed=9; S.running=true;
  while (rs>H.L*0.3-60 && frames<2000){ const q=hikeAt(H,Math.max(0,Math.min(H.L,rs))); me.g.position.set(q.x,q.y,q.z); hikeStep(dt); frames++; t+=dt; rs-=9*dt;
   const G=W.G, hq=hikeAt(H,h.s), dR=Math.hypot(hq.x-q.x,hq.z-q.z); const v=Math.abs(h.off-lastOff)/dt; if (v>0.05 && react==null) react=+dR.toFixed(1); maxV=Math.max(maxV,v); lastOff=h.off;
   if (lastY!=null){ let dy=G.rotation.y-lastY; dy=Math.abs(Math.atan2(Math.sin(dy),Math.cos(dy)))/dt; maxYaw=Math.max(maxYaw,dy); } lastY=G.rotation.y;
   if (frames%15===0) tl.push([+t.toFixed(1), +dR.toFixed(0), +h.off.toFixed(2), +(G.rotation.y).toFixed(2), +(W.v||0).toFixed(2), h.stop>0?1:0]); }
  return {mode:old?'alt':'neu', reactAbstand:react, maxSeitwaerts:+maxV.toFixed(2), maxDrehung:+maxYaw.toFixed(2), zeit:tl}; };
 out.neu=run(false); out.alt=run(true); window.OLD_HIKECALM=undefined; hikeReset(); HIKE.t=6; return out; })()
