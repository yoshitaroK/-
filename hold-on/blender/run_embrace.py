"""肌の上の手の場面(reach, held)の静止画を順番に描く。できた分は飛ばす。hi をつけると、大写しの4枚(4K)だけを描く。つけないと、残り
形の下ごしらえ(3GB使う)は、別の仕事(mk)で先にまとめて済ませ、描くあいだはメモリを空けておく(書き出しと並べると、14GBの上限で落とされていた)"""
import os,sys,subprocess,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
HB=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/'; O=HB+'kf/'; T=[161.9,162.6,162.95,163.3,163.9,164.45,164.85,165.2,165.7,166.25,166.65,167.05,167.45,167.95,168.4,168.85,169.4,170.1,170.8,171.5,172.2,172.85,173.5,173.65,173.8,173.95,174.1,174.25,174.4,174.7,175.05,175.6,176.5,178.5,181.]; HI={175.6,176.5,178.5,181.}; F=lambda t: f'{HB}k/e{t:g}.npz'
if __name__=='__main__':
    hi=sys.argv[-1]=='hi'; order=[i for i,t in enumerate(T) if (t in HI)==hi and not os.path.exists(f'{O}embr_A_{t:g}.npz')]
    if sys.argv[1:2]==['mk']: # 形の下ごしらえだけ
        import embrace as h; order=[i for i in order if not os.path.exists(F(T[i]))]; assert h.hd.B==HB
        if order:
            M=h.Maker(3,HB+'k/es3.npz')
            for i in order: t=T[i]; M.make(F(t)+'.tmp.npz',t,T[i-1] if i else None,T[i+1] if i+1<len(T) else None); os.replace(F(t)+'.tmp.npz',F(t))
        sys.exit()
    print('残り',len(order),flush=True)
    if order:
        t0=time.time(); r=subprocess.run(['nice','-n','11',sys.executable,os.path.abspath(__file__),'mk']+(['hi'] if hi else []),capture_output=True,text=True); print('準備ずみ %.0f秒'%(time.time()-t0),r.stderr[-300:],flush=True)
        for i in order:
            t=T[i]; w,hh=(3840,2160) if t in HI else (2880,1620); f=F(t); o=f'{O}embr_A_{t:g}'; t0=time.time(); os.environ['PREF']='ACCURATE' if t in HI else 'FAST'; r=subprocess.run(['nice','-n','12',HB+'bl/bin/python',D+'/sc_embrace.py',HB+'k/es3.npz',f,str(t),o,str(w),str(hh),'10' if t in HI else '9'],capture_output=True,text=True); ok=os.path.exists(o+'.npz'); ok and os.remove(f); print(t,'%.0f秒'%(time.time()-t0),'OK' if ok else 'NG '+r.stderr[-300:],flush=True)
            if os.environ.get('ONE'): from queue_ import hold; hold()
