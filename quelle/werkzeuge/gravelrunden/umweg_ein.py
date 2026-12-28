# umweg_ein.py <final.json> <umw.json> <aus.json> id=index ...: Umwege in die Wahl übernehmen (Kantenliste -> Überkanten L, Werte neu)
import json,sys
R=json.load(open(sys.argv[1])); U={r['id'][2:]:r['res'] for r in json.load(open(sys.argv[2]))}; S=json.load(open('se.json'))['se']
M={}
for i,s in enumerate(S):
    for j,(k,f) in enumerate(s['ch']): M[k]=(i,j)
ED={e[0]:e for e in json.load(open('out/dump.json'))['edges']}; SE=json.load(open('se.json')); S=SE['se']; neu=0
def passt(ids,i,s):
    k=[c[0] for c in S[s]['ch']]; q=[x[0] for x in ids[i:i+len(k)]]; return q==k or q==k[::-1]
for a in sys.argv[4:]:
    g,ix=a.split('='); q=U[g][int(ix)]; ids=q['ids']; r=[o for o in R if o['g']==g][0]
    # an einem Überkantenanfang beginnen
    n=len(ids); st=next(t for t in range(n) if M.get(ids[t][0],[-1])[0]!=M.get(ids[t-1][0],[-1])[0]); ids=ids[st:]+ids[:st]; L=[]; i=0
    while i<n:
        k,f=ids[i]; s,j=M.get(k,(None,0))
        if s is None or not passt(ids,i,s): S.append({'b':ED[k][2] if ED[k][1]==f else ED[k][1],'ch':[[k,f]]}); L.append([len(S)-1,0]); neu+=1; i+=1; continue
        ch=S[s]['ch']; d=0 if (j==0 and ch[0][1]==ids[i][1]) else 1; seq=[c[0] for c in ch]; seq=seq if not d else seq[::-1]
        assert [x[0] for x in ids[i:i+len(seq)]]==seq,(g,i,s,seq,ids[i:i+len(seq)]); L.append([s,d]); i+=len(seq)
    km,gr,sr=q['ges'][:3]; print(g,r['q']['km'],'->',km/1000,'Gravel',r['q']['g'],'->',round(gr/km,3),'Straße',r['q']['st'],'->',round(sr/km,3)); r['L']=L; r['q']['km']=km/1000; r['q']['g']=gr/km; r['q']['st']=sr/km
json.dump(R,open(sys.argv[3],'w'),separators=(',',':'))

json.dump(SE,open('se.json','w'),separators=(',',':')); print('neue Einzelkanten',neu)
