"""本物の夜空(天の川、Poly Haven の 24K)を整える: 空の明るみを引いて、星と天の川を残す → sky/mwg.npy(半精度)、地平の山は影にする"""
import numpy as np,cv2,os; H_=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')
a=np.load(H_+'/sky/mw.npy',mmap_mode='r'); h,w=a.shape[:2]; s=np.asarray(a[::8,::8],np.float32); s=np.minimum(cv2.GaussianBlur(s,(0,0),1.),3.); hh,ww=s.shape[:2]
L=s.mean(-1); up=np.arange(hh)/(12288/8)*180; gr=np.zeros((hh,ww),bool) # 地面(山): 下から見て暗い所
for x in range(ww):
    c=L[:,x]; ref=np.median(c[int(hh*.55):int(hh*.75)]); j=hh-1; top=int(hh*.80)
    ok=np.where(c[top:]<ref*.62)[0]; gr[top+(ok[0] if len(ok) else hh):,x]=True
gr=cv2.morphologyEx(gr.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); gm=cv2.GaussianBlur(gr.astype(np.float32),(0,0),.8)
bg=np.zeros((hh,3),np.float32)
for y in range(hh): m=gr[y]==0; bg[y]=np.percentile(s[y][m],16,axis=0) if m.sum()>ww*.15 else np.nan
for c in range(3): q=bg[:,c]; i=np.arange(hh); k=np.isfinite(q); bg[:,c]=cv2.GaussianBlur(np.interp(i,i[k],q[k])[:,None].astype(np.float32),(0,0),14.)[:,0]
lo=np.stack([cv2.GaussianBlur(np.where(gr>0,np.nan_to_num(bg[:,None,c]*1.),s[...,c]).astype(np.float32),(0,0),90.) for c in range(3)],-1); B=(.62*bg[:,None]+.38*np.minimum(lo,bg[:,None]*1.25)).astype(np.float32)
out=np.lib.format.open_memmap(H_+'/sky/mwg.npy',mode='w+',dtype=np.float16,shape=(h,w,3)); M=np.lib.format.open_memmap(H_+'/sky/mwm.npy',mode='w+',dtype=np.uint8,shape=(h,w))
for y0 in range(0,h,512): # 帯ごとに。粒状のノイズは消して、星だけを残す
    y1=min(h,y0+512); m0=max(0,y0-32); m1=min(h,y1+32); I=np.asarray(a[m0:m1],np.float32); yy,xx=np.mgrid[m0:m1,0:w].astype(np.float32); mx,my=(xx+.5)/8-.5,(yy+.5)/8-.5; b=cv2.remap(B,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); g=cv2.remap(gm,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    d=I-b*.955; L_=d.mean(-1); q=cv2.GaussianBlur(L_,(0,0),6.); sg=np.median(np.abs(L_-q)[::4,::4])*1.48; c=np.minimum(d,cv2.GaussianBlur(d,(0,0),6.)+1.6*sg); low=cv2.GaussianBlur(c,(0,0),5.); lq=cv2.resize(cv2.GaussianBlur(cv2.resize(low,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),6.),(low.shape[1],low.shape[0]),interpolation=cv2.INTER_LINEAR); low=low.mean(-1,keepdims=True)*np.clip(lq/(np.maximum(lq.mean(-1,keepdims=True),1e-4)),.5,1.6); st=np.maximum(L_-low.mean(-1),0); k=np.clip((cv2.GaussianBlur(st,(0,0),.7)-1.5*sg)/(2.2*sg),0,1); st=st*k*k*(3-2*k); e=np.maximum(d-low,0)*k[...,None]; num=cv2.GaussianBlur(e,(0,0),2.2); col=num/(num.mean(-1,keepdims=True)+1e-5); col=1+(np.clip(col,.3,2.2)-1)*np.clip(k*2,0,1)[...,None]*.8; n=np.maximum(low,0)+st[...,None]*col*1.25; l=n.mean(-1,keepdims=True); n=np.maximum(l+(n-l)*1.15,0)*np.array([.92,.98,1.12],np.float32); dark=np.minimum(I,b*1.2)*np.array([.020,.024,.032],np.float32); r=(n*(1-g[...,None])+dark*g[...,None])[y0-m0:y1-m0]; out[y0:y1]=r.astype(np.float16); M[y0:y1]=(np.clip(g[y0-m0:y1-m0],0,1)*255).astype(np.uint8)
print('夜空',out.shape,'背景',B.mean((0,1)))
# 写真に写っていた光の筋(人工衛星か流れ星)を、となりの星空で埋める
o=np.load(H_+'/sky/mwg.npy',mmap_mode='r+'); f=3325.; p=np.radians(4.4); X=(178*3840/1100-1920)/f; Y=-(38*3840/1100-1080)/f; up_=Y*np.cos(p)+np.sin(p); fw=np.cos(p)-Y*np.sin(p); px=int(((np.arctan2(X,fw)/(2*np.pi)+.468)-.30)*24576); py=int((.5-np.arcsin(up_/np.sqrt(X*X+up_**2+fw*fw))/np.pi)*12288); R=110; yy,xx=np.mgrid[-R:R,-R:R]; m=np.clip((1-np.hypot(xx,yy)/R)*3,0,1)[...,None].astype(np.float32); a_=np.asarray(o[py-R:py+R,px-R:px+R],np.float32); b_=np.asarray(o[py-R:py+R,px-R+260:px+R+260],np.float32); cv2.imwrite(H_+'/streak.png',(np.clip(np.hstack([a_,a_*(1-m)+b_*m])[...,::-1]*1.6,0,1)**.45*255).astype(np.uint8)); o[py-R:py+R,px-R:px+R]=(a_*(1-m)+b_*m).astype(np.float16); print('筋',px,py)
