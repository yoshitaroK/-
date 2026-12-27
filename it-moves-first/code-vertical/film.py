"""全体をつなぐ。python film.py 幅 出力 始め 終わり [静止画の秒,...]"""
from art2d import *; import subprocess,time; DD=os.environ.get('DD',R0+'dyv'); PD=R0+'platev/'; FPS=24
TL=[('P1',0.),('P2',4.4),('EA',9.6),('P4',11.1),('TI',14.3),('N6',17.5),('N7',21.5),('N8',25.5),('N9',28.8),('R1',32.5),('EB',38.1),('R2',39.7),('R3',46.7),('W',49.3),('CH',54.3),('END',65.5)]; NF=dict(P1=1,P2=62,P4=38,N6=48,N7=48,N8=40,R1=67,R2=84,R3=31,W=60)
SC={}; KEEP=[]
def shot(k,W):
    if k not in SC:
        while len(SC)>=2: SC.pop(next(iter(SC)))
        SC[k]=Shot(k,W,PD,DD)
    return SC[k]
def dust(im,t,n,col,seed,q,sp=(10,-6),sz=(1.,3.2),box=(0,1,0,1)):
    H,W=im.shape[:2]; r=np.random.default_rng(seed); L=np.zeros((H//2,W//2),np.float32)
    for i in range(n): d=r.uniform(.4,1.6); x=(box[0]+(r.random()+(t*sp[0]*d+9*math.sin(t*.9*d+i))/1080)%1*(box[1]-box[0])); y=(box[2]+(r.random()+(t*sp[1]*d+7*math.cos(t*1.1*d+i*2))/1920)%1*(box[3]-box[2])); a=r.uniform(.15,1.)*(.6+.4*math.sin(t*2.3*d+i)); cv2.circle(L,(int(x*W/2*16),int(y*H/2*16)),int(r.uniform(*sz)*q*.5*16*(1+d*.5)),float(a),-1,cv2.LINE_AA,4)
    L=gb(L,1.1*q); return im+cv2.resize(L,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*np.array(col,np.float32)
def impact(c,mode=0): # 衝撃の一瞬(2コマ)
    g=lum(c); a=ss(.20,.24,g)[...,None]; b=ss(.62,.66,g)[...,None]; A,B,D_=((.05,.01,.05),(.86,.10,.12),(1.,.96,.88)) if mode==0 else ((.98,.95,.90),(.42,.18,.75),(.04,.01,.06)); return (np.array(A)*(1-a)+np.array(B)*a*(1-b)+np.array(D_)*b).astype(np.float32)
def flick(t,s=0): r=np.random.default_rng(int(t*24)+1000*s); return r.random()
def glow(s,c0,r,col,lit): # 街灯のまわりの光
    y,x=np.mgrid[0:s.H//4,0:s.W//4].astype(np.float32); d=np.hypot(x*4-c0[0],y*4-c0[1])/s.q; g=np.exp(-(d/r)**1.1); return cv2.resize(g,(s.W,s.H))[...,None]*np.array(col,np.float32)*lit
def cone(s,p,b0,b1,col): # 光の円すい
    H,W=s.H,s.W; m=np.zeros((H//4,W//4),np.uint8); cv2.fillPoly(m,[np.round(np.array([p+np.array([-14,6])*s.q,p+np.array([14,6])*s.q,b1,b0])/4*16).astype(np.int32)],255,cv2.LINE_AA,4); m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),9*s.q); m=cv2.resize(m,(W,H)); y=np.mgrid[0:H,0:W][0].astype(np.float32); return (m*np.clip(1.15-(y-p[1])/(H*1.05),0.08,1)*(.85+.15*noise(W,H,200*s.q,120*s.q,90)))[...,None]*np.array(col,np.float32)
WN=[]
def window(im,t,q): # 手前の窓わくとカーテン
    H,W=im.shape[:2]
    if not WN:
        m=np.zeros((H,W),np.float32); m[:,:int(.040*W)]=1; m[:,int(.955*W):]=1; m[:int(.030*H)]=1; m[int(.925*H):]=1; m[int(.150*H):int(.163*H)]=1; m=gb(m,9*q); c=np.zeros((H,W),np.float32); x=np.arange(W)/W
        for y in range(H): e=.135+.035*math.sin(y/H*5+1)+.055*(y/H)**2; c[y]=ss(e+.006,e-.006,x)
        c=gb(c,5*q); fo=.5+.5*np.sin(x*W/q*.052+1.6*np.sin(x*W/q*.011)); WN.append((m[...,None],c[...,None],np.tile(fo[None],(H,1)).astype(np.float32)[...,None]))
    m,c,f=WN[0]; im=im*(1-m)+np.array((.006,.007,.014),np.float32)*m; return im*(1-c)+(np.array((.010,.012,.026),np.float32)*(.35+.9*f))*c
LC=[None,None]; PC={}
def p1fx(c,t,q): # 冒頭: 飛ぶ鳥と、帽子の男の影が一瞬だけ先に動く
    H,W=c.shape[:2]; a=ss(3.00,3.18,t)*(1-ss(3.62,3.80,t)); b=math.sin((t-3.0)*7.5)*a
    if a>0:
        y,x=np.mgrid[0:H,0:W].astype(np.float32); x/=q; y/=q; p0=proj('P1',(.22,.85,0),1080); sd=KEY['P1'][1]; p1=proj('P1',np.array((.22,.85,0))+np.array((sd[0],sd[1],0))*5.2,1080); d=(p1-p0)/np.linalg.norm(p1-p0); u=(x-p0[0])*d[0]+(y-p0[1])*d[1]; v=-(x-p0[0])*d[1]+(y-p0[1])*d[0]; w=np.clip(u/520,0,1.2)**1.2*np.exp(-(v/(90+.30*np.maximum(u,0)))**4)*(u>0); k=46*b*w*q; c=cv2.remap(c,(x*q+k*d[1]).astype(np.float32),(y*q-k*d[0]).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    m=np.zeros((H,W),np.uint8); r=np.random.default_rng(4); T=int(t*12)/12
    for i in range(9):
        g=(i%2*2-1)*(i+1)//2; x=760-62*T-(26+8*r.random())*abs(g)*1.25+r.uniform(-8,8); y=640-9*T+g*15+r.uniform(-6,6)+4*math.sin(T*2+i); sz=r.uniform(11,16); f=math.sin(T*2*math.pi*(1.9+.3*r.random())+i*1.3)
        P=np.array([(-sz,-sz*.55*f),(-sz*.5,-sz*.42*f-sz*.10),(0,sz*.12),(sz*.5,-sz*.42*f-sz*.10),(sz,-sz*.55*f)]); cv2.polylines(m,[np.round((P+[x,y])*q*16).astype(np.int32)],False,255,max(1,int(round(2.6*q))),cv2.LINE_AA,4)
    m=(m/255.).astype(np.float32)[...,None]; return c*(1-m)+np.array((.07,.012,.035),np.float32)*m
def base(k,t,W): # 1秒12コマで変わる絵
    i=min(int(t*12+1e-6),NF.get(k,1)-1) if k in NF else 0; u=i/12 if k in NF and k!='P1' else int(t*12+1e-6)/12; q=W/1080
    if k=='EA': return eye(u+.02,'A',W)
    if k=='EB': return eye(u+.02,'B',W)
    s=shot(k,W)
    if k=='P1':
        j=int(t*12+1e-6)//2%3
        if (W,j) not in PC: PC[W,j]=s.draw(0,j/12)
        return PC[W,j]
    if k=='P2': return s.draw(i,u,live=.75*float(ss(1.0,1.5,u)),static=(0,61))
    if k=='P4': c=s.draw(i,u,live=.10+.85*float(ss(.55,1.1,u)),eye=float(ss(.95,1.12,u))); return c
    if k=='N6':
        L=.62+.38*flick(u,1) if 2.35<u<2.75 else 1.; p=proj('N6',(1.9,3.2,4.56),W); C_=cone(s,p,proj('N6',(-.6,3.2,0),W),proj('N6',(4.1,3.2,0),W),(.30,.20,.09)); return s.draw(i,u,lit=L,live=.12,extra=lambda b,s_,t_: b+C_*L+glow(s,p,120,(1.0,.62,.26),L))
    if k=='N7': return s.draw(i,u,live=.55+.45*float(ss(2.3,2.9,u)),lit=(.72+.28*flick(u,2)) if u>2.75 else 1.)
    if k=='N8':
        L=1. if u<1.5 else (.35+.65*(flick(u,3)>.38))*(1-.25*ss(2.6,3.2,u)); p=proj('N8',(1.9,3.2,4.56),W); C_=cone(s,p,proj('N8',(-.2,3.2,0),W),proj('N8',(4.0,3.2,0),W),(.42,.27,.12)); return s.draw(i,u,lit=float(L),live=.3+.7*float(ss(.3,2.,u)),extra=lambda b,s_,t_: b+C_*L+glow(s,p,170,(1.1,.68,.28),L))
    if k=='R1': L=.97+.03*flick(u,4); L*=1-.55*float(ss(3.42,3.5,u)*ss(3.75,3.62,u)); return s.draw(i,u,live=float(ss(2.5,3.2,u)),lit=L,eye=float(ss(3.5,3.66,u)))
    if k=='R2':
        bl=1-float(ss(1.80,1.86,u)*ss(2.02,1.94,u))-float(ss(4.25,4.31,u)*ss(4.47,4.39,u)); nr=1-.38*float(ss(4.5,4.8,u))-.0; return s.draw(i,u,live=1.,lit=.96+.04*flick(u,5),eye=max(.0,bl)*nr*1.1)
    if k=='R3': return s.draw(i,u,live=1.,lit=.95+.05*flick(u,6),eye=.72*(1-float(ss(1.1,1.16,u)*ss(1.32,1.24,u))))
    if k=='W': return s.draw(i,u,live=.12+.88*float(ss(.5,1.1,u)),eye=1.15*float(ss(3.95,4.08,u)))
def frame(n,W):
    H=W*16//9; q=W/1080; T=n/FPS; k=[a for a in TL if a[1]<=T+1e-6][-1]; t=T-k[1]; k=k[0]; nx=dict(zip([a[0] for a in TL],[b[1]-a[1] for a,b in zip(TL,TL[1:]+[('x',99)])]))[k]
    hx=(math.sin(T*1.9)+.6*math.sin(T*3.1+1))*3.2; hy=(math.sin(T*1.6+2)+.6*math.sin(T*3.7))*2.6; R=np.random.default_rng(n); sk=lambda a: R.normal(0,a,2)
    if k=='END': return np.zeros((H,W,3),np.float32)
    if k=='TI':
        c=title(int(t*24)/24 if t<1.6 else int(t*12)/12,W); a=14*math.exp(-t*7)+16*(math.exp(-(t-1.0)*9) if t>1.0 else 0); d=sk(a); c=move(c,1.02+.035*t/3.2,d[0],d[1]); g=grade(c,q,n,W,H,vig=.45); fl=max(0,1-t*9); g=g*(1-fl)+np.array((1.,.93,.80))*fl; g=g*float(ss(3.2,3.06,t)); return g.astype(np.float32)
    if k=='CH':
        if t>10.42: 
            o=float(ss(10.95,10.85,t)); return grade(eyes(np.zeros((H,W,3),np.float32),(EYC[0][0]*q,EYC[0][1]*q),(EYC[1][0]*q,EYC[1][1]*q),.8*o,1.15*q,wd=.80,glow=1.25),q,n,W,H) if o>.02 else np.zeros((H,W,3),np.float32)
        kn=max([math.exp(-(t-a)*14) if t>=a else 0 for a in (9.20,9.50,9.80)]); hit_=max([math.exp(-(t-a)*10) if t>=a else 0 for a in (2.0,3.5,5.0,6.5)]); d=sk(6*kn+4*hit_); return grade(move(choice(int(t*24)/24 if (kn>.05 or hit_>.05) else int(t*12)/12,W),1.+.012*hit_+.02*kn,d[0],d[1]),q,n,W,H,vig=.42)
    if k=='N9': # 街灯が暗くなるのは1回だけ(点滅を1秒3回までにする)
        if t>1.02: return np.zeros((H,W,3),np.float32)
        s=shot('N9',W); L=1.-.70*(.16<=t<.32); p=proj('N9',(1.9,3.2,4.62),W); b=(s.R*(.35+.65*L)+s.K*KSN9*L)*(1-.6*s.ink[...,None]); b=b*s.al[...,None]+s.sky*(1-s.al[...,None])+glow(s,p,260,(1.2,.76,.34),L*(1.+3.*float(ss(.72,.84,t)))); 
        if t<.85: b=dust(b,t*6,9,(.9,.7,.4),5,q,(40,-30),(2,5),(.25,.70,.25,.75))
        else: # 電球が割れる
            v=(t-.85)/.17; r=np.random.default_rng(2); m=np.zeros((H,W),np.uint8); [cv2.line(m,tuple(int(z) for z in p+d*(40+700*v*w)*q),tuple(int(z) for z in p+d*(90+1050*v*w)*q),255,max(1,int(3*q)),cv2.LINE_AA) for d,w in [((math.cos(a),math.sin(a)*.8+.25),r.uniform(.3,1)) for a in r.uniform(0,6.28,34)] for d in [np.array(d)]]; b=b*(1-v)*.8+(m/255.*(1-v*.5))[...,None].astype(np.float32)*np.array((2.4,1.7,1.),np.float32)
        g=grade(move(b,1.03+.05*t,hx*2,hy*2),q,n,W,H); return g if not .845<t<.93 else impact(g,1)
    key=(k,int(t*12+1e-6),W)
    if LC[0]!=key: LC[0]=key; LC[1]=base(k,t,W)
    c=LC[1]; z,dx,dy,rot,vg=1.03,hx,hy,0,.55; u=t/nx
    if k=='P1': c=p1fx(c,t,q); c=dust(c,t,46,(1.3,.62,.22),1,q); z=1.025+.075*u; dy+=6*u
    if k=='P2': c=dust(c,t+3,34,(1.1,.6,.25),2,q); z=1.035+.05*u; dx+=34*float(ss(2.4,5.2,t))
    if k=='EA': a=sk(2+9*float(ss(.2,.3,t))*math.exp(-max(0,t-.2)*4)); z=1.02+.09*u; dx,dy=a
    if k=='EB': a=sk(1.5); z=1.03+.07*u; dx,dy=a
    if k=='P4':
        e=float(ss(.9,1.5,t)); z=1.03+.13*e+.03*u; dy-=120*e; c=dust(c,t,34,(1.3,.62,.22),3,q)
        a=float(ss(2.2,2.7,t)); s_=sk(5*a+9*math.exp(-max(0,t-1.)*8)*(t>=1.)); dx+=s_[0]; dy+=s_[1]
        if t>2.66: c=train(c,t-2.66,q)
    if k=='N6': z=1.02+.05*u
    if k=='N7': h=float(t>2.8)*math.exp(-max(0,t-2.8)*5); z=1.07+.05*u+.05*float(ss(2.7,3.0,t)); rot=-2.2+3.6*u; a=sk(12*h+3*float(ss(2.8,3.,t))); dx+=a[0]; dy+=a[1]
    if k=='N8': a=sk(1.5+7*float(ss(1.2,3.2,t))); z=1.02+.10*float(ss(0,3.3,t)); dx+=a[0]; dy+=a[1]+16*u; rot=1.4*math.sin(t*1.7)*u
    if k=='R1': c=dust(c,t,16,(.8,.48,.2),6,q,(6,-4),(1,2.6)); z=1.025+.045*u; h=(t>3.5)*math.exp(-max(0,t-3.5)*6); a=sk(6*h); dx+=a[0]-10*u; dy+=a[1]
    if k=='R2': z=1.03+.10*u; dy+=(z-1)*300; c=dust(c,t+9,14,(.8,.48,.2),7,q,(6,-4),(1,2.6))
    if k=='R3': z=1.04+.02*u; c=dust(c,t+5,16,(.8,.48,.2),6,q,(6,-4),(1,2.6))
    if k=='W': e=float(ss(3.7,4.9,t)); z=1.02+.03*u+.20*e; hp=proj('W',cast('W',(.15,0,1.70)),1080); dx-=(hp[0]-540)*.45*e; dy-=(hp[1]-1060)*.45*e; h=(t>4.)*math.exp(-max(0,t-4.)*7); a=sk(8*h); dx+=a[0]; dy+=a[1]
    c=move(c,z,dx,dy,rot)
    if k=='W': c=window(c,t,q) if t<3.6 else c*1.+(window(c,t,q)-c)*float(ss(4.2,3.7,t))
    g=grade(c,q,n,W,H,vig=vg)
    if k=='P4' and 1.0<=t<1.082: g=impact(g)
    if k=='N7' and 2.8<=t<2.88: g=impact(g,1)
    if k=='W' and 4.0<=t<4.082: g=impact(g)
    if k=='R1': g=g*float(ss(-.02,.45,t))
    if k=='N6': g=g*float(ss(-.05,.35,t))
    if k=='P1': g=g*float(ss(-.05,.7,t))
    return g.astype(np.float32)
KSN9=1.
if __name__=='__main__':
    W=int(sys.argv[1]); H=W*16//9
    if len(sys.argv)>5:
        from PIL import Image; I=[]
        for x in sys.argv[5].split(','): t0=time.time(); I.append((np.clip(frame(int(round(float(x)*24)),W),0,1)*255).astype(np.uint8)); print(x,round(time.time()-t0,2),flush=True)
        c=int(sys.argv[6]) if len(sys.argv)>6 else 3; I+=[I[0]*0]*((-len(I))%c); Image.fromarray(np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)])).save(sys.argv[2],quality=93); sys.exit()
    a,b=int(sys.argv[3]),int(sys.argv[4]); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv444p','-threads','1',sys.argv[2]+'.tmp.mkv'],stdin=subprocess.PIPE); r=np.random.default_rng(a)
    for n in range(a,b): f=np.clip(frame(n,W),0,1)*255; p.stdin.write((f+r.random(f.shape,dtype=np.float32)-.0).clip(0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); os.replace(sys.argv[2]+'.tmp.mkv',sys.argv[2]); print('done',a,b,flush=True)
