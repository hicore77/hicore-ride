# Orte zum Anhalten: Rastplätze, Hütten, Aussichten, Türme, Teiche -> poi.json (Liste), poise.json (je Superkante Nummern), 1 Punkt je 150 m
import json,math,collections,numpy as np
from scipy.spatial import cKDTree
K=111320*math.cos(math.radians(50.85)); xy=lambda lo,la:(round((lo-14.74)*K,1),round((50.85-la)*111320,1))
Q='/home/user/hicore-ride/quelle/'; POI=[]; H=[]; TI=[]; c=collections.Counter()
for l in open('/tmp/ovn/nodes.txt',encoding='utf8',errors='replace'):
    p=l.rstrip('\n').split('\x1f'); 
    if len(p)<4 or not p[0].lstrip('-').isdigit(): continue
    x,z=xy(int(p[0])/1e7,int(p[1])/1e7); t=dict(kv.partition('=')[::2] for kv in p[3:]); n=t.get('name:de') or t.get('name') or ''
    st=t.get('shelter_type',''); k=None
    if t.get('amenity')=='shelter': c['shelter:'+st]+=1; H.append([x,z,st,n]); k='fels' if st=='rock_shelter' else None if st in('public_transport','changing_rooms','bike','parking') else 'huette'
    elif t.get('leisure')=='picnic_table': c['picnic_table']+=1; TI.append([x,z]); k='tisch'
    elif t.get('tourism')=='picnic_site': k='rast'
    elif t.get('leisure')=='firepit': k='feuer'
    elif t.get('tourism')=='viewpoint': k='blick'
    elif t.get('man_made')=='tower' and t.get('tower:type')=='observation': k='turm'
    elif t.get('natural')=='peak' and n: k='berg'
    elif t.get('tourism')=='attraction' and n: k='ziel'
    elif t.get('historic') in('castle','ruins'): k='burg'
    elif t.get('natural')=='spring' and n: k='quelle'
    elif t.get('natural') in('rock','stone','cave_entrance') and n: k='fels'
    elif t.get('amenity') in('biergarten','cafe','restaurant') and n: k='wirt'
    if k: POI.append([k,x,z,n]); c[k]+=1
Z=json.load(open(Q+'zg2/osm_obj.json')); 
print(c); json.dump(dict(h=H,t=TI),open('/tmp/gr/huetten.json','w'),ensure_ascii=False)
S=json.load(open('/tmp/gr/se.json')); E={e[0]:e for e in json.load(open('/tmp/gr/out/dump.json'))['edges']}
P=[];I=[]
for i,o in enumerate(S['se']):
    for k,_ in o['ch']:
        q=E[k][15]
        for (ax,az),(bx,bz) in zip(zip(q[::2],q[1::2]),zip(q[2::2],q[3::2])):
            m=max(1,int(math.hypot(bx-ax,bz-az)/25)); 
            for t in range(m): P.append((ax+(bx-ax)*t/m,az+(bz-az)*t/m)); I.append(i)
T=cKDTree(P); I=np.array(I); W=dict(huette=80,tisch=60,rast=80,feuer=60,blick=120,turm=150,berg=150,ziel=120,burg=150,quelle=60,fels=90,wirt=0)
# Orte bündeln: gleiche 150-m-Umgebung zählt einmal
use=[p for p in POI if W[p[0]]]; G=cKDTree([(p[1],p[2]) for p in use]); gid=[-1]*len(use); n=0
for i in range(len(use)):
    if gid[i]<0:
        for j in G.query_ball_point((use[i][1],use[i][2]),150):
            if gid[j]<0: gid[j]=n
        n+=1
L=[[] for _ in S['se']]
for p,g in zip(use,gid):
    for i in set(I[T.query_ball_point((p[1],p[2]),W[p[0]])]): 
        if g not in L[i]: L[i].append(g)
print('Gruppen',n,'Superkanten mit Ziel',sum(1 for l in L if l)); json.dump(L,open('/tmp/gr/poise.json','w')); json.dump(POI,open('/tmp/gr/poi.json','w'),ensure_ascii=False)
