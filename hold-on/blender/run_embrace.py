"""肌の上の手の場面(reach, held)の静止画を順番に描く。できた分は飛ばす。hi をつけると、大写しの4枚(4K、メモリ11GB)だけを描く。つけないと、残り(6GB)"""
import os,sys,subprocess,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); import embrace as h
HB=h.hd.B; O=HB+'kf/'; T=[161.9,162.6,162.95,163.3,163.9,164.45,164.85,165.2,165.7,166.25,166.65,167.05,167.45,167.95,168.4,168.85,169.4,170.1,170.8,171.5,172.2,172.85,173.5,173.65,173.8,173.95,174.1,174.25,174.4,174.7,175.05,175.6,176.5,178.5,181.]; HI={175.6,176.5,178.5,181.}
if __name__=='__main__':
    hi=sys.argv[1:]==['hi']; order=[i for i,t in enumerate(T) if (t in HI)==hi and not os.path.exists(f'{O}embr_A_{t:g}.npz')]; FI=[164.85,162.95,163.3,166.25,165.7]; order.sort(key=lambda i:(FI.index(T[i]) if T[i] in FI else 9,T[i] not in HI,T[i])) # 動きの大きいところを先に描いて確かめる; print('残り',len(order),flush=True)
    if order:
        M=h.Maker(3,HB+'k/es3.npz'); print('準備ずみ',flush=True)
        for i in order:
            t=T[i]; w,hh=(3840,2160) if t in HI else (2880,1620); f=f'{HB}k/e{t:g}.npz'; o=f'{O}embr_A_{t:g}'; t0=time.time(); M.make(f,t,T[i-1] if i else None,T[i+1] if i+1<len(T) else None); os.environ['PREF']='ACCURATE' if t in HI else 'FAST'; r=subprocess.run(['nice','-n','12',HB+'bl/bin/python',D+'/sc_embrace.py',HB+'k/es3.npz',f,str(t),o,str(w),str(hh),'10' if t in HI else '9'],capture_output=True,text=True); os.remove(f); print(t,'%.0f秒'%(time.time()-t0),'OK' if os.path.exists(o+'.npz') else 'NG '+r.stderr[-300:],flush=True)
            if os.environ.get('ONE'): from queue_ import hold; hold()
