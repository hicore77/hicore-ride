# eintrag.py <wahl.json> <wpf.json>: Rundeneinträge für RD_DEF.zittau -> eintraege.txt
import json,sys
R=json.load(open(sys.argv[1])); W={r['id']:r for r in json.load(open(sys.argv[2]))}; N=json.load(open('namenwahl.json')); O=['zit','goe','loe','bau','hhu','ebe']
R.sort(key=lambda r:(int(r['g'].split('_')[1]),O.index(r['g'].split('_')[0]))); z=[]; q=lambda s:s.replace("'","’")
for r in R:
    g,k=r['g'].split('_'); w=W[r['g']]; assert w['same']; n,st,d=N[r['g']]
    z.append("    {id:'g_%s', b:'gravel', gx:1, geb:'%s', lg:%s, gr:%d, n:'%s', st:'%s', w:%s, km:%s, up:%d, d:'%s'}"%(r['g'],g,k,round(100*r['q']['g']),q(n),q(st),json.dumps(w['w'],separators=(',',':')),w['st']['km'],w['st']['up'],q(d)))
    print('%-8s %5.1f km %4d Hm %3d %% Gravel %2d %% Straße  %s (%s)'%(r['g'],w['st']['km'],w['st']['up'],round(100*r['q']['g']),round(100*(r['q']['st']+r['q']['r'])),n,st))
open('eintraege.txt','w').write(',\n'.join(z)); print(len(z),sum(map(len,z)))
