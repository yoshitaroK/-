"""空: 高精細の空の写真(Poly Haven, CC0)を、その瞬間のカメラに合わせて貼る。太陽は +Y の方向(方位0)。+Z が上"""
from core import *
@njit(**FM)
def _sky(S,R,f,sx,sy,a0,a1,e0,e1,o,g,rot,flip,hz):
    h,w=o.shape[:2]; sh,sw=S.shape[:2]
    for y in prange(h):
        for x in range(w):
            u=(x+.5-w/2+sx)/f; v=-(y+.5-h/2-sy)/f; X=R[0,0]*u+R[0,1]*v-R[0,2]; Y=R[1,0]*u+R[1,1]*v-R[1,2]; Z=R[2,0]*u+R[2,1]*v-R[2,2]; l=np.sqrt(X*X+Y*Y+Z*Z); el=np.degrees(np.arcsin(Z/l)); az=np.degrees(np.arctan2(X,Y))+rot
            if az>180: az-=360
            if az<-180: az+=360
            el=max(el,hz); p=(az-a0)/(a1-a0)*sw-.5; q=(el-e0)/(e1-e0)*sh-.5; p=min(max(p,0.),sw-1.001); q=min(max(q,0.),sh-1.001); i=int(p); j=int(q); s=p-i; t=q-j
            for c in range(3): o[y,x,c]=((S[j,i,c]*(1-s)+S[j,i+1,c]*s)*(1-t)+(S[j+1,i,c]*(1-s)+S[j+1,i+1,c]*s)*t)*g[c]
class Sky:
    def __init__(s,name,gain=1.,tint=(1,1,1),rot=0.,cap=60.,hz=.25,blur=0.,flip=False):
        d=np.load(H_+f'/sky/{name}.npz'); s.S=np.minimum(d['sky'].astype(np.float32),cap); s.a=[float(d[k]) for k in ('az0','az1','el0','el1')]; s.g=np.array(tint,np.float32)*gain; s.rot=rot; s.hz=hz; s.el=float(d['sunel'])
        if flip: s.S=s.S[:,::-1].copy() # 左右を返す
        if blur: s.S=cv2.GaussianBlur(s.S,(0,0),blur)
    def __call__(s,M,f,t=0,sx=0.,sy=0.): o=np.empty((H,W,3),np.float32); _sky(s.S,np.linalg.inv(M[:3,:3]),f,sx,sy,*s.a,o,s.g,s.rot,0,s.hz); return o
    def at(s,az,el): # その方角の色
        a0,a1,e0,e1=s.a; h,w=s.S.shape[:2]; x=int(np.clip((az+s.rot-a0)/(a1-a0)*w,0,w-1)); y=int(np.clip((el-e0)/(e1-e0)*h,0,h-1)); return s.S[max(0,y-3):y+4,max(0,x-3):x+4].mean((0,1))*s.g
