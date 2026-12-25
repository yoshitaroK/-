"""足あとの三つの場面: 湖の泥(mud)・残った跡(print)・灰の原(ash)。動かないカメラの地面に、歩く人・映り込み・影・跡を重ねる"""
from outdoor import *; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../blender')
MUD=dict(P=(-1.55,5.7),d=(np.cos(np.radians(62)),np.sin(np.radians(62))),t0=66.3,dt=.75,step=.95,v=1.9/1.5); ASH=dict(y=9.4,x0=-3.35,t0=106.4,v=.5,dt=1.,step=.5,dt2=.6667,step2=.3333,t2=106.65)
R256=np.random.default_rng(5).random((256,256)).astype(np.float32)
@njit(fastmath=True,inline='always')
def vn(R,u,v): i=int(np.floor(u)); j=int(np.floor(v)); p=u-i; q=v-j; p=p*p*(3-2*p); q=q*q*(3-2*q); a=i&255; b=(i+1)&255; c=j&255; d=(j+1)&255; return (R[c,a]*(1-p)+R[c,b]*p)*(1-q)+(R[d,a]*(1-p)+R[d,b]*p)*q
class Plate:
    def __init__(s,n,st=('1','0')):
        D=[np.load(f'{KF_()}{n}_{q}.npz') for q in st]; c=D[0]['cam']; k=W/c[17]; s.M=c[:16].reshape(4,4); s.f=float(c[16]*k); g=lambda a: a if a.shape[1]==W else np.maximum(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),0); s.I=[np.ascontiguousarray(g(d['rgb'].astype(np.float32))) for d in D]
        s.a=np.clip(g(D[0]['a'].astype(np.float32)/255),0,1) if 'a' in D[0].files else np.ones((H,W),np.float32); z=D[0]['z'].copy(); z[~(z<1e6)]=9e3; z=cv2.resize(z,(W,H),interpolation=cv2.INTER_LINEAR); Mi=np.linalg.inv(s.M); s.C=Mi[:3,3]; R=Mi[:3,:3].astype(np.float32); u=((np.arange(W,dtype=np.float32)+.5-W/2)/s.f)[None]; v=(-(np.arange(H,dtype=np.float32)+.5-H/2)/s.f)[:,None]; s.X,s.Y,s.Z=[((R[i,0]*u+R[i,1]*v-R[i,2])*z+np.float32(s.C[i])).astype(np.float32) for i in range(3)]; s.z=z
    def px(s,x,y,h=0.): q=s.M[:3,:3]@np.array([x,y,h])+s.M[:3,3]; return q[0]/-q[2]*s.f+W/2,-q[1]/-q[2]*s.f+H/2,-q[2]
    def walkway(s,x,y,sm=.22): # 歩く道すじ(x,y の並び)の地面の高さ。足あとのくぼみはならす
        h=np.zeros(len(x))
        for _ in range(3): q=np.array([s.px(a,b,c)[:2] for a,b,c in zip(x,y,h)]); i=np.clip(q[:,0],0,W-1).astype(int); j=np.clip(q[:,1],0,H-1).astype(int); h=s.Z[j,i].astype(float)
        ok=(q[:,0]>0)&(q[:,0]<W-1)&(q[:,1]>0)&(q[:,1]<H-1); d=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]; h=np.interp(d,d[ok],h[ok]); K=np.exp(-.5*((d[:,None]-d[None])/sm)**2); return K@h/K.sum(1)
def KF_(): import keys; return keys.KF
def anchor(c,l,f): # 小さな画のカメラで、原点が写る位置(幅を1とする)と奥行き
    c,l=np.array(c,float),np.array(l,float); w=(l-c)/np.linalg.norm(l-c); r=np.cross(w,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,w); z=-c@w; return .5+(-c@r)/z*f,.5-(-c@u)/z*f,z
@njit(**FM)
def reveal(A,B,T,t,o,d,w): # T: その場所に足がつく時刻
    for y in prange(o.shape[0]):
        for x in range(o.shape[1]):
            k=min(max((t-T[y,x]-d)/w,0.),1.); k=k*k*(3-2*k)
            for c in range(3): o[y,x,c]=B[y,x,c]+(A[y,x,c]-B[y,x,c])*k
