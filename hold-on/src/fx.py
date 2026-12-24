"""場面どうしで使いまわす小道具: ちり、もや、明るさの移り変わり"""
from core import *
def ez(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*x*(x*(6*x-15)+10)
def fade(t,a,b,c=None,d=None): k=float(ss(a,b,t)); return k*(1-float(ss(c,d,t))) if c is not None else k
def ev(k): return float(np.log2(max(k,1e-5))) # 明るさの倍率 → 露出
@njit(**FM)
def noise2(o,x0,y0,sx,sy,R): # 広がるもや用のなめらかな乱れ(足し合わせ 4 段)
    h,w=o.shape
    for y in prange(h):
        for x in range(w):
            u=x0+x*sx; v=y0+y*sy; s=0.; a=.5
            for k in range(4):
                i=int(np.floor(u)); j=int(np.floor(v)); p=u-i; q=v-j; p=p*p*(3-2*p); q=q*q*(3-2*q); i0=(i+37*k)&255; i1=(i0+1)&255; j0=(j+91*k)&255; j1=(j0+1)&255; s+=a*((R[j0,i0]*(1-p)+R[j0,i1]*p)*(1-q)+(R[j1,i0]*(1-p)+R[j1,i1]*p)*q); a*=.5; u*=2.03; v*=2.03
            o[y,x]=s/.9375
RN=np.random.default_rng(21).random((256,256)).astype(np.float32)
def mist(x0,y0,sx,sy,k=4): o=np.empty((H//k,W//k),np.float32); noise2(o,x0,y0,sx*k,sy*k,RN); return cv2.resize(o,(W,H),interpolation=cv2.INTER_LINEAR)
def dust(im,t,n,seed,col,box=(0,W,0,H),r=(1.2,5.),v=(6.,-9.),amp=1.,wt=None,life=9.,soft=.9): # ただよう小さなちり
    g=np.random.default_rng(seed); x=g.uniform(box[0],box[1],n); y=g.uniform(box[2],box[3],n); z=g.uniform(.35,1.6,n); p=g.uniform(0,1,n); f=(p+t/life)%1.; c=np.floor(p+t/life); X=box[0]+(x-box[0]+c*377.7+v[0]*t*z+38*z*np.sin(t*.5*z+6.28*p))%(box[1]-box[0]); Y=box[2]+(y-box[2]+c*211.3+v[1]*t*z+30*z*np.cos(t*.43+9*p))%(box[3]-box[2]); a=np.sin(np.pi*f)**1.5*g.lognormal(0,.7,n)*amp*(.6+.4*np.sin(t*2.*z+20*p)); a=np.maximum(a,0); R=r[0]+(r[1]-r[0])*g.random(n)**2.5*z
    if wt is not None: a=a*wt[np.clip(Y.astype(int)//8,0,wt.shape[0]-1),np.clip(X.astype(int)//8,0,wt.shape[1]-1)]
    discs(im,X.astype(np.float32),Y.astype(np.float32),R.astype(np.float32),np.tile(np.array(col,np.float32),(n,1)),np.minimum(a,3.).astype(np.float32),np.full(n,soft,np.float32),True)
