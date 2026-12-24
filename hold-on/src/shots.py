"""全場面の組み立て。python3 shots.py 見本.jpg 時刻... で確認、python3 shots.py render 区間名... で書き出し"""
from outdoor import *; import timeline as TL,time
KT=KF
def ez(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*x*(x*(6*x-15)+10)
def fade(t,a,b,c=None,d=None): k=float(ss(a,b,t)); return k*(1-float(ss(c,d,t))) if c is not None else k
def ev(k): return float(np.log2(max(k,1e-5))) # 明るさの倍率 → 露出
@njit(**FM)
def noise2(o,x0,y0,sx,sy,R): # 広がるもや用のなめらかな乱れ(足し合わせ 4 段)
    h,w=o.shape
    for y in prange(h):
        for x in range(w):
            u=x0+x*sx; v=y0+y*sy; s=0.; a=.5
            for k in range(4):
                i=int(np.floor(u)); j=int(np.floor(v)); p=u-i; q=v-j; p=p*p*(3-2*p); q=q*q*(3-2*q); i0=(i+37*k)&255; i1=(i0+1)&255; j0=(j+91*k)&255; j1=(j0+1)&255; s+=a*((R[j0,i0]*(1-p)+R[j0,i1]*p)*(1-q)+(R[j1,i0]*(1-p)+R[j1,i1]*p)*q); a*=.5; u*=2.03; v*=2.03
            o[y,x]=s/.9375
RN=np.random.default_rng(21).random((256,256)).astype(np.float32)
def mist(x0,y0,sx,sy,k=4): o=np.empty((H//k,W//k),np.float32); noise2(o,x0,y0,sx*k,sy*k,RN); return cv2.resize(o,(W,H),interpolation=cv2.INTER_LINEAR)
def dust(im,t,n,seed,col,box=(0,W,0,H),r=(1.2,5.),v=(6.,-9.),amp=1.,wt=None,life=9.,soft=.9): # ただよう小さなちり
    g=np.random.default_rng(seed); x=g.uniform(box[0],box[1],n); y=g.uniform(box[2],box[3],n); z=g.uniform(.35,1.6,n); p=g.uniform(0,1,n); f=(p+t/life)%1.; c=np.floor(p+t/life); X=box[0]+(x-box[0]+c*377.7+v[0]*t*z+38*z*np.sin(t*.5*z+6.28*p))%(box[1]-box[0]); Y=box[2]+(y-box[2]+c*211.3+v[1]*t*z+30*z*np.cos(t*.43+9*p))%(box[3]-box[2]); a=np.sin(np.pi*f)**1.5*g.lognormal(0,.7,n)*amp*(.6+.4*np.sin(t*2.*z+20*p)); a=np.maximum(a,0); R=r[0]+(r[1]-r[0])*g.random(n)**2.5*z
    if wt is not None: a=a*wt[np.clip(Y.astype(int)//8,0,wt.shape[0]-1),np.clip(X.astype(int)//8,0,wt.shape[1]-1)]
    discs(im,X.astype(np.float32),Y.astype(np.float32),R.astype(np.float32),np.tile(np.array(col,np.float32),(n,1)),np.minimum(a,3.).astype(np.float32),np.full(n,soft,np.float32),True)
# ---- 手 ----
class Hand:
    def __init__(s):
        A=[1.5,4.5,7.5,10.5,13.5,16.5,17.5,17.85,18.2,18.55,18.9,19.25,19.6,19.9,20.2,20.5,20.8,21.1,21.4,21.7,22.05,22.45,24.6,26.4,28.4]; s.A=Seq('hand_A',A,bg=s.bg); s.B=Seq('hand_B',[27.8,30.6,33.,36.,39.4,42.6],bg=s.bg); r=np.random.default_rng(4); n=26; s.d=(r.normal(3000,520,n),r.normal(560,330,n),r.uniform(70,210,n),r.uniform(.02,.16,n),r.uniform(0,6.28,n)); s.c={}
    def bg(s,M,f,t,warm=1.):
        c='B' if t>28.1 else 'A'; k=float(ss(5,14,t)); q=np.random.default_rng(1); o=np.empty((H//4,W//4,3),np.float32); o[:]=(.004,.006,.010); x,y,r,a,p=s.d; dx=(-260 if c=='B' else 0)+14*(t%99)*(.25); tw=1+.10*np.sin(t*.7+p); X=np.r_[(x+dx+20*np.sin(t*.13+p))/4,(420+dx)/4,(150+dx)/4]; Y=np.r_[(y+12*np.cos(t*.11+p))/4,105,225]; R=np.r_[r/4,130,95]; C=np.r_[np.array([[1,.46,.16]])*(a*tw*k*warm)[:,None],[[.008,.0145,.033],[.008,.0145,.033]]]
        discs(o,X.astype(np.float32),Y.astype(np.float32),R.astype(np.float32),C.astype(np.float32),np.ones(len(X),np.float32),np.full(len(X),.25,np.float32),True); o=cv2.GaussianBlur(o,(0,0),2.2); return cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC)
    def one(s,t,q): return q.frame(t,1.+.0008*np.sin(t*.5),.0006*np.sin(t*.9),.0008*np.sin(t*.7+1))
    def __call__(s,t):
        u=float(ss(27.85,28.4,t)); o=s.one(t,s.B) if u>=1 else s.one(t,s.A) if u<=0 else s.one(t,s.A)*(1-u)+s.one(t,s.B)*u
        dust(o,t,70,3,(1.,.62,.30),amp=.10*float(ss(4,14,t)),r=(1.5,7.))
        return finish(o,int(t*24),ev=.55+ev(fade(t,.4,4.5)),con=1.05,sat=1.02,vig=.35,gr=.018,bl=.05,hal=.03,thr=1.2)
# ---- 写真 ----
PH=[('m2',42.,45.),('m3',45.,46.5),('m4',46.5,48.),('m5',48.,48.75),('m6',48.75,49.5),('m7',49.5,50.25),('m8',50.25,57.2)]
class Photos:
    def __init__(s): s.p=None
    def edge(s,u,xx,yy): p=s.p; c=[x+(y-x)*u for x,y in zip(p.a,p.b)]; k=c[2]*p.w/W; x=c[0]*p.w+k*(xx-W/2); return ss(20,170,np.minimum(x,p.w-x)) # 台紙の端を闇にとかす
    def __call__(s,t):
        from photos import Photo
        for n,a,b in PH:
            if a<=t<b: break
        if s.p is None or s.p.n!=n: s.p=Photo(n)
        u=(t-a)/(b-a); g=np.random.default_rng(int(t*24)); u=u*u*(3-2*u) if n=='m2' else u; o=s.p.frame(u,shake=tuple(g.normal(0,.35,2))); fl=1+.018*np.sin(t*19)+.02*g.normal(); hit=1+.55*np.exp(-(t-a)*9.); k=fl*hit
        if n=='m2': k*=fade(t,41.95,42.4)
        if n!='m8': o=o*(1-.72*ss(.64,.96,np.arange(H,dtype=np.float32)/H))[:,None,None]
        if n=='m8': k*=1-float(ss(51.5,56.6,t)); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); cx=W*(.18+.62*u); o=o*((.55+.9*np.exp(-((xx-cx)/900)**2))*s.edge(u,xx,yy))[...,None]
        return finish(o.astype(np.float32),int(t*24),ev=1.75+ev(k),con=1.30,sat=1.0,vig=.46,gr=.028,bl=.05,hal=.02,thr=.9)
# ---- 粘土板 ----
class Tablet:
    def __init__(s):
        R=lambda n: np.load(f'{KT}names_{n}.npz'); s.I={}; q=R('on1'); c=q['cam']; s.wp,s.hp=q['rgb'].shape[1],q['rgb'].shape[0]; s.M=c[:16].reshape(4,4); s.fp=c[16]
        for n in ('on1','on2','off1','off2'): s.I[n]=np.asarray(R(n)['rgb'],np.float32)
        g=np.load(H_+'/tbG.npz'); G=g['G']; nx,ny,top,rh=float(g['nx']),float(g['ny']),float(g['top']),float(g['rh']); s.box=[]; n=int(g['n']); q_=.25; s.ms=(int(ny*q_),int(nx*q_)); pr=lambda x,y,z=.0: (lambda c:(c[0]/-c[2]*s.fp+s.wp/2,-c[1]/-c[2]*s.fp+s.hp/2))(s.M[:3,:3]@np.array([x,y,z])+s.M[:3,3]); 
        N=len(G); wx=lambda x: (x+.5)/nx*11.0-5.5; wy=lambda y: 4.2-(y+.5)/ny*8.4; C=[(0,0),(nx,0),(nx,ny),(0,ny)]; s.Hm=cv2.getPerspectiveTransform(np.array([(x*q_,y*q_) for x,y in C],np.float32),np.array([pr(wx(x),wy(y)) for x,y in C],np.float32))
        for j,(r,c,x,y,w,h) in enumerate(G): # 1字ずつの領分(となりとの真ん中まで。けい線はその段と一緒)
            L=[g for g in G if g[0]==r]; i=[k for k,g in enumerate(L) if g[1]==c][0]; a=0 if i==0 else (L[i-1][2]+L[i-1][4]+x)/2; b=nx if i==len(L)-1 else (x+w+L[i+1][2])/2; y0=0 if r==0 else top+rh*r-rh*.02-8; y1=ny if r==n-1 else top+rh*(r+1)-rh*.02-8; k=(N-1-j)/(N-3); t0=59.7+3.7*k**.86 if j>1 else (64.3 if j==0 else 63.8); s.box.append((int(a*q_),int(b*q_),int(y0*q_),int(y1*q_),t0))
    def __call__(s,t):
        k=1.+.085*float(ez(56.,67.,t)); w1=.5+.5*np.cos((t-57)*.33); A=s.I['on1']*w1+s.I['on2']*(1-w1); 
        if t>59.3: B=s.I['off1']*w1+s.I['off2']*(1-w1); m=s.mask(t); A=A*(1-m)+B*m
        q=s.wp/W/k; o=cv2.warpAffine(A,np.array([[q,0,s.wp/2-q*W/2],[0,q,s.hp/2-q*(H/2-40*(k-1)*10)]],np.float32),(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); np.maximum(o,0,out=o); dust(o,t,90,8,(1.,.72,.42),amp=.10,r=(1.2,6.),v=(9.,-5.))
        return finish(o,int(t*24),ev=.25+ev(fade(t,57.,58.6)),con=1.08,sat=1.05,vig=.40,gr=.014,bl=.05,hal=.02)
    def mask(s,t):
        m=np.zeros(s.ms,np.float32)
        for a,b,c,d,t0 in s.box: m[c:d,a:b]=ss(t0,t0+.55,t)
        m=cv2.GaussianBlur(m,(0,0),3.); return cv2.warpPerspective(m,s.Hm,(s.wp,s.hp),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[...,None]
class Dark:
    def __call__(s,t): o=np.zeros((H,W,3),np.float32); return finish(o,int(t*24),gr=.010,bl=0)
# ---- 肌の上の手(reach, held) ----
HX=.665
class Text:
    def __init__(s):
        s.L=[]
        for a,b,x,l in TL.TEXT:
            hand=a<42; end=a>230; k={}
            if hand:
                x=x.split('|')
                for i,q in enumerate(x): l=Line(q,size=100,y=.615+.066*(i-(len(x)-1)/2)); l.x0=int(W*(.665 if a<28 else HX))-l.p; s.L.append((a+.45*i,b,l))
                continue
            if end: k=dict(size=150 if a<240 else 96,font='cormorant-garamond-500-normal',y=.52 if a>240 else .84)
            s.L.append((a,b,Line(x,**k)))
        Y=[]; 
        for a,b,x,l in TL.TEXT:
            if not l: continue
            if Y and Y[-1][2]==l and a-Y[-1][1]<1.2: Y[-1][1]=b
            else: Y.append([a,b,l])
        s.Y=[(a+.5,b,Line(l.upper(),size=44,track=.20,y=.908)) for a,b,l in Y]
    def __call__(s,o,t):
        for a,b,l in s.L:
            if a<=t<=b: q=b-a<2.; l.draw(o,t,a,b,fi=.32 if q else .9,spread=.12 if q else .7,fo=.18 if q else .7,shade=.75 if 42<a<57 else .55)
        for a,b,l in s.Y:
            if a<=t<=b: l.draw(o,t,a,b,col=(.80,.76,.68),shade=.4,spread=.3)
        return o
SEG={'hand':(0,42,Hand),'photo':(42,57,Photos),'names':(57,66,Tablet)}
_T=None
def show(S,t):
    global _T
    if _T is None: _T=Text()
    return _T(S(t).copy(),t)
if __name__=='__main__':
    if sys.argv[1]=='render':
        for n in sys.argv[2:]:
            a,b,C=SEG[n]; S=C(); p=H_+f'/seg/{n}.mkv'; os.makedirs(H_+'/seg',exist_ok=True); w=writer(p); t0=time.time()
            for f in range(int(a*24),int(b*24)): w.stdin.write(put16(show(S,f/24)).tobytes()); (f-int(a*24))%48==0 and print(n,f,'%.0f秒'%(time.time()-t0),flush=True)
            w.stdin.close(); w.wait()
    else:
        R=[]; C={}
        for a in sys.argv[2:]:
            t=float(a); n=[k for k,v in SEG.items() if v[0]<=t<v[1]][0]; S=C.get(n) or SEG[n][2](); C[n]=S; t0=time.time(); o=show(S,t); print(n,t,'%.1f秒'%(time.time()-t0),flush=True); R.append(cv2.resize((np.clip(o,0,1)*255).astype(np.uint8)[...,::-1],(960,540),interpolation=cv2.INTER_AREA))
        if len(R)%2: R.append(np.zeros_like(R[0]))
        cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]),[1,90])
