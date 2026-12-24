"""場面の静止画(キーフレーム)を順番に描く。できた分は飛ばす: python3 run.py 場面 [場面...]"""
import os,sys,subprocess,time; D=os.path.dirname(os.path.abspath(__file__)); HB=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/'; O=HB+'kf/'; HI,ME=(3840,2160),(2880,1620)
S={ # 場面: (下ごしらえ, 描画, 大きさ, spp, 時刻)
 'line1':('line','sc_line',ME,16,[179.9,180.7,181.5,182.4,183.4,184.6,186.1]),
 'line2':('line','sc_line',ME,16,[185.9,186.6,187.35,188.1,188.85,189.6,190.35,191.1,192.1]),
 'line3':('line','sc_line',HI,14,[191.9,194.,196.1,198.1]),
 'line4':('line','sc_line',HI,14,[197.9,200.,202.1,204.1]),
 'line5':('line','sc_line',HI,14,[203.9,205.6,207.6,209.8,213.2]),
}
if __name__=='__main__':
    for sc in sys.argv[1:]:
        p,r,(w,h),spp,T=S[sc]
        for i,t in enumerate(T):
            o=f'{O}{sc}_{t:g}'
            if os.path.exists(o+'.npz'): continue
            t0=time.time(); f=f'{HB}k/{sc}_{t:g}.npz'; g=lambda j: str(T[j]) if 0<=j<len(T) else '-'; a=subprocess.run([sys.executable,f'{D}/{p}.py',sc,f,str(t),g(i-1),g(i+1)],capture_output=True,text=True); q=subprocess.run(['nice','-n','12',HB+'bl/bin/python',f'{D}/{r}.py',sc,f,str(t),o,str(w),str(h),str(spp)],capture_output=True,text=True)
            if os.path.exists(f): os.remove(f)
            print(sc,t,'%.0f秒'%(time.time()-t0),'OK' if os.path.exists(o+'.npz') else 'NG '+a.stderr[-300:]+q.stderr[-300:],flush=True)
