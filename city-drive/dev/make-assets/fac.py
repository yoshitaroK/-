# 建物の壁を「高さ・色・ざらつき・ガラス」のデータから作る（1枚 = 12.8m 四方、4列 x 4階）
import cv2,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor
B='/tmp/claude-0/s/007589663084/scratchpad/res/'
S=1024; PM=S/12.8; Q=S//4
def lin(h): c=np.array([int(h[i:i+2],16)/255 for i in (1,3,5)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def noise(rng,S,cells,oct=4,ay=1.):
    n=np.zeros((S,S),np.float32); a=1.
    for o in range(oct):
        c=max(2,int(cells*2**o)); cy=max(2,int(c*ay)); g=rng.random((cy,c)).astype(np.float32); g=np.pad(g,((2,2),(2,2)),'wrap')
        z=cv2.resize(g,(int(S*(c+4)/c),int(S*(cy+4)/cy)),interpolation=cv2.INTER_CUBIC); oy=int(S*2/cy); ox=int(S*2/c); n+=a*(z[oy:oy+S,ox:ox+S]-.5); a*=.5
    return n/1.9
def blur(a,s): # wrap
    p=int(min(S//2,s*3+2)); b=cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_WRAP); return cv2.GaussianBlur(b,(0,0),s)[p:-p,p:-p]
class F:
    def __init__(s,seed,col,rough=.85):
        s.r=np.random.default_rng(seed); s.H=np.zeros((S,S),np.float32); s.C=np.ones((S,S,3),np.float32)*lin(col); s.R=np.full((S,S),rough,np.float32); s.G=np.zeros((S,S),np.float32); s.D=np.zeros((S,S),np.float32); s.M=np.zeros((S,S),np.float32)
        s.grain=cv2.imread(B+'as/conc.webp')[...,1].astype(np.float32)/255; s.grain=np.tile(cv2.resize(s.grain,(S//4,S//4)),(4,4)); s.grain=(s.grain/s.grain.mean())
    def sl(s,x,y,w,h): x0,y0,x1,y1=[int(round(v)) for v in (x,y,x+w,y+h)]; return slice(max(0,y0),min(S,y1)),slice(max(0,x0),min(S,x1))
    def rect(s,x,y,w,h,z=None,col=None,rough=None,glass=0,add=False,var=0,metal=0,bevel=0):
        q=s.sl(x,y,w,h)
        if s.H[q].size==0: return
        if z is not None:
            if bevel:
                yy,xx=np.mgrid[q]; d=np.minimum.reduce([xx-x+.5,x+w-xx-.5,yy-y+.5,y+h-yy-.5]); t=np.clip(d/bevel,0,1); b=s.H[q]; s.H[q]=(b if add else 0)+z*t if add else b*(1-t)+z*t
            else: s.H[q]=s.H[q]+z if add else z
        if col is not None: s.C[q]=lin(col)*(1+(s.r.random()-.5)*var)
        if rough is not None: s.R[q]=rough
        s.G[q]=glass; s.M[q]=metal
    def glass(s,x,y,w,h,z,fr='#e8e6e0',ft=4,mv=(),mh=(),fz=.035,frough=.45,metal=0,mt=None):
        mt=mt or ft; s.rect(x,y,w,h,z+fz,fr,frough,metal=metal); xs=[0]+[v*w for v in mv]+[w]; ys=[0]+[v*h for v in mh]+[h]
        for i in range(len(xs)-1):
            for j in range(len(ys)-1):
                a=xs[i]+(ft if i==0 else mt/2); b=xs[i+1]-(ft if i==len(xs)-2 else mt/2); c=ys[j]+(ft if j==0 else mt/2); d=ys[j+1]-(ft if j==len(ys)-2 else mt/2)
                s.rect(x+a,y+c,b-a,d-c,z,'#0c1116',.06,glass=1)
    def drip(s,x,y,w,a=1.): q=s.sl(x,y,w,3); s.D[q]=np.maximum(s.D[q],a)
    def bricks(s,bw,bh,j,cols,mort,depth=.012,pr=None,region=None,offs=.5):
        ny=int(round(S/bh)); nx=int(round(S/bw)); yy,xx=np.mgrid[0:S,0:S]; r=(yy/S*ny).astype(int); o=(r%2)*offs; u=(xx/S*nx+o); c=np.floor(u).astype(int)%nx; fx=(u-np.floor(u))*S/nx; fy=(yy/S*ny-r)*S/ny
        d=np.minimum.reduce([fx,S/nx-fx,fy,S/ny-fy]); t=np.clip((d-j/2)/1.2,0,1); idx=s.r.choice(len(cols),(ny,nx),p=pr); v=1+(s.r.random((ny,nx))-.5)*.34; pal=np.array([lin(k) for k in cols])
        col=pal[idx[r%ny,c]]*v[r%ny,c][...,None]; m=lin(mort)*(1+.25*noise(s.r,S,40,3))[...,None]
        k=t[...,None]; s.C[:]=m*(1-k)+col*k; s.H[:]=depth*t+.004*(s.r.random((ny,nx))-.5)[r%ny,c]*t; s.R[:]=.92-.08*t
    def joints(s,wx,wy,j=2,dep=.008,dark=.55,offs=0,var=.08):
        ny=int(round(S/wy)); nx=int(round(S/wx)); yy,xx=np.mgrid[0:S,0:S]; r=(yy/S*ny).astype(int); u=xx/S*nx+(r%2)*offs; c=np.floor(u).astype(int)%nx; fx=(u-np.floor(u))*S/nx; fy=(yy/S*ny-r)*S/ny
        d=np.minimum.reduce([fx,S/nx-fx,fy,S/ny-fy]); t=np.clip((d-j/2+.5),0,1); v=1+(s.r.random((ny,nx))-.5)*2*var; s.C*=(v[r%ny,c]*(dark+(1-dark)*t))[...,None]; s.H+=dep*(t-1)
    def finish(s,name,wear=1.,streak=1.,soot=.0):
        r=s.r; H=s.H; hard=1-s.G
        # 汚れ：出っぱりの下に雨だれ
        D=np.zeros((S,S),np.float32); cur=np.zeros(S,np.float32); nx=np.clip(noise(r,S,90,3)[3]*1.6+.55,0,1); nx2=np.clip(noise(r,S,300,2)[5]*2+.6,0,1)
        for p in range(2):
            for y in range(S): cur=np.maximum(cur*.984,s.D[y]*nx*nx2); D[y]=cur
        low=noise(r,S,3,4); fine=noise(r,S,60,3); vert=noise(r,S,24,3,.15)
        ao=np.ones((S,S),np.float32)
        for sg,k in ((1.5,9.),(4,5.),(10,2.6),(26,1.5)): ao*=1-np.clip((blur(H,sg)-H)*k,0,.6)
        ao=np.clip(ao,.12,1)
        dirt=np.clip(D*.55*streak+np.clip(.75-ao,0,1)*.7*wear,0,.8)*hard
        C=s.C*(1+.16*low*wear+.10*fine*wear+.12*vert*streak)[...,None]*(1+(s.grain-1)*.55)[...,None]
        C=C*(1-dirt[...,None])+np.array([.055,.05,.043])*dirt[...,None]
        if soot: C*=(1-soot*np.clip(low+.2,0,1))[...,None]
        C=np.where(s.G[...,None]>.5,s.C,C); R=np.clip(s.R+fine*.12*hard-s.M*.0,.04,1)
        C=np.clip(C,0.004,.92)
        al=(C**(1/2.2)*255+.5).astype(np.uint8); cv2.imwrite(B+f'as/f_{name}.webp',al[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,80])
        # データ画像（白黒）：左上=高さ 右上=陰り 左下=ざらつき 右下=ガラス
        hb=np.clip((H+.34)/.6,0,1); d=np.vstack([np.hstack([hb,ao]),np.hstack([cv2.resize(R,(S,S)),s.G])]); half=cv2.resize(d[S:],(S,S//2),interpolation=cv2.INTER_AREA)
        dd=np.vstack([np.hstack([hb,ao]),np.hstack([half,np.zeros((S//2,S),np.float32)])])
        cv2.imwrite(B+f'as/d_{name}.webp',(dd*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84])
        # 見本（斜めの日差し）
        gy,gx=np.gradient(H*PM); n=np.dstack([-gx,-gy,np.ones_like(H)]); n/=np.linalg.norm(n,axis=2,keepdims=True); L=np.array([-.5,-.62,.6]); L=L/np.linalg.norm(L); sh=np.clip(n@L,0,1)
        pv=C*(sh*2.6+.9)[...,None]*ao[...,None]; pv=np.where(s.G[...,None]>.5,np.array([.09,.13,.18]),pv); return (np.clip(pv,0,1)**(1/2.2)*255).astype(np.uint8)
m=PM
def ribbon(n='ribbon'):
    f=F(1,'#d3d2cc',.55); f.joints(S/8,S/16,2,.012,.5,0,.05)
    for k in range(4):
        y=k*Q; f.rect(0,y+58,S,150,-.10,'#4a4d50',.5); 
        for b in range(8): f.glass(b*128+3,y+62,122,142,-.16,'#8d9194',4,mv=(.5,) if b%2 else (),mh=(.26,) if b%3 else (),metal=.6,frough=.35)
        f.rect(0,y+206,S,9,.07,'#c9c8c2',.5,bevel=2); f.drip(0,y+216,S,.8); f.rect(0,y+50,S,8,.05,'#bdbcb7',.5,bevel=2)
        for b in range(4): f.rect(b*Q-5,y,10,Q,.05,'#b9b8b2',.5)
    return f.finish('ribbon',.8,1.)
def balcony(n='balcony'):
    f=F(2,'#cfc2ae',.9); f.bricks(16,8,1.4,['#c4b59d','#b9a98f','#cdbfa8','#ab9a80'],'#8d8474',.006,[.4,.3,.2,.1],offs=.0)
    for k in range(4):
        for b in range(4):
            x,y=b*Q,k*Q; r=f.r; f.rect(x+12,y+10,Q-24,Q-26,-.34,'#a89c8a',.9); f.rect(x+12,y+10,Q-24,12,-.30,'#cfc8bb',.9)
            f.glass(x+24,y+34,98,190,-.32,'#5a544c',4,mv=(.5,),frough=.4,metal=.4); f.glass(x+132,y+34,98,190,-.32,'#5a544c',4,mv=(.5,),frough=.4,metal=.4)
            if r.random()<.55: f.rect(x+190,y+150,46,38,-.2,'#d9d9d4',.5,bevel=3); f.rect(x+195,y+155,26,28,-.215,'#6d7072',.5)
            if r.random()<.5:
                f.rect(x+22,y+62,150,3,-.12,'#b9bcbe',.3)
                for i in range(int(r.integers(3,7))): f.rect(x+26+i*23,y+64,19,int(r.integers(36,66)),-.13,['#dfe6ea','#8aa3bd','#c58a7c','#e6dcc0','#5b6a78','#b8c4a8'][int(r.integers(0,6))],.95,var=.2)
            t=(b+k)%3
            if t==0:
                f.rect(x+6,y+142,Q-12,92,.02,'#ded5c4',.85,bevel=2)
            elif t==1:
                f.rect(x+6,y+142,Q-12,6,.05,'#8b8f92',.35,metal=.7); 
                for i in range(20): f.rect(x+10+i*12,y+148,4,82,.0,'#8b8f92',.35,metal=.7)
            else: f.rect(x+6,y+142,Q-12,6,.05,'#8b8f92',.35,metal=.7); f.rect(x+10,y+150,Q-20,78,0,'#a9bcc0',.25)
            f.rect(x+4,y+230,Q-8,12,.05,'#cfc6b6',.9,bevel=2); f.drip(x+4,y+242,Q-8,.9); f.rect(x-5,y,10,Q,.06,'#c4b9a5',.9)
    return f.finish('balcony',1.,1.)
def glass(n='glass'):
    f=F(3,'#3a444c',.3)
    for k in range(4):
        for b in range(8):
            x,y=b*128,k*Q; f.rect(x,y,128,66,-.02,'#1e2a33',.12); f.glass(x+2,y+66,124,188,-.03,'#7b858c',2.5,mh=(.72,) if (b+k)%4==0 else (),frough=.3,metal=.8)
            f.rect(x-3,y,6,Q,.10,'#98a1a7',.3,metal=.9)
        f.rect(0,k*Q+62,S,6,.06,'#98a1a7',.3,metal=.9); f.rect(0,k*Q-2,S,5,.06,'#98a1a7',.3,metal=.9)
    return f.finish('glass',.4,.5)
def punch(n='punch'):
    f=F(4,'#a9a69f',.88); f.joints(Q,Q/2,2.5,.010,.45,0,.05)
    for y in range(32,S,64):
        for x in range(32,S,64): cv2.circle(f.H,(x,y),3,-.02,-1); cv2.circle(f.C,(x,y),3,lin('#6b6964').tolist(),-1)
    for k in range(4):
        for b in range(4):
            for o in (24,142):
                x,y=b*Q+o,k*Q+62; f.rect(x-4,y-4,98,140,-.16,'#8d8a84',.9); f.glass(x,y,90,132,-.22,'#3f4346',4,mv=(.5,),mh=(.24,),frough=.4,metal=.5); f.rect(x-7,y+134,104,8,.05,'#b9b6ae',.8,bevel=2); f.drip(x-5,y+142,100,1.)
            if f.r.random()<.4: f.rect(b*Q+116,k*Q+176,18,6,.05,'#8f9294',.4)
    return f.finish('punch',1.3,1.3)
def tile(n='tile'):
    f=F(5,'#7a4c3a',.5); f.bricks(16,8,1.5,['#7d4b38','#6b3d2d','#8a5a45','#5c3528','#93634c'],'#9b8f82',.006,[.36,.26,.2,.1,.08],offs=.5); f.R[:]=.42
    for k in range(4):
        for b in range(4):
            x,y=b*Q+34,k*Q+54; f.rect(x-6,y-6,200,152,-.12,'#4b3a30',.7); f.glass(x,y,188,140,-.18,'#2e2a28',5,mv=(.5,),frough=.4,metal=.4); f.rect(x-10,y+142,208,11,.06,'#a58a76',.7,bevel=2); f.drip(x-8,y+153,204,.9)
            if f.r.random()<.5: f.rect(x+150,y+100,44,34,.12,'#dcdcd6',.5,bevel=3); f.rect(x+154,y+104,26,26,.10,'#73777a',.5)
        f.rect(0,k*Q,S,10,.04,'#8c6a56',.7,bevel=2)
    return f.finish('tile',1.,1.1)
def sash(f,x,y,w,h,z=-.20,fr='#efece4'):
    f.glass(x,y,w,h/2+3,z+.03,fr,5,mv=(1/3,2/3),mh=(.5,),mt=3); f.glass(x,y+h/2-2,w,h/2+2,z,fr,5,mv=(1/3,2/3),mh=(.5,),mt=3)
def brick(n,cols,pr,mort,seed,lint):
    f=F(seed,cols[0]); f.bricks(S/57,S/171,1.5,cols,mort,.010,pr)
    for k in range(4):
        for b in range(4):
            x,y=b*Q+74,k*Q+42; w,h=108,170; f.rect(x-3,y-3,w+6,h+6,-.13,None,None)
            sash(f,x,y,w,h)
            if lint=='stone': f.rect(x-20,y-30,w+40,27,.022,'#cfc6b2',.85,bevel=2); f.rect(x+w/2-10,y-36,20,34,.05,'#d8cfbb',.85,bevel=2)
            else:
                for i in range(18): f.rect(x-14+i*(w+28)/18+.8,y-31,(w+28)/18-1.6,28,.016,['#a9533a','#9a4631','#b66247'][i%3],.85,var=.2)
            f.rect(x-14,y+h,w+28,11,.09,'#cbc2ae',.8,bevel=3); f.drip(x-14,y+h+11,w+28,1.); 
        if k==3: f.rect(0,k*Q+226,S,16,.06,'#cdc4b0',.85,bevel=4); f.drip(0,k*Q+242,S,.7)
    f.rect(Q*2-7,0,11,S,.10,'#1d1f22',.5,bevel=4)
    return f.finish(n,1.3,1.2,.25)
def stucco(n='stucco'):
    f=F(8,'#e6dfcf',.8); f.joints(Q,Q/3,2.5,.010,.72,0,.015)
    for k in range(4):
        for b in range(4):
            x,y=b*Q+78,k*Q+50; w,h=100,164; f.rect(x-16,y-14,w+32,h+18,.035,'#ece6d8',.75,bevel=3); f.rect(x-3,y-3,w+6,h+6,-.12,'#ddd5c4',.8); sash(f,x,y,w,h,-.18,'#f4f2ec')
            f.rect(x-26,y-30,w+52,14,.13,'#efe9dc',.75,bevel=4); f.rect(x-20,y-18,w+40,6,.07,'#e5decf',.75,bevel=2); f.drip(x-22,y-12,w+44,.5)
            if k%2:
                f.rect(x-24,y+112,w+48,4,.16,'#17191b',.4); f.rect(x-24,y+h-2,w+48,5,.16,'#17191b',.4)
                for i in range(15): f.rect(x-22+i*(w+44)/14-1,y+114,3,h-114,.15,'#17191b',.4)
                for i in range(7): cv2.circle(f.C,(int(x-12+i*(w+24)/6.),int(y+134)),7,lin('#17191b').tolist(),2)
            else: f.rect(x-14,y+h,w+28,10,.09,'#e4ddce',.75,bevel=3); f.drip(x-14,y+h+10,w+28,1.)
        f.rect(0,k*Q+232,S,12,.10,'#ece6d8',.75,bevel=4); f.rect(0,k*Q+243,S,7,.05,'#e2dbcb',.75,bevel=2); f.drip(0,k*Q+250,S,.8)
    return f.finish('stucco',1.,1.2)
def stone(n,arch):
    f=F(9+arch,'#d6cdb9',.82); f.joints(Q/2,Q/6,2.6,.014,.62,.5,.05)
    for k in range(4):
        for b in range(4):
            x,y=b*Q+76,k*Q+(66 if arch else 48); w,h=104,(150 if arch else 168)
            if arch:
                yy,xx=np.mgrid[0:S,0:S]; R0=w/2; dd=np.hypot(xx-(x+R0),yy-y); top=yy<=y; ring=(dd<R0+18)&top; f.H[ring]=.05; f.C[ring]=lin('#ddd5c3'); f.rect(x-18,y,18,h,.05,'#ddd5c3',.8); f.rect(x+w,y,18,h,.05,'#ddd5c3',.8)
                hole=(dd<R0)&top; f.H[hole]=-.2; f.C[hole]=lin('#0c1116'); f.R[hole]=.06; f.G[hole]=1; fr=((dd>R0-5)&(dd<R0)&top)|((np.abs(xx-(x+R0))<2.5)&hole); f.H[fr]=-.16; f.C[fr]=lin('#5f594e'); f.G[fr]=0; f.R[fr]=.5
                f.glass(x,y,w,h,-.2,'#5f594e',5,mv=(.5,),mh=(.5,),mt=4); f.rect(x+R0-11,y-R0-24,22,30,.09,'#e2dac8',.8,bevel=3)
            else: f.rect(x-16,y-12,w+32,h+14,.04,'#ddd5c3',.8,bevel=3); f.rect(x-3,y-3,w+6,h+6,-.14,'#c9c0ac',.8); f.glass(x,y,w,h,-.21,'#544e44',5,mv=(.5,),mh=(.33,.66),mt=4); f.rect(x-20,y-22,w+40,11,.10,'#e0d8c6',.8,bevel=3)
            f.rect(x-20,y+h,w+40,12,.10,'#d9d0bd',.8,bevel=3); f.drip(x-18,y+h+12,w+36,1.)
            if not arch:
                yy,xx=np.mgrid[0:S,0:S]; cx=b*Q; dx=((xx-cx+S/2)%S)-S/2; p=np.abs(dx)<26; prof=np.sqrt(np.clip(1-(dx/27)**2,0,1))*.16+.02*np.cos(dx/26*np.pi*5); f.H[p]=prof[p]; f.C[p]=lin('#ddd5c3'); f.G[p]=0; f.R[p]=.8
        if arch: f.rect(0,k*Q+238,S,12,.08,'#ded6c4',.8,bevel=4); f.drip(0,k*Q+250,S,.8)
    if not arch: f.rect(0,S-26,S,18,.2,'#ded6c4',.8,bevel=5); f.rect(0,S-8,S,8,.1,'#d2c9b6',.8); f.drip(0,2,S,.7)
    return f.finish(n,1.,1.2)
def door(n='door'): pass
JOBS=[(ribbon,()),(balcony,()),(glass,()),(punch,()),(tile,()),(brick,('brick',['#8c4431','#7a3727','#9c5440','#6a3023','#a6634c','#4f2a22'],[.34,.26,.2,.1,.06,.04],'#8f8371',6,'stone')),(brick,('stock',['#a98a52','#977845','#b99a64','#7d6338','#8d7a58','#5a4a34'],[.32,.26,.2,.1,.08,.04],'#8c8371',7,'arch')),(stucco,()),(stone,('stone',0)),(stone,('arch',1))]
def run(j): return j[0](*j[1])
if __name__=='__main__':
    with ProcessPoolExecutor(4) as p: L=list(p.map(run,JOBS))
    L=[cv2.resize(i,(560,560),interpolation=cv2.INTER_AREA) for i in L]
    cv2.imwrite(B+'out/fac.jpg',np.vstack([np.hstack(L[:5]),np.hstack(L[5:])])[...,::-1]); cv2.imwrite(B+'out/fac1.jpg',run(JOBS[5])[:640,:900,::-1])
