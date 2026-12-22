import gzip,json,struct,numpy as np
A='/tmp/claude-0/s/007589663084/scratchpad/res/pk/ara3d-data/package/assets/'
DT={'Uint32Array':'<u4','Float32Array':'<f4','Uint8Array':'u1','Uint16Array':'<u2','Int16Array':'<i2','Int32Array':'<i4','Int8Array':'i1'}
def load(f):
    b=gzip.decompress(open(A+f,'rb').read()); n=struct.unpack('<I',b[4:8])[0]; h=json.loads(b[8:8+n])
    base=8+n; base+=(-base)%4
    o={}
    for a in h['arrays']:
        o[a['name']]=np.frombuffer(b,DT[a['type']],a['length'],base+a['offset'])
    return h['meta'],o
if __name__=='__main__':
    m,o=load('base.pack'); print(m.keys()); print({k:(v.shape,v.dtype,v[:6]) for k,v in o.items()})
    for k,v in m.items(): print(k, str(v)[:500])
    m,o=load('targets.pack'); print(m.keys(), {k:(v.shape,v.dtype,v[:6]) for k,v in o.items()}); T=m['targets']; print(len(T)); print([k for k in T if 'macro' in k or 'universal' in k or 'caucas' in k or 'asian' in k][:80])
