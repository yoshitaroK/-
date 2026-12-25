"""洞窟(rest)・立ち上がる(stand)・肌の上の手(reach, held)・手をつなぐ列(line1〜5)・最後の手(home)・終わり(end)"""
from outdoor import *; from fx import *; from plates import Plates; from plains import zoom,vn,R256; from forest import fogm; from lake import Lake; from skin_tone import deepskin
class Rest: # 81〜93秒。S2: 手が離れていくところ(90.6秒から)。soft をかけると、指のまわりに細い影のすじが出た
    def __init__(s): s.S,s.S2=(Seq('rest',T,back=300.,soft=q,lim=l,dof=(102.5,(.20,-.02,.10))) for T,q,l in (([80.8,84.2,90.6],7,0),([80.8,84.2,90.6,92.,93.4],0,2.))); yy,xx=np.mgrid[0:H//8,0:W//8].astype(np.float32); x,y=xx/(W/8),yy/(H/8); d=((x+.05)*.52-(y+.12)*.60); l=(x+.05)*.75+(y+.12)*.66; s.m=(np.exp(-(d/(.13+.24*l))**2)*np.exp(-l*.9)*ss(-.05,.25,l)).astype(np.float32)
    def __call__(s,t):
        v=np.clip(np.linspace(91.4,max(t,91.4),65),91.4,None); q=float(np.trapezoid(1-.85*ss(91.4,92.3,v),v)) # 手は、離れがたいように、だんだんゆっくりになる(92秒の静止画より先は、布のうらがくずれて見えた)
        S=s.S if t<90.6 else s.S2; t>=90.6 and s.S.c.clear(); o=S.frame(t if t<91.4 else 91.4+q); n=np.empty((H//8,W//8),np.float32); noise2(n,t*.045,t*.02,.011,.013,RN); m=s.m*(.25+1.25*np.clip(n*1.7-.35,0,1)); addw(o,cv2.resize(m.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC),np.array([1.,.77,.50],np.float32)*.050); dust(o,t,300,11,(1.,.80,.54),amp=.30,r=(1.3,6.5),v=(5.,3.),wt=s.m*2.2,life=11.)
        return finish(o,int(t*24),ev=.42+ev(fade(t,80.9,82.6,92.2,93.)),con=1.22,sat=1.04,vig=.46,gr=.014,bl=.06,hal=.03,thr=1.)
class Fire_: # 93〜105秒
    def __init__(s): import fire; s.g=fire.grade; s.F=fire.Fire(KF_())
    def __call__(s,t): o=s.F.frame(t); return s.g(o*np.float32(fade(t,93.,94.2,104.3,105.)),t,int(t*24))
def KF_(): import keys; return keys.KF
class Savanna(Out): # 空 → 奥の草と木の層 →(人)
    def __init__(s,*a,**k): super().__init__(*a,**k); s.pl=Plates(KF_(),(360.,(.95,.56,.29)),{0:6.,1:1.6})
    def back(s,M,f,t):
        o=super().back(M,f,t)
        for k in range(8,2,-1): s.pl.draw(o,k,M,f,t)
        return o
class Stand: # 153〜162秒: 草原で立ち上がる
    T=[152.8,154.4,155.2,155.8,156.4,156.7,157.,157.7,158.5,159.4,160.3,161.2,162.2]
    def __init__(s): s.S=Savanna('stand',s.T,'qwantani_sunset',roll=1,gain=.40,skytint=(1.12,.95,.78),sun=(-3.,7.2),glow=.55,fog=(360.,6.,0.,.95,(.92,.55,.28),(.03,.03,.035)),rays=.08); r=np.random.default_rng(9); n=1500; s.p=(r.uniform(157.2,161.6,n),r.normal(.02,.20,n),r.uniform(.25,1.32,n),r.normal(0,.10,n),r.uniform(0,6.28,(n,3)),r.uniform(.5,1.5,n),r.uniform(1.6,3.6,n))
    def __call__(s,t):
        o=s.S.frame(t); M,f=s.S.cam; [s.S.pl.draw(o,k,M,f,t,float(ss(154.6,158.2,t))) for k in (2,1,0)]; a,x,z,y,p,b,l=s.p; d=t-a; m=(d>0)&(d<l); # 抜けた毛が、金色の光の粒になって風に流れる
        if m.any():
            d=d[m]; X=x[m]+.30*d**1.4+.05*np.sin(d*2.2+p[m,0]); Z=z[m]+.10*d+.05*np.sin(d*1.7+p[m,1]); Y=y[m]+.06*np.sin(d*1.4+p[m,2]); q=M[:3,:3]@np.stack([X,Y,Z])+M[:3,3:4]; D=-q[2]; u=d/l[m]; A=(np.sin(np.pi*u)**.8*b[m]*(.5+.5*np.sin(d*9+p[m,1]*3))).astype(np.float32); discs(o,(q[0]/D*f+W/2).astype(np.float32),(-q[1]/D*f+H/2).astype(np.float32),(f*.0011/D*b[m]+.8).astype(np.float32),np.tile(np.array([[3.2,1.75,.62]],np.float32),(len(d),1)),np.maximum(A,0)*.55,np.full(len(d),.6,np.float32),True)
        return finish(o,int(t*24),ev=-.08,con=1.40,sat=1.25,vig=.38,bl=.08,hal=.04,thr=1.2)
class Embrace: # 162〜180秒
    def __init__(s): s.S=Seq('embr_A',[161.9,162.6,162.95,163.3,163.9,164.45,164.85,165.2,165.7,166.25,166.65,167.05,167.45,167.95,168.4,168.85,169.4,170.1,170.8,171.5,172.2,172.85,173.5,173.65,173.8,173.95,174.1,174.25,174.4,174.7,175.05,175.6,176.5,178.5,181.],back=60.,rl=.7,lim=3.,roll=1)
    def __call__(s,t): w=float(ss(172.8,177.5,t)); o=s.S.frame(t,1.+.001*np.sin(t*.5),.0006*np.sin(t*.8),.0007*np.sin(t*.65+1)); deepskin(o,.40,.355,.33,.42,1.15,1.); dust(o,t,60,14,(1.,.70,.40),amp=.05+.06*w,r=(1.5,8.)); yy,xx=np.mgrid[0:H//8,0:W//8].astype(np.float32); d=(((xx/(W/8)-.52-.10*w)/.42)**2+((yy/(H/8)-.47+.05*w)/.58)**2)**1.2; o*=cv2.resize((.12+.88*np.exp(-d)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; return finish(o,int(t*24),ev=.44+.28*w,con=1.15,sat=1.02,vig=.36,gr=.016,tint=(1.,.985+.0*w,.96+.02*w),bl=.05+.03*w,hal=.03,thr=1.2)
LN={ # 列の仕上げ: 時刻, 空, 引数, 仕上げ
 'line1':([179.9,180.7,181.5,182.4,183.4,184.6,186.1],'rocky_ridge',dict(gain=.36,skytint=(1.22,.86,.58),sun=(0,5.2),glow=1.15,fog=(120.,6.,0.,.70,(1.0,.55,.26),(.02,.022,.03)),rays=.55,far=5.5),dict(ev=-.25,con=1.42,sat=1.42,vig=.38)),
 'line2':([185.9,186.6,187.35,188.1,188.85,189.6,190.35,191.1,192.1],'industrial_sunset_02',dict(gain=.30,skytint=(1.20,.90,.73),sun=(0,4.),glow=.7,fog=(500.,7.,0.,.70,(1.0,.50,.24),(.02,.022,.03)),rays=.16,far=7.),dict(ev=.05,con=1.48,sat=1.35,vig=.38)),
 'line3':([191.9,194.,196.1,198.1],'belfast_sunset',dict(gain=.24,skytint=(1.18,.91,.80),sun=(-7.,4.),glow=.6,fog=(700.,6.,0.,.45,(.9,.55,.36)),rays=.10),dict(ev=.05,con=1.46,sat=1.40,vig=.34)),
 'line4':([197.9,199.45,201.,202.55,204.1],'kloppenheim_06',dict(gain=.42,skytint=(1.33,.89,.59),glow=3.,skyrot=-50.,sun=(50.,6.),fog=(360.,13.,4.,.91,(1.30,.61,.23),(.155,.10,.064),(.22,1.45,8.,2.4,70.)),rays=.9),dict(ev=.28,con=1.60,sat=1.40,vig=.34)),
 'line5':([203.9,204.8,205.7,206.6,207.5,208.5,209.7,211.2,213.2],'kloppenheim_06',dict(gain=.40,skytint=(1.33,.89,.59),glow=3.,fog=(230.,9.5,2.,.95,(1.28,.60,.22),(.02,.022,.03),(.27,1.85,9.,3.5,85.)),rays=1.2,sun=(0,5.2)),dict(ev=.12,con=1.54,sat=1.37,vig=.34))}
class Line_:
    def __init__(s,n): T,sk,a,s.g=LN[n]; s.n=n; s.S=Lake(n,T,sk,**a) if n=='line3' else Out(n,T,sk,hair=6,mir=n in ('line4','line5'),nk=5.5*(n in ('line1','line2')),**a) # mir: 人が動いて出てくる砂を、まわりの砂の模様で埋める
    def __call__(s,t):
        o=s.S.frame(min(t,s.S.t[-1])); 
        if s.n in ('line1','line2'): dust(o,t,140,31 if s.n=='line1' else 32,(1.,.70,.36),amp=.35,r=(1.2,9.),v=(16.,-6.))
        return finish(o,int(t*24),bl=.07,hal=.04,thr=1.2,**s.g)
class Home: # 222〜239秒: いまの、新しい手
    def __init__(s): s.S=Seq('hand_H',[221.6,225.,228.4,228.85,229.05,229.25,229.42,229.6,229.95,230.35,230.9,232.,234.,236.,238.2],bg=s.bg,lim=3.,roll=1,bk=(233.99,236.)); r=np.random.default_rng(6); n=30; s.d=(r.normal(1650,950,n),r.normal(560,400,n),r.uniform(80,250,n),r.uniform(.02,.17,n),r.uniform(0,6.28,n))
    def bg(s,M,f,t): # 朝の窓。やわらかい金色
        yy,xx=np.mgrid[0:H//4,0:W//4].astype(np.float32); x,y=xx/(W/4),yy/(H/4); k=float(ss(221,232,t)); l=np.exp(-(((x-.10)/.52)**2+((y-.02)/.62)**2)); g=np.exp(-(((x-.62)/.60)**2+((y-.30)/.80)**2)); o=(np.array([.016,.0085,.0055])+l[...,None]*np.array([1.,.455,.150])*(.17+.10*k)+g[...,None]*np.array([1.,.42,.13])*.050).astype(np.float32); X,Y,R,A,p=s.d; tw=1+.12*np.sin(t*.6+p); discs(o,((X-30*(t-222)*.5+18*np.sin(t*.13+p))/4).astype(np.float32),((Y+10*np.cos(t*.11+p))/4).astype(np.float32),(R/4).astype(np.float32),(np.array([[1.,.50,.17]])*(A*tw*(.55+.45*k)*1.15)[:,None]).astype(np.float32),np.ones(len(X),np.float32),np.full(len(X),.3,np.float32),True); return cv2.resize(cv2.GaussianBlur(o,(0,0),3.),(W,H),interpolation=cv2.INTER_CUBIC)
    def __call__(s,t):
        o=s.S.frame(t,1.+.0008*np.sin(t*.5),.0006*np.sin(t*.9),.0008*np.sin(t*.7+1)); w=1-float(ss(221.6,225.6,t)); dust(o,t,110,15,(1.,.80,.50),amp=.22,r=(1.5,9.),v=(5.,-7.))
        if w>0: d=np.hypot(np.arange(W,dtype=np.float32)[None]-W*.62,np.arange(H,dtype=np.float32)[:,None]-H*.29); o+=((w**1.7*(2.6*np.exp(-(d/1500)**1.2)+.30))[...,None]*np.array([1.,.46,.115],np.float32)).astype(np.float32) # 地球の朝の光が、まだ残っている
        return finish(o,int(t*24),ev=.32+ev(1-float(ss(236.6,239.6,t))),con=1.30,sat=1.12+.08*w,vig=.34,gr=.014,bl=.09,hal=.03,thr=1.2)
class End: # 終わりの闇。三つの心音
    def __init__(s): yy,xx=np.mgrid[0:H,0:W].astype(np.float32); s.g=np.exp(-(((xx-W/2)/(W*.36))**2+((yy-H*.50)/(H*.46))**2))[...,None]*np.array([.046,.013,.007],np.float32)
    def __call__(s,t): k=sum(np.exp(-((t-a)/.07)**2 if t<a else -((t-a)/.24))*g for b in (246.,247.,248.) for a,g in ((b,1.),(b+.27,.6))); return finish((s.g*np.float32(k)).astype(np.float32),int(t*24),ev=0.,con=1.,sat=1.,vig=0.,gr=.008,bl=0)
