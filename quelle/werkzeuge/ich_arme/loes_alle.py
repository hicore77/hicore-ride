import sys; sys.path.insert(0,'/tmp/arm')
from haltung import *
t,n=sys.argv[1:3]; fs=fest(t); g=(stufen if 'weg' in GR[n] else loesung)(t,{**GR[n],'n':n},fs); pickle.dump(g,open(f'/tmp/arm/fg_{n}.pkl','wb'))
