// 0.35.1: Kurveninneres Pedal beim Rollen. Sucht auf der Zittau-Hauptrunde je eine klare Links- und Rechtskurve, misst für beide Fahrtrichtungen und alle Räder,
// welcher Fuß (Figur LeftFoot/RightFoot) und welches Pedal (Rad-Pedal links/rechts in Fahrtrichtung) oben steht. OLD=1 setzt OLD_COASTSIDE (alter Zustand).
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const ctx=await b.newContext({viewport:{width:480,height:300}}); await require('./serve')(ctx);
 const p=await ctx.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(e.message)); if (process.env.OLD) await p.addInitScript(()=>{ window.OLD_COASTSIDE=true; });
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:600000});
 const r=await p.evaluate(()=>{ selWorld='zittau'; WORLD=WORLDS.find(x=>x.id==='zittau'); const D=gnData(); const R=gnRG(); const main=gRoute(R.loop.map(([e,dir])=>({e,dir})),''); NET={main,cur:main,graph:true,appl:new Set(),rc:{'':main}}; setRoute(main);
   const V=THREE.Vector3, out=[];
   const side=(d,dr)=>{ const p0=posAt(d), f=posAt(d+dr*2).sub(p0).normalize(), p1=posAt(d+dr*20).sub(p0); return p1.x*(-f.z)+p1.z*f.x; };   // >0: Kurve nach rechts (in Fahrtrichtung)
   const ta=(d,dr)=>{ const h0=headingAt(d), h1=headingAt(d+dr*14.4); return Math.atan2(Math.sin(h1-h0),Math.cos(h1-h0)); };
   // stärkste Links- und Rechtskurve vorwärts suchen
   let bl=null, br=null; for (let d=300; d<Math.min(40000,L-100); d+=7){ const s=side(d,1); if (s<0&&(!bl||s<bl.s)) bl={d,s}; if (s>0&&(!br||s>br.s)) br={d,s}; }
   for (const bk of ['road','gravel','mtb']){ setRiderBike(me,bk);
     for (const [d0,dr] of [[bl.d,1],[br.d,1],[bl.d+20,-1],[br.d+20,-1]]){ S.dist=d0; S.dir=dr; const sd=side(d0,dr); me.turnAhead=ta(d0,dr); me.stairK=0; me.crankAng=1.0;
       placeRider(me,d0,1,dr<0); for (let i=0;i<80;i++) animRider(me,0,8,0.05,0);
       me.g.updateMatrixWorld(true); const B=me.glb&&me.glb.B, L=o=>me.g.worldToLocal(o.getWorldPosition(new V()));
       // Weltlage: rechts in Fahrtrichtung
       const hd=headingAt(d0)+(dr<0?Math.PI:0), rt=new V(-Math.cos(hd),0,Math.sin(hd));
       const W=o=>{ const w=o.getWorldPosition(new V()).sub(me.g.position); return {side:+w.dot(rt).toFixed(2), y:+w.y.toFixed(2)}; };
       const pd=me.pedals.map(W), ft=B?{L:W(B.LeftFoot),R:W(B.RightFoot)}:null;
       const pedR=pd[0].side>pd[1].side?pd[0]:pd[1], pedL=pd[0].side>pd[1].side?pd[1]:pd[0];
       const kurve=sd>0?'rechts':'links', obenPedal=pedR.y>pedL.y?'rechts':'links', obenFuss=ft?(ft.R.y>ft.L.y?'rechts':'links'):'-', fussSeiteOk=ft?(ft.R.side>ft.L.side):null;
       out.push({bk, dir:dr, d:d0, kurve, ta:+me.turnAhead.toFixed(2), crank:+(((me.crankAng%(2*Math.PI))+2*Math.PI)%(2*Math.PI)).toFixed(2), obenPedal, obenFuss, fussSeiteOk, ok:obenPedal===kurve&&obenFuss===kurve}); } }
   return out; });
 r.forEach(x=>console.log(JSON.stringify(x))); console.log('alle ok:', r.every(x=>x.ok)); console.log('Fehler:', errs.length?errs.join('\n'):'none'); await b.close(); })();
