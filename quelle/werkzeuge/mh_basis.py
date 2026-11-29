"""MakeHuman-Basis (CC0): Grundnetz hm08, Makro-Ziele, Skelett, Gewichte.
Quelle: github.com/makehumancommunity/makehuman, Ordner makehuman/data (Assets CC0 1.0).
Nur Daten werden gelesen, kein MakeHuman-Programmcode (der ist AGPL) wird benutzt."""
import numpy as np, json, os
MH=os.environ.get('MH','/tmp/claude-0/mh/mh/makehuman/data')

def load_obj():
    V=[]; groups={}; G=None
    for l in open(f'{MH}/3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): G=l.split()[1]
        elif l.startswith('f '): groups.setdefault(G,[]).append([int(t.split('/')[0])-1 for t in l.split()[1:]])
    return np.array(V), groups

def target(rel):
    p=f'{MH}/targets/{rel}'
    if not os.path.exists(p): raise FileNotFoundError(p)
    I=[];D=[]
    for l in open(p):
        if l[0] in '#\n': continue
        s=l.split(); I.append(int(s[0])); D.append([float(x) for x in s[1:4]])
    return np.array(I,int), np.array(D).reshape(-1,3)

def _w3(v):  # min/avg/max-Gewichte wie MakeHuman (0.5 = Mitte)
    if v<0.5: m=(0.5-v)*2; return {'min':m,'average':1-m,'max':0}
    m=(v-0.5)*2; return {'min':0,'average':1-m,'max':m}

def macro(V, gender, years, muscle=0.5, weight=0.5, race=None):
    """gender 0=Frau 1=Mann; years 25..90 (nur Erwachsene); race dict caucasian/african/asian"""
    assert years>=18, 'nur Erwachsene'
    V=V.copy(); a=0.5+ (years-25)/130.0; a=min(max(a,0.5),1.0)
    ages={'young':1-(a-0.5)*2,'old':(a-0.5)*2}; gs={'female':1-gender,'male':gender}
    race=race or {'caucasian':1.0}
    mu=_w3(muscle); we=_w3(weight)
    for g,gw in gs.items():
        for ag,aw in ages.items():
            if gw*aw<1e-4: continue
            for r,rw in race.items():
                I,D=target(f'macrodetails/{r}-{g}-{ag}.target'); V[I]+=D*gw*aw*rw
            for mk,mw in mu.items():
                for wk,ww in we.items():
                    w=gw*aw*mw*ww
                    if w<1e-4: continue
                    I,D=target(f'macrodetails/universal-{g}-{ag}-{mk}muscle-{wk}weight.target'); V[I]+=D*w
    return V

def skeleton(V):
    d=json.load(open(f'{MH}/rigs/default.mhskel'))
    J={k:V[np.array(v)].mean(0) for k,v in d['joints'].items()}
    B={}
    for n,b in d['bones'].items():
        h=b['head']; t=b['tail']
        B[n]={'parent':b['parent'],'head':J[h] if isinstance(h,str) else np.array(h),'tail':J[t] if isinstance(t,str) else np.array(t)}
    return B

def weights(nv):
    d=json.load(open(f'{MH}/rigs/default_weights.mhw'))['weights']
    names=list(d.keys()); W={}
    for n,lst in d.items():
        for vi,w in lst: W.setdefault(vi,[]).append((names.index(n),w))
    return names, W
