import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from people import *; from noise import fold,noise as nz3; from walk import walker,gait
def lock(p,d,L,r,bend,ns=6,nu=6): # 髪の束: 先が細い、曲がった房
    d=d/np.linalg.norm(d); u=np.linspace(0,1,nu)[:,None]; P=p+d*L*u+bend*L*u**2; T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); X=np.cross(T,[.13,.2,.97]); X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9; Y=np.cross(T,X); a=np.linspace(0,2*np.pi,ns,endpoint=False); R=r*(1-u**1.6)*(1+.5*u)+.0004
    V=P[:,None]+R[:,None]*(np.cos(a)[None,:,None]*X[:,None]*1.35+np.sin(a)[None,:,None]*Y[:,None]*.7); q=np.arange(nu*ns).reshape(nu,ns); return V.reshape(-1,3),np.stack([q[:-1],np.roll(q,-1,1)[:-1],np.roll(q,-1,1)[1:],q[1:]],-1).reshape(-1,4)
def cyl(c,ax,r,h,n=24): # 角の丸い円柱
    ax=np.array(ax,float); X=np.cross(ax,[0,.3,1.]); X/=np.linalg.norm(X); Y=np.cross(ax,X); a=np.linspace(0,2*np.pi,n,endpoint=False); pr=[(0,-.5),(.8,-.5),(1,-.35),(1,.35),(.8,.5),(0,.5)]; V=np.concatenate([c+ax*h*z+r*q*(np.cos(a)[:,None]*X+np.sin(a)[:,None]*Y) for q,z in pr]); q=np.arange(len(pr)*n).reshape(-1,n); return V,np.stack([q[:-1],np.roll(q,-1,1)[:-1],np.roll(q,-1,1)[1:],q[1:]],-1).reshape(-1,4)
