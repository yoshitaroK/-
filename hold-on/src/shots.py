"""全場面の組み立て。python3 shots.py 見本.jpg 時刻... で確認、python3 shots.py render 区間名... で書き出し"""
from outdoor import *; import timeline as TL,time,queue,threading
KT=KF
from fx import *
# ---- 手 ----
class Hand:
    def __init__(s):
        A=[1.5,4.5,7.5,10.5,13.5,16.5,17.5,17.85,18.2,18.55,18.9,19.25,19.6,19.9,20.05,20.2,20.35,20.5,20.65,20.8,21.1,21.4,21.7,21.87,22.05,22.45,24.6,26.4,28.4]; s.A=Seq('hand_A',A,bg=lambda M,f,t: s.bg(M,f,t,'A'),roll=1); s.B=Seq('hand_B',[27.8,30.6,33.,36.,39.4,42.6],bg=lambda M,f,t: s.bg(M,f,t,'B')); r=np.random.default_rng(4); n=26; s.d=(r.normal(3000,520,n),r.normal(560,330,n),r.uniform(70,210,n),r.uniform(.02,.16,n),r.uniform(0,6.28,n)); s.c={}
    def bg(s,M,f,t,c,warm=1.): # c: A, B それぞれの背景(重なる間に、灯りが急に動かないように)
        k=float(ss(5,14,t)); q=np.random.default_rng(1); o=np.empty((H//4,W//4,3),np.float32); o[:]=(.004,.006,.010); x,y,r,a,p=s.d; dx=(-260 if c=='B' else 0)+14*(t%99)*(.25); tw=1+.10*np.sin(t*.7+p); X=np.r_[(x+dx+20*np.sin(t*.13+p))/4,(420+dx)/4,(150+dx)/4]; Y=np.r_[(y+12*np.cos(t*.11+p))/4,105,225]; R=np.r_[r/4,130,95]; a=a*np.where((c=='B')&(y>1000)&(y<1650)&(x>2300),0.,1.); C=np.r_[np.array([[1,.46,.16]])*(a*tw*k*warm)[:,None],[[.008,.0145,.033],[.008,.0145,.033]]]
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
            if end: k=dict(size=190 if a<240 else 96,font='cormorant-garamond-500-normal',y=.50 if a<240 else .52,cx=.315 if a<240 else .5)
            if 66<a<75 or 93<a<105: k=dict(y=.112 if a<75 else .135) # 湖とたき火では、人をよけて空へ
            if 105<a<117: k=dict(y=.884) # 灰の原では、足もとにかからないよう少し下へ
            s.L.append((a,b,Line(x,**k)))
        Y=[]; 
        for a,b,x,l in TL.TEXT:
            if not l: continue
            if Y and Y[-1][2]==l and a-Y[-1][1]<1.2: Y[-1][1]=b
            else: Y.append([a,b,l])
        s.Y=[(a+(.5 if b-a>2 else .14),b,Line(l.upper(),size=60,track=.18,y=.174 if 66<a<75 else .197 if 93<a<105 else .945 if 105<a<117 else .912)) for a,b,l in Y]
    def dim(s,o,t): # 写真の上の文字は、うしろをやわらかく暗くして読みやすく
        for a,b,l in s.L:
            q=.56 if 42<a<57 else .36 if 178<a<200 else 0 # 写真と、明るい空
            if q and a-.12<=t<=b+.1:
                k=q/.56*float(ss(a-.12,a+.25,t)*(1-ss(b-.22,b+.1,t))); x=(np.arange(W//8,dtype=np.float32)+.5)*8-W/2; y=(np.arange(H//8,dtype=np.float32)+.5)*8-H*.878; r=(x/(l.w*.55+330))[None]**2+(y/(H*.092))[:,None]**2; g=cv2.resize(1-.56*k*np.exp(-r**1.25),(W,H),interpolation=cv2.INTER_LINEAR); y0=int(H*.62); o[y0:]*=g[y0:,:,None]
    def __call__(s,o,t):
        s.dim(o,t)
        for a,b,l in s.L:
            if a<=t<=b: q=b-a<2.; l.draw(o,t,a,b,fi=.32 if q else .9,spread=.12 if q else .7,fo=.18 if q else .7,shade=.75 if 42<a<57 else .55)
        for a,b,l in s.Y:
            if a<=t<=b: l.draw(o,t,a,b,col=(.90,.86,.77),shade=.5,**(dict(fi=.25,fo=.18,spread=.1) if b-a<2 else dict(spread=.3)))
        return o
def _sc(mod,cls,*a): # 必要になったときに読みこむ
    return lambda: getattr(__import__(mod),cls)(*a)
class Fin: # plains.py の場面に仕上げをつける
    def __init__(s,n): import plains as P; s.n=n; s.S={'mud':P.Mud,'print':P.Print,'ash':P.Ash}[n](); s.g=P.GR[n]
    def __call__(s,t):
        k={'mud':1.,'print':fade(t,74.9,75.05,80.0,80.8),'ash':fade(t,105.,106.3,116.,117.)}[s.n]; o=s.S.frame(t)
        if s.n=='mud': y=np.arange(H,dtype=np.float32)/H; o=o*((1-.80*(1-ss(.05,.47,y)))[:,None,None]*(1-(1-ss(0.,.45,y))[:,None,None]*np.array([.26,.20,.0],np.float32))) # 暮れていく空
        if s.n!='print': dust(o,t,60,17,(1.,.80,.62),amp=.05,r=(1.2,5.))
        g=dict(s.g)
        if s.n=='print': q=float(ss(76.25,76.75,t)); m=lambda a,b: a+(b-a)*q; g.update(ev=m(.50,-.18),con=m(1.45,1.62),sat=m(1.30,1.22),tint=tuple(m(a,b) for a,b in zip((1.14,.99,.84),(1.05,1.,.93)))) # ぬれた泥は夕方の色、かわいた砂は締まった昼の色
        return finish(o,int(t*24),bl=.06,hal=.03,**{**g,'ev':g['ev']+ev(k)})
SC=[ # 場面: 名前, 始まり, 終わり(重なった所は溶けて変わる), 作り方
 ('hand',0,42,Hand),('photo',42,57,Photos),('names',57,66.3,Tablet),('mud',65.7,75,lambda:Fin('mud')),('print',75,80.9,lambda:Fin('print')),('rest',80.9,93,_sc('scenes','Rest')),('fire',93,105,_sc('scenes','Fire_')),('ash',105,117,lambda:Fin('ash')),('dark',117,122.9,Dark),
 ('canopy',122.9,132,_sc('forest','Canopy')),('climb',132,141.3,_sc('forest','Climb')),('fur',140.8,153.3,_sc('forest','Fur')),('stand',152.8,162.2,_sc('scenes','Stand')),('embr',161.9,180.7,_sc('scenes','Embrace')),
 ('line1',179.9,186,_sc('scenes','Line_','line1')),('line2',186,192,_sc('scenes','Line_','line2')),('line3',192,198,_sc('scenes','Line_','line3')),('line4',198,204,_sc('scenes','Line_','line4')),('line5',204,213.2,_sc('scenes','Line_','line5')),
 ('earth',212.8,222.8,_sc('earth','Earth')),('home',221.6,239.6,_sc('scenes','Home')),('end',239.6,252.01,_sc('scenes','End'))]
CUT=[0,8,17,24,33,42,50.25,57,65.5,75,81,87,93,99,105,111,117,123,128,132,141,147,153,162,168,174,180,186,192,198,204,209,213,222,230,239.5,252]
SEG=[(a,b) for a,b in zip(CUT[:-1],CUT[1:])]; _S={}; _T=None
def scene(n):
    if n not in _S: _S[n]=[c for m,a,b,c in SC if m==n][0]()
    return _S[n]
def show(t):
    global _T
    if _T is None: _T=Text()
    A=[(n,a,b) for n,a,b,_ in SC if a<=t<b]
    for n in list(_S):
        if n not in [x[0] for x in A]: del _S[n] # 使い終わった場面を捨てる
    o=scene(A[0][0])(t)
    if len(A)>1: o=o.copy(); u=float(ss(A[1][1],A[0][2],t)); o=o*(1-u)+scene(A[1][0])(t)*np.float32(u)
    return _T(o.copy(),t)
if __name__=='__main__':
    if sys.argv[1]=='render': # 区間ごとに書き出す。できた区間は飛ばす: render [始めの区間 終わりの区間]
        os.makedirs(H_+'/seg',exist_ok=True); R=SEG[int(sys.argv[2]):int(sys.argv[3])+1] if len(sys.argv)>3 else SEG
        for a,b in R:
            p=H_+f'/seg/{a*24:05.0f}.mkv'
            if os.path.exists(p): continue
            w=writer(p+'.tmp.mkv'); t0=time.time(); F=range(round(a*24),round(b*24)); Q=queue.Queue(2); er=[]
            def feed(): # 圧縮へ渡すのは別の流れで(待ち時間に次のコマを作る)
                try:
                    while (x:=Q.get()) is not None: w.stdin.write(put10(x))
                except Exception as e: er.append(e)
                while er and Q.get() is not None: pass
            th=threading.Thread(target=feed); th.start()
            for f in F: Q.put(show(f/24)); (f-F[0])%48==47 and print(f'{a:g}-{b:g}',f,'%.2f秒/枚'%((time.time()-t0)/(f-F[0]+1)),flush=True); assert not er,er
            Q.put(None); th.join(); w.stdin.close(); assert w.wait()==0 and not er,er; os.rename(p+'.tmp.mkv',p); print(f'{a:g}-{b:g} できた',flush=True)
    else:
        import keys
        if os.environ.get('KF'): keys.KF=os.environ['KF']; KT=keys.KF
        R=[]; full=os.environ.get('FULL')
        for a in sys.argv[2:]:
            t=float(a); t0=time.time(); o=show(t); print(t,'%.1f秒'%(time.time()-t0),flush=True); q=(np.clip(o,0,1)*255).astype(np.uint8)[...,::-1]; full and cv2.imwrite(f'{full}{t:g}.png',q); R.append(cv2.resize(q,(960,540),interpolation=cv2.INTER_AREA))
        if len(R)%2: R.append(np.zeros_like(R[0]))
        cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]),[1,90])
