"""描画と書き出しを、空きメモリを見ながら自動で回す: python3 queue_.py
$H/order.txt … 描く場面の順番(空白区切り、途中で書きかえてよい)。場面:3 と書くと、その場面が3枚になるまで
$H/comp.txt  … 4Kで書き出してよい区間の番号(shots.py の SEG)。前から順に、描画と並べて1つずつ(描画がなければ2つずつ)書き出す
$H/pause があれば新しい仕事を始めない。$H/yield を作ると、いまの1枚のあとで順番を読み直す。記録は $H/queue.log"""
import os,sys,subprocess,time,glob,resource; D=os.path.dirname(os.path.abspath(__file__)); HB=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/'
SP={'hand':'run_hand.py','embrace':'run_embrace.py','home':'run_home.py'}
PF={'embrace':'embr_A','home':'hand_H','hand':'hand_[AB]'}
ALL=dict(hand=31,embrace=34,home=14,names=4,rest=7,fire=3,fur=5,climb=13,stand=12,canopy=4,line1=7,line2=9,line3=4,line4=4,line5=9,mud=2,ash=2,print=13,wmud=36,wash=96) # 場面ごとの枚数
MEM=dict(hand=10.9,embrace=10.9,home=10.9) # 使うメモリ(GB)
DEF,CM,CAP=6.2,4.4,14.8
def count(g): return len(glob.glob(f'{HB}kf/{g}/[0-9]*.npz' if g in ('wmud','wash') else f'{HB}kf/{PF.get(g,g)}_[0-9]*.npz' if g in ('embrace','home','hand') else f'{HB}kf/{g}_*.npz'))
def hold(): # 1枚ごとに呼ぶ。止める・ゆずる
    while os.path.exists(HB+'pause'): time.sleep(3)
    if os.path.exists(HB+'yield'):
        try: os.remove(HB+'yield')
        except OSError: pass
        print('順番を読み直す',flush=True); sys.exit(0)
    g,_,n=os.environ.get('LIM','').partition(':')
    if n and count(g)>=int(n): sys.exit(0)
def read(f):
    try: return open(HB+f).read().split()
    except OSError: return []
def free(): return int([l for l in open('/proc/meminfo') if l.startswith('MemAvailable')][0].split()[1])/1048576
def log(x):
    x=time.strftime('%H:%M ')+x; print(x,flush=True)
    with open(HB+'queue.log','a') as f: f.write(x+'\n')
def pick(bad):
    for G in read('order.txt'):
        g,_,lim=G.partition(':')
        if g in ALL and bad.get(g,0)<3 and count(g)<min(ALL[g],int(lim or 999)): return G
def comp(run,bad):
    sys.path.insert(0,D+'/../src'); 
    for s in read('comp.txt'):
        if s.isdigit() and s not in run and bad.get('c'+s,0)<2 and not os.path.exists(HB+f'seg/{CUT[int(s)]*24:05.0f}.mkv'): return s
if __name__=='__main__':
    import re; CUT=eval(re.search(r'^CUT=(\[.*?\])',open(D+'/../src/shots.py').read(),re.M).group(1)); os.makedirs(HB+'log',exist_ok=True); R=[]; bad={}; idle=0
    while True:
        for r in list(R): # 終わった仕事
            k,g,p,t0,m,out,n0=r
            if p.poll() is None: continue
            R.remove(r); dt=time.time()-t0; tail=open(out).read().strip()[-260:].replace('\n',' | ')
            if k=='k': g0=g.partition(':')[0]; ok=count(g0)>n0; bad[g0]=0 if ok else bad.get(g0,0)+1
            else: ok=os.path.exists(HB+f'seg/{CUT[int(g)]*24:05.0f}.mkv'); bad['c'+g]=0 if ok else bad.get('c'+g,0)+1
            log(f"{'描画' if k=='k' else '書き出し'} {g} {dt:.0f}秒 {'OK' if ok else 'NG'} {tail}")
        if not os.path.exists(HB+'pause'):
            used=sum(r[4] for r in R); ks=[r for r in R if r[0]=='k']; cs=[r[1] for r in R if r[0]=='c']; G=pick(bad); wait=False
            if not ks and G:
                g=G.partition(':')[0]; m=MEM.get(g,DEF)
                if used+m<=CAP and free()>m-.5:
                    out=HB+f'log/{g}.log'; R.append(('k',G,subprocess.Popen(['nice','-n','12',sys.executable]+([f'{D}/{SP[g]}'] if g in SP else [f'{D}/run.py',g]),env=dict(os.environ,ONE='1',LIM=G if ':' in G else ''),stdout=open(out,'w'),stderr=subprocess.STDOUT),time.time(),m,out,count(g))); used+=m
                else: wait=True
            s=None if wait else comp(cs,bad)
            if s and len(cs)<(1 if ks or G else 2) and used+CM<=CAP and free()>CM-.4:
                out=HB+f'log/seg{s}.log'; R.append(('c',s,subprocess.Popen(['nice','-n','12',sys.executable,D+'/../src/shots.py','render',s,s],cwd=HB,stdout=open(out,'w'),stderr=subprocess.STDOUT),time.time(),CM,out,0))
            if not R and not G and not s: idle+=1
            else: idle=0
            if idle>20: log('全部おわり'); break
        time.sleep(3)
