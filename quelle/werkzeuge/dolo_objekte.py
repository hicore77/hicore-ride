"""0.90.0 (Heiko 07.12.2026: Dolomiten-Orte wie in echt, „auch die Gärten und Parkplätze und was es da ringsherum noch gibt“):
Objekte aus OpenStreetMap für die Dolomitenwelt im selben Format wie zg2/osm_obj.json (window.ZGOBJ, siehe osm_objekte.py), dazu
Fußgängerzonen und Plätze (Corso Italia, Piazza Dibona …) als Fläche 'platz' mit Belag.
Holen in der Higgsfield-Sandbox (Overpass ist aus der Cloud gesperrt, braucht User-Agent): Abfrage siehe Q unten, Ergebnis obj.json
(Ausschnitt 46.38–46.60 N, 11.87–12.25 O), Übertragung als Graustufen-PNG (siehe UEBERGABE, Datenweg Sandbox → Cloud).
   python3 dolo_objekte.py obj.json   -> quelle/dolo/osm_obj.json (build_gpu.py hängt es als DLDATA.ZGOBJ an)
Lizenz: ODbL (Quelle im Spiel genannt). Braucht shapely."""
import json,math,collections,sys,os
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union
Q='''[out:json][timeout:240];
( node({b})[amenity~"^(bench|shelter|waste_basket|bbq|drinking_water|toilets|hunting_stand|bicycle_parking|parking|recycling|post_box|vending_machine|charging_station|fountain)$"];
  node({b})[leisure~"^(picnic_table|firepit|playground|bird_hide)$"]; node({b})[tourism~"^(information|viewpoint|picnic_site|attraction|artwork|camp_site)$"];
  node({b})[historic~"^(wayside_cross|wayside_shrine|memorial|boundary_stone|monument)$"]; node({b})[man_made~"^(tower|cross|flagpole|mast)$"];
  node({b})[natural~"^(stone|rock|spring|tree)$"]; node({b})[highway~"^(street_lamp|bus_stop|give_way|stop)$"]; node({b})[power~"^(pole|tower|substation|transformer)$"];
  node({b})[emergency=fire_hydrant]; node({b})[barrier~"^(gate|swing_gate|lift_gate|bollard|block|cycle_barrier)$"];
  way({b})[amenity~"^(parking|shelter)$"]; way({b})[leisure~"^(pitch|playground|picnic_table|track)$"]; way({b})[tourism~"^(camp_site|caravan_site|picnic_site)$"];
  way({b})[man_made~"^(pier|tower)$"]; way({b})[barrier~"^(fence|hedge|wall|retaining_wall|guard_rail)$"]; way({b})[natural~"^(tree_row|scrub)$"];
  way({b})[power~"^(line|minor_line)$"]; way({b})[highway=pedestrian]; way({b})[place=square]; way({b})["area:highway"]; way({b})[highway=footway][area=yes];
  way({b})[name~"Regoles"]; node({b})[name~"Regoles"]; ); out geom;'''
LAT0,LON0=46.49,12.06; KX=111320*math.cos(math.radians(LAT0))
def xy(la,lo): return [round((lo-LON0)*KX,1),round(-(la-LAT0)*111320,1)]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'osm_objekte.py')).read()
exec(src[src.index('def kind'):src.index("if sys.argv[1]==")])   # gleiche Arten wie Zittau
INF={('highway','street_lamp'):'laterne',('power','pole'):'strommast',('power','tower'):'hochspannung',('highway','bus_stop'):'haltestelle',('emergency','fire_hydrant'):'hydrant',
     ('amenity','post_box'):'briefkasten',('barrier','gate'):'tor',('barrier','swing_gate'):'tor',('barrier','lift_gate'):'schranke',('barrier','bollard'):'poller',('barrier','block'):'blockstein',
     ('barrier','cycle_barrier'):'drehkreuz',('amenity','recycling'):'container',('amenity','vending_machine'):'automat',('amenity','charging_station'):'ladesaeule',('amenity','fountain'):'brunnen',
     ('highway','give_way'):'vorfahrt',('highway','stop'):'stopp',('power','substation'):'umspann',('power','transformer'):'umspann'}
LIN={('power','minor_line'):'leitung',('power','line'):'hleitung'}
def kind2(t,typ):
  for (a,b),k in INF.items():
    if t.get(a)==b and typ=='node': return k
  if t.get('man_made') in('mast','tower') and t.get('tower:type')=='communication' and typ=='node': return 'funkmast'
  for (a,b),k in LIN.items():
    if t.get(a)==b and typ=='way': return k
  return kind(t)
