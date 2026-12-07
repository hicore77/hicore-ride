"""0.78.0: Schilder aus OpenStreetMap für die Welt Zittau: Verkehrszeichen mit Fahrtrichtung, Ortstafeln, Wegweiser-Ziele (destination), Orte mit Einwohnern.
Läuft in der Higgsfield-Sandbox (Overpass und die OSM-API sind aus der Cloud gesperrt, beide brauchen einen User-Agent):
   python3 osm_schilder.py holen     -> s.json   (Overpass; ist es überlastet, mehrfach versuchen, mehrere Server stehen in HOSTS)
   python3 osm_schilder.py eltern    -> par.json, co.json (OSM-API: zu jedem Schild-Punkt die Straße und die Nachbarpunkte, daraus die Fahrtrichtung;
                                        ca. 250 Abfragen, 2 Minuten; geht auch, wenn Overpass überlastet ist)
   python3 osm_schilder.py packen    -> schilder.json (Weltkoordinaten x/z wie im Spiel) und schilder.png (gzip als Graustufen-PNG zum Übertragen)
In der Cloud: PNG lesen, 4 Byte Länge + gzip -> quelle/zg2/schilder.json. build_gpu.py hängt es als window.ZGSCH an data/zittau.js. Lizenz: ODbL.
Format:
  vz = [[x, z, fx, fz, Zeichen, Seite, Straßenart], ...]   fx/fz = Fahrtrichtung des Verkehrs, für den das Zeichen gilt (0,0 = unbekannt); Zeichen wie in OSM ("DE:205", "DE:274[50]")
  cl = [[x, z, Name, Vorsatz, fx, fz, beide], ...]         Ortstafel, fx/fz = Fahrtrichtung in den Ort hinein
  ds = [[Art, x0, z0, x1, z1, xe, ze, xv, zv, Ziele, Nummer, Farbe, Straßennummer], ...]
       Art p = destination am Straßenstück (gilt ab dessen Anfang x0/z0 in Richtung x1/z1), l = destination:lanes (gilt vor dessen Ende xe/ze); Stück schon in Fahrtrichtung gedreht
  pl = [[Name, x, z, Art (t Stadt, v Dorf, h Weiler), Einwohner, deutscher Name], ...]   Orte auch außerhalb der Karte (für Fernziele)
"""
import json,math,gzip,collections,sys,os,time,urllib.request,urllib.parse
BB='50.7958,14.6181,50.9648,14.8146'; WEIT='50.70,14.45,51.05,15.05'
HOSTS=['overpass-api.de','overpass.private.coffee','maps.mail.ru/osm/tools/overpass','overpass.osm.jp']
UA={'User-Agent':'hicore-ride (game map tool)','Accept':'application/json'}
Q='''[out:json][timeout:170];
(
 node(%(b)s)[traffic_sign];
 node(%(b)s)[highway~"^(give_way|stop)$"];
 node(%(b)s)[place~"^(city|town|village|hamlet|suburb)$"];
 node(%(w)s)[place~"^(city|town|village)$"];
 relation(%(b)s)[type=destination_sign];
 way(%(b)s)[highway][~"^destination"~"."];
 way(%(b)s)[highway~"^(primary|secondary|tertiary|trunk)"][ref];
);
out geom;'''%{'b':BB,'w':WEIT}
lat0,lon0=50.85,14.74;K=111320*math.cos(lat0*math.pi/180)
def xy(la,lo): return [round((lo-lon0)*K,1),round(-(la-lat0)*111320,1)]
def get(u,data=None):
  err=None
  for k in range(4):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u,data=data,headers=UA),timeout=175))
    except Exception as ex: err=ex; time.sleep(3)
  print('FEHLER',u[:90],err); return None
def schildpunkte(E): return [e for e in E if e['type']=='node' and ('traffic_sign' in e.get('tags',{}) or e['tags'].get('highway') in('give_way','stop'))]
cmd=sys.argv[1] if len(sys.argv)>1 else ''
if cmd=='holen':
  for i in range(12):
    for h in HOSTS:
      r=get('https://%s/api/interpreter'%h,urllib.parse.urlencode({'data':Q}).encode())
      if r and len(r.get('elements',[]))>50: json.dump(r,open('s.json','w')); print('ok',h,len(r['elements'])); sys.exit()
    time.sleep(10)
  sys.exit('Overpass nicht erreichbar')
if cmd=='eltern':
  N=schildpunkte(json.load(open('s.json'))['elements']); out=json.load(open('par.json')) if os.path.exists('par.json') else {}
  for i,n in enumerate(N):
    k=str(n['id'])
    if k in out: continue
    r=get('https://api.openstreetmap.org/api/0.6/node/%s/ways.json'%k)
    out[k]=[[w['id'],w.get('tags',{}).get('highway',''),w.get('tags',{}).get('oneway',''),w['nodes']] for w in (r or {}).get('elements',[]) if 'highway' in w.get('tags',{})]
    if i%40==0: json.dump(out,open('par.json','w')); print(i,flush=True)
  json.dump(out,open('par.json','w')); need=set()
  for n in N:
    for w in out[str(n['id'])]:
      L=w[3]
      if n['id'] not in L: continue
      j=L.index(n['id'])
      for q in (j-1,j+1):
        if 0<=q<len(L): need.add(L[q])
  need=sorted(need); co={}
  for a in range(0,len(need),150):
    r=get('https://api.openstreetmap.org/api/0.6/nodes.json?nodes='+','.join(map(str,need[a:a+150])))
    for e in r['elements']: co[str(e['id'])]=[e['lat'],e['lon']]
  json.dump(co,open('co.json','w')); print('fertig',len(out),len(co)); sys.exit()
