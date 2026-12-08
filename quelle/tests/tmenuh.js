// 0.128.2 Wegehöhen: werden Weg-Punkte (lazy E.P) schon im Menü berechnet (z. B. Runde auf der großen Karte), dürfen sie nach dem Weltstart nicht mit falscher Höhe übrig bleiben.
// Ablauf: Menü, Zittau + Rad + feste Runde wählen, rdMapGeo() (wie „Auf Karte ansehen“), dann Welt starten und jede Kante der Runde + alle zwischengespeicherten Wege gegen das Gelände prüfen.
// Aufruf: [RD=g_breite] [B=gravel] [PRE='window.OLD_WAYYFIX=1'] node tmenuh.js
// Grenze 5 m: an Straßen werden Wege auf Fahrbahnhöhe angehoben (wayLiftY, bis ca. 4 m an Dämmen); der Fehler lag bei 15-470 m. Stand 0.128.2: Runde 0, alle Wege max 4,1 m.
const {chromium}=require('playwright'); const serve=require('./serve');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:1180,height:682}}); await serve(ctx); const p=await ctx.newPage();
 p.on('pageerror',e=>console.log('PE',(e.stack||e.message).slice(0,400)));
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.5'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} }); if (process.env.PRE) await p.addInitScript(process.env.PRE);
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 const RD=process.env.RD||'g_breite', B=process.env.B||'gravel';
 const m=await p.evaluate(([RD,B])=>{ selWorld='zittau'; BIKE=B; store.set(rdKey('zittau'),RD); const g=rdMapGeo(); const D=gnRG(); const L=rdgBuild(RD_DEF.zittau.find(x=>x.id===RD).w,B); const st=rdgStat(L); (window.STAIRS||[]).slice(0,50).forEach(T=>stairInit(T));   /* Höhen im Menü erzwingen (wie jeder Zugriff auf E.P) */ let c=0; D.edges.forEach(E=>{ if (E._P) c++; }); return {world:WORLD&&WORLD.id, geo:!!g, cached:c, hmMenue:st.up}; },[RD,B]);
 console.log('Menü', JSON.stringify(m));
 await p.evaluate(()=>{ $('bots').value='0'; $('bSim').click(); }); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:500});
 const r=await p.evaluate(([RID])=>{ const D=gnRG(), out={route:[], all:{n:0,bad:0,max:0,ex:[]}}; const chk=E=>{ let mx=0, at=null; for (const q of E.P){ const d=q.y-terrMeshY(q.x,q.z); if (Math.abs(d)>Math.abs(mx)){ mx=d; at=[Math.round(q.x),Math.round(q.z)]; } } return [mx,at]; };
   let acc=0; for (const en of NET.main.ents){ const E=D.edges[en.e]; if (E.xz && !E.br && !E.st){ const [mx,at]=chk(E); if (Math.abs(mx)>5) out.route.push({km:+(acc/1000).toFixed(2), e:en.e, c:E.c, mx:+mx.toFixed(1), at}); } acc+=E.len; }
   D.edges.forEach(E=>{ if (!E.xz || E.dup!=null || E.br || E.st) return;   /* alle Wege, auch noch nicht berechnete */ out.all.n++; const [mx,at]=chk(E); if (Math.abs(mx)>5){ out.all.bad++; if (out.all.ex.length<8) out.all.ex.push({e:E.k,mx:+mx.toFixed(1),at}); } if (Math.abs(mx)>Math.abs(out.all.max)) out.all.max=+mx.toFixed(1); });
   out.rd=(()=>{ try{ return RD.act&&RD.act.id; }catch(e){ return null; } })(); return out; },[RD]);
 console.log('Fahrt Runde', r.rd, 'Kanten falsch', r.route.length, JSON.stringify(r.route.slice(0,10)));
 console.log('Alle Wege (Rennrad/Gravel/MTB)', JSON.stringify(r.all));
 console.log(r.route.length||r.all.bad ? 'FEHLER' : 'OK'); await b.close(); })();
