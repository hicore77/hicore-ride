# 0.42.0 (Heiko 30.11.: alles, was OSM an echten Objekten führt): weitere OSM-Objektarten über Overture (theme=base/type=infrastructure, Quelle OpenStreetMap, ODbL)
# in zg2/osm_obj.json ergänzen. Bisherige Arten aus osm_objekte.py (Bänke, Papierkörbe, Hecken, Zäune …) bleiben unverändert (Abgleich 30.11.: vollständig).
# Holen (direkt aus der Cloud, S3 offen):
#   python3 overture_holen.py release/2026-11-18.0/theme=base/type=infrastructure/ infra.parquet geometry,bbox,subtype,class,names,sources,level,height,surface
#   python3 overture_objekte.py infra.parquet
# Ergebnis: neue Punktarten in p (laterne, strommast, hochspannung, haltestelle, hydrant, briefkasten, tor, schranke, poller, blockstein, container,
#   automat, ladesaeule, brunnen, vorfahrt, stopp, umspann, funkmast, drehkreuz) und Linien in l (stuetzmauer, leitung, hleitung). Erneuter Lauf ersetzt nur diese Arten.
import sys,json,math,collections,shapely,pyarrow.parquet as pq
Q=__file__.rsplit('/',2)[0]+'/'; F=Q+'zg2/osm_obj.json'
BB=(14.6181,14.8146,50.7958,50.9648); K=111320*math.cos(math.radians(50.85))
def xy(lo,la): return [round((lo-14.74)*K,1),round((50.85-la)*111320,1)]
PK={'street_lamp':'laterne','power_pole':'strommast','utility_pole':'strommast','power_tower':'hochspannung','bus_stop':'haltestelle','fire_hydrant':'hydrant',
    'post_box':'briefkasten','gate':'tor','swing_gate':'tor','lift_gate':'schranke','bollard':'poller','block':'blockstein','recycling':'container',
    'vending_machine':'automat','charging_station':'ladesaeule','fountain':'brunnen','give_way':'vorfahrt','stop':'stopp','substation':'umspann',
    'communication_tower':'funkmast','mobile_phone_tower':'funkmast','cycle_barrier':'drehkreuz','transformer':'umspann'}
LK={'retaining_wall':'stuetzmauer','minor_line':'leitung','power_line':'hleitung'}
NEW=set(PK.values())|set(LK.values())
t=pq.read_table(sys.argv[1]); D=json.load(open(F))
for k in list(D['p']):
    if k in NEW: del D['p'][k]
D['l']=[l for l in D['l'] if l[0] not in NEW]
c=collections.Counter()
for g,s,k,nm in zip(*[t.column(n).to_pylist() for n in ('geometry','subtype','class','names')]):
    g=shapely.from_wkb(g); p=g.representative_point()
    if not (BB[0]<p.x<BB[1] and BB[2]<p.y<BB[3]): continue
    if g.geom_type=='Point' and k in PK:
        if k=='substation' and s!='power': continue
        a=PK[k]; e=xy(g.x,g.y)
        if nm and nm.get('primary') and a=='haltestelle': e+=[None,nm['primary']]
        D['p'].setdefault(a,[]).append(e); c[a]+=1
    elif g.geom_type=='LineString' and k in LK:
        f=[v for lo,la in g.coords for v in xy(lo,la)]
        D['l'].append([LK[k],f]); c[LK[k]]+=1
D['src']=D.get('src','')+' · Overture 2026-11-18 (OSM) für Laternen, Masten, Haltestellen u. a.' if 'Overture' not in D.get('src','') else D['src']
json.dump(D,open(F,'w'),separators=(',',':'),ensure_ascii=False)
print(dict(c))
