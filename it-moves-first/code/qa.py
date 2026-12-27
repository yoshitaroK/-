"""完成した動画の検査: python qa.py 動画"""
import subprocess,sys,numpy as np,cv2
f=sys.argv[1]; W,H=320,180
p=subprocess.run(['ffmpeg','-v','error','-threads','3','-i',f,'-vf',f'scale={W}:{H}:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True); print('読みこみエラー:',p.stderr.decode()[:300] or 'なし'); a=np.frombuffer(p.stdout,np.uint8).reshape(-1,H,W,3).astype(np.float32); n=len(a); print('コマ数',n,'長さ',round(n/24,2))
m=a.mean((1,2,3)); d=np.abs(np.diff(a,axis=0)).mean((1,2,3))
def runs(b): 
    o=[]; 
    for i in np.where(b)[0]:
        if o and i==o[-1][1]+1: o[-1][1]=i
        else: o.append([i,i])
    return [(round(x/24,2),round((y+1)/24,2)) for x,y in o]
print('真っ黒の区間(秒):',runs(m<2)); print('0.25秒以上止まっている区間:',[r for r in runs(d<.02) if r[1]-r[0]>=.25]); c=np.where(d>22)[0]+1; print('大きく切り替わるコマ(秒):',[round(i/24,2) for i in c])
