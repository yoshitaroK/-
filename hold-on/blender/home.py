"""最後の場面(home): 新生児がにぎった指に、母の親指がそっと重なる。python3 home.py 細かさ 出力フォルダ 時刻,前,次 ..."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import hands as h; from hands import *; CB=HB+'home_base.pkl'
def kab(a,b): ca,cb=a.mean(0),b.mean(0); U,S,Vt=np.linalg.svd((a-ca).T@(b-cb)); R=(U@np.diag([1,1,np.sign(np.linalg.det(U@Vt))])@Vt).T; return R,cb-R@ca
def hb():
    if os.path.exists(CB): return pickle.load(open(CB,'rb'))
    H,_,VA,PG,ax=h.base(); A=Hand('female'); unnail(A,A.V.copy(),FN); q=.90; A.V=A.V*q; A.J={k:v*q for k,v in A.J.items()}; A.prep(A.V); A.sc=q; r=(H,A,VA,PG,ax); pickle.dump(r,open(CB,'wb')); return r
CLOSE=dict(index=(10,3,40,14),middle=(48,2,66,34),ring=(56,0,70,38),pinky=(60,-4,68,36))
def aim():
    p=HB+'home_aim.json'
    if not os.path.exists(p): import json; json.dump(aim_(),open(p,'w'))
    import json; return tuple(json.load(open(p)))
def aim_(): # 親指を、小さな指の背にそっと重ねる角度をさがす
    from scipy.optimize import minimize; H,A,VA,PG,ax=hb(); Q=dict(PAD,**CLOSE); R,b=fit(Q); B=baby(230.); Jb={f:G.joints(H,f,PG[f]) for f in FN}; tg=(Jb['index'][2]*.25+Jb['middle'][2]*.45+Jb['middle'][3]*.3)+np.array([.10,.10,.98]); tr=G.cKDTree(B); Nb=normals(B,H.F); ix=np.where((A.lab==0)&(A.dj['thumb'][1]>-.2))[0][::4]; sub=Hand.__new__(Hand); sub.__dict__.update(A.__dict__); sub.V=np.r_[A.V[ix],[A.J['thumb'][3]]]; sub.w=np.eye(5)[np.zeros(len(ix)+1,int)]; sub.dj={g:[np.r_[A.dj[g][j][ix],(A.J['thumb'][3]-A.J['thumb'][j])@nz(A.J['thumb'][min(j+1,3)]-A.J['thumb'][j])] for j in range(3)] for g in FN}; a0=np.array([30,30,18,18,14.])
    def cost(a): V=sub.pose({'thumb':tuple(a)})@R.T+b; d,i=tr.query(V[:-1]); g=np.einsum('ij,ij->i',V[:-1]-B[i],Nb[i]); return ((V[-1]-tg)**2).sum()*.5+40*(np.minimum(0,g-.02)**2).mean()+((a-a0)/40.)@((a-a0)/40.)*.10+3*(np.maximum(0,np.array([-20,-15,-30,-6,-6.])-a)**2).sum()*.01+3*(np.maximum(0,a-np.array([75,75,50,60,60.]))**2).sum()*.01
    r=min((minimize(cost,np.array(x,float),method='Nelder-Mead',options=dict(maxiter=700,xatol=.1,fatol=1e-5,initial_simplex=np.array(x,float)+np.vstack([np.zeros(5),np.eye(5)*14]))) for x in ((30,30,18,18,14),(10,50,5,30,20),(45,10,30,10,10))),key=lambda r:r.fun); V=sub.pose({'thumb':tuple(r.x)})@R.T+b; print('親指',r.x.round(1),'%.3f'%r.fun,'先',V[-1].round(2),'目標',tg.round(2),flush=True); return tuple(r.x)
def fit(Q): # 人さし指の先のほうは、小さな手の中で動かない
    H,A,VA,PG,ax=hb(); V=A.pose({'index':Q['index']}); k=(A.lab==1)&(A.dj['index'][1]>.6); return kab(V[k],VA[k])
def baby(t):
    H,A,VA,PG,ax=hb(); P={}; sq=np.exp(-((t-225.4)/.5)**2)*.7+np.exp(-((t-231.7)/.45)**2)*1.2+np.exp(-((t-234.9)/.5)**2)*.8
    for i,f in enumerate(FN): p=np.array(PG[f],float); tw=wob(t,i*1.7)*.5; p[0]+=tw*.8+1.6*sq; p[-2]+=tw; p[2 if f!='thumb' else 3]+=1.6*sq; P[f]=tuple(p)
    return G.relax(H,H.pose(P,r=G.RB))
@lru_cache(maxsize=8)
def shape(t):
    H,A,VA,PG,ax=hb(); th=aim(); Q={}; st=np.sin((t-231.2)*1.5)*ez(230.8,232.2,t) # 重なったあと、そっとなでる
    for i,f in enumerate(FN): k=ez(228.2+[.25,0,.1,.18,.26][i],230.2+[.35,0,.1,.18,.26][i],t); C=np.array(th if f=='thumb' else CLOSE[f],float); O=np.array(PAD[f],float); M=O*(1-k)+C*k; M[0]+=(-9 if f=='thumb' else 0)*np.sin(np.pi*k); Q[f]=tuple(M+(np.array([.0,1.6*st,.0,1.2*st,.8*st]) if f=='thumb' else 0))
    R,b=fit(Q); V=baby(t); va=A.pose(Q)@R.T+b+np.array([0,1,0])*.012*wob(t,5.); va,V=G.contact(va,A.F,A.D,V,H.F,H.D,it=3); return V,va
class MakeH(Maker):
    def __init__(s,lv,st):
        H,A,VA,PG,ax=hb(); s.H,s.A=H,A; S=s.b=Dense(H,lv,H.V[:,1]>-2.9); S.wrinkles(1.1,1.,3); S.fine(.010,5.,.9); S.nails(.40,free=.015,wl=.92,ln=.80); cb=paint(S,**TONE['baby']); S=s.a=Dense(A,lv,A.V[:,1]>float(os.environ.get('CUTY',-1. if lv>2 else -6))); S.wrinkles(1.,.8,5); S.fine(.007,5.,1.,1.); S.nails(1.,FN,free=.05); ca=paint(S,**TONE['adult']); np.savez(st,b_F=s.b.F.astype(np.int32),b_V0=s.b.V,a_F=s.a.F.astype(np.int32),a_V0=s.a.V,**{'b_'+k:v for k,v in cb.items()},**{'a_'+k:v for k,v in ca.items()})
h.shape=shape; T=[221.6,225.,228.4,228.85,229.05,229.25,229.42,229.6,229.95,230.35,230.9,232.,234.,236.,238.2]
if __name__=='__main__':
    import time; t0=time.time(); lv=int(sys.argv[1]); d=sys.argv[2]; M=MakeH(lv,d+f'/hst{lv}.npz'); print('準備 %.1f秒'%(time.time()-t0),flush=True)
    for a in sys.argv[3:]: t0=time.time(); q=[float(x) if x!='-' else None for x in a.split(',')]; M.make(f'{d}/H{q[0]:g}.npz',*q); print(a,'%.1f秒'%(time.time()-t0),flush=True)
