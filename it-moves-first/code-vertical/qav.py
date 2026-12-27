"""縦長版の検査: python qav.py 縦長.mp4 横長.mp4 …コマ数・黒・止まり・切り替わりを横長版と比べ、点滅の回数と音のずれも見る"""
import subprocess,sys,numpy as np,json
def rd(f,W,H):
    p=subprocess.run(['ffmpeg','-v','error','-threads','2','-i',f,'-vf',f'scale={W}:{H}:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True); return np.frombuffer(p.stdout,np.uint8).reshape(-1,H,W,3),p.stderr.decode()[:300] or 'なし'
def runs(b):
    o=[]
    for i in np.where(b)[0]:
        if o and i==o[-1][1]+1: o[-1][1]=i
        else: o.append([i,i])
    return [(float(round(x/24,2)),float(round((y+1)/24,2))) for x,y in o]
def look(f,W,H):
    a,e=rd(f,W,H); a=a.astype(np.float32); m=a.mean((1,2,3)); d=np.abs(np.diff(a,axis=0)).mean((1,2,3))
    return a,dict(コマ数=len(a),長さ=round(len(a)/24,3),読みこみエラー=e,黒=runs(m<2),停止=[r for r in runs(d<.02) if r[1]-r[0]>=.25],切替=[float(round((i+1)/24,2)) for i in np.where(d>22)[0]])
def flash(a): # 光の点滅の検査。同じ場所で明暗(相対輝度10%以上、暗い側が80%未満)が行き来した回数を1秒ごとに数え、視野(横長は縦横3分の1、縦長は幅の4分の3の正方形)の中で広さ25%以上が何回点滅したかを出す
    from collections import deque
    import cv2
    H,W=a.shape[1:3]; bw,bh=(W//3,H//3) if W>H else (int(W*.75),int(W*.75)); lin=lambda c: np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); hi=lo=st=None; q=deque(); n=np.zeros((H,W),np.int16); O=[]
    for i,f in enumerate(a):
        x=lin(f/255)@np.array([.2126,.7152,.0722],np.float32)
        if hi is None: hi=x.copy(); lo=x.copy(); st=np.zeros((H,W),np.int8); O.append(0); continue
        hi=np.maximum(hi,x); lo=np.minimum(lo,x); up=(x-lo>=.1)&(lo<.8)&(st<=0); dn=(hi-x>=.1)&(x<.8)&(st>=0); st[up]=1; st[dn]=-1; hi[up]=x[up]; lo[dn]=x[dn]; t=(up|dn); q.append(t); n+=t
        if len(q)>24: n-=q.popleft()
        k=0
        while k<24 and cv2.blur((n>=k+1).astype(np.float32),(bw,bh),borderType=cv2.BORDER_CONSTANT)[bh//2:H-bh//2,bw//2:W-bw//2].max()>=.25: k+=1
        O.append(k//2)
    O=np.array(O); return O
v,h=sys.argv[1:3]; A,a=look(v,90,160); B,b=look(h,160,90)
for k in a: print(k,'| 縦',a[k],'| 横',b[k])
for n,x in (('縦',A),('横',B)): o=flash(x); print(n,'1秒の中の点滅 最大',o.max(),'回(3回までが目安)','4回以上の区間',runs(o>3))
pr=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt,color_space,color_range,sample_rate,channels,duration:format=size,duration,bit_rate','-of','json',v],capture_output=True,text=True).stdout); [print({k:x for k,x in s.items() if k not in('disposition','tags')}) for s in pr['streams']+[pr['format']]]
def au(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)
x,y=au(v),au(h); n=min(len(x),len(y)); r=[(float(np.dot(x[400+s:n-400+s],y[400:n-400])),s) for s in range(-80,81)]; m=max(r); print('音のずれ(横長版と比べて)',m[1]/8,'ms','一致度',round(m[0]/float(np.linalg.norm(x[400:n-400])*np.linalg.norm(y[400:n-400])),5))
