"""静止画がそろった区間を、自動で $H/comp.txt に入れる: python3 feed.py(手で止めたい区間は $H/hold.txt に番号、終わらせるには $H/feed_stop)。python3 feed.py list で、足りない静止画の一覧"""
import os,time,re,glob
H=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/'; src=open(os.path.dirname(os.path.abspath(__file__))+'/../src/shots.py').read()
CUT=eval(re.search(r'^CUT=(\[.*?\])',src,re.M).group(1)); SEG=list(zip(CUT,CUT[1:]+[252.])) if CUT[-1]<252 else list(zip(CUT,CUT[1:]))
SCN=dict(rest=(80.9,93.),canopy=(122.9,132.),fur=(140.8,153.3),stand=(152.8,162.2),embr_A=(161.9,180.7),line1=(179.9,186.),line2=(186.,192.),line3=(192.,198.),line4=(198.,204.),line5=(204.,213.2),hand_H=(221.6,239.6))
T=dict(rest=[80.8,84.2,90.6,92.,93.4],canopy=[122.8,124.6,126.4,128.2],fur=[140.8,144.,147.,150.,153.4],stand=[152.8,154.4,155.2,155.8,156.4,156.7,157.,157.7,158.5,159.4,160.3,161.2,162.2],
 embr_A=[161.9,162.6,162.95,163.3,163.9,164.45,164.85,165.2,165.7,166.25,166.65,167.05,167.45,167.95,168.4,168.85,169.4,170.1,170.8,171.5,172.2,172.85,173.5,173.65,173.8,173.95,174.1,174.25,174.4,174.7,175.05,175.6,176.5,178.5,181.],
 line1=[179.9,180.7,181.5,182.4,183.4,184.6,186.1],line2=[185.9,186.6,187.35,188.1,188.85,189.6,190.35,191.1,192.1],line3=[191.9,194.,196.1,198.1],line4=[197.9,199.45,201.,202.55,204.1],line5=[203.9,204.8,205.7,206.6,207.5,208.5,209.7,211.2,213.2],
 hand_H=[221.6,225.,228.4,228.85,229.05,229.25,229.42,229.6,229.95,230.35,230.9,232.,234.,236.,238.2])
def need(a,b): # 区間 a〜b 秒に要る静止画(前後に1枚ずつ余分に)
    R=[]
    for g,(p,q) in SCN.items():
        x,y=max(a,p),min(b,q)
        if y-x<=1e-6: continue
        L=T[g]; i=max([k for k,t in enumerate(L) if t<=x+1e-6] or [0]); j=min([k for k,t in enumerate(L) if t>=y-1e-6] or [len(L)-1]); R+=[f'{g}_{t:g}' for t in L[max(0,i-1):min(len(L),j+2)]]
    return R
made=lambda n: os.path.exists(H+f'seg/{SEG[n][0]*24:05.0f}.mkv')
def lack(n): return [f for f in need(*SEG[n]) if not os.path.exists(H+f'kf/{f}.npz')]
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:
        for n in range(len(SEG)):
            if not made(n): print(n,SEG[n],'足りない:',' '.join(lack(n)) or 'なし')
        sys.exit()
    old=None
    while not os.path.exists(H+'feed_stop'):
        hold=set(open(H+'hold.txt').read().split()) if os.path.exists(H+'hold.txt') else set()
        r=' '.join([str(n) for n in range(len(SEG)) if not made(n) and not lack(n) and str(n) not in hold]+['av'])
        if r!=old: open(H+'comp.txt.tmp','w').write(r+'\n'); os.replace(H+'comp.txt.tmp',H+'comp.txt'); print(time.strftime('%H:%M'),r,flush=True); old=r
        if all(made(n) for n in range(len(SEG))): break
        time.sleep(8)
