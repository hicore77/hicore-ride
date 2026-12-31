import json,struct,numpy as np
def lade(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[20+n+8:]
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; T={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1',5122:'<i2',5120:'i1'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride'); sz=np.dtype(T).itemsize*k
        if st and st!=sz: A=np.stack([np.frombuffer(B,T,k,o+st*j) for j in range(a['count'])])
        else: A=np.frombuffer(B,T,k*a['count'],o).reshape(-1,k)
        if a.get('normalized'): A=A.astype(np.float32)/np.iinfo(np.dtype(T)).max
        return A
    return J,B,acc
if __name__=='__main__':
    import sys
    J,B,acc=lade(sys.argv[1]); print(J.keys(), [ (m.get('name'),[ (p['attributes'].keys(),J['accessors'][p['attributes']['POSITION']]['count'],p.get('material')) for p in m['primitives']]) for m in J['meshes']]); print(J.get('images')); print([ (i,n.get('name'),n.get('skin'),n.get('mesh'),n.get('scale')) for i,n in enumerate(J['nodes'])]); print(J.get('materials')); print(J.get('extensionsUsed'))
