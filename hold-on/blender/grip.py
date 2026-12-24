"""新生児の手への変形と、指をにぎる形を求める計算。単位 cm(新生児は実寸: 手の長さ約6.2cm)"""
import numpy as np,sys,os,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import hand as hd; from hand import *; from scipy.optimize import minimize
S=.315
def chubby(H,S=S,fl=(.95,.90,.98),kr=1.56,palm=(1.17,.97,1.40),puff=.20,smooth_it=26,dimple=.055,wrist=1.):
    """大人の手の形 → 新生児の手。H を直接かえる"""
    V=H.V.copy(); h,ph,rd=H.chain(); L=.5*(sp.eye(len(V))+H.D)
    for _ in range(smooth_it): # 筋や節をならす(縮まないように戻しながら)
        V1=L@V; V=V1+.52*(V1-L@V1)
    P=np.array(palm)*S; Q=V*P; Q[:,2]-=.0; wr=sm(2.4,-1.0,V[:,1]); cx=np.array([0,0,-.02]); Q[:,[0,2]]*=(1-np.array([.24,.10])*wr[:,None]+np.array([.10,.10])*sm(-3,-9,V[:,1])[:,None]); out=np.zeros_like(V); J2={}
    for i,f in enumerate(FN):
        J=H.J[f]; N=[J[0]*P]; th=f=='thumb'
        for j in range(3): N.append(N[-1]+(J[j+1]-J[j])*S*fl[j]*(1. if not th else [.92,.98,1.02][j])*np.array([.82 if not th else .9,1,1]))
        N=np.array(N); J2[f]=N; best=np.full(len(V),1e9); c0=np.zeros_like(V); c1=np.zeros_like(V); uu=np.zeros(len(V)); jj=np.zeros(len(V),int)
        for j in range(3):
            d=J[j+1]-J[j]; l=np.linalg.norm(d); u=(V-J[j])@(d/l)/l; u=np.clip(u,-3 if j==0 else 0,1 if j<2 else 1.4); c=J[j]+u[:,None]*d; e=np.linalg.norm(V-c,axis=1); t=e<best; best[t]=e[t]; c0[t]=c[t]; c1[t]=(N[j]+u[:,None]*(N[j+1]-N[j]))[t]; uu[t]=u[t]; jj[t]=j
        k=kr*(1+.05*(jj==0))*(1-.05*(jj==2)); k=k*(1+puff*(np.sin(np.pi*np.clip(uu,0,1))**2-.45)*(jj<2)); q=c1+(V-c0)*S*k[:,None]; b=sm(-.2,2.3,H.dj[f][0]) if not th else sm(-1.6,1.5,H.dj[f][0]); out+=(Q*(1-b)[:,None]+q*b[:,None])*H.w[:,i:i+1]
    H.J=J2; H.V=out; 
    for _ in range(3): H.V=L@H.V
    N=normals(H.V,H.F); d=np.zeros(len(V))
    for f in FN[1:]: J=J2[f][0]; r=np.linalg.norm((H.V-J)*[1,1,.25],axis=1); d-=dimple*np.exp(-(r/.20)**2)*(N[:,2]<0) # えくぼ
    y=H.V[:,1]; d+=-.075*wrist*np.exp(-((y+.05+.10*np.sin(H.V[:,0]*2))/.10)**2)+wrist*(.05*np.exp(-((y-.45)/.35)**2)+.10*np.exp(-((y+.75)/.55)**2)); H.V=H.V+N*d[:,None]; H.prep(H.V); H.sc=S; return H
RB=dict(thumb=(.85,.24,.18)); RB.update({f:(.34,.20,.16) for f in FN[1:]})
def adult_finger(kind='female'):
    A=Hand(kind); V=A.pose(dict(index=(-4,3,10,7),middle=(62,0,82,45),ring=(74,0,88,50),pinky=(78,-4,85,48),thumb=(30,12,25,22,30))); J=A.pose_pts if 0 else None; return A,V
