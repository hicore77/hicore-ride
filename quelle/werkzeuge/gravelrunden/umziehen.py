# umziehen.py <dump.json neu> [acc.json]: die 50 Runden aus runden_kanten.json auf ein geändertes Wegenetz übertragen (ohne neue Suche).
# Kanten werden über ihre Endpunkte und Länge wiedergefunden; zusammengelegte oder geteilte Kanten und Lücken füllt der günstigste Weg.
# Ausgabe: wpin.json (Eingabe für wp.js), auf dem Schirm je Runde nur, was sich geändert hat. acc.json (acc.py) sperrt Wege mit Radverbot.
# Meldet eine Runde einen Umweg, der viel länger als „alt“ ist, in FREI eintragen: dort werden auch die Kanten davor und danach neu gesucht.
import json,sys,heapq,math,os
D=json.load(open(sys.argv[1])); N=D['nodes']; E={e[0]:e for e in D['edges']}; R=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'runden_kanten.json')))
ACC=json.load(open(sys.argv[2])) if len(sys.argv)>2 else {}; FREI=set(); UN={4,5,6,7,8,9,10,12,14,15}
VERB={e for e in E if ACC.get(str(e),[''])[0] in('nein','fuss')}; idx={}
for i,(x,z) in enumerate(N): idx.setdefault((round(x),round(z)),[]).append(i)
adj={}
for e in D['edges']:
    if not e[10]: adj.setdefault(e[1],[]).append((e[2],e)); adj.setdefault(e[2],[]).append((e[1],e))
def knoten(x,z):
    c=[(math.hypot(N[i][0]-x,N[i][1]-z),i) for a in(-1,0,1) for b in(-1,0,1) for i in idx.get((round(x)+a,round(z)+b),[])]
    return min(c)[1] if c and min(c)[0]<1.2 else None
def kost(e):
    f=(3.5 if e[4]=='r' and not e[13].startswith('B') else 10 if e[4]=='r' else 4 if e[4]=='s' else 1 if e[5] in UN else 1.5); return e[7]*f+8
def suche(s,ban,lim=14000):
    H=[(0,s)]; W={s:0}; V={}
    while H:
        d,n=heapq.heappop(H)
        if d>W[n]: continue
        for m,e in adj.get(n,[]):
            if e[0] in ban or e[0] in VERB or (e[8]==1 and e[1]!=n): continue
            nd=d+kost(e)
            if nd<lim and nd<W.get(m,1e18): W[m]=nd; V[m]=(n,e[0]); heapq.heappush(H,(nd,m))
    return W,V
def zurueck(V,s,t):
    P=[]
    while t!=s: n,k=V[t]; P.append((k,n)); t=n
    return P[::-1]
aus=[]
for g,r in R.items():
    O=[(knoten(x,z),l) for x,z,l in r['orte']]; n=len(O); neu=[]; info=[]
    def direkt(i):
        s,l=O[i]; t=O[(i+1)%n][0]; c=[e for m,e in adj.get(s,[]) if m==t and abs(e[7]-l)<1.2] if s is not None and t is not None else []
        return min(c,key=lambda e:abs(e[7]-l))[0] if c else None
    K=[direkt(i) for i in range(n)]; i=i0=next(j for j in range(n) if K[j] and K[j-1]); c=0
    while c<n:
        if K[i]: neu.append((K[i],O[i][0])); i=(i+1)%n; c+=1; continue
        s=O[i][0]; L=0
        while c<n and not K[i]: L+=O[i][1]; i=(i+1)%n; c+=1
        t=O[i][0]; W,V=suche(s,{k for k,_ in neu[-3:]}|{K[(i+q)%n] for q in range(3)})
        if t not in W: info.append(('LÜCKE',N[s],N[t],round(L))); continue
        P=zurueck(V,s,t); l=sum(E[k][7] for k,_ in P); p0=len(neu); neu+=P
        if abs(l-L)>5: info.append((N[s],N[t],'alt',round(L),'neu',round(l)))
        if g in FREI and abs(l-L)>50:   # Anschlüsse verschieben: bis zu 22 Kanten davor dürfen mit ersetzt werden
            best=(sum(kost(E[k]) for k,_ in P),0,P)
            for q in range(1,min(22,p0)):
                s2=neu[p0-q][1]; W,V=suche(s2,{k for k,_ in neu[:p0-q]}|{k for k in K if k})
                if t in W and W[t]-sum(kost(E[k]) for k,_ in neu[p0-q:p0])<best[0]-1: best=(W[t]-sum(kost(E[k]) for k,_ in neu[p0-q:p0]),q,zurueck(V,s2,t))
            neu=neu[:p0-best[1]]+best[2]
    bruch=sum((E[k][2] if E[k][1]==f else E[k][1])!=neu[(j+1)%len(neu)][1] for j,(k,f) in enumerate(neu))
    if info or bruch: print(g,'Brüche',bruch,'%.1f km'%(sum(E[k][7] for k,_ in neu)/1000),*info,sep=' | ')
    aus.append({'id':g,'ids':neu,'st':r['start'] or N[neu[0][1]]})
json.dump(aus,open('wpin.json','w'),separators=(',',':')); print('Runden',len(aus))
