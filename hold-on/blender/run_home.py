"""最後の手の場面(home)の静止画を順番に描く。できた分は飛ばす。lo をつけると、指が動くところ(2880幅、メモリ6GB)だけ、hi をつけると、残り(4K、メモリ11GB)だけ"""
import os,sys,subprocess,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); import home as h
HB=h.HB; O=HB+'kf/'; T=h.T; LO={228.85,229.05,229.25,229.42,229.6,229.95,230.35}
if __name__=='__main__':
    a=sys.argv[1:2]; order=sorted([i for i,t in enumerate(T) if not os.path.exists(f'{O}hand_H_{t:g}.npz') and (not a or (t in LO)==(a==['lo']))],key=lambda i:T[i]!=230.9); print('残り',len(order),flush=True)
    if order:
        M=h.MakeH(3,HB+'k/hst3.npz'); print('準備ずみ',flush=True)
        for i in order:
            t=T[i]; w,hh=(2880,1620) if t in LO else (3840,2160); f=f'{HB}k/H{t:g}.npz'; o=f'{O}hand_H_{t:g}'; t0=time.time(); os.environ['PREF']='FAST' if t in LO else 'ACCURATE'; M.make(f,t,T[i-1] if i else None,T[i+1] if i+1<len(T) else None); r=subprocess.run(['nice','-n','12',HB+'bl/bin/python',D+'/sc_hand.py',HB+'k/hst3.npz',f,str(t),o,str(w),str(hh),'12','H'],capture_output=True,text=True); os.remove(f); print(t,'%.0f秒'%(time.time()-t0),'OK' if os.path.exists(o+'.npz') else 'NG '+r.stderr[-300:],flush=True)
            if os.environ.get('ONE'): from queue_ import hold; hold()
