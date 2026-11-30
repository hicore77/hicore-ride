# RÚIAN-Gemeindedateien (UKSH) -> ruian.json [x,y S-JTSK, Fläche, Geschosse, Nutzung, Bauweise, Baujahr, Wohnungen, Objekttyp]
import re,json,zipfile,glob
out=[]
for fn in sorted(glob.glob('/home/user/cz/OB_*.zip')):
    z=zipfile.ZipFile(fn); t=z.read(z.namelist()[0]).decode('utf-8','ignore')
    for m in re.finditer(r'<vf:StavebniObjekt .*?</vf:StavebniObjekt>',t,re.S):
        s=m.group(0); g=lambda k:(re.search('<soi:%s>([^<]*)<'%k,s) or [None,None])[1]
        pl=re.search(r'<gml:posList>([^<]*)<',s); dp=re.search(r'<gml:pos>([-\d.]+) ([-\d.]+)<',s)
        if pl:
            v=list(map(float,pl.group(1).split())); P=list(zip(v[0::2],v[1::2]))
            A=abs(sum(P[i][0]*P[i+1][1]-P[i+1][0]*P[i][1] for i in range(len(P)-1)))/2
            cx=sum(p[0] for p in P[:-1])/(len(P)-1); cy=sum(p[1] for p in P[:-1])/(len(P)-1)
        elif dp: cx,cy,A=float(dp.group(1)),float(dp.group(2)),0
        else: continue
        d=g('Dokonceni')
        out.append([round(cx,1),round(cy,1),round(A),int(g('PocetPodlazi') or 0),int(g('ZpusobVyuzitiKod') or 0),int(g('DruhKonstrukceKod') or 0),int(d[:4]) if d else 0,int(g('PocetBytu') or 0),int(g('TypStavebnihoObjektuKod') or 0)])
json.dump(out,open('/home/user/cz/ruian.json','w'),separators=(',',':')); print(len(out))
