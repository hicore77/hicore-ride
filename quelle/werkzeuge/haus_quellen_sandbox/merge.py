# LoD2-Ergebnisse (UTM33) -> Spielkoordinaten x=(lon-14.74)*KX, z=(50.85-lat)*111320 -> lod2_game.json
import json,glob,math
KX=111320*math.cos(math.radians(50.85))
def utm_inv(E,N,zone=33):
    a=6378137.0; f=1/298.257222101; e2=2*f-f*f; k0=0.9996; E-=500000
    e1=(1-math.sqrt(1-e2))/(1+math.sqrt(1-e2)); M=N/k0; mu=M/(a*(1-e2/4-3*e2**2/64-5*e2**3/256))
    p1=mu+(3*e1/2-27*e1**3/32)*math.sin(2*mu)+(21*e1**2/16-55*e1**4/32)*math.sin(4*mu)+(151*e1**3/96)*math.sin(6*mu)+(1097*e1**4/512)*math.sin(8*mu)
    ep2=e2/(1-e2); C1=ep2*math.cos(p1)**2; T1=math.tan(p1)**2; N1=a/math.sqrt(1-e2*math.sin(p1)**2); R1=a*(1-e2)/(1-e2*math.sin(p1)**2)**1.5; D=E/(N1*k0)
    lat=p1-(N1*math.tan(p1)/R1)*(D*D/2-(5+3*T1+10*C1-4*C1*C1-9*ep2)*D**4/24+(61+90*T1+298*C1+45*T1*T1-252*ep2-3*C1*C1)*D**6/720)
    lon=(D-(1+2*T1+C1)*D**3/6+(5-2*C1+28*T1-3*C1*C1+8*ep2+24*T1*T1)*D**5/120)/math.cos(p1)
    return math.degrees(lon)+(zone-1)*6-180+3, math.degrees(lat)
out=[]
for fn in sorted(glob.glob('/home/user/lod2/out/*.json')):
    for u in json.load(open(fn)):
        lon,lat=utm_inv(u[0],u[1]); x,z=(lon-14.74)*KX,(50.85-lat)*111320
        if not(-10600<x<10800 and -14700<z<8200): continue
        nm=u[11] if u[11] and not u[11].startswith(('DESN','UUID')) else ''
        out.append([round(x,1),round(z,1),u[2],u[3],u[4],u[5],u[6],u[7],u[8],u[10],nm])
json.dump(out,open('/home/user/lod2_game.json','w'),ensure_ascii=False,separators=(',',':')); print('lod2',len(out))
