"""4Kの合成の土台: 計算画像の間をつなぐ(動きの情報つき)、粒子、光のにじみ、色の仕上げ、文字、書き出し。色は最後まで光の量(線形)で扱う"""
import numpy as np,cv2,os,sys,subprocess; from numba import njit,prange; from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..'); import timeline as TL
H_=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h'); W,H=3840,2160; FM=dict(fastmath=True,parallel=True,cache=True)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---- 2枚の計算画像の間 ----
@njit(fastmath=True,inline='always')
def _bi(I,x,y,c,w,h):
    x=min(max(x,0.),w-1.001); y=min(max(y,0.),h-1.001); i=int(x); j=int(y); u=x-i; v=y-j
    return (I[j,i,c]*(1-u)+I[j,i+1,c]*u)*(1-v)+(I[j+1,i,c]*(1-u)+I[j+1,i+1,c]*u)*v
@njit(fastmath=True,inline='always')
def _bc(I,x,y,w,h,o): # なめらかで鮮明な補間(Catmull-Rom, 近傍の範囲に収める)
    x=min(max(x,1.),w-2.001); y=min(max(y,1.),h-2.001); i=int(x); j=int(y); u=x-i; v=y-j
    a0=-.5*u+u*u-.5*u*u*u; a1=1-2.5*u*u+1.5*u*u*u; a2=.5*u+2*u*u-1.5*u*u*u; a3=-.5*u*u+.5*u*u*u; b0=-.5*v+v*v-.5*v*v*v; b1=1-2.5*v*v+1.5*v*v*v; b2=.5*v+2*v*v-1.5*v*v*v; b3=-.5*v*v+.5*v*v*v
    for c in range(3):
        s=0.; 
        for k,b in ((-1,b0),(0,b1),(1,b2),(2,b3)): s+=b*(a0*I[j+k,i-1,c]+a1*I[j+k,i,c]+a2*I[j+k,i+1,c]+a3*I[j+k,i+2,c])
        lo=min(I[j,i,c],I[j,i+1,c],I[j+1,i,c],I[j+1,i+1,c]); hi=max(I[j,i,c],I[j,i+1,c],I[j+1,i,c],I[j+1,i+1,c]); o[c]=min(max(s,lo*.98),hi*1.02)
@njit(**FM)
def between(A,B,fa,fb,t,out,zx,zy,ox,oy): # A,B: 画像 fa: A→Bの動き(画素) fb: B→Aの動き。z,o: 拡大と移動(手持ちの揺れ・寄り)
    h,w=out.shape[:2]; hh,ww=A.shape[:2]; fh,fw=fa.shape[:2]; k=fw/ww; e0=(1-t)*(1-t)*(1+2*t); e1=t*t*(3-2*t)
    for y in prange(h):
        ca=np.empty(3,np.float32); cb=np.empty(3,np.float32)
        for x in range(w):
            qx=((x+.5)/w-.5)/zx+.5+ox; qy=((y+.5)/h-.5)/zy+.5+oy; qx=qx*ww-.5; qy=qy*hh-.5
            ax=qx; ay=qy; bx=qx; by=qy
            for _ in range(4):
                u=(ax+.5)*k-.5; v=(ay+.5)*k-.5; ax=qx-t*_bi(fa,u,v,0,fw,fh); ay=qy-t*_bi(fa,u,v,1,fw,fh)
                u=(bx+.5)*k-.5; v=(by+.5)*k-.5; bx=qx-(1-t)*_bi(fb,u,v,0,fw,fh); by=qy-(1-t)*_bi(fb,u,v,1,fw,fh)
            u=(ax+.5)*k-.5; v=(ay+.5)*k-.5; ea=(ax+t*_bi(fa,u,v,0,fw,fh)-qx)**2+(ay+t*_bi(fa,u,v,1,fw,fh)-qy)**2; u=(bx+.5)*k-.5; v=(by+.5)*k-.5; eb=(bx+(1-t)*_bi(fb,u,v,0,fw,fh)-qx)**2+(by+(1-t)*_bi(fb,u,v,1,fw,fh)-qy)**2
            wa=e0*np.exp(-min(ea*.6,30.))+1e-5*(1-t); wb=e1*np.exp(-min(eb*.6,30.))+1e-5*t; s=1/(wa+wb+1e-12); wa*=s; wb*=s
            if wa>.004: _bc(A,ax,ay,ww,hh,ca)
            else: ca[:]=0
            if wb>.004: _bc(B,bx,by,ww,hh,cb)
            else: cb[:]=0
            for c in range(3): out[y,x,c]=ca[c]*wa+cb[c]*wb
