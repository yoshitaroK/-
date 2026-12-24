"""手の場面の下ごしらえ: 時刻ごとの形(新生児の手と大人の手)を作って npz にする。システムの python3 で動かす
python3 hands.py out.npz 時刻 [前の時刻] [次の時刻] [細かさ]"""
import sys,os,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import grip as G; from detail import *
HB=hd.B; CA=HB+'hands_base.pkl'
PAD=dict(index=(-4,3,10,7),middle=(62,0,82,45),ring=(74,0,88,50),pinky=(78,-4,85,48),thumb=(30,12,25,22,30))
FIST=dict(index=(76,1,100,46),middle=(80,0,104,48),ring=(82,-1,104,48),pinky=(80,-4,100,46),thumb=(34,58,42,24,46)); OPEN=dict(index=(30,3,34,14),middle=(36,0,40,18),ring=(42,-1,42,20),pinky=(40,-5,40,18),thumb=(8,34,16,6,12))
TONE=dict(baby=dict(tone=(.50,.235,.155),red=(.60,.145,.095),palm=(.60,.285,.20),nail=(.60,.27,.21),mottle=1.,edge=.10,rough=.40),adult=dict(tone=(.36,.175,.105),red=(.42,.135,.08),palm=(.55,.28,.19),nail=(.56,.29,.21),mottle=.7,spots=.5,edge=.45,rough=.43))
def base():
    if os.path.exists(CA): return pickle.load(open(CA,'rb'))
    H=G.chubby(Hand('female')); M=np.array([H.J[f][0] for f in FN[1:]]); ax=nz(M[3]-M[0]); mid=M.mean(0); A=Hand('female'); VA=unnail(A,A.pose(PAD),['index','middle']); q=.90; VA=VA*q; A.V=A.V*q; A.J={k:v*q for k,v in A.J.items()}; A.prep(A.V); A.sc=q; VA=G.place(A,VA,mid+np.array([0,-.10,1.08]),ax,np.pi,s0=2.35); C=G.tube(A,VA); P0=dict(index=(70,2,62,36),middle=(70,0,64,38),ring=(70,-2,64,38),pinky=(68,-4,60,36),thumb=(18,52,30,16,24)); P=G.wrap(H,C,P0,squeeze=.07); i=np.argmin(np.abs(C[:,0]+.78)); tg=C[i,:3]+nz(np.array([0,-.62,.78]))*(C[i,3]+.29); P['thumb']=G.thumb(H,tg,C); J=G.joints(H,'index',FIST['index']); K=G.joints(H,'middle',FIST['middle']); m=(J[1]*.35+J[2]*.65)*.55+(K[1]*.35+K[2]*.65)*.45; FT=G.thumb(H,m+np.array([.10,-.10,.80]),G.balls(H,FIST,['index','middle','ring'],.40)); P['fist_thumb']=FT; pickle.dump((H,A,VA,P,ax),open(CA,'wb')); return H,A,VA,P,ax
def ez(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*x*(x*(6*x-15)+10)
def wob(t,s): return np.sin(t*.9+s)*.6+np.sin(t*2.3+s*2.1)*.3+np.sin(t*3.9+s*3.3)*.12 # かすかな息づかい
def state(t): # t: 映画の時刻(秒)→ 新生児の指の角度と、大人の手のずれ
    H,A,VA,PG,ax=base(); FIST['thumb']=PG['fist_thumb']; P={}; op=ez(19.35,20.35,t); cl=ez(20.9,22.1,t)
    for i,f in enumerate(FN): # 指ごとに少しずつ遅れて閉じる
        dl=[.10,.0,.06,.12,.18][i]; o=ez(19.35+dl,20.45+dl,t); c=ez(20.75+dl*1.6,21.95+dl*1.9,t); F,O,K=[np.array(x[f],float) for x in (FIST,OPEN,PG)]; p=(F*(1-o)+O*o)*(1-c)+K*c; tw=wob(t,i*1.7)*(1.1 if t<19 else .5); p[0]+=tw*.8; p[-2]+=tw; sq=np.exp(-((t-24.6)/.5)**2)+.8*np.exp(-((t-30.6)/.55)**2)+.6*np.exp(-((t-36.)/.6)**2); p[0]+=1.5*sq; p[2 if f!='thumb' else 3]+=1.5*sq; P[f]=tuple(p)
    e=ez(17.6,19.45,t); s=ez(20.0,21.0,t); off=ax*0; d=-ax*(9.5*(1-e)+3.95*(1-s)); d=d+np.array([0,.25,.9])*(1-e)+np.array([0,-.10,.22])*(1-s); return P,d+np.array([0,1,0])*.012*wob(t,5.)
from functools import lru_cache
@lru_cache(maxsize=8)
def shape(t):
    H,A,VA,PG,ax=base(); P,d=state(t); V=G.relax(H,H.pose(P,r=G.RB)); va=VA+d
    if t>20.2: va,V=G.contact(va,A.F,A.D,V,H.F,H.D,it=2)
    w=np.clip((1.5-H.V[:,1])/6,0,1); 
    return V,va
class Maker:
    def __init__(s,lv=3,lva=3,st=None): # st: 変わらないもの(面・色)の保存先
        H,A,VA,PG,ax=base(); s.H,s.A=H,A; kb=H.V[:,1]>-2.9; ka=(A.V[:,1]>1.) if lva>2 else (A.V[:,1]>-6); S=s.b=Dense(H,lv,kb); S.wrinkles(1.1,1.,3); S.fine(.010,5.,.9); S.nails(.40,free=.015,wl=.92,ln=.80); cb=paint(S,**TONE['baby']); S=s.a=Dense(A,lva,ka); S.wrinkles(1.,.8,5); S.fine(.007,5.,1.,1.); S.nails(1.,['index','middle'],free=.07); ca=paint(S,**TONE['adult'])
        if st: np.savez(st,b_F=s.b.F.astype(np.int32),b_V0=s.b.V,a_F=s.a.F.astype(np.int32),a_V0=s.a.V,**{'b_'+k:v for k,v in cb.items()},**{'a_'+k:v for k,v in ca.items()})
    def make(s,out,t,tp=None,tn=None): # その時刻の形と、前後の静止画への動き
        X=[shape(q) if q is not None else None for q in (t,tp,tn)]; D={}
        for i,(k,S) in enumerate((('b',s.b),('a',s.a))):
            Q=S.pose(X[0][i]); D[k+'_V']=Q
            for nme,Y in (('dp',X[1]),('dn',X[2])): D[k+'_'+nme]=((S.up(Y[i]-X[0][i])) if Y is not None else np.zeros_like(Q)).astype(np.float16)
        np.savez(out,**D)
if __name__=='__main__':
    import time; t0=time.time(); lv=int(sys.argv[1]); d=sys.argv[2]; M=Maker(lv,lv,d+f'/st{lv}.npz'); print('準備 %.1f秒'%(time.time()-t0),flush=True)
    for a in sys.argv[3:]: t0=time.time(); q=[float(x) if x!='-' else None for x in a.split(',')]; M.make(f'{d}/h{q[0]:g}.npz',*q); print(a,'%.1f秒'%(time.time()-t0),flush=True)
