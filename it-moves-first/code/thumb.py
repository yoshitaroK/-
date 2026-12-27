"""サムネイル"""
from art2d import *; from PIL import Image
a=cv2.imread(R0+'f2.png')[1080:2160,:,::-1].astype(np.float32)/255; W,H=1920,1080
z=1.10; M=np.float32([[z,0,-150],[0,z,-14]]); a=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
a=np.clip(a,0,1); g=lum(a)[...,None]; a=np.clip(g+(a-g)*1.22,0,1); a=np.clip(a+.10*np.sin((a-.5)*np.pi)*(a<1),0,1)
x=np.arange(W)/W; k=ss(.56,.74,x)[None,:,None]*.80; a=a*(1-k)+np.array((.055,.020,.090))*k
s=surf(W,H); c=s.getCanvas(); c.clear(0); SZ=292*650/skia.Font(FT['anton'],292).measureText('MOVES')
for i,w in enumerate(('IT','MOVES','FIRST')): 
    F=skia.Font(FT['anton'],SZ); y=352+i*SZ*.965; X=1214
    c.drawString(w,X+12,y+12,F,pt((150,30,96),1)); c.drawString(w,X-9,y-3,F,pt((90,170,230),.9)); c.drawString(w,X,y,F,pt((255,246,226)))
q=s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)/255; al=q[...,3:]; sh=cv2.GaussianBlur(al,(0,0),16)[...,None] if al.ndim==3 else al; a=a*(1-.55*sh); a=a*(1-al)+q[...,:3]*al
Image.fromarray((np.clip(cv2.resize(a.astype(np.float32),(1280,720),interpolation=cv2.INTER_AREA),0,1)*255).astype(np.uint8)).save(R0+'../out/IT_MOVES_FIRST_ep1_thumbnail.jpg',quality=93,subsampling=0)
