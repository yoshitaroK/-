from art2d import *
W=1024; s=surf(W,W); c=s.getCanvas(); c.drawRect(skia.Rect.MakeWH(W,W),pt((0,0,0),sh=lgr((0,0),(0,W),[(92,14,52),(214,46,34),(255,128,40)],[0,.5,1])))
dots(c,W,W,lambda x,y: .66*max(0,(math.hypot(x-512,y-470)-400)/300),(52,8,44),.6,24); c.drawCircle(512,470,412,pt((255,226,150),.75,blur=50)); c.drawCircle(512,470,400,pt((255,216,124)))
a=lin_(arr(s)); m=sil('C')['m']; p=[complex(*q) for q in EC]; A=complex(414,512); B=complex(610,512); k=(B-A)/(p[1]-p[0]); t=A-k*p[0]
M=cv2.warpAffine(m,np.float32([[k.real,-k.imag,t.real],[k.imag,k.real,t.imag]]),(W,W),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); M=ss(.40,.60,gb(M,abs(k)*.55)).astype(np.float32); n_,lb,st_,_=cv2.connectedComponentsWithStats((M<.5).astype(np.uint8)); [M.__setitem__(cv2.dilate((lb==i).astype(np.uint8),np.ones((9,9),np.uint8))>0,1.) for i in range(1,n_) if st_[i,4]<4000]; d=13; sh=lambda k_: cv2.warpAffine(M,np.float32([[1,0,k_],[0,1,0]]),(W,W),borderMode=cv2.BORDER_REPLICATE)
R=np.clip(sh(d)-M,0,1)[...,None]; L_=np.clip(sh(-d)-M,0,1)[...,None]; a=a*(1-R)+np.array((1.,.03,.36),np.float32)*R; a=a*(1-L_)+np.array((.02,.50,1.),np.float32)*L_
a=a*(1-M[...,None])+np.array((.008,.003,.016),np.float32)*M[...,None]; a=eyes(a.astype(np.float32),(414,512),(610,512),1.08,1.6,wd=.92,glow=1.1); g=grade(a,1.,3,W,W,vig=.25,ca=0,grain=0)
o=(cv2.resize(g,(800,800),interpolation=cv2.INTER_AREA).clip(0,1)*255+.5).astype(np.uint8)[...,::-1]; cv2.imwrite(R0+'../out/IT_MOVES_FIRST_logo.png',o)
v=np.full((800,1180,3),24,np.uint8); v[:,:800]=o; y=40
for z in (176,98,48): b=cv2.resize(o,(z,z),interpolation=cv2.INTER_AREA).astype(np.float32); yy,xx=np.mgrid[0:z,0:z]; k_=np.clip(z/2-np.hypot(xx-z/2+.5,yy-z/2+.5),0,1)[...,None]; q=v[y:y+z,860:860+z]; q[:]=(q*(1-k_)+b*k_); y+=z+50
cv2.imwrite(R0+'qa/logo.png',v)
