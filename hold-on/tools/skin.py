"""7万8千年前のケニアの場面(rest)の静止画で、肌だけを当時の人にふさわしい濃い色にする: python3 skin.py もとのフォルダ 出力先のフォルダ [見本.jpg]
肌の光を「肌の中で散った光」と「表面で光った光」に分けて(二色反射モデル)、散った光だけを濃い肌の割合に変え、つやは残す。肌の場所は赤と緑の比(肌 2.0〜3.2、布 1.6〜1.8)で見分ける。"""
import sys,os,glob,numpy as np,cv2
ss=lambda a,b,x: (lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); el=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
S=np.array([1.,.345,.172],np.float32); L=np.array([1.,.68,.42],np.float32); K=np.array([.34,.31,.29],np.float32); KS=.50 # 肌の色・光の色・濃い肌の割合・つやの割合
def mask(im,z):
    H,W=im.shape[:2]; b=cv2.GaussianBlur(im,(0,0),1.1); rg=b[...,0]/np.maximum(b[...,1],1e-4); Z=cv2.resize(z,(W,H),interpolation=cv2.INTER_NEAREST); y,x=np.mgrid[0:H,0:W].astype(np.float32); x/=W; y/=H
    core=(((rg>2.1)|((rg>1.88)&(b[...,0]>.42)))&((x<.56)|((y<.30)&(x<.66)))&(Z<1.42)).astype(np.uint8); core=cv2.morphologyEx(core,cv2.MORPH_CLOSE,el(25)); n,lb,st,_=cv2.connectedComponentsWithStats(core); k=1+int(np.argmax(st[1:,4])); hand=(lb==k).astype(np.uint8); r3=cv2.GaussianBlur(im,(0,0),1.8); n,lb=cv2.connectedComponents((((r3[...,0]/np.maximum(r3[...,1],1e-4))>1.86)&(Z<1.42)).astype(np.uint8)); q=np.bincount(lb[hand>0],minlength=n); q[0]=0; hand|=np.isin(lb,np.nonzero(q>400)[0]).astype(np.uint8) # いちばん大きなかたまりが手。そこから、つながっている肌色へ広げる
    c,_=cv2.findContours(hand,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); full=np.zeros_like(hand); cv2.drawContours(full,c,-1,1,-1); hole=full&(1-hand); n,lb,st,_=cv2.connectedComponentsWithStats(hole)
    for i in range(1,n):
        if st[i,4]<16000 and (st[i,0]>.33*W or np.median(rg[lb==i])>1.84 or np.median(b[...,0][lb==i])>.40): hand[lb==i]=1 # 指の間の布は残し、つやで色の薄い所だけをうめる
    hand=cv2.morphologyEx(hand,cv2.MORPH_CLOSE,el(9)); m=np.maximum(ss(1.80,1.94,rg)*cv2.dilate(hand,el(21)),cv2.GaussianBlur(cv2.erode(hand,el(7)).astype(np.float32),(0,0),1.5))
    nb=((rg>1.80)&(x>.575)&(x<.68)&(y>.30)&(y<.70)&(Z<1.40)).astype(np.uint8); nb=cv2.morphologyEx(nb,cv2.MORPH_OPEN,el(9)); n,lb,st,_=cv2.connectedComponentsWithStats(nb); neck=np.zeros_like(nb) # 子どもの首すじ
    if n>1: neck=(lb==1+int(np.argmax(st[1:,4]))).astype(np.uint8)
    b2=cv2.GaussianBlur(im,(0,0),4); r2=b2[...,0]/np.maximum(b2[...,1],1e-4); mn=ss(1.62,1.90,r2)*cv2.GaussianBlur(cv2.dilate(neck,el(45)).astype(np.float32),(0,0),9)
    return np.clip(m,0,1).astype(np.float32),np.clip(mn,0,1).astype(np.float32)
def dark(p,k=K): # p = d*S + s*L を最小二乗で解く
    A=np.stack([S,L],1); P=np.linalg.pinv(A).astype(np.float32); c=p@P.T; s=np.clip(c[...,1],0,None); d=np.clip(((p-s[...,None]*L)@S)/float(S@S),0,None); return d[...,None]*S*k+(s*KS)[...,None]*L
if __name__=='__main__':
    R=[]
    for f in sorted(glob.glob(sys.argv[1]+'/rest_*.npz')):
        d=dict(np.load(f)); im=d['rgb'].astype(np.float32); m,mn=mask(im,d['z']); a=np.maximum(m,mn)[...,None]; q=dark(im); o=im*(1-a)+np.minimum(q,im)*a; d['rgb']=o.astype(np.float16); p=os.path.join(sys.argv[2],os.path.basename(f)); np.savez(p+'.tmp.npz',**d); os.replace(p+'.tmp.npz',p); print(os.path.basename(f),'手 %.2f%% 首 %.2f%%'%(100*m.mean(),100*mn.mean()),flush=True)
        g=lambda v:(np.clip(v*1.35/(1+v*.35),0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1]; R.append(np.hstack([cv2.resize(g(im),(960,540),interpolation=cv2.INTER_AREA),cv2.resize(g(o),(960,540),interpolation=cv2.INTER_AREA),cv2.cvtColor(cv2.resize((a[...,0]*255).astype(np.uint8),(960,540),interpolation=cv2.INTER_AREA),cv2.COLOR_GRAY2BGR)]))
    if len(sys.argv)>3: cv2.imwrite(sys.argv[3],cv2.resize(np.vstack(R),None,fx=.65,fy=.65,interpolation=cv2.INTER_AREA),[1,88])
