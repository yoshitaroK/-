"""森の場面: 尾根と朝もや(canopy)→ 本物の雨林の中(写真)→ 登る母(climb)→ 毛をにぎる手(fur)の背景"""
from outdoor import *; from outdoor import _rays
from fx import dust,fade,ev,ez,mist
@njit(**FM)
def _per(I,o,ya,pi_,ro,f,blurlod): # 360度の写真から、その向きの眺めを切り出す
    h,w=o.shape[:2]; hh,ww=I.shape[:2]; cp,sp=np.cos(pi_),np.sin(pi_); cr,sr=np.cos(ro),np.sin(ro)
    for y in prange(h):
        for x in range(w):
            a=(x+.5-w/2)/f; b=-(y+.5-h/2)/f; u=a*cr-b*sr; v=a*sr+b*cr; Y=cp-v*sp; Z=sp+v*cp; az=np.arctan2(u,Y)+ya; el=np.arctan2(Z,np.sqrt(u*u+Y*Y)); p=((az/(2*np.pi)+.5)%1.)*ww-.5; q=(.5-el/np.pi)*hh-.5; q=min(max(q,1.),hh-3.001); i=int(np.floor(p)); j=int(q); s=p-i; t=q-j; a0=-.5*s+s*s-.5*s*s*s; a1=1-2.5*s*s+1.5*s*s*s; a2=.5*s+2*s*s-1.5*s*s*s; a3=-.5*s*s+.5*s*s*s; b0=-.5*t+t*t-.5*t*t*t; b1=1-2.5*t*t+1.5*t*t*t; b2=.5*t+2*t*t-1.5*t*t*t; b3=-.5*t*t+.5*t*t*t; i0,i1,i2,i3=(i-1)%ww,i%ww,(i+1)%ww,(i+2)%ww
            for c in range(3): o[y,x,c]=max(0.,b0*(a0*I[j-1,i0,c]+a1*I[j-1,i1,c]+a2*I[j-1,i2,c]+a3*I[j-1,i3,c])+b1*(a0*I[j,i0,c]+a1*I[j,i1,c]+a2*I[j,i2,c]+a3*I[j,i3,c])+b2*(a0*I[j+1,i0,c]+a1*I[j+1,i1,c]+a2*I[j+1,i2,c]+a3*I[j+1,i3,c])+b3*(a0*I[j+2,i0,c]+a1*I[j+2,i1,c]+a2*I[j+2,i2,c]+a3*I[j+2,i3,c]))
