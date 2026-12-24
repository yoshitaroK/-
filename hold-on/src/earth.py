"""夜の地球と日の出(213〜222秒)。大気の光は、空気の散らばりを計算して出す。地図の画像は NASA"""
from fx import *; from numba import njit,prange
D_=H_+'/nasa/npm/package/example/'
RG,RA=6371.,6471.; BR=np.array([5.8e-3,13.5e-3,33.1e-3]); BM=3.2e-3; BO=np.array([.65e-3,1.88e-3,.085e-3])
@njit(fastmath=True,inline='always')
def sph(ox,oy,oz,dx,dy,dz,r): b=ox*dx+oy*dy+oz*dz; c=ox*ox+oy*oy+oz*oz-r*r; q=b*b-c; return (-1.,-1.) if q<0 else (-b-np.sqrt(q),-b+np.sqrt(q))
@njit(fastmath=True)
def opt(x,y,z,sx,sy,sz,n): # 太陽まで通る空気の量。地球の影なら -1
    a,b=sph(x,y,z,sx,sy,sz,RG)
    if a>0: return -1.,0.,0.
    _,b=sph(x,y,z,sx,sy,sz,RA); d=b/n; r=0.; m=0.; o=0.
    for i in range(n): t=(i+.5)*d; h=np.sqrt((x+sx*t)**2+(y+sy*t)**2+(z+sz*t)**2)-RG; h=max(h,0.); r+=np.exp(-h/8.)*d; m+=np.exp(-h/1.2)*d; o+=max(0.,1-abs(h-25.)/15.)*d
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
                t=a+(i+.5)*d; px=O[0]+dx*t; py=O[1]+dy*t; pz=O[2]+dz*t; q=max(np.sqrt(px*px+py*py+pz*pz)-RG,0.); hr=np.exp(-q/8.)*d; hm=np.exp(-q/1.2)*d; r+=hr; m+=hm; z+=max(0.,1-abs(q-25.)/15.)*d; sr,sm,so=opt(px,py,pz,S[0],S[1],S[2],7)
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
            uu=(lon+rot)*4096.; vv=la*2048.; k=int(np.floor(uu*1.6)); j=int(np.floor(vv*1.6)); r1=R[j&255,k&255]; gl=.35+2.6*r1**5+.55*R[(j>>1)&255,(k>>1)&255]; tw=.90+.10*np.sin(t*(2+5*r1)+40*r1); nt=min(max((.05-s)/.18,0.),1.); mu=abs(dx*nx+dy*ny+dz*nz); m=.35+.65*mu
            for c in range(3): a=tex(D,lon+rot,la,c); e=tex(N,lon+rot,la,c); o[y,x,c]=((a*(1-.55*sh)*(1-cl)+cl*.80)*day*1.25+max(e-.035,0.)*gl*tw*nt*(1-.62*cl)*m*3.4*(1. if c==0 else .70 if c==1 else .40)+(.0011+.0022*cl)*(.7 if c==0 else .95 if c==1 else 1.5))
