"""肌の色を濃くする(アフリカの祖先の場面)。肌の光を「中で散った光」と「表面で光った光」に分け(二色反射モデル)、散った光だけを濃い肌の割合に変える。つやは残す"""
import numpy as np; from numba import njit,prange
@njit(parallel=True,fastmath=True,cache=True)
def deepskin(o,k0,k1,k2,ks,g,u): # k: 濃い肌の割合(赤・緑・青)、ks: つやの割合、g: 明るさ、u: かける強さ(0〜1)
    f=np.float32; S1,S2,L1,L2=f(.345),f(.172),f(.68),f(.42); a=f(1)+S1*S1+S2*S2; b=f(1)+S1*L1+S2*L2; c=f(1)+L1*L1+L2*L2; D=f(1)/(a*c-b*b); k0,k1,k2,ks,g,u=f(k0),f(k1),f(k2),f(ks),f(g),f(u); e=f(1e-6)
    for y in prange(o.shape[0]):
        for x in range(o.shape[1]):
            r,q,p=o[y,x,0],o[y,x,1],o[y,x,2]; A=r+q*S1+p*S2; B=r+q*L1+p*L2; d=(c*A-b*B)*D; s=(a*B-b*A)*D
            if s<0: s=f(0); d=A/a
            if d<0: d=f(0); s=B/c
            t=f(1)-u; o[y,x,0]=r*(t+u*g*(d*k0+s*ks+e)/(d+s+e)); o[y,x,1]=q*(t+u*g*(d*S1*k1+s*L1*ks+e)/(d*S1+s*L1+e)); o[y,x,2]=p*(t+u*g*(d*S2*k2+s*L2*ks+e)/(d*S2+s*L2+e))
