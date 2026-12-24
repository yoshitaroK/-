"""名前の粘土板(names): 本物の楔形文字の名前を、葦の筆で押したくぼみにする。python3 tablet.py out.npz 細かさ(1=本番)
名前: クシム(いちばん古い名前の一つ)、プアビ、クババ、バラナムタラ、エンヘドゥアンナ ほか"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np; from noise import noise,fbm; from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import distance_transform_edt,gaussian_filter
HB=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/'; W_,H_=11.0,8.4 # cm
ROW=['𒆪𒋆 𒅤𒀜 𒁈𒉆𒋻𒊏','𒂗𒃶𒌌𒀭𒈾 𒆬𒀭𒁀𒌑','𒁈𒉆𒋻𒊏 𒆪𒋆 𒅤𒀜','𒆬𒀭𒁀𒌑 𒂗𒃶𒌌𒀭𒈾','𒅤𒀜 𒁈𒉆𒋻𒊏 𒆪𒋆','𒂗𒃶𒌌𒀭𒈾 𒅤𒀜','𒆪𒋆 𒆬𒀭𒁀𒌑 𒅤𒀜']
def marks(nx,ny): # 文字の形 → V 字のくぼみ(cm)と、消える順番
    k=2; w,h=nx*k,ny*k; im=Image.new('L',(w,h)); d=ImageDraw.Draw(im); order=np.full((ny,nx),9.,np.float32); r=np.random.default_rng(4); n=len(ROW); top=.085*h; rh=(h*.83)/n; G=[]; 
    for i,s in enumerate(ROW):
        sz=int(rh*.66); F=ImageFont.truetype(HB+'fonts/cuneiform.ttf',sz); wd=[F.getlength(c) if c!=' ' else sz*.55 for c in s]; sc=min(1.35,(w*.84)/sum(wd)); 
        if sc<1: F=ImageFont.truetype(HB+'fonts/cuneiform.ttf',int(sz*sc)); wd=[F.getlength(c) if c!=' ' else sz*.4 for c in s]; sc=1
        gap=(w*.84-sum(wd))/max(1,len(s)-1); x=w*.08
        for j,c in enumerate(s):
            if c!=' ':
                y=top+rh*i; bb=F.getbbox(c); gh=bb[3]-bb[1]; q=Image.new('L',(int(bb[2]+sz*.5),int(gh+sz*.4))); ImageDraw.Draw(q).text((sz*.2,sz*.2-bb[1]),c,font=F,fill=255); q=q.rotate(r.uniform(-2.2,2.2),resample=Image.BICUBIC,expand=False); im.paste(255,(int(x-sz*.2),int(top+rh*(i+.47)-gh/2-sz*.2+r.uniform(-.02,.02)*rh)),q); G.append((i,j,x/k,y/k,wd[j]/k,rh/k))
            x+=wd[j]+gap
    a=np.asarray(im,np.float32)>110; dt=distance_transform_edt(a)/k*(W_/nx); dep=np.minimum(dt*1.05,.105)*(1.) ; dep=dep.reshape(ny,k,nx,k).mean((1,3)); lab=np.zeros((ny,nx),np.int32)
    ln=np.zeros((ny,nx),np.float32); y=np.arange(ny)[:,None]; x=np.arange(nx)[None]
    for i in range(n+1): yy=(top+rh*i-rh*.02)/k; c=yy+2.2*np.sin(x*.006+i)+1.2*np.sin(x*.021+2*i); ln=np.maximum(ln,np.clip(1-np.abs(y-c)/(.055/W_*nx),0,1)*((x>nx*.045)&(x<nx*.955)))
    dep=np.maximum(dep,ln*.055); return dep.astype(np.float32),G,(top/k,rh/k)
def main(out,s):
    nx,ny=int(2640/s),int(2016/s); dep,G,(top,rh)=marks(nx,ny); X,Y=np.meshgrid((np.arange(nx)+.5)/nx*W_-W_/2,H_/2-(np.arange(ny)+.5)/ny*H_); P=np.stack([X.ravel(),Y.ravel(),0*X.ravel()],1); u=np.abs(X)/(W_/2); v=np.abs(Y)/(H_/2); rr=(u**7+v**7)**(1/7); wob=.018*noise(P*.9,3).reshape(ny,nx); e=np.clip(1-(rr+wob),0,1); dome=.95*np.clip(1-(1-np.minimum(e/.16,1))**2.6,0,1)**.62-.95 # ふちが丸い厚い板
    base=dome+.050*fbm(P,.55,3,5).reshape(ny,nx)+.012*fbm(P,2.6,4,6).reshape(ny,nx)+.0030*fbm(P,14.,4,7).reshape(ny,nx); fp=np.zeros((ny,nx),np.float32) # 指の跡(渦の線)
    for cx,cy,r_,a in ((4.75,-2.1,.95,.5),(-4.9,1.2,.85,-.7)): dx=(X-cx)*np.cos(a)+(Y-cy)*np.sin(a); dy=-(X-cx)*np.sin(a)+(Y-cy)*np.cos(a); q=np.hypot(dx,dy*.72)/r_; m=np.clip(1-q**3,0,1); fp+=m*(-.030*(1-q**2)+.0022*np.sin(np.hypot(dx*1.1,dy*.8+.25)*2*np.pi/.050+2.2*np.sin(dx*3.1)+1.4*np.sin(dy*4.3+1))*np.clip(1.4*noise(P*3.,11).reshape(ny,nx)+.55,0,1))
    base=base+fp; push=gaussian_filter(dep,3.2/s)-gaussian_filter(dep,9./s); ink=-dep+np.maximum(push,0)*.55; wet=gaussian_filter(base,5./s)+.0055*fbm(P*np.array([.45,2.2,1]),1.1,4,9).reshape(ny,nx)+.0016*fbm(P,11.,3,12).reshape(ny,nx) # 押した分だけ、ふちが盛り上がる
    np.savez(out,on=(base+ink).astype(np.float32),off=(wet).astype(np.float32),G=np.array(G,np.float32),top=top,rh=rh,rr=(rr+wob).astype(np.float32)); print(nx,ny,'字',len(G))
if __name__=='__main__': main(sys.argv[1],float(sys.argv[2]))
