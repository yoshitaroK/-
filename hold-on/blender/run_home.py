"""最後の手の場面(home)の静止画を順番に描く。できた分は飛ばす。lo をつけると、指が動くところ(2880幅)だけ、hi をつけると、残り(4K)だけ
形の下ごしらえ(メモリを使う)は、別の仕事(mk)で先にまとめて済ませ、描くあいだはメモリを空けておく"""
import os,sys,re,subprocess,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
HB=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/'; O=HB+'kf/'; T=eval(re.search(r'; T=(\[221.*?\])',open(D+'/home.py').read()).group(1)); LO={228.85,229.05,229.25,229.42,229.6,229.95,230.35}; F=lambda t: f'{HB}k/H{t:g}.npz'
if __name__=='__main__':
    mk=sys.argv[1:2]==['mk']; a=sys.argv[2:3] if mk else sys.argv[1:2]; order=sorted([i for i,t in enumerate(T) if not os.path.exists(f'{O}hand_H_{t:g}.npz') and (not a or (t in LO)==(a==['lo']))],key=lambda i:T[i]!=230.9)
    if mk: # 形の下ごしらえだけ
        import home as h; order=[i for i in order if not os.path.exists(F(T[i]))]; assert os.path.normpath(h.HB)==os.path.normpath(HB) and list(h.T)==T
        if order:
            M=h.MakeH(3,HB+'k/hst3.npz')
            for i in order: t=T[i]; M.make(F(t)+'.tmp.npz',t,T[i-1] if i else None,T[i+1] if i+1<len(T) else None); os.replace(F(t)+'.tmp.npz',F(t))
        sys.exit()
    print('残り',len(order),flush=True)
    if order:
        t0=time.time(); r=subprocess.run(['nice','-n','11',sys.executable,os.path.abspath(__file__),'mk',*a],capture_output=True,text=True); print('準備ずみ %.0f秒'%(time.time()-t0),r.stderr[-300:],flush=True)
        for i in order:
            t=T[i]; w,hh=(2880,1620) if t in LO else (3840,2160); f=F(t); o=f'{O}hand_H_{t:g}'; t0=time.time(); os.environ['PREF']='FAST' if t in LO else 'ACCURATE'; r=subprocess.run(['nice','-n','12',HB+'bl/bin/python',D+'/sc_hand.py',HB+'k/hst3.npz',f,str(t),o,str(w),str(hh),'12','H'],capture_output=True,text=True); ok=os.path.exists(o+'.npz'); ok and os.remove(f); print(t,'%.0f秒'%(time.time()-t0),'OK' if ok else 'NG '+r.stderr[-300:],flush=True)
            if os.environ.get('ONE'): from queue_ import hold; hold()