class Pano:
    def __init__(s,lod=1): # lod=1 で全体の細かさ、大きいほど小さくぼかした写真
        p=H_+f'/sky/rf_l{lod}.npy'
        if not os.path.exists(p):
            a=np.load(H_+'/sky/rf16.npy',mmap_mode='r'); h,w=a.shape[:2]; o=np.zeros((h//lod,w//lod,3),np.float32)
            for y in range(0,h//lod,64): o[y:y+64]=np.asarray(a[y*lod:(y+64)*lod],np.float32).reshape(-1,lod,w//lod,lod,3).mean((1,3))[...,::-1]
            np.save(p,o.astype(np.float16))
        s.I=np.load(p).astype(np.float32); s.I=np.minimum(s.I,60.); s.m=.22/float(np.median(s.I[::8,::8])+1e-6); s.I*=s.m
    def __call__(s,yaw,pitch,fov,roll=0.,blur=0.,w=W,h=H): f=w/2/np.tan(np.radians(fov)/2); o=np.empty((h,w,3),np.float32); _per(s.I,o,np.radians(yaw),np.radians(pitch),np.radians(roll),f,0); return cv2.GaussianBlur(o,(0,0),blur) if blur else o
def shafts(o,px,py,thr,amt,col,dec=.988,n=64,sig=1.5,M=None,near=None): # 明るい空から流れおちる光のすじ
    s=cv2.resize(o,(W//8,H//8),interpolation=cv2.INTER_AREA) if M is None else M; l=np.minimum(np.maximum(s.mean(-1)-thr,0),4.).astype(np.float32); q=np.empty_like(l); _rays(l,px/8,py/8,q,n,dec); q=cv2.GaussianBlur(q,(0,0),sig); q=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC); q=q if near is None else q*(1-.65*near); addw(o,q,np.array(col,np.float32)*amt); return o

from plains import vn,R256,zoom
@njit(**FM)
def fogm(o,t,R,col,y0,y1,k,sc,drift): # ただよう霧。下ほど濃い
    h,w=o.shape[:2]
    for y in prange(h):
        v=min(max((y/h-y0)/(y1-y0),0.),1.); v=v*v*(3-2*v)
        for x in range(w):
            a=x*sc+t*drift; b=y*sc*1.9; n=0.; g=.5
            for i in range(4): n+=g*vn(R,a+19.*i,b+7.*i); g*=.5; a=a*2.03+t*drift*.3; b*=2.03
            m=min(max(k*v*(.35+1.5*(n-.22)),0.),.97)
            for c in range(3): o[y,x,c]=o[y,x,c]*(1-m)+col[c]*m
def birds(o,t,n=7): # 遠くをわたる鳥の群れ
    r=np.random.default_rng(21); m=np.zeros((H//2,W//2),np.uint8); A=[]
    for i in range(n):
        a,b,c,d,e=r.random(5); x=W*.735-W*.021*t+(i-(n-1)/2)*92*(1 if i%2 else .82)+30*(a-.5)+9*np.sin(t*.9+a*6); y=H*.112-H*.0045*t+abs(i-2.5)*31+26*(b-.5)+7*np.sin(t*1.1+b*6); S=21*(.85+.3*c); g=np.clip(np.sin(t*.55+d*6.3)*2.2+.9,.08,1); f=np.sin(2*np.pi*(2.7+.5*e)*t+6.3*a)*g; w=[(-1.,-.62*f-.10*(1-g)),(-.46,-.52*f-.13),(0.,.05),(.46,-.52*f-.13),(1.,-.62*f-.10*(1-g))]; th=[.015,.085,.13,.085,.015]; P=[(x+S*u,y+S*(v-h)) for (u,v),h in zip(w,th)]+[(x+S*u,y+S*(v+h)) for (u,v),h in zip(w[::-1],th[::-1])]; A.append(np.round(np.array(P)/2*16).astype(np.int32))
    for q in A: cv2.fillPoly(m,[q],255,cv2.LINE_AA,4)
    q=cv2.resize(cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),.7),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; o*=1-.80*q; return o
class Canopy: # 123〜132秒: 朝の尾根(計算の絵)→ 雨林の中(写真)
    def __init__(s): s.A=Out('canopy',[122.8,124.6,126.4,128.2],'qwantani_sunrise',sun=(0,5.5),gain=.26,skytint=(1.,.96,.90),fog=(105.,15.,-2.,.97,(1.1,.62,.30),(.135,.175,.205),(.05,.62,22,1.6,150)),haze=2700.,glow=1.2,rays=1.); s.P=None
    def inner(s,t):
        if s.P is None: s.P=Pano(1)
        u=(t-126.8)/5.4; e=u*u*(3-2*u); o=s.P(212+13*u,8.+24*e,58-7*u,roll=-1.5+2*u); l=o.mean(-1,keepdims=True); o=(l+(o-l)*1.0)*np.array([.205,.205,.150],np.float32); o=o/(1+o*.35); fogm(o,t,R256,np.array([.215,.225,.150],np.float32),.25,1.10,.42,.0011,.05); px,py=W*(.72-.25*u),-H*(.35-.1*u); shafts(o,px,py,.18,1.5,(1.,.80,.46),dec=.982,n=90); dust(o,t,160,5,(1.,.88,.55),amp=.16,r=(1.2,8.),v=(8.,-4.)); return o
    def __call__(s,t):
        k=float(ss(127.2,128.1,t)); a=b=None
        if k<1: o=s.A.frame(min(t,128.15)); birds(o,t-123.); a=finish(o,int(t*24),ev=1.+ev(fade(t,122.9,124.6)),con=1.45,sat=1.30,vig=.38).copy()
        if k>0: b=finish(s.inner(t),int(t*24),ev=.80,con=1.30,sat=1.12,vig=.45,bl=.09,hal=.04,thr=.9).copy()
        return a if b is None else b if a is None else a*(1-k)+b*k
class Climb: # 132〜141秒
    def __init__(s): s.S=Seq('climb',[131.8,133.,133.8,134.4,135.1,135.9,136.8,137.8,138.5,139.2,139.9,140.6,141.4],bg=s.bg,back=40.,margin=60,roll=1); s.P=Pano(2)
    def bg(s,M,f,t):
        Mi=np.linalg.inv(M); c=Mi[:3,3]; d=-Mi[:3,2]; yaw=np.degrees(np.arctan2(d[0],d[1])); pit=np.degrees(np.arcsin(d[2])); o=s.P(148+yaw+np.degrees(c[0]/14.),16+pit-np.degrees((c[2]-1.)/14.),2*np.degrees(np.arctan(W/2/f)),roll=4.,w=W//2,h=H//2); o=cv2.GaussianBlur(o,(0,0),7.); l=o.mean(-1,keepdims=True); o=(l+(o-l)*.80)*np.array([.165,.185,.145],np.float32); o=o/(1+o*.42); o=cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC); fogm(o,t,R256,np.array([.165,.190,.125],np.float32),-.2,1.2,.52,.0009,.05); return o
    def __call__(s,t):
        o=s.S.frame(t); a=s.S.o[...,3]; shafts(o,W*.80,-H*.45,0.,1.5,(1.,.86,.52),dec=.984,n=100,M=cv2.resize(np.maximum(o.mean(-1)-.28,0)*(1-np.clip(a,0,1)),(W//8,H//8),interpolation=cv2.INTER_AREA)[...,None]*1.6,near=np.clip(a,0,1)); dust(o,t,180,6,(1.,.90,.58),amp=.20,r=(1.2,9.),v=(10.,-3.)); return finish(o,int(t*24),ev=.50,con=1.60,sat=1.30,vig=.40,tint=(1.05,1.,.88),bl=.08,hal=.04,thr=.9)
class Fur: # 141〜153秒: 母の毛をにぎる子の手
    def __init__(s): s.S=Seq('fur',[140.8,144.,147.,150.,153.4],bg=s.bg,live=s.live,back=90.,margin=64,sheet=7,soft=3); s.P=Pano(8); r=np.random.default_rng(12); n=46; s.d=(r.uniform(-200,4200,n),r.uniform(-200,1900,n),r.uniform(45,150,n)**1.0,r.lognormal(-.2,.7,n),r.uniform(0,6.28,(n,2)),r.random(n))
    def live(s,P,t): # 息づかいと、登るときのゆれ(cm)
        b=np.sin(2*np.pi*t/3.4); g=np.sin(2*np.pi*t/1.7+.6); d=np.zeros_like(P); k=np.clip((3.2-P[...,2])/6.,0,1); d[...,2]=.055*b*k+.02*g; d[...,1]=.045*g+.02*np.sin(P[...,0]*.5+t*2.1)*k; d[...,0]=.03*np.sin(2*np.pi*t/3.4+1.)+.02*np.sin(P[...,1]*.6+t*2.6)*k; return d.astype(np.float32)
    def bg(s,M,f,t):
        u=(t-141)/12; o=s.P(96+9*u+.6*np.sin(t*1.8),30-4*u+.5*np.sin(t*1.85+1),46,w=W//8,h=H//8,blur=11.); l=o.mean(-1,keepdims=True); o=(l+(o-l)*1.05)*np.array([.115,.150,.075],np.float32); o=o/(1+o*.5); x,y,r_,b,p,h_=s.d; X=x-260*u+26*np.sin(t*1.8+.2)+6*np.sin(t*.7+p[:,0]); Y=y+150*u+20*np.sin(t*1.85+1); tw=.55+.45*np.sin(t*(.9+h_)+p[:,1]); C=np.where(h_[:,None]<.55,np.array([[.55,.75,.22]]),np.array([[1.,.86,.42]]))*(b*tw)[:,None]*.42; q=np.zeros((H//4,W//4,3),np.float32); discs(q,(X/4).astype(np.float32),(Y/4).astype(np.float32),(r_/4).astype(np.float32),C.astype(np.float32),np.ones(len(X),np.float32)*.6,np.full(len(X),.15,np.float32),True); q=cv2.GaussianBlur(q,(0,0),1.6); return cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC)+np.maximum(cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC),0)
    def __call__(s,t): o=s.S.frame(t,1+.009*float(ss(141.,142.6,t))); dust(o,t,120,7,(1.,.90,.55),amp=.18,r=(1.5,10.),v=(12.,-6.)); return finish(o,int(t*24),ev=.75,con=1.12,sat=1.06,vig=.38,bl=.06,hal=.04,thr=1.)

if __name__=='__main__':
    P=Pano(4); R=[]
    for y,p in ((60,28),(84,20),(200,34),(230,24),(20,30),(300,30),(330,18),(120,8),(160,12)): o=P(y,p,66,w=640,h=360); q=np.clip(o*1.4,0,None); q=q*(2.51*q+.03)/(q*(2.43*q+.59)+.14); q=(np.clip(q,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1].copy(); cv2.putText(q,f'{y},{p}',(8,18),0,.5,(0,255,255),1); R.append(q)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+3]) for i in (0,3,6)]),[1,88])
