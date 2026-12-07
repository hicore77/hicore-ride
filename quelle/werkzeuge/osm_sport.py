"""0.82.0: Laufbahnen (leisure=track) aus OpenStreetMap für die Welt Zittau -> quelle/zg2/sport.json (window.ZGSPORT).
Spielfelder und Parkplätze selbst kommen weiter aus zg2/osm_obj.json (werkzeuge/osm_objekte.py, Belag in a[3]).
Läuft in der Higgsfield-Sandbox (Overpass ist aus der Cloud gesperrt; Spiegel maps.mail.ru ging am 07.12.2026):
   python3 osm_sport.py holen    -> q1.json (Overpass)
   python3 osm_sport.py packen   -> sport.json
Format: t = [[sport, belag, art, geo, (innen)], ...]; art 0 = Fläche (Sprintgerade, Anlauf) als Ring [x,z,...],
        1 = Mittellinie eines Ovals [x,z,...], 2 = Relation: geo = [Außenringe], innen = [Innenringe]. Weltkoordinaten wie im Spiel, 0,1 m.
Lizenz: ODbL (Quelle im Spiel genannt)."""
import json,math,sys,urllib.request,urllib.parse
BB=(50.7958,14.6181,50.9648,14.8146)
Q='[out:json][timeout:170];(nwr({b})[leisure=track];);out geom;'
lat0,lon0=50.85,14.74;K=111320*math.cos(lat0*math.pi/180)
def xy(p): return (round((p['lon']-lon0)*K,1),round(-(p['lat']-lat0)*111320,1))
def dp(P,eps):
  if len(P)<3: return P
  a,b=P[0],P[-1]; dx,dz=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dz) or 1e-9; im,md=0,-1
  for i in range(1,len(P)-1):
    d=abs((P[i][0]-a[0])*dz-(P[i][1]-a[1])*dx)/L if L>1e-6 else math.dist(P[i],a)
    if d>md: md,im=d,i
  if md>eps: return dp(P[:im+1],eps)[:-1]+dp(P[im:],eps)
  return [a,b]
def simp(r):
  if r[0]==r[-1] and len(r)>8:
    m=len(r)//2; r=dp(r[:m+1],0.35)[:-1]+dp(r[m:],0.35)
  return [v for p in r for v in p]
def rings(ms):
  segs=[[xy(p) for p in m['geometry']] for m in ms if m.get('geometry')]; out=[]
  while segs:
    r=segs.pop(0); ch=True
    while r[0]!=r[-1] and ch:
      ch=False
      for i,s in enumerate(segs):
        if s[0]==r[-1]: r+=s[1:]; segs.pop(i); ch=True; break
        if s[-1]==r[-1]: r+=s[::-1][1:]; segs.pop(i); ch=True; break
    out.append(r)
  return out
if sys.argv[1]=='holen':
  q=Q.replace('{b}',','.join(map(str,BB)))
  r=urllib.request.Request('https://maps.mail.ru/osm/tools/overpass/api/interpreter',data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'hicore-ride (game map tool)'})
  open('q1.json','wb').write(urllib.request.urlopen(r,timeout=200).read()); sys.exit()
D=json.load(open('q1.json')); T=[]
for e in D['elements']:
  t=e.get('tags',{})
  if t.get('leisure')!='track': continue
  sp=t.get('sport',''); sf=t.get('surface','')
  if sp in('toboggan','bmx'): continue   # Rodelbahn, Bikeplatz: keine Laufbahn
  if e['type']=='way':
    g=[xy(p) for p in e['geometry']]
    if len(g)<3: continue
    ar=t.get('area')=='yes' or (g[0]==g[-1] and len(g)<=6)
    T.append([sp,sf,0 if ar else 1,simp(g)])
  elif e['type']=='relation':
    o=rings([m for m in e['members'] if m['role']!='inner']); i=rings([m for m in e['members'] if m['role']=='inner'])
    T.append([sp,sf,2,[simp(r) for r in o],[simp(r) for r in i]])
open('sport.json','w').write(json.dumps({'t':T,'src':'OpenStreetMap (ODbL) '+D['osm3s']['timestamp_osm_base'][:10]},separators=(',',':')))
print(len(T))
