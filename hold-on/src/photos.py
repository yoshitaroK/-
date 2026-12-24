"""母と子の写真(すべて本物。米国議会図書館・クリーブランド美術館の公開画像)。人の姿には手を加えず、切り出し・寄り・明るさだけ"""
from core import *
D_=H_+'/ph1/'
# 名前: ファイル, 始めの枠(中心x, 中心y, 幅: 写真の幅を1として), 終わりの枠, 色味(黒・白), 明るさ
P={'m2':('1940_lange.jpg',(.52,.33,.80),(.56,.575,.75),(1.,.93,.82),1.),
 'm3':('1923_japan.tif',(.313,.50,.36),(.342,.488,.31),(1.,.91,.76),1.05),
 'm4':('1906_eskimo.tif',(.53,.40,.86),(.54,.40,.80),(1.,.93,.82),.95),
 'm5':('c1867_cle162772.jpg',(.52,.375,.72),(.52,.375,.69),None,1.25),
 'm6':('c1862_cle162297.jpg',(.52,.375,.66),(.52,.37,.63),None,1.2),
 'm7':('c1855_cle162112.jpg',(.50,.345,.90),(.50,.345,.86),None,1.45),
 'm8':('c1855_cle160973.jpg',(.50,.50,1.95),(.50,.47,1.55),None,1.3)}
class Photo:
    def __init__(s,n):
        f,s.a,s.b,tn,g=P[n]; a=cv2.imread(D_+f,cv2.IMREAD_COLOR)[...,::-1]; mx=5200
        if a.shape[1]>mx: a=cv2.resize(a,(mx,int(a.shape[0]*mx/a.shape[1])),interpolation=cv2.INTER_AREA)
        a=a.astype(np.float32)/255; 
        if tn: l=(a@np.array([.25,.6,.15],np.float32))[...,None]; a=l*(1-(1-np.array(tn,np.float32))*(.35+.65*l)) # 白黒の写真は、温かい黒に
        s.I=(a**2.2*g).astype(np.float32); s.h,s.w=s.I.shape[:2]; s.n=n
    def frame(s,u,shake=(0,0)):
        u=float(u); c=[x+(y-x)*u for x,y in zip(s.a,s.b)]; k=c[2]*s.w/W; M=np.array([[k,0,c[0]*s.w-k*W/2+shake[0]],[0,k,c[1]*s.h-k*H/2+shake[1]]],np.float32); return np.maximum(cv2.warpAffine(s.I,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP if k<1.2 else cv2.INTER_AREA|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT),0)
if __name__=='__main__':
    R=[]
    for n in sys.argv[2:]:
        p=Photo(n)
        for u in (0,1): R.append(cv2.resize(np.clip(p.frame(u),0,1)**(1/2.2),(640,360),interpolation=cv2.INTER_AREA))
    n=4; cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R)//n*n,n)])[...,::-1]*255,[1,90])
