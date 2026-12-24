"""手の場面の静止画を順番に描く。できた分は飛ばす: python3 run_hand.py"""
import os,sys,subprocess,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); import hands as h
HB=h.HB; O=HB+'kf/'; os.makedirs(O,exist_ok=True); os.makedirs(HB+'k',exist_ok=True); A=[1.5,4.5,7.5,10.5,13.5,16.5]; M=[17.5,17.85,18.2,18.55,18.9,19.25,19.6,19.9,20.2,20.5,20.8,21.1,21.4,21.7,21.87,22.05,22.45]; E=[24.6,26.4,28.4]; B=[27.8,30.6,33.,36.,39.4,42.6]
XT=[20.05,20.35,20.65] if 'extra' in sys.argv else []; M=sorted(M+XT) # extra: いちばん大事な瞬間に3枚足し、となりの動きの情報を直す
JOB=[(t,'A',3840,2160,14) for t in A]+[(t,'A',2880,1620,14) for t in M]+[(t,'A',3840,2160,14) for t in E]+[(t,'B',3840,2160,14) for t in B]
def neighbors(i): t,c=JOB[i][:2]; p=JOB[i-1][0] if i and JOB[i-1][1]==c else None; n=JOB[i+1][0] if i+1<len(JOB) and JOB[i+1][1]==c else None; return p,n
def aov(M_,i): # 前後の静止画が変わったとき、動きの情報(dn, dp)だけを描き直す。色はそのまま
    import numpy as np,shutil; t,c,w,hh,spp=JOB[i]; p,n=neighbors(i); f=f'{HB}k/x{c}{t:g}.npz'; o=f'{HB}k/x_{c}_{t:g}'; q=f'{O}hand_{c}_{t:g}.npz'; t0=time.time(); M_.make(f,t,p,n); r=subprocess.run(['nice','-n','5',HB+'bl/bin/python',D+'/sc_hand.py',HB+'k/st3.npz',f,str(t),o,str(w),str(hh),str(spp),c],capture_output=True,text=True,env=dict(os.environ,AOV='1')); os.remove(f); os.makedirs(HB+'kfbak',exist_ok=True); b=HB+'kfbak/'+os.path.basename(q); os.path.exists(b) or shutil.copy(q,b)
    d={k:v for k,v in np.load(q).items()}; e=np.load(o+'.npz'); print(c,t,'動き %.0f秒'%(time.time()-t0),'奥行きの差',float(np.median(np.abs(d['z']-e['z'])[d['z']<1e6])),flush=True); d['dn'],d['dp']=e['dn'],e['dp']; np.savez(q+'.part.npz',**d); os.replace(q+'.part.npz',q); os.remove(o+'.npz')
if __name__=='__main__':
    if sys.argv[1:2]==['aov']: # run_hand.py aov A:21.7 A:22.05
        M_=h.Maker(3,3,HB+'k/st3.npz'); [aov(M_,[i for i,j in enumerate(JOB) if (j[1],f'{j[0]:g}')==tuple(a.split(':'))][0]) for a in sys.argv[2:]]; sys.exit(0)
    if XT:
        AO=[i for i,j in enumerate(JOB) if j[1]=='A' and j[0] in (19.9,20.2,20.5,20.8)]
    order=[i for i in range(len(JOB)) if not os.path.exists(f'{O}hand_{JOB[i][1]}_{JOB[i][0]:g}.npz')]; print('残り',len(order),flush=True)
    if order:
        M_=h.Maker(3,3,HB+'k/st3.npz'); print('準備ずみ',flush=True)
        for i in order:
            t,c,w,hh,spp=JOB[i]; p,n=neighbors(i); f=f'{HB}k/h{c}{t:g}.npz'; o=f'{O}hand_{c}_{t:g}'; t0=time.time(); M_.make(f,t,p,n); r=subprocess.run(['nice','-n','12',HB+'bl/bin/python',D+'/sc_hand.py',HB+'k/st3.npz',f,str(t),o,str(w),str(hh),str(spp),c],capture_output=True,text=True); os.remove(f); print(c,t,'%.0f秒'%(time.time()-t0),'OK' if os.path.exists(o+'.npz') else 'NG '+r.stderr[-300:],flush=True)
            if os.environ.get('ONE') and not XT: from queue_ import hold; hold()
        if XT: [aov(M_,i) for i in AO]; print('ぜんぶできた',flush=True)
