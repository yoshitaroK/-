"""場面の静止画(キーフレーム)を順番に描く。できた分は飛ばす: python3 run.py 場面 [場面...]"""
import os,sys,subprocess,time; D=os.path.dirname(os.path.abspath(__file__)); HB=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/'; O=HB+'kf/'; HI,ME=(3840,2160),(2880,1620); PY=['nice','-n','12',HB+'bl/bin/python']
S={ # 動く場面: (下ごしらえ, 描画, 大きさ, spp, 時刻)
 'line1':('line','sc_line',ME,12,[179.9,180.7,181.5,182.4,183.4,184.6,186.1]),
 'line2':('line','sc_line',ME,12,[185.9,186.6,187.35,188.1,188.85,189.6,190.35,191.1,192.1]),
 'line3':('line','sc_line',HI,10,[191.9,194.,196.1,198.1]),
 'line4':('line','sc_line',HI,10,[197.9,199.45,201.,202.55,204.1]),
 'line5':('line','sc_line',HI,10,[203.9,204.8,205.7,206.6,207.5,208.5,209.7,211.2,213.2]),
}
PL={'mud':(['1','0'],12),'ash':(['1','0'],12),'print':(['wet','d0','d1','d2','d3','d4','d5','d6','d7','d8','d9','d10','d11'],9)} # 足あとの地面
WK={'wmud':('mud',range(36),1400,10),'wash':('ash',range(96),1100,9)} # 歩く人の画
def tm(T,p,r): return [(f'{t:g}',lambda f,t=t,i=i: p(f,f'{t:g}',*[f'{T[j]:g}' if 0<=j<len(T) else '-' for j in (i-1,i+1)]),lambda f,o,t=t: r(f,f'{t:g}',o)) for i,t in enumerate(T)]
def ap(n,T,fl=lambda t:1.,hi=lambda t:False): return tm(T,lambda f,t,p,q: ['apes.py',n,f,2,p,t,q],lambda f,t,o: ['sc_apes.py',n,f,t,o,*(HI if hi(float(t)) else ME),11,fl(float(t))]) # 速く動くあいだは2880×1620で足りる
furl=lambda t: 1.-.93*min(1,max(0,(t-158.9)/2.4))**1.2
X={ # ほかの場面: (名前, 下ごしらえ, 描画) の並び。下ごしらえが同じなら使い回す
 'names':[(a+b,lambda f:['tablet.py',f,1],lambda f,o,a=a,b=b:['sc_tablet.py',f,a,b,o,4608,2592,12]) for a in ('on','off') for b in '12'],
 'rest':tm([80.8,84.2,90.6,92.,93.4],lambda f,t,p,q:['rest.py',f,2,t,p,q],lambda f,t,o:['sc_rest.py',f,t,o,*HI,12]),
 'fire':[(a,lambda f:['camp.py',f,1],lambda f,o,a=a:['sc_camp.py',f,a,o,4096,1456,24]) for a in ('f1','f2','n')],
 'fur':tm([140.8,144.,147.,150.,153.4],lambda f,t,p,q:['fur.py',f,3],lambda f,t,o:['sc_fur.py',f,t,o,*HI,10]),
 'climb':ap('climb',[131.8,133.,133.8,134.4,135.1,135.9,136.8,137.8,138.5,139.2,139.9,140.6,141.4]),
 'stand':ap('stand',[152.8,154.4,155.2,155.8,156.4,156.7,157.,157.7,158.5,159.4,160.3,161.2,162.2],furl,lambda t:True),
 'sav':[(f'{k}{e}',(lambda f,t=t:['apes.py','stand',f,2,'-',t,'-']) if e else (lambda f:None),lambda f,o,k=k,e=e:['sc_savanna.py',o[:-len(f'{k}{e}')],*((4608,2592) if k>1 else (2304,1296)),12,k,*((f,e) if e else ())]) for e,t,N in (('A','153.6',(2,1,0)),('B','161.2',(2,1,0)),('','',(3,4,5,6,7,8))) for k in N], # 草の層
 'canopy':[(f'{t:g}',lambda f:None,lambda f,o,t=t:['sc_canopy.py',f'{t:g}',o,*HI,10]) for t in (122.8,124.6,126.4,128.2)],
}
def sh(*a): return subprocess.run([str(x) for x in a],capture_output=True,text=True)
def done(n,t0,o,*r):
    print(n,'%.0f秒'%(time.time()-t0),'OK' if os.path.exists(o) else 'NG '+' '.join(x.stderr[-400:] for x in r).replace('\n',' '),flush=True)
    if os.environ.get('ONE'): from queue_ import hold; hold(); (sys.exit(0) if n.split()[0] not in KEEP else None)
KEEP={'names','fire','mud','ash','print'} # 下ごしらえを使い回す場面は続けて描く
if __name__=='__main__':
    os.makedirs(O,exist_ok=True)
    for sc in sys.argv[1:]:
        if sc in S:
            p,r,(w,h),spp,T=S[sc]
            for i,t in enumerate(T):
                o=f'{O}{sc}_{t:g}'
                if os.path.exists(o+'.npz'): continue
                t0=time.time(); f=f'{HB}k/{sc}_{t:g}.npz'; g=lambda j: str(T[j]) if 0<=j<len(T) else '-'; os.environ['PREF']='FAST'; a=sh(sys.executable,f'{D}/{p}.py',sc,f,t,g(i-1),g(i+1)); q=sh(*PY,f'{D}/{r}.py',sc,f,t,o,w,h,spp)
                if os.path.exists(f): os.remove(f)
                done(f'{sc} {t}',t0,o+'.npz',a,q)
        elif sc in PL:
            f=f'{HB}k/plain_{sc}.npz'; st,spp=PL[sc]
            for x in st:
                o=f'{O}{sc}_{x}'
                if os.path.exists(o+'.npz'): continue
                t0=time.time(); a=sh(sys.executable,f'{D}/plain.py',sc,f,1) if not os.path.exists(f) else sh('true'); q=sh(*PY,f'{D}/sc_plain.py',sc,f,x,o,*(ME if x[0]=='d' else HI),spp); done(f'{sc} {x}',t0,o+'.npz',a,q)
            if os.path.exists(f): os.remove(f)
        elif sc in X:
            f=f'{HB}k/{sc}.npz'; last=None
            for st,p,r in X[sc]:
                o=f'{O}{sc}_{st}'
                if os.path.exists(o+'.npz'): continue
                t0=time.time(); c=p(f); a=sh(sys.executable,f'{D}/{c[0]}',*c[1:]) if c and c!=last else sh('true'); last=c; c=r(f,o); os.environ['PREF']='ACCURATE' if sc in ('rest','names') else 'FAST'; q=sh(*PY,f'{D}/{c[0]}',*c[1:]); done(f'{sc} {st}',t0,o+'.npz',a,q)
            if os.path.exists(f): os.remove(f)
        elif sc in WK:
            n,R,w,spp=WK[sc]; os.makedirs(O+sc,exist_ok=True); R=[i for i in R if not os.path.exists(f'{O}{sc}/{i:03d}.npz')]
            for j in range(0,len(R),12):
                q=R[j:j+12]; f=f'{HB}k/{sc}.npz'; t0=time.time(); a=sh(sys.executable,f'{D}/walk.py',n,f,','.join(map(str,q))); b=sh(*PY,f'{D}/sc_walk.py',n,f,f'{O}{sc}/',w,w,spp); done(f'{sc} {q[0]}-{q[-1]}',t0,f'{O}{sc}/{q[-1]:03d}.npz',a,b)
