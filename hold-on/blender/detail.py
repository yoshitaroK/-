"""細かい網目の上に、爪・関節のしわ・手のひらの線を刻む(システムの python3 + numba で動かす)"""
import numpy as np,numba as nb,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from hand import *; import hand as hd
@nb.njit(fastmath=True,parallel=True,cache=True)
def noise3(P,f,seed): # 値ノイズ -1..1
    n=len(P); o=np.empty(n,np.float32)
    def hs(a,b,c): h=(a*73856093)^(b*19349663)^(c*83492791)^(seed*2654435); h=(h^(h>>13))*1274126177; h=h^(h>>16); return ((h&0xffffff)/8388607.5)-1.
    for i in nb.prange(n):
        x=P[i,0]*f+1000.; y=P[i,1]*f+1000.; z=P[i,2]*f+1000.; a=int(np.floor(x)); b=int(np.floor(y)); c=int(np.floor(z)); u=x-a; v=y-b; w=z-c; u=u*u*(3-2*u); v=v*v*(3-2*v); w=w*w*(3-2*w); s=0.
        for d in range(2):
            for e in range(2):
                for g in range(2): s+=(u if d else 1-u)*(v if e else 1-v)*(w if g else 1-w)*hs(a+d,b+e,c+g)
        o[i]=s
    return o
def fbm(P,f,o=4,seed=0,g=.5):
    r=np.zeros(len(P),np.float32); a=1.; t=0.
    for k in range(o): r+=a*noise3(P,f*2.03**k,seed+k*17); t+=a; a*=g
    return r/t
@nb.njit(fastmath=True,parallel=True,cache=True)
def cell(P,f,seed): # 細胞もよう: 境目=0
    n=len(P); o=np.empty(n,np.float32)
    def h1(a,b,c,k): h=(a*73856093)^(b*19349663)^(c*83492791)^((seed+k)*2654435); h=(h^(h>>13))*1274126177; h=h^(h>>16); return (h&0xffffff)/16777215.
    for i in nb.prange(n):
        x=P[i,0]*f+1000.; y=P[i,1]*f+1000.; z=P[i,2]*f+1000.; a=int(np.floor(x)); b=int(np.floor(y)); c=int(np.floor(z)); d1=9.; d2=9.
        for u in range(-1,2):
            for v in range(-1,2):
                for w in range(-1,2):
                    A,B,C=a+u,b+v,c+w; dx=A+h1(A,B,C,1)-x; dy=B+h1(A,B,C,2)-y; dz=C+h1(A,B,C,3)-z; d=dx*dx+dy*dy+dz*dz
                    if d<d1: d2=d1; d1=d
                    elif d<d2: d2=d
        o[i]=np.sqrt(d2)-np.sqrt(d1)
    return o
def nrm(V,F):
    a=V[F]; q=np.cross(a[:,2]-a[:,0],a[:,3]-a[:,1]); i=F.ravel(); n=len(V); N=np.stack([np.bincount(i,np.repeat(q[:,k],4),n) for k in range(3)],1); return nz(N+1e-20)