def place(A,V,at,ax,roll,s0=2.6): # 人さし指の先から s0 cm の点を at に、指の向きを ax に
    A2=A; Jr=A.J['index'].copy(); k=A.fid==1; h,_,_=A.chain(); 
    def c(s): q=V[k&(np.abs(h-s)<.25)]; return (q.min(0)+q.max(0))/2
    a,b=c(s0+1.1),c(max(.7,s0-1.2)); d=nz(b-a); N=normals(V,A.F); nail=nz(N[k&(h<1.2)&(h>.5)][:].mean(0)*0+np.cross(np.cross(d,np.array([0,0,-1.])),d)); X=d; Z=nail; Y=np.cross(Z,X); R0=np.stack([X,Y,Z]); x=nz(np.array(ax,float)); up=np.array([0,0,1.]); z=nz(up-x*(up@x)); y=np.cross(z,x); c_,s_=np.cos(roll),np.sin(roll); y,z=y*c_+z*s_,z*c_-y*s_; return (V-c(s0))@R0.T@np.stack([x,y,z])+np.array(at,float)
class Field: # 相手の表面からの距離(外が正)
    def __init__(s,V,F): s.V=V; s.N=normals(V,F); s.t=cKDTree(V)
    def d(s,P): _,i=s.t.query(P,k=4); return ((P[:,None]-s.V[i])*s.N[i]).sum(2).mean(1)
    def n(s,P): _,i=s.t.query(P,k=6); return nz(s.N[i].mean(1))
def tube(A,V): # 大人の指の中心線と太さ(先から 0.5〜8.5cm)
    k=A.lab==FN.index('index'); h,_,_=A.chain(); C=[]; 
    for s in np.arange(.45,7.2,.25): q=V[k&(np.abs(h-s)<.16)]; C.append(np.r_[(q.min(0)+q.max(0))/2*.5+q.mean(0)*.5,0])
    C=np.array(C); 
    for i,s in enumerate(np.arange(.45,7.2,.25)): q=V[k&(np.abs(h-s)<.16)]; t=nz(C[min(i+1,len(C)-1),:3]-C[max(i-1,0),:3]); o=q-C[i,:3]; o-=np.outer(o@t,t); C[i,3]=np.linalg.norm(o,axis=1).mean()
    return C
def joints(H,f,p): # 曲げたあとの関節の位置
    J=H.J[f].copy(); ax=H.ax[f]; ra=np.pi/180; one=lambda q,c,a,t: rotv(q,c,a,np.full(len(q),t*ra))
    if f=='thumb': J[3:]=one(J[3:],J[2],ax[2],p[4]); J[2:]=one(J[2:],H.J[f][1],ax[1],p[3]); O=H.J[f][0]; J=one(J,O,nz(H.J[f][1]-O),p[2]); J=one(J,O,np.array([0,0,-1.]),p[0]); J=one(J,O,np.array([0,-1.,0]),p[1])
    else: J[3:]=one(J[3:],J[2],ax[2],p[3]); J[2:]=one(J[2:],H.J[f][1],ax[1],p[2]); O=H.J[f][0]; J=one(J,O,np.array([0,0,1.]),p[1]); J=one(J,O,ax[0],p[0])
    return J
def wrap(H,C,P0,squeeze=.05,th={}): # C: tube の結果
    P={}; n=np.linspace(0,1,7)
    seg=[C[i,None]*(1-t)+C[i+1,None]*t for i in range(len(C)-1) for t in (0,.5)]; D=np.concatenate(seg); tr=cKDTree(D[:,:3])
    for f in FN:
        i=FN.index(f); hw=[]; rd=H.chain()[2]
        for j in range(3): k=(H.lab==i)&(H.dj[f][j]>0)&((H.dj[f][j+1]<0) if j<2 else True); hw.append(np.median(rd[k])*.97)
        a0=np.array(P0[f],float); lo,hi=(np.array([-10,0,-20,-10,-10.]),np.array([75,95,70,60,70.])) if f=='thumb' else (np.array([20,a0[1]-4,10,5.]),np.array([100,a0[1]+4,118,80.]))
        def cost(a):
            b=np.clip(a,lo,hi); J=joints(H,f,b); c=((a-b)**2).sum()*.02
            for j in range(1 if f=='thumb' else 0,3):
                q=J[j]+(J[j+1]-J[j])*n[:,None]; q=q[2:] if j==(1 if f=='thumb' else 0) else q; d,ix=tr.query(q); e=d-(D[ix,3]+hw[j]-squeeze); c+=(np.where(e<0,e*2.2,e*(.55 if j==(1 if f=='thumb' else 0) else 1.))**2).mean()*[.7,1,1.3][j]
            return c*100+(((b-a0)/(40 if f!='thumb' else 26))**2).sum()*(.10 if f!='thumb' else .5)
        r=min((minimize(cost,a0+s,method='Nelder-Mead',options=dict(maxiter=700,xatol=.1,fatol=1e-5)) for s in ((0,)*len(a0),(8,)*len(a0))),key=lambda r:r.fun); P[f]=tuple(np.round(np.clip(r.x,lo,hi),1).tolist()); print(f,P[f],'%.3f'%r.fun)
    return P
