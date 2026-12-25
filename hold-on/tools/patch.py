"""できた区間の一部だけを描き直す: python3 patch.py 始めのコマ 終わりのコマ(ふくまない) 出力.mkv  書き出し(src/shots.py)と同じ絵・同じ圧縮。区切りはキーフレーム(72コマごと)に合わせる"""
import sys,os,time,threading,queue; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src'))
from shots import show; from core import writer,put10
a,b,p=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; w=writer(p+'.tmp.mkv'); Q=queue.Queue(2); er=[]; t0=time.time()
def feed():
    try:
        while (x:=Q.get()) is not None: w.stdin.write(put10(x))
    except Exception as e: er.append(e)
    while er and Q.get() is not None: pass
th=threading.Thread(target=feed); th.start()
for f in range(a,b): Q.put(show(f/24)); (f-a)%12==11 and print(f,'%.2f秒/枚'%((time.time()-t0)/(f-a+1)),flush=True); assert not er,er
Q.put(None); th.join(); w.stdin.close(); assert w.wait()==0 and not er,er; os.rename(p+'.tmp.mkv',p); print('できた',p,flush=True)