# ---- 粒子: ぼけた丸を重ねる(加算 or 覆う) ----
@njit(**FM)
def discs(im,X,Y,R,C,A,soft,add): # 帯ごとに分けて描くので競合しない
    h,w=im.shape[:2]; nb=24; bh=h//nb+1
    for b in prange(nb):
        y0=b*bh; y1=min(h,y0+bh)
        for k in range(len(X)):
            r=R[k]; e=r+1.2
            if Y[k]+e<y0 or Y[k]-e>=y1 or X[k]+e<0 or X[k]-e>=w or A[k]<=0: continue
            s=min(1.,soft[k]) 
            for y in range(max(y0,int(Y[k]-e)),min(y1,int(Y[k]+e)+2)):
                for x in range(max(0,int(X[k]-e)),min(w,int(X[k]+e)+2)):
                    d=np.sqrt((x-X[k])**2+(y-Y[k])**2); 
                    if d>=e: continue
                    a=min(1.,e-d if r>.7 else (1-d/e)*r*1.4)
                    if s>0: q=max(0.,1-(d/e)**2); a*=(1-s)+s*q*q
                    a*=A[k]
                    if add: im[y,x,0]+=C[k,0]*a; im[y,x,1]+=C[k,1]*a; im[y,x,2]+=C[k,2]*a
                    else: a=min(a,1.); im[y,x,0]+=(C[k,0]-im[y,x,0])*a; im[y,x,1]+=(C[k,1]-im[y,x,1])*a; im[y,x,2]+=(C[k,2]-im[y,x,2])*a
# ---- 仕上げ ----
def bloom(im,amt=.06,hal=.03,thr=1.2):
    s=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA); s=np.minimum(s,40.); hi=np.maximum(0,s-thr); P=[s]; 
    for _ in range(5): P.append(cv2.pyrDown(P[-1]))
    g=P[-1]*.9
    for i in range(4,-1,-1): g=cv2.pyrUp(g,dstsize=(P[i].shape[1],P[i].shape[0]))*.62+cv2.GaussianBlur(P[i],(0,0),1.6)*.38
    r=cv2.GaussianBlur(hi,(0,0),5.)*np.array([1.,.32,.10],np.float32); g=g*amt+r*hal; g=cv2.resize(g.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); _mixb(im,g,amt); return im
@njit(**FM)
def _mixb(im,g,a):
    for y in prange(im.shape[0]):
        for x in range(im.shape[1]):
            for c in range(3): im[y,x,c]=im[y,x,c]*(1-a)+g[y,x,c]
IN=np.array([[.856627153315983,.0951212405381588,.0482516061458583],[.137318972929847,.761241990602591,.101439036467562],[.11189821299995,.0767994186031903,.811302368396859]]); OUT=np.array([[1.1271005818144368,-.11060664309660323,-.016493938717834573],[-.1413297634984383,1.157823702216272,-.016493938717834257],[-.14132976349843826,-.11060664309660294,1.2519364065950405]])
R2=np.array([[.6274,.3293,.0433],[.0691,.9195,.0113],[.0164,.0880,.8956]]); R7=np.array([[1.6605,-.5876,-.0728],[-.1246,1.1329,-.0083],[-.0182,-.1006,1.1187]]); MI=(IN@R2).astype(np.float32); MO=OUT.astype(np.float32); R7=R7.astype(np.float32)
def _bits(lo,hi,sh): # 小数の内部表現の上の桁で引く表: 番号のはじめと、それぞれの区切りの真ん中の値
    i0=int(np.float32(lo).view(np.int32))>>sh; i1=int(np.float32(hi).view(np.int32))>>sh; return i0,(((np.arange(i0,i1+1)<<sh)+(1<<(sh-1))).astype(np.int32)).view(np.float32).astype(np.float64)
B1,X1=_bits(2.**-13,2.**5,13); B3,X3=_bits(2.**-30,1.,14); L2=((np.arange(12290)+.5)/6144).astype(np.float64)**2.2; L3=X3**.4545; L3[0]=0; L3[-1]=1.; L2,L3=L2.astype(np.float32),L3.astype(np.float32); LV=(np.minimum(1.,(np.arange(4097)/4096)*1.)**1.2).astype(np.float32); _L1={}
def curve(con): # AgX の階調の表
    if con not in _L1: z=np.clip((np.log2(X1)+12.47393)/16.5,0,1); _L1[con]=(np.maximum(15.5*z**6-40.14*z**5+31.96*z**4-6.868*z**3+.4298*z**2+.1191*z-.00232,0)**con).astype(np.float32)
    return _L1[con]
