#!/bin/bash
# Regenjacke komplett neu rechnen (ca. 3 min): Aufnahme der Haltung → Jackennetz → Stoff an/aus für Fahrer und Radfahrerin → Spieldateien → Bau. Einmalig vorher: python3.13 -m venv /tmp/bv && /tmp/bv/bin/pip install numpy scipy pillow numba bpy
# Nötig nach jeder Änderung an JK2.AN/AUS, an der Fahrerhaltung oder an der Form der Trikottaschen (TASCHE.hoch: der Stoff stößt daran an).
# Aufruf: werkzeuge/jacke_alles.sh ["an"|"aus"|"an aus"] [""|f|"m f"]   (ohne Angabe beide Abläufe, m = Fahrer, f = Radfahrerin, ohne Angabe beide); danach tests/tjkblatt.js (BOT=1 = Radfahrerin) für den Bilderbogen
# Taschennetz selbst (Lage auf dem Rücken, Bild): taschen_bau.py, nur nach Änderung an rider.glb
set -e; cd "$(dirname "$0")"; P=/tmp/bv/bin/python; mkdir -p /tmp/jk; W=${1:-an aus}; F=${2:-m f}
(cd .. && python3 build_gpu.py >/dev/null 2>&1)
for f in $F; do u=; b=; [ $f = f ] && u=_f && b=1; (cd ../tests && BOT=$b OUT=/tmp/jkcap$u node tjkcap.js); [ -f /tmp/jk/mesh$u.npz ] || $P jacke_bau.py /tmp/jkcap$u ../rtex/kleid.png /tmp/jk/mesh$u.npz; done
for f in $F; do u=; [ $f = f ] && u=_f; for i in $W; do ( $P jacke_sim.py $i /tmp/jkcap$u /tmp/jk/mesh$u.npz /tmp/jk/$i$u.npz > /tmp/jk/$i$u.log 2>&1 && $P jacke_pack.py /tmp/jkcap$u $i /tmp/jk/$i$u.npz ../rtex/jacke_$i$u.bin || tail -n 5 /tmp/jk/$i$u.log ) & done; done; wait
(cd .. && python3 build_gpu.py >/dev/null 2>&1); echo fertig
