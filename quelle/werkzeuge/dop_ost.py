# 0.43.0: Luftbild-Bäume für den Oststreifen (x 6.000–10.600: Zittau-Ost, Hrádek nad Nisou, Porajów, Sieniawka), der bei 0.19.0 außerhalb
# des Erkennungsgebiets lag (dort standen nur OSM-Bäume). Erkennung wie dop_gebiet.py in der Higgsfield-Sandbox:
#   REG=6000,-14000,12000,8000 python3 dop_gebiet.py chm        (Meta-CHM 120212123.tif im Arbeitsordner)
#   REG=6000,-14000,12000,8000 python3 dop_gebiet.py alle 840   (Sachsen DOP20 RGB+CIR; mehrfach bis "fehlen 0")
#   REG=6000,-14000,12000,8000 python3 dop_gebiet.py ergaenzen 840 cz,pl   (Tschechien ČÚZK, Polen GUGiK, nur RGB)
#   REG=6000,-14000,12000,8000 python3 dop_gebiet.py packen     -> dop_gebiet.bin (Name hier: dop_ost.bin)
# Dann hier: python3 dop_ost.py dop_ost.bin  -> trägt Bäume (Typ 16+) und Sträucher (Typ 8) mit x >= 6.000 in die Kacheln ein.
# Echte OSM-Bäume (Typ < 6) haben Vorrang: Luftbild-Punkte <= 3,5 m daneben entfallen (wie dop_einfuegen.py).
# Idempotent: vorhandene Luftbild-Punkte (Typ 8/16+) mit x >= 6.000 werden vorher entfernt.
import sys,json,struct,zlib,hashlib,collections,math,numpy as np
from scipy.spatial import cKDTree
Q=__file__.rsplit('/',2)[0]+'/'; K=Q+'kacheln/'; TS=2000; X0=6000
raw=zlib.decompress(open(sys.argv[1],'rb').read()); assert raw[:4]==b'DOPC'
rx0,rz0,rx1,rz1,n=struct.unpack('<4iI',raw[4:24]); P=struct.unpack('<%dh'%(2*n),raw[24:24+4*n]); T=raw[24+4*n:24+5*n]
add=collections.defaultdict(list); C=collections.Counter()
for k in range(n):
    x2,z2,t=P[2*k],P[2*k+1],T[k]
    if x2/2<X0 or not (-10400<x2/2<10600 and -14500<z2/2<8000): continue
    add[(math.floor(x2/2/TS),math.floor(z2/2/TS))].append((x2,z2,t)); C['baum' if t>=16 else 'strauch']+=1
IDX=json.load(open(K+'index.json'))
for (I,J),L in add.items():
    fn=K+'k_%d_%d.bin'%(I,J); key='%d,%d'%(I,J)
    if key in IDX['t']:
        b=open(fn,'rb').read(); h=list(struct.unpack('<8I',b[4:36]))
    else:
        b=b'KCH1'+bytes(32); h=[0]*8
    o=36; bl=b[o:o+h[0]]; o+=h[0]; m=h[3]; tr=b[o:o+h[2]]; o+=h[2]; rest=b[o:]
    t=[(x,z,ty) for (x,z),ty in zip(struct.iter_unpack('<hh',tr[:4*m]),tr[4*m:5*m]) if not ((ty==8 or ty>=16) and x/2>=X0)]
    osm=[(x/2,z/2) for x,z,ty in t if ty<6]
    if osm:
        d,_=cKDTree(np.array(osm)).query(np.array([(x/2,z/2) for x,z,_ in L])); C['wegen_osm_weg']+=int((d<=3.5).sum()); L=[q for q,dd in zip(L,d) if dd>3.5]
    t+=L
    tr=b''.join(struct.pack('<hh',x,z) for x,z,_ in t)+bytes(ty for _,_,ty in t)
    h[2]=len(tr); h[3]=len(t); data=b'KCH1'+struct.pack('<8I',*h)+bl+tr+rest
    open(fn,'wb').write(data); IDX['t'][key]=hashlib.md5(data).hexdigest()[:8]
json.dump(IDX,open(K+'index.json','w'),separators=(',',':'))
print('eingetragen',dict(C),'Kacheln',len(add))
