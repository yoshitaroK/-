"""計算した静止画(キーフレーム)を読み、カメラと物の動きから間のコマを作る"""
from core import *; from core import _bi
KF=H_+'/kf/'
@njit(**FM)
def between4(A,B,fa,fb,t,out,zx,ox,oy): # 色と透け(4チャンネルまで)を、動きに沿って混ぜる
    h,w=out.shape[:2]; hh,ww,nc=A.shape; fh,fw=fa.shape[:2]; k=fw/ww; e0=(1-t)*(1-t)*(1+2*t); e1=t*t*(3-2*t)
    for y in prange(h):
        for x in range(w):
            qx=((x+.5)/w-.5)/zx+.5+ox; qy=((y+.5)/h-.5)/zx+.5+oy; qx=qx*ww-.5; qy=qy*hh-.5; ax=qx; ay=qy; bx=qx; by=qy
            for _ in range(4):
                u=(ax+.5)*k-.5; v=(ay+.5)*k-.5; ax=qx-t*_bi(fa,u,v,0,fw,fh); ay=qy-t*_bi(fa,u,v,1,fw,fh); u=(bx+.5)*k-.5; v=(by+.5)*k-.5; bx=qx-(1-t)*_bi(fb,u,v,0,fw,fh); by=qy-(1-t)*_bi(fb,u,v,1,fw,fh)
            u=(ax+.5)*k-.5; v=(ay+.5)*k-.5; ea=(ax+t*_bi(fa,u,v,0,fw,fh)-qx)**2+(ay+t*_bi(fa,u,v,1,fw,fh)-qy)**2; u=(bx+.5)*k-.5; v=(by+.5)*k-.5; eb=(bx+(1-t)*_bi(fb,u,v,0,fw,fh)-qx)**2+(by+(1-t)*_bi(fb,u,v,1,fw,fh)-qy)**2
            wa=e0*np.exp(-min(ea*.6,30.))+1e-5*(1-t); wb=e1*np.exp(-min(eb*.6,30.))+1e-5*t; s=1/(wa+wb+1e-12); wa*=s; wb*=s
            for c in range(nc): out[y,x,c]=0
            for I,px,py,wt in ((A,ax,ay,wa),(B,bx,by,wb)):
                if wt<.004: continue
                px=min(max(px,1.),ww-2.001); py=min(max(py,1.),hh-2.001); i=int(px); j=int(py); u=px-i; v=py-j; a0=-.5*u+u*u-.5*u*u*u; a1=1-2.5*u*u+1.5*u*u*u; a2=.5*u+2*u*u-1.5*u*u*u; a3=-.5*u*u+.5*u*u*u; b0=-.5*v+v*v-.5*v*v*v; b1=1-2.5*v*v+1.5*v*v*v; b2=.5*v+2*v*v-1.5*v*v*v; b3=-.5*v*v+.5*v*v*v
                for c in range(nc):
                    q=b0*(a0*I[j-1,i-1,c]+a1*I[j-1,i,c]+a2*I[j-1,i+1,c]+a3*I[j-1,i+2,c])+b1*(a0*I[j,i-1,c]+a1*I[j,i,c]+a2*I[j,i+1,c]+a3*I[j,i+2,c])+b2*(a0*I[j+1,i-1,c]+a1*I[j+1,i,c]+a2*I[j+1,i+1,c]+a3*I[j+1,i+2,c])+b3*(a0*I[j+2,i-1,c]+a1*I[j+2,i,c]+a2*I[j+2,i+1,c]+a3*I[j+2,i+2,c])
                    lo=min(I[j,i,c],I[j,i+1,c],I[j+1,i,c],I[j+1,i+1,c]); hi=max(I[j,i,c],I[j,i+1,c],I[j+1,i,c],I[j+1,i+1,c]); out[y,x,c]+=wt*min(max(q,lo*.98),hi*1.02)
