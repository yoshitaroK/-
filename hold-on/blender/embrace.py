"""肌の上の小さな手と、それを包む手(reach, held)の下ごしらえ。単位 cm。カメラは -Z 側から見る。肌の面はだいたい z=0.6"""
import sys,os,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import grip as G,hands as hs; from detail import *; from functools import lru_cache
SK=dict(tone=(.215,.100,.056),red=(.275,.085,.048),palm=(.40,.205,.135),nail=(.42,.215,.155),mottle=.75,spots=.35,edge=.4,rough=.40); KD=dict(SK,tone=(.235,.108,.062),red=(.31,.092,.055),mottle=.8,spots=0.,edge=.1,rough=.37); KS=1.
def chest(x,y): return .62+.0052*(x+3)**2+.0040*(y-2)**2+np.where(x+.45*y>9,.028*(x+.45*y-9)**2,0)+.12*np.sin(x*.22+1)*np.cos(y*.19) # 胸の面(右上で向こうへ落ちる)
def ez(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*x*(x*(6*x-15)+10)
FLAT=dict(index=(8,3,12,6),middle=(10,0,14,8),ring=(12,-2,15,8),pinky=(12,-6,14,8),thumb=(-6,20,8,4,8)); CURL=dict(index=(20,2,44,24),middle=(22,0,46,26),ring=(23,-1,46,26),pinky=(23,-4,42,24),thumb=(12,30,16,16,22)); REST=dict(index=(15,3,24,12),middle=(18,0,26,14),ring=(20,-2,27,14),pinky=(20,-6,25,13),thumb=(2,26,10,8,12))
def baby_state(t):
    c=np.maximum(np.maximum(ez(164.5,165.3,t)*(1-ez(166.3,167.0,t)),ez(168.0,168.9,t)*(1-ez(170.6,172.0,t)*.55)),0); r=ez(170.8,172.4,t); P={}
    for i,f in enumerate(FN): d=[.05,0,.05,.1,.16][i]; k=max(ez(164.5+d,165.3+d,t)*(1-ez(166.3+d,167.0+d,t)),ez(168.0+d,168.9+d,t)*(1-ez(170.4+d,172.0+d,t))); a,b,e=[np.array(q[f],float) for q in (FLAT,CURL,REST)]; P[f]=tuple((a*(1-r)+e*r)*(1-k)+b*k)
    y=-9.5*(1-ez(161.6,163.9,t))-1.5*ez(165.1,166.5,t)+2.3*ez(166.6,167.8,t)-3.6*ez(168.7,171.8,t)+.9*ez(174.3,175.6,t); x=-.6*ez(165,167,t)+.5*ez(168.5,171.5,t); z=-1.6*(1-ez(163.0,164.1,t))-.35*ez(166.5,167.,t)*(1-ez(167.3,167.9,t)); br=.05*np.sin(t*1.9); return P,np.array([x,y,z+0*br]),4.*np.sin(t*.5)+6*ez(168.7,171.8,t)
@lru_cache(maxsize=2)
def kid(): # ふっくらした小さな手。前腕も太く短く見えるように
    H=G.chubby(Hand('female'),S=.365,fl=(.98,.94,.99),kr=1.52,palm=(1.15,.98,1.36),puff=.18,smooth_it=22,dimple=.055); V=H.V; k=1+.30*sm(.2,-3.2,V[:,1])[:,None]*np.array([1.,1.]); c=np.array([0.,0.]); V[:,[0,2]]=(V[:,[0,2]]-c)*k+c; H.V=V; return H
@lru_cache(maxsize=12)
def baby(t):
    H=kid(); P,o,a=baby_state(t); V=G.relax(H,H.pose(P,r=G.RB),20)*KS; R=np.array([[np.cos(np.radians(a)),-np.sin(np.radians(a)),0],[np.sin(np.radians(a)),np.cos(np.radians(a)),0],[0,0,1]]); V=V@R.T; tilt=np.radians(-9); V=V@np.array([[1,0,0],[0,np.cos(tilt),-np.sin(tilt)],[0,np.sin(tilt),np.cos(tilt)]]).T; k=H.V[:,1]>-.5; V=V+o; g=chest(V[k][:,0],V[k][:,1])-V[k][:,2]; V[:,2]+=np.percentile(g,.6)*(1 if t>163.9 else ez(163.0,163.9,t)); return V
CUP=dict(index=(13,-9,12,6),middle=(14,-3,14,7),ring=(15,4,15,7),pinky=(15,12,16,8),thumb=(14,24,10,8,10)); MIR=np.diag([-1.,1,1]) # 右手にするため左右を返す
@lru_cache(maxsize=2)
def adult_base():
    A=Hand('female'); unnail(A,A.V.copy(),FN); q=.93; A.V=A.V*q; A.J={k:v*q for k,v in A.J.items()}; A.prep(A.V); A.sc=q; return A
def under(t): # 包まれるもの(赤ちゃんの手と胸)の高さの地図(-Z 側の面)
    x=np.arange(-14,16,.12); y=np.arange(-12,16,.12); X,Y=np.meshgrid(x,y); Z=chest(X,Y); B=baby(t); H=kid(); B=B[H.V[:,1]>-9]; i=((B[:,0]+14)/.12).round().astype(int); j=((B[:,1]+12)/.12).round().astype(int); k=(i>=0)&(j>=0)&(i<len(x))&(j<len(y)); np.minimum.at(Z,(j[k],i[k]),B[k,2]); from scipy.ndimage import grey_erosion; Z=grey_erosion(Z,3); return lambda P: Z[np.clip(((P[:,1]+12)/.12).round().astype(int),0,len(y)-1),np.clip(((P[:,0]+14)/.12).round().astype(int),0,len(x)-1)]
@lru_cache(maxsize=2)
def hold_pose(): # 包む形: 指ごとに、胸か小さな手に触れるまで曲げる
    A=adult_base(); T=175.6; U=under(T); th=np.radians(66); R=np.array([[np.cos(th),-np.sin(th),0],[np.sin(th),np.cos(th),0],[0,0,1]]); tx=np.radians(-5); R=R@np.array([[1,0,0],[0,np.cos(tx),-np.sin(tx)],[0,np.sin(tx),np.cos(tx)]])@MIR; H=kid(); B=baby(T); c=B[(H.V[:,1]>1.9)&(H.V[:,1]<2.7)].mean(0); pc=np.array([-4.15,11.3,0]); base=c-pc@R.T
    V=A.pose(CUP); k=np.where((A.V[:,1]>1)&(A.lab>0))[0]; W=V@R.T+base; g=U(W[k])-W[k,2]; base[2]+=np.percentile(g,3.)+.05; P={f:tuple(CUP[f]) for f in FN}
    for i,f in enumerate(FN[1:],1): # 指ごとに、下のものにそっと触れるまで少しだけ曲げ伸ばし
        ix=np.where((A.lab==i)&(A.dj[f][0]>.3))[0][::6]; a0=np.array(CUP[f],float); sub=Hand.__new__(Hand); sub.__dict__.update(A.__dict__); sub.V=A.V[ix]; sub.w=np.eye(5)[np.full(len(ix),i)]; sub.dj={g_:[A.dj[g_][j][ix] for j in range(3)] for g_ in FN}
        def cost(q): a=a0.copy(); a[0]+=q[0]; a[2]+=q[1]; a[3]+=q[1]*.5; Q=sub.pose({f:tuple(a)})@R.T+base; g=U(Q)-Q[:,2]; return 30*(np.minimum(0,g+.12)**2).mean()+.25*np.sort(np.abs(g))[:30].mean()+((q/9.)**2).sum()*.05+4*np.maximum(0,np.abs(q)-10).sum()**2
        r=minimize_(cost,(0,0)); a=a0.copy(); a[0]+=r.x[0]; a[2]+=r.x[1]; a[3]+=r.x[1]*.5; P[f]=tuple(a.round(1).tolist()); print(f,P[f],'%.4f'%r.fun)
    f='thumb'; ix=np.where((A.lab==0)&(A.dj[f][1]>.2))[0][::6]; sub=Hand.__new__(Hand); sub.__dict__.update(A.__dict__); sub.V=np.r_[A.V[ix],[A.J[f][3]]]; sub.w=np.eye(5)[np.zeros(len(ix)+1,int)]; sub.dj={g_:[np.r_[A.dj[g_][j][ix],(A.J[f][3]-A.J[f][j])@nz(A.J[f][min(j+1,3)]-A.J[f][j])] for j in range(3)] for g_ in FN}; w=(H.V[:,1]>3.9)&(H.V[:,1]<4.6); bk=B[w]; tg=np.array([np.median(bk[:,0])-.3,bk[:,1].mean(),np.percentile(bk[:,2],4)-.62]); a0=np.array(CUP[f],float) # 親指は、小さな指の上にそっと
    def cost(q): Q=sub.pose({f:tuple(a0+np.array([q[0],q[1],0,q[2],q[2]*.8]))})@R.T+base; g=U(Q[:-1])-Q[:-1,2]; return ((Q[-1]-tg)**2).sum()*.25+30*(np.minimum(0,g+.06)**2).mean()+((np.array(q)/40)**2).sum()*.04
    r=min((minimize_(cost,(u,v,w_)) for u in (0,18) for v in (-10,10) for w_ in (0,15)),key=lambda r:r.fun); q=r.x; P[f]=tuple((a0+np.array([q[0],q[1],0,q[2],q[2]*.8])).round(1).tolist()); print(f,P[f],'%.4f'%r.fun); return P,R,base
def minimize_(c,x): from scipy.optimize import minimize; return minimize(c,np.array(x,float),method='Nelder-Mead',options=dict(maxiter=160,xatol=.2,fatol=1e-5))
@lru_cache(maxsize=12)
def adult_local(t): # 左手の座標での形
    P,R,base=hold_pose(); PO=dict(index=(-6,-5,12,6),middle=(-5,0,13,7),ring=(-4,2,14,7),pinky=(-3,4,15,8),thumb=(-8,16,6,4,6)); st=.5*np.sin((t-176.2)*1.7)*ez(176,177.2,t); Q={}
    for i,f in enumerate(FN): d=[.25,.0,.06,.12,.2][i]; k=ez(173.7+d,175.0+d,t); Q[f]=tuple(np.array(PO[f])*(1-k)+np.array(P[f])*k+(np.array([0,2.2*st,0,3.*st,0]) if f=='thumb' else 0))
    return adult_base().pose(Q)
def move(t): # 左手の座標 → 場面(左右を返して右手になる)
    P,R,base=hold_pose(); e=ez(172.9,174.6,t); return R,base+np.array([17.,-10.,-7.])*(1-e)+np.array([0,0,-1.6])*(1-ez(173.8,174.8,t))
def adult(t): R,b=move(t); return adult_local(t)@R.T+b
def patch(t,nx=1760,ny=1300): # 胸の肌。触れた所は少しへこむ
    x=np.linspace(-20,20,nx); y=np.linspace(-13,18,ny); X,Y=np.meshgrid(x,y); Z=chest(X,Y); P=np.stack([X,Y,Z],-1).reshape(-1,3); d=np.zeros(nx*ny); from scipy.ndimage import gaussian_filter,maximum_filter
    for V in [baby(t)]+([adult(t)] if t>173.8 else []): i=((V[:,0]+20)/40*(nx-1)); j=((V[:,1]+13)/31*(ny-1)); ii,jj=i.round().astype(int),j.round().astype(int); k=(ii>=0)&(jj>=0)&(ii<nx)&(jj<ny); g=np.full((ny,nx),-9.); np.maximum.at(g,(jj[k],ii[k]),V[k,2]); g=maximum_filter(g,9); e=np.clip(g-Z,0,.35); d+=(gaussian_filter(e,7)*1.0).ravel()
    q=np.arange(nx*ny).reshape(ny,nx); F=np.stack([q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]],-1).reshape(-1,4); return P,d,F
