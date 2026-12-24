"""夜の地球と日の出(213〜222秒)。大気の光は、空気の散らばりを計算して出す。地図の画像は NASA"""
from fx import *; from numba import njit,prange
D_=H_+'/nasa/npm/package/example/'
RG,RA=6371.,6531.; BR=np.array([3.8e-3,8.8e-3,21.6e-3]); BM=2.0e-3; BO=np.array([.40e-3,1.17e-3,.053e-3])
@njit(fastmath=True,inline='always')
def sph(ox,oy,oz,dx,dy,dz,r): b=ox*dx+oy*dy+oz*dz; c=ox*ox+oy*oy+oz*oz-r*r; q=b*b-c; return (-1.,-1.) if q<0 else (-b-np.sqrt(q),-b+np.sqrt(q))
@njit(fastmath=True)
def opt(x,y,z,sx,sy,sz,n): # 太陽まで通る空気の量。地球の影なら -1
    a,b=sph(x,y,z,sx,sy,sz,RG)
    if a>0: return -1.,0.,0.
    _,b=sph(x,y,z,sx,sy,sz,RA); d=b/n; r=0.; m=0.; o=0.
    for i in range(n): t=(i+.5)*d; h=np.sqrt((x+sx*t)**2+(y+sy*t)**2+(z+sz*t)**2)-RG; h=max(h,0.); r+=np.exp(-h/12.8)*d; m+=np.exp(-h/2.4)*d; o+=max(0.,1-abs(h-40.)/24.)*d
    return r,m,o
@njit(fastmath=True,parallel=True,cache=True)
def air(o,tr,O,X,Y,Z,f,S,cy,BR,BO,BM): # 大気: 散乱光と、向こうの光の通り具合
    h,w=o.shape[:2]
    for y in prange(h):
        for x in range(w):
            u=(x+.5-w/2)/f; v=-(y+.5-h/2-cy)/f; dx=X[0]*u+Y[0]*v+Z[0]; dy=X[1]*u+Y[1]*v+Z[1]; dz=X[2]*u+Y[2]*v+Z[2]; l=1/np.sqrt(dx*dx+dy*dy+dz*dz); dx*=l; dy*=l; dz*=l; a,b=sph(O[0],O[1],O[2],dx,dy,dz,RA)
            for c in range(3): o[y,x,c]=0.; tr[y,x,c]=1.
            if b<=0: continue
            a=max(a,0.); g,_=sph(O[0],O[1],O[2],dx,dy,dz,RG)
            if g>0: b=min(b,g)
            n=20; d=(b-a)/n; r=0.; m=0.; z=0.; mu=dx*S[0]+dy*S[1]+dz*S[2]; pr=.0597*(1+mu*mu); g_=.80; pm=.1194*(1-g_*g_)*(1+mu*mu)/((2+g_*g_)*(1+g_*g_-2*g_*mu)**1.5)
            for i in range(n):
                t=a+(i+.5)*d; px=O[0]+dx*t; py=O[1]+dy*t; pz=O[2]+dz*t; q=max(np.sqrt(px*px+py*py+pz*pz)-RG,0.); hr=np.exp(-q/12.8)*d; hm=np.exp(-q/2.4)*d; r+=hr; m+=hm; z+=max(0.,1-abs(q-40.)/24.)*d; sr,sm,so=opt(px,py,pz,S[0],S[1],S[2],7)
                if sr<0: continue
                for c in range(3): e=np.exp(-(BR[c]*(r+sr)+BM*1.1*(m+sm)+BO[c]*(z+so))); o[y,x,c]+=e*(BR[c]*pr*hr+BM*pm*hm)
            for c in range(3): tr[y,x,c]=np.exp(-(BR[c]*r+BM*1.1*m+BO[c]*z))
