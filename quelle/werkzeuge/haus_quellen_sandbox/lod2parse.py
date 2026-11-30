# LoD2-CityGML Sachsen -> je Gebäudeteil [x,y (UTM33), Grundfläche, measuredHeight, roofType, Traufe, First, Dachfläche/Grundfläche, Dachflächen, Wurzel-ID, function, name]
import sys,xml.etree.ElementTree as ET,json,math
NS={'bldg':'http://www.opengis.net/citygml/building/1.0','gml':'http://www.opengis.net/gml'}
def T(t): p,n=t.split(':'); return '{%s}%s'%(NS[p],n)
def polys(el,surf):
    out=[]
    for s in el.iter(T('bldg:'+surf)):
        for pl in s.iter(T('gml:posList')):
            v=list(map(float,pl.text.split())); out.append([v[i:i+3] for i in range(0,len(v),3)])
    return out
def area2(P): return abs(sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P))))/2
def a3(P):
    sx=sy=sz=0
    for i in range(len(P)):
        a=P[i]; b=P[(i+1)%len(P)]; sx+=(a[1]-b[1])*(a[2]+b[2]); sy+=(a[2]-b[2])*(a[0]+b[0]); sz+=(a[0]-b[0])*(a[1]+b[1])
    return math.sqrt(sx*sx+sy*sy+sz*sz)/2
def unit(el,root,func):
    g=polys(el,'GroundSurface'); r=polys(el,'RoofSurface')
    if not g: return None
    A=0; cx=cy=0; gz=1e9
    for P in g:
        a=area2(P); A+=a; cx+=sum(p[0] for p in P)/len(P)*a; cy+=sum(p[1] for p in P)/len(P)*a; gz=min(gz,min(p[2] for p in P))
    if A<1: return None
    cx/=A; cy/=A; mh=el.find(T('bldg:measuredHeight')); rt=el.find(T('bldg:roofType')); zs=[p[2] for P in r for p in P] or [gz]
    ra=sum(a3(P) for P in r); rh=sum(area2(P) for P in r); nm=el.find(T('gml:name'))
    return [round(cx,1),round(cy,1),round(A),round(float(mh.text),1) if mh is not None else 0,int(rt.text) if rt is not None else 0,
            round(min(zs)-gz,1),round(max(zs)-gz,1),round(ra/max(rh,1),2),len(r),root,func,nm.text if nm is not None else '']
def run(fn):
    out=[]
    for ev,el in ET.iterparse(fn,events=('end',)):
        if el.tag==T('bldg:Building'):
            root=el.get('{http://www.opengis.net/gml}id'); f=el.find(T('bldg:function')); func=f.text if f is not None else ''
            parts=list(el.iter(T('bldg:BuildingPart')))
            for p in (parts or [el]):
                u=unit(p,root,func)
                if u: out.append(u)
            el.clear()
    return out
if __name__=='__main__':
    o=run(sys.argv[1]); json.dump(o,open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False); print(len(o))