@njit(**FM)
def betweenx(A,B,fa,fb,t,out,zx,ox,oy): # between4 と同じ。ただし fa, fb は「その瞬間までの動き」そのもの
    h,w=out.shape[:2]; hh,ww,nc=A.shape; fh,fw=fa.shape[:2]; k=fw/ww; e0=(1-t)*(1-t)*(1+2*t); e1=t*t*(3-2*t)
    for y in prange(h):
        for x in range(w):
            qx=((x+.5)/w-.5)/zx+.5+ox; qy=((y+.5)/h-.5)/zx+.5+oy; qx=qx*ww-.5; qy=qy*hh-.5; ax=qx; ay=qy; bx=qx; by=qy
            for _ in range(4):
                u=(ax+.5)*k-.5; v=(ay+.5)*k-.5; ax=qx-_bi(fa,u,v,0,fw,fh); ay=qy-_bi(fa,u,v,1,fw,fh); u=(bx+.5)*k-.5; v=(by+.5)*k-.5; bx=qx-_bi(fb,u,v,0,fw,fh); by=qy-_bi(fb,u,v,1,fw,fh)
            u=(ax+.5)*k-.5; v=(ay+.5)*k-.5; ea=(ax+_bi(fa,u,v,0,fw,fh)-qx)**2+(ay+_bi(fa,u,v,1,fw,fh)-qy)**2; u=(bx+.5)*k-.5; v=(by+.5)*k-.5; eb=(bx+_bi(fb,u,v,0,fw,fh)-qx)**2+(by+_bi(fb,u,v,1,fw,fh)-qy)**2
            wa=e0*np.exp(-min(ea*.6,30.))+1e-5*(1-t); wb=e1*np.exp(-min(eb*.6,30.))+1e-5*t; s=1/(wa+wb+1e-12); wa*=s; wb*=s
            for c in range(nc): out[y,x,c]=0
            for I,px,py,wt in ((A,ax,ay,wa),(B,bx,by,wb)):
                if wt<.004: continue
                px=min(max(px,1.),ww-2.001); py=min(max(py,1.),hh-2.001); i=int(px); j=int(py); u=px-i; v=py-j; a0=-.5*u+u*u-.5*u*u*u; a1=1-2.5*u*u+1.5*u*u*u; a2=.5*u+2*u*u-1.5*u*u*u; a3=-.5*u*u+.5*u*u*u; b0=-.5*v+v*v-.5*v*v*v; b1=1-2.5*v*v+1.5*v*v*v; b2=.5*v+2*v*v-1.5*v*v*v; b3=-.5*v*v+.5*v*v*v
                for c in range(nc):
                    q=b0*(a0*I[j-1,i-1,c]+a1*I[j-1,i,c]+a2*I[j-1,i+1,c]+a3*I[j-1,i+2,c])+b1*(a0*I[j,i-1,c]+a1*I[j,i,c]+a2*I[j,i+1,c]+a3*I[j,i+2,c])+b2*(a0*I[j+1,i-1,c]+a1*I[j+1,i,c]+a2*I[j+1,i+1,c]+a3*I[j+1,i+2,c])+b3*(a0*I[j+2,i-1,c]+a1*I[j+2,i,c]+a2*I[j+2,i+1,c]+a3*I[j+2,i+2,c])
                    lo=min(I[j,i,c],I[j,i+1,c],I[j+1,i,c],I[j+1,i+1,c]); hi=max(I[j,i,c],I[j,i+1,c],I[j+1,i,c],I[j+1,i+1,c]); out[y,x,c]+=wt*min(max(q,lo*.98),hi*1.02)
@njit(**FM)
def _dil(o,z,r,q): # 縁は手前の物の動きに合わせる
    h,w=z.shape
    for y in prange(h):
        for x in range(w):
            b=z[y,x]*.985; p=0; g=0; Y=int(y); X=int(x)
            for j in range(-r,r+1):
                for i in range(-r,r+1):
                    v=Y+j; u=X+i
                    if v>=0 and v<h and u>=0 and u<w and z[v,u]<b: b=z[v,u]; p=j; g=i
            q[y,x,0]=o[Y+p,X+g,0]; q[y,x,1]=o[Y+p,X+g,1]
class Key:
    def __init__(s,path,back=330.,margin=48): # back: 何もない所の奥行き(cm)
        d=np.load(path); c=d['cam']; im=d['rgb'].astype(np.float32); q=W/c[17]; s.M=c[:16].reshape(4,4); s.f=c[16]*q; s.sx,s.sy=c[19]*q,c[20]*q; s.im=im if im.shape[1]==W else np.maximum(cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC),0)
        R=lambda a,i=cv2.INTER_NEAREST: a if a.shape[1]==W//2 else cv2.resize(a,(W//2,H//2),interpolation=i)
        z=R(d['z']).copy(); no=~(z<1e6); z[no]=back; dn=R(d['dn'].astype(np.float32)); dp=R(d['dp'].astype(np.float32))
        if 'a' in d.files:
            a=d['a'].astype(np.float32)/255; a=a if a.shape[1]==W else np.clip(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),0,1); s.im=np.dstack([s.im,a]); ds,lb=cv2.distanceTransformWithLabels(no.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); iy,ix=np.nonzero(~no); L=np.zeros(lb.max()+1,np.int64); L[lb[iy,ix]]=np.arange(len(iy)); k=no&(ds<margin); j=L[lb[k]]; z[k]=z[iy[j],ix[j]]; dn=dn.copy(); dp=dp.copy(); dn[k]=dn[iy[j],ix[j]]; dp[k]=dp[iy[j],ix[j]] # 産毛のある縁どりは手と一緒に動かす
        s.im=np.ascontiguousarray(s.im,np.float32); s.z=z.astype(np.float32); s.dn=dn; s.dp=dp
