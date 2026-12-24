"""毛皮の場面の下ごしらえ: 祖先の子の手、母の体の毛、にぎった毛の束。単位 cm(手の座標)"""
import sys,os,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import grip as G,hands as hs; from detail import *
HB=hd.B; CA=HB+os.environ.get('FB','fur_base')+'.pkl'; TA=dict(tone=(.085,.058,.047),red=(.115,.062,.048),palm=(.17,.108,.085),nail=(.12,.088,.07),mottle=.7,spots=.3,edge=.25,rough=.44)
from fur_const import EC,ER # 母の胸〜脇(だ円体)
def base():
    if os.path.exists(CA): return pickle.load(open(CA,'rb'))
    H=G.chubby(Hand('female'),S=.36,fl=(1.16,1.14,1.05),kr=1.16,palm=(1.0,1.08,1.18),puff=.06,smooth_it=9,dimple=0.); M=np.array([H.J[f][0] for f in FN[1:]]); ax=nz(M[3]-M[0]); mid=M.mean(0); c=mid+np.array([0,-.02,1.02]); s=np.linspace(-4,4,33)[:,None]; C=np.c_[c+ax*s,np.full(33,.50)]; P=G.wrap(H,C,dict(index=(66,float(os.environ.get('S1',-6)),70,40),middle=(68,float(os.environ.get('S2',-1)),72,42),ring=(68,float(os.environ.get('S3',4)),72,42),pinky=(66,float(os.environ.get('S4',10)),68,40),thumb=(18,52,30,16,24)),squeeze=.06); i=np.argmin(np.abs(C[:,0]+.9)); tg=C[i,:3]+nz(np.array([0,-.5,.85]))*.92; P['thumb']=G.thumb(H,tg,C,a0=(38,42,10,40,10)); pickle.dump((H,P,c,ax),open(CA,'wb')); return H,P,c,ax
def surf(d): d=nz(d); return EC+d/np.linalg.norm(d/ER,axis=-1,keepdims=True)
def nrmE(p): return nz((p-EC)/ER**2)
def fur(seed=1,n=95000,K=15,pull=1.,T=0.): # 母の毛。pull: にぎった所へ引かれる強さ、T: 風の位相
    H,P,c,ax=base(); r=np.random.default_rng(seed); d=nz(r.normal(size=(n*3,3))); d=d[(d[:,0]>-.25)&(d[:,2]>-.55)][:n]; p=surf(d); N=nrmE(p); n=len(p); q0=surf((c-ax*4.2-EC)[None])[0]; print('根元の中心',q0.round(2),'本数',n)
    g=np.array([.10,-1.,.05]); t=nz(g-N*(N@g)[:,None]); L=r.uniform(3.6,6.0,n)*(1+.18*noise3(p,.35,3)); s=np.linspace(0,1,K); lift=np.radians(33+9*noise3(p,.8,5)+r.normal(0,5,n)); D0=N*np.sin(lift)[:,None]+t*np.cos(lift)[:,None]
    X=p[:,None]+D0[:,None]*(L[:,None]*s)[...,None]+(-N*.30+g*.34)[:,None]*(L[:,None]*s**2.2)[...,None]*.5 # 立ち上がってから垂れる
    # 毛束: 近い中心へ寄る
    nc=n//46; ci=r.choice(n,nc,replace=False); tr=cKDTree(p[ci]); _,k=tr.query(p); ck=ci[k]; w=(.62+.2*noise3(p,1.1,9))[:,None]*s[None]**1.15; X=X+(X[ck]+(p-p[ck])[:,None]*.35-X)*w[...,None]
    cv=np.stack([noise3(X.reshape(-1,3)*1.,.55,20+a).reshape(n,K)+.4*noise3(X.reshape(-1,3),1.7,30+a).reshape(n,K) for a in range(3)],-1); X=X+cv*(.42*s**1.3)[None,:,None]
    X=X+np.array([.30,.05,.12])*(.35*np.sin(T+p[:,0]*.25+p[:,1]*.18)+.12*np.sin(2.3*T+p[:,1]*.5))[:,None,None]*(s**1.8)[None,:,None]
    # にぎられた束
    e=np.linalg.norm(p-q0,axis=1); gr=np.where(e<1.75)[0]; m=len(gr); a=r.uniform(0,6.283,m); rr=.40*np.sqrt(r.random(m)); y=nz(np.cross(ax,[0,0,1.])); z=np.cross(ax,y); off=y*(rr*np.cos(a))[:,None]+z*(rr*np.sin(a))[:,None]; Kg=30; o=np.empty((m,Kg,3)); u=np.linspace(0,1,Kg)
    A=p[gr]; ta=nz(c-ax*2.-A)*1.2; E1=c-ax*1.75+off*1.15; E2=c+ax*1.45+off*1.05; ln=r.gamma(3.,.42,m)+.25; tip=E2+ax*(ln*r.uniform(.45,.95,m))[:,None]+off*(.6+1.1*ln)[:,None]+np.array([0,-1.,.16])*(.42*ln**1.55)[:,None]+r.normal(0,.12,(m,3))*ln[:,None]; sg=np.minimum((u*3).astype(int),2); v=u*3-sg
    def bez(a,b,c_,d,v): return a*(1-v)**3+3*b*v*(1-v)**2+3*c_*v*v*(1-v)+d*v**3
    for j in range(Kg):
        if sg[j]==0: o[:,j]=bez(A,A+N[gr]*.5+ta*.8,E1-ax*.9+off*.6,E1,v[j])
        elif sg[j]==1: o[:,j]=E1+(E2-E1)*v[j]
        else: o[:,j]=bez(E2,E2+ax*.8+off*.5,(E2+tip)/2+ax*.5,tip,v[j])
    o+=np.stack([noise3(o.reshape(-1,3),.9,50+a_).reshape(m,Kg) for a_ in range(3)],-1)*(.05+.28*np.maximum(0,u-.67)*3)[None,:,None]*np.minimum(1,np.abs(u-.5)*3)[None,:,None]
    nb_=(e>=1.75)&(e<6); f=(np.exp(-((e-1.75)/1.7)**2)*.62*pull)[nb_][:,None]*s[None]**1.2; X[nb_]+= (c-ax*1.9-X[nb_])*f[...,None]
    keep=np.ones(n,bool); keep[gr]=False; return X[keep].astype(np.float32),o.astype(np.float32)
def build(out,lv=3,T=0.):
    H,P,c,ax=base(); V=H.pose(P,r=G.RB); S=Dense(H,lv,H.V[:,1]>-5.2 if lv>2 else H.V[:,1]>-8); S.wrinkles(1.7,1.5,7); S.fine(.012,5.,1.5); S.nails(.40,free=.05,wl=.90,ln=.95); col=paint(S,**TA); Q=S.pose(V); X,o=fur(T=T); h=dict(V=Q,F=S.F.astype(np.int32),V0=S.V,**col); sel=np.where(S.h<90,np.clip(S.dor if hasattr(S,'dor') else np.cos(S.ph),0,1)*sm(.95,.45,S.fw),1.)*np.where(S.V[:,1]>.6,np.clip(-S.N0[:,2]*1.6,0,1),1.)*(1-S.mask); np.savez(out,**{'h_'+k:v for k,v in h.items()},h_sel=np.clip(sel,0,1).astype(np.float32),fur=X,tuft=o)
if __name__=='__main__':
    import time; t=time.time(); build(sys.argv[1],int(sys.argv[2])); print('毛の下ごしらえ %.1f秒'%(time.time()-t))
