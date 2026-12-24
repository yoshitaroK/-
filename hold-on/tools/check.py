"""書き出した区間の検品: python3 check.py [出力フォルダ] [区間の始まりのコマ ...]
コマ数・黒いコマ・止まったコマ・急な変化(場面の切れ目のほか)を調べ、3秒ごとの一覧(sheet_*.jpg)を作る"""
import sys,os,subprocess,numpy as np,cv2; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); from pieces import S,END
H=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h'); O=sys.argv[1] if len(sys.argv)>1 else H+'/qa'; os.makedirs(O,exist_ok=True); W_,H_=480,270
CUTS_=[42,75,81,93,105,117,123,132,186,192,198,204] # 切りかわる時刻(秒)
def seg(a):
    f=f'{H}/seg/{a:05d}.mkv'; b=S[S.index(a)+1]; r=subprocess.Popen(['nice','-n','8','ffmpeg','-v','error','-threads','2','-i',f,'-vf',f'scale={W_}:{H_}:flags=area:in_color_matrix=bt709:in_range=tv,format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE); n=0; p=None; R=[]; pic=[]
    while True:
        q=r.stdout.read(W_*H_*3)
        if len(q)<W_*H_*3: break
        x=np.frombuffer(q,np.uint8).reshape(H_,W_,3); g=cv2.GaussianBlur(x.astype(np.float32).mean(2),(0,0),1.5); R.append((g.mean(),np.abs(g-p).mean() if p is not None else -1,np.abs(cv2.resize(g-p,(48,27),interpolation=cv2.INTER_AREA)).max() if p is not None else 0)); p=g; (a+n)%72==36 and pic.append((a+n,x.copy())); n+=1
    r.wait(); return n,b-a,np.array(R),pic
if __name__=='__main__':
    L=[int(x) for x in sys.argv[2:]] or [a for a in S[:-1] if os.path.exists(f'{H}/seg/{a:05d}.mkv')]; P=[]; bad=0
    for a in L:
        n,m,R,pic=seg(a); P+=pic; msg=[]
        if n!=m: msg.append(f'コマ数 {n}/{m}')
        dk=np.nonzero(R[:,0]<.6)[0]; len(dk) and msg.append(f'黒 {len(dk)}コマ ({(a+dk[0])/24:.2f}〜{(a+dk[-1])/24:.2f}秒)')
        d=R[:,1]; st=[i for i in range(1,n) if d[i]<.004 and R[i,0]>1]; st and msg.append(f'止まり {len(st)}コマ ({(a+st[0])/24:.2f}秒〜)')
        for i in range(2,n-1):
            t=(a+i)/24; k=np.median(np.r_[d[max(1,i-6):i],d[i+1:i+7]]); k2=np.median(np.r_[R[max(1,i-6):i,2],R[i+1:i+7,2]])
            if (d[i]>max(4*k,.8) or R[i,2]>max(5*k2,14.)) and min(abs(t-c) for c in CUTS_)>.06: msg.append(f'急な変化 {t:.2f}秒(全体{d[i]:.1f}/{k:.1f} 部分{R[i,2]:.0f}/{k2:.0f})')
        print(f'{a:05d} {a/24:6.2f}秒〜 {n}コマ 明るさ{R[:,0].mean():.0f}',' / '.join(msg[:12]) if msg else 'よし',flush=True); bad+=bool(msg)
    for k in range(0,len(P),20):
        q=[cv2.putText(x,f'{f/24:.1f}',(6,18),0,.5,(255,255,255),1,cv2.LINE_AA) for f,x in P[k:k+20]]; q+=[np.zeros((H_,W_,3),np.uint8)]*(-len(q)%4); cv2.imwrite(f'{O}/sheet_{k//20}.jpg',np.vstack([np.hstack(q[i:i+4]) for i in range(0,len(q),4)]),[1,90])
    print('気になる区間',bad)
