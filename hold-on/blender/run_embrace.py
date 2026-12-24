"""肌の上の手の場面(reach, held)の静止画を順番に描く。できた分は飛ばす"""
import os,sys,subprocess,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); import embrace as h
HB=h.hd.B; O=HB+'kf/'; T=[161.9,162.4,162.9,163.4,163.9,164.45,164.85,165.2,165.7,166.25,166.65,167.05,167.45,167.95,168.4,168.85,169.4,170.1,170.8,171.5,172.2,172.85,173.2,173.5,173.8,174.1,174.4,174.7,175.05,175.6,176.5,178.,179.8,182.]; HI={175.6,176.5,178.,179.8,182.}
if __name__=='__main__':
    order=[i for i,t in enumerate(T) if not os.path.exists(f'{O}embr_A_{t:g}.npz')]; order.sort(key=lambda i:(T[i] not in HI,T[i])); print('残り',len(order),flush=True)
    if order:
        M=h.Maker(3,HB+'k/es3.npz'); print('準備ずみ',flush=True)
        for i in order:
            t=T[i]; w,hh=(3840,2160) if t in HI else (2880,1620); f=f'{HB}k/e{t:g}.npz'; o=f'{O}embr_A_{t:g}'; t0=time.time(); M.make(f,t,T[i-1] if i else None,T[i+1] if i+1<len(T) else None); os.environ['PREF']='ACCURATE' if t in HI else 'FAST'; r=subprocess.run(['nice','-n','12',HB+'bl/bin/python',D+'/sc_embrace.py',HB+'k/es3.npz',f,str(t),o,str(w),str(hh),'12' if t in HI else '10'],capture_output=True,text=True); os.remove(f); print(t,'%.0f秒'%(time.time()-t0),'OK' if os.path.exists(o+'.npz') else 'NG '+r.stderr[-300:],flush=True)
            if os.environ.get('ONE'): from queue_ import hold; hold()