d=json.load(open(sys.argv[1])); P=collections.defaultdict(list); A=[]; Lns=[]; c=collections.Counter(); PED=[]; FN=[]
for e in d['elements']:
  t=e.get('tags',{})
  if t.get('highway') in('pedestrian','footway') or t.get('place')=='square' or t.get('area:highway') in('footway','pedestrian'):
    if e['type']=='way' and e.get('geometry'):
      g=[xy(p['lat'],p['lon']) for p in e['geometry'] if p]; sf=t.get('surface','')
      if sf in('unpaved','ground','dirt','gravel','grass','compacted'): continue
      closed=len(g)>3 and g[0]==g[-1] and (t.get('area')=='yes' or t.get('place')=='square' or 'area:highway' in t)
      if closed: PED.append((Polygon(g).buffer(0),sf or 'paving_stones',t.get('name','')))
      elif t.get('highway')=='pedestrian' and len(g)>1:
        w=float(t.get('width','6').split()[0]) if t.get('width','').replace('.','',1).isdigit() else 6.0
        PED.append((LineString(g).buffer(w/2,cap_style=2,join_style=2),sf or 'sett',t.get('name','')))
    continue
  b=t.get('barrier')
  if e['type']=='way' and b in('fence','wall','city_wall','retaining_wall') and e.get('geometry'):   # Zäune/Mauern für die Kachel-Zäune (gtFenceGen): 0 Maschendraht, 1 Holz, 2 Mauer, 3 Stützmauer
    ft=t.get('fence_type',''); ty=3 if b=='retaining_wall' else 2 if b in('wall','city_wall') else 0 if ft in('chain_link','metal','wire','mesh','railing','metal_bars') else 1
    FN.append([ty,[v for p in e['geometry'] if p for v in xy(p['lat'],p['lon'])]]); c['zaun%d'%ty]+=1
  k=kind2(t,e['type'])
  if k in('fence','wall'): continue
  if k=='parking' and e['type']=='node': continue   # Punkt-Parkplätze (meist Einfahrt eines Flächenparkplatzes) weglassen
  if not k: continue
  c[k]+=1; nm=t.get('name','')
  if e['type']=='node':
    q=xy(e['lat'],e['lon'])
    try: dr=round(float(t.get('direction')))
    except: dr=None
    P[k].append(q+([dr] if dr is not None else [])+([nm] if nm and k in('sehensw','rastplatz','aussicht','denkmal','turm:observation','shelter','camp','haltestelle') else []))
  else:
    g=[xy(p['lat'],p['lon']) for p in e.get('geometry',[]) if p]
    if len(g)<2: continue
    fl=[v for p in g for v in p]; closed=g[0]==g[-1]
    if k in('fence','hedge','wall','baumreihe','steg','leitung','hleitung') and not (k=='steg' and closed): Lns.append([k,fl])
    else:
      a=[k,fl,nm,t.get('surface',''),t.get('parking','') if k=='parking' else '']
      while len(a)>2 and a[-1]=='': a.pop()
      A.append(a)
# Fußgängerzonen/Plätze: Flächen je Belag vereinigen (Linien-Puffer überlappen die Flächen), kleine Reste weg
by=collections.defaultdict(list)
for g,sf,nm in PED: by['sett' if sf in('sett','cobblestone','unhewn_cobblestone') else 'asphalt' if sf in('asphalt','concrete') else 'paving_stones'].append(g)
done=None
for sf in('paving_stones','sett','asphalt'):
  if not by[sf]: continue
  u=unary_union(by[sf])
  if done is not None: u=u.difference(done)
  done=u if done is None else done.union(u)
  for p in getattr(u,'geoms',[u]):
    if p.geom_type!='Polygon' or p.area<25: continue
    p=p.simplify(0.4); ex=[v for q in list(p.exterior.coords) for v in (round(q[0],1),round(q[1],1))]
    A.append(['platz',ex,'',sf]); c['platz']+=1
print(sorted(c.items(),key=lambda x:-x[1]))
s=json.dumps({'p':P,'a':A,'l':Lns,'fn':FN,'src':'OpenStreetMap (ODbL) '+d['osm3s']['timestamp_osm_base'][:10]},separators=(',',':'),ensure_ascii=False)
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','dolo','osm_obj.json'); open(out,'w').write(s); print(len(s))
