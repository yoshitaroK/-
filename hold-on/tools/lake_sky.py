"""湖の場面の空を作る: python3 lake_sky.py  ($H/sky/kloppenheim_06_2k.hdr と kloppenheim_06.npz から、8192×4096 の klop8_2k.hdr を作り、写っている現代の煙を両方から消す)
空の写真は Poly Haven「Kloppenheim 06」(CC0)。npz は太陽のまわりを切り出した高精細の画(sky=RGB, az0/az1/el0/el1=写っている角度)"""
import os,shutil,numpy as np,cv2
D=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/sky/'; W,H=8192,4096
def load(p): d=dict(np.load(p)); return d,[float(d[k]) for k in ('az0','az1','el0','el1')]
def patch(T,x0,x1,y0,y1): # 左右の色でなだらかに埋める
    m=40; L=cv2.GaussianBlur(T[y0:y1,x0-m:x0],(0,0),6)[:,m//2]; R=cv2.GaussianBlur(T[y0:y1,x1:x1+m],(0,0),6)[:,m//2]; u=np.linspace(0,1,x1-x0,dtype=np.float32)[None,:,None]; F=L[:,None]*(1-u)+R[:,None]*u
    v=np.clip(np.minimum(np.arange(y1-y0),np.arange(y1-y0)[::-1])/40.,0,1)[:,None,None]; h=np.clip(np.minimum(np.arange(x1-x0),np.arange(x1-x0)[::-1])/40.,0,1)[None,:,None]; k=(v*h).astype(np.float32); T[y0:y1,x0:x1]=T[y0:y1,x0:x1]*(1-k)+F*k
if __name__=='__main__':
    if not os.path.exists(D+'klop_orig.npz'): shutil.copy(D+'kloppenheim_06.npz',D+'klop_orig.npz')
    a=np.maximum(cv2.resize(cv2.imread(D+'kloppenheim_06_2k.hdr',-1).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC),0); d,(a0,a1,e0,e1)=load(D+'klop_orig.npz'); S=np.minimum(d['sky'].astype(np.float32),200.)
    u0=180.05; az=((np.arange(W)+.5)/W*360-u0+180)%360-180; el=90-(np.arange(H)+.5)/H*180; X,Y=np.meshgrid(((az-a0)/(a1-a0)*S.shape[1]-.5).astype(np.float32),((el-e0)/(e1-e0)*S.shape[0]-.5).astype(np.float32)) # u0: 2k の画で太陽のある角度
    q=cv2.remap(S[...,::-1].copy(),X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); w=(np.clip(np.minimum(az-a0,a1-az)/4,0,1)[None,:]*np.clip(np.minimum(e0-el,el)/3,0,1)[:,None])[...,None].astype(np.float32); o=a*(1-w)+q*w
    g=lambda x: int(((x+u0)%360)/360*W); ye=lambda x: int((90-x)/180*H); patch(o,g(-26.2),g(-18.2),ye(3.6),ye(-2.5)); cv2.imwrite(D+'klop8_2k.hdr',o)
    T=d['sky'].astype(np.float32); h_,w_=T.shape[:2]; X=lambda x: int((x-a0)/(a1-a0)*w_); Y=lambda x: int((x-e0)/(e1-e0)*h_); patch(T,X(-26.2),X(-18.2),Y(3.6),Y(-2.5)); d['sky']=T.astype(d['sky'].dtype); np.savez(D+'kloppenheim_06.npz',**d); print('できた',o.shape,T.shape)
