"""布(皮)を体の上に落とす: 点とばねの計算(PBD)。高さの地図にぶつける"""
import numpy as np,numba as nb
@nb.njit(cache=True,fastmath=True)
def _h(H,x,y,x0,y0,h): u=(x-x0)/h; v=(y-y0)/h; i=min(max(int(u),0),H.shape[1]-2); j=min(max(int(v),0),H.shape[0]-2); u=min(max(u-i,0.),1.); v=min(max(v-j,0.),1.); return (H[j,i]*(1-u)+H[j,i+1]*u)*(1-v)+(H[j+1,i]*(1-u)+H[j+1,i+1]*u)*v
@nb.njit(cache=True,fastmath=True)
def drop(P,ny,nx,d,H,x0,y0,h,steps,it,th,fr,bend,wx,wy): # P: (ny*nx,3)
    V=np.zeros_like(P); dt=1/90.; Q=P.copy(); R0=P.copy(); D=((1,0,1.,1.),(0,1,1.,1.),(1,1,1.41421356,.5),(1,-1,1.41421356,.5),(3,0,3.,0.),(0,3,3.,0.))
    for s in range(steps):
        for k in range(len(P)): V[k,2]-=9.8*dt; V[k,0]=(V[k,0]+wx*dt)*.985; V[k,1]=(V[k,1]+wy*dt)*.985; V[k,2]*=.90; Q[k]=P[k]+V[k]*dt
        for _ in range(it):
            for di,dj,l,st in D:
                st=bend if st==0. else st
                for j in range(ny):
                    for i in range(nx):
                        a=j+dj; b=i+di
                        if a<0 or a>=ny or b>=nx: continue
                        p=j*nx+i; q=a*nx+b; L=np.sqrt((R0[q,0]-R0[p,0])**2+(R0[q,1]-R0[p,1])**2); ex=Q[q,0]-Q[p,0]; ey=Q[q,1]-Q[p,1]; ez=Q[q,2]-Q[p,2]; n=np.sqrt(ex*ex+ey*ey+ez*ez)+1e-9; c=(n-L)/n*.5*st
                        if l>2.5 and n>L: continue
                        Q[p,0]+=ex*c; Q[p,1]+=ey*c; Q[p,2]+=ez*c; Q[q,0]-=ex*c; Q[q,1]-=ey*c; Q[q,2]-=ez*c
            for k in range(len(P)):
                g=_h(H,Q[k,0],Q[k,1],x0,y0,h)+th
                if Q[k,2]<g:
                    e=.0015; gx=(_h(H,Q[k,0]+e,Q[k,1],x0,y0,h)-_h(H,Q[k,0]-e,Q[k,1],x0,y0,h))/(2*e); gy=(_h(H,Q[k,0],Q[k,1]+e,x0,y0,h)-_h(H,Q[k,0],Q[k,1]-e,x0,y0,h))/(2*e); m=1/(1+gx*gx+gy*gy); t=(g-Q[k,2])
                    if m>.35: t*=m; Q[k,0]-=gx*t*.6; Q[k,1]-=gy*t*.6
                    Q[k,2]+=t; Q[k,0]+=(P[k,0]-Q[k,0])*fr; Q[k,1]+=(P[k,1]-Q[k,1])*fr
        for k in range(len(P)): V[k]=(Q[k]-P[k])/dt; P[k]=Q[k]
    return P
def hmap(P,F,x0,y0,h,nx,ny,base): # いちばん高い面
    from foot import zmin; Q=P.copy(); Q[:,2]*=-1; T=np.r_[F[:,[0,1,2]],F[:,[0,2,3]]]; return np.maximum(-zmin(Q,T,x0,y0,h,nx,ny),base)
