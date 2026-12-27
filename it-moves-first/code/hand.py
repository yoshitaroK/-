"""手: Blender Studio の Human Base Meshes(CC0)の左手に関節を付け、曲げる・体形を変える(新生児、毛のある祖先)。単位 cm
座標: 手首=原点, 指先=+Y, 手のひら=+Z, 親指=-X"""
import numpy as np,scipy.sparse as sp,os; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
B=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/'
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def nz(v): return v/np.linalg.norm(v,axis=-1,keepdims=True)
def rotv(p,c,ax,an): # 点ごとに違う角度で、軸 ax のまわりに回す
    q=p-c; ca=np.cos(an)[:,None]; sa=np.sin(an)[:,None]; return c+q*ca+np.cross(ax,q)*sa+ax*(q@ax)[:,None]*(1-ca)
def cc(D,F): # Catmull-Clark(境界は折れ線の中点則)
    n=len(D); m=len(F); fp=D[F].mean(1); e=np.sort(np.stack([F,np.roll(F,-1,1)],2).reshape(-1,2),1); E,inv,cnt=np.unique(e,axis=0,return_inverse=True,return_counts=True); inv=inv.reshape(-1); k=len(E); fi=np.repeat(np.arange(m),4)
    ef=sp.csr_matrix((np.ones(4*m),(inv,fi)),(k,m)); mid=D[E].mean(1); bn=cnt==1; ep=np.where(bn[:,None],mid,(D[E].sum(1)+ef@fp)/4)
    vf=sp.csr_matrix((np.ones(4*m),(F.ravel(),fi)),(n,m)); val=np.asarray(vf.sum(1)).ravel(); ve=sp.csr_matrix((np.ones(2*k),(E.T.ravel(),np.tile(np.arange(k),2))),(n,k)); ne=np.asarray(ve.sum(1)).ravel(); N=np.maximum(val,1)[:,None]; vp=(vf@fp/N+2*(ve@mid)/np.maximum(ne,1)[:,None]+(N-3)*D)/N
    Eb=E[bn]; 
    if len(Eb): A=sp.csr_matrix((np.ones(2*len(Eb)),(np.r_[Eb[:,0],Eb[:,1]],np.r_[Eb[:,1],Eb[:,0]])),(n,n)); kb=np.asarray(A.sum(1)).ravel()>0; vp[kb]=.75*D[kb]+.125*(A@D)[kb]
    a=np.arange(4*m).reshape(m,4); ei=inv.reshape(m,4); G=np.stack([F,n+ei,np.repeat((n+k+np.arange(m))[:,None],4,1),n+np.roll(ei,1,1)],2).reshape(-1,4); return np.concatenate([vp,ep,fp]),G
def adj(n,F): e=np.concatenate([np.stack([F[:,i],F[:,(i+1)%F.shape[1]]],1) for i in range(F.shape[1])]); A=sp.csr_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)); A.data[:]=1; return A
def normals(V,F): 
    a=V[F]; q=np.cross(a[:,2]-a[:,0],a[:,3]-a[:,1]) if F.shape[1]==4 else np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); N=np.zeros_like(V); [np.add.at(N,F[:,i],q) for i in range(F.shape[1])]; return nz(N+1e-12)