@njit(fastmath=True,inline='always')
def tex(I,u,v,c): h,w=I.shape[:2]; p=(u%1.)*w-.5; q=min(max(v*h-.5,0.),h-1.001); i=int(np.floor(p)); j=int(q); s=p-i; t=q-j; a=i%w; b=(i+1)%w; return (I[j,a,c]*(1-s)+I[j,b,c]*s)*(1-t)+(I[j+1,a,c]*(1-s)+I[j+1,b,c]*s)*t
@njit(fastmath=True,parallel=True,cache=True)
def ground(o,al,O,X,Y,Z,f,S,cy,rot,crot,D,N,C,R,t):
    h,w=o.shape[:2]
    for y in prange(h):
        for x in range(w):
            u=(x+.5-w/2)/f; v=-(y+.5-h/2-cy)/f; dx=X[0]*u+Y[0]*v+Z[0]; dy=X[1]*u+Y[1]*v+Z[1]; dz=X[2]*u+Y[2]*v+Z[2]; l=1/np.sqrt(dx*dx+dy*dy+dz*dz); dx*=l; dy*=l; dz*=l; b=O[0]*dx+O[1]*dy+O[2]*dz; q=np.sqrt(max(O[0]**2+O[1]**2+O[2]**2-b*b,0.)); al[y,x]=min(max((RG-q)*l*0+(RG-q)/(abs(b)/f)+.5,0.),1.)
            for c in range(3): o[y,x,c]=0.
            g,_=sph(O[0],O[1],O[2],dx,dy,dz,RG)
            if g<0: continue
            nx=(O[0]+dx*g)/RG; ny=(O[1]+dy*g)/RG; nz=(O[2]+dz*g)/RG; lon=np.arctan2(ny,nx)/(2*np.pi); la=.5-np.arcsin(min(max(nz,-1.),1.))/np.pi; s=nx*S[0]+ny*S[1]+nz*S[2]; day=min(max((s+.03)/.16,0.),1.); day=day*day*(3-2*day)*max(s+.05,0.); cl=tex(C,lon+crot,la,0); sh=tex(C,lon+crot+.0012,la,0)
            nt=min(max((.05-s)/.18,0.),1.); mu=abs(dx*nx+dy*ny+dz*nz); m=.35+.65*mu; ml=max(0.,nx*O[3]+ny*O[4]+nz*O[5])**.8
            for c in range(3): a=tex(D,lon+rot,la,c); e=tex(N,lon+rot,la,0); o[y,x,c]=(a*(1-.55*sh)*(1-cl)+cl*.80)*day*1.25+max(e-.004,0.)*nt*(1-.55*cl)*m*.55*(1. if c==0 else .60 if c==1 else .26)+nt*ml*(a*(1-.7*cl)*.066+cl*.034+.0010)*(.46 if c==0 else .80 if c==1 else 1.62)
@njit(fastmath=True,cache=True)
def lights(o,P,B,Cc,T,O,X,Y,Z,f,S,cy,C,crot,t,k): # 街の灯り。1つずつ点で打つ
    h,w=o.shape[:2]
    for i in range(len(P)):
        x,y,z=P[i]; vx=O[0]-x*RG; vy=O[1]-y*RG; vz=O[2]-z*RG; l=np.sqrt(vx*vx+vy*vy+vz*vz); mu=(vx*x+vy*y+vz*z)/l
        if mu<.03: continue
        s=x*S[0]+y*S[1]+z*S[2]; n=min(max((.03-s)/.14,0.),1.)
        if n<=0: continue
        zc=-(vx*Z[0]+vy*Z[1]+vz*Z[2]); px=-(vx*X[0]+vy*X[1]+vz*X[2])/zc*f+w/2; py=(vx*Y[0]+vy*Y[1]+vz*Y[2])/zc*f+h/2+cy
        if px<4 or py<4 or px>w-5 or py>h-5: continue
        cl=tex(C,np.arctan2(y,x)/(2*np.pi)+crot,.5-np.arcsin(z)/np.pi,0); a=B[i]*n*(1-.80*cl)*(.25+.75*mu)*np.exp(-.10/max(mu,.06))*(1+.22*np.sin(t*(3.+4.*T[i])+60.*T[i])); r=(.62+.42*min(B[i],3.)**.5)*k; r=max(r,.55); R=int(r*2.6)+1; ix=int(px); iy=int(py); q=a/(r*r)
        for v in range(iy-R,iy+R+1):
            for u in range(ix-R,ix+R+1):
                g=q*np.exp(-((u+.5-px)**2+(v+.5-py)**2)/(r*r))
                for c in range(3): o[v,u,c]+=g*Cc[i,c]