def thumb(H,target,avoid,a0=(38,42,10,45,5),w=1.,n=60,seed=0): # 親指の先を target へ。avoid: よける球(中心と半径)の表 [x,y,z,r]
    lo,hi=np.array([5,15,-8,-5,-8.]),np.array([62,80,40,58,55.]); tr=cKDTree(avoid[:,:3]); s=np.linspace(0,1,7)
    def cost(a):
        b=np.clip(a,lo,hi); J=joints(H,'thumb',b); c=((a-b)**2).sum()*.02+6*((J[3]-target)**2).sum()
        for j in (1,2): q=J[j]+(J[j+1]-J[j])*s[:,None]; q=q[3:] if j==1 else q; d=np.linalg.norm(q[:,None]-avoid[None,:,:3],axis=2)-avoid[None,:,3]-[.40,.36][j-1]; c+=w*9*(np.minimum(0,d.min(1)+.03)**2).mean()
        return c+(((b-np.array(a0))/45)**2).sum()*.03
    r=np.random.default_rng(seed); c=sorted(((cost(x),tuple(x)) for x in np.r_[[np.array(a0,float)],r.uniform(lo,hi,(n*8,5))]),key=lambda q:q[0])[:4]; b=min((minimize(cost,np.array(x),method='Nelder-Mead',options=dict(maxiter=900,xatol=.05,fatol=1e-6)) for _,x in c),key=lambda q:q.fun); print('親指',np.clip(b.x,lo,hi).round(1),'%.4f'%b.fun,'先',joints(H,'thumb',np.clip(b.x,lo,hi))[3].round(2),'目標',np.round(target,2)); return tuple(np.clip(b.x,lo,hi).tolist())
def balls(H,P,fs,r=.40): # 指を球の列で表す
    s=np.linspace(0,1,6); return np.concatenate([np.c_[J[j]+(J[j+1]-J[j])*s[:,None],np.full(6,r)] for f in fs for J in [joints(H,f,P[f])] for j in range(3)])
def contact(VA,FA,DA,VB,FB,DB,a=.62,it=3): # 触れた所をおたがいに少しへこませる
    for _ in range(it):
        TB=Field(VB,FB); d=TB.d(VA); m=np.where(d<0,-d,0)*(1-a); m=np.where(m>.35,0,m); u=TB.n(VA)*m[:,None]; 
        for _ in range(4): u=.5*u+.5*(DA@u)
        TA=Field(VA,FA); d=TA.d(VB); m=np.where(d<.0,-d,0)*a; m=np.where(m>.35,0,m); w=TA.n(VB)*m[:,None]
        for _ in range(4): w=.5*w+.5*(DB@w)
        VA=VA+u; VB=VB+w
    return VA,VB

def relax(H,V,n=90): # 親指の付け根のたるみ: 折れこんだ所をならす
    if not hasattr(H,'_rx'):
        d0=H.dj['thumb'][0]; w=H.w[:,0]; m=np.maximum(sm(.0,.12,w)*sm(1.,.80,w),sm(.9,.25,np.abs(d0))*(w>.3))
        for _ in range(4): m=.5*m+.5*(H.D@m)
        H._rx=(np.clip(m*1.25,0,1)*.6)[:,None]
    X=V.copy()
    for _ in range(n): X=X+(H.D@X-X)*H._rx
    return X