hd.normals=nrm
def ccop(n,F): # Catmull-Clark を疎行列に
    m=len(F); e=np.sort(np.stack([F,np.roll(F,-1,1)],2).reshape(-1,2),1); key=e[:,0].astype(np.int64)*n+e[:,1]; uk,inv,cnt=np.unique(key,return_inverse=True,return_counts=True); inv=inv.reshape(-1); E=np.stack([uk//n,uk%n],1).astype(np.int64); k=len(E); fi=np.repeat(np.arange(m),4); o=np.ones
    Fm=sp.csr_matrix((o(4*m)/4,(fi,F.ravel())),(m,n)); Em=sp.csr_matrix((o(2*k)/2,(np.tile(np.arange(k),2),E.T.ravel())),(k,n)); bn=cnt==1; ef=sp.csr_matrix((o(4*m),(inv,fi)),(k,m)); In=sp.diags((~bn).astype(float)); Ep=In@(.5*Em+.25*(ef@Fm))+sp.diags(bn.astype(float))@Em
    vf=sp.csr_matrix((o(4*m),(F.ravel(),fi)),(n,m)); n0=np.asarray(vf.sum(1)).ravel(); N=np.maximum(n0,1); ve=sp.csr_matrix((o(2*k),(E.T.ravel(),np.tile(np.arange(k),2))),(n,k)); ne=np.maximum(np.asarray(ve.sum(1)).ravel(),1); Vp=sp.diags(1/N)@(sp.diags(1/N)@(vf@Fm)+sp.diags(2/ne)@(ve@Em)+sp.diags(np.where(n0==0,1.,N-3.))) # 面のない点は動かさない(前は細かくするたびに−2倍へ飛んでいた)
    Eb=E[bn]
    if len(Eb): A=sp.csr_matrix((o(2*len(Eb)),(np.r_[Eb[:,0],Eb[:,1]],np.r_[Eb[:,1],Eb[:,0]])),(n,n)); kb=np.asarray(A.sum(1)).ravel()>0; Vp=sp.diags((~kb).astype(float))@Vp+sp.diags(kb.astype(float))@(.75*sp.eye(n)+.125*A)
    ei=inv.reshape(m,4); G=np.stack([F,n+ei,np.repeat((n+k+np.arange(m))[:,None],4,1),n+np.roll(ei,1,1)],2).reshape(-1,4); M=sp.vstack([Vp,Ep,Fm]).tocsr().astype(np.float32); M.eliminate_zeros(); return M,G
@nb.njit(parallel=True,fastmath=True,cache=True)
def spm(ptr,ix,dat,X):
    n=len(ptr)-1; k=X.shape[1]; o=np.zeros((n,k),np.float32)
    for i in nb.prange(n):
        for j in range(ptr[i],ptr[i+1]):
            for c in range(k): o[i,c]+=dat[j]*X[ix[j],c]
    return o
@nb.njit(parallel=True,fastmath=True,cache=True)
def _nrm(V,F,ptr,ix):
    m=len(F); q=np.empty((m,3),np.float32); n=len(V); o=np.empty((n,3),np.float32)
    for i in nb.prange(m):
        a,b,c,d=F[i]; x0=V[c,0]-V[a,0]; x1=V[c,1]-V[a,1]; x2=V[c,2]-V[a,2]; y0=V[d,0]-V[b,0]; y1=V[d,1]-V[b,1]; y2=V[d,2]-V[b,2]; q[i,0]=x1*y2-x2*y1; q[i,1]=x2*y0-x0*y2; q[i,2]=x0*y1-x1*y0
    for i in nb.prange(n):
        a=b=c=0.
        for j in range(ptr[i],ptr[i+1]): f=ix[j]; a+=q[f,0]; b+=q[f,1]; c+=q[f,2]
        l=1/(np.sqrt(a*a+b*b+c*c)+1e-20); o[i,0]=a*l; o[i,1]=b*l; o[i,2]=c*l
    return o
class Dense: # 細かくした手。V=もとの形。しわや爪は「法線方向の量」として一度だけ計算し、pose() で曲げた形に当てはめる
    def __init__(s,H,lv,keep=None):
        F=H.F; s.keep=np.ones(len(H.V),bool) if keep is None else keep; ix=np.cumsum(s.keep)-1; F=ix[F[s.keep[F].all(1)]]; n=int(s.keep.sum()); s.M=[]
        for _ in range(lv): M,F=ccop(n,F); n=M.shape[0]; s.M.append((M.indptr.astype(np.int64),M.indices.astype(np.int64),M.data))
        s.F=F; o=np.argsort(F.ravel(),kind='stable'); s.fp=np.r_[0,np.cumsum(np.bincount(F.ravel(),minlength=n))]; s.fi=o//4
        D=s.up(np.concatenate([H.V,H.w]+[H.dj[f][j][:,None] for f in FN for j in range(3)],1)); s.V=D[:,:3]; s.lab=np.argmax(D[:,3:8],1); s.dj={f:[D[:,8+i*3+j] for j in range(3)] for i,f in enumerate(FN)}; s.J=H.J; s.ax=H.ax; s.sc=H.sc; s.h,s.ph,s.rd=Hand.chain(s); s.N0=s.nr(s.V); Nc=normals(H.V,H.F); 
        for _ in range(30): Nc=H.D@Nc
        s.Nz=s.up(nz(Nc))[:,2]; s.d=np.zeros(n); s.dz=np.zeros(n); s.ext=[]
        s.fw=np.zeros(n)
        for i,f in enumerate(FN): k=s.lab==i; s.fw[k]=sm(-.2*s.sc,.9*s.sc,s.dj[f][0 if f!='thumb' else 1][k])
    def up(s,X): # 粗い網目の値 → 細かい網目
        X=np.ascontiguousarray(X[s.keep],np.float32)
        for M in s.M: X=spm(*M,X)
        return X
    def nr(s,V): return _nrm(np.ascontiguousarray(V,np.float32),s.F,s.fp,s.fi)
    def pose(s,V): # 曲げた形(粗い網目)に、しわ・爪を当てはめる
        Q=s.up(V); Q=Q+s.nr(Q)*s.d[:,None].astype(np.float32); Q=Q+s.nr(Q)*s.dz[:,None].astype(np.float32)
        for k,al,up_,d,dr in s.ext: r=s.V[k]; q=Q[k]; U,_,Vt=np.linalg.svd((r-r.mean(0)).T.astype(float)@(q-q.mean(0))); R=U@np.diag([1,1,np.sign(np.linalg.det(U@Vt))])@Vt; Q[k]+=(al[:,None]*(d@R)+up_[:,None]*(dr@R)).astype(np.float32)
        return Q
    def push(s,d): s.d=s.d+d
    def wrinkles(s,dor=1.,pal=1.,seed=3): # 関節のしわ。dor: 甲側, pal: ひら側
        d=np.zeros(len(s.V)); S=s.sc; r=np.random.default_rng(seed); nn=fbm(s.V,2.2/S,3,seed)
        for i,f in enumerate(FN):
            k=np.where((s.lab==i)&(s.h<90))[0]
            for j in range(3):
                if f=='thumb' and j==0: continue
                u=s.dj[f][j][k]/S; a=s.ph[k]; near=np.abs(u)<1.4; kk=k[near]; u=u[near]; a=a[near]; n1=nn[kk]; ca=np.cos(a)
                D=sm(-.15,.45,ca)*dor; P=sm(.05,-.55,ca)*pal; x=a*.8; e=0
                # 甲: 関節のまわりの横じわ(楕円の輪のように並ぶ)
                for q in np.r_[np.linspace(-.62,.62,9 if j==1 else 6)]*(1. if j==1 else .72 if j==2 else 1.2):
                    q=q+r.normal(0,.03); c=q*(1+.35*x*x)+.10*n1*1.2+.035*np.sin(x*r.uniform(3,6)+r.uniform(0,6)); wd=r.uniform(.022,.038)*(1+.3*abs(q)); am=r.uniform(.5,1.)*np.exp(-(q/.62)**2)*(1. if j==1 else .7 if j==2 else .35); e=e-am*.036*np.exp(-np.abs((u-c)/wd)**1.5)*D
                e=e+.030*np.exp(-(u/.45)**2)*D*(j==1)
                # ひら: はっきりした折れ線
                for q,am in (((-.10,1.),(.13,.8),(.0,.35)) if j==1 else ((.02,1.),(.12,.4)) if j==2 else ((-.10,.9),(.10,.7))):
                    c=q+.06*n1+.05*x*x*np.sign(q); e=e-am*.055*np.exp(-np.abs((u-c)/.045)**1.3)*P
                d[kk]+=e*S
        s.cav=np.clip(-d/(.035*S),0,1); s.push(d*(s.fw*.7+.3)); return d
    def fine(s,am=.010,f=5.,relief=1.,prints=0.): # 肌理(きめ)を形として刻む
        S=s.sc; W=s.V+np.stack([noise3(s.V,3./S,91+k) for k in range(3)],1)*.05*S; d=am*(fbm(s.V,f/S,4,31)+.6*fbm(s.V*np.array([1,.35,1]),f*2.2/S,3,55)); c1=cell(W*np.array([1,.8,1]),11./S,5); c2=cell(W,27./S,9); s.net=np.minimum(1,c1/.16); d+=.0062*relief*(s.net-1)+.0026*relief*(np.minimum(1,c2/.2)-1)+.0012*relief*noise3(s.V,55./S,77); fk=sm(.15,.75,s.fw); pd=sm(.15,-.35,np.cos(s.ph))*fk+sm(-.05,.75,s.Nz)*(1-fk)
        if prints:
            e=np.zeros(len(s.V))
            for i,g in enumerate(FN): # 指紋: 先は渦、ほかは横すじ
                k=np.where((s.lab==i)&(s.h<90)&(pd>0))[0]; h=s.h[k]/S; x=s.ph[k]-np.pi*np.sign(s.ph[k]); x=x*.75; w=.10*noise3(s.V[k],1.6/S,13)+.03*noise3(s.V[k],5./S,14); core=np.hypot(x*1.15,(h-.95)*.85); ph=np.where(h<1.75,core+.10*x,h*.85+.18*x*x)+w; e[k]=np.sin(ph*2*np.pi/.048)
            d=d*(1-.65*pd*(prints>0))+e*.0030*prints*pd
        s.pd=pd; s.push(d*S)
    def nails(s,size,only=None,free=.05,wl=1.,ln=1.,lift=1.,fold_=1.):
        """爪。size: 指の太さの基準(cm)。mask(爪), nv(根元0→先1), nu(横) を返す"""
        n=len(s.V); mask=np.zeros(n); nv=np.zeros(n); nu=np.zeros(n); fold=np.zeros(n); G0=dict(thumb=1.25,index=1.,middle=1.04,ring=.98,pinky=.80)
        for f in (only or FN):
            i=FN.index(f); k=np.where((s.lab==i)&(s.dj[f][2]>-.1*s.sc))[0]; r=s.V[k]; J=s.J[f]; d=nz(J[3]-J[2]); sd_=s.ax[f][2]; dr=np.cross(sd_,d); ref=np.array([-.45,.1,-.9]) if f=='thumb' else np.array([0,0,-1.]); dr=dr*np.sign(dr@ref)
            g=G0[f]*size; o=J[3]; p=r-o; h=p@d; a=p@dr; b=p@sd_; top=h.max(); ph=np.arctan2(b,a); rr=np.hypot(a,b); R0=np.median(rr[(np.abs(ph)<.5)&(h<top-.5*g)&(h>top-1.3*g)]); x=ph*R0; y=h-(top-.07*g); W=.53*g*wl; L=1.10*g*ln; cr=.40*W
            qx=np.abs(x)-(W-cr); root=np.clip((-y-(L-.55*W))/(.55*W),0,1); wx=W*np.sqrt(np.clip(1-.80*root**2,0,1)); yy=np.abs(y+L/2)-L/2; s1=np.abs(x)-wx; sd=np.maximum(s1*(1-.35*root),yy); tipc=(np.abs(x)-(W-cr)>0)&(y+cr>0); sd=np.where(tipc,np.hypot(np.abs(x)-(W-cr),y+cr)-cr,sd)
            on=(np.abs(ph)<1.75); t=sm(-.20*g,-.42*g,y); out=t*.050*fold_*np.exp(-((sd/g-.045)/.055)**2)-(1-t)*.030*np.exp(-(np.maximum(sd,0)/g/.07)**2); z=-sd/g; ins=(t*.018*fold_)*(1-sm(0,.04,z))+(-.034*fold_*t)*sm(0,.04,z)+(.034*fold_*t+.016)*sm(.05,.34,z); dz=np.where(sd>0,out,ins)*g*on
            m=sm(.0,.022,z)*on; s.dz[k]+=dz; s.d[k]*=1-.92*m
            # 先の白い部分を少し前へ伸ばす
            e=sm(-.34*g,0,y)*np.where(sd<0,1,np.exp(-(sd/(.035*g))**2))*on*(np.abs(ph)<1.2); u=e>1e-3; s.ext.append((k[u],free*g*e[u],.030*g*lift*e[u],d,dr))
            mask[k]=np.maximum(mask[k],m); nv[k]=np.where(m>0,np.clip((y+L)/L,0,1.2),nv[k]); nu[k]=np.where(m>0,x/W,nu[k]); fold[k]=np.maximum(fold[k],np.exp(-((sd/g-.05)/.07)**2)*on*t)
        s.mask,s.nv,s.nu,s.fold=mask,nv,nu,fold; return s
    def tones(s): # 色むら用
        jp=np.zeros(len(s.V)); S=s.sc
        for i,f in enumerate(FN):
            for j in range(3): k=(s.lab==i)&(np.linalg.norm(s.V-s.J[f][j],axis=1)<5*S); jp[k]=np.maximum(jp[k],np.exp(-(s.dj[f][j][k]/(.75*S))**2)*(1 if j else .75))
        return dict(rest=s.V.astype(np.float32),jp=jp.astype(np.float32),tp=np.exp(-s.h/(1.1*S)).astype(np.float32),dor=np.where(s.h<90,np.cos(s.ph),np.sign(-s.N0[:,2])).astype(np.float32),nm=s.mask.astype(np.float32),nv=s.nv.astype(np.float32),nu=s.nu.astype(np.float32),fo=s.fold.astype(np.float32),fw=s.fw.astype(np.float32))
def unnail(H,V,only,g=1.,it=60): # もとの彫りの爪をならす
    w=np.zeros(len(V))
    for f in only: i=FN.index(f); w=np.maximum(w,(H.lab==i)*sm(-.1,.35,H.dj[f][2])*sm(-.2,.3,np.cos(H.chain()[1])))
    for M in (H.V,V):
        for _ in range(it): M1=.5*M+.5*(H.D@M); M2=M1+.5*(M1-(.5*M1+.5*(H.D@M1))); M+= (M2-M)*w[:,None]
    H.prep(H.V); return V

def paint(s,tone,red,palm,nail,mottle=1.,spots=0.,edge=.35,rough=.42,rsd=0): # 頂点ごとの色・つや
    S=s.sc; T=s.tones(); jp,tp=T['jp'],T['tp']; C=lambda c:np.array(c)[None]; big=fbm(s.V,1.0/S,3,101+rsd); mid=fbm(s.V,4.2/S,4,103+rsd); fin=fbm(s.V,15./S,3,107+rsd); pd=s.pd[:,None]
    c=C(tone)*(1-pd)+C(palm)*pd; r=np.clip(.40*jp+.45*tp+mottle*(.55*big+.32*mid)+.25*s.cav,0,1)[:,None]; c=c*(1-r)+C(red)*r; c=c*(1+.16*fin[:,None]+.10*mid[:,None]); c=c*(1-.30*s.cav[:,None]*np.array([.6,1,1.1])); c=c*(1-.10*(1-s.net)[:,None]*(1-pd)); 
    if spots: v=cell(s.V,3.1/S,201); w=noise3(s.V,1.3/S,203); q=sm(.55,.95,noise3(s.V,9./S,205))*sm(.1,.6,w)*spots; c=c*(1-q[:,None]*np.array([.35,.45,.5]))
    c=c*(1-.18*s.fold[:,None]*np.array([.3,1,1])); nv=s.nv; n0=C(nail); lun=np.exp(-((nv-.02)/.17)**2)[:,None]*(np.abs(s.nu)<.75)[:,None]; tipw=sm(.90,.955,nv)[:,None]*edge; n=n0*(1+lun*np.array([.10,.30,.36])); n=n*(1-tipw)+C((.70,.58,.48))*tipw; n=n*(1+.05*fbm(np.c_[s.nu*4,s.nv*.4,s.nu*0],3.,2,7))[:,None]; m=s.mask[:,None]; c=c*(1-m)+n*m
    ro=np.clip(rough+.10*fin+.06*mid-.05*pd[:,0]+.05*(1-s.net),.2,.8)*(1-s.mask)+.27*s.mask; return dict(col=np.c_[np.clip(c,0,.95),np.ones(len(c))].astype(np.float32),ro=ro.astype(np.float32),nm=s.mask.astype(np.float32),fz=(np.clip(1.-3*s.mask-.9*tp-1.4*s.pd,0,1)).astype(np.float32))
