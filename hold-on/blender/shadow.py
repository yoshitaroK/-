"""灰の原を歩く二人の影(地面に落ちる形)を 96コマぶん計算する: python3 shadow.py out.npz [番号,番号]"""
from walk import *; from numba import njit
SUN=(-.42,-1.,-.27); BOX=(-3.2,1.4,-6.6,.7); S=.01
@njit(fastmath=True,cache=True)
def ras(m,P,F):
    h,w=m.shape
    for a,b,c in F:
        x0,y0=P[a]; x1,y1=P[b]; x2,y2=P[c]; lo=max(0,int(min(x0,x1,x2))); hi=min(w-1,int(max(x0,x1,x2))+1); l2=max(0,int(min(y0,y1,y2))); h2=min(h-1,int(max(y0,y1,y2))+1); d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(d)<1e-9: continue
        for y in range(l2,h2+1):
            for x in range(lo,hi+1):
                u=((x1-x)*(y2-y)-(x2-x)*(y1-y))/d; v=((x2-x)*(y0-y)-(x0-x)*(y2-y))/d
                if u>=-.02 and v>=-.02 and 1-u-v>=-.02: m[y,x]=1
if __name__=='__main__':
    import cv2; o=sys.argv[1]; idx=[int(a) for a in sys.argv[2].split(',')] if len(sys.argv)>2 else range(96); w,h=int((BOX[1]-BOX[0])/S),int((BOX[3]-BOX[2])/S); O=np.zeros((96,h,w),np.uint8); yy=(np.arange(h)+.5)*S+BOX[2]; z=np.clip(-yy*.27,0,1.6); k=np.clip(z/1.3,0,1)[:,None]
    for i in idx:
        V,F,C=merge(frame('ash',i)); F=np.asarray(F); T=F if F.shape[1]==3 else np.concatenate([F[:,:3],F[:,[0,2,3]]]); P=np.c_[(V[:,0]+SUN[0]/-SUN[2]*V[:,2]-BOX[0])/S,(V[:,1]+SUN[1]/-SUN[2]*V[:,2]-BOX[2])/S]; m=np.zeros((h,w),np.float32); ras(m,P,T.astype(np.int64)); a=cv2.GaussianBlur(m,(0,0),sigmaX=1.2,sigmaY=2.); b=cv2.GaussianBlur(m,(0,0),sigmaX=5.,sigmaY=14.); c=cv2.GaussianBlur(m,(0,0),sigmaX=10.,sigmaY=34.); r=np.where(k<.4,a*(1-k/.4)+b*k/.4,b*(1-(k-.4)/.6)+c*(k-.4)/.6); O[i]=np.clip(r*255,0,255)
    np.savez_compressed(o,s=O,box=BOX,S=S); print(O.shape,O.max())
