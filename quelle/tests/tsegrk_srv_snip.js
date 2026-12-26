// 0.297.0 Bestenliste mit nachgestelltem Server (Schnipsel für W=insel node sitzung.js): Test/gültig/Sieg/verloren/Serverfehler, Puls-Regel, Bild /tmp/rk2.jpg
(async()=>{ const o={}; const oS=SEGRK.srv, sb0=ACC.sb,u0=ACC.user,oR=SEG.real; const calls=[]; let rows,leads,fail=false;
 const sb={ from:t=>({ insert:async r=>{ calls.push(['insert',t,r.seg,r.t]); return {error:fail?{message:'weg'}:null}; }, upsert:async()=>({error:null}), select:()=>{ const q={eq:()=>q,order:()=>q,limit:async()=>({data:[{t:29.8,at:new Date(Date.now()-3*864e5).toISOString()}],error:null})}; return q; } }), rpc:async(n,a)=>{ calls.push(['rpc',n]); return {data:n==='seg_board'?rows:leads,error:null}; } };
 SEGRK.srv=()=>true; ACC.sb=sb; ACC.user={id:'x'}; const sg=SEG.segs().find(x=>x.id==='sprint'); const B0=SEG.bests(), X0=store.get(SEGRK.key(),{});
 const r=(me)=>[{rk:1,name:'<b>Anna</b>',t:28.9,me:false,total:9},{rk:2,name:'Bernd',t:29.5,me:false,total:9},{rk:7,name:'H',t:29.8,me:true,total:9}];
 const txt=()=>$('segrk').innerHTML.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ');
 LEAD.fresh={}; LEAD.hold={}; rows=r();
 await SEGRK.done(sg,30.4,false); o.test={txt:txt(),calls:calls.splice(0),fresh:{...LEAD.fresh}};
 await SEGRK.done(sg,29.8,true); o.gueltig={txt:txt(),calls:calls.splice(0),fresh:{...LEAD.fresh}};
 rows=[{rk:1,name:'H',t:28,me:true,total:9}]; await SEGRK.done(sg,30,true); o.fuehrtAberLangsamer={fresh:{...LEAD.fresh}};
 await SEGRK.done(sg,28,true); o.sieg={fresh:{...LEAD.fresh},j:LEAD.jerseyFor('me','std')};
 leads=[]; await LEAD.refresh(); o.verloren={fresh:{...LEAD.fresh},j:LEAD.jerseyFor('me','std'),opt:!!document.querySelector('#jersey option[value=sprint]')};
 leads=[{world:'insel',seg:'sprint'}]; await LEAD.refresh(); o.fuehrt={j:LEAD.jerseyFor('me','std'),wahl:LEAD.jerseyFor('me','sprint'),opt:!!document.querySelector('#jersey option[value=sprint]')};
 fail=true; await SEGRK.done(sg,31,true); o.serverfehler=txt();
 // Puls-Regel mit echtem real()
 const ts=S.sim,tt=trainer.type,h=S.hr; S.sim=false; trainer.type='cps'; lastData=performance.now(); S.hr=140; hrLastT=-1e9; o.ohnePuls=SEG.real(); hrLastT=performance.now(); o.mitPuls=SEG.real(); S.sim=ts; trainer.type=tt; S.hr=h;
 fail=false; rows=r(); await SEGRK.done(sg,30.4,true); SEGRK.T=1e9; store.set(SEG.key(),B0); store.set(SEGRK.key(),X0);
 document.querySelectorAll('body>div').forEach(e=>{ e.style.visibility=''; }); o.top=$('segrk').style.top; o.shot='/tmp/rk2.jpg'; o.wait=3; return o; })()
