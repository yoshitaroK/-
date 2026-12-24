"""場面の静止画(キーフレーム)を順番に描く。できた分は飛ばす: python3 run.py 場面 [場面...]"""
import os,sys,subprocess,time; D=os.path.dirname(os.path.abspath(__file__)); HB=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/'; O=HB+'kf/'; HI,ME=(3840,2160),(2880,1620); PY=['nice','-n','12',HB+'bl/bin/python']
S={ # 動く場面: (下ごしらえ, 描画, 大きさ, spp, 時刻)
 'line1':('line','sc_line',ME,16,[179.9,180.7,181.5,182.4,183.4,184.6,186.1]),
 'line2':('line','sc_line',ME,16,[185.9,186.6,187.35,188.1,188.85,189.6,190.35,191.1,192.1]),
 'line3':('line','sc_line',HI,14,[191.9,194.,196.1,198.1]),
 'line4':('line','sc_line',HI,14,[197.9,200.,202.1,204.1]),
 'line5':('line','sc_line',HI,14,[203.9,204.8,205.7,206.6,207.5,208.5,209.7,211.2,213.2]),
}
PL={'mud':(['1','0'],16),'ash':(['1','0'],16),'print':(['wet','d0','d1','d2','d3','d4','d5','d6','d7','d8','d9','d10','d11'],12)} # 足あとの地面
WK={'wmud':('mud',range(36),1400,14),'wash':('ash',range(96),1100,14)} # 歩く人の画
def sh(*a): return subprocess.run([str(x) for x in a],capture_output=True,text=True)
def done(n,t0,o,*r): print(n,'%.0f秒'%(time.time()-t0),'OK' if os.path.exists(o) else 'NG '+' '.join(x.stderr[-400:] for x in r),flush=True)
if __name__=='__main__':
    os.makedirs(O,exist_ok=True)
    for sc in sys.argv[1:]:
        if sc in S:
            p,r,(w,h),spp,T=S[sc]
            for i,t in enumerate(T):
                o=f'{O}{sc}_{t:g}'
                if os.path.exists(o+'.npz'): continue
                t0=time.time(); f=f'{HB}k/{sc}_{t:g}.npz'; g=lambda j: str(T[j]) if 0<=j<len(T) else '-'; a=sh(sys.executable,f'{D}/{p}.py',sc,f,t,g(i-1),g(i+1)); q=sh(*PY,f'{D}/{r}.py',sc,f,t,o,w,h,spp)
                if os.path.exists(f): os.remove(f)
                done(f'{sc} {t}',t0,o+'.npz',a,q)
        elif sc in PL:
            f=f'{HB}k/plain_{sc}.npz'; st,spp=PL[sc]
            for x in st:
                o=f'{O}{sc}_{x}'
                if os.path.exists(o+'.npz'): continue
                t0=time.time(); a=sh(sys.executable,f'{D}/plain.py',sc,f,1) if not os.path.exists(f) else sh('true'); q=sh(*PY,f'{D}/sc_plain.py',sc,f,x,o,3840,2160,spp); done(f'{sc} {x}',t0,o+'.npz',a,q)
            if os.path.exists(f): os.remove(f)
        elif sc in WK:
            n,R,w,spp=WK[sc]; os.makedirs(O+sc,exist_ok=True); R=[i for i in R if not os.path.exists(f'{O}{sc}/{i:03d}.npz')]
            for j in range(0,len(R),12):
                q=R[j:j+12]; f=f'{HB}k/{sc}.npz'; t0=time.time(); a=sh(sys.executable,f'{D}/walk.py',n,f,','.join(map(str,q))); b=sh(*PY,f'{D}/sc_walk.py',n,f,f'{O}{sc}/',w,w,spp); done(f'{sc} {q[0]}-{q[-1]}',t0,f'{O}{sc}/{q[-1]:03d}.npz',a,b)
