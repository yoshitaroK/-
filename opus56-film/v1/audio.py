import numpy as np, wave
from scipy.signal import butter,sosfilt
SR=48000;L=SR*15;rg=np.random.default_rng(3)
dry=np.zeros((L+SR,2));wet=np.zeros((L+SR,2))
def put(x,t,g=1,pan=0,send=.2,duck=None):
    i=int(t*SR);x=x[:max(0,L+SR-i)];s=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*g
    dry[i:i+len(x)]+=s;wet[i:i+len(x)]+=s*send
T=lambda d:np.arange(int(d*SR))/SR
def filt(x,f,k='low',o=2):return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
nz=lambda d:rg.standard_normal(int(d*SR))
m=lambda n:440*2**((n-69)/12)
def saw(f,d,det=.006):
    t=T(d);return sum(2*((t*f*(1+k*det)+rg.random())%1)-1 for k in(-1,-.4,.3,1))/4
# keys
P='すごさが伝わる、かっこいい動画を15秒で作って'
for k in range(1,len(P)+1):
    t=.2+1.1*k/len(P);x=nz(.03)*np.exp(-T(.03)*220);put(filt(x,[1800,7000],'band')+.5*np.sin(2*np.pi*190*T(.03))*np.exp(-T(.03)*130),t,.34*rg.uniform(.7,1),rg.uniform(-.3,.3),.12)
x=nz(.09)*np.exp(-T(.09)*70);put(filt(x,2600)+np.sin(2*np.pi*110*T(.09))*np.exp(-T(.09)*50),1.5,.6)
def riser(t0,d,g):
    t=T(d);u=t/d;n=nz(d);y=np.zeros_like(n);B=8
    for b in range(B):
        a=np.exp(-((u*B-b-.5)**2)*1.2);y+=filt(n,[200*1.6**b,500*1.6**b],'band')*a
    ph=np.cumsum(120*2**(u*3))/SR;put((y+.25*np.sin(2*np.pi*ph))*u**2.2,t0,g,0,.35)
riser(1.5,.48,.9);riser(3.4,.6,.35);riser(5.4,.6,.4);riser(6.6,.4,.35);riser(8.6,.4,.3);riser(10.1,.4,.3);riser(11.8,1.08,1.0)
def boom(t0,g,d=1.6):
    t=T(d);f=38+110*np.exp(-t*22);put(np.tanh(1.8*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t*2.6),t0,g,0,.12)
    put(filt(nz(d),3500)*np.exp(-t*7),t0,g*.45,0,.7)
boom(2,.95);boom(4,.6,1);boom(6,.65,1);boom(7,.6,1);boom(9,.6,1);boom(10.5,.6,1);boom(13,1.05,2)
# groove
def kick(t0):t=T(.3);put(np.sin(2*np.pi*np.cumsum(46+130*np.exp(-t*38))/SR)*np.exp(-t*11),t0,.75,0,.03)
def hat(t0,g,p):put(filt(nz(.05),7500,'high')*np.exp(-T(.05)*90),t0,g,p,.12)
def clap(t0):
    t=T(.22);put(filt(nz(.22),[900,5200],'band')*np.exp(-t*24),t0,.42,0,.45)
for k in range(30):
    t0=2+k*.5
    if t0>=12.5:break
    kick(t0)
    if k%2:clap(t0)
for k in range(84):
    if 3<=2+k*.125<12.5:hat(2+k*.125,.16 if k%4==2 else .07,.35*(-1)**k)
ch=[(2,[38,57,60,65,69,76]),(4,[34,58,62,65,69,77]),(6,[36,55,60,64,67,79]),(7,[34,58,62,65,69,77]),(9,[36,60,64,67,71,79]),(10.5,[38,57,62,65,69,81]),(12,[33,57,61,64,69,79])]
duck=np.ones(L+SR)
for k in range(21):
    i=int((2+k*.5)*SR);d=T(.32);duck[i:i+len(d)]=np.minimum(duck[i:i+len(d)],.3+.7*(d/.32))
bus=np.zeros((L+SR,2))
for t0,c in ch:
    d={2:2,4:2,6:1,7:2,9:1.5,10.5:1.5,12:.88}[t0];t=T(d);e=np.minimum(1,t/.02)*np.minimum(1,(d-t)/.03);i=int(t0*SR)
    for ci in(0,1):
        pad=sum(saw(m(n),d,.007) for n in c[1:]);pad=filt(pad,1400+120*(t0-2))
        bus[i:i+len(t),ci]+=pad*.05*e
    for k in range(int(d/.125)):
        n=c[1+[0,2,4,3,1,4,2,3][k%8]]+12;tt=T(.3);put(filt(saw(m(n),.3,.003),2600+200*k)*np.exp(-tt*13),t0+k*.125,.17,.5*(-1)**k,.5)
        b=T(.12);bi=i+int(k*.125*SR);bb=np.tanh(2*filt(saw(m(c[0]),.12,.002),420))*np.minimum(1,(.12-b)/.01);bus[bi:bi+len(b)]+=bb[:,None]*.17
for t0,d in((7.12,.87),(9.12,.87),(10.62,.87)):
    for k in range(14):
        u=k/14;tt=T(.05);put(np.sin(2*np.pi*(700*2**(u*1.5))*tt)*np.exp(-tt*90),t0+d*u**2,.16,.2,.4)
dry+=bus*duck[:,None];wet+=bus*duck[:,None]*.2
# final D major
t=T(3);
for n in[26,38,50,57,62,66,69,74,81]:
    x=filt(saw(m(n),3,.006),2600)*np.minimum(1,t/.01)*np.exp(-t*.45);put(x,13,.12,rg.uniform(-.6,.6),.6)
for k,n in enumerate([86,90,93,98]):
    x=(np.sin(2*np.pi*m(n)*t)+.3*np.sin(2*np.pi*2.76*m(n)*t)*np.exp(-t*9))*np.exp(-t*3.2);put(x,13.5+k*.125,.1,(-1)**k*.4,.8)
ir=np.stack([filt(nz(2.2),5500)*np.exp(-T(2.2)*2.7) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
n=1<<20
rev=np.stack([np.fft.irfft(np.fft.rfft(wet[:,c],n)*np.fft.rfft(ir[:,c],n),n)[:L+SR] for c in(0,1)],1)
# gap before the drop
g=np.ones(L+SR);a,b=int(12.88*SR),int(13*SR);g[a-480:a]=np.linspace(1,.05,480);g[a:b]=.05
y=(dry+rev*.8)*g[:,None];y=np.tanh(y[:L]*1.05);f=int(.5*SR);y[-f:]*=np.linspace(1,0,f)[:,None]**1.5
y*=.8/np.abs(y).max();w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype('<i2').tobytes())
for s in range(0,30):q=y[int(s*.5*SR):int((s+1)*.5*SR)];print(s*.5,round(20*np.log10(np.sqrt((q**2).mean())+1e-9),1),end=' | ')