class Earth:
    def __init__(s): # 回転の向き: rot=0 で経度0度が +X
        g=lambda p: (cv2.imread(D_+p,cv2.IMREAD_UNCHANGED).astype(np.float32)/255); a=g('img/earth-blue-marble.jpg')[...,::-1]; s.D=np.ascontiguousarray(a**2.2); a=g('img/earth-night.jpg')[...,::-1]; s.N=np.ascontiguousarray(a**2.2); a=g('clouds/clouds.png'); a=a[...,3] if a.ndim==3 and a.shape[2]==4 else a.reshape(a.shape[0],a.shape[1],-1)[...,0]; s.C=np.ascontiguousarray((a**1.1)[...,None]); s.R=np.random.default_rng(3).random((256,256)).astype(np.float32); s.pts(); g=0
        g=np.random.default_rng(17); n=15000; hh,ww=int(H*1.12),int(W*1.12); q=np.zeros((hh,ww,3),np.float32); m=g.pareto(1.25,n)*.045+.012; m=np.minimum(m,2.6); T=g.random(n)[:,None]; c=np.where(T<.5,np.array([[.86,.92,1.]]),np.where(T<.8,np.array([[1.,.97,.92]]),np.array([[1.,.82,.62]]))).astype(np.float32); discs(q,g.uniform(0,ww,n).astype(np.float32),g.uniform(0,hh,n).astype(np.float32),(.72+.62*m**.5).astype(np.float32),c*m[:,None].astype(np.float32),np.full(n,1.5,np.float32),np.full(n,.75,np.float32),True); s.sk=q # くっきりした星の点
    def pts(s): # 夜の画像の明るさに合わせて、灯りを散らす
        g=np.random.default_rng(8); h,w=s.N.shape[:2]; L=np.maximum(s.N[...,0]-.010,0)*(s.N[...,0]>.55*s.N[...,2]); la=(np.arange(h)+.5)/h; p=(L**.42*np.sin(la*np.pi)[:,None]).ravel(); p/=p.sum(); n=420000; i=g.choice(h*w,n,p=p); y,x=np.divmod(i,w); v=(y+.5+g.normal(0,.42,n))/h; u=(x+.5+g.normal(0,.42,n))/w; lon=(u-.5)*2*np.pi; lat=(.5-v)*np.pi; s.P=np.stack([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)],1).astype(np.float64); s.B=(np.clip(L.ravel()[i],.01,1)**.35*g.lognormal(-1.55,.95,n)).astype(np.float32); T=g.random(n); s.T=T.astype(np.float32); c=np.where(T[:,None]<.62,np.array([[1.,.60,.24]]),np.where(T[:,None]<.9,np.array([[1.,.80,.52]]),np.array([[.80,.92,1.]]))); s.Cc=c.astype(np.float32)
    def frame(s,t,W_=W,H__=H):
        u=(t-213)/9.; e=u*u*(3-2*u); lon,lat=np.radians(27+9*u),np.radians(-11-5*u); dist=RG*(2.55+.62*e); O=dist*np.array([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)]); z=-O/np.linalg.norm(O); up=np.array([0,0,1.]); x=np.cross(z,up); x/=np.linalg.norm(x); y=np.cross(x,z); ro=np.radians(-12); x,y=x*np.cos(ro)+y*np.sin(ro),y*np.cos(ro)-x*np.sin(ro)
        f=W_*1.02; cy=H__*(.585-.12*e); a=np.radians(np.interp(t,[212,218,222.8],[19.3,20.5,21.6])); S=z*np.cos(a)+(y*.955+x*.30)*np.sin(a); S/=np.linalg.norm(S); mo=-z*.55-x*.75+y*.30; mo/=np.linalg.norm(mo); O6=np.r_[O,mo] # 引いていくと、地球のうしろから太陽が顔を出す。月は手前の左
        o=np.empty((H__,W_,3),np.float32); al=np.empty((H__,W_),np.float32); ground(o,al,O6,x,y,z,float(f),S,float(cy),0.5,.5+.0002*(t-213),s.D,s.N,s.C,s.R,t); w2,h2=W_//2,H__//2; A=np.empty((h2,w2,3),np.float32); T=np.empty_like(A); air(A,T,O,x,y,z,float(f/2),S,float(cy/2),BR,BO,BM); A=cv2.resize(A,(W_,H__),interpolation=cv2.INTER_CUBIC); T=cv2.resize(T,(W_,H__),interpolation=cv2.INTER_CUBIC)
        k=W_/W; lights(o,s.P,s.B*np.float32(k*k*.85),s.Cc,s.T,O,x,y,z,float(f),S,float(cy),s.C,.5+.0002*(t-213),t,k**.5*1.0); sh=s.sk if k==1 else cv2.resize(s.sk,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); ox,oy=int(30*k*u),int(60*k); bg=sh[oy:oy+H__,ox:ox+W_]*np.float32(.46*(1-.80*float(ss(217,219.5,t)))); o=o*al[...,None]*T+bg*(1-al[...,None])*np.clip(T,0,1)**2+np.maximum(A,0)*np.float32(30.)
        # 太陽そのものと、広がる光
        q=np.array([S@x,S@y,S@z]); sx=q[0]/q[2]*f+W_/2; sy=-q[1]/q[2]*f+H__/2+cy; b=-(O@S); per=np.sqrt(dist**2-b*b); vis=float(ss(RG+4,RG+70,per)); yy,xx=np.mgrid[0:H__,0:W_].astype(np.float32); r=np.hypot(xx-sx,yy-sy)/k; ang=np.arctan2(yy-sy,xx-sx); ray=np.zeros_like(r); [ray.__iadd__(c*np.cos(ang*n+p)) for n,c,p in ((2,.10,1.1),(5,.12,.4),(9,.13,2.2),(14,.12,.9),(23,.10,4.),(37,.08,1.7),(58,.06,3.1))]; ray=np.exp(ray*1.05*np.clip(r/140.,0,1)); g=vis*(34*np.exp(-(r/23)**2)+2.7*np.exp(-r/75.)*ray); g1=vis*(.30*np.exp(-r/270.)*ray+.008*np.exp(-r/1200.))
        nx,ny=sx-W_/2,sy-(H__/2+cy); l=np.hypot(nx,ny); rr=f*RG/np.sqrt(dist**2-RG**2); lx,ly=W_/2+nx/l*rr,H__/2+cy+ny/l*rr; dl=np.hypot(xx-lx,yy-ly)/k; rise=float(ss(RG-1100,RG+20,per)); g2=(1-vis*.8)*rise*(.36*np.exp(-dl/130.)+.055*np.exp(-dl/420.))*(1-.80*al); o+=(g[...,None]*np.array([1.,.86,.66],np.float32)+g1[...,None]*np.array([1.,.68,.38],np.float32)+g2[...,None]*np.array([1.,.56,.27],np.float32)).astype(np.float32); s.v=(sx,sy,vis); return o
    def __call__(s,t):
        o=s.frame(t); w=float(ss(219.2,222.5,t))
        if w>0: d=np.hypot(np.arange(W,dtype=np.float32)[None]-s.v[0],np.arange(H,dtype=np.float32)[:,None]-s.v[1]); o+=((w**1.4*(5.5*np.exp(-(d/(240+2700*w))**1.25)+1.1*w*w))[...,None]*np.array([1.,.46,.115],np.float32)).astype(np.float32) # 太陽から広がる金色の光に包まれて、次の場面へ
        return finish(o,int(t*24),ev=.42+.10*w,con=1.12,sat=1.14+.16*w,vig=.22,bl=.08,hal=.05,thr=1.2)
if __name__=='__main__':
    import time; E=Earth(); R=[]
    full=os.environ.get('FULL')
    for t in [float(a) for a in sys.argv[2:]]: t0=time.time(); o=E.frame(t,*((W,H) if full else (960,540))); print(t,'%.1f秒'%(time.time()-t0),[round(float(v),1) for v in E.v]); q=np.maximum(o*1.3,0); q=q*(2.51*q+.03)/(q*(2.43*q+.59)+.14); R.append((np.clip(q,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1]); full and cv2.imwrite(f'{full}{t:g}.png',R[-1])
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]),[1,90])
