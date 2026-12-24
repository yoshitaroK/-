"""奥行きごとに描いた層(草むら)を、いまのカメラから見た場所へ動かして重ねる。面ごとに正しい遠近で動き、風で根もとより先が大きく揺れる"""
from core import *; from core import H_
@njit(**FM)
def _plate(o,I,b0,M0,f0,w0,h0,C,R,f,yp,amp,LS,LG,x0,dx_):
    h,w=o.shape[:2]; ph,pw=I.shape[:2]; F=np.float32; nl=len(LS); f2,f3,f4,f5,h_=F(2),F(3),F(4),F(5),F(.5); l_,u_=F(.96),F(1.04)
    for y in prange(h):
        dv=-(y+.5-h*.5)/f; ok=False
        for x in (0,w>>1,w-1): # この行に層が写るか
            du=(x+.5-w*.5)/f; dy=R[0,1]*du+R[1,1]*dv-R[2,1]
            if dy<=1e-4: ok=True; continue
            s=(yp-C[1])/dy; Z=C[2]+s*(R[0,2]*du+R[1,2]*dv-R[2,2]); X=C[0]+s*(R[0,0]*du+R[1,0]*dv-R[2,0]); q2=-(M0[2,0]*X+M0[2,1]*yp+M0[2,2]*Z+M0[2,3]); v=-(M0[1,0]*X+M0[1,1]*yp+M0[1,2]*Z+M0[1,3])/q2*f0+h0*.5-.5-b0
            if -30<v<ph+30: ok=True
        if not ok: continue
        for x in range(w):
            du=(x+.5-w*.5)/f; dy=R[0,1]*du+R[1,1]*dv-R[2,1]
            if dy<=1e-4: continue
            s=(yp-C[1])/dy; Z=C[2]+s*(R[0,2]*du+R[1,2]*dv-R[2,2]); X=C[0]+s*(R[0,0]*du+R[1,0]*dv-R[2,0]); g=1.
            if amp>0 and Z>.01:
                p=(X-x0)/dx_; k=min(max(int(p),0),nl-2); e=p-k; ws=LS[k]*(1-e)+LS[k+1]*e; q=min(Z,1.2)*2.; a=amp*q*np.sqrt(q)*ws; X-=a; Z+=.35*a*a/max(Z,.1); g=1.+.30*(LG[k]*(1-e)+LG[k+1]*e-.5)*min(1.,Z*2.6)
            q2=-(M0[2,0]*X+M0[2,1]*yp+M0[2,2]*Z+M0[2,3])
            if q2<1e-3: continue
            px=F((M0[0,0]*X+M0[0,1]*yp+M0[0,2]*Z+M0[0,3])/q2*f0+w0*.5-.5); py=F(-(M0[1,0]*X+M0[1,1]*yp+M0[1,2]*Z+M0[1,3])/q2*f0+h0*.5-.5-b0)
            if px<1 or py<1 or px>pw-3.001 or py>ph-1.001: continue
            i=int(px); j=min(int(py),ph-3); u=px-F(i); v=min(py-F(j),F(1))
            if I[j,i,3]+I[j,i+1,3]+I[j+1,i,3]+I[j+1,i+1,3]<=F(.004): continue
            u2=u*u; u3=u2*u; v2=v*v; v3=v2*v; a0=h_*(f2*u2-u-u3); a1=h_*(f2-f5*u2+f3*u3); a2=h_*(u+f4*u2-f3*u3); a3=h_*(u3-u2); c0=h_*(f2*v2-v-v3); c1=h_*(f2-f5*v2+f3*v3); c2=h_*(v+f4*v2-f3*v3); c3=h_*(v3-v2); al=F(0); G=F(g)
            for c in (3,0,1,2):
                p0=I[j,i,c]; p1=I[j,i+1,c]; p2=I[j+1,i,c]; p3=I[j+1,i+1,c]
                r=c0*(a0*I[j-1,i-1,c]+a1*I[j-1,i,c]+a2*I[j-1,i+1,c]+a3*I[j-1,i+2,c])+c1*(a0*I[j,i-1,c]+a1*p0+a2*p1+a3*I[j,i+2,c])+c2*(a0*I[j+1,i-1,c]+a1*p2+a2*p3+a3*I[j+1,i+2,c])+c3*(a0*I[j+2,i-1,c]+a1*I[j+2,i,c]+a2*I[j+2,i+1,c]+a3*I[j+2,i+2,c]); r=min(max(r,min(min(p0,p1),min(p2,p3))*l_),max(max(p0,p1),max(p2,p3))*u_)
                if c==3: al=min(max(r,F(0)),F(1))
                else: o[y,x,c]=o[y,x,c]*(F(1)-al)+r*G