def sprite(p): d=np.load(p); return np.dstack([d['rgb'].astype(np.float32),d['a'].astype(np.float32)/255])
def place(S,cx,cy,X,Y,k): # 小さな画を、画面の (X,Y) に大きさ k で置く。戻り: 4チャンネルの板と位置
    while k<.62: S=cv2.resize(S,(S.shape[1]//2,S.shape[0]//2),interpolation=cv2.INTER_AREA); cx/=2; cy/=2; k*=2
    w,h=int(S.shape[1]*k)+4,int(S.shape[0]*k)+4; x0=int(np.floor(X-cx*k)); y0=int(np.floor(Y-cy*k)); M=np.array([[1/k,0,cx-(X-x0)/k],[0,1/k,cy-(Y-y0)/k]],np.float32); return cv2.warpAffine(S,M,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT),x0,y0
@njit(**FM)
def mirror(o,X,Y,Z,lv,S,cx,cy,k,PX,PY,y0,y1,x0,x1,ch,RT,RX,RY,t,R,amp): # 水に映った姿と、足もとから広がる輪
    sh,sw=S.shape[:2]
    for y in prange(y0,y1):
        for x in range(x0,x1):
            w=min(max((lv-Z[y,x])/.0014+.35,0.),1.)
            if w<.02: continue
            wx=X[y,x]; wy=Y[y,x]; dist=np.sqrt(wx*wx+wy*wy+ch*ch); co=ch/dist; fr=.0233+.9767*(1-co)**5; sx=0.; sy=0.
            for j in range(len(RT)):
                a=t-RT[j]
                if a<=0 or a>4.: continue
                dx=wx-RX[j]; dy=wy-RY[j]; r=np.sqrt(dx*dx+dy*dy)+1e-4; e=(r-.50*a)/(.07+.05*a)
                if abs(e)<3.: g=np.exp(-e*e)*np.cos(e*4.4)*np.exp(-a*1.1)*.10; sx+=g*dx/r; sy+=g*dy/r
            sx+=(vn(R,wx*7+t*.5,wy*7)-.5)*.007*amp; sy+=(vn(R,wx*7,wy*7-t*.6)-.5)*.010*amp; f=2.*dist*900./dist
            u=(x-PX+sx*f)/k+cx; v=((PY-y)-sy*f*1.2)/k+cy; b=1+sy*7.
            for c in range(3): o[y,x,c]*=1+(b-1)*w*min(1.,fr*2.2)
            if 1<=u<sw-2 and 1<=v<sh-2:
                i=int(u); j=int(v); p=u-i; q=v-j; al=(S[j,i,3]*(1-p)+S[j,i+1,3]*p)*(1-q)+(S[j+1,i,3]*(1-p)+S[j+1,i+1,3]*p)*q
                if al>.003:
                    for c in range(3): o[y,x,c]=o[y,x,c]*(1-.86*al*w)+fr*w*((S[j,i,c]*(1-p)+S[j,i+1,c]*p)*(1-q)+(S[j+1,i,c]*(1-p)+S[j+1,i+1,c]*p)*q)
@njit(**FM)
def put(o,S,x0,y0):
    h,w=S.shape[:2]
    for y in prange(max(0,-y0),min(h,o.shape[0]-y0)):
        for x in range(max(0,-x0),min(w,o.shape[1]-x0)):
            a=S[y,x,3]
            if a>.001:
                for c in range(3): o[y+y0,x+x0,c]=o[y+y0,x+x0,c]*(1-min(a,1.))+S[y,x,c]
@njit(**FM)
def haze(o,a,z,sky,D,col):
    for y in prange(o.shape[0]):
        for x in range(o.shape[1]):
            f=1-np.exp(-z[y,x]/D)
            for c in range(3): o[y,x,c]=(o[y,x,c]*(1-f)+a[y,x]*f*col[c])+(1-a[y,x])*sky[y,x,c]
def zoom(o,k,cx=W/2,cy=H/2): return o if k<=1.0001 else cv2.warpAffine(o,np.array([[1/k,0,cx-cx/k],[0,1/k,cy-cy/k]],np.float32),(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
GR={'mud':dict(ev=.20,con=1.55,sat=1.35,vig=.32),'print':dict(ev=.50,con=1.45,sat=1.30,vig=.42,tint=(1.14,.99,.84)),'ash':dict(ev=.20,con=1.62,sat=1.35,vig=.36,gr=.014)}
class Mud:
    OFF=.50
    def __init__(s): # 夕暮れの湖のほとり。子を抱いた人が、向こうへ歩いていく
        s.p=Plate('mud'); p=s.p; d=np.array(MUD['d']); a=(p.X-MUD['P'][0])*d[0]+(p.Y-MUD['P'][1])*d[1]; s.T=(MUD['t0']+MUD['dt']*np.round(a/MUD['step'])).astype(np.float32); sk=Sky('kloppenheim_06',.55,(1.12,.93,.84),rot=-14.,flip=True); s.sky=sk(p.M,p.f); s.hc=sk.at(0,1.5).astype(np.float32); s.o=np.empty((H,W,3),np.float32); s.d=d; s.f=190/36*1400; s.dp=11.053; k=np.arange(-9,14); lf=np.array([-d[1],d[0]]); s.S=np.array([np.array(MUD['P'])+d*q*MUD['step']+lf*(1 if q%2==0 else -1)*.065 for q in k]); s.St=MUD['t0']+MUD['dt']*k; s.ga=np.linspace(-2.5,16,420); s.gz=p.walkway(MUD['P'][0]+d[0]*s.ga,MUD['P'][1]+d[1]*s.ga)
        s.stars=None
    def frame(s,t):
        p=s.p; o=s.o; reveal(p.I[0],p.I[1],s.T,t,o,.16,.22); a_=MUD['v']*(t-MUD['t0'])-s.OFF; r=np.array(MUD['P'])+s.d*a_; X,Y,z=p.px(*r,float(np.interp(a_,s.ga,s.gz))); S=sprite(f'{KF_()}wmud/{int(round((t-MUD["t0"])*24))%36:03d}.npz'); q=S.shape[0]/1400; cx,cy=700*q,1234*q; k=(p.f/z)/(s.f*q/s.dp); hh=int(1.75*p.f/z); w=int(.75*p.f/z)
        j=(s.St<t)&(s.St>t-4.1); mirror(o,p.X,p.Y,p.Z,-.004,S,cx,cy,k,X,Y,max(0,int(Y-.08*hh)),min(H,int(Y+hh*1.1)),max(0,int(X-w*3)),min(W,int(X+w*3)),2.05,s.St[j].astype(np.float32),s.S[j,0].astype(np.float32),s.S[j,1].astype(np.float32),t,R256,1.)
        o=o.copy(); haze(o,p.a,p.z,s.sky,1500.,s.hc); q_,x0,y0=place(S,cx,cy,X,Y,k); put(o,q_,x0,y0); return zoom(o,1+.05*(t-66)/9,W*.60,H*.42)
@njit(**FM)
def _along(a,o,ys,xs,m,T,D): # 縁の面で縦にのびた模様を、縁にそってならし、平らな地面の粒をのせる
    h,w=m.shape; dh,dw=D.shape
    for i in prange(len(ys)):
        y0,x0=ys[i],xs[i]; s0=s1=s2=q=0.
        for sg in (-1.,1.):
            y,x=float(y0),float(x0)
            for k in range(26):
                yi,xi=int(y+.5),int(x+.5)
                if yi<0 or xi<0 or yi>=h or xi>=w: break
                e=(1.-k/26.)*(m[yi,xi]+.001)*(1. if k else .5); s0+=a[yi,xi,0]*e; s1+=a[yi,xi,1]*e; s2+=a[yi,xi,2]*e; q+=e; ty,tx=T[yi,xi,0],T[yi,xi,1]; y+=sg*ty*1.4; x+=sg*tx*1.4
        g=D[y0%dh,x0%dw]/q; b=m[y0,x0]; o[y0,x0,0]=a[y0,x0,0]*(1-b)+s0*g*b; o[y0,x0,1]=a[y0,x0,1]*(1-b)+s1*g*b; o[y0,x0,2]=a[y0,x0,2]*(1-b)+s2*g*b
def rim(z,c): # 奥行きから高さをもどして、切り立った面の場所と、縁の向きを出す
    h,w=z.shape; M=np.linalg.inv(c[:16].reshape(4,4).astype(np.float64)); f,W_,H_=c[16:19]; k=W_/w; X,Y=np.meshgrid((np.arange(w)+.5)*k-W_/2,H_/2-(np.arange(h)+.5)*k); Q=(np.stack([X/f,Y/f,-np.ones_like(X)],-1)*z[...,None])@M[:3,:3].T+M[:3,3]; m=np.zeros((h,w))
    for ax in (0,1): d=np.diff(Q,axis=ax); s=np.abs(d[...,2])/(np.hypot(d[...,0],d[...,1])+1e-7); p=[(0,1),(0,0)] if ax==0 else [(0,0),(0,1)]; m=np.maximum(m,np.pad(s,p))
    m=cv2.morphologyEx(np.clip((m-1.0)/1.2,0,1).astype(np.float32),cv2.MORPH_CLOSE,np.ones((5,5))); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))),(0,0),1.2); q=cv2.GaussianBlur(Q[...,2].astype(np.float32),(0,0),3.); gy,gx=np.gradient(q); n=np.hypot(gy,gx)+1e-9; up=lambda a: cv2.resize(a.astype(np.float32),(w*2,h*2),interpolation=cv2.INTER_LINEAR)
    return up(m),np.stack([up(gx/n),up(-gy/n)],-1)