class Evan:
    def __init__(s,h=1.76,phones=True,hoodie=(.95,.60,.06),pants=(.055,.07,.13),shoe=(.75,.13,.09),skin=(.62,.36,.25),hair=(.045,.032,.05),seed=3):
        s.b=b=bodyn('male',1); V=b.V; W=b.W; s.q=h/1.70; Z=V[:,2]; w=lambda *n: wsum(W,*n); hd,nk,ha,ft=w('head'),w('neck'),w('hand'),w('foot'); tor=w('pelvis','spine','chest','clav'); ar=w('arm'); fo=w('fore'); leg=w('thigh','shin'); r=np.random.default_rng(seed)
        ax=np.abs(V[:,0]); e0,e1=b.J['foreL']; Q=np.c_[ax,V[:,1],Z]; u=((Q-e0)@(e1-e0))/((e1-e0)@(e1-e0)); arm=(ar+fo+ha)>.5
        hemz=.885; top=(Z<1.405+.35*(V[:,1]))|(arm); cloth=((tor+ar+fo+ha)>.5)&(np.where(arm,u<.93,Z>hemz))&top&(hd<.5); pant=(~cloth)&((leg+w('pelvis','spine'))>.5)&(ft<.5); shoe_=(ft>=.5); s.cloth,s.pant,s.shoe=cloth,pant,shoe_
        t=np.zeros(len(V)); t[cloth]=.020; tz=.022*np.exp(-((Z-.955)/.045)**2)-.014*sm(.915,.90,Z)*0-.016*(1-sm(.900,.918,Z)); t+=np.where(cloth&~arm,tz+.010*sm(1.0,1.25,Z)*0,0); t+=np.where(cloth&arm,.016*np.exp(-((u-.72)/.13)**2)-.013*sm(.80,.86,u)+.004,0); zs=Z; t[pant]=(.011+.014*np.exp(-((zs-.13)/.05)**2)+.006*np.exp(-((zs-.46)/.05)**2))[pant]; t[shoe_]=.012
        s.t=t; s.fo_=fold(V*np.array([13,13,8.])+5)*np.where(cloth,.0085,np.where(pant,.007,0)); m=(cloth|pant).astype(float); 
        for _ in range(3): m=.5*m+.5*(b.D@m)
        s.m=m; s.sm=shoe_.astype(float)*sm(.13,.09,Z)*1.
        # 靴: 指をならし、底をつける(元の形の上で作っておく)
        U=V.copy(); 
        for _ in range(60): U=U+(b.D@U-U)*(.7*s.sm)[:,None]
        s.V0=U; C=np.tile(np.array(skin),(len(V),1)); C[cloth]=hoodie; rib=cloth&(((~arm)&(Z<.915))|(arm&(u>.83))); C[rib]=np.array(hoodie)*.72; C[pant]=pants; C[shoe_]=shoe; C[shoe_&(U[:,2]<.030)]=(.85,.82,.78); C[shoe_&(Z>.085)]=(.80,.78,.74)
        J=b.J['head']; L=V-J[0]; hl=np.linalg.norm(J[1]-J[0]); up=L[:,2]/hl; bk=L[:,1]/hl; ed=up-np.interp(bk,[-.66,-.52,-.44,-.35,-.28,-.22,0.,.07,.14,.35],[.80,.76,.60,.50,.25,.43,.36,.06,-.04,-.10]); cap=hd*sm(-.03,.08,ed); C=np.where((cap>.4)[:,None],np.array(hair),C); s.cap=cap; s.t=s.t+cap*.012; s.C=C
        N=normals(V,b.F); c=np.where((ed>.03)&(hd>.9))[0]; P=[c[r.integers(len(c))]]; d=np.full(len(c),9.)
        for _ in range(150): d=np.minimum(d,np.linalg.norm(V[c]-V[P[-1]],axis=1)); P.append(c[np.argmax(d)])
        M=[]; n=0; s.H=[]; hv,hf=[],[]
        for p in P:
            f_=sm(.10,-.30,bk[p]); tp=sm(.55,.85,up[p]); nrm=N[p]; sx=np.sign(V[p,0]+.012); fl=np.array([.35*sx*(1-f_)+.55*f_,-.75*f_+.55*(1-f_),-.55*(1-tp)+.25*tp]); g=nrm*(.55+.35*tp)+fl*.8+r.normal(0,.17,3); v,f=lock(V[p]+nrm*.004,g,r.uniform(.055,.088)*(1+.25*f_*tp),r.uniform(.013,.019),np.array([0,-.10*f_,-.55+.25*tp])+r.normal(0,.10,3)); hv.append(v); hf.append(f+n); n+=len(v)
        s.hair=(np.concatenate(hv),np.concatenate(hf),np.array(hair)*1.); s.ph=[]
        if phones:
            a=np.linspace(np.radians(-4),np.radians(184),30); pt=np.c_[.112*np.cos(a),np.full(30,.004),1.598+.150*np.sin(a)]; v,f=tube(pt,np.full(30,.0135),10); s.ph.append((v,f,(.80,.78,.75)))
            for sg in (1,-1): v,f=cyl(np.array([sg*.108,.004,1.588]),(1,0,0),.053,.044); s.ph.append((v,f,(.80,.78,.75))); v,f=cyl(np.array([sg*.133,.004,1.588]),(1,0,0),.034,.010); s.ph.append((v,f,(.75,.13,.09)))
        a=np.linspace(-2.45,2.45,44); hp=np.stack([.090*np.sin(a),.022+.088*np.cos(a),1.405-.012*np.cos(a)+.030*sm(1.2,2.4,np.abs(a))*-1],1); v,f=tube(hp,.020+.034*((1+np.cos(a))/2)**1.3,18,1.15); s.hood=(v,f,np.array(hoodie)*.93)
    def __call__(s,A={},root=None,ik={},turn=0.,aimh={},P={}): # -> V,F,C
        b=s.b; q=s.q; V0=b.V; b.V=s.V0; A0=dict(armL=(4,12,0),armR=(4,-12,0),foreL=(-14,0,0),foreR=(-14,0,0)); A0.update(A); root=np.array(root if root is not None else (0,0,b.J['pelvis'][0][2]*q+.012*q),float); V=b.pose(A0,P,root,ik,turn,q,aimh=aimh); b.V=V0
        U=V
        for _ in range(12): U=U+(b.D@U-U)*(.6*s.m)[:,None]
        N=normals(U,b.F); U=U+N*((s.t+s.fo_)*q)[:,None]; M=[(U,b.F,s.C)]
        def at(bn,m): v,f,c=m; return ((v-b.J[bn][0])*q@b.R[bn].T+b.O[bn],f,np.tile(np.array(c,float),(len(v),1)))
        M.append(at('head',s.hair)); M+=[at('head',m) for m in s.ph]; M.append(at('chest',s.hood)); s.O=b.O; s.R=b.R; return cat(M)
    def walk(s,phase,VT=1.35,turn=90.,x=0.,y=0.,lean=5.,arm=20.,A={}): # turn=90 で +X へ
        q=s.q; c_,s_=np.cos(np.radians(turn-90)),np.sin(np.radians(turn-90)); fw=np.array([c_,s_,0]); lf=np.array([-s_,c_,0]); b=s.b; bob=np.cos(4*np.pi*(phase-.31)); root=np.array([x,y,b.J['pelvis'][0][2]*q-.020+.016*bob]); cs=np.cos(2*np.pi*phase); sw=np.sin(2*np.pi*(phase-.02)); ik={}
        A0=dict(pelvis=(0,2.5*sw,5*cs),spine=(lean,0,-4*cs),chest=(lean*.6,0,-5*cs),neck=(-lean*.3,0,2*cs),head=(4,0,0))
        for sd,off in (('L',0.),('R',.5)): u,h,r=gait(phase+off,VT,q); w=b.J['foot'+sd][0][0]*.55*q; ik['thigh'+sd]=(np.array([x,y,0])+fw*(u+.03)+lf*w+np.array([0,0,h+.012]),fw+np.array([0,0,.2])); A0['foot'+sd]=(-r,0,0)
        for sd,off,sg in (('L',.5,1),('R',0.,-1)): v=np.cos(2*np.pi*(phase+off)); A0['arm'+sd]=(-arm*v+4,sg*12,0); A0['fore'+sd]=(-24-14*max(0,v),0,sg*10)
        A0.update(A); return s(A0,root,ik,turn)
def cat(M): n=0; V,F,C=[],[],[]; [(V.append(v),F.append(f+k),C.append(c)) for (v,f,c),k in zip(M,np.cumsum([0]+[len(m[0]) for m in M[:-1]]))]; return np.concatenate(V).astype(np.float32),np.concatenate(F),np.concatenate(C)[:,:3].astype(np.float32)
MAN=dict(kind='male',h=1.90,dress='coat',col=(.10,.085,.10),col2=(.05,.045,.055),skin=(.50,.32,.25),hair='hat',hc=(.03,.025,.03),seed=11,clasp=False)
def man(**k): f=Fig(**MAN); v,fc,c=f.build(0,0,0,**k); return v.astype(np.float32),fc,mc(c,f)
def mc(c,f): return c[:,:3].astype(np.float32)
def manwalk(phase,VT=1.5,turn=90.,x=0.,y=0.,**k): f,(v,fc,c),root=walker(dict(MAN),phase,VT,turn,x,y,**k); return v.astype(np.float32),fc,c[:,:3].astype(np.float32)