def world(K): h,w=H//2,W//2; u=(np.arange(w,dtype=np.float32)+.5)*2-W/2+K.sx; v=(np.arange(h,dtype=np.float32)+.5)*2-H/2-K.sy; P=np.stack([(u[None]/K.f)*K.z,-(v[:,None]/K.f)*K.z,-K.z],-1); Mi=np.linalg.inv(K.M).astype(np.float32); return P@Mi[:3,:3].T+Mi[:3,3]
def proj(M,f,P,sx=0.,sy=0.): C=P@M[:3,:3].T.astype(np.float32)+M[:3,3].astype(np.float32); z=np.maximum(-C[...,2],1e-3); return C[...,0]/z*f+W/2-sx,-C[...,1]/z*f+H/2+sy,z # 場所 → 画素
def flow(A,B,d,r=2): P=world(A)+d; x,y,_=proj(B.M,B.f,P,B.sx,B.sy); h,w=H//2,W//2; o=np.empty((h,w,2),np.float32); o[...,0]=x-(np.arange(w)+.5)*2; o[...,1]=y-((np.arange(h)+.5)*2)[:,None]; q=np.empty_like(o); _dil(o,A.z,r,q); return q
def flowt(K,M,f,D,r=2): P=world(K); P=P+D(P); x,y,_=proj(M,f,P); h,w=H//2,W//2; o=np.empty((h,w,2),np.float32); o[...,0]=x-(np.arange(w)+.5)*2; o[...,1]=y-((np.arange(h)+.5)*2)[:,None]; q=np.empty_like(o); _dil(o,K.z,r,q); return q # その瞬間のカメラと動きに合わせた画素の動き
def mixcam(A,B,u):
    from scipy.spatial.transform import Rotation as Ro,Slerp; Ra,Rb=A.M[:3,:3],B.M[:3,:3]; ca,cb=-Ra.T@A.M[:3,3],-Rb.T@B.M[:3,3]; R=Slerp([0,1],Ro.from_matrix(np.stack([Ra,Rb])))([u]).as_matrix()[0]; c=ca*(1-u)+cb*u; M=np.eye(4); M[:3,:3]=R; M[:3,3]=-R@c; return M,A.f*(1-u)+B.f*u
class Seq: # 静止画の列。frame(t) で間のコマ。bg(M,f,t) → 背景
    def __init__(s,name,times,bg=None,live=None,exact=False,ease=None,**k): s.live=live; s.exact=exact or live is not None; s.ease=ease or (lambda u:u); s.name=name; s.t=[t for t in times if os.path.exists(f'{KF}{name}_{t:g}.npz')] if 'KF' not in os.environ else sorted(float(os.path.basename(p)[len(name)+1:-4]) for p in __import__('glob').glob(f'{KF}{name}_*.npz')); s.k=k; s.c={}; s.fl={}; s.bg=bg; s.o=None
    def key(s,i):
        if i not in s.c:
            for j in list(s.c):
                if abs(j-i)>1: del s.c[j]
            s.c[i]=Key(f'{KF}{s.name}_{s.t[i]:g}.npz',**s.k)
        return s.c[i]
    def frame(s,t,zx=1.,ox=0.,oy=0.):
        T=s.t; i=int(np.clip(np.searchsorted(T,t,side='right')-1,0,max(0,len(T)-2))); u=float(np.clip((t-T[i])/(T[i+1]-T[i]),0,1)) if len(T)>1 else 0.; A=s.key(i); B=s.key(min(i+1,len(T)-1))
        n=A.im.shape[2]; s.cam=mixcam(A,B,u)
        if s.o is None or s.o.shape[2]!=n: s.o=np.empty((H,W,n),np.float32)
        if s.exact:
            e=s.ease(u); L=s.live or (lambda P,t:0.); tb=T[min(i+1,len(T)-1)]; fa=flowt(A,*s.cam,lambda P:A.dn*e+L(P,t)-L(P,T[i])); fb=flowt(B,*s.cam,lambda P:B.dp*(1-e)+L(P,t)-L(P,tb)) if len(T)>1 else fa; betweenx(A.im,B.im,fa,fb,u,s.o,zx,ox,oy)
        else:
            if i not in s.fl: s.fl={i:(flow(A,B,A.dn),flow(B,A,B.dp))}
            fa,fb=s.fl[i]; between4(A.im,B.im,fa,fb,u,s.o,zx,ox,oy)
        if n==3: return s.o.copy()
        return over(s.o,s.bg(*s.cam,t) if s.bg else np.zeros((H,W,3),np.float32))
@njit(**FM)
def over(F,B):
    o=np.empty_like(B)
    for y in prange(F.shape[0]):
        for x in range(F.shape[1]):
            a=1-min(max(F[y,x,3],0.),1.)
            for c in range(3): o[y,x,c]=F[y,x,c]+a*B[y,x,c]
    return o
