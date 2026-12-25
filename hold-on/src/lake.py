"""鏡のような水面(手の列3)。水に映る空と太陽は毎コマ計算し、さざ波を動かす。
描いた静止画からは、人と、水に映った人の影だけを取り出して使い、影もさざ波で揺らす"""
from outdoor import *
def waves(n=22,seed=5): # 波の列: kx, ky, 速さ, ずれ, 傾き
    r=np.random.default_rng(seed); lam=np.geomspace(.22,5.,n)*r.uniform(.85,1.18,n); a=r.normal(0,.62,n); k=2*np.pi/lam; return np.stack([k*np.sin(a),k*np.cos(a),.42*np.sqrt(9.8*k),r.uniform(0,6.28,n),.0030*(lam/1.)**.18*r.uniform(.7,1.3,n)],1).astype(np.float64)
@njit(**FM)
def _lake(o,S,R,C,f,sx,sy,a0,a1,e0,e1,g,rot,hz,t,Wv,sa,se,sc,haze,dk,M,mx,my):
    h,w=o.shape[:2]; sh,sw=S.shape[:2]; n=len(Wv); D=180/np.pi; mp=mx.shape[0]>1
    for y in prange(h):
        for x in range(w):
            if mp: mx[y,x]=x; my[y,x]=y
            u=(x+.5-w/2+sx)/f; v=-(y+.5-h/2-sy)/f; X=R[0,0]*u+R[0,1]*v-R[0,2]; Y=R[1,0]*u+R[1,1]*v-R[1,2]; Z=R[2,0]*u+R[2,1]*v-R[2,2]; l=1/np.sqrt(X*X+Y*Y+Z*Z); X*=l; Y*=l; Z*=l
            if Z>-.00025: continue
            d=C[2]/-Z; px=C[0]+X*d; py=C[1]+Y*d; fp=d*d/(f*C[2]); nx=0.; ny=0.
            if d<900:
                for k in range(n):
                    kk=np.sqrt(Wv[k,0]**2+Wv[k,1]**2); q=(6.283/(kk*fp)-2.)*.35
                    if q<=0: continue
                    s=Wv[k,4]*min(q,1.)*np.cos(Wv[k,0]*px+Wv[k,1]*py-Wv[k,2]*t+Wv[k,3]); nx+=s*Wv[k,0]/kk; ny+=s*Wv[k,1]/kk
            q=X*nx+Y*ny+Z; rx=X-2*q*nx; ry=Y-2*q*ny; rz=abs(Z-2*q)+1e-5; F=.053+.947*(1-min(1.,abs(q)))**5; el=np.arcsin(min(rz,1.))*D; az=np.arctan2(rx,ry)*D
            p=((az+rot-a0)/(a1-a0))*sw-.5; r=(max(el,hz)-e0)/(e1-e0)*sh-.5; p=min(max(p,0.),sw-1.001); r=min(max(r,0.),sh-1.001); i=int(p); j=int(r); s=p-i; b=r-j; r0=min(max((hz-e0)/(e1-e0)*sh-.5,0.),sh-1.001); j0=int(r0)
            da=az-sa; de=el-se; gl=np.exp(-(da/.50)**2-(de/1.5)**2)*sc[3]+np.exp(-abs(da)/1.5-(de/3.6)**2)*sc[4]; hh=1-np.exp(-d/haze)
            for c in range(3):
                m=((S[j,i,c]*(1-s)+S[j,i+1,c]*s)*(1-b)+(S[j+1,i,c]*(1-s)+S[j+1,i+1,c]*s)*b)*g[c]; hc=(S[j0,i,c]*(1-s)+S[j0,i+1,c]*s)*g[c]
                o[y,x,c]=((m+gl*sc[c])*F+dk[c]*(1-F))*(1-hh)+hc*hh
            if mp and py<-.35 and ry>.05: # 揺れた光が、人の立つ面(Y=0)のどこから来たか → 揺れていない映りの、その場所の画素
                k=-py/ry; a=px+rx*k; b=-rz*k; c2=-(M[2,0]*a+M[2,2]*b+M[2,3]); e=min(1.,(-py-.35)/.8); e=e*e*(3-2*e)
                if c2>.1: mx[y,x]=x+e*((M[0,0]*a+M[0,2]*b+M[0,3])/c2*f+w/2-sx-.5-x); my[y,x]=y+e*(h/2+sy-.5-(M[1,0]*a+M[1,2]*b+M[1,3])/c2*f-y)
