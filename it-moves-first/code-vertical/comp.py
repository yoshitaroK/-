"""仕上げ: 背景(絵の具調+線)に、人物(セル画調)と影(生きた影)を重ねる"""
import math,numpy as np,cv2,os,sys; cv2.setNumThreads(int(os.environ.get('TH','2')))
R0='/tmp/claude-0/s/813403048463/scratchpad/w/'
def ss(a,b,t): x=np.clip((t-a)/(b-a),0,1); return x*x*(3-2*x)
def gb(a,s): return cv2.GaussianBlur(a,(0,0),s) if s>.2 else a
def wide(a,s,f=4): h,w=a.shape[:2]; q=cv2.resize(a,(w//f,h//f),interpolation=cv2.INTER_AREA); sg=max(s/f,.3); k=2*int(math.ceil(6.5*sg))+1; return cv2.resize(cv2.GaussianBlur(q,(k,k),sg),(w,h),interpolation=cv2.INTER_LINEAR)
CAM=dict(P1=((.2,-8.6,.72),(.35,3.,1.62),30),P2=((.35,-7.3,3.35),(.45,-1.35,.0),35),P4=((.15,-7.4,1.45),(.15,-.6,.62),33),N6=((-.55,-5.2,.42),(.25,6.,2.15),30),N7=((0,-.35,8.6),(0,-.349,0),34),N8=((.75,-1.75,.42),(1.28,2.2,1.28),30),N9=((.2,-.4,1.2),(2.15,3.2,4.75),58),R1=((1.45,-2.45,1.28),(.62,1.8,1.36),27),R2=((.95,-.85,1.62),(1.16,2.,1.98),28),W=((.6,-9.6,8.0),(-.95,.15,.45),58))
from vcam import *
CAM={k:v[:3] for k,v in CAMV.items()}
def basis(k): l,t,f=CAM[k]; l=np.array(l,float); z=l-np.array(t); z/=np.linalg.norm(z); x=np.cross((1,0,0) if k=='N7' else (0,0,1),z); x/=np.linalg.norm(x); return l,x,np.cross(z,x),z,f
def proj(k,P,W): l,x,y,z,f=basis(k); v=np.array(P,float)-l; d=-(v@z); s=f/36.*W*16/9; return np.array([W/2+v@x/d*s,W*8/9-v@y/d*s])
def projdir(k,d,W): l,x,y,z,f=basis(k); return proj(k,l+np.array(d)*1e4,W)
SUN={}
def sdir(el,az): e,a=np.radians(el),np.radians(az); return np.array([-np.sin(a),-np.cos(a),-np.tan(e)])
KEY=dict(P1=('s',sdir(*SUN1)),P2=('s',sdir(21,6)),P4=('s',sdir(22,3)),N6=('p',(1.9,3.2,4.56)),N7=('p',(-2.6,3.3,3.9)),N8=('p',(1.9,3.2,4.56)),N9=('p',(1.9,3.2,4.56)),R1=('p',LR),R2=('p',LR),W=('p',LW))
def cast(k,P,wall=None): # 光にそって床(z=0)や壁(y=2)へ落とす
    t,q=KEY[k]; P=np.array(P,float); d=np.array(q) if t=='s' else P-np.array(q); return P+d*((-P[2]/d[2]) if wall is None else (wall-P[1])/d[1])
_n={}
def noise(W,H,sx,sy,seed): # なめらかなむら
    k=(W,H,sx,sy,seed)
    if k not in _n: r=np.random.default_rng(seed); o=0
    if k not in _n:
        for i in range(4): f=2**i; a=r.standard_normal((max(2,int(H/sy*f))+3,max(2,int(W/sx*f))+3)).astype(np.float32); o=o+cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)*.55**i
        _n[k]=o/(np.abs(o).max()+1e-6)
    return _n[k]
def kuwa(a,r): # 絵の具のかたまりのような面にする
    m=cv2.blur(a,(r,r)); l=a.mean(2); v=cv2.blur(l*l,(r,r))-cv2.blur(l,(r,r))**2; h=r//2; best=None
    for dx,dy in ((-h,-h),(h,-h),(-h,h),(h,h),(0,-h),(0,h),(-h,0),(h,0)):
        M=np.float32([[1,0,dx],[0,1,dy]]); mm=cv2.warpAffine(m,M,m.shape[1::-1],borderMode=cv2.BORDER_REFLECT); vv=cv2.warpAffine(v,M,m.shape[1::-1],borderMode=cv2.BORDER_REFLECT)
        if best is None: best,bv=mm,vv
        else: q=vv<bv; best=np.where(q[...,None],mm,best); bv=np.where(q,vv,bv)
    return best
def edges(N,z,s=1.):
    def g(a): x=cv2.Sobel(a,cv2.CV_32F,1,0,ksize=3); y=cv2.Sobel(a,cv2.CV_32F,0,1,ksize=3); q=x*x+y*y; return np.sqrt(q.sum(2) if q.ndim==3 else q)/4
    lz=1/np.maximum(z,.05); return np.maximum(ss(.35,.95,g(N)*s),ss(.02,.07,g(lz)/np.maximum(lz,1e-3)*.6))
def lum(a): return a@np.array([.3,.55,.15],np.float32)
L=dict( # 見た目: 主光の色と強さ, 環境の倍率, 影の色, 人物の主光・環境光・ふちの光(向き, 色), もやの色と距離, 露出
 P=dict(kt=(1.,.50,.20),ks=1.0,am=(.80,.46,.62),sh=(.085,.022,.075),ck=(1.5,.72,.30),ca=(.20,.105,.17),rd=(.15,1.,.25),rc=(2.6,1.15,.38),rt=.30,hz=(.80,.24,.12),hd=190.,ex=1.,ink=(.030,.010,.028)),
 N=dict(kt=(1.,.66,.30),ks=1.,am=(.55,1.05,1.35),sh=(.004,.006,.022),ck=(1.55,.95,.42),ca=(.085,.100,.175),rd=(.3,.7,.65),rc=(1.9,1.2,.55),rt=.45,hz=(.020,.075,.115),hd=26.,ex=1.,ink=(.004,.007,.018)),
 R=dict(kt=(1.,.56,.24),ks=1.,am=(.62,.95,1.35),sh=(.010,.005,.020),ck=(.92,.56,.28),ca=(.070,.085,.14),rd=(.8,-.5,.35),rc=(.20,.55,1.1),rt=.50,hz=(0,0,0),hd=1e9,ex=1.,ink=(.010,.006,.016)),
 W=dict(kt=(1.,.66,.30),ks=1.,am=(.55,1.05,1.35),sh=(.004,.006,.022),ck=(1.55,.95,.42),ca=(.045,.095,.16),rd=(.7,.4,.6),rc=(1.6,1.05,.5),rt=.45,hz=(.020,.070,.11),hd=60.,ex=1.,ink=(.004,.007,.018)))
KS=dict(P1=2.0,P2=.80,P4=.75,N6=8.,N7=3.4,N8=8.,N9=1.,R1=13.,R2=12.,W=9.); AS=dict(P1=1.0,P2=1.0,P4=.9,N6=1.,N7=1.5,N8=1.,N9=2.5,R1=1.35,R2=1.2,W=1.9); CR=dict(P1=.55,P2=.6,P4=.5,N6=.10,N7=.10,N8=.09,R1=.025,R2=.03,W=.08)
def sky(k,W,H):
    y,x=np.mgrid[0:H,0:W].astype(np.float32); u=y/H; q=W/1080
    if k[0]=='P':
        hy=proj(k,np.array(CAM[k][0])+[0,1e4,0],W)[1]/H; v=np.clip((hy-u)/max(hy,.35)*1.25,0,1)[...,None]; c=[np.array(a,np.float32) for a in ((1.35,.62,.17),(1.05,.27,.085),(.50,.085,.105),(.17,.040,.115))]; o=c[0]*(1-ss(0,.30,v))+c[1]*(ss(0,.30,v)-ss(.25,.62,v))+c[2]*(ss(.25,.62,v)-ss(.6,1.,v))+c[3]*ss(.6,1.,v)
        n=noise(W,H,820*q,120*q,3)+.55*noise(W,H,300*q,52*q,4); n2=np.roll(n,-int(16*q),0); cl=ss(.10,.17,n)*ss(1.05,.55,v[...,0]*0+u/max(hy,.3)); li=ss(.02,.12,n-n2)*cl; o=o*(1-.62*cl[...,None])+cl[...,None]*.62*np.array((.42,.075,.11))+li[...,None]*np.array((1.2,.42,.14))*.75
        d=-KEY[k][1]; s=projdir(k,d,W); r=np.hypot(x-s[0],y-s[1])/q; o=o+np.array((3.4,2.3,1.05))*ss(73,69,r)[...,None]+np.array((1.3,.52,.14))*np.exp(-(r/230)**1.1)[...,None]*.8; return o.astype(np.float32)
    v=np.clip(u*1.4,0,1)[...,None]; o=np.array((.006,.017,.045))*(1-v)+np.array((.022,.085,.125))*v; n=noise(W,H,700*q,170*q,5)+.5*noise(W,H,240*q,70*q,6); cl=ss(.02,.12,n); o=o+cl[...,None]*np.array((.010,.030,.046)); r=np.random.default_rng(3); st=np.zeros((H,W),np.float32); [st.__setitem__((int(r.random()*H*.6),int(r.random()*W)),r.uniform(.2,1)) for _ in range(170)]; o=o+gb(st,.8*q+.3)[...,None]*(1-cl[...,None])*np.array((.8,1,1.2)); mx,my={'N6':(.30,.17),'N8':(.24,.19),'N9':(.22,.27)}.get(k,(.4,.2)); d=np.hypot(x-mx*W,y-my*H)/q; R=60 if k!='N9' else 96; o=o+np.array((.75,.95,1.))*(ss(R+2,R-2,d)*(.80+.25*noise(W,H,60*q,60*q,8)))[...,None]+np.array((.05,.12,.17))*np.exp(-(d/(R*2.6))**1.2)[...,None]; return o.astype(np.float32)
def eyes(im,a,b,op,q,col=(1.,.97,.92),slant=.34,wd=1.,glow=1.): # 影に開く、二つの細い目
    if op<=.02: return im
    H,W=im.shape[:2]; m=np.zeros((H,W),np.uint8); a,b=np.array(a),np.array(b); c=(a+b)/2; ax=b-a; D=np.linalg.norm(ax); ax=ax/D; up=np.array([ax[1],-ax[0]]); up=up if up[1]<0 else -up; u=np.linspace(0,1,24)
    for e,sg in ((a,-1),(b,1)):
        ow=ax*sg; l=D*.50*wd; h=D*.27*op; p0=e-ow*l*.62-up*l*slant*.42; p1=e+ow*l*.85+up*l*slant*.95; T=p0[None]*(1-u[:,None])+p1[None]*u[:,None]; f=(np.sin(np.pi*u**.80))[:,None]; tp=T+up*h*f*.62; bt=T-up*h*f*.78; cv2.fillPoly(m,[np.round(np.r_[tp,bt[::-1]]*16).astype(np.int32)],255,cv2.LINE_AA,4)
    M=m.astype(np.float32)/255; g=wide(M,26*q)*1.3+gb(M,6*q)*.6; im=im*(1-M[...,None])+np.array(col,np.float32)*2.4*M[...,None]; return im+g[...,None]*np.array((.42,.20,.75),np.float32)*glow
def grade(c,q,seed,W,H,vig=.55,ca=1.2,grain=.022):
    b=np.maximum(c-.85,0); b=np.minimum(b,4.); c=c+wide(b,14*q)*.55+wide(b,60*q,8)*.40; c=np.maximum(c,0); c=c*(1+c*.10)/(1+c*.62); c=c**(1/2.2); g=lum(c)[...,None]; c=g+(c-g)*1.14; c=c+.05*np.sin((c-.5)*np.pi)*(c<1)
    y,x=np.mgrid[0:H,0:W].astype(np.float32); r2=((x/W-.5)**2+(y/H-.5)**2*.8); c=c*(1-vig*ss(.10,.62,r2*1.6))[...,None]; r=np.random.default_rng(seed); n=cv2.resize(r.standard_normal((H//2+1,W//2+1)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); c=c+n[...,None]*grain*(1.1-np.clip(g,0,1))
    if ca: k=ca*q/W*2; M=lambda s: np.float32([[1+s,0,-s*W/2],[0,1+s,-s*H/2]]); c=np.dstack([cv2.warpAffine(c[...,0],M(k),(W,H),borderMode=cv2.BORDER_REFLECT),c[...,1],cv2.warpAffine(c[...,2],M(-k),(W,H),borderMode=cv2.BORDER_REFLECT)])
    return np.clip(c,0,1)
PW=int(os.environ.get('PW','900'))
def fixhat(D): # 帽子を突きぬけた額を、帽子の色と向きに置きかえる
    m=D['m']; a=D['A']/np.maximum(m,.2)[...,None]; hat=(np.abs(a-np.array((.06,.05,.05),np.float32)).max(2)<.02)&(m>.5)
    if hat.sum()<200: return D
    ys=np.where(hat.any(1))[0]; yy=np.arange(len(m))[:,None]; top=np.where(m>.5)[0].min(); hat&=(yy<top+(np.where(m>.5)[0].max()-top)*.20); D['A'][cv2.dilate(hat.astype(np.uint8),np.ones((3,3),np.uint8))>0]*=.085; yb=np.where(hat,yy,-1).max(0); P=(yy<yb[None])&(m>.3)&~hat&(a[...,0]>.09)
    if not P.any(): return D
    P=cv2.dilate(P.astype(np.uint8),np.ones((3,3),np.uint8))>0; P&=(yy<=yb[None]); w=gb(hat.astype(np.float32),7)+1e-4; N=gb(D['N']*hat[...,None],7)/w[...,None]; K=gb(D['K']*hat,7)/w; D['A'][P]=np.array((.0051,.0038,.0047),np.float32)*m[P][:,None]; D['N'][P]=N[P]; D['K'][P]=K[P]; return D
class Shot:
    def __init__(s,name,W,pdir,ddir):
        s.n=name; s.k=k='R1' if name=='R3' else name; s.W=W; s.H=H=W*16//9; s.q=q=W/1080; s.dd=ddir; p=dict(np.load(pdir+f'{k}_{PW}.npz')) if os.path.exists(pdir+f'{k}_{PW}.npz') else dict(np.load(pdir+f'{k}_360.npz')); f=lambda a: (lambda v: v if v.shape[1]==W else cv2.resize(v,(W,H),interpolation=cv2.INTER_NEAREST if a=='z' else cv2.INTER_CUBIC if a in('key','rest') else cv2.INTER_LINEAR))(np.nan_to_num(p[a].astype(np.float32))); s.lk=l=L[k[0]]; fl=lambda a: cv2.resize(np.maximum(np.nan_to_num(p[a].astype(np.float32)),0),(W,H),interpolation=cv2.INTER_LINEAR); K,R,al,N,z=np.maximum(f('key'),.85*fl('key')),np.maximum(f('rest'),.85*fl('rest')),f('a'),f('n'),f('z'); z=np.where(z<=0,6e4,z); cf=pdir+f'c_{k}_{W}.npz'
        r=max(3,int(round(7*q))|1); K=kuwa(K,r)*.75+K*.25; R=kuwa(R,r)*.7+R*.3; K=K*KS[k]*l['ks']; K=1.5*(1-np.exp(-K/1.5)); lu=lum(K)[...,None]+1e-5; pz=np.floor(np.log2(lu)*1.6)/1.6; fr=np.log2(lu)*1.6; fr=fr-np.floor(fr); pz=2**(pz+ss(.35,.65,fr)/1.6); K=K*(.45+.55*pz/lu)
        tx=1+.10*noise(W,H,46*q,9*q,11)+.09*noise(W,H,9*q,40*q,12); s.K=K*np.array(l['kt'],np.float32)*tx[...,None]; s.R=R*np.array(l['am'],np.float32)*AS[k]*tx[...,None]; s.al=al; s.sky=sky(k,W,H) if k[0] in 'PN' else np.zeros((H,W,3),np.float32); s.ink=edges(N,z)*np.exp(-np.minimum(z,1e3)/(60. if k[0]!='P' else 90.))*al*(.55 if k[0]!='N' else .4); s.ink=s.ink*(1-ss(4,12,cv2.dilate(lum(s.R),np.ones((11,11),np.uint8)))); s.fog=(1-np.exp(-np.maximum(z-4,0)/l['hd']))*al; s.z=z
        b=np.nan_to_num(np.load(ddir+f'/{name}_base.npz')['K'].astype(np.float32)) if name!='N9' else np.ones((H,W),np.float32); s.b0=b; s.B=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR) if b.shape[1]!=W else b; s.c={}; s.mn=None
    def load(s,i):
        if i not in s.c:
            if len(s.c)>3: s.c.pop(next(iter(s.c)))
            if os.environ.get('PRE') and not os.path.exists(s.dd+f'/{s.n}_{i:03d}.npz'): import glob; g_=[int(f[-7:-4]) for f in glob.glob(s.dd+f'/{s.n}_[0-9]*.npz')]; j_=min(g_,key=lambda a:abs(a-i)); return s.load(j_)
            d=np.load(s.dd+f'/{s.n}_{i:03d}.npz'); D={a:np.nan_to_num(d[a].astype(np.float32)) for a in ('K','m','N','A')}; D['m']/=255; E=d['eye']; D=fixhat(D) if s.n=='W' else D
            if 'box' in d: x0,y0,w_,h_=[int(v) for v in d['box']]; hh,ww=D['m'].shape; y0=min(y0,h_-hh); x0=min(x0,w_-ww); G={}; [G.__setitem__(a,s.b0.copy() if a=='K' else np.zeros((h_,w_)+v.shape[2:],np.float32)) for a,v in D.items()]; [G[a].__setitem__((slice(y0,y0+hh),slice(x0,x0+ww)),D[a]) for a in D]; D=G
            D['eye']=E
            if D['K'].shape[1]!=s.W: D={a:(cv2.resize(v,(s.W,s.H),interpolation=cv2.INTER_CUBIC) if a!='eye' else v) for a,v in D.items()}; D['m']=np.clip(D['m'],0,1)
            s.c[i]=D
        return s.c[i]
    def shadow(s,D): bw=ss(.0015,.012,s.B/s.B.max()); v=1-bw*(1-np.clip(D['K']/np.maximum(s.B,1e-6),0,1)); v=np.where(D['m']>.03,1.,v); m=D['m']; w=np.clip(1-m,0,1); v=np.clip(v,0,1); q=max(1,int(5*s.q))|1; vv=cv2.erode(v,np.ones((q,q),np.uint8)); o=1-np.where(m>.03,vv,v); return cv2.medianBlur((o*255).astype(np.uint8),5 if s.q>.6 else 3).astype(np.float32)/255
    def draw(s,i,t,live=0.,lit=1.,eye=None,static=None,extra=None,haze=1.,boil=1.,cone=0.): # live: 影が生きている度合い
        W,H,q,l=s.W,s.H,s.q,s.lk; D=s.load(i); S=s.shadow(D); st=int(t*12); lv=None
        if live>0:
            if static is not None: S0=np.minimum(s.shadow(s.load(static[0])),s.shadow(s.load(static[1]))); S0=np.minimum(S0,S)
            else: S0=0*S
            lv=np.clip(S-S0,0,1); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); a=(2.+7*live)*q*boil; dx=noise(W,H,90*q,90*q,20+st%5)*a+noise(W,H,26*q,26*q,30+st%7)*a*.6; dy=noise(W,H,90*q,90*q,40+st%6)*a+noise(W,H,26*q,26*q,50+st%5)*a*.6; lv=cv2.remap(lv,xx+dx,yy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); lv=ss(.25,.75,gb(lv,1.6*q)); S=np.maximum(S0,lv)
        S=S*lit+(1-lit)*0; V=(1-S)[...,None]*lit; bg=s.R*(1-.70*S[...,None])+s.K*V+np.array(l['sh'],np.float32)*S[...,None]*.8; bg=bg*(1-.80*s.ink[...,None])+np.array(l['ink'])*.8*s.ink[...,None]
        if lv is not None: # 縁に色のずれ、中にうごめく墨
            d=int(round((3+5*live)*q)); r_=np.clip(np.roll(lv,d,1)-lv,0,1); c_=np.clip(np.roll(lv,-d,1)-lv,0,1); gl=wide(lv,16*q)*(1-lv); kk=live*(.35+.65*lum(s.K*lit+s.R).clip(0,1)); bg=bg+(r_[...,None]*np.array((.95,.04,.42))+c_[...,None]*np.array((.03,.42,.95)))*kk[...,None]*.85-bg*(gl*.55*live)[...,None]; ink=noise(W,H,150*q,34*q,60+(st//2)%6); bg=bg*(1-.80*live*lv[...,None])+(lv*live*(.010+.030*ss(.05,.32,ink)))[...,None]*np.array((.55,.25,1.))
        bg=bg*(1-s.fog[...,None]*haze)+np.array(l['hz'],np.float32)*(s.fog*haze)[...,None]; bg=bg*s.al[...,None]+s.sky*(1-s.al[...,None])
        if eye is not None and D['eye'].any():
            wl=2. if s.k[0]=='R' else None; e=[proj(s.k,cast(s.k,p,wl),W) for p in D['eye'][:2]]; bg=eyes(bg,e[0],e[1],eye,q)
        if extra is not None: bg=extra(bg,s,t)
        m=D['m']; A=np.maximum(D['A'],0)/np.maximum(m,.25)[...,None]; N=D['N']; nl=np.linalg.norm(N,axis=2,keepdims=True); N=N/np.maximum(nl,.2); cr=CR.get(s.k,.1); kk=D['K']/cr; li=ss(.16,.24,kk)*.62+ss(.62,.72,kk)*.38; fill=(.55+.30*N[...,2]+.15*N[...,0]); rd=np.array(l['rd']); rd=rd/np.linalg.norm(rd); _,x,y,z_,_=basis(s.k); fc=1-np.abs(N@z_).clip(0,1); rim=ss(l['rt'],l['rt']+.14,fc*(.35+.65*(N@rd)).clip(0,1)*1.35)
        c=A*(np.array(l['ca'],np.float32)*(ss(.30,.36,fill)*.40+.60)[...,None]*1.6+np.array(l['ck'],np.float32)*(li*lit)[...,None]); c=c+np.array(l['rc'],np.float32)*(rim*(.15+.85*lit))[...,None]*(.10+.55*A)
        def g(a): X=cv2.Sobel(a,cv2.CV_32F,1,0,ksize=3); Y=cv2.Sobel(a,cv2.CV_32F,0,1,ksize=3); r=X*X+Y*Y; return np.sqrt(r.sum(2) if r.ndim==3 else r)/4
        e=np.maximum(ss(.30,.70,g(gb(N*m[...,None],.6*q))*1.0),ss(.10,.30,g(gb(np.sqrt(A)*m[...,None],.6*q)))); e=np.maximum(e*.85,ss(.10,.45,g(gb(m,.8*q)))*.9); e=gb(cv2.dilate(e,np.ones((2,2),np.uint8)) if q>.8 else e,.5*q); c=c*(1-.88*e[...,None])+np.array(l['ink'],np.float32)*.88*e[...,None]
        c=c*(1-.30*haze*(1-np.exp(-0/l['hd'])))
        out=bg*(1-m[...,None])+c*m[...,None]
        if s.k[0] in 'P' and s.k!='P2': # 太陽の光の筋
            o=ss(1.0,2.2,lum(out*(1-s.al[...,None])*(1-m[...,None]))); h4,w4=H//4,W//4; a=cv2.resize(o,(w4,h4),interpolation=cv2.INTER_AREA); c0=projdir(s.k,-KEY[s.k][1],W)/4; 
            for z in (1.03,1.06,1.12,1.24): M=np.float32([[z,0,(1-z)*c0[0]],[0,z,(1-z)*c0[1]]]); a=.5*a+.5*cv2.warpAffine(a,M,(w4,h4),borderMode=cv2.BORDER_REPLICATE)
            out=out+cv2.resize(gb(a,2),(W,H))[...,None]*np.array((1.1,.42,.12),np.float32)*.9
        return out
def move(c,z=1.,dx=0.,dy=0.,rot=0.): # 画面全体のゆっくりした動き
    H,W=c.shape[:2]; M=cv2.getRotationMatrix2D((W/2,H/2),rot,z); M[:,2]+=[dx*W/1080,dy*W/1080]; w=lambda i: cv2.warpAffine(c,M.astype(np.float32),(W,H),flags=i,borderMode=cv2.BORDER_REFLECT); return np.maximum(w(cv2.INTER_CUBIC),.85*w(cv2.INTER_LINEAR))
if __name__=='__main__':
    from PIL import Image; import time; W=int(sys.argv[1]); T=[('P1',0,{}),('P2',30,dict(live=.6,static=(0,60))),('P2',60,dict(live=.8,static=(0,60))),('P4',16,dict(live=.8,eye=1.)),('P4',34,dict(live=1.,eye=1.)),('N6',4,{}),('N6',40,{}),('N7',30,dict(live=.8)),('N7',38,dict(live=1.)),('N8',20,dict(live=.5)),('N8',36,dict(live=.8)),('R1',5,{}),('R1',60,dict(live=1.,eye=1.)),('R2',30,dict(live=1.,eye=1.)),('R3',22,dict(live=1.,eye=.8)),('W',26,dict(live=.9)),('W',50,dict(live=1.,eye=1.))]
    sel=sys.argv[4].split(',') if len(sys.argv)>4 else None; I=[]; C={}
    for n,i,k in [q for q in T if os.path.exists(sys.argv[2]+f'/{q[0]}_{q[1]:03d}.npz')]:
        if sel and n not in sel: continue
        if n not in C: C[n]=Shot(n,W,R0+'plate/',sys.argv[2])
        t=time.time(); c=grade(C[n].draw(i,i/12,**k),C[n].q,i,W,W*9//16); I.append(Image.fromarray((c[...,::1]*255).astype(np.uint8))); print(n,i,round(time.time()-t,2))
    w,h=I[0].size; n=3; M=Image.new('RGB',(w*n,h*((len(I)+n-1)//n))); [M.paste(x,((i%n)*w,(i//n)*h)) for i,x in enumerate(I)]; M.save(sys.argv[3],quality=92)
