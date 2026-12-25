"""描画と書き出しを、空きメモリを見ながら自動で回す: python3 queue_.py
$H/order.txt … 描く場面の順番(空白区切り、途中で書きかえてよい)。場面:3 と書くと、その場面が3枚になるまで
$H/comp.txt  … 4Kで書き出してよい区間の番号(shots.py の SEG)。前から順に、描画と並べて1つずつ(描画がなければ2つずつ)書き出す
  番号のほかに av と書くと、軽い静止画のとなりで(静止画がなくなったあとは2つずつ)、できた区間をページ用の AV1 にも圧縮する(環境変数 CRF)
$H/pause があれば新しい仕事を始めない。$H/yield を作ると、いまの1枚のあとで順番を読み直す。記録は $H/queue.log"""
import os,sys,subprocess,time,glob,resource; D=os.path.dirname(os.path.abspath(__file__)); HB=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/'
SP={'hand':['run_hand.py'],'handx':['run_hand.py','extra'],'embrace':['run_embrace.py'],'embraceH':['run_embrace.py','hi'],'home':['run_home.py','lo'],'homeH':['run_home.py','hi']}
PF={'embrace':'embr_A','home':'hand_H','hand':'hand_[AB]','handx':'hand_[AB]'}; EH=['175.6','176.5','178.5','181']; HL=['228.85','229.05','229.25','229.42','229.6','229.95','230.35']
ALL=dict(hand=32,handx=35,embrace=31,embraceH=4,home=7,homeH=8,names=4,rest=5,fire=3,fur=5,climb=13,stand=13,sav=12,canopy=4,line1=7,line2=9,line3=4,line4=5,line5=9,mud=2,ash=2,print=13,wmud=36,wash=96) # 場面ごとの枚数
MEM=dict(hand=7.5,handx=6.1,embrace=6.2,embraceH=7.5,home=6.2,homeH=7.5,line4=6.5,line5=6.5,rest=6.5) # 使うメモリ(GiB)
DEF,CM,CAP=5.9,5.4,13.0; CMX={'22':6.7,'19':6.9,**{str(n):6.8 for n in range(5)}}; VM=3.6; CRF=os.environ.setdefault('CRF','34') # CM: 書き出し(python と ffmpeg)、VM: ページ用の圧縮
def count(g):
    if g.startswith('embrace'): n=sum(os.path.exists(f'{HB}kf/embr_A_{t}.npz') for t in EH); return n if g[-1]=='H' else len(glob.glob(HB+'kf/embr_A_[0-9]*.npz'))-n
    if g.startswith('home'): n=sum(os.path.exists(f'{HB}kf/hand_H_{t}.npz') for t in HL); return len(glob.glob(HB+'kf/hand_H_[0-9]*.npz'))-n if g[-1]=='H' else n
    return len(glob.glob(f'{HB}kf/{g}/[0-9]*.npz' if g in ('wmud','wash') else f'{HB}kf/{PF.get(g,g)}_[0-9]*.npz' if g in ('hand','handx') else f'{HB}kf/{g}_*.npz'))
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
CG=next(('/sys/fs/cgroup/memory'+l.strip().split(':',2)[2] for l in open('/proc/self/cgroup') if ':memory:' in l),'')
def free(): # 本当の上限(cgroup、13.35GiB)までの残り
    try: return (int(open(CG+'/memory.limit_in_bytes').read())-int([l for l in open(CG+'/memory.stat') if l.startswith('total_rss ')][0].split()[1]))/2**30
    except (OSError,IndexError): return int([l for l in open('/proc/meminfo') if l.startswith('MemAvailable')][0].split()[1])/1048576
def log(x):
    x=time.strftime('%H:%M ')+x; print(x,flush=True)
    with open(HB+'queue.log','a') as f: f.write(x+'\n')
class Old: # 前の回から動き続けている仕事
    def __init__(s,pid): s.pid=pid
    def poll(s):
        try: return 0 if open(f'/proc/{s.pid}/stat').read().rsplit(')',1)[1].split()[0]=='Z' else None
        except OSError: return 0
def save(R): open(HB+'running.txt.tmp','w').write('\n'.join('|'.join(str(x) for x in (k,g,p.pid,t0,m,out,n0)) for k,g,p,t0,m,out,n0 in R)); os.replace(HB+'running.txt.tmp',HB+'running.txt')
def load():
    R=[]
    for l in (open(HB+'running.txt').read().split('\n') if os.path.exists(HB+'running.txt') else []):
        q=l.split('|')
        if len(q)==7 and Old(int(q[2])).poll() is None and any(x in open(f'/proc/{q[2]}/cmdline').read() for x in ('shots.py','run','export.py')): R.append((q[0],q[1],Old(int(q[2])),float(q[3]),float(q[4]),q[5],int(q[6])))
    return R