@njit(**FM)
def _lerp(A,B,k,o):
    for y in prange(A.shape[0]):
        for x in range(A.shape[1]):
            for c in range(4): o[y,x,c]=A[y,x,c]*(1-k)+B[y,x,c]*k
class Plates:
    def __init__(s,folder,fog=None,blur={},amp=.07): # fog: (距離, 色)
        s.L={}; s.amp=amp; s.tmp={}
        for k in range(9):
            for e in ('','A','B'):
                p=f'{folder}sav_{k}{e}.npz'
                if not os.path.exists(p): continue
                g=np.load(p); I=g['rgba'].astype(np.float32); I[...,3]=np.clip(I[...,3],0,1); yp=float(g['y'])
                if e: # 人の体の中に入っていた葉は真っ黒なので、まわりの葉の色で埋める
                    b=cv2.morphologyEx(((I[...,3]>.2)&(I[...,:3].max(2)<.0045*I[...,3])).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); b=cv2.dilate(b,np.ones((9,9),np.uint8)).astype(np.float32)[...,None]; q=cv2.GaussianBlur(I*(1-b),(0,0),22); I[...,:3]=np.where((b>0)&(q[...,3:]>1e-4),q[...,:3]/np.maximum(q[...,3:],1e-4)*I[...,3:],I[...,:3])
                if fog: a=1-np.exp(-(yp+5.2)/fog[0]); I[...,:3]=I[...,:3]*(1-a)+I[...,3:]*np.array(fog[1],np.float32)*a
                if blur.get(k): I=cv2.GaussianBlur(I,(0,0),blur[k]*float(g['wh'][0])/1152)
                I=np.minimum(I,6.); s.L[f'{k}{e}']=(np.ascontiguousarray(I),int(g['box'][0]),g['M'].astype(np.float64),float(g['f']),*[int(x) for x in g['wh']],yp)
    def draw(s,o,k,M,f,t,mix=0.): # mix: 人の影の形 A→B
        n=f'{k}' if f'{k}' in s.L else f'{k}A'
        if n not in s.L: return o
        I,b0,M0,f0,w0,h0,yp=s.L[n]
        if n.endswith('A') and f'{k}B' in s.L and mix>.002:
            J=s.L[f'{k}B'][0]
            if mix>.998 or J.shape!=I.shape: I=J
            else: q=s.tmp.setdefault(k,np.empty_like(I)); _lerp(I,J,np.float32(mix),q); I=q
        M=np.asarray(M,np.float64); R=M[:3,:3]; C=-R.T@M[:3,3]; x0,n_=-90.,12000; dx=180./n_; X=x0+np.arange(n_)*dx; g=.5+.5*np.sin(.62*t-.42*X+.7*yp+1.3)*np.cos(.23*t+.17*X-.4*yp); LS=(.62*g+.36*(.3+g)*np.sin(2.2*t-1.7*X+1.7*yp)+.10*np.sin(5.1*t-6.3*X+5.*yp)).astype(np.float64); amp=0. if yp>60 else s.amp
        _plate(o,I,b0,M0,f0,w0,h0,C,R,float(f),yp,amp,LS,g,x0,dx); return o
