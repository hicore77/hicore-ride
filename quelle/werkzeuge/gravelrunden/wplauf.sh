# wplauf.sh <wahl.json> <aus>: Wegpunkte für alle Runden der Wahl rechnen
cd /tmp/gr; node wpin.js $1 wpin.json && python3 - <<'P'
import json
R=json.load(open('/tmp/gr/wpin.json')); D=json.load(open('/tmp/gr/out/dump.json'))['nodes']
for r in R:
    v=r['ids'][0][1]; r['st']=r['st'] or [D[v][0],D[v][1]]
open('/tmp/gr/wp_run.js','w').write('window.__R='+json.dumps(R,separators=(',',':'))+';\n'+open('/tmp/gr/wp.js').read())
P
cd /tmp/mess && OUT=/tmp/gr/out/ SNIP=/tmp/gr/wp_run.js ROOT=/home/user/hicore-ride/webgpu-spiel ZEIG=100 node welt.js 2>&1 | grep -v Canvas2D; cp /tmp/gr/out/wp_run.json /tmp/gr/$2
python3 - $2 <<'P'
import json,sys
for r in json.load(open('/tmp/gr/'+sys.argv[1])):
    print(r['id'],r['n'],'via',r['vias'],r['same'],r['bad'] or '',r['st'],r['ms'])
P
