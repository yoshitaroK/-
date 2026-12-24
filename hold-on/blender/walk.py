"""歩く人: 足どりの計算と、1周期ぶんの形。python3 walk.py 名前 out.npz 位相の番号
mud: 幼い子を腰に抱いて歩く人(1周期1.5秒)  ash: 背の高い影と小さな影(1周期 4秒=高い方2回, 小さい方3回)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from people import *; from chain import merge,mute
def gait(p,VT,q=1.,duty=.62,lift=.09): # 足首の位置(体から見た前後, 高さ)と、足の傾き
    p=p%1.; a=.5*duty*VT
    if p<duty: u=p/duty; x=a*(1-2*u); h=.075*q+.11*q*sm(.72,1.,u)**1.3; r=18*(1-sm(0,.16,u))-46*sm(.70,1.,u)
    else: u=(p-duty)/(1-duty); e=u*u*(3-2*u); x=-a+2*a*e; h=.075*q+.11*q*(1-u)**2+lift*q*np.sin(np.pi*u)**1.2; r=-46*(1-sm(0,.55,u))+18*sm(.45,1.,u)
    return x,h,r
def walker(spec,phase,VT,turn=90.,x=0.,y=0.,crouch=.0,lean=4.,arm=22.,hands=(None,None),A={},wind=(0,0),t=0.,hipw=1.,ikx={},abd=6.): # turn=90 で +X へ歩く
    f=Fig(**spec); b,P=f.frame(); q,zm=f.scale(); c,s=np.cos(np.radians(turn-90)),np.sin(np.radians(turn-90)); fw=np.array([c,s,0]); lf=np.array([-s,c,0]); jp=b.J['pelvis'][0]; b.pose({},P); hz=(b.O['thighL'][2]-zm)*q; leg=(np.linalg.norm(b.J['thighL'][1]-b.J['thighL'][0])*P.get('thigh',(1,1))[0]+np.linalg.norm(b.J['shinL'][1]-b.J['shinL'][0])*P.get('shin',(1,1))[0])*q; bob=np.cos(4*np.pi*(phase-.31)); root=np.array([x,y,(jp[2]-zm)*q-crouch*q-.022*q+.016*q*bob])
    sw=np.sin(2*np.pi*(phase-.02)); ik={}; A0=dict(pelvis=(0,2.5*sw,5*np.cos(2*np.pi*phase)),spine=(lean,0,-4*np.cos(2*np.pi*phase)),chest=(lean*.6,0,-5*np.cos(2*np.pi*phase)),neck=(-lean*.6,0,2*np.cos(2*np.pi*phase)),head=(-lean*.5+f.k['nod'],0,f.k['look']))
    for sd,off,sg in (('L',0.,1),('R',.5,-1)): u,h,r=gait(phase+off,VT,q); w=b.J['foot'+sd][0][0]*.62*q*hipw; ik['thigh'+sd]=(np.array([x,y,0])+fw*(u+.03*q)+lf*w+np.array([0,0,h]),fw*1.+np.array([0,0,.2])); A0['foot'+sd]=(-r,0,0)
    for sd,off,sg in (('L',.5,1),('R',0.,-1)): v=np.cos(2*np.pi*(phase+off)); A0['arm'+sd]=(-arm*v+4,-sg*abd,0); A0['fore'+sd]=(-16-10*max(0,v),0,0)
    ik.update(ikx); A0.update(A); return f,f.build(x,y,0.,hands=hands,turn=turn,t=t,wind=wind,A=A0,ik=ik,at=root),root
MUM=dict(kind='female',h=1.58,dress='hide',col=(.15,.09,.05),skin=SKIN[1],hair='braid',look=8,nod=4,seed=7,tight=1); TOT=dict(kind='female',h=.80,kid=1.,dress='wrap',col=(.15,.085,.055),col2=(.15,.085,.055),skin=SKIN[1],hair='short',look=0,nod=0,seed=8)
TALL=dict(kind='female',h=1.42,aus=1.,dress='fur',col=(.05,.032,.022),skin=(.060,.036,.026),hair='shaved',hc=(.045,.028,.020),thick=1.04,seed=4,look=-10,nod=7); SMALL=dict(TALL,h=.94,kid=.55,seed=5,look=12,nod=-8,thick=1.)
def bundle(v,b,col,seed=3,nt=70,nf=120): # 子をくるむ皮: 体を包む形を少しふくらませ、しわを寄せる。頭だけ出る
    from scipy.spatial import ConvexHull; from scipy.ndimage import gaussian_filter; from noise import fold; P=v[:len(b.V)]; W=b.W; m=(wsum(W,'spine','chest','pelvis','thigh')+.9*wsum(W,'shin')+.75*wsum(W,'clav')+.8*wsum(W,'arm')*(0))>.60; B=P[m]; c=B.mean(0); a=P[wsum(W,'neck')>.5].mean(0)-c; a/=np.linalg.norm(a); e1=np.cross(a,(0,0,1.)) if abs(a[2])<.9 else np.cross(a,(0,1.,0)); e1/=np.linalg.norm(e1); e2=np.cross(a,e1)
    E=ConvexHull(B).equations; th=np.linspace(np.radians(20),np.pi-.02,nt); ph=np.linspace(0,2*np.pi,nf,endpoint=False); T,F_=np.meshgrid(th,ph,indexing='ij'); d=(np.sin(T)*np.cos(F_))[...,None]*e1+(np.sin(T)*np.sin(F_))[...,None]*e2+np.cos(T)[...,None]*a; dn=d@E[:,:3].T; h=-(E[:,:3]@c+E[:,3]); R=np.where(dn>1e-4,h/np.maximum(dn,1e-4),9.).min(-1); R=gaussian_filter(R,(1.6,1.6),mode=('nearest','wrap')); f=fold(np.c_[d.reshape(-1,3)*np.array([2.6,2.6,1.5])+seed]).reshape(R.shape); R=R+.012+.010*f+.007*np.exp(-((T-th[0])/.16)**2); V=(c+d*R[...,None]).reshape(-1,3); q=np.arange(nt*nf).reshape(nt,nf); Q=np.stack([q[:-1],q[1:],np.roll(q,-1,1)[1:],np.roll(q,-1,1)[:-1]],-1).reshape(-1,4); return (V,Q,np.c_[np.tile(col,(len(V),1)),np.zeros(len(V)),np.full(len(V),4.)]),c
def strap(v,p0,p1,bk,col,w=.045,nu=64,nv=11,up=.011): # 背中をななめに渡る帯
    from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter; bk=np.array(bk,float)/np.linalg.norm(bk); ax=np.array(p1)-p0; ax=ax-bk*(ax@bk); L=np.linalg.norm(ax); ax/=L; pr=np.cross(ax,bk); Q=v-p0; T=cKDTree(np.c_[Q@ax,Q@pr]); D=Q@bk; U=np.linspace(0,L,nu); S=np.linspace(-w,w,nv); Z=np.full((nu,nv),np.nan)
    for i,a in enumerate(U):
        for j,b in enumerate(S): k=T.query_ball_point((a,b),.026); Z[i,j]=D[k].max() if k else np.nan
    for j in range(nv): z=Z[:,j]; ok=~np.isnan(z); Z[:,j]=np.interp(U,U[ok],z[ok])
    Z=gaussian_filter(np.maximum(Z,gaussian_filter(Z,(3,2))),(2.,1.))+up+.004*np.cos(np.linspace(-1.5,1.5,nv))+.0025*np.sin(np.linspace(0,9,nv))[None]*np.sin(np.linspace(0,7,nu))[:,None]; Z=Z-(.075*np.clip((U-L+.085)/.085,0,1)**2.2)[:,None]; V=(p0+ax*U[:,None,None]+pr*S[None,:,None]+bk*Z[...,None]).reshape(-1,3); q=np.arange(nu*nv).reshape(nu,nv); F=np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4); return V,F,np.c_[np.tile(col,(len(V),1)),np.zeros(len(V)),np.full(len(V),4.)]
def frame(name,i):
    if name=='mud': # 右の腰に子を抱く
        ph=i/36; turn=90+62.; fw=np.array([np.cos(np.radians(62)),np.sin(np.radians(62)),0]); rt=np.array([fw[1],-fw[0],0]); root=walker(dict(MUM),ph,1.9,turn,lean=6.,arm=20.,hipw=.6,wind=(.02,.0),t=.3)[2]
        c=root+rt*.215+fw*.02+np.array([0,0,.130]); face=np.degrees(np.arctan2(-rt[1],-rt[0]))+90; g=Fig(**TOT); A=dict(spine=(8,0,0),chest=(10,0,0),neck=(6,0,0),head=(16,10,30),thighL=(-74,-34,0),thighR=(-74,34,0),shinL=(66,0,0),shinR=(66,0,0),footL=(24,0,0),footR=(24,0,0),armL=(-96,14,0),armR=(-62,-16,0),foreL=(-30,0,0),foreR=(-46,0,0)); K=g.build(0,0,0,turn=face,A=A,at=c,t=0.)
        sup=c-np.array([0,0,.075])+rt*.105-fw*.055; M=walker(dict(MUM),ph,1.9,turn,lean=6.,arm=20.,hipw=.6,wind=(.02,.0),t=.3,abd=-3.,ikx=dict(armR=(sup,rt*.75-fw*.45-np.array([0,0,.35])))); fm=M[0]; M=M[1]; cb=(.27,.175,.105); Bn,cc=bundle(K[0],g.b,cb); tor=wsum(fm.b.W,'pelvis','spine','chest','clav')>.55; sh_=fm.b.O['neck']*.42+fm.b.O['armL']*.58+np.array([0,0,.030]); St=strap(M[0][:len(tor)][tor],cc+np.array([0,0,.02]),sh_,-fw,cb); Z=[M]+[(v,f,np.c_[q[:,:4],np.where(q[:,4]==4,0,q[:,4])]) for v,f,q in (K,)]+[(v,f,q) for v,f,q in (Bn,St)]; return Z
    if name=='ash':
        s=i/24.; p1=s/2.; p2=(s-.25)/1.3333; v=.50
        x2=.30+.02*np.sin(2*np.pi*p1); y2=-.42; f1=Fig(**TALL); S1,S2=shoulder(f1),shoulder(Fig(**SMALL)); M=np.array([.17+.015*np.sin(2*np.pi*p1),-.235,.60+.010*np.sin(4*np.pi*p1)])
        A1=walker(dict(TALL),p1,v*2.,90.,0.,0.,crouch=.020,lean=8.,arm=16.,hipw=.6,hands=(None,M))[1]; A2=walker(dict(SMALL),p2,v*1.3333,90.,x2,y2,crouch=.012,lean=7.,arm=18.,hipw=.6,hands=(M,None))[1]; return [A1,A2]
if __name__=='__main__':
    n,o=sys.argv[1:3]; V,F,C=[],[],[]; idx=[int(a) for a in sys.argv[3].split(',')]; D={}
    for i in idx: v,f,c=merge(frame(n,i)); D.update({f'V{i}':v}); D['F']=f; D['C']=np.c_[mute(c,.7,.7)[:,:3],c[:,3]].astype(np.float32); D['T']=c[:,4]
    np.savez(o,idx=idx,**D); print(n,len(idx),len(v))