class Maker:
    def __init__(s,lv,st,full=True):
        H=kid(); A=adult_base(); s.full=full; S=s.b=Dense(H,lv,H.V[:,1]>-6.2); S.wrinkles(1.1,1.,3); S.fine(.008,5.,.8); S.nails(.40,free=.03,wl=.92,ln=.84,fold_=.8); cb=paint(S,**KD); D={'b_F':S.F.astype(np.int32),'b_V0':S.V,**{'b_'+k:v for k,v in cb.items()}}
        if full: S=s.a=Dense(A,lv,A.V[:,1]>-8.5); S.wrinkles(.55,.6,5); S.fine(.006,4.,.6); S.nails(1.,FN,free=.04,wl=.82,ln=.92,fold_=.42); ca=paint(S,**SK); D.update({'a_F':S.F[:,::-1].astype(np.int32),'a_V0':S.V,**{'a_'+k:v for k,v in ca.items()}})
        P,_,F=patch(160.); sc=1.5; W=P+np.stack([noise3(P,3./sc,91+k) for k in range(3)],1)*.05*sc; c1=np.minimum(1,cell(W*np.array([1,.7,1]),8.5/sc,5)/.16); c2=np.minimum(1,cell(W,22./sc,9)/.2); c1=np.minimum(1,cell(W*np.array([1,.7,1]),11./sc,5)/.20); s.pd=(.0021*(c1-1)+.0012*(c2-1)+.0028*fbm(P,3.,3,4)+.03*fbm(P,.5,3,8)).astype(np.float32); big=fbm(P,.35,4,11)[:,None]; mid=fbm(P,1.6,4,12)[:,None]; fin=fbm(P,7.,3,13)[:,None]; C=lambda c:np.array(c)[None]; r=np.clip(.25+.55*big+.3*mid,0,1); c=C(SK['tone'])*(1-r)+C(SK['red'])*r; c=c*(1+.14*fin+.09*mid)*(1-.12*(1-c1))[:,None] if c1.ndim==1 else c; mo=cell(P,.42,77); sp_=sm(.62,.95,noise3(P,2.6,78))*sm(.25,.7,noise3(P,.6,79)); c=c*(1-.35*sp_[:,None]); D.update(c_F=F.astype(np.int32),c_col=np.c_[np.clip(c,0,.9),np.ones(len(c))].astype(np.float32),c_ro=np.clip(.43+.09*fin[:,0]+.06*mid[:,0]+.05*(1-c1),.25,.8).astype(np.float32),c_V0=P.astype(np.float32)); np.savez(st,**D); s.N=None
    def make(s,out,t,tp=None,tn=None):
        D={}
        def disp(X,Y): return np.zeros_like(X) if Y is None else Y
        for k,S,f in (('b',s.b,baby),)+((('a',s.a,adult),) if s.full and t>172.9 else ()):
            V=f(t)
            if k=='a': R,b0=move(t); D['a_V']=(S.pose(adult_local(t))@R.T+b0).astype(np.float32)
            else: D[k+'_V']=S.pose(V)
            for n,q in (('dp',tp),('dn',tn)): D[k+'_'+n]=(S.up(f(q)-V) if q is not None and (k=='b' or q>172.4) else np.zeros_like(D[k+'_V'])).astype(np.float16)
        P,d,F=patch(t); P=P.copy(); P[:,2]+=d+s.pd*-1.; D['c_V']=P.astype(np.float32); 
        for n,q in (('dp',tp),('dn',tn)): e=patch(q)[1]-d if q is not None else 0*d; D['c_'+n]=np.c_[0*e,0*e,e].astype(np.float16)
        np.savez(out,**D)
if __name__=='__main__':
    import time; t0=time.time(); lv=int(sys.argv[1]); d=sys.argv[2]; M=Maker(lv,d+f'/es{lv}.npz'); print('準備 %.1f秒'%(time.time()-t0),flush=True)
    for a in sys.argv[3:]: t0=time.time(); q=[float(x) if x!='-' else None for x in a.split(',')]; M.make(f'{d}/e{q[0]:g}.npz',*q); print(a,'%.1f秒'%(time.time()-t0),flush=True)