class Earth:
    def __init__(s): # 回転の向き: rot=0 で経度0度が +X
        g=lambda p: (cv2.imread(D_+p,cv2.IMREAD_UNCHANGED).astype(np.float32)/255); a=g('img/earth-blue-marble.jpg')[...,::-1]; s.D=np.ascontiguousarray(a**2.2); a=g('img/earth-night.jpg')[...,::-1]; s.N=np.ascontiguousarray(a**2.2); a=g('clouds/clouds.png'); a=a[...,3] if a.ndim==3 and a.shape[2]==4 else a.reshape(a.shape[0],a.shape[1],-1)[...,0]; s.C=np.ascontiguousarray((a**1.1)[...,None]); s.R=np.random.default_rng(3).random((256,256)).astype(np.float32); s.st=np.load(H_+'/sky/mwg.npy',mmap_mode='r')
        sk=np.asarray(s.st[300:300+3400,900:900+5200],np.float32); s.sk=cv2.resize(sk,(int(W*1.15),int(W*1.15*3400/5200)),interpolation=cv2.INTER_AREA)
    def frame(s,t,W_=W,H__=H):
        u=(t-213)/9.; e=u*u*(3-2*u); lon,lat=np.radians(22+16*u),np.radians(14-3*u); dist=RG*(2.55+.55*e); O=dist*np.array([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)]); z=-O/np.linalg.norm(O); up=np.array([0,0,1.]); x=np.cross(z,up); x/=np.linalg.norm(x); y=np.cross(x,z); ro=np.radians(-14); x,y=x*np.cos(ro)+y*np.sin(ro),y*np.cos(ro)-x*np.sin(ro)
        f=W_*1.02; cy=H__*(.30-.05*e); a=np.radians(np.interp(t,[212,216.5,219.5,222.8],[29.5,24.2,20.6,16.2])); S=z*np.cos(a)+y*np.sin(a)+x*np.sin(a)*.32; S/=np.linalg.norm(S) # 太陽は地球のうしろから、左上のふちに顔を出す
        o=np.empty((H__,W_,3),np.float32); al=np.empty((H__,W_),np.float32); ground(o,al,O,x,y,z,float(f),S,float(cy),0.5,.5+.0002*(t-213),s.D,s.N,s.C,s.R,t); w2,h2=W_//2,H__//2; A=np.empty((h2,w2,3),np.float32); T=np.empty_like(A); air(A,T,O,x,y,z,float(f/2),S,float(cy/2),BR,BO,BM); A=cv2.resize(A,(W_,H__),interpolation=cv2.INTER_CUBIC); T=cv2.resize(T,(W_,H__),interpolation=cv2.INTER_CUBIC)
        k=W_/W; sh=s.sk if k==1 else cv2.resize(s.sk,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); ox,oy=int(30*k*u),int(60*k); bg=sh[oy:oy+H__,ox:ox+W_]*np.float32(.30*(1-.75*e)); o=o*al[...,None]*T+bg*(1-al[...,None])*np.clip(T,0,1)**2+np.maximum(A,0)*np.float32(17.)
        # 太陽そのものと、広がる光
        q=np.array([S@x,S@y,S@z]); sx=q[0]/q[2]*f+W_/2; sy=-q[1]/q[2]*f+H__/2+cy; b=-(O@S); per=np.sqrt(dist**2-b*b); vis=float(ss(RG+4,RG+70,per)); yy,xx=np.mgrid[0:H__,0:W_].astype(np.float32); r=np.hypot(xx-sx,yy-sy)/(k); ang=np.arctan2(yy-sy,xx-sx); ray=.75+.25*np.cos(ang*6+.4)**8+.12*np.cos(ang*14+1)**6; g=vis*(30*np.exp(-(r/26)**2)+3.2*np.exp(-r/95.)*ray+.60*np.exp(-r/420.)*ray+.22*np.exp(-r/1500.)); g2=.35*(1-vis)*np.exp(-r/330.)*float(ss(213,217,t)); o+=(g[...,None]*np.array([1.,.80,.55],np.float32)+g2[...,None]*np.array([1.,.55,.26],np.float32)).astype(np.float32); s.v=(sx,sy,vis); return o
    def __call__(s,t): o=s.frame(t); w=float(ss(219.8,222.6,t)); o+=np.array([1.,.72,.42],np.float32)*np.float32(w**2*2.6); return finish(o,int(t*24),ev=.35+.5*w,con=1.12,sat=1.12,vig=.22,bl=.08,hal=.05,thr=1.2)
if __name__=='__main__':
    import time; E=Earth(); R=[]
    for t in [float(a) for a in sys.argv[2:]]: t0=time.time(); o=E.frame(t,960,540); print(t,'%.1f秒'%(time.time()-t0),[round(float(v),1) for v in E.v]); q=np.maximum(o*1.3,0); q=q*(2.51*q+.03)/(q*(2.43*q+.59)+.14); R.append((np.clip(q,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1])
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]),[1,90])
