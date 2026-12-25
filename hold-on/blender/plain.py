"""足あとの残る地面を作る: python3 plain.py mud|ash|print out.npz 細かさ(1=本番 4=見本)"""
from foot import *; import cv2
CAM=dict(mud=((0,0,2.05),(0,10,1.52),35.),ash=((0,0,1.75),(0,12,1.40),38.),print=((.0,-.56,.50),(.035,.012,-.01),50.)) # 位置, 見る点, レンズ
MUD=dict(P=(-1.55,5.7),d=(np.cos(np.radians(62)),np.sin(np.radians(62))),t0=66.3,dt=.75,step=.95,v=1.9/1.5)
ASH=dict(y=9.4,x0=-3.35,t0=106.4,v=.5,dt=1.,step=.5,dt2=.6667,step2=.3333,t2=106.65)
def view(n,W=3840,H=2160):
    l,t,f=CAM[n]; l,t=np.array(l,float),np.array(t,float); z=(l-t)/np.linalg.norm(l-t); x=np.cross((0,0,1),z); x/=np.linalg.norm(x); y=np.cross(z,x); return l,x,y,z,f/36*W
def grid(n,s): # 画面の細かさに合わせた地面の格子
    l,x,y,z,F=view(n); W,H=3840,2160; nx,ny=int(W*.56/s),int(H*.62/s); u=np.linspace(-W/2*1.06,W/2*1.06,nx); hz=-(-z[2])/y[2]*F if abs(z[2])<.9 else 0 # 地平線の高さ(画素)
    vt=min(H/2*1.05,hz-1.2) if n!='print' else H/2*1.06; v=np.linspace(-H/2*1.08,vt,ny)
    if n!='print': a=np.linspace(0,1,ny); v=-H/2*1.08+(vt+H/2*1.08)*(1-(1-a)**1.25)
    U,V=np.meshgrid(u,v); D=U[...,None]*x+V[...,None]*y-F*z; t=np.minimum(l[2]/np.maximum(-D[...,2],1e-9),9e3/F); P=l+D*t[...,None]; return P.reshape(-1,3),ny,nx
def steps(n):
    if n=='mud': return trail(MUD['P'],MUD['d'],-9,14,MUD['step'],.13,.245,.027,seed=3)
    if n=='ash': # 右足(手前)と左足が交互。小さい方は手前を歩く
        a=trail((ASH['x0'],ASH['y']),(1,0),-14,16,ASH['step'],.11,.215,.022,seed=5,toe=5); b=trail((ASH['x0']+.30-.02,ASH['y']-.42),(1,0),-21,24,ASH['step2'],.09,.165,.016,kid=.45,seed=6,toe=5); return a+b
    return [(-.075,.01,4,1,.232,.021,'female',0),(.125,-.045,-7,-1,.125,.0135,'female',1.)] # 大人の左足と、小さな子の右足
def build(n,out,s=1):
    P,ny,nx=grid(n,s); X,Y=P[:,0],P[:,1]; Q=np.c_[X,Y,0*X]; far=np.hypot(X,Y-(-.56 if n=='print' else 0)); k=lambda d: np.clip(1.6-far/d,0,1)
    if n=='mud': g=.030*noise(Q*.16,1)+.012*noise(Q*.55,2)+.0045*fbm(Q,2.6,3,3)*k(30)+.0016*fbm(Q,14.,3,5)*k(12); lv=-.004; a=(Q[:,:2]-np.array(MUD['P'])); d=np.array(MUD['d']); q_=a@np.array([-d[1],d[0]])+.5*noise(np.c_[a@d*.35,0*X,0*X],8); pm=np.exp(-(q_/1.15)**4); rb=np.clip((-q_-.42)/.75,0,1)*np.clip((8.5+q_)/3.5,0,1); g=g*(1-.82*pm)*(1-.55*rb)+.0085*pm-.003*(1-pm)-.0135*rb*(1-pm*.6) # 右手は浅い水ぎわ。歩く姿が映る
    base=0. # 大きな起伏。足の下でも残す(消すと、跡がまわりより高くなってしまう)
    if n=='ash': base=.05*noise(Q*.10,1)+.018*noise(Q*.45,2); g=base+.005*fbm(Q,3.,3,3)*k(40)+.0016*fbm(Q,22.,3,5)*k(14); lv=-9
    if n=='print': g=.0035*noise(Q*6,1)+.0016*fbm(Q,22.,4,2)+.0006*fbm(Q,110.,3,7); lv=-.0125
    if n in ('ash','print'): # 雨つぶの跡
        r=np.random.default_rng(4); m=dict(ash=14000,print=900)[n]; A=r.uniform([-7,2.5],[7,14],(m,2)) if n=='ash' else r.uniform([-.42,-.34],[.42,.36],(m,2)); R=r.uniform(.006,.016,m) if n=='ash' else r.uniform(.0022,.0062,m); from scipy.spatial import cKDTree; T=cKDTree(A); d,i=T.query(Q[:,:2],k=3); 
        for j in range(3): q=d[:,j]/R[i[:,j]]; g+=R[i[:,j]]*(-.20*np.clip(1-q*q,0,1)+.10*np.exp(-((q-1.12)/.22)**2))*(.6 if n=='print' else 1.)
    D=press(X,Y,steps(n)); flat=np.clip(1+D/.012,0,1) if n!='mud' else np.clip(1+D/.02,.2,1); q=np.arange(ny*nx).reshape(ny,nx); F=np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4)
    l,t,f=CAM[n]; np.savez(out,V0=np.c_[X,Y,g].astype(np.float32),V=np.c_[X,Y,base+(g-base)*flat+D].astype(np.float32),F=F,D=D.astype(np.float32),cam=np.r_[l,t,f],level=lv); print(n,ny,nx,len(P))
if __name__=='__main__': build(sys.argv[1],sys.argv[2],float(sys.argv[3]))
