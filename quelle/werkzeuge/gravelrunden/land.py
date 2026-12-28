# Landschaftsraster 20 m: Wald, Feld, Wiese, Wasser, Ort -> land.npz ; Höhe aus Kantenpunkten 100 m
import pyarrow.parquet as pq,shapely,numpy as np,math,json,time
from PIL import Image,ImageDraw
K=111320*math.cos(math.radians(50.85)); X0,Z0,C=-33000,-48000,20; W,H=2800,2760
def ring(d,r,v): d.polygon([((x-14.74)*K/C-X0/C,(50.85-y)*111320/C-Z0/C) for x,y in r.coords],fill=v)
def ras(polys):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for g in polys:
        for p in (g.geoms if hasattr(g,'geoms') else [g]):
            if p.geom_type!='Polygon': continue
            ring(d,p.exterior,1); [ring(d,q,0) for q in p.interiors]
    return np.array(im,dtype=bool)
def rd(f): return pq.read_table(f+'.parquet',columns=['geometry','subtype','class','names']).to_pylist()
L=rd('land');U=rd('use');A=rd('water'); g=lambda R,ok:[shapely.from_wkb(r['geometry']) for r in R if ok(r)]
wald=ras(g(L,lambda r:r['class'] in('forest','wood'))); feld=ras(g(U,lambda r:r['class']=='farmland')); wies=ras(g(U,lambda r:r['class'] in('meadow','orchard','grass'))+g(L,lambda r:r['class'] in('grassland','heath','grass'))); feu=ras(g(L,lambda r:r['class']=='wetland'))
ort=ras(g(U,lambda r:r['class'] in('residential','industrial','commercial','retail','allotments','quarry','landfill','railway','construction','brownfield')))
wp=[]; names=[]
for r in A:
    if r['class'] in('swimming_pool','wastewater','basin','reflecting_pool','stream','ditch','drain','river','spring','canal','fish_pass','waterfall','moat'): 
        if r['class']!='river': continue
    q=shapely.from_wkb(r['geometry'])
    if q.geom_type not in('Polygon','MultiPolygon'): continue
    a=q.area*K*111320
    if a<2500: continue
    wp.append(q); c=q.representative_point(); names.append([round((c.x-14.74)*K),round((50.85-c.y)*111320),round(a),r['class'],(r['names'] or {}).get('primary') or ''])
wa=ras(wp); print('Gewässer',len(wp),[n for n in sorted(names,key=lambda n:-n[2])[:40]])
E=json.load(open('out/dump.json'))['edges']; P=[];Y=[]
for e in E:
    for x,z,y in zip(e[15][::2],e[15][1::2],e[16]):
        if y is not None: P.append((x,z)); Y.append(y)
P=np.array(P);Y=np.array(Y); i=((P[:,0]-X0)//50).astype(int); j=((P[:,1]-Z0)//50).astype(int); k=j*1200+i; u,ix=np.unique(k,return_index=True)
from scipy.interpolate import LinearNDInterpolator
f=LinearNDInterpolator(P[ix],Y[ix],fill_value=0); gx,gz=np.meshgrid(np.arange(X0+50,X0+W*C,100),np.arange(Z0+50,Z0+H*C,100)); h=f(gx,gz).astype(np.float32); print(h.shape,h.min(),h.max())
np.savez_compressed('land.npz',wald=wald,feld=feld,wies=wies,wasser=wa,ort=ort,feucht=feu,h=h); json.dump(names,open('teiche.json','w'),ensure_ascii=False)
print({n:round(float(v.mean()),3) for n,v in dict(wald=wald,feld=feld,wies=wies,wasser=wa,ort=ort).items()})
im=np.zeros((H,W,3),np.uint8)+230; im[wies]=(200,225,150); im[feld]=(235,215,140); im[wald]=(70,130,70); im[ort]=(200,170,170); im[wa]=(60,120,220); Image.fromarray(im).resize((1400,1380)).save('land.png')
