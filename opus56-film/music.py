#!/usr/bin/env python3
# v2 music: one continuous 15 s cue, 128 BPM, D minor -> D major. Pure numpy/scipy synthesis.
# Rules learnt from v1: no hard ducking, no dry staccato, no silent gap. Every sustained part overlaps the next one.
import numpy as np, wave, sys
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from scipy.ndimage import minimum_filter1d
SR=48000; B=60/128; L=15.0; N=int(L*SR); M=N+3*SR; PI2=2*np.pi
hz=lambda m:440*2**((m-69)/12); db=lambda x:10**(x/20)
def bus(): return np.zeros((M,2))
def put(b,x,t,g=1.0,pan=0.0):
    if x.ndim==1: a=(pan+1)*np.pi/4; x=np.stack([x*np.cos(a),x*np.sin(a)],1)*1.0
    i=int(round(t*SR)); j=0
    if i<0: j=-i; i=0
    n=min(len(x)-j,M-i)
    if n>0: b[i:i+n]+=x[j:j+n]*g
def saw(f,n,ph):
    inc=np.broadcast_to(np.asarray(f,float)/SR,(n,)); p=(ph+np.cumsum(inc))%1.0; y=2*p-1
    a=p<inc; t=p[a]/inc[a]; y[a]-=t+t-t*t-1; a=p>1-inc; t=(p[a]-1)/inc[a]; y[a]-=t*t+t+t+1; return y
def F(x,kind,fc,o=2): return sosfilt(butter(o,np.asarray(fc)/(SR/2),kind,output='sos'),x,axis=0)
BANK=[180,360,720,1440,2880,5760,11500]
def morph(x,cut): # time-varying low-pass: crossfade between fixed filters, so nothing clicks
    pos=np.clip(np.log2(np.broadcast_to(cut,(len(x),))/BANK[0]),0,len(BANK)-1.001); i=pos.astype(int); f=pos-i; y=np.zeros_like(x)
    for k in range(len(BANK)):
        w=np.where(i==k,1-f,0)+np.where(i+1==k,f,0)
        if w.any(): y+=F(x,'low',BANK[k])*(w[:,None] if x.ndim>1 else w)
    return y
def voices(m,dur,nv,cents,vib=0,width=.85,seed=0,vd=.35,rate=5.2):
    n=int(dur*SR); t=np.arange(n)/SR; o=np.zeros((n,2)); r=np.random.default_rng(seed*1000+int(m*10))
    for k in range(nv):
        d=(2*k/(nv-1)-1) if nv>1 else 0.; f=hz(m)*2**((d*cents+r.normal()*cents*.2)/1200)
        if vib: f=f*2**(vib/1200*np.sin(PI2*(rate+r.normal()*.3)*t+r.random()*6.28)*np.clip(t/vd,0,1))
        s=saw(f,n,r.random()); p=(1+width*d*(1 if k%2 else -1))*np.pi/4; o[:,0]+=s*np.cos(p); o[:,1]+=s*np.sin(p)
    return o/np.sqrt(nv)
