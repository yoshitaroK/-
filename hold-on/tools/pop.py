# pop.py 区間番号… : となりのコマとの差が、まわりより急に大きい所(とび)をさがす
import sys,subprocess,numpy as np,re,os
H='/tmp/claude-0/s/475846330181/scratchpad/h/'; src=open('/home/user/-/hold-on/src/shots.py').read(); CUT=eval(re.search(r'^CUT=(\[.*?\])',src,re.M).group(1))
for n in map(int,sys.argv[1:]):
    a=CUT[n]; f=H+f'seg/{a*24:05.0f}.mkv'
    if not os.path.exists(f): continue
    w,h=640,360; p=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-vf',f'scale={w}:{h}:flags=area,format=gray','-f','rawvideo','-'],stdout=subprocess.PIPE); P=None; D=[]; B=[]
    while len(b:=p.stdout.read(w*h))==w*h:
        x=np.frombuffer(b,np.uint8).reshape(h,w).astype(np.int16)
        if P is not None: d=np.abs(x-P); D.append(d.mean()); B.append(d.reshape(h//40,40,w//40,40).mean((1,3)).max()) # 全体と、いちばん動いた所
        P=x
    D=np.array(D); B=np.array(B); o=[]
    for name,V,th in (('全体',D,1.7),('部分',B,2.0)):
        for i in range(len(V)):
            q=np.r_[V[max(0,i-4):i],V[i+1:i+5]]; m=np.median(q)
            if V[i]>th*m+.25 and V[i]>1.3*np.max(np.r_[V[max(0,i-2):i],V[i+1:i+3]]): o.append(f'{name}{a+(i+1)/24:.2f}秒 {V[i]:.2f}/{m:.2f}')
    print(n,f'{a:g}秒から {len(D)+1}コマ 差の中央 {np.median(D):.2f}',' '.join(o[:8]),flush=True)
