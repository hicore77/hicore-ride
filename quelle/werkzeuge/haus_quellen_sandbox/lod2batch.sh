# alle LoD2-Kacheln im Spielgebiet laden und auswerten (Sandbox, im Hintergrund, bei Abbruch einfach neu starten)
cd /home/user/lod2; mkdir -p out
for e in $(seq 470 2 494); do for n in $(seq 5624 2 5648); do
  t=${e}_${n}; [ -f out/$t.json ] && continue; [ -f out/$t.none ] && continue
  c=$(curl -s -m 110 -o z_$t.zip -w "%{http_code}" "https://geocloud.landesvermessung.sachsen.de/public.php/dav/files/AyJqXpJAZJXomCb/lod2_33${e}_${n}_2_sn_citygml.zip")
  if [ "$c" != "200" ]; then touch out/$t.none; rm -f z_$t.zip; continue; fi
  unzip -oq z_$t.zip '*.gml' -d g_$t && python3 /home/user/tools/lod2parse.py g_$t/*.gml out/$t.json && echo "$t ok"
  rm -rf z_$t.zip g_$t
done; done; echo FERTIG
