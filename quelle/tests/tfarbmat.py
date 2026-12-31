#!/usr/bin/env python3
"""0.556.0 Zwei Bestandsaufnahmen aus tfarbmat_snip.js vergleichen: python3 tfarbmat.py mittel.json hoch.json. Meldet Licht, Nebel und jedes Material, das auf der zweiten Stufe anders ist (Namen, die es nur auf einer Seite gibt, sind Zufall wie andere Autos und stehen getrennt)."""
import json,sys
a,b=[json.load(open(p)) for p in sys.argv[1:3]]
print(a['welt'],a['stufe'],'gegen',b['stufe'],' Materialien',a['n'],b['n'])
for k in ('std','exp','env','fog','licht'):
    if a[k]!=b[k]: print(' ANDERS',k,a[k],b[k])
A,B=a['mat'],b['mat']; n=0
for k in sorted(set(A)&set(B)):
    x,y=set(A[k]),set(B[k])
    if x-y and y-x: n+=1; print(' ANDERS',k,'\n    nur',a['stufe'],sorted(x-y)[:3],'\n    nur',b['stufe'],sorted(y-x)[:3])
print(' gleich benannt',len(set(A)&set(B)),'davon anders',n,'| nur',a['stufe'],[k for k in A if k not in B][:25],'| nur',b['stufe'],[k for k in B if k not in A][:25])
