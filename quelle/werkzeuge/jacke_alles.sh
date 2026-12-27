#!/bin/bash
# Regenjacke komplett neu rechnen (ca. 90 s): Aufnahme der Haltung → Jackennetz → Stoff an/aus → Spieldateien → Bau. Einmalig vorher: python3.13 -m venv /tmp/bv && /tmp/bv/bin/pip install numpy scipy pillow numba bpy
# Aufruf: werkzeuge/jacke_alles.sh [an|aus]   (ohne Angabe beide); danach tests/tjkblatt.js für den Bilderbogen
set -e; cd "$(dirname "$0")"; P=/tmp/bv/bin/python; mkdir -p /tmp/jk; W=${1:-an aus}
(cd .. && python3 build_gpu.py >/dev/null 2>&1); (cd ../tests && OUT=/tmp/jkcap node tjkcap.js); [ -f /tmp/jk/mesh.npz ] || $P jacke_bau.py /tmp/jkcap ../rtex/kleid.png /tmp/jk/mesh.npz
for i in $W; do ( $P jacke_sim.py $i /tmp/jkcap /tmp/jk/mesh.npz /tmp/jk/$i.npz > /tmp/jk/$i.log 2>&1 && $P jacke_pack.py /tmp/jkcap $i /tmp/jk/$i.npz ../rtex/jacke_$i.bin || tail -5 /tmp/jk/$i.log ) & done; wait
(cd .. && python3 build_gpu.py >/dev/null 2>&1); echo fertig
