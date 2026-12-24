"""布のしわなどに使う、なめらかなむら"""
import numpy as np,numba as nb
@nb.njit(cache=True)
def _h(i,j,k,s): n=(i*374761393+j*668265263+k*2147483647+s*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/32767.5-1
@nb.njit(cache=True,parallel=True)
def noise(P,s=0):
    o=np.empty(len(P))
    for q in nb.prange(len(P)):
        x,y,z=P[q]; i=int(np.floor(x)); j=int(np.floor(y)); k=int(np.floor(z)); u=x-i; v=y-j; w=z-k; u=u*u*(3-2*u); v=v*v*(3-2*v); w=w*w*(3-2*w); r=0.
        for a in range(2):
            for b in range(2):
                for c in range(2): r+=_h(i+a,j+b,k+c,s)*(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)
        o[q]=r
    return o
def fold(P): a=noise(P,1); b=noise(P*2.1+7,2); return (1-2*np.abs(a))*.7+(1-2*np.abs(b))*.35-.3
def fbm(P,f=1.,o=4,s=0): return sum(noise(P*f*2.03**i+i*5.7,s+i)*.5**i for i in range(o))
