"""たき火の場面(93〜105秒): 炎・火の粉・おき火・人びと・本物の天の川。火が消えるほど、星が見えてくる"""
from core import *
def ez(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*x*(x*(6*x-15)+10)
class Fire:
    def __init__(s,K=None):
        K=K or H_+'/kf/'; R=lambda n: np.load(f'{K}fire_{n}.npz'); q=R('f1'); c=q['cam']; s.fp,s.wp,s.hp=c[16],int(c[17]),int(c[18]); s.sy=c[20]; s.L=[np.asarray(R(n)['rgb'],np.float32) for n in ('f1','f2','n')]; s.A=[np.asarray(R(n)['a'],np.float32)/255 for n in ('f1','n')]
        s.F=np.load(H_+'/fx/flame.npy',mmap_mode='r'); E=np.asarray(s.F[:,::3,::3],np.float32); X=np.arange(E.shape[2])-E.shape[2]/2; e=E.sum(-1).sum(1); s.E=e.sum(1); s.E/=np.percentile(s.E[:120],60); s.cx=(e*X).sum(1)/(e.sum(1)+1e-3); s.hz=(E.sum((2,3))*np.arange(E.shape[1])).sum(1)/(E.sum((1,2,3))+1e-3); del E,e
        s.r0=3240; s.sky=np.asarray(np.load(H_+'/sky/mwg.npy',mmap_mode='r')[s.r0:],np.float32); m=np.asarray(np.load(H_+'/sky/mwm.npy',mmap_mode='r')[s.r0:],np.float32)/255; m=cv2.resize(m,(m.shape[1]//8,m.shape[0]//8),interpolation=cv2.INTER_AREA); s.hill=np.clip(cv2.GaussianBlur(cv2.dilate((m>.10).astype(np.float32),np.ones((7,7))),(0,0),2.),0,1)
        r=np.random.default_rng(5); n=900; s.t0=np.sort(np.r_[r.uniform(91,99.4,230),r.normal(99.62,.16,300),r.normal(100.6,.35,120),r.uniform(99.5,102.6,n-650)]); s.p0=np.c_[r.normal(0,.10,n),r.uniform(.10,.35,n)]; s.v=np.c_[r.normal(0,.26,n),r.uniform(.9,2.9,n)]; s.lf=r.gamma(2.2,.75,n)+.3; s.ph=r.uniform(0,6.28,(n,4)); s.sz=r.uniform(.8,1.9,n); s.br=r.lognormal(0,.6,n)
        g=np.random.default_rng(2).random((64,200)).astype(np.float32); g=cv2.resize(g,(1000,320),interpolation=cv2.INTER_CUBIC); g2=cv2.resize(np.random.default_rng(3).random((22,70)).astype(np.float32),(1000,320),interpolation=cv2.INTER_CUBIC); yy,xx=np.mgrid[0:320,0:1000].astype(np.float32); rg=1-np.abs(2*np.clip(g,0,1)-1); s.em=((np.clip(rg,0,1)**7*.9+.10*np.clip(g,0,1)**3)*ss(.30,.72,g2)*np.exp(-((xx-500)/210)**2-((yy-215)/46)**2)).astype(np.float32); s.em2=cv2.GaussianBlur(cv2.resize(np.random.default_rng(4).random((40,120)).astype(np.float32),(1000,320),interpolation=cv2.INTER_CUBIC),(0,0),3)
    def view(s,t): k=ez(96.2,107.5,t); return np.radians(4.4+20.5*k),3300+170*(t-93)/12
    def proj(s,x,y,z,p,f): u=z-.66; d=y+5.5; Y=u*np.cos(p)-d*np.sin(p); Z=d*np.cos(p)+u*np.sin(p); return W/2+f*x/Z,H/2-f*Y/Z,f/Z
    def frame(s,t):
        i=min(max((t-93)*24,0),len(s.F)-1.001); a=int(i); u=i-a; E=float(s.E[a]*(1-u)+s.E[a+1]*u); cx=float(s.cx[a]*(1-u)+s.cx[a+1]*u); em=float(np.interp(t,[93,99,101.5,103.6,105.2],[1,1.1,.75,.28,.05])); I=1.75*E**.80+.05*em; w=np.clip(.5+cx/22,.05,.95); p,f=s.view(t)
        L1,L2,LN=s.L; nk=.13+.34*ss(99.5,104.5,t); P=(L1*(I*(1-w))+L2*(I*w)); P*=np.array([1.,.92-.30*(1-min(E,1)),.80-.45*(1-min(E,1))],np.float32); P+=LN*nk; Q=np.dstack([P,s.A[1]]).astype(np.float32)
        x=(np.arange(W,dtype=np.float32)+.5-W/2)/f; y=-(np.arange(H,dtype=np.float32)+.5-H/2)/f; X,Y=np.meshgrid(x,y); cp,sp=np.float32(np.cos(p)),np.float32(np.sin(p)); up=Y*cp+sp; fw=cp-Y*sp; g=cv2.remap(Q,(s.wp/2+s.fp*X/fw-.5).astype(np.float32),(s.hp/2-s.fp*up/fw+s.sy-.5).astype(np.float32),cv2.INTER_CUBIC if s.wp>3000 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)); np.maximum(g,0,out=g)
        r=np.sqrt(X*X+up*up+fw*fw); az=np.arctan2(X,fw)/(2*np.pi)+.468; al=np.arcsin(up/r); mx=((az-.30)*24576-.5).astype(np.float32); my=((.5-al/np.pi)*12288-s.r0-.5).astype(np.float32); S=cv2.remap(s.sky,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); hm=cv2.remap(s.hill,mx/8,my/8,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[...,None]; np.maximum(S,0,out=S)
        lo=cv2.GaussianBlur(cv2.resize(S,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),2.5); lo=cv2.resize(lo,(W,H),interpolation=cv2.INTER_LINEAR); hi=S-lo; lm=lo.mean(-1,keepdims=True); sk_=np.clip((al-.03)/.30,0,1)[...,None]; lo=lm*np.array([.93,.98,1.10],np.float32)+(lo-lm)*(.55*sk_); nz=np.random.default_rng(77).random((68,120,2)).astype(np.float32); tw=1+.55*np.sin(6.28*nz[...,0]+t*(5+9*nz[...,1])); tw=cv2.resize(tw.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]; dk=float(.16+.84*ss(98.5,104.2,t)); fade=np.clip((al+.02)/.20,0,1)[...,None]; o=(np.maximum(lo*1.15-.018,0)*(.45+.55*fade)+hi*(1-hm)*(.8+.35*(tw-1)*(1-.4*fade)))*dk*.80; o+=np.array([.0016,.0026,.0052],np.float32)*(1-.35*np.clip(al,0,1))[...,None]; np.maximum(o,0,out=o)
        o=(o*(1-g[...,3:])+g[...,:3]).astype(np.float32)
        # 炎
        if E>.001:
            F=np.asarray(s.F[a],np.float32)*(1-u)+np.asarray(s.F[a+1],np.float32)*u; c=.007/3; q0=s.proj(0,0,.055,p,f); q1=s.proj(0,0,.055+1.,p,f); hh,ww=F.shape[:2]; sx=q0[2]*c; sy=(q0[1]-q1[1])*c; M=np.array([[1/sx,0,ww/2-q0[0]/sx],[0,-1/sy,q0[1]/sy]],np.float32); B=cv2.warpAffine(F,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT); o+=np.maximum(B,0)*np.array([7.5,7.3,4.0],np.float32)
        c0=s.proj(0,0,.06,p,f); k=c0[2]*.0011; m=s.em*(.55+.9*np.clip(np.sin(s.em2*30+t*2.1)*.5+.5,0,1))*em*(1+.25*np.sin(t*7.)*(t<100)); M=np.array([[1/k,0,500-c0[0]/k],[0,1/(k*.62),215-c0[1]/(k*.62)]],np.float32); o+=np.maximum(cv2.warpAffine(m.astype(np.float32),M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP),0)[...,None]*np.array([3.4,.50,.030],np.float32)
        # 火の粉
        XS,YS,RS,CS,AS=[],[],[],[],[]
        for q in range(10):
            T=t-q*.0021; d=T-s.t0; m=(d>0)&(d<s.lf); j=np.where(m)[0]
            if not len(j): continue
            d=d[j]; vz=s.v[j,1]; z=s.p0[j,1]+vz*.62*(1-np.exp(-d/.62))+.42*d; xx=s.p0[j,0]*(1+d*.35)+s.v[j,0]*(1-np.exp(-d/.5))*.6+.05*np.sin(d*5+s.ph[j,0])*np.minimum(d,1.5)+.10*np.sin(d*1.7+s.ph[j,1])*d*.5+.05*d*d*.25; yy=.10*np.sin(d*2+s.ph[j,2])*d; a_=s.proj(xx,yy,z,p,f); l=d/s.lf[j]; b=np.clip(1-l,0,1)**1.3*(.75+.25*np.sin(d*21+s.ph[j,3]))*s.br[j]; XS.append(a_[0]); YS.append(a_[1]); RS.append(s.sz[j]*1.35*(1-.35*l)); CS.append(np.c_[1+0*l,.40-.24*l,.09-.07*l]*(9*b)[:,None]); AS.append(np.full(len(j),.20))
        if XS: X_,Y_,R_,C_,A_=[np.concatenate(q).astype(np.float32) for q in (XS,YS,RS,CS,AS)]; discs(o,X_,Y_,R_,C_,A_,np.full(len(X_),.6,np.float32),True)
        s.glow=E; return o
def grade(o,t,f): return finish(o,f,ev=.30+.42*float(ss(99.,104.5,t)),con=1.10,sat=1.12,vig=.30,gr=.014,bl=.075,hal=.05,thr=1.4)
if __name__=='__main__':
    import time; K=sys.argv[1]; S=Fire(K); R=[]
    for t in [float(x) for x in sys.argv[3:]]: t0=time.time(); o=S.frame(t); q=grade(o,t,int(t*24)); print(t,'%.1f秒 E=%.2f'%(time.time()-t0,S.glow),flush=True); R.append(cv2.resize((np.clip(q,0,1)*255).astype(np.uint8)[...,::-1],(1100,619),interpolation=cv2.INTER_AREA))
    cv2.imwrite(sys.argv[2],np.vstack(R),[1,90])