class Print:
    def __init__(s): # 一つの足あと。日が何度もめぐって、かわいていく
        g=lambda n: (lambda a: a if a.shape[1]==W else np.maximum(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),0))(np.load(f'{KF_()}print_{n}.npz')['rgb'].astype(np.float32)); s.g=lambda n: g(n) if n=='wet' else s.dry(n); s.w=g('wet'); s.c={}; s.r=None
    def dry(s,n):
        z=np.load(f'{KF_()}print_{n}.npz'); a=z['rgb'].astype(np.float32)
        if a.shape[1]==z['z'].shape[1]*2:
            if s.r is None: m,T=rim(z['z'],z['cam']); s.r=(m,T,*[q.astype(np.int64) for q in np.nonzero(m>.02)])
            m,T,ys,xs=s.r; h,w=m.shape; q=a[int(h*.06):int(h*.42),int(w*.60):int(w*.94)].mean(-1); D=np.clip(q/cv2.GaussianBlur(q,(0,0),7),.45,1.6); D=np.hstack([D,D[:,::-1]]); D=np.vstack([D,D[::-1]]); o=a.copy(); _along(a,o,ys,xs,m,T,D.astype(np.float32)); a=o
        return a if a.shape[1]==W else np.maximum(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),0)
    def day(s,k):
        k=float(np.clip(k,0,11)); i=int(min(k,10)); u=k-i
        for j in list(s.c):
            if j not in (i,i+1): del s.c[j]
        for j in (i,i+1):
            if j not in s.c: s.c[j]=s.g(f'd{j}')
        return s.c[i]*(1-u)+s.c[i+1]*u
    def frame(s,t):
        T=[76.5,77.45,78.2,79.7]; wet=1-float(ss(76.2,78.0,t))
        if t<76.35: o=s.w.copy()
        else:
            n=0 if t<T[1] else 1 if t<T[2] else 2; a,b=T[n],T[n+1]; u=np.clip((t-a)/(b-a),0,1); u=u if n<2 else 1-(1-u)**2.2; e=[11.4,11.4,9.6][n]; k=-.4+(e+.4)*u; night=float(np.clip(1-(k+.4)/1.3,0,1)*(1 if n else 0)+np.clip((k-10.1)/1.3,0,1)); d=s.day(k)*(1-.93*night)+np.array([.010,.016,.034],np.float32)*night
            tn=np.array([.34,.27,.22],np.float32)*1.; d=d*(1-wet*.62)*(1-wet*(1-np.array([1.,.86,.72],np.float32)*.95)); m=float(ss(76.3,76.7,t)); o=s.w*(1-m)+d*m
        return zoom(o.astype(np.float32),1+.045*(t-75)/6)
