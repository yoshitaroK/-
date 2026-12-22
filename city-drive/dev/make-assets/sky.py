import cv2,json,numpy as np,glob
B='/tmp/claude-0/s/007589663084/scratchpad/res/'
def rd(n): return cv2.imread(glob.glob(B+f'hdr/[xyz]/{n}/environment_4k.hdr')[0],cv2.IMREAD_UNCHANGED).astype(np.float32)[...,::-1]
A3={'m':('driving_school',118,None,7.5,0),'e':('umhlanga_sunrise',-104,None,5.5,5.0),'n':('shanghai_bund',150,None,27,0)}
out={}
for k,(n,Adeg,_,el0,shift) in A3.items():
    a=rd(n); H,W=a.shape[:2]
    L=a.mean(2); el=(0.5-(np.arange(H)+.5)/H)*180
    Lb=cv2.GaussianBlur(np.minimum(L,1e5),(0,0),3)
    if k=='n': Lb[el<40]=0; 
    i=np.unravel_index(np.argmax(Lb),L.shape); us=i[1]
    if k=='n': us=int(W*0.62)
    a=np.roll(a,W//2-us,axis=1); sunel=el[i[0]]
    up=a[:H//2]                       # el 90..0
    e=el[:H//2]
    X=np.tile(np.arange(W,dtype=np.float32),(H//2,1))
    if k=='n':                        # keep only the clean cloudy half, mirrored
        t=np.arange(W)/W; tri=1-np.abs(((t*2+.5)%2)-1)*2; X=np.tile(((.5+.30*tri)*W).astype(np.float32),(H//2,1))
    lo,hi={'m':(18.5,32.),'e':(11.5,25.),'n':(27.,52.)}[k]
    src=np.where(e<hi,lo+e*(hi-lo)/hi,e); rr=((90-src)/90*(H//2)-.5).astype(np.float32)
    fl=cv2.remap(up,X,np.tile(rr[:,None],(1,W)),cv2.INTER_LINEAR)
    if k=='e':
        az=np.abs(np.arange(W)-W/2)/W*360; keep=np.clip(1-(az-24)/22,0,1)[None,:,None]; up=up*keep+fl*(1-keep)
    else: up=fl
    if k=='n':
        g=np.exp(-np.maximum(e,0)/11.)[:,None,None]; up=up*(1-.35*g)+up.mean((0,1))*g*np.array([3.2,2.3,1.9])
    if shift:                         # raise the sun a little
        ee=e.copy(); src=np.where(ee>45,ee,np.maximum(ee-shift*(1-np.clip(ee/45,0,1)),0.05))
        rr=((90-src)/90*(H//2)-.5).astype(np.float32); X=np.tile(np.arange(W,dtype=np.float32),(H//2,1)); up=cv2.remap(up,X,np.tile(rr[:,None],(1,W)),cv2.INTER_LINEAR); sunel=sunel+shift*(1-sunel/45)
    # exposure: mean sky luminance -> 1
    dw=np.cos(np.radians(e))[:,None]*(np.pi/H)*(2*np.pi/W)
    lum=up@np.array([.2126,.7152,.0722]); cap=np.percentile(lum,97 if k!='n' else 99.9)*2.2
    sm=np.minimum(1,cap/np.maximum(lum,1e-6))[...,None]; soft=up*sm
    Es=((up-soft)*dw[...,None]).sum((0,1)); mean=(soft@np.array([.2126,.7152,.0722])*dw).sum()/(2*np.pi)
    soft/=mean; Es/=mean
    # SH (radiance) incl. ground bounce
    sc=8; s=cv2.resize(soft,(W//sc,H//2//sc),interpolation=cv2.INTER_AREA); hh,ww=s.shape[:2]
    ph=(np.arange(hh)+.5)/hh*np.pi/2; E=np.pi/2-ph; azr=((np.arange(ww)+.5)/ww-.5)*2*np.pi+np.radians(Adeg)
    y=np.sin(E)[:,None]*np.ones(ww); c=np.cos(E)[:,None]; x=c*np.sin(azr); z=-c*np.cos(azr)
    w=np.cos(E)[:,None]*(np.pi/2/hh)*(2*np.pi/ww)*np.ones(ww)
    Esky=(s*(w*y)[...,None]).sum((0,1))
    def basis(x,y,z): return [0.282095+0*x,.488603*y,.488603*z,.488603*x,1.092548*x*y,1.092548*y*z,.315392*(3*z*z-1),1.092548*x*z,.546274*(x*x-y*y)]
    sh=np.array([[ (s[...,j]*w*b).sum() for j in range(3)] for b in basis(x,y,z)])
    out[k]=dict(az=Adeg,el=float(sunel),Es=[float(v) for v in Es],Esky=[float(v) for v in Esky],sh=sh.tolist())
    enc=np.clip(soft/4.0/(1+soft/4.0),0,1)**(1/2.2)
    im=cv2.resize(enc.astype(np.float32),(3072,768),interpolation=cv2.INTER_AREA)
    im=np.clip(im*255+np.random.default_rng(1).uniform(-.5,.5,im.shape),0,255).astype(np.uint8)
    cv2.imwrite(B+f'as/sky_{k}.webp',im[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,86]); cv2.imwrite(B+f'out/sky_{k}.jpg',cv2.resize(im[...,::-1],(1400,350)))
    print(k,n,'sunel',sunel,'Es',Es.round(2),'Esky',Esky.round(2))
json.dump(out,open(B+'as/sky.json','w'))