def pick(bad):
    for G in read('order.txt'):
        g,_,lim=G.partition(':')
        if g in ALL and bad.get(g,0)<3 and count(g)<min(ALL[g],int(lim or 999)): return G
def comp(run,bad):
    sys.path.insert(0,D+'/../src'); 
    for s in read('comp.txt'):
        if s.isdigit() and s not in run and bad.get('c'+s,0)<2 and not os.path.exists(HB+f'seg/{CUT[int(s)]*24:05.0f}.mkv'): return s
def piece(run,bad): # ページ用の圧縮。区間ができていて、まだのもの
    if 'av' not in read('comp.txt'): return
    for n,a in enumerate(PC):
        k=f'v{n}'; sg=HB+f'seg/{max(x for x in PS if x<=a):05d}.mkv'
        if k not in run and bad.get('c'+k,0)<2 and not os.path.exists(HB+f'av1/{n:02d}_{CRF}.mp4') and os.path.exists(sg): return k
made=lambda g: os.path.exists(HB+(f'av1/{int(g[1:]):02d}_{CRF}.mp4' if g[0]=='v' else f'seg/{CUT[int(g)]*24:05.0f}.mkv'))
if __name__=='__main__':
    import re; sys.path.insert(0,D+'/../tools'); from pieces import CUTS as PC,S as PS; CUT=eval(re.search(r'^CUT=(\[.*?\])',open(D+'/../src/shots.py').read(),re.M).group(1)); os.makedirs(HB+'log',exist_ok=True); R=load(); bad={}; idle=0; u0=0.; [log('引きつぎ '+r[1]) for r in R]
    while True:
        for r in list(R): # 終わった仕事
            k,g,p,t0,m,out,n0=r
            if p.poll() is None: continue
            u=resource.getrusage(resource.RUSAGE_CHILDREN); cpu=u.ru_utime+u.ru_stime-u0; u0+=cpu; R.remove(r); dt=time.time()-t0; tail=open(out).read().strip()[-260:].replace('\n',' | ')
            if k=='k': g0=g.partition(':')[0]; ok=count(g0)>n0; bad[g0]=0 if ok else bad.get(g0,0)+1
            else: ok=made(g); bad['c'+g]=0 if ok else bad.get('c'+g,0)+1
            log(f"{'描画' if k=='k' else '圧縮' if g[0]=='v' else '書き出し'} {g} {dt:.0f}秒 CPU{cpu:.0f} {'OK' if ok else 'NG'} {tail}")
        save(R)
        if not os.path.exists(HB+'pause'):
            used=sum(r[4] for r in R); ks=[r for r in R if r[0]=='k']; cs=[r[1] for r in R if r[0]=='c']; G=pick(bad); wait=False
            if not ks and G:
                g=G.partition(':')[0]; m=MEM.get(g,DEF)
                if used+m<=CAP and free()>m-.5:
                    out=HB+f'log/{g}.log'; R.append(('k',G,subprocess.Popen(['nice','-n','0',sys.executable]+([f'{D}/{SP[g][0]}']+SP[g][1:] if g in SP else [f'{D}/run.py',g]),env=dict(os.environ,ONE='1',LIM=G if ':' in G else ''),stdout=open(out,'w'),stderr=subprocess.STDOUT,start_new_session=True),time.time(),m,out,count(g))); used+=m
                else: wait=True
            S=[] if wait else [x for x in (comp(cs,bad),piece(cs,bad)) if x]
            for s in S: # 書き出しがメモリに入らないときは、ページ用の圧縮を先に
                cm=VM if s[0]=='v' else CMX.get(s,CM)
                if len(cs)<(1 if ks or G else 2) and used+cm<=CAP and free()>cm-.3:
                    out=HB+f'log/seg{s}.log'; R.append(('c',s,subprocess.Popen(['nice','-n','7' if s[0]=='v' else '0',sys.executable]+([D+'/../tools/export.py',f'av1:{s[1:]}'] if s[0]=='v' else [D+'/../src/shots.py','render',s,s]),cwd=HB,stdout=open(out,'w'),stderr=subprocess.STDOUT,start_new_session=True),time.time(),cm,out,0)); break
            if not R and not G and not S: idle+=1
            else: idle=0
            if idle>20: log('全部おわり'); break
        time.sleep(3)
