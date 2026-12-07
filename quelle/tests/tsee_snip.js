// 0.102.0 See Sonneninsel: Schnipsel für sitzung.js (W=insel node sitzung.js; cp tsee_snip.js /tmp/sess/in/x.js).
// Liefert Lage/Größe des Sees, Dreiecke (Wasser, Brücke), Schilf, Modus (neu/alt), Wellenstärke und prüft per Strahl quer unter der Brücke,
// ob außer Brücke/Wasser etwas zwischen Wasser und Fahrbahn hängt (vorhang = 0 erwartet). Bild: window._camFix=[x,y,z,zx,zy,zz] setzen und {shot:'datei.jpg',wait:30} zurückgeben.
(()=>{ const S=SEE; if (!S) return {fehler:'kein See (andere Welt oder window.OLD_SEE)'}; const H=(u,w,h)=>new THREE.Vector3(S.x+S.ux*u+S.nx*w, S.y+h, S.z+S.uz*u+S.nz*w);
 const rc=new THREE.Raycaster(); rc.camera=camera; const vor=[];
 for (let u=-0.7*S.B; u<=0.7*S.B; u+=3) for (const h of [0.3,1.0,1.8]) for (const sg of [1,-1]){ const o=H(u,30*sg,h), t=H(u,0,h); rc.set(o,t.clone().sub(o).normalize()); rc.far=29; const x=rc.intersectObject(worldGroup,true).filter(q=>!/^see/.test(q.object.name))[0]; if (x) vor.push([u,h,sg,x.object.name||x.object.type,+x.distance.toFixed(1)]); }
 return {see:{d0:S.d0, x:+S.x.toFixed(1), z:+S.z.toFixed(1), B:S.B, A1:S.A1, A2:S.A2, wasser:+S.y.toFixed(2), strasse:S.yr.map(v=>+v.toFixed(2)), bruecke:+(2*S.Lb).toFixed(1)}, st:SEEW.st, modus:seeMode(), wellen:+SEEW.cur.toFixed(2), vorhang:vor.length, vorhangBsp:vor.slice(0,6)}; })()
