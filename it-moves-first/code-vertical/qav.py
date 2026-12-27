"""縦長版の検査: python qav.py 縦長.mp4 横長.mp4 …コマ数・黒・止まり・切り替わりを横長版と比べ、点滅の回数と音のずれも見る"""
import subprocess,sys,numpy as np,json
def rd(f,W,H):
    p=subprocess.run(['ffmpeg','-v','error','-threads','2','-i',f,'-vf',f'scale={W}:{H}:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True); return np.frombuffer(p.stdout,np.uint8).reshape(-1,H,W,3),p.stderr.decode()[:300] or 'なし'
def runs(b):
    o=[]
    for i in np.where(b)[0]:
        if o and i==o[-1][1]+1: o[-1][1]=i
        else: o.append([i,i])
    return [(round(x/24,2),round((y+1)/24,2)) for x,y in o]
def look(f,W,H):
    a,e=rd(f,W,H); a=a.astype(np.float32); m=a.mean((1,2,3)); d=np.abs(np.diff(a,axis=0)).mean((1,2,3))
    return a,dict(コマ数=len(a),長さ=round(len(a)/24,3),読みこみエラー=e,黒=runs(m<2),停止=[r for r in runs(d<.02) if r[1]-r[0]>=.25],切替=[round((i+1)/24,2) for i in np.where(d>22)[0]])
def flash(a): # 明暗の行き来(相対輝度10%以上、暗い側が80%未満)が、画面の4分の1を超えた回数を1秒ごとの窓で数える
    c=a/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); L=(c@np.array([.2126,.7152,.0722],np.float32)).reshape(len(a),-1); hi=L[0].copy(); lo=L[0].copy(); st=np.zeros(L.shape[1],np.int8); U=[]; D=[]
    for x in L[1:]:
        hi=np.maximum(hi,x); lo=np.minimum(lo,x); up=(x-lo>=.1)&(lo<.8)&(st<=0); dn=(hi-x>=.1)&(x<.8)&(st>=0); st[up]=1; st[dn]=-1; hi[up]=x[up]; lo[dn]=x[dn]; U.append(up); D.append(dn)
    T=[]
    for i in range(len(U)): # 3コマのあいだに変わった分はまとめて数える
        for s,Q in ((1,U),(-1,D)):
            if np.any(Q[max(0,i-2):i+1],0).mean()>.25 and (not T or T[-1][1]!=s): T.append((i+1,s))
    best=max([(sum(1 for j,_ in T if i<=j<i+24),round(i/24,2)) for i,_ in T],default=(0,0)); return len(T),best
v,h=sys.argv[1:3]; A,a=look(v,90,160); B,b=look(h,160,90)
for k in a: print(k,'| 縦',a[k],'| 横',b[k])
for n,x in (('縦',A),('横',B)): t,(c,at)=flash(x); print(n,'明暗の行き来',t,'回 / 1秒の中で最大',c,'回(=点滅',c/2,'回)',at,'秒から')
pr=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt,color_space,color_range,sample_rate,channels,duration:format=size,duration,bit_rate','-of','json',v],capture_output=True,text=True).stdout); [print({k:x for k,x in s.items() if k not in('disposition','tags')}) for s in pr['streams']+[pr['format']]]
def au(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)
x,y=au(v),au(h); n=min(len(x),len(y)); r=[(float(np.dot(x[400+s:n-400+s],y[400:n-400])),s) for s in range(-80,81)]; m=max(r); print('音のずれ(横長版と比べて)',m[1]/8,'ms','一致度',round(m[0]/float(np.linalg.norm(x[400:n-400])*np.linalg.norm(y[400:n-400])),5))
