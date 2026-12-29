import gzip,json,numpy as np
T={'Float32Array':'<f4','Uint32Array':'<u4','Uint16Array':'<u2','Int16Array':'<i2','Uint8Array':'u1'}
def lies(p):
    b=open(p,'rb').read(); b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
    n=int.from_bytes(b[4:8],'little'); m=json.loads(b[8:8+n]); o=b[8+n:]
    return m['meta'],{a['name']:np.frombuffer(o,T[a['type']],a['length'],a['offset']) for a in m['arrays']}
A='/tmp/mh/n/ara3d-data/package/assets/'