N_=np.zeros((1,1),np.float32)
class Lake(Out): # sun: 太陽の方角。path: 光の道の強さ(芯, まわり)
    def __init__(s,name,times,sky,path=(3.2,.55),haze=1500.,dk=(.010,.008,.009),amp=1.,sway=.6,**k):
        s.src=name; s.name=name+'w'; s.path=path; s.wh=haze; s.dk=np.array(dk,np.float64); s.wv=waves(); s.wv[:,4]*=amp; s.sway=sway; s.mp=None; s.sky=Sky(sky,k.get('gain',1.),k.get('skytint',(1,1,1)),rot=k.get('skyrot',0.)); [s.split(t) for t in times if os.path.exists(f'{KY.KF}{name}_{t:g}.npz')]; super().__init__(name+'w',times,sky,**k)
    def pond(s,o,M,f,t,g=None,amp=1.,sun=True,sx=0.,sy=0.,maps=(N_,N_)):
        M=np.ascontiguousarray(M,np.float64); R=np.ascontiguousarray(np.linalg.inv(M[:3,:3])); C=-R@M[:3,3]; w=s.wv.copy(); w[:,4]*=amp; sc=np.r_[1.,.56,.26,s.path if sun else (0.,0.)].astype(np.float64); _lake(o,s.sky.S,R,C,float(f),float(sx),float(sy),*[float(q) for q in s.sky.a],s.sky.g.astype(np.float64) if g is None else np.array(g,np.float64),float(s.sky.rot),float(s.sky.hz),float(t),w,*[float(q) for q in (s.sun if hasattr(s,'sun') else (0.,5.))],sc,s.wh if sun else 1e12,s.dk if sun else 0*s.dk,M,*maps); return o
    def split(s,t): # 静止画 → 人と、映った人だけ(透過)。水と空は抜く
        p=f'{KY.KF}{s.src}_{t:g}.npz'; q=f'{KY.KF}{s.name}_{t:g}.npz'
        if os.path.exists(q) and os.path.getmtime(q)>os.path.getmtime(p): return
        d=np.load(p); K=Key(p,back=2e4); P=world(K); C=np.linalg.inv(K.M)[:3,3]; m=(np.abs(P[...,2])<.03+.0015*K.z)|(K.z>200); mw=cv2.resize(m.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); dr=P-C.astype(np.float32); u=-C[1]/np.maximum(dr[...,1],1e-3)
        E=s.pond(np.zeros((H,W,3),np.float32),K.M,K.f,0.,g=(1,1,1),amp=0.,sun=False,sx=K.sx,sy=K.sy); lum=np.array([.2126,.7152,.0722],np.float32); L=K.im[...,:3]@lum; e=E@lum; h0=int(np.argmax((e>1e-4).mean(1)>.5)); e[max(0,h0-10):h0]=e[h0+1]; r=L/np.maximum(e,1e-4); ok=(mw>.99)&(e>1e-4); rows=np.array([np.percentile(r[y][ok[y]],78) if ok[y].sum()>300 else np.nan for y in range(0,H,8)]); i=np.arange(len(rows)); g=~np.isnan(rows); rows=cv2.GaussianBlur(np.interp(i,i[g],rows[g]).astype(np.float32)[:,None],(0,0),3.)[:,0]; rn=np.interp(np.arange(H),i*8+0.,rows).astype(np.float32)[:,None]; T=np.clip((r/rn-.20)/.38,0,1); T=T*T*(3-2*T); near=cv2.dilate((mw>.5).astype(np.uint8),np.ones((5,5),np.uint8)); near[:,:8]=1; near[:,-8:]=1; T=np.where((near>0)&(e>1e-4),T,0).astype(np.float32)
        far=cv2.resize((m&(C[2]+dr[...,2]*u<-2.2)&(P[...,1]<0)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); T=np.maximum(T,far) # 人の背より上が映る所には、人はいない
        a0=K.im[...,3]; a=a0*(1-T); im=K.im[...,:3]*(1-T)[...,None]; z=np.where(m,K.z*u,K.z).astype(np.float32); no=a[::2,::2]<.02; z=np.where(no,1e9,z).astype(np.float32); dn=K.dn*(~m)[...,None]; dp=K.dp*(~m)[...,None]; s.dbg=(r/rn,T); b=f'{q[:-4]}.{os.getpid()}.tmp.npz'
        np.savez(b,rgb=np.minimum(im,60.).astype(np.float16),z=z,dn=dn.astype(np.float16),dp=dp.astype(np.float16),cam=d['cam'],a=(np.clip(a,0,1)*255+.5).astype(np.uint8)); os.replace(b,q)
    def back(s,M,f,t):
        o=super().back(M,f,t)
        if s.mp is None: s.mp=[np.empty((H,W),np.float32) for _ in range(2)]
        X,Y=s.mp; w=s.wv.copy(); s.pond(o,M,f,t,maps=(X,Y)); i=np.arange(W,dtype=np.float32); d=np.abs(Y-np.arange(H,dtype=np.float32)[:,None]).max(1); y0=int(np.argmax(d>.02)) if (d>.02).any() else H
        if y0<H: j=np.arange(y0,H,dtype=np.float32)[:,None]; q=s.sway; A,B=X[y0:],Y[y0:]; A[:]=i+(A-i)*q; B[:]=j+(B-j)*q; s.o[y0:]=cv2.remap(s.o,A,B,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) # 映った人の影を、さざ波で揺らす
        return o