@njit(**FM)
def shade(o,X,Y,z,M,bx,by,S,k,c):
    h,w=M.shape
    for y in prange(o.shape[0]):
        for x in range(o.shape[1]):
            u=(X[y,x]-bx)/S-.5; v=(Y[y,x]-by)/S-.5
            if 0<=u<w-1.01 and 0<=v<h-1.01 and z[y,x]<100:
                i=int(u); j=int(v); p=u-i; q=v-j; a=((M[j,i]*(1-p)+M[j,i+1]*p)*(1-q)+(M[j+1,i]*(1-p)+M[j+1,i+1]*p)*q)/255.*k
                for d in range(3): o[y,x,d]*=1-a*(1-c[d])
@njit(**FM)
def plume(o,hx,hy,s,t,R,lit,pl,pd): # 噴煙。(hx,hy)=山のふもとの真ん中(画素) s=山の高さ(画素)
    for y in prange(o.shape[0]):
        for x in range(o.shape[1]):
            u=(x-hx)/s; v=(hy-y)/s
            if v<-.05: continue
            # 噴煙
            if v>.86:
                q=v-.95; cx=.02+.42*max(q,0.)**1.35+.05*np.sin(q*4-t*.10); wd=.072+.52*max(q,0.)**.72; e=(u-cx)/wd
                if abs(e)<1.9 and q>-.03:
                    n=0.; a=.5; fu=(u-cx)*3.4/(.35+wd*2.0)+40.; fv=q*3.2-t*.055+20.
                    for k in range(5): n+=a*vn(R,fu,fv); a*=.5; fu=fu*2.05+7.3; fv=fv*2.05+3.1
                    m=0.; a=.5; fu=(u-cx+.05)*3.4/(.35+wd*2.0)+40.; fv=(q-.05)*3.2-t*.055+20.
                    for k in range(4): m+=a*vn(R,fu,fv); a*=.5; fu=fu*2.05+7.3; fv=fv*2.05+3.1
                    d=(1.-abs(e)*.72+(n-.5)*2.1)*1.6; d=min(max(d,0.),1.)*min(1.,(q+.03)/.04)*np.exp(-max(q,0.)*.55); d=d*d*(3-2*d)*pd; g=min(max(.55+(m-n)*4.2+.18*e,.0),1.4)
                    em=np.exp(-max(q,0.)/.055)*(.55+.45*vn(R,u*30.+t*.9,q*22.-t*1.3))
                    for c in range(3): o[y,x,c]=o[y,x,c]*(1-d)+d*(pl[c]*(1-.55*g)+lit[c]*g*.55+(.55,.17,.035)[c]*em*lit[0])
