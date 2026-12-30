/* 0.538.0 Wege der Hand (UMG) aus dem Spiel ausgeben: B=road|gravel|mtb JS="$(cat tumgreif_snip.js)" node tradlicht.js | grep '^MESS D' | cut -c8- > /tmp/arm/dump_road.txt; danach misst werkzeuge/ich_arme/umgreifen/pruef_js.py, wie tief Hand und Finger in Hebel und Lenker stecken */
(()=>{ const k=HND.lesen(), T=window.__BIKE||me.type, G=k.g[me.type], p=new THREE.Vector3(), q=new THREE.Quaternion(), f=k.p.locker.map(x=>x.clone()), vb=VORBAU[me.type]||0, r=x=>Math.round(x*1e4)/1e4, D=(nm,w,bf,bk)=>{ HND.griff(G,k.p,w,p,q,f,1,bf,bk,null,false); console.log('MESS D '+JSON.stringify([me.type,nm,bk,[p.x,p.y,p.z+vb,q.x,q.y,q.z,q.w,...f.flatMap(a=>[a.x,a.y,a.z,a.w])].map(r)])); };
 const H=[0,1,0,0,0]; for (let i=0;i<=40;i++) D('hebel '+i/40,H,i/40,0); for (const b of [.33,.66,1]) D('zug '+b,H,1,b);
 if (!G.griff) for (const [a,b] of [[1,0],[1,2],[1,4],[0,4],[0,2],[4,2]]) for (let i=0;i<=30;i++){ const w=[0,0,0,0,0]; w[a]=1-i/30; w[b]=i/30; D('paar '+a+b+' '+(i/30).toFixed(2),w,0,0); }
 if (!G.griff) for (const a of [0,2,4]) for (let i=0;i<=30;i++){ const t=i/30*0.7, x=Math.exp(-7.5*t), w=[0,0,0,0,0]; w[a]=x; w[1]=1-x; D('brems '+a+' '+t.toFixed(2),w,Math.min(1,t*3.6),0); }
})();
