"""手をつないだ人びと: 体(body.py)に、髪と衣服(体に沿う布の面・裾の広がり・ひだ)を着せる。単位 m、+Z 上、-Y 前"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from body import *; from hand import adj,normals; import scipy.sparse as sp; from functools import lru_cache
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
RELAX=dict(index=(12,-9,18,9),middle=(14,-3,20,10),ring=(17,5,22,11),pinky=(20,13,24,11),thumb=(0,0,0,8,12)) # 力をぬいて下げた手
CLASP=dict(index=(50,4,74,38),middle=(54,1,78,40),ring=(58,-1,80,40),pinky=(60,-4,78,38),thumb=(24,44,20,28,30))
def fingers(b,k,P): # 体の手の形を、手の骨組み(hand.py)で曲げる(左右とも)
    from hand import Hand; from scipy.spatial import cKDTree; d=np.load(HB+f'arm_{k}.npz'); H=Hand(k); t=cKDTree(H.V); V=b.V.copy(); R,W=d['R'],d['W']
    for sg,h in ((1,'handL'),(-1,'handR')):
        ix=np.where(b.W[:,BN.index(h)]>.02)[0]; U=(b.V[ix]*[sg,1,1]*100-W)@R.T; dd,j=t.query(U); s=Hand.__new__(Hand); s.__dict__.update(H.__dict__); s.V=U; s.w=H.w[j]; s.dj={f:[H.dj[f][a][j] for a in range(3)] for f in H.dj}; Q=s.pose(P); V[ix]=((Q@R+W)/100)*[sg,1,1]
    return V
@lru_cache(maxsize=8)
def body(k,lv=1,clasp=False):
    b=Body(k,lv); A=adj(len(b.V),b.F); b.D=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    if clasp: u=float(clasp); b.V=fingers(b,k,{n:tuple(np.array(RELAX[n],float)*(1-u)+np.array(CLASP[n],float)*u) for n in CLASP} if u<1 else CLASP)
    return b
I={b:i for i,b in enumerate(BN)}
@lru_cache(maxsize=8)
def bodyn(k,lv=1,clasp=False): # 首とあごの重みを付け直した体。頭を大きく動かしても、あごが胸に引っぱられない
    import copy; b=copy.copy(body(k,lv,clasp)); W=b.W.astype(np.float64).copy(); V=b.V; zn,zh=b.J['neck'][0][2],b.J['head'][0][2]; hz,dn=(-.005,.012); i=[I[n] for n in ('head','neck','chest','clavL','clavR')]; m=(W[:,i].sum(1)>.98)&(V[:,2]>zn-.06)&(np.abs(V[:,0])<.16)
    h=sm(-.018,.018,V[:,2]-zh-(.375*(V[:,1]+.03)+hz)); n=(1-h)*sm(-.04,.035,V[:,2]-(zn+dn+.30*V[:,1]))*(1-sm(.070,.115,np.abs(V[:,0])))
    for _ in range(6): h=np.where(m,.5*h+.5*(b.D@h),h); n=np.where(m,.5*n+.5*(b.D@n),n)
    c=W[:,I['clavL']]+W[:,I['clavR']]; c=c/np.maximum(c+W[:,I['chest']],1e-6); L=V[:,0]>0; q=1-h-n; # 胸の前はなだらかにならす
    f=(V[:,1]<-.025)&(V[:,2]>zn-.47)&(V[:,2]<zn-.035)&(np.abs(V[:,0])<.185); ix=np.where(f)[0]; from scipy.sparse.linalg import splu; D=b.D.tocsr(); A=sp.eye(len(ix)).tocsc()-D[ix][:,ix].tocsc(); B=D[ix][:,np.where(~f)[0]]@V[~f]; U=V.copy(); U[ix]=splu(A).solve(np.asarray(B)); U[ix,1]-=.046*np.exp(-((V[ix,2]-(zn-.205))/.135)**2)*np.clip(1-(V[ix,0]/.19)**2,0,1); w=f.astype(float)
    for _ in range(12): w=.5*w+.5*(b.D@w)
    b.V=V+(U-V)*np.clip(w*1.15,0,1)[:,None]*f[:,None]; N=np.zeros_like(W); N[:,I['head']]=h; N[:,I['neck']]=n; N[:,I['chest']]=q*(1-c); N[:,I['clavL']]=q*c*L; N[:,I['clavR']]=q*c*~L; W[m]=N[m]; b.W=W.astype(b.W.dtype); return b
def wsum(W,*n): return W[:,[I[x] for q in n for x in ([q] if q in I else [q+'L',q+'R'])]].sum(1)
def tube(P,R,nu=20,sq=1.): # 中心線 P と太さ R の筒(両端をとじる)
    P=np.array(P,float); R=np.array(R,float); n=len(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; ref=np.array([0,1.,.1]); X=np.cross(T,ref); X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9; Y=np.cross(T,X); a=np.linspace(0,2*np.pi,nu,endpoint=False); V=P[:,None]+R[:,None,None]*(np.cos(a)[None,:,None]*X[:,None]+np.sin(a)[None,:,None]*Y[:,None]*sq); V=V.reshape(-1,3); q=np.arange(n*nu).reshape(n,nu); F=np.stack([q[:-1],np.roll(q,-1,1)[:-1],np.roll(q,-1,1)[1:],q[1:]],-1).reshape(-1,4); return V,F
def ball(c,r,n=14): u=np.linspace(0,np.pi,n); a=np.linspace(0,2*np.pi,2*n,endpoint=False); U,A=np.meshgrid(u,a,indexing='ij'); r=np.array(r)*np.ones(3); V=np.stack([np.sin(U)*np.cos(A)*r[0],np.sin(U)*np.sin(A)*r[1],np.cos(U)*r[2]],-1).reshape(-1,3)+c; q=np.arange(n*2*n).reshape(n,2*n); return V,np.stack([q[:-1],q[1:],np.roll(q,-1,1)[1:],np.roll(q,-1,1)[:-1]],-1).reshape(-1,4)
def drape(P,z0,z1,ease=.02,flare=.12,fold=.02,nf=11,seed=0,wind=(0,0),t=0.,hem=.0,nz_=70,nu=140,z_c=None,tight=False,top=.14,sink=.010): # 体の断面を包む布。上から下へ、急にはすぼまらない
    r=np.random.default_rng(seed); th=np.linspace(0,2*np.pi,nu,endpoint=False); D=np.stack([np.cos(th),np.sin(th)],1); Z=np.linspace(z0,z1,nz_); C=[]; R=[]; pr=None; pc=None; dz=abs(z1-z0)/nz_
    c_=np.cos(th[:,None]-th[None]); 
    for z in Z:
        q=P[np.abs(P[:,2]-z)<.035][:,:2]
        if len(q)<8: c=pc; s_=pr-ease-.0*dz if pr is not None else np.full(nu,.1); rr=pr
        else:
            c=(q.min(0)+q.max(0))/2 if pc is None else pc*.8+.2*(q.min(0)+q.max(0))/2; h=((q-c)@D.T).max(0); rr=np.where(c_>.25,h[:,None]/np.maximum(c_,.25),9.).min(0)+ease; 
            if pr is not None: rr=np.maximum(rr,pr-.10*dz+flare*dz)
        R.append(rr); C.append(c); pr,pc=rr,c
    R=np.array(R); C=np.array(C); k=np.array([.25,.5,.25]); R0=R.copy()
    for _ in range(6): R=.5*R+.25*np.roll(R,1,1)+.25*np.roll(R,-1,1); R[1:-1]=.5*R[1:-1]+.25*R[:-2]+.25*R[2:]
    if tight: # ももが布から突き出ないように、もう一度包み直す
        for _ in range(4): R=np.maximum(R,R0-.002); R=.5*R+.25*np.roll(R,1,1)+.25*np.roll(R,-1,1); R[1:-1]=.5*R[1:-1]+.25*R[:-2]+.25*R[2:]
    u=np.linspace(0,1,nz_)[:,None]; R=R-(ease+sink)*(1-sm(0,top,u)); ph=r.uniform(0,6.28,4); f=np.sin(nf*th[None]+ph[0]+1.6*np.sin(2*th[None]+ph[1])+.8*u)*(.6+.4*np.sin(3*th[None]+ph[2]))+.45*np.sin((2*nf+3)*th[None]+ph[3]-1.5*u); fl=np.sin(3*th[None]+t*2.1+5*u+ph[1])*.5+np.sin(5*th[None]-t*2.9+7*u)*.3; am=u**.9; R=R+fold*am*f+(.012+.02*np.hypot(*wind))*fl*am**1.5; W=np.array(wind)*(u**1.7)*(1+.12*np.sin(t*2.3+ph[0])); zz=Z[:,None]+hem*np.sin(th[None]*2+ph[2])*u**6+hem*.6*np.sin(th[None]*5+ph[3])*u**8; V=np.stack([C[:,:1]+R*np.cos(th)+W[:,:1],C[:,1:]+R*np.sin(th)+W[:,1:],zz],-1); q=np.arange(nz_*nu).reshape(nz_,nu); F=np.stack([q[:-1],q[1:],np.roll(q,-1,1)[1:],np.roll(q,-1,1)[:-1]],-1).reshape(-1,4); return V.reshape(-1,3),F
SKIN=[(.36,.20,.13),(.24,.125,.075),(.13,.066,.040),(.42,.26,.18),(.075,.040,.027),(.30,.165,.10)]
class Fig: # spec: kind, h(身長), kid, dress(種類), col, skin, hair, pose の好み
    def __init__(s,seed=0,**k): s.r=np.random.default_rng(seed); s.seed=seed; s.k=dict(kind='female',h=1.62,kid=0.,dress='robe',col=(.3,.2,.15),col2=(.12,.10,.09),skin=SKIN[1],hair='bun',hc=(.018,.013,.010),bend=0.,look=0.,nod=0.,thick=1.,lv=1); s.k.update(k)
    def frame(s): # 肩の位置など(立ち姿)
        k=s.k; b=(bodyn if k['dress']=='fur' else body)(k['kind'],k['lv'],k.get('clasp',True)); P={}
        if k['kid']>0: P={a:tuple(1+(np.array(v)-1)*k['kid']) for a,v in KID.items()}
        if k.get('aus'): P={a:tuple(1+(np.array(v)-1)*k['aus']) for a,v in AUS.items()}; P=P if k['kid']==0 else {a:tuple(np.array(P.get(a,(1,1)))*np.array(tuple(1+(np.array(KID.get(a,(1,1)))-1)*k['kid']))) for a in set(P)|set(KID)}
        if k.get('P'): P=dict(k['P'])
        if k['thick']!=1: P={a:(P.get(a,(1,1))[0],P.get(a,(1,1))[1]*k['thick']) for a in ('spine','chest','pelvis','arm','thigh')}|{a:v for a,v in P.items() if a not in ('spine','chest','pelvis','arm','thigh')}
        return b,P
    def scale(s): b,P=s.frame(); V=b.pose({},P); return s.k['h']/(V[:,2].max()-V[:,2].min()),V[:,2].min()
    def build(s,x,y=0.,z=0.,hands=(None,None),turn=0.,t=0.,wind=(0,0),A={},ik={},at=None): # hands: (左手, 右手)のつなぐ点(世界)
        k=s.k; b,P=s.frame(); q,zm=s.scale(); w=np.sin(t*.8+s.seed*1.7); bd=k['bend']; A0=dict(pelvis=(0,.6*w,0),spine=(bd*.45+.5*w,0,0),chest=(bd*.55,0,0),neck=(-bd*.35,0,k['look']*.4),head=(-bd*.35+k['nod'],0,k['look']*.6),clavL=(0,0,0),clavR=(0,0,0)); A0.update(A); root=np.array([0,0,0.])+b.J['pelvis'][0]*np.array([q,q,q]); root[2]=(b.J['pelvis'][0][2]-zm)*q; root=root+np.array([x+.006*w,y,z]) if at is None else np.array(at,float); IK=dict(ik); AH={}
        for sd,M,sg in (('L',hands[0],1),('R',hands[1],-1)):
            if M is not None: M=np.array(M,float); sh_=np.array([x+sg*b.J['arm'+sd][0][0]*sg*q,y,z+(b.J['arm'+sd][0][2]*.97-zm)*q*(1 if k['kid']==0 else .80)]); dr=M-sh_-np.array([0,0,.05]); dr/=np.linalg.norm(dr); hq=q*P.get('hand',(1,1))[0]; IK['arm'+sd]=(M-dr*.080*hq+np.array([0,sg*.010,0]),(sg*.12,.95,-.25)); AH['hand'+sd]=M+dr*.06+np.array([0,sg*.010,0])
            else: A0.setdefault('arm'+sd,(4,-sg*3.,0))
        if (hands[0] is not None or hands[1] is not None) and k['dress']!='fur': # 列に立つ人: 足を開きすぎず、一人ずつ少しちがう立ち方
            for sd,sg in (('L',1),('R',-1)): a=2.6+2.6*np.random.default_rng(s.seed*7+sg+1).random(); A0.setdefault('thigh'+sd,(0,sg*a,0)); A0.setdefault('foot'+sd,(0,-sg*a,0))
        V=b.pose(A0,P,root,IK,turn,q,aimh=AH); s.b=b; s.q=q; W=b.W; N=normals(V,b.F); d=k['dress']; hd=wsum(W,'head'); nk=wsum(W,'neck'); ar=wsum(W,'arm'); fo=wsum(W,'fore'); ha=wsum(W,'hand'); th=wsum(W,'thigh'); sh=wsum(W,'shin'); ft=wsum(W,'foot'); tor=wsum(W,'pelvis','spine','chest','clav'); sk=np.array(k['skin']); C=np.tile(sk,(len(V),1)); from noise import fold; Z=b.V
        cl=np.clip(tor+ar+(fo if d in ('robe','coat','tunic','parka') else fo*.0),0,1)*(1-hd)*(1-np.clip(nk*1.2,0,1)*(.0 if d=='parka' else .75)); leg=np.clip(th+sh*(1 if d in ('tunic','coat','trouser','parka') else 0),0,1); loose=d in ('tunic','coat','robe','dress') # ゆったりした服: えりぐりを作り、布を厚めに、わきの下からまっすぐ落とす
        if loose: zl=b.J['neck'][0][2]+.026+.48*b.V[:,1]; cl=cl*(1-sm(-.005,.005,b.V[:,2]-zl))
        thk=dict(robe=.016,coat=.022,tunic=.017,trouser=.012,parka=.045,hide=.014,dress=.010).get(d,.012)+(.006 if loose else 0); mk=np.maximum(cl,leg); 
        for _ in range(3): mk=.5*mk+.5*(b.D@mk)
        U=V.copy(); 
        for _ in range(20 if loose else 10 if d!='parka' else 26): U=U+(b.D@U-U)*(.6*mk)[:,None]
        nf=fold(b.V*np.array([1,1,.55])*(16 if d!='parka' else 9)+s.seed*3.1); U=U+N*(mk*(thk+.006*nf*(1.7 if loose else 1 if d!='parka' else 1.6)))[:,None]; c1=np.array(k['col']); c2=np.array(k['col2']); C=C*(1-cl[:,None])+c1*cl[:,None]; C=C*(1-leg[:,None])+(c2 if d in ('tunic','coat','trouser','parka') else c1)*leg[:,None]; C=np.where((ft>.5)[:,None]&(d not in ('hide',)),np.array([.03,.024,.02]),C)
        # 髪
        O=s.b.O['head']; R=s.b.R['head']; J=s.b.J['head']; L=b.V-J[0]; hr=k['hair']; hl=np.linalg.norm(J[1]-J[0]); up=L[:,2]/hl; bk=L[:,1]/hl; cap=hd*sm(.22,.42,up*.72+bk*.95)*sm(.05,.35,up+bk*.8) if hr!='hood' else hd*sm(-.62,-.30,L[:,1]/hl+.25*(up<.1)); ed=None
        if d!='fur' and hr not in ('hood','scarf') and not k.get('round'): ed=up-np.interp(bk,[-.66,-.52,-.44,-.35,-.28,-.22,0.,.07,.14,.35],[.80,.76,.60,.50,.25,.43,.36,.06,-.04,-.10])+.035*fold(b.V*30+s.seed*2.3); cap=hd*sm(-.05,.10,ed) # 生えぎわ: ひたい、こめかみ、耳の上、うなじ
        cap=np.clip(cap,0,1); hv=dict(short=.014,bun=.016,long=.020,curly=.038,braid=.015,hood=.045,scarf=.022,shaved=.004,old=.014,cap=.02).get(hr,.015); hv=.055 if k.get('round') else hv # round: 後ろから見る、まるい髪(洞窟の子)
        for _ in range(4): cap=.5*cap+.5*(b.D@cap)
        th=(cap*sm(-.03,.60,ed)**.75 if ed is not None and (hr=='curly' or k.get('soft')) else cap if not k.get('soft') else cap*sm(.20,.95,up*.72+bk*.95)**.8)*(hv+(.012*nf if hr=='curly' else .004*nf))*q/.95; U=U+N*th[:,None]; hc=np.array(k['hc'] if hr not in ('hood','scarf') else k['col']); capc=cap if ed is None else cap*sm(-.02,.16,ed); C=C*(1-capc[:,None])+hc*capc[:,None]; HT=np.where(cap>.45,dict(short=1,bun=1,braid=1,old=1,hat=1,curly=2,long=3).get(hr,0),0).astype(float); HT=np.where((d=='fur')&(ha<.4)&(ft<.4)&~((hd+nk>.35)&(bk<-.02)&(up<.62)),4.,HT); HT=np.where((d=='fur')&(HT==4)&(cap>.45),4.5,HT); HT=np.where(((d=='hide')&(tor>.7))|((d=='parka')&(cl>.5))|((hr=='hood')&(cap>.4)),4.,HT); M=[(U,b.F,C)]; hs=q*k_(P)
        if d=='fur': fr=sm(-.16,-.42,bk)*hd; nz=np.clip(-.70-bk,0,1)*hl*sm(-.02,.10,up)*hd*min(1.,k.get('muz',1.)/1.1)*.9; U=U-(nz*hs)[:,None]*(R@np.array([0,-1.,0]))[None]; U=U+((fr*np.exp(-((up-.13)/.25)**2)*.030*k.get('muz',1.)-fr*sm(.52,.80,up)*.016*k.get('muz',1.))*hs)[:,None]*(R@np.array([0,-1.,0]))[None]; M[0]=(U,b.F,C); hs=q*k_(P)
        G=lambda p: O+R@(np.array(p)*hs)
        if hr=='bun': v,f=ball(G((0,.115,.155)),.052*hs); M.append((v,f,np.tile(hc,(len(v),1))))
        if hr=='scarf': # 頭から肩と背中へ落ちるかぶりもの(顔の前は開ける)
            nb=s.b.O['neck']; zt=U[hd>.5][:,2].max(); kp=(hd>.3)|(nk>.3)|((tor>.5)&(np.abs(U[:,0]-nb[0])<.072*q+.36*np.maximum(nb[2]+.02*q-U[:,2],0))); v,f=drape(U[kp],zt-.045*q,nb[2]-.30*q,.009*q,-.08,.011*q,7,s.seed+31,np.array(wind)*q*.5,t,.016*q,nu=120,nz_=90,top=.10,sink=.012); fw=R@np.array([0,-1.,0]); m_=v[f].mean(1)-O; f=f[~((m_@fw>.62*np.linalg.norm(m_,axis=1))&(m_[:,2]>.02*q))]; M.append((v,f,np.tile(hc,(len(v),1))))
        if hr=='long':
            c0=G((0,.075,.13)); nb=s.b.O['neck']; e=.34 if hr=='long' else .30; Pth=[c0,G((0,.105,.05)),nb+np.array([0,.085,.02])*q,nb+np.array([wind[0]*.35,.105+wind[1]*.3,-.12])*q,nb+np.array([wind[0]*.9,.10+wind[1]*.8,-e])*q]; u=np.linspace(0,4,26); Pt=np.stack([np.interp(u,range(5),[p[i] for p in Pth]) for i in range(3)],1); Rr=np.interp(u,range(5),[.075,.088,.082,.085 if hr=='long' else .15,.045 if hr=='long' else .17])*q; v,f=tube(Pt,Rr,30,.45); v=v+np.sin(v[:,:1]*160+3*v[:,2:]*9)*np.array([[0,.004,0]]); M.append((v,f,np.tile(hc,(len(v),1))))
        if hr=='braid':
            nb=s.b.O['neck']; u=np.linspace(0,1,40); Pt=np.stack([nb[0]+wind[0]*.5*u**2*q+0*u,nb[1]+(.085+.02*u)*q,G((0,0,.06))[2]-u*.42*q],1); v,f=tube(Pt,(.030+.008*np.abs(np.sin(u*26)))*q*(1-.45*u),14); M.append((v,f,np.tile(hc,(len(v),1))))
        if hr=='hat': # つば広の帽子
            c=G((0,.0,.185)); a=np.linspace(0,2*np.pi,48,endpoint=False); rr=np.array([.0,.05,.095,.10,.19,.215])*hs; zz=np.array([.115,.112,.085,.0,-.022,-.030])*hs; v=np.stack([c[0]+rr[:,None]*np.cos(a),c[1]+rr[:,None]*np.sin(a),c[2]+zz[:,None]*np.ones(48)],-1).reshape(-1,3); q_=np.arange(6*48).reshape(6,48); f=np.stack([q_[:-1],q_[1:],np.roll(q_,-1,1)[1:],np.roll(q_,-1,1)[:-1]],-1).reshape(-1,4); M.append((v,f,np.tile((.20,.14,.075),(len(v),1))))
        # 裾
        kk=(tor+wsum(W,'thigh') if k.get('tight') else tor+th+sh+ft)>.6; Pb=U[kk]; zc=lambda n: s.b.O[n][2]; hip=(zc('thighL')+zc('thighR'))/2+.06*q; gz=z; pit=(zc('armL')+zc('armR'))/2-(.115 if k['kid']==0 else .10)*q
        if d in ('robe','dress'): v,f=drape(Pb,pit,gz+.05*q,.024*q,.15,.017*q,13,s.seed,np.array(wind)*q,t,.012*q,top=.36,sink=.022); M.append((v,f,np.tile(c1,(len(v),1))))
        if d in ('coat',): v,f=drape(Pb,pit,gz+.42*q,.032*q,.13,.013*q,9,s.seed,np.array(wind)*q*.6,t,.008*q,top=.48,sink=.022); M.append((v,f,np.tile(c1,(len(v),1))))
        if d in ('tunic','parka'): v,f=drape(Pb,pit if loose else hip+.08*q,gz+(.62 if d=='tunic' else .60)*q,(.026 if loose else .012)*q,.10,(.012 if loose else .010)*q,8,s.seed,np.array(wind)*q*.4,t,.008*q,top=.58 if loose else .14,sink=.022 if loose else .010); M.append((v,f,np.tile(c1,(len(v),1))))
        if d=='hide': v,f=drape(Pb,hip+.12*q,gz+(.40 if k.get('tight') else .46)*q,.014*q,.14,.013*q,6,s.seed,np.array(wind)*q*.5,t,.05*q,tight=bool(k.get('tight'))); M.append((v,f,np.tile(c1,(len(v),1))))
        if d in ('tunic','coat'):
            for i_,sd in enumerate('LR'):
                Pl=U[(wsum(W,'thigh'+sd)+wsum(W,'shin'+sd)>.6)&(U[:,2]<hip+.0*q)]; v,f=drape(Pl,hip-.10*q,gz+.045*q,.010*q,.035,.008*q,5,s.seed*2+i_+50,np.array(wind)*q*.15,t,.006*q,nu=72,nz_=60,top=.10,sink=.012); M.append((v,f,np.tile(c2,(len(v),1))))
        n=0; Vo,Fo,Co=[],[],[]
        for v,f,c in M: Vo.append(v); Fo.append(f+n); Co.append(c); n+=len(v)
        return np.concatenate(Vo),np.concatenate(Fo),np.c_[np.concatenate(Co),np.concatenate([np.zeros(len(M[0][0]))]+[np.ones(len(v))*(0. if (d in ('hide','parka') or (j==0 and hr in ('bun','long','braid'))) else (sm(0,.30,(v[:,2].max()-v[:,2])/(np.ptp(v[:,2])+1e-6)) if loose else 1.)) for j,(v,_,_) in enumerate(M[1:])]),np.concatenate([HT]+[np.full(len(v),(1. if hr in ('bun','braid') else 3. if hr=='long' else 0.) if (j==0 and hr in ('bun','long','braid')) else (4. if d in ('hide','parka') else 0.)) for j,(v,_,_) in enumerate(M[1:])])] # 4つめ: 薄い布の印、5つめ: 毛の種類
def k_(P): return P.get('head',(1,1))[1]
def shoulder(f): b,P=f.frame(); q,zm=f.scale(); b.pose({},P); return (b.O['armL'][2]-zm)*q,b.O['armL'][0]*q
