import numpy as np,sys
def canon(n='female'):
    d=np.load(f'body_{n}.npz'); V=d['V'].astype(float); F=d['F']; k=(V[:,0]>.20)&(V[:,2]>.5)&(V[:,2]<1.16); 
    # 腕の先だけ(肩・胴を除く)
    k&=(V[:,0]>.23); idx=np.cumsum(k)-1; G=idx[F[k[F].all(1)]]; U=V[k]*100
    tip=U[np.argmin(U[:,2])]; hand=U[U[:,2]<tip[2]+17]; el=U[U[:,2]>U[:,2].max()-2].mean(0)
    # 指先→前腕の軸、断面の細い所=手首
    ax=(U[(U[:,2]>tip[2]+22)&(U[:,2]<tip[2]+24)].mean(0)-tip); ax/=np.linalg.norm(ax); h=(U-tip)@ax; best=None
    for a in np.arange(14,22,.25):
        q=U[(h>a-.4)&(h<a+.4)]; q=q-q.mean(0); w=np.sqrt(np.linalg.eigvalsh(q.T@q/len(q))[1:]); 
        if best is None or w[1]<best[0]: best=(w[1],a,U[(h>a-.4)&(h<a+.4)].mean(0))
    W=best[2]; Y=tip-W; Y/=np.linalg.norm(Y); pal=U[(h>8)&(h<13)]; q=pal-pal.mean(0); q-=np.outer(q@Y,Y); e,vv=np.linalg.eigh(q.T@q); Z=vv[:,1] if abs(vv[:,0]@Y)>.9 else vv[:,0]; 
    e,vv=np.linalg.eigh((q.T@q)+np.outer(Y,Y)*1e9); Z=vv[:,0]; Z=Z if Z[0]<0 else -Z # 左手の手のひらは体(-X)側
    X=np.cross(Y,Z); R=np.stack([X,Y,Z]); return (U-W)@R.T,G,R,W,best
if __name__=='__main__':
    for n in ('female','male'): V,G,R,W,b=canon(n); np.savez(f'arm_{n}.npz',V=V,F=G,R=R,W=W); print(n,len(V),'手首',W,b[:2],V.min(0),V.max(0))
