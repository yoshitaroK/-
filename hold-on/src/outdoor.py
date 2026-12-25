"""屋外の仕上げ: 空・朝日・もや・光のすじ。+Y が太陽の方位、+Z が上、単位 m"""
from keys import *; from sky import Sky; import keys as KY
@njit(**FM)
def _rays(M,x0,y0,o,n,dec): # 太陽から放射状に流す
    h,w=M.shape
    for y in prange(h):
        for x in range(w):
            dx=(x0-x)/n; dy=(y0-y)/n; s=0.; k=1.; u=float(x); v=float(y); tot=0.
            for _ in range(n):
                u+=dx; v+=dy; i=int(u); j=int(v)
                if 0<=i<w and 0<=j<h: s+=M[j,i]*k
                tot+=k; k*=dec
            o[y,x]=s/tot
def sunpos(M,f,az,el): a,e=np.radians(az),np.radians(el); d=np.array([np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)]); c=M[:3,:3]@d; return (c[0]/-c[2]*f+W/2,-c[1]/-c[2]*f+H/2) if c[2]<-.02 else None,d
def patchy(P,t): # もやの濃い所とうすい所。ゆっくり流れる
    r=np.random.default_rng(4); n=0; X=(P[...,0]-t*1.6).astype(np.float32); Y=P[...,1].astype(np.float32)
    for k,(sc,am) in enumerate(((150.,.55),(62.,.30),(27.,.15))): a=r.random((64,64)).astype(np.float32); u=(X/sc)%64; v=(Y/(sc*1.7))%64; b=np.pad(a,((2,3),(2,3)),mode='wrap'); n=n+am*cv2.remap(b,u+2,v+2,cv2.INTER_CUBIC)
    return np.clip((n-.5)*3.2+.85,.12,2.4)
