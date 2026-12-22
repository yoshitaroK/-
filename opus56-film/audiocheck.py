#!/usr/bin/env python3
# measures what v1 got wrong: holes in the envelope, full band and on a phone speaker (>300 Hz); plus loudness curve and tone
import numpy as np, wave, sys, subprocess
from scipy.signal import butter, sosfilt
f=sys.argv[1]; raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout; x=np.frombuffer(raw,np.float32).reshape(-1,2).astype(float); SR=48000
def E(s,ms=20): h=int(ms*SR/1000); n=len(s)//h; return 10*np.log10((s[:n*h].reshape(n,h,-1)**2).mean((1,2))+1e-12)
for nm,s in (('full',x),('phone >300Hz',sosfilt(butter(4,300/24000,'high',output='sos'),x,axis=0))):
    d=E(s); t=np.arange(len(d))*.02; out=[]
    for i in range(len(d)):
        if .3<t[i]<14 and d[i]==d[max(0,i-6):i+7].min():
            q=min(d[max(0,i-12):i+1].max(),d[i:i+13].max())-d[i]   # must be louder on BOTH sides: a real hole, not a decay
            if q>4: out.append((round(t[i],2),round(q,1)))
    print(nm,'holes >4dB:',len(out),'deepest',max([q for _,q in out],default=0),out[:12]); a=E(s,500); print('  level per 0.5s:',' '.join('%.0f'%v for v in a))
S=np.abs(np.fft.rfft(x.mean(1)*np.hanning(len(x))))**2; fr=np.fft.rfftfreq(len(x),1/SR); o=[(c,10*np.log10(S[(fr>c/1.414)&(fr<c*1.414)].sum())) for c in (31.5,63,125,250,500,1000,2000,4000,8000,16000)]; m=max(v for _,v in o); print('octaves:',' '.join('%g:%.0f'%(c,v-m) for c,v in o))
r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; print(' '.join(l.strip() for l in r[r.rfind('Summary'):].splitlines() if any(k in l for k in ('I:','LRA:','Peak:'))))