if cmd!='packen': sys.exit(__doc__)
d=json.load(open('s.json'));E=d['elements']; par=json.load(open('par.json')); co=json.load(open('co.json'))
RANK={'trunk':0,'primary':1,'secondary':2,'tertiary':3,'unclassified':4,'residential':5,'living_street':6,'service':7,'track':8}
def wdir(n):
  ws=[w for w in par.get(str(n['id']),[]) if n['id'] in w[3]]
  if not ws: return None
  ws.sort(key=lambda w:RANK.get(w[1].replace('_link',''),9)); w=ws[0]; L=w[3]; j=L.index(n['id'])
  a=L[j-1] if j>0 else n['id']; b=L[j+1] if j+1<len(L) else n['id']
  pa=xy(*co[str(a)]) if str(a) in co else xy(n['lat'],n['lon']); pb=xy(*co[str(b)]) if str(b) in co else xy(n['lat'],n['lon'])
  dx,dz=pb[0]-pa[0],pb[1]-pa[1]; l=math.hypot(dx,dz)
  return [dx/l,dz/l,w[1]] if l>=0.5 else None
def trav(n,t):
  dr=t.get('traffic_sign:direction') or t.get('direction') or ''; w=wdir(n)
  if dr in('forward','backward'):
    if not w: return [0,0],dr
    s=1 if dr=='forward' else -1; return [round(s*w[0],3),round(s*w[1],3)],dr
  try: a=float(dr)*math.pi/180; return [round(-math.sin(a),3),round(math.cos(a),3)],'deg'   # Zahl = Himmelsrichtung, in die das Schild zeigt
  except: return [0,0],dr
vz=[];cl=[];c=collections.Counter()
for e in schildpunkte(E):
  t=e['tags']; ts=t.get('traffic_sign'); p=xy(e['lat'],e['lon']); tv,dr=trav(e,t)
  if ts=='city_limit': cl.append(p+[t.get('name',''),t.get('name:prefix',''),tv[0],tv[1],1 if dr=='both' else 0]); c['cl:'+('dir' if tv!=[0,0] else 'nodir')]+=1; continue
  w=wdir(e); vz.append(p+[tv[0],tv[1],ts or ('DE:205' if t.get('highway')=='give_way' else 'DE:206'),t.get('side','')[:1],(w[2] if w else '')]); c['vz:'+('dir' if tv!=[0,0] else 'nodir')]+=1
ds=[]; OKH={'primary','secondary','tertiary','unclassified','residential','trunk','primary_link','secondary_link','tertiary_link','trunk_link','living_street'}
for e in E:
  t=e.get('tags',{})
  if e['type']!='way' or t.get('highway') not in OKH: continue
  g=[xy(p['lat'],p['lon']) for p in e['geometry']]
  def add(kind,names,rev,ref,col):
    G=g[::-1] if rev else g; a=G[min(2,len(G)-1)]; b=G[max(0,len(G)-3)]
    ds.append([kind,G[0][0],G[0][1],a[0],a[1],G[-1][0],G[-1][1],b[0],b[1],names,ref or '',col or '',t.get('ref','')])
  for suf,rev in ((':forward',False),(':backward',True),('',False)):
    v=t.get('destination'+suf)
    if v: add('p',v,rev,t.get('destination:ref'+suf),t.get('destination:colour'+suf))
    v=t.get('destination:lanes'+suf)
    if v: add('l',v,rev,t.get('destination:ref:lanes'+suf),t.get('destination:colour:lanes'+suf))
pl=[]
for e in E:
  t=e.get('tags',{})
  if e['type']=='node' and 'place' in t and t.get('name'):
    try: pop=int(t.get('population','0').replace('.','').replace(' ',''))
    except: pop=0
    p=xy(e['lat'],e['lon']); pl.append([t['name'],round(p[0]),round(p[1]),t['place'][0],pop,t.get('name:de','')])
print(c,len(vz),len(cl),len(ds),len(pl))
s=json.dumps({'vz':vz,'cl':cl,'ds':ds,'pl':pl,'src':'OpenStreetMap (ODbL) '+d['osm3s']['timestamp_osm_base'][:10]},separators=(',',':'),ensure_ascii=False).encode()
open('schilder.json','wb').write(s)
from PIL import Image
z=gzip.compress(s,9); w=512; h=math.ceil((len(z)+4)/w); b=len(z).to_bytes(4,'big')+z; b+=bytes(w*h-len(b))
Image.frombytes('L',(w,h),b).save('schilder.png',optimize=True); print(len(s),len(z))
