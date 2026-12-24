"""手をつないだ列: python3 chain.py out.npz 種類 [時刻 ...]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from people import *
HC=[(.018,.013,.010),(.05,.028,.015),(.16,.10,.05),(.30,.28,.26),(.012,.010,.010)]
NOW=[ # 今に近い人たち
 dict(kind='female',h=1.66,dress='coat',col=(.30,.055,.045),col2=(.03,.035,.05),skin=SKIN[0],hair='long',hc=HC[1],look=22,nod=9),
 dict(kind='female',h=1.02,kid=1.,dress='tunic',col=(.55,.40,.12),col2=(.05,.07,.12),skin=SKIN[0],hair='braid',hc=HC[1],look=-12,nod=-9),
 dict(kind='male',h=1.74,dress='tunic',col=(.055,.075,.12),col2=(.035,.033,.035),skin=SKIN[4],hair='short',hc=HC[4],look=14,nod=6),
 dict(kind='female',h=1.56,dress='robe',col=(.10,.16,.15),skin=SKIN[1],hair='scarf',bend=9,look=-18,nod=10),
 dict(kind='female',h=.90,kid=1.,dress='dress',col=(.50,.44,.36),skin=SKIN[2],hair='curly',hc=HC[4],look=10,nod=-10),
 dict(kind='female',h=1.70,dress='robe',col=(.38,.17,.035),skin=SKIN[2],hair='scarf',look=20,nod=8),
 dict(kind='male',h=1.66,dress='coat',col=(.09,.085,.08),col2=(.05,.045,.04),skin=SKIN[3],hair='hat',bend=13,look=16,nod=7),
 dict(kind='male',h=1.16,kid=.85,dress='tunic',col=(.13,.19,.10),col2=(.06,.05,.045),skin=SKIN[3],hair='short',hc=HC[1],look=-14,nod=-6),
 dict(kind='female',h=1.60,dress='tunic',col=(.42,.40,.37),col2=(.10,.075,.06),skin=SKIN[5],hair='bun',hc=HC[3],bend=7,look=-8,nod=6),
 dict(kind='male',h=1.80,dress='tunic',col=(.16,.10,.06),col2=(.05,.05,.055),skin=SKIN[1],hair='short',hc=HC[0],look=9,nod=4)]
OLD=[ # 遠い昔の人たち
 dict(kind='female',h=1.55,dress='hide',col=(.16,.095,.05),skin=SKIN[2],hair='long',look=16,nod=8),dict(kind='female',h=.88,kid=1.,dress='hide',col=(.21,.13,.07),skin=SKIN[2],hair='curly',look=-12,nod=-9),
 dict(kind='male',h=1.68,dress='hide',col=(.11,.07,.042),skin=SKIN[2],hair='long',look=6),dict(kind='female',h=1.50,dress='parka',col=(.17,.12,.08),col2=(.10,.07,.045),skin=SKIN[3],hair='hood',bend=6,look=-15,nod=7),
 dict(kind='male',h=1.05,kid=.95,dress='parka',col=(.20,.15,.10),col2=(.11,.08,.05),skin=SKIN[3],hair='hood',look=14,nod=-6),dict(kind='male',h=1.62,dress='hide',col=(.13,.085,.055),skin=SKIN[4],hair='curly',hc=HC[4],look=-10,nod=4),
 dict(kind='female',h=1.52,dress='hide',col=(.19,.10,.055),skin=SKIN[4],hair='curly',hc=HC[3],bend=12,look=12,nod=8),dict(kind='female',h=1.12,kid=.9,dress='hide',col=(.15,.10,.06),skin=SKIN[4],hair='curly',look=-9,nod=-5)]
def chain(specs,t=0.,wind=(.03,.10),z=None,y=None,seed=0,t_=None): # 左から右へ(+X)。返り値: 人ごとの (V,F,C) と、つなぎ目の点
    F=[Fig(seed*100+i,**k) for i,k in enumerate(specs)]; S=[shoulder(f) for f in F]; x=[0.]; mx=[]; r=np.random.default_rng(seed)
    for i in range(1,len(F)): hh=(S[i-1][0]+S[i][0])/2; a,b_=S[i-1],S[i]; lo,hi=min(a[0],b_[0]),max(a[0],b_[0]); m=min(hi*.565,lo*.98+.05) if hi-lo>.25 else lo*.61; rx=[.90*np.sqrt(max((s_[0]*(.455 if s_[0]>1 else .60))**2-(s_[0]-m)**2,.004)) for s_ in (a,b_)]; x.append(x[-1]+(a[1]+b_[1])+min(.40*hh*r.uniform(.86,1.12),sum(rx))); mx.append(x[-2]+a[1]+(x[-1]-x[-2]-a[1]-b_[1])*rx[0]/sum(rx))
    x=np.array(x); y=np.zeros(len(F)) if y is None else np.array([y(a) for a in x]); y=y+r.uniform(-.04,.04,len(F)); z=np.zeros(len(F)) if z is None else np.array([z(a) for a in x]); M=[]
    for i in range(len(F)-1): lo,hi=min(S[i][0],S[i+1][0]),max(S[i][0],S[i+1][0]); m=min(hi*.565,lo*.98+.05) if hi-lo>.25 else lo*.61; e=(S[i][1]+0*S[i+1][1]); M.append(np.array([mx[i]+.012*np.sin(t*.9+i),(y[i]+y[i+1])/2+.035*np.sin(t*1.05+i*1.3)-.02,(z[i]+z[i+1])/2+m+.008*np.sin(t*1.3+i*2)]))
    return [f.build(x[i],y[i],z[i],hands=(M[i] if i<len(M) else None,M[i-1] if i else None),t=t,wind=np.array(wind)*(1+.25*np.sin(t*1.1+x[i]*.8))) for i,f in enumerate(F)],M,x
def mute(C,k=.62,g=.55): L=C[:,:3]@np.array([.25,.65,.10]); D=C.copy(); D[:,:3]=(C[:,:3]*k+L[:,None]*(1-k))*g; return D
def merge(L): n=0; V,F,C=[],[],[]; [(V.append(v),F.append(f+0),C.append(c)) for v,f,c in L]; o=np.cumsum([0]+[len(v) for v in V]); return np.concatenate(V).astype(np.float32),np.concatenate([f+o[i] for i,f in enumerate(F)]).astype(np.int32),np.concatenate(C).astype(np.float32)
if __name__=='__main__':
    import time; t0=time.time(); L,M,x=chain(NOW if sys.argv[2]=='now' else OLD); V,F,C=merge(L); np.savez(sys.argv[1],V=V,F=F,C=C,x=x); print(len(V),'点',x.round(2),'%.1f秒'%(time.time()-t0))