class Out(Seq):
    def __init__(s,name,times,sky,gain=1.,sun=(0.,5.),suncol=(1.,.62,.34),glow=1.,disc=0.,fog=None,rays=.0,skytint=(1,1,1),skyrot=0.,water=False,haze=.0,**k): # fog: (距離, 高さ, 底, 濃さ, 色)
        super().__init__(name,times,back=2e4,**k); s.sky=Sky(sky,gain,skytint,rot=skyrot); s.sun=sun; s.sc=np.array(suncol,np.float32); s.gl=glow; s.disc=disc; s.fog=fog; s.ry=rays; s.water=water; s.bg=s.back; s.hz=haze; s.wg=(np.array(skytint)*gain).astype(np.float32)
    def key(s,i):
        new=i not in s.c; K=super().key(i)
        if new and s.water: # 水面に映ったものは、映った先の奥行きで動かす
            P=world(K); c=-np.linalg.inv(K.M)[:3,:3]@K.M[:3,3]*1.; C=np.linalg.inv(K.M)[:3,3]; zr=K.z.copy(); m=(np.abs(P[...,2])<.03)&(K.z<1e4); d=P-C.astype(np.float32); u=(s.water-C[1])/np.maximum(d[...,1],1e-3); zz=C[2]+d[...,2]*u; l_=cv2.resize(K.im[...,:3].max(-1),(m.shape[1],m.shape[0]),interpolation=cv2.INTER_AREA); near=cv2.GaussianBlur(cv2.dilate(np.where(m,np.minimum(l_,16.),0).astype(np.float32),np.ones((3,241),np.uint8)),(0,0),8.); hit=m&(zz<0)&(zz>-2.1)&(l_<.40*near); zw=np.where(hit,K.z*u,np.where(m,2e4,K.z)).astype(np.float32) # かすみは水面までの距離でかけるので、置きかえは最後に
        if new and s.water: K.im[...,:3]*=1+(s.wg-1)*cv2.resize(((np.abs(P[...,2])<.03+.0015*zr)|(zr>200)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; glint(K.im) # 水に映る空を、背景の空と同じ明るさと色にそろえてから、太陽を直す
        if new: np.minimum(K.im,9.,out=K.im) # 太陽の照り返しで人がかき消えないように
        if new and s.fog:
            D,Hh,z0,am,col,amb=(tuple(s.fog)+((0,0,0),))[:6]; z_=K.z; K.z=z_ if K.zb is None else K.zb; P=world(K); K.z=z_; C=np.linalg.inv(K.M)[:3,3].astype(np.float32); d=P-C; L=np.linalg.norm(d,axis=-1); dz=np.where(np.abs(d[...,2])<1e-2,1e-2,d[...,2]); e=lambda q: np.exp(-np.clip((q-z0)/Hh,-4,30)); tau=L/D*np.where(np.abs(d[...,2])<2e-2,e(C[2]),np.clip((e(C[2])-e(P[...,2]))/(dz/Hh),0,60)); tau=tau*patchy(P,s.t[i]) if s.hz else tau; f=(am*(1-np.exp(-tau))).astype(np.float32); f=1-(1-f)*np.exp(-L/s.hz) if s.hz else f; sd=sunpos(K.M,K.f,*s.sun)[1]; ct=np.clip((d@sd.astype(np.float32))/L,-1,1); ph=(0. if len(s.fog)>5 else .35)+(.22 if len(s.fog)>5 else 0.)*np.clip(ct*.5+.5,0,1)+1.1*np.clip(ct,0,1)**6+2.2*np.clip(ct,0,1)**60; 
            if len(s.fog)>6: q=s.fog[6]; ct=np.clip(ct,0,1); ph=q[0]*(ct*.5+.5)+q[1]*ct**q[2]+q[3]*ct**q[4] # 光のまとまり方を場面ごとに決める
            F=cv2.resize(f,(W,H),interpolation=cv2.INTER_LINEAR); G=cv2.resize(ph.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); fogmix(K.im,F,G,np.array(col,np.float32),np.array(amb,np.float32))
        if new and s.water: K.z=zw
        return K
    def back(s,M,f,t):
        o=s.sky(M,f); p,_=sunpos(M,f,*s.sun)
        if p is not None and s.gl>0: glow(o,p[0],p[1],s.sc*s.gl,f/4000.,s.disc)
        return o
    def frame(s,t,**k):
        o=super().frame(t,**k)
        if s.ry>0:
            p,_=sunpos(*s.cam,*s.sun)
            if p is not None:
                w,h=W//8,H//8; a=cv2.resize(s.o[...,3],(w,h),interpolation=cv2.INTER_AREA) if s.o.shape[2]==4 else 0; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); r=np.hypot(xx-p[0]/8,yy-p[1]/8); m=((1-np.clip(a,0,1))*np.exp(-(r/(w*.085))**2)).astype(np.float32); q=np.empty_like(m); _rays(m,p[0]/8,p[1]/8,q,56,.985); q=cv2.GaussianBlur(q,(0,0),1.2); addw(o,cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC),s.sc*s.ry)
        return o
def glint(im,cap=3.6,c=(1.,.56,.27),top=700.): # 水に映った太陽は、鏡のように白く飛ぶので、にじんだ金色の光の帯に直す
    mx=im[...,:3].max(-1); h=np.log(np.maximum(mx/cap,1.))/np.log(top/cap); h=np.minimum(h,1.).astype(np.float32)
    if h.max()<.02: return
    m=cv2.GaussianBlur((h>.02).astype(np.float32),(0,0),sigmaX=5.,sigmaY=3.); q=cv2.GaussianBlur(h,(0,0),sigmaX=7.,sigmaY=4.); w=cv2.resize(cv2.GaussianBlur(cv2.resize(h,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),16.),(W,H),interpolation=cv2.INTER_LINEAR); c=np.array(c,np.float32)
    im[...,:3]*=np.minimum(1,cap/np.maximum(mx,1e-6))[...,None]; im[...,:3]=im[...,:3]*(1-m[...,None])+(m*(cap*.92+3.4*q))[...,None]*c+(w*.9*np.clip(im[...,3],0,1))[...,None]*c
@njit(**FM)
def fogmix(I,F,G,c,b):
    for y in prange(I.shape[0]):
        for x in range(I.shape[1]):
            f=F[y,x]; a=I[y,x,3]*f; g=G[y,x]
            for k in range(3): I[y,x,k]=I[y,x,k]*(1-f)+a*(c[k]*g+b[k])
@njit(**FM)
def glow(o,px,py,c,s,disc): # 太陽のまわりの光
    for y in prange(o.shape[0]):
        for x in range(o.shape[1]):
            r=np.sqrt((x-px)**2+(y-py)**2)/s; g=.55*np.exp(-r/230.)+.22*np.exp(-r/760.)+3.2*np.exp(-(r/44.)**2)
            for k in range(3): o[y,x,k]+=c[k]*g
            if disc>0:
                a=min(max(34.-r,0.),1.)*disc; o[y,x,0]+=a; o[y,x,1]+=a*.86; o[y,x,2]+=a*.62
@njit(**FM)
def addw(o,q,c):
    for y in prange(o.shape[0]):
        for x in range(o.shape[1]):
            for k in range(3): o[y,x,k]+=q[y,x]*c[k]
