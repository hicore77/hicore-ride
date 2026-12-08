// 0.134.0: Bild fürs Handy (gfxShot) und „Seite neu laden, Fahrt geht weiter“ (gfxReloadRide) im Simulationsmodus. W=insel|zittau OUT=ordner
const {chromium}=require('playwright'); const serve=require('./serve'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
 const ctx=await b.newContext({viewport:{width:960,height:540}}); await serve(ctx); const p=await ctx.newPage(); const out=process.env.OUT||'/tmp/tgfxr'; fs.mkdirSync(out,{recursive:true});
 p.on('pageerror',e=>console.log('PE',(e.stack||e.message).slice(0,300))); p.on('console',m=>{ const t=m.text(); if (/Grafik|Fortsetz|fortsetz/.test(t)) console.log('  [log]',t.slice(0,200)); });
 await p.addInitScript(()=>{ try{ localStorage.setItem('hicoreRide.gfx','0.7'); localStorage.setItem('hicoreRide.gfxUser','1'); }catch(e){} });
 const W=process.env.W||'insel', AT=process.env.AT?JSON.parse(process.env.AT):null;
 await p.goto('http://127.0.0.1:8765/index.html?gl=1'); await p.waitForFunction(()=>window.glbRiderReady,null,{timeout:800000});
 await p.evaluate(([w,at])=>{ if (at) START_PICK={x:at[0],z:at[1],n:'Test'}; selWorld=w; $('bots').value='0'; BIKE='road'; $('bSim').click(); },[W,AT]); await p.waitForFunction(()=>S.running,null,{timeout:1500000,polling:300});
 await p.evaluate(()=>{ $('simW').value=300; });
 const wait=n=>p.evaluate(n=>new Promise(r=>{ const f0=FRC; const iv=setInterval(()=>{ if (FRC>=f0+n){ clearInterval(iv); r(); } },100); }),n);
 await wait(120);
 const shot=await p.evaluate(async()=>{ const bl=await gfxShot(); const u=new Uint8Array(await bl.arrayBuffer()); let s=''; for (let i=0;i<u.length;i+=0x8000) s+=String.fromCharCode.apply(null,u.subarray(i,i+0x8000)); return {n:u.length, b64:btoa(s)}; });
 fs.writeFileSync(out+'/handybild.jpg', Buffer.from(shot.b64,'base64')); console.log('Bild', shot.n, 'Byte');
 const before=await p.evaluate(()=>({odo:Math.round(S.odo), t:Math.round(S.time), tr:track.length, pos:[Math.round(me.g.position.x),Math.round(me.g.position.z)], w:builtWorld}));
 console.log('vorher', JSON.stringify(before));
 await Promise.all([p.waitForNavigation({timeout:120000}), p.evaluate(()=>gfxReloadRide())]);
 for (let i=0;i<400;i++){ const st=await p.evaluate(()=>({run:!!(typeof S!=='undefined'&&S.running), btn:!!document.getElementById('bResume'), rdy:!!window.glbRiderReady, gate:(()=>{ try{ return GATE.ok(); }catch(e){ return 'x'; } })(), res:!!localStorage.getItem('hicoreRide.resume'), ls:(document.getElementById('loadbox')||{}).style?.display+' '+(document.getElementById('loadstep')||{}).textContent, menu:document.getElementById('menu').style.display, sel:window.selWorld, bw:window.builtWorld||null, ld:!!window.LOADING})).catch(e=>({err:String(e).slice(0,80)})); if (i%10===0) console.log('warte', JSON.stringify(st)); if (st.run) break; await new Promise(r=>setTimeout(r,3000)); }
 await wait(30);
 const after=await p.evaluate(()=>({odo:Math.round(S.odo), t:Math.round(S.time), tr:track.length, pos:[Math.round(me.g.position.x),Math.round(me.g.position.z)], w:builtWorld, sim:S.sim}));
 console.log('nachher', JSON.stringify(after));
 const ok=after.w===before.w && after.odo>=before.odo-5 && after.t>=before.t-2 && after.tr>=before.tr-2 && Math.hypot(after.pos[0]-before.pos[0],after.pos[1]-before.pos[1])<80;
 console.log(ok?'OK':'FEHLER', 'Abstand Ort', Math.round(Math.hypot(after.pos[0]-before.pos[0],after.pos[1]-before.pos[1])),'m');
 await p.screenshot({path:out+'/nach_neuladen.jpg',quality:85,type:'jpeg'});
 await b.close(); })();
