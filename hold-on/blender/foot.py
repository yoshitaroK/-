"""足あと: 体の足の裏の形から、泥や灰についた跡の深さを作る。単位 m"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from body import *; import numba as nb; from noise import noise,fbm
@nb.njit(cache=True)
def zmin(P,F,x0,y0,h,nx,ny): # 三角形を格子に落として、いちばん低い高さを残す
    o=np.full((ny,nx),9.,np.float32)
    for f in F:
        a,b,c=P[f[0]],P[f[1]],P[f[2]]; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-14: continue
        i0=max(0,int((min(a[0],b[0],c[0])-x0)/h)); i1=min(nx-1,int((max(a[0],b[0],c[0])-x0)/h)+1); j0=max(0,int((min(a[1],b[1],c[1])-y0)/h)); j1=min(ny-1,int((max(a[1],b[1],c[1])-y0)/h)+1)
        for j in range(j0,j1+1):
            for i in range(i0,i1+1):
                x=x0+i*h; y=y0+j*h; u=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/d; v=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/d
                if u>=-1e-6 and v>=-1e-6 and u+v<=1.000001: z=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]); o[j,i]=min(o[j,i],z)
    return o
_S={}
def sole(kind='female',h=.0008,kid=0.): # 左足。前(つま先)が +y、原点は足の長さの中心
    if (kind,kid) in _S: return _S[kind,kid]
    g=np.load(HB+f'rig2_{kind}.npz'); V,F,W=g['V'],g['F'],g['W']; J=joints(kind)['footL']; ix=(W[:,BN.index('footL')]>.3)|((V[:,0]>.02)&(V[:,2]<.075)); Fk=F[ix[F].all(1)]; d=(J[1]-J[0])[:2]; d/=np.linalg.norm(d); s=np.array([d[1],-d[0]]); P=np.c_[(V[:,:2]-J[0][:2])@s,(V[:,:2]-J[0][:2])@d,V[:,2]]; used=np.unique(Fk); y0,y1=P[used,1].min(),P[used,1].max(); L=y1-y0; P[:,1]-=(y0+y1)/2; P[:,0]-=np.median(P[used,0]); P[:,2]-=P[used,2].min()
    P/=L; P[:,0]*=-1 # 長さ1に。x=体の内側が +
    if kid: P[:,0]*=1+.18*kid; P[:,2]*=1-.35*kid*np.exp(-((P[:,1]+.02)/.16)**2) # 幼い子は幅が広く、土ふまずが浅い
    T=np.r_[Fk[:,[0,1,2]],Fk[:,[0,2,3]]]; n=int(1.3/h/4); hh=1.3/n; S=np.minimum(zmin(P,T,-.65,-.65,hh,n+1,n+1),.5); vv=np.linspace(-.65,.65,n+1)[:,None]; lo=lambda a,b: np.sort(S[((vv>a)&(vv<b))[:,0]].ravel())[:400].mean(); S=np.where(S<.5,S-lo(-.47,-.30)-(vv+.38)/.58*(lo(.12,.28)-lo(-.47,-.30)),S); _S[kind,kid]=(S.astype(np.float32),hh); return _S[kind,kid]
def bil(S,x,y): i=np.clip(np.floor(x).astype(int),0,S.shape[1]-2); j=np.clip(np.floor(y).astype(int),0,S.shape[0]-2); u=np.clip(x-i,0,1); v=np.clip(y-j,0,1); return (S[j,i]*(1-u)+S[j,i+1]*u)*(1-v)+(S[j+1,i]*(1-u)+S[j+1,i+1]*u)*v
def press(X,Y,steps,soft=.0022): # steps: (x, y, 向き(度, +Y から時計回り), 左右(+1左), 長さ, 深さ, 種類, 子どもらしさ)。地面の高さの変化を返す
    X=np.asarray(X,float); Y=np.asarray(Y,float); D=np.zeros(X.shape); 
    for k,(x,y,a,sd,L,dp,kind,kid) in enumerate(steps):
        S,hh=sole(kind,kid=kid); a=np.radians(a); f=np.array([np.sin(a),np.cos(a)]); r=np.array([np.cos(a),-np.sin(a)]); m=(np.abs(X-x)<L)&(np.abs(Y-y)<L); 
        if not m.any(): continue
        import cv2; dx,dy=X[m]-x,Y[m]-y; u=(dx*r[0]+dy*r[1])/L*(-sd); v=(dx*f[0]+dy*f[1])/L; w=noise(np.stack([dx*9/L*.25,dy*9/L*.25,0*dx+k*3.7],1),k)*.010; I=cv2.GaussianBlur(np.minimum(0,S*L-dp).astype(np.float32),(0,0),soft/L/hh); pit=bil(I,(u+w+.65)/hh,(v+w*.7+.65)/hh)
        # 押しのけられた土の盛り上がり
        wd=S.shape[0]; M=(S*L<dp).astype(np.float32); bl=cv2.GaussianBlur(M,(0,0),wd*.035); bl2=cv2.GaussianBlur(M,(0,0),wd*.012); rim=np.clip(bl-.0,0,1)*np.clip(1-bl2*1.25,0,1); rr=bil(rim,(u+.65)/hh,(v+.65)/hh)*dp*.9*(1+.5*noise(np.stack([dx*60,dy*60,0*dx],1),k+9)); t=pit+rr; D[m]=np.where(pit<-1e-4,np.minimum(D[m],pit),D[m]+rr)
    return D
def trail(P0,d,n0,n1,step,width,L,dp,kind='female',kid=0.,seed=0,toe=8.,ph=0.): # まっすぐ歩いた跡。d: 進む向き(単位ベクトル) 左右交互
    r=np.random.default_rng(seed); a=np.degrees(np.arctan2(d[0],d[1])); lf=np.array([-d[1],d[0]]); o=[]
    for k in range(n0,n1): sd=1 if k%2==0 else -1; p=np.array(P0)+np.array(d)*(k+ph)*step+lf*sd*width/2+r.normal(0,.008,2); o.append((p[0],p[1],a-sd*toe+r.normal(0,2),sd,L,dp*r.uniform(.85,1.15),kind,kid))
    return o
if __name__=='__main__':
    import cv2; X,Y=np.meshgrid(np.linspace(-.3,.3,900),np.linspace(.3,-.3,900)); D=press(X,Y,[(-.12,0,8,1,.25,.022,'female',0),(.08,.03,-8,-1,.25,.022,'female',0),(.22,-.02,-6,-1,.14,.014,'female',1.)]); gy,gx=np.gradient(D/(.6/900)); s=np.clip(.55-.8*gx+.5*gy,0,1); cv2.imwrite(HB+'foot.png',(s*255).astype(np.uint8)); print(D.min(),D.max())