@njit(**FM)
def tone(im,out,G,ox,oy,e,sat,vig,gr,tint,MI,MO,R7,L1,L2,L3,LV,B1,B3): # AgX の階調 → 画面の値(0..1)
    h,w=im.shape[:2]; gh,gw=G.shape; f=np.float32; n1=len(L1)-1; n3=len(L3)-1; o0=f(0); o1=f(1); e=f(e); sat=f(sat); vig=f(vig); gr=f(gr); t0,t1,t2=f(tint[0]),f(tint[1]),f(tint[2]); lr,lg,lb=f(.2126),f(.7152),f(.0722); k2=f(6144); mx=f(2); tiny=f(1e-12); ga,gb=f(.35),f(2.6)
    for y in prange(h):
        B=np.empty((w,3),np.float32); I=B.view(np.int32); N=np.empty(w,np.float32); dy=(y-h/2)/(w/2); gy=(y+oy)%gh; u=ox%gw
        for x in range(w): dx=(x-w/2)/(w/2); N[x]=e*(o1-vig*LV[int(min(1.,(dx*dx+dy*dy)*.75)*4096+.5)])
        for x in range(w):
            v=N[x]; r=max(im[y,x,0]*v*t0,o0); g=max(im[y,x,1]*v*t1,o0); b=max(im[y,x,2]*v*t2,o0)
            B[x,0]=MI[0,0]*r+MI[0,1]*g+MI[0,2]*b+tiny; B[x,1]=MI[1,0]*r+MI[1,1]*g+MI[1,2]*b+tiny; B[x,2]=MI[2,0]*r+MI[2,1]*g+MI[2,2]*b+tiny
        for x in range(w):
            q0=L1[min(max((I[x,0]>>13)-B1,0),n1)]; q1=L1[min(max((I[x,1]>>13)-B1,0),n1)]; q2=L1[min(max((I[x,2]>>13)-B1,0),n1)]; l=lr*q0+lg*q1+lb*q2; q0=l+(q0-l)*sat; q1=l+(q1-l)*sat; q2=l+(q2-l)*sat
            a0=L2[int(min(max(MO[0,0]*q0+MO[0,1]*q1+MO[0,2]*q2,o0),mx)*k2)]; a1=L2[int(min(max(MO[1,0]*q0+MO[1,1]*q1+MO[1,2]*q2,o0),mx)*k2)]; a2=L2[int(min(max(MO[2,0]*q0+MO[2,1]*q1+MO[2,2]*q2,o0),mx)*k2)]
            B[x,0]=min(max(R7[0,0]*a0+R7[0,1]*a1+R7[0,2]*a2,o0),o1); B[x,1]=min(max(R7[1,0]*a0+R7[1,1]*a1+R7[1,2]*a2,o0),o1); B[x,2]=min(max(R7[2,0]*a0+R7[2,1]*a1+R7[2,2]*a2,o0),o1)
        for x in range(w):
            j=x+u
            if j>=gw: j-=gw
            n=G[gy,j]*gr
            for c in range(3): z=L3[min(max((I[x,c]>>14)-B3,0),n3)]; out[y,x,c]=z+n*(ga+gb*z*(o1-z))
_G=None
def grain():
    global _G
    if _G is None: r=np.random.default_rng(9); g=r.normal(0,1,(2600,4300)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),.75)*.75+cv2.GaussianBlur(g,(0,0),1.7)*.9; _G=(g/g.std()).astype(np.float32)
    return _G
_buf=np.zeros((H,W,3),np.float32)
def finish(im,f,ev=0.,con=1.12,sat=1.12,vig=.28,gr=.010,tint=(1,1,1),bl=.05,hal=.03,thr=1.2):
    if bl>0: bloom(im,bl,hal,thr)
    r=np.random.default_rng(f*7+1); tone(im,_buf,grain(),int(r.integers(0,4000)),int(r.integers(0,2500)),2.**ev,sat,vig,gr,np.array(tint,np.float32),MI,MO,R7,curve(con),L2,L3,LV,B1,B3); return _buf
