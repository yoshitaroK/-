"""洞窟で眠る子(rest)の下ごしらえ: 横向きの小さな体、かけた皮、枕、添えた手。単位 m。カメラは -Y 側(子の背中側)
python3 rest.py out.npz 細かさ [時刻 前 次]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from people import *; from cloth import *; from cloth import _h; from noise import noise,fbm,fold; import pickle
X0,Y0,HS,NX,NY=-.85,-.75,.003,568,500
def gz(x,y): P=np.stack([np.ravel(x),np.ravel(y),0*np.ravel(x)],1); r=np.hypot((P[:,0]+.02)/.56,(P[:,1]+.0)/.40); return (-.085*np.clip(1-r**4,0,1)**.7+.022*np.exp(-((r-1.13)/.13)**2)+.010*fbm(P,5.,4,3)+.0035*fbm(P,24.,3,4)).reshape(np.shape(x)) # 浅いくぼみ
def child(lv=2): # 右を下に、ひざを抱えて横になる。頭は +X 側、背中は -Y 側
    f=Fig(kind='male',h=.90,kid=1.,dress='wrap',col=(.07,.045,.03),skin=(.10,.052,.032),hair='curly',round=1,hc=(.012,.009,.008),seed=2,lv=lv); A=dict(spine=(18,0,0),chest=(18,0,0),neck=(16,0,0),head=(14,0,0),thighL=(-112,-9,0),thighR=(-94,-2,0),shinL=(128,0,0),shinR=(108,0,0),footL=(36,0,0),footR=(36,0,0),armL=(-24,8,0),armR=(-34,-8,0),foreL=(-122,0,0),foreR=(-118,0,0)); V,F,C=f.build(0,0,0,turn=0,A=A,at=(0,0,0)); b=f.b; q=f.q; N_=b.O['neck'].copy(); Rc=b.R['chest'].copy(); ik=dict(armL=(N_+Rc@np.array([.012,-.17,-.035])*q/.62*.62,np.array([.5,-.2,-1.])),armR=(N_+Rc@np.array([-.05,-.16,-.075])*q/.62*.62,np.array([-.2,-.3,-1.]))); V,F,C=f.build(0,0,0,turn=0,A=A,at=(0,0,0),ik=ik); b=f.b; J_=np.array([b.O['armL'],b.O['foreL'],b.O['thighL'],b.O['neck']]); nJ=len(J_); V=np.r_[V,J_]
    # 立った座標: 前 -Y, 左 +X, 上 +Z → 右が下、頭が +X、前が +Y
    R=np.array([[0,0,1.],[0,-1.,0],[1.,0,0]]); V=V@R.T; V=V@eul(z=-7).T; V=V-np.array([.10,-.015,0]); lg=wsum(f.b.W,'shinL','footL'); lg=np.r_[lg,np.zeros(len(V)-len(lg))]; V[:,2]-=lg*.10*np.clip((-.02-V[:,0])/.20,0,1); tor=wsum(f.b.W,'pelvis','spine','chest','head'); tor=np.r_[tor,np.zeros(len(V)-len(tor))]; fl=np.percentile(V[tor>.8,2],1.5); z=V[:,2]-fl; V[:,2]=np.where(z>.02,z,.02*np.exp((np.minimum(z,.02)-.02)/.02)); return V[:-nJ],F,C,V[-nJ:] # 地面より下は、床に沿ってたいらに
def pillow(c,s=(.150,.112,.044)): # 皮をぬい合わせた枕。角がすぼまり、頭ののる所がへこむ
    v,f=ball((0,0,0),1.,100); ph=np.arctan2(v[:,1],v[:,0]); q=np.hypot(v[:,0],v[:,1]).clip(0,1); up=np.sign(v[:,2]); k=np.abs(np.sin(2*ph)); R=(np.abs(np.cos(ph))**3.4+np.abs(np.sin(ph))**3.4)**(-1/3.4)*(1-.045*(1-k)); fo=fold(np.c_[np.cos(ph)*4.2,np.sin(ph)*4.2,q*.9+up*3.]); e=np.clip((q-.35)/.55,0,1)
    x=q*R*np.cos(ph)*s[0]; y=q*R*np.sin(ph)*s[1]; h=(1-q**2.7).clip(0)**.62*s[2]*(1-.10*k*q); d=np.exp(-((x+.014)**2+y**2)/.064**2)*.022*(up>0); z=up*h-d+(.0052*fo*e*e*(3-2*e)*(1-q**9)+.0045*fbm(v*1.6,1.6,3,5))*np.where(up==0,1,up)
    return np.stack([x,y,z],1)+np.array(c),f
def leaves(pv,pf,G,hc,n=380,seed=4): # 枕と、そのまわりに敷いた葉
    r=np.random.default_rng(seed); N=normals(pv,pf); up=np.where((N[:,2]>.05)&(pv[:,2]<pv[:,2].mean()+.010))[0]; ns,nw=11,5; s=np.linspace(0,1,ns); w=np.linspace(-1,1,nw); V,F,C=[],[],[]; k=np.arange(ns*nw).reshape(ns,nw); f0=np.stack([k[:-1,:-1],k[1:,:-1],k[1:,1:],k[:-1,1:]],-1).reshape(-1,4)
    for i in range(n):
        if i<9: j=r.choice(up); p=pv[j]; z=N[j]
        else: a=r.uniform(0,2*np.pi); q=.12+.21*r.random()**.9; p=np.array([hc[0]+.02+np.cos(a)*q*1.15,hc[1]+np.sin(a)*q,0]); p[2]=G[int(np.clip((p[1]-Y0)/HS,0,NY-1)),int(np.clip((p[0]-X0)/HS,0,NX-1))]; z=np.array([0,0,1.])
        z=nz_(z+r.normal(0,.20,3)); t=nz_(np.cross(z,r.normal(0,1,3))); b=np.cross(z,t); L=r.uniform(.042,.088); Wd=L*r.uniform(.17,.27); pr=np.sin(np.pi*s**.82)**.85*(1-.25*s); cu=r.uniform(-.35,.8); fo=r.uniform(.10,.45); tw=r.uniform(-.5,.5); S,T_=np.meshgrid(s,w,indexing='ij'); y=T_*pr[:,None]*Wd; h=np.abs(y)*fo+cu*L*.5*(S-.5)**2*2+tw*y*(S-.5)+.0012*np.sin(S*23+i)*np.abs(T_); q=p+z*(.0015+.004*r.random())+t*((S-.5)*L)[...,None]+b*y[...,None]+z*h[...,None]; V.append(q.reshape(-1,3)); F.append(f0+i*ns*nw); m=r.random(); c=np.array([.105,.098,.034])*(1-m)+np.array([.235,.145,.062])*m; c=c*r.uniform(.6,1.25); C.append(np.repeat(np.r_[c,1][None],ns*nw,0)*np.r_[1,1,1,1]*(1+.22*(np.abs(T_)<.1).reshape(-1,1)))
    return np.concatenate(V),np.concatenate(F),np.concatenate(C)
def nz_(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def base(lv=2):
    fn=HB+f'rest_base{lv}.pkl'
    if os.path.exists(fn): return pickle.load(open(fn,'rb'))
    V,F,C,Jt=child(lv); hd=C[:,4]==2; hc=V[hd].mean(0); floor=float(gz(np.array([hc[0]]),np.array([hc[1]]))[0]); pv,pf=pillow((hc[0]+.014,hc[1]-.012,floor+.037)); X,Y=np.meshgrid(X0+HS*np.arange(NX),Y0+HS*np.arange(NY)); G=gz(X,Y); lo=G[(np.abs(Y)<.12)&(np.abs(X)<.3)].mean(); V=V.copy(); V[:,2]+=lo+.004; s=np.clip((V[:,0]-(hc[0]-.20))/.16,0,1); V[:,2]+=.050*s*s*(3-2*s); Jt=Jt.copy(); Jt[:,2]+=lo+.004; H=hmap(V,F,X0,Y0,HS,NX,NY,-9.); H=np.maximum(H,G); Hp=np.maximum(H,hmap(pv,pf,X0,Y0,HS,NX,NY,-9.))
    neck=hc[0]-.115; nx,ny=150,150; d=.0056; u_,v_=np.meshgrid(np.linspace(-1,1,nx),np.linspace(-1,1,ny)); m_=np.maximum(np.abs(u_),np.abs(v_)); r_=(np.abs(u_)**5+np.abs(v_)**5)**.2+1e-9; an=np.arctan2(v_,u_); nn=lambda f,sd: noise(np.stack([np.cos(an).ravel()*f,np.sin(an).ravel()*f,0*an.ravel()],1),sd).reshape(an.shape); k_=m_/r_*(1+(.055*nn(2.6,12)+.020*nn(9,13))*m_**4); P=np.zeros((ny*nx,3)); P[:,0]=(neck+.050-nx*d/2-u_*k_*nx*d/2).ravel(); P[:,1]=(v_*k_*ny*d/2).ravel(); P[:,2]=H.max()+.03+.004*noise(P*14,6); import cv2; Hs=np.maximum(cv2.GaussianBlur(cv2.dilate(H.astype(np.float32),np.ones((7,7),np.uint8)),(0,0),2.4),H).astype(float); P=drop(P,ny,nx,d,Hs,X0,Y0,HS,300,12,.0045,.30,.10,0.,0.)
    r=(V,F,C,pv,pf,P,(ny,nx),G,Hs,Hp,Jt); pickle.dump(r,open(fn,'wb')); return r
def up(P,ny,nx,k): # 布の目を細かく
    from scipy.ndimage import zoom; q=P.reshape(ny,nx,3); q=np.stack([zoom(q[...,i],k,order=3,mode='nearest') for i in range(3)],-1); m,n=q.shape[:2]; i=np.arange(m*n).reshape(m,n); return q.reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
def hem(P,m,n,F,w=.040,r=.0052): # 布の端を、やわらかく折り返す
    N=normals(P,F).reshape(m,n,3); q=P.reshape(m,n,3).copy(); st=np.linalg.norm(np.diff(q[:,:60],axis=1),axis=2).mean(); J=int(w/st); y=np.arange(m)*st; rr=r*(1+.35*np.sin(y*21.)+.25*np.sin(y*57.+1.)); b=q[:,J].copy(); e=nz_(q[:,J-3]-q[:,J+3]); nn=N[:,J]*np.sign((N[:,J]*np.array([0,-.3,1.])).sum(1,keepdims=True)); import scipy.ndimage as ni; e=nz_(ni.gaussian_filter1d(e,9,axis=0)); nn=nz_(ni.gaussian_filter1d(nn,9,axis=0))
    for j in range(J): s=(J-j)*st; a=np.minimum(s/rr,np.pi); q[:,j]=b+e*(rr*np.sin(a)-np.maximum(s-np.pi*rr,0))[:,None]+nn*(rr*(1-np.cos(a))-.10*np.maximum(s-np.pi*rr,0))[:,None]
    return q.reshape(-1,3)
T=[80.8,84.2,86.4,88.6,90.6,92.,93.4]
def ez(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*x*(x*(6*x-15)+10)
class Rest: # 母の手。上からそっと置く
    def __init__(s,surf,c): # surf: (V,F) の並び。c: 置く所
        import grip as G,embrace as E; from detail import unnail; s.E=E; s.H=np.full((NY,NX),-9.); 
        for V,F in surf: s.H=np.maximum(s.H,hmap(V,F,X0,Y0,HS,NX,NY,-9.))
        A=E.adult_base(); s.A=A; d=np.array([float(os.environ.get('DX','-.74')),float(os.environ.get('DY','-.66')),0.]); Zh=np.array([.10,.05,-1.]); Zh/=np.linalg.norm(Zh); d=d-Zh*(d@Zh); d/=np.linalg.norm(d); s.R=np.c_[np.cross(d,Zh),d,Zh]; pc=np.array([-.2,2.6,0.]); s.base=np.array([c[0],c[1],0])*100-pc@s.R.T; P0=dict(index=(12,-10,12,6),middle=(13,-3.5,13,7),ring=(14,4.5,14,7),pinky=(15,14,14,7),thumb=(8,14,12,12,12)); FN=E.FN
        V=A.pose(P0); k=np.where((A.V[:,1]>-1.)&(A.lab>=0))[0][::9]; Vk=V[k]; pm=A.V[k][:,1]<5.5; ctr=pc # 手のひら全体が、下の形に沿うように傾ける
        def lay(q): Rt=eul(*q[:2])@s.R; W=(Vk-ctr)@Rt.T+np.array([c[0]*100,c[1]*100,q[2]]); g=W[:,2]-s.U(W); return 30*(np.minimum(0,g+.05)**2).mean()+np.abs(g[pm]).clip(0,2.5).mean()*.5+np.abs(g).clip(0,3).mean()*.4+(q[0]**2+q[1]**2)*.0006
        z0=float(s.U(np.array([[c[0]*100,c[1]*100,0]]))[0]); r=min((E.minimize_(lay,(a_,b_,z0+1.6)) for a_ in (-26,-13,4,13,26) for b_ in (-12,3,12)),key=lambda r:r.fun); s.R=eul(*r.x[:2])@s.R; s.base=np.array([c[0]*100,c[1]*100,r.x[2]])-pc@s.R.T; print('傾き',r.x.round(2),'%.3f'%r.fun); s.P={f:tuple(P0[f]) for f in FN}
        for i,f in enumerate(FN):
            ix=np.where((A.lab==i)&(A.dj[f][1 if f=='thumb' else 0]>.3))[0][::5]; a0=np.array(P0[f],float); sub=A.__class__.__new__(A.__class__); sub.__dict__.update(A.__dict__); sub.V=A.V[ix]; sub.w=np.eye(5)[np.full(len(ix),i)]; sub.dj={q:[A.dj[q][j][ix] for j in range(3)] for q in FN}; n=len(a0)
            def cost(q): a=a0.copy(); a[0]+=q[0]; a[n-2]+=q[1]; a[n-1]+=q[1]*.5; Q=sub.pose({f:tuple(a)})@s.R.T+s.base; g=Q[:,2]-s.U(Q); return 40*(np.minimum(0,g+.10)**2).mean()+.55*np.sort(np.abs(g))[:len(g)//2].mean()+((q/14.)**2).sum()*.006+(min(0.,a[n-2]-5)/8)**2*.25
            r=min((E.minimize_(cost,q_) for q_ in ((8.,8.),(-8.,6.),(16.,-6.),(20.,18.))),key=lambda r:r.fun); a=a0.copy(); a[0]+=r.x[0]; a[n-2]+=r.x[1]; a[n-1]+=r.x[1]*.5; s.P[f]=tuple(a.round(1).tolist()); print(f,s.P[f],'%.4f'%r.fun)
    def U(s,W): i=np.clip((W[:,0]/100-X0)/HS,0,NX-1).round().astype(int); j=np.clip((W[:,1]/100-Y0)/HS,0,NY-1).round().astype(int); return s.H[j,i]*100
    def local(s,t): u=ez(90.7,92.4,t); R=dict(index=(6,-7,10,6),middle=(8,-2,12,7),ring=(9,3,13,7),pinky=(10,10,14,7),thumb=(4,18,10,8,12)); return s.A.pose({f:tuple(np.array(s.P[f])*(1-u)+np.array(R[f])*u) for f in s.P})
    def off(s,t): k=ez(83.6,88.6,t); u=ez(90.7,93.6,t); return np.array([0,0,-.45])+np.array([-.5,-.25,-.10])*k+np.array([5.,10.,8.])*u
    def __call__(s,V,t): return (V@s.R.T+s.base+s.off(t))/100
def main(out,lv,t=None,tp=None,tn=None):
    V,F,C,pv,pf,P,(ny,nx),G,Hs,Hp,Jt=base(lv); k=4 if lv>1 else 2; cv_,cf=up(P,ny,nx,k); cv_=hem(cv_,ny*k,nx*k,cf); n=normals(cv_,cf); cv_=cv_+n*(.0005*fbm(cv_,14.,4,7)+.00018*fbm(cv_,120.,2,8))[:,None]
    N=900 if lv>1 else 420; g=np.linspace(-1,1,N); g=np.sign(g)*np.abs(g)**1.5; X,Y=np.meshgrid(g*3.2,g*3.2+.4); Z=gz(X,Y); q=np.arange(N*N).reshape(N,N); D=dict(b_V=V.astype(np.float32),b_F=F,b_C=C[:,:4],b_T=C[:,4],p_V=pv.astype(np.float32),p_F=pf,c_V=cv_.astype(np.float32),c_F=cf,g_V=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1).astype(np.float32),g_F=np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4))
    hc=V[C[:,4]==2].mean(0); lv_,lf_,lc_=leaves(pv,pf,G,hc); D.update(l_V=lv_.astype(np.float32),l_F=lf_,l_C=lc_.astype(np.float32))
    import embrace as E; from detail import Dense,paint; R=Rest([(cv_,cf),(V,F)],np.array([float(os.environ.get('CX','.015')),float(os.environ.get('CY','.070')),0.])); A=R.A; S=Dense(A,lv,A.V[:,1]>-9.5 if lv<3 else A.V[:,1]>-6); S.wrinkles(.55,.6,5); S.fine(.006,4.,.6); S.nails(1.,E.FN,free=.04,wl=.82,ln=.92,fold_=.42); ca=paint(S,**dict(E.SK,tone=(.13,.062,.036),red=(.17,.055,.032),palm=(.30,.155,.10),nail=(.30,.155,.11))); D.update(a_F=S.F.astype(np.int32),**{'a_'+k:v for k,v in ca.items()})
    ts=[t] if t is not None else T
    for j,t_ in enumerate(ts): L=R.local(t_); W=R(S.pose(L),t_); D[f'a_V']=W.astype(np.float32); e=lambda q: (R(S.pose(R.local(q)),q)-W).astype(np.float16) if q is not None else np.zeros_like(W,np.float16); D['a_dp']=e(tp); D['a_dn']=e(tn)
    y=np.linspace(0,1,70); Pc=np.stack([.2+0*y,-8.8-46*y,-.2-3.*y-26*y**2.1],1); rr=4.0+2.2*y+2.6*y**2; sv,sf=tube(Pc,rr,90,.92); sn=normals(sv,sf); yy=np.repeat(y,90); sv=sv+sn*(.55*fold(sv*np.array([.16,.42,.16]))*np.minimum(1,yy*9)+.22*noise(sv*.5,4))[:,None]; D.update(s_V=R(sv,t_).astype(np.float32),s_F=sf); f=lambda q: (R(sv,q)-R(sv,t_)).astype(np.float16) if q is not None else np.zeros_like(sv,np.float16); D['s_dp']=f(tp); D['s_dn']=f(tn)
    np.savez(out,**D); print('肩',Jt.round(3))
if __name__=='__main__':
    import time; t0=time.time(); q=[float(x) if x!='-' else None for x in sys.argv[3:]]; q+=[None]*(3-len(q)); main(sys.argv[1],int(sys.argv[2]),*(q if q[0] is not None else [87.])); print('%.1f秒'%(time.time()-t0))
