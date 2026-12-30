import sys; sys.path.insert(0,'/tmp/arm'); import cockpit,pickle
D={k:cockpit.ALLE[k]() for k in ('mtb','mtb_b','mtb_g','mtb_k')}; pickle.dump(D,open('/tmp/arm/cockpit.pkl','wb')); print({k:(len(v['V']),len(v['F'])) for k,v in D['mtb'].items() if isinstance(v,dict)})

print('gross',D['mtb']['gross'][[-9,-4]].round(4),D['mtb_g']['gross'][[-9,-4]].round(4)); print('klein',D['mtb']['klein'][[-8,-4]].round(4),D['mtb_k']['klein'][[-8,-4]].round(4))