def mount(o,S,hx,hy,s,hc): # 立体で描いた火山を、遠くの空気ごしに置く
    h,w=S.shape[:2]; k=s/1000./(w/5600.); q,x0,y0=place(S,w/2,h/2+w*500/5600.,hx,hy,k); v=((hy-(np.arange(q.shape[0])+y0))/s)[:,None,None].astype(np.float32); f=np.clip(.40+.34*np.exp(-np.clip(v,0,2)/.22),0,.97).astype(np.float32); q[...,:3]=q[...,:3]*(1-f)+q[...,3:]*hc*f; put(o,q,x0,y0)
def dawn(o): # 火山のうしろの、雲ごしの光
    yy,xx=np.mgrid[0:H:4,0:W:4].astype(np.float32); g=cv2.resize(.9*np.exp(-(np.hypot(xx-W*.703,(yy-H*.417)*1.25)/(W*.286))**1.35),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; return (o*(1+g*1.15)+g*np.array([.30,.235,.165],np.float32)).astype(np.float32)
class Ash:
    def __init__(s): # 火山灰の原。背の高い影と小さな影が、手をつないで横切る
        s.p=p=Plate('ash'); A=ASH; tall=A['t0']+A['dt']*np.round((p.X-A['x0'])/A['step']); small=A['t2']+A['dt2']*np.round((p.X-A['x0']-.28)/A['step2']); s.T=np.where(p.Y>9.19,tall,small).astype(np.float32); sk=Sky('overcast_soil',.40); s.sky=dawn(sk(p.M,p.f)); s.hc=sk.at(0,2.).astype(np.float32); s.o=np.empty((H,W,3),np.float32); d=np.load(f'{KF_()}wash_shadow.npz'); s.sh=d['s'].astype(np.float32); s.bx=d['box']; s.S=float(d['S']); g=np.random.default_rng(3); n=7500; s.fl=(g.uniform(-9,9,n),1.2+15*g.random(n)**1.25,g.uniform(0,6,n),g.uniform(.38,.62,n),g.uniform(0,6.28,(n,2)),g.uniform(.0030,.0080,n)); s.hy=p.px(0,9e3,0)[1]; s.gx=np.linspace(-5.2,4.2,260); s.gz=(p.walkway(s.gx,s.gx*0+A['y'])+p.walkway(s.gx,s.gx*0+A['y']-.42))/2; s.an=anchor((-.4,-10.,1.86),(.12,0,.74),190/36); s.v=sprite(f'{KF_()}volcano.npz'); i=int(s.hy); y=np.arange(i-90,i+330,dtype=np.float32)-s.hy; s.my=(i-90,i+330); s.ma=(.7*np.where(y<0,np.exp(-(y/26)**2),np.exp(-y/95)))[:,None,None].astype(np.float32); s.mc=.95*cv2.GaussianBlur(s.sky[i-60:i-8].mean(0)[None],(0,0),sigmaX=260) # 地平線の低いもや
    def frame(s,t):
        p=s.p; A=ASH; o=s.o; reveal(p.I[0],p.I[1],s.T,t,o,.30,.35); x=A['x0']+A['v']*(t-A['t0'])-.27; i=int(round((t-A['t0'])*24))%96; o=o.copy(); shade(o,p.X,p.Y,p.z,s.sh[i],x+s.bx[0],A['y']+s.bx[2],s.S,.92,np.array([.34,.40,.52],np.float32)); sky=s.sky.copy(); plume(sky,W*.70,s.hy+6,H*.205,t,R256,s.hc*np.array([1.05,.95,.86],np.float32),s.hc*np.array([.33,.33,.37],np.float32),.97); mount(sky,s.v,W*.70,s.hy+4,H*.205,s.hc*np.array([.86,.88,.95],np.float32)); haze(o,p.a,p.z,sky,420.,s.hc*np.array([.93,.93,.96],np.float32)); a,b=s.my; o[a:b]=o[a:b]*(1-s.ma)+s.mc*s.ma
        X,Y,z=p.px(x,A['y'],float(np.interp(x,s.gx,s.gz))); S=sprite(f'{KF_()}wash/{i:03d}.npz'); w=S.shape[0]; k=(p.f/z)/(190/36*w/s.an[2]); q,x0,y0=place(S,s.an[0]*w,s.an[1]*w,X,Y,k); q[...,:3]=q[...,:3]*.97+q[...,3:]*s.hc*.03; put(o,q,x0,y0)
        a,b,c,v,ph,r=s.fl; dt=t-100.; Zf=(c-v*dt)%6.; Xf=(a+.22*dt+.10*np.sin(dt*1.3+ph[:,0])+9)%18-9; Yf=b; q_=p.M[:3,:3]@np.stack([Xf,Yf+.05*np.sin(dt+ph[:,1]),Zf])+p.M[:3,3:4]; D=-q_[2]; ok=D>.6; X_=(q_[0]/D*p.f+W/2)[ok]; Y_=(-q_[1]/D*p.f+H/2)[ok]; D=D[ok]; R=r[ok]*p.f/D; bl=np.abs(1-9.4/D)*2.2; R2=np.sqrt(R*R+bl*bl+.6); al=np.clip((R/R2)**2*.95,.05,.52)*fade_(t); C=np.tile((s.hc*np.array([.66,.64,.64],np.float32)),(len(D),1)).astype(np.float32); discs(o,X_.astype(np.float32),Y_.astype(np.float32),R2.astype(np.float32),C,al.astype(np.float32),np.full(len(D),.6,np.float32),False)
        return zoom(o,1+.045*(t-105)/12,W*.5,H*.60)
def fade_(t): return .35+.65*float(ss(105,111,t))
if __name__=='__main__':
    import keys,time; keys.KF=sys.argv[2]; S={'mud':Mud,'print':Print,'ash':Ash}; R=[]; C={}
    for a in sys.argv[3:]:
        n,t=a.split('@'); t=float(t); C.setdefault(n,None); C[n]=C[n] or S[n](); t0=time.time(); o=C[n].frame(t); q=finish(o,int(t*24),**GR[n]); print(a,'%.1f秒'%(time.time()-t0)); R.append(cv2.resize((np.clip(q,0,1)*255).astype(np.uint8)[...,::-1],(960,540),interpolation=cv2.INTER_AREA))
    if len(R)%2: R.append(R[-1]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]),[1,90])