def env(n,a,r):
    e=np.ones(n); a=min(int(a*SR),n//2); r=min(int(r*SR),n//2); e[:a]=.5-.5*np.cos(np.pi*np.arange(a)/a); e[n-r:]*=(.5+.5*np.cos(np.pi*np.arange(r)/r)); return e
def ir(n,lo,hi,seed,pre=.016):
    r=np.random.default_rng(seed); t=np.arange(int(n*SR))/SR; o=np.zeros((len(t),2)); e=[90,300,900,2700,7000]; rt=np.geomspace(lo,hi,6)
    for k in range(6):
        x=r.normal(size=(len(t),2)); x=F(x,'low',e[0]) if k==0 else (F(x,'high',e[-1]) if k==5 else F(x,'band',[e[k-1],e[k]])); o+=x*np.exp(-6.9*t/rt[k])[:,None]*[.55,.9,1,1,.8,.5][k]
    o*=np.clip(t/.012,0,1)[:,None]; o=np.concatenate([np.zeros((int(pre*SR),2)),o]); return o/np.sqrt((o**2).sum(0).mean())
def verb(x,h): return np.stack([fftconvolve(x[:,c],h[:,c])[:M] for c in (0,1)],1)
def norm(x,target,t0,t1): # set a bus to a known loudness instead of trusting my ears
    s=F(x[int(t0*SR):int(t1*SR)],'high',90); return x*db(target)/np.sqrt((s**2).mean()+1e-12)
def auto(pts): t=np.arange(M)/SR; return db(np.interp(t,[p[0] for p in pts],[p[1] for p in pts]))[:,None]
bar=lambda k:k*4*B
# ---------------------------------------------------------------- harmony: Dm | Bb..A | Dm | Bb | F | C | D | D
CH=[(0,4,[38,45,50,57,62,64]),(4,2.0,[34,46,53,57,62,65]),(6,2.0,[33,45,52,57,61,64]),(8,4,[38,50,57,62,65,69]),(12,4,[34,46,58,62,65,70]),(16,4,[41,53,57,60,65,72]),(20,4,[36,48,60,64,67,72]),(24,2,[38,50,57,62,66,69,74]),(26,1,[43,50,59,62,67,71,74]),(27,1,[45,52,57,61,64,69,73]),(28,4.6,[38,50,57,62,66,69,74,78])]
# melody climbs the whole way: D E F G A | C-chord run G A C | D
MEL=[(8,3,74),(11,1,76),(12,3,77),(15,1,79),(16,3,81),(19,1,79),(20,1.5,79),(21.5,.5,81),(22,1,82),(23,1,84),(24,2,86),(26,1,83),(27,1,85),(28,4.6,86)]
pad=bus(); choir=bus(); lead=bus(); horn=bus(); ost=bus(); bass=bus(); low=bus(); drm=bus(); fx=bus(); bell=bus(); hat=bus()
for i,(b,d,ns) in enumerate(CH):
    t0=b*B-(.10 if b else 0); dur=d*B+1.05; n=int(dur*SR)
    for j,m in enumerate(ns[1:]):
        put(pad,voices(m,dur,7,13,3,seed=i+7)*env(n,min(.30,.34*d*B) if b else .5,.95)[:,None],t0,.9 if m<60 else .75)
    r=ns[0]; x=voices(r+12,dur,3,5,seed=i+60,width=.2)*.6+voices(r,dur,3,4,seed=i+70,width=.1); t=np.arange(n)/SR; x=np.tanh(1.8*F(x,'low',620,2))+(np.sin(PI2*hz(r)*t)*.75)[:,None]
    put(bass,x*env(n,.05 if b>=8 else .35,.55 if b>=8 else .8)[:,None],b*B-.02)
def ah(m,dur,seed):
    x=voices(m,dur,6,11,26,seed=seed,vd=.5,rate=5.0); y=sum(F(x,'band',[f/2**(.5/q),f*2**(.5/q)],1)*g for f,q,g in ((640 if m<66 else 780,2.6,1.),(1120,3,.75),(2750,4,.36),(3500,4,.22))); return y+F(x,'low',420)*.35
for i,(b,d,ns) in enumerate(CH):
    if b<16: continue
    for m in ns[-3:]:
        dur=d*B+1.1; put(choir,ah(m,dur,i+90)*env(int(dur*SR),.28,1.0)[:,None],b*B-.10,1.0 if b>=24 else .55)
        if b>=24: put(choir,ah(m+12,dur,i+130)*env(int(dur*SR),.45,1.0)[:,None],b*B-.05,.38)
for i,(b,d,m) in enumerate(MEL):
    dur=d*B+.42; n=int(dur*SR); t=np.arange(n)/SR; e=env(n,.055,.40)[:,None]
    x=voices(m,dur,8,9,13,seed=i+200,vd=.3)+.55*voices(m-12,dur,6,8,10,seed=i+230,vd=.3); put(lead,F(F(x,'high',240,1),'low',5600)*e,b*B-.025,.8+.2*min(d,2)/2)
    c=700+2600*np.exp(-t/.5)*np.clip(t/.07,0,1)+900*(b>=20); x=voices(m-24,dur,5,6,7,seed=i+260,vd=.5,width=.5)+.8*voices(m-12,dur,4,5,7,seed=i+290,vd=.5,width=.6); put(horn,morph(np.tanh(1.2*x),c)*e,b*B-.02)
# flowing sixteenths: long decays, so the notes melt into each other
CA={}
def pluck(m,br):
    if (m,br) not in CA:
        n=int(1.5*SR); t=np.arange(n)/SR; x=voices(m,1.5,3,6,seed=5,width=.5)+.5*np.sin(PI2*hz(m)*t)[:,None]; CA[(m,br)]=morph(x,350+br*np.exp(-t/.16))*(np.exp(-t/.42)*np.clip(t/.004,0,1)*env(n,.004,.5))[:,None]
    return CA[(m,br)]
for b,d,ns in CH:
    c=sorted(set((m-50)%12 for m in ns)); base=62; ton=sorted(base+k for k in c); r=base+(ns[0]-50)%12; r=r if r<=69 else r-12; T=[q for q in range(r,r+25) if (q-50)%12 in c]; pat=[0,2,3,2,4,2,3,1]
    for s in range(int(round(min(d,4)*4))):
        t=b*B+s*B/4
        if t>13.6: break
        g=[1,.62,.78,.62][s%4]; put(ost,pluck(T[pat[s%8]%len(T)],1400 if t<1.8 else (2400 if t<3.7 else 5200)),t+np.random.default_rng(s+int(b*9)).normal()*.0015,g,.35*np.sin(s*1.7))
        if 8<=b<24 and s%2==0: put(ost,pluck(T[pat[s%8]%len(T)]-12,2400),t,g*.8)
def bl(m,dur,g=1.):
    t=np.arange(int(dur*SR))/SR; f=hz(m); return g*(np.sin(PI2*f*t+1.6*np.exp(-t/.25)*np.sin(PI2*f*3.51*t))+.35*np.sin(PI2*f*2.003*t)*np.exp(-t/.5))*np.exp(-t/(dur*.28))*np.clip(t/.002,0,1)
for t,m,g in ((0,86,.8),(2*B,81,.55),(4*B,89,.8),(5.5*B,86,.5),(24*B,86,.7)): put(bell,bl(m,2.6,g),t,1,.3*np.sin(t*9))
for k,m in enumerate((74,78,81,86,90,93,98)): put(bell,bl(m,2.4,.55-.03*k),28*B+k*B/4,1,.6*np.sin(k*2.1))
# ---------------------------------------------------------------- drums and hits
R=np.random.default_rng(56)
def taiko(f,g=1.,d=.42):
    n=int(1.6*SR); t=np.arange(n)/SR; p=np.cumsum(f*(1+1.1*np.exp(-t/.035)))/SR; x=np.sin(PI2*p)*np.exp(-t/d)+.45*np.sin(PI2*p*1.59+1)*np.exp(-t/(d*.45))+.25*np.sin(PI2*p*2.41)*np.exp(-t/(d*.25)); nz=R.normal(size=n); x+=F(nz,'band',[250,2600])*np.exp(-t/.028)*.9; return np.tanh(1.7*x)*g*np.clip(t/.0015,0,1)
def boom(g=1.,f=36,d=1.1):
    n=int(3.2*SR); t=np.arange(n)/SR; p=np.cumsum(f*(1+2.6*np.exp(-t/.07)))/SR; x=np.sin(PI2*p)*np.exp(-t/d); nz=F(R.normal(size=(n,2)),'low',900)*np.exp(-t/.34)[:,None]*1.6; return (np.tanh(1.9*x)[:,None]+nz)*g*np.clip(t/.001,0,1)[:,None]
def crash(g=1.,d=1.1,fl=2600):
    n=int(3.4*SR); t=np.arange(n)/SR; x=F(R.normal(size=(n,2)),'high',fl); x+=sum(np.sin(PI2*f*t+R.random()*6)*.10 for f in R.uniform(3000,9500,22))[:,None]; return x*(np.exp(-t/d)*np.clip(t/.002,0,1))[:,None]*g
def swell(dur,g=1.,f0=300,f1=6500,curve=2.6):
    n=int(dur*SR); u=np.arange(n)/n; tail=int(.05*SR); x=morph(R.normal(size=(n,2)),f0*(f1/f0)**u); x=F(x,'high',220); e=u**curve; e[-tail:]*=np.linspace(1,0,tail)**.35; return x*e[:,None]*g
def whoosh(t,g=1.,w=.42): # peaks exactly when the camera crosses the gate
    n=int(w*2.6*SR); u=(np.arange(n)/SR-w)/w; e=np.where(u<0,np.exp(u*3.2),np.exp(-u*2.6)); x=morph(R.normal(size=(n,2)),500+5200*e**1.5)*e[:,None]; pn=np.clip(u,-1,1)*.5; x[:,0]*=1-pn; x[:,1]*=1+pn; put(fx,x*env(n,.05,.3)[:,None],t-w,g)
for t,g in ((0,.5),(4*B,.62),(6*B,.5)): put(drm,taiko(52,g,.6),t)
pat="X..x..x.X.xx..xx"; f1={'X':62,'x':84}
for b in range(8,24):
    s0=(b%4)*4
    for s in range(4):
        c=pat[s0+s]; t=(b+s/4)*B
        if c!='.': put(drm,taiko(f1[c]*(1+.02*R.normal()),1.0 if c=='X' else .58,.40 if c=='X' else .26),t,1,-.25 if c=='x' and s%2 else .2*(c=='x'))
        a=(.55,.25,.42,.25)[s]*(1.25 if b>=16 else 1.); n=int(.16*SR); q=np.arange(n)/SR; put(hat,F(R.normal(size=(n,2)),'high',6800)*(np.exp(-q/.045)*np.clip(q/.002,0,1))[:,None],t,a)
    n=int(.7*SR); q=np.arange(n)/SR; put(drm,np.tanh(2*np.sin(PI2*np.cumsum(47*(1+2.4*np.exp(-q/.022)))/SR)*np.exp(-q/.17))*.62,b*B)
for k in range(8): put(drm,taiko(58,.10+.34*(k/7)**1.4,.5),(27+k/8)*B,1,.2*(-1)**k)
for k in range(16): put(drm,taiko(100+4*k,.14+.42*(k/15)**1.5,.20),(22+k/8)*B,1,.5*np.sin(k*1.3))   # roll into the sky
for t,g in ((7*B,.75),(8*B,1.0),(12*B,.72),(16*B,.78),(20*B,.85),(24*B,1.0),(28*B,1.05)): put(low,boom(g),t)
for t,g,d in ((7*B,.45,.7),(8*B,.95,1.3),(12*B,.5,.9),(16*B,.55,.9),(20*B,.65,1.0),(24*B,1.0,1.7),(28*B,1.05,1.9)): put(fx,crash(g,d),t,.55)
for t,d,g in ((7*B,2.3,.8),(8*B,1.7,.7),(24*B,2.4,.75),(28*B,2.0,.8),(20*B,1.0,.45)): put(fx,swell(d,g),t-d,.55)
for t,g in ((8*B,.9),(12*B,.8),(16*B,.8),(20*B,1.)): whoosh(t,g*.6)
for k in range(150): # 5.5 breaking apart
    t=7*B+.45*R.random()**1.7; n=int(.30*SR); q=np.arange(n)/SR; f=R.uniform(1800,8200); put(fx,np.sin(PI2*f*q+R.random()*6)*np.exp(-q/R.uniform(.012,.07))*np.clip(q/.0006,0,1),t,.085*R.random(),R.uniform(-.9,.9))
for t,m,g in ((8*B,26,1.),(12*B,34,.55),(16*B,29,.6),(20*B,36,.6),(24*B,26,.9),(28*B,26,.9)): # deep brass under the hits
    n=int(2.3*SR); q=np.arange(n)/SR; x=sum(voices(m+k,2.3,5,9,4,seed=int(t*10)+k,width=.7)*a for k,a in ((0,.8),(12,1.),(19,.55),(24,.45))); put(horn,morph(np.tanh(1.5*x),260+2300*np.exp(-q/.45)*np.clip(q/.05,0,1))*(env(n,.03,1.2)*np.exp(-q/1.6))[:,None],t-.01,g*.85)
# ---------------------------------------------------------------- mix
hall=ir(3.2,3.4,1.1,1); room=ir(1.3,1.1,.5,2,.006)
pad=morph(pad,np.interp(np.arange(M)/SR,[0,1.9,3.2,3.75,9.4,11.25,13.1,15],[650,1100,2400,2600,3600,5200,6500,6500])); 
P=lambda x,t,a,b:norm(x,t,a,b)
mus=P(pad,-22.5,4,11)*auto([(0,-2),(2.6,-1),(3.3,1.5),(3.7,2),(3.85,0),(9.4,.5),(11.25,2),(15,2.5)])+P(lead,-19.2,4,11)*auto([(0,0),(11.2,0),(11.4,1.0),(15,1.0)])+P(horn,-19.5,4,11)+P(ost,-20.3,4,11)*auto([(0,2.5),(3.5,2.5),(3.9,0),(11.1,0),(11.6,-1.5),(15,-3)])+P(choir,-19.0,11.6,14)+P(bell,-27,0,3)*auto([(0,0),(11,0),(12,3),(15,3)])
bs=P(bass,-20.0,4,11)*auto([(0,-1.5),(3.7,0),(15,0)])
dr=drm*.60+F(drm,'band',[320,3400],1)*.62+low*.52; dr=.95*np.tanh(dr/.95); ht=P(hat,-33,4,11); fxx=fx*.23
wet=verb(F(mus,'high',160)*.30+F(dr,'high',110)*.22+fxx*.40+ht*.3,hall)*.95+verb(dr*.25+mus*.10,room)*.6
mix=(mus+bs+dr+ht+fxx+wet)*auto([(0,.8),(3.2,.4),(3.75,0),(11.1,0),(11.35,1.6),(15,1.6)])
mix=F(mix,'high',27)
def E20(x): h=int(.02*SR); n=N//h; return 10*np.log10((x[:n*h].reshape(n,h,2)**2).mean((1,2))+1e-12)
for nm,hp in (('full',28),('phone',300)): # how far the drums stand out of the bed, and how even the bed itself is
    m=E20(F(mix,'high',hp,3)); bd=E20(F(mus+bs+verb(F(mus,'high',160)*.30,hall)*.95,'high',hp,3)); on=[m[int(b*B/.02):int(b*B/.02)+4].max()-np.median(m[int(b*B/.02)-7:int(b*B/.02)-1]) for b in range(8,24)]
    k=slice(int(3.9/.02),int(13.9/.02)); sm=np.convolve(bd,np.ones(25)/25,'same'); print('%s: beat accents median %.1f dB (max %.1f); bed alone wobbles %.1f dB (worst dip %.1f)'%(nm,np.median(on),max(on),(bd-sm)[k].std(),(bd-sm)[k].min()))
np.save('build/mix.npy',mix[:N].astype(np.float32))
# ---------------------------------------------------------------- master: tone, slow glue compression (max ~2 dB), look-ahead limiter
def peq(x,f,g,q=.8):
    A=10**(g/40); w=PI2*f/SR; al=np.sin(w)/(2*q); b=[1+al*A,-2*np.cos(w),1-al*A]; a=[1+al/A,-2*np.cos(w),1-al/A]; return sosfilt([[b[0]/a[0],b[1]/a[0],b[2]/a[0],1,a[1]/a[0],a[2]/a[0]]],x,axis=0)
for f,g,q in ((70,0,.8),(260,-1.5,.8),(3200,1.5,.7),(12000,-4.5,.5),(38,-2.5,.7)): mix=peq(mix,f,g,q)
mix=F(mix,'low',16500,2)
mix=mix[:N]; mono=(F(mix,'high',120)**2).mean(1); k=int(.25*SR); e=np.sqrt(fftconvolve(mono,np.hanning(k)/np.hanning(k).sum(),'same').clip(1e-9)); ld=20*np.log10(e); thr=np.percentile(ld,55); gr=-np.clip((ld-thr)*.35,0,2.0); mix*=db(gr)[:,None]
G=float(sys.argv[1]) if len(sys.argv)>1 else -5.4
mix*=db(G); up=np.abs(resample_poly(mix,4,1,axis=0)).max(1).reshape(-1,4).max(1); need=np.minimum(1,db(-1.3)/np.maximum(up,1e-9)); k=int(.006*SR); g=minimum_filter1d(need,2*k+1); w=np.hanning(2*k+1); g=np.minimum(fftconvolve(g,w/w.sum(),'same'),1); mix*=g[:,None]
t=np.arange(N)/SR; mix*=(np.clip(t/.03,0,1)*np.where(t>14.0,.5+.5*np.cos(np.pi*np.clip((t-14.0)/1.0,0,1)),1))[:,None]
print('limiter: max %.1f dB at %.2fs, active %.1f%% of the time; next worst '%(-20*np.log10(g.min()),g.argmin()/SR,100*(g<.89).mean()),['%.2fs %.1fdB'%(b*B,-20*np.log10(g[int(b*B*SR):int((b+1)*B*SR)].min())) for b in range(32) if g[int(b*B*SR):int((b+1)*B*SR)].min()<.9])
o=wave.open('build/music.wav','wb'); o.setnchannels(2); o.setsampwidth(3); o.setframerate(SR); q=np.clip(mix*8388607,-8388608,8388607).astype('<i4').reshape(-1); o.writeframes(q.view(np.uint8).reshape(-1,4)[:,:3].tobytes()); o.close()