# ---- 文字 ----
FT=H_+'/fonts/'
class Line:
    def __init__(s,text,size=104,font='eb-garamond-400-normal',track=.022,xy=None,y=.845,cx=.5):
        F=ImageFont.truetype(FT+font+'.ttf',size); n=len(text); x=[F.getlength(text[:i+1])-F.getlength(text[i])+i*size*track for i in range(n)]; w=int(F.getlength(text)+n*size*track); p=int(size*1.1); im=Image.new('L',(w+2*p,int(size*1.5)+2*p)); d=ImageDraw.Draw(im); [d.text((p+x[i],p),c,font=F,fill=255) for i,c in enumerate(text)]
        a=np.asarray(im,np.float32)/255; s.a=a; s.b=[a]+[cv2.GaussianBlur(a,(0,0),q*size/104) for q in (3.,8.)]; s.g=cv2.GaussianBlur(a,(0,0),size*.16)*.9+cv2.GaussianBlur(a,(0,0),size*.42)*1.1; s.w=w; s.p=p; s.x0=int(W*cx-w/2-p); s.y0=int(H*y-size*.75-p); s.h=a.shape[0]
        u=np.arange(a.shape[1],dtype=np.float32); s.u=np.clip((u-p)/max(1,w),0,1)[None]
    def draw(s,im,t,t0,t1,col=(.965,.945,.90),shade=.55,fi=.9,fo=.7,spread=.7): # 左から順に、ぼけた光が文字に結ぶ
        if t<t0 or t>t1: return
        i=ss(0,1,(t-t0-s.u*spread)/fi); o=1-ss(0,1,(t-(t1-fo))/fo); al=(i*o).astype(np.float32); q=np.clip(i,0,1); m=s.b[2]*np.clip(1-2*q,0,1)+s.b[1]*(1-np.abs(2*q-1))+s.b[0]*np.clip(2*q-1,0,1); y0,x0=max(0,s.y0),max(0,s.x0); y1=min(H,s.y0+s.h); x1=min(W,s.x0+s.a.shape[1]); sl=np.s_[y0-s.y0:y1-s.y0,x0-s.x0:x1-s.x0]; r=im[y0:y1,x0:x1]; k=(np.minimum(s.g,1)*al*shade)[sl][...,None]; r*=1-k; k=(m*al)[sl][...,None]; r*=1-k; r+=k*np.array(col,np.float32)
@njit(**FM)
def _yuv(im,Y,U,V): # 画面の値(0..1) → BT.709 の10bit。色は横に [1 2 1]、縦に2画素の平均(左に合わせた置き方)
    h,w=im.shape[:2]; f=np.float32; o0,o1=f(0),f(1); kr,kg,kb=f(.2126),f(.7152),f(.0722)
    for j in prange(h//2):
        A=np.zeros(w+1,np.float32); B=np.zeros(w+1,np.float32); y0=2*j
        for y in (y0,y0+1):
            for x in range(w):
                r=min(max(im[y,x,0],o0),o1); g=min(max(im[y,x,1],o0),o1); b=min(max(im[y,x,2],o0),o1); l=kr*r+kg*g+kb*b; Y[y,x]=np.uint16(l*f(876)+f(64.5)); A[x+1]+=b-l; B[x+1]+=r-l
        A[0]=A[2]; B[0]=B[2]; cu=f(896/1.8556/8); cv=f(896/1.5748/8)
        for x in range(w//2): i=2*x+1; q=A[i-1]+2*A[i]+(A[i+1] if i+1<=w else A[i]); p=B[i-1]+2*B[i]+(B[i+1] if i+1<=w else B[i]); U[j,x]=np.uint16(q*cu+f(512.5)); V[j,x]=np.uint16(p*cv+f(512.5))
def put10(im):
    o=np.empty(W*H*3//2,np.uint16); n=W*H; _yuv(im,o[:n].reshape(H,W),o[n:n+n//4].reshape(H//2,W//2),o[n+n//4:].reshape(H//2,W//2)); return o
def writer(path,crf=21,preset='fast',extra=':vbv-maxrate=60000:vbv-bufsize=80000:high-tier=1'):
    return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','yuv420p10le','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx265','-preset',preset,'-crf',str(crf),'-x265-params','log-level=error:keyint=72:min-keyint=24:open-gop=0:rc-lookahead=14:colorprim=bt709:transfer=bt709:colormatrix=bt709'+extra,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',path],stdin=subprocess.PIPE)