# 関節のおおよその位置(方眼から読んだ値)。指: 付け根, 第2関節, 第1関節, 先。親指: 手首側, 付け根, 関節, 先
J0=dict(thumb=[(-2.7,2.2,.3),(-6.2,5.7,.1),(-8.3,7.9,0),(-9.95,9.7,0)],index=[(-4.05,10.,-1.6),(-5.05,14.2,-2.4),(-5.75,16.6,-2.1),(-6.35,18.3,-1.8)],middle=[(-1.95,10.4,-1.7),(-2.15,15.2,-1.9),(-2.65,17.9,-1.5),(-3.0,20.0,-1.2)],ring=[(.35,10.1,-1.3),(.45,14.7,-1.1),(.05,17.2,-.5),(-.25,19.3,-.1)],pinky=[(2.55,9.4,-.6),(3.45,13.1,-.1),(3.65,15.1,.5),(3.85,16.9,.9)])
FN=list(J0)
class Hand:
    def __init__(s,kind='female',sub=0):
        d=np.load(B+f'arm_{kind}.npz'); V=d['V'].astype(float); F=d['F'].astype(int); n=len(V); A=adj(n,F); s.J={k:np.array(v,float) for k,v in J0.items()}
        if kind=='male': s.J={k:v*[1.02,.955,1.] for k,v in s.J.items()}
        # 指ごとに切り離して、断面の重心へ関節を寄せる
        k=(V[:,1]>12.9)|((V[:,0]<-6.9)&(V[:,1]>5.2)&(V[:,1]<11.5)); c,l=connected_components(A[k][:,k]); L=np.full(n,-1); idx=np.where(k)[0]
        for q in range(c):
            g=idx[l==q]
            if len(g)<200: continue
            m=V[g].mean(0); L[g]=int(np.argmin([min(np.linalg.norm(m-(p[i]*(1-t)+p[i+1]*t)) for i in range(3) for t in (0,.5,1)) for p in s.J.values()]))
        for i,f in enumerate(FN):
            P=V[L==i]; J=s.J[f]; tip=P[np.argmax((P-J[0])@nz(J[3]-J[0]))]; J[3]=tip
            for _ in range(4):
                for j in (1,2):
                    t=nz(J[j+1]-J[j-1]); q=P[np.abs((P-J[j])@t)<.22]
                    if len(q)>20: a=(q.min(0)+q.max(0))/2*.3+q.mean(0)*.7; J[j]=a-t*((a-J[j])@t)
            t=nz(J[3]-J[2]); q=P[np.abs((P-J[3])@t+.55)<.2]; J[3]=q.mean(0)+t*.55
        lab=np.argmin(np.stack([np.min([np.linalg.norm(V-(np.array([0,0,-.4])*(1-t)+J[0]*t if i<0 else J[i]*(1-t)+J[i+1]*t),axis=1) for i in (-1,0,1,2) for t in (0,.25,.5,.75,1)],0) for J in s.J.values()]),0); w=np.eye(5)[np.where(L>=0,L,lab)]; fx=L>=0; D=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
        for _ in range(60): w=.4*w+.6*(D@w); w[fx]=np.eye(5)[L[fx]]
        s.V=V; s.F=F; s.w=w; s.lab=np.argmax(w,1); s.fid=L; s.D=D; s.prep(V)
        # 曲げる軸: 手のひら側へ
        for _ in range(sub): s.subdivide()
    def prep(s,V):
        s.ax={}; s.dj={}
        for i,f in enumerate(FN):
            J=s.J[f]; d=[nz(J[0]-(np.array([-.6,1.,.1]) if f=='thumb' else np.array([J[0][0]*.35,1.5,-.6]))),nz(J[1]-J[0]),nz(J[2]-J[1]),nz(J[3]-J[2])]; pn=nz(np.array([.45,-.1,.9])) if f=='thumb' else np.array([0,0,1.])
            s.ax[f]=[nz(np.cross(d[j+1],pn)) for j in range(3)]; s.dj[f]=[(V-J[j])@nz(d[j]+d[j+1]) for j in range(3)]
        s.V=V
    def subdivide(s):
        n=len(s.V); D=np.concatenate([s.V,s.w]+[s.dj[f][j][:,None] for f in FN for j in range(3)]+([s.at] if hasattr(s,'at') else []),1); D,F=cc(D,s.F); s.F=F; s.V=D[:,:3]; s.w=D[:,3:8]; k=8
        for f in FN:
            for j in range(3): s.dj[f][j]=D[:,k]; k+=1
        if hasattr(s,'at'): s.at=D[:,k:]
        s.lab=np.argmax(s.w,1)
    def pose(s,P,V=None,r=None): # P: 指→(付け根の曲げ, 開き, 第2, 第1) 度。親指→(寄せ, 起こし, ひねり, 付け根, 関節)
        V=s.V if V is None else V; out=np.zeros_like(V); R=dict(thumb=(1.5,.75,.6)) if r is None else r; ra=np.pi/180
        for i,f in enumerate(FN):
            q=V.copy(); J=s.J[f]; ax=s.ax[f]; p=P.get(f,(0,)*5); rr=R.get(f,(1.05,.62,.5)); a=[sm(-rr[j],rr[j],s.dj[f][j]) for j in range(3)]
            if f=='thumb':
                q=rotv(q,J[2],ax[2],a[2]*p[4]*ra); q=rotv(q,J[1],ax[1],a[1]*p[3]*ra); q=rotv(q,J[0],nz(J[1]-J[0]),a[0]*p[2]*ra); q=rotv(q,J[0],np.array([0,0,-1.]),a[0]*p[0]*ra); q=rotv(q,J[0],np.array([0,-1.,0]),a[0]*p[1]*ra)
            else: q=rotv(q,J[2],ax[2],a[2]*p[3]*ra); q=rotv(q,J[1],ax[1],a[1]*p[2]*ra); q=rotv(q,J[0],np.array([0,0,1.]),a[0]*p[1]*ra); q=rotv(q,J[0],ax[0],a[0]*p[0]*ra)
            out+=q*s.w[:,i:i+1]
        return out
    def chain(s,V=None): # 指ごとの座標: 先端からの距離 h, 断面での向き(手の甲=0)
        V=s.V if V is None else V; h=np.full(len(V),99.); ph=np.zeros(len(V)); rd=np.zeros(len(V))
        for i,f in enumerate(FN):
            k=np.where(s.lab==i)[0]; J=s.J[f]; q=V[k]; L=0; best=np.full(len(k),1e9)
            for j in (2,1,0):
                d=J[j+1]-J[j]; l=np.linalg.norm(d); d=d/l; u=(q-J[j])@d; lo=-1e9 if j==0 else 0; c=J[j]+np.clip(u,0,l if j<2 else l+9)[:,None]*d; e=np.linalg.norm(q-c,axis=1); t=e<best; side=s.ax[f][j]; dor=np.cross(side,d); dor=dor*np.sign(-dor[2] if f!='thumb' else dor@np.array([-.45,.1,-.9])); o=q-c; best[t]=e[t]; h[k[t]]=(L+l-u)[t]; ph[k[t]]=np.arctan2((o@side),(o@dor))[t]; rd[k[t]]=e[t]; L+=l
        return h,ph,rd
if __name__=='__main__':
    H=Hand(); [print(f,np.round(H.J[f],2).tolist()) for f in FN]; print('指ごとの点',np.bincount(H.fid+1)); h,ph,r=H.chain(); print(h[H.fid==1].min(),h[H.fid==1].max())
