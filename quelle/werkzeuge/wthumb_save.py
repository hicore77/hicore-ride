# 0.127.0: Ergebnis von tests/twmap_snip.js (JSON) als quelle/wthumb/<welt>.jpg speichern, km/Hm ausgeben
import sys, json, base64, os
D=os.path.dirname(os.path.abspath(__file__))+'/../wthumb/'
for f in sys.argv[1:]:
    r=json.load(open(f)); b=base64.b64decode(r['jpg'].split(',',1)[1]); open(D+r['id']+'.jpg','wb').write(b)
    print(r['id'], r['km'], 'km', r['up'], 'Hm', 'Querwege', r['xr'], len(b)//1024, 'KB')
