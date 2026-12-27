"""音楽・効果音・声。python music.py 出力.wav"""
import numpy as np,soundfile as sf,subprocess,sys,mido,os
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly,stft,istft
S='/tmp/claude-0/s/813403048463/scratchpad/'; W=S+'w/au/'; os.makedirs(W,exist_ok=True); SR=48000; DUR=67.0; N=int(DUR*SR); rg=np.random.default_rng(7)
def tm(d): return np.arange(int(d*SR))/SR
def ft(x,f,k='low',o=2): s=butter(o,np.array(f)/(SR/2),k,output='sos'); return sosfilt(s,x,axis=0)
def st(x): return np.repeat(x[:,None],2,1) if x.ndim==1 else x
def ad(bus,x,t,g=1.,pan=0.):
    if not np.isfinite(x).all(): import traceback; print('NaN at',t,traceback.extract_stack()[-2].lineno); x=np.nan_to_num(x)
    x=st(x)*g*np.array([min(1,1-pan),min(1,1+pan)]); i=int(t*SR); a=max(0,-i); i=max(0,i); n=min(len(x)-a,len(bus)-i); bus[i:i+n]+=x[a:a+n] if n>0 else 0
def env(d,a=.01,r=.1,c=1.): n=int(d*SR); e=np.ones(n); A=int(a*SR); R=int(r*SR); e[:A]=np.linspace(0,1,A)**c if A else 1; e[n-R:]*=np.linspace(1,0,R)**1.5; return e
def ir(d,dec,lo=200,hi=7000,seed=1): r=np.random.default_rng(seed); t=tm(d); x=r.standard_normal((len(t),2))*np.exp(-t/dec*3.)[:,None]; x=ft(ft(x,hi),lo,'high'); x[:int(.012*SR)]*=.2; return x/np.sqrt((x**2).sum(0))
HALL=ir(4.2,2.6); ROOM=ir(.9,.45,250,6000,2)
def rv(x,I=HALL): x=st(x); return np.stack([fftconvolve(x[:,c],I[:,c]) for c in (0,1)],1)
def smp(i,t0=0.,d=None,g=1.): # 実録の音
    p=W+f'{i}.wav'
    if not os.path.exists(p): subprocess.run(['ffmpeg','-v','error','-y','-i',S+f'dl/sfx/{i}.mp3','-ar',str(SR),'-ac','2',p],check=True)
    x,_=sf.read(p); x=x[int(t0*SR):]; x=x[:int(d*SR)] if d else x; return x/np.abs(x).max()*g
def fl(notes,prog,name,cc=None): # notes: (始まり, 長さ, 音の高さ, 強さ)
    m=mido.MidiFile(ticks_per_beat=480); T=mido.MidiTrack(); m.tracks.append(T); T.append(mido.MetaMessage('set_tempo',tempo=500000)); T.append(mido.Message('program_change',program=prog)); ev=[]
    for a,d,p,v in notes: ev+=[(a,1,mido.Message('note_on',note=p,velocity=v)),(a+d,0,mido.Message('note_off',note=p))]
    for a,v in cc or []: ev.append((a,0,mido.Message('control_change',control=11,value=int(v))))
    ev.sort(key=lambda e:(e[0],e[1])); t=0
    for a,_,e in ev: k=int(round(a*960)); e.time=max(0,k-t); t=max(t,k); T.append(e)
    m.save(W+name+'.mid'); subprocess.run(['fluidsynth','-ni','-q','-g','0.7','-R','0','-C','0','-r',str(SR),'-F',W+name+'.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',W+name+'.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); x,_=sf.read(W+name+'.wav'); o=np.zeros((N,2)); n=min(N,len(x)); o[:n]=x[:n]; return o
def saw(f,d,det=(0,),seed=0): t=tm(d); r=np.random.default_rng(seed); return sum(2*((t*f*2**(c/1200)+r.random())%1)-1 for c in det)/len(det)
def braam(f,d,g=1.): x=saw(f,d,(-14,-6,0,7,13),1)+.7*saw(f*2,d,(-9,0,9),2)+.35*saw(f*3,d,(-5,5),3); t=tm(d); c=np.exp(-t*1.5); a=ft(x,260); b=ft(x,1500); y=np.tanh((a*(1-c)+b*c)*2.2*env(d,.02,d*.55)); return y*g
def sub(f0,f1,d,k=6.): t=tm(d); f=f1+(f0-f1)*np.exp(-t*k*2.2); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*k/d*.55)*env(d,.002,.05)
def hit(d=3.,f=38.): return np.tanh(sub(120,f,d,5)*1.8)+ft(rg.standard_normal(int(d*SR)),900)*np.exp(-tm(d)*9)*.8
def noise(d,lo,hi): return ft(ft(rg.standard_normal((int(d*SR),2)),hi),lo,'high')
def riser(d,f0=200,f1=5000,p=2.2): # 上がっていく雑音
    n=int(d*SR); x=rg.standard_normal((n,2)); o=np.zeros((n,2)); B=2048; w=np.hanning(B)
    for i in range(0,n-B,B//2): u=i/n; f=f0*(f1/f0)**u; o[i:i+B]+=ft(ft(x[i:i+B],min(f*1.8,20000)),max(f*.55,30),'high')*w[:,None]
    return o*(np.linspace(0,1,n)**p)[:,None]
def heart(): a=sub(75,42,.28,7); o=np.zeros(int(.7*SR)); o[:len(a)]+=a; i=int(.23*SR); o[i:i+len(a)]+=a*.7; return ft(o,140)
def kick(): return np.tanh(sub(150,44,.42,8)*2.)+ft(rg.standard_normal(int(.42*SR)),3500,'high')*np.exp(-tm(.42)*260)*.4
def snare(): t=tm(.40); return np.tanh((ft(rg.standard_normal(len(t)),1400,'high')*np.exp(-t*15)*.9+np.sin(2*np.pi*185*t)*np.exp(-t*24))*1.5)
def hat(d=.05): t=tm(.16); return ft(rg.standard_normal(len(t)),7800,'high')*np.exp(-t/d*1.2)
mus=np.zeros((N,2)); fx=np.zeros((N,2)); sd=np.zeros((N,2)); vo=np.zeros((N,2)); vs=np.zeros((N,2))
# ---- 場面の時刻
P1,P2,EA,P4,TI,N6,N7,N8,N9,R1,EB,R2,R3,WI,CH,END=0.,4.4,9.6,11.1,14.3,17.5,21.5,25.5,28.8,32.5,38.1,39.7,46.7,49.3,54.3,65.5
# ---- ピアノ
D=[(.5,3.,50,46),(.5,3.,57,40),(1.25,2.,65,50),(2.0,2.,69,52),(2.75,2.4,70,58),(3.5,2.4,69,48),(4.6,3.,46,48),(4.6,3,53,40),(5.35,2.,62,46),(6.35,2.5,64,60),(6.35,2.5,63,44),(7.85,2.5,61,52),(8.6,1.6,57,44)]
for b,ns in ((TI+.0,(38,50,57,62,65)),(TI+.75,(69,)),(TI+1.5,(70,)),(TI+2.25,(69,)),(TI+2.62,(64,))): D+=[(b,2.6,n,84 if n<60 else 76) for n in ns]
D+=[(N6+.3+i*.75,2.2,n,v) for i,(n,v) in enumerate([(62,40),(69,42),(70,46),(69,38),(64,40)])]+[(R1+.5,4.,50,34),(R1+1.4,3.,69,32),(R1+2.2,3.,65,30),(R1+3.6,4.,38,60),(R1+3.6,3.,39,40)]
D+=[(R2+.1+i*1.5,3.,n,40) for i,n in enumerate((38,38,41,39))]+[(R2+1.6+i*1.5,1.4,n,34) for i,n in enumerate((76,75,70))]
M=[(62,69),(65,70),(64,69),(62,68)]
for k in range(3): 
    b=CH+2.+k*1.5; D+=[(b,1.5,38-12+(0,3,1)[k],84),(b,1.5,38+(0,3,1)[k],80),(b+.375,.8,M[k][0],62),(b+.75,.8,M[k][1],66),(b+1.125,.8,M[k][0]+12,56)]
D+=[(CH+6.5,2.7,26,90),(CH+6.5,2.7,38,84)]+[(CH+6.5+i*.1875,.4,n,54+i*3) for i,n in enumerate((62,69,70,74,70,69,62,69,70,74,76,77,81,82))]
pn=fl(D,0,'pn'); pn=ft(pn,3800)+.25*pn; tw=np.arange(N)/SR; ix=np.arange(N)+ (np.sin(2*np.pi*.55*tw)*22+np.sin(2*np.pi*.17*tw)*60); pn=np.stack([np.interp(ix,np.arange(N),pn[:,c]) for c in (0,1)],1); mus+=pn*1.9+rv(pn)[:N]*.95
# ---- 弦
s1=fl([(0,4.6,38,70),(0,4.6,45,60),(0,9.6,50,60),(4.4,5.2,34,72),(4.4,5.2,46,60),(4.4,5.2,53,56),(P4,3.2,37,90),(P4,3.2,49,84),(P4,3.2,56,80),(P4+.9,2.3,62,88),(P4+.9,2.3,61,88),(TI,3.2,38,96),(TI,3.2,50,92),(TI,3.2,57,88),(TI,3.2,62,88),(TI,3.2,65,84),(N6,4,38,60),(N6,4,57,48),(R1+3.4,4.2,37,74),(R1+3.4,4.2,49,70),(R2,7.,38,70),(R2,7.,45,60),(R2+4.4,5.,39,76),(R2+4.4,5.,46,66)]+[(CH+2+k*1.5,1.5,n+(0,3,1)[k],96) for k in range(3) for n in (38,50,57,62)]+[(CH+6.5,2.7,n,108) for n in (38,45,50,57,62,65,69,74)],48,'s1',[(0,30),(1,60),(3.8,86),(4.4,56),(6.3,70),(9.4,100),(9.6,10),(P4,40),(P4+1,90),(TI-.1,124),(TI,118),(N6-.4,60),(N6,44),(R1,30),(R1+3.4,50),(R1+4,100),(EB,60),(R2,50),(R2+4.4,86),(R3,60),(CH,60),(CH+2,100),(CH+6.5,90),(CH+9.1,127)]); mus+=s1*.95+rv(s1)[:N]*.65
s2=fl([(N7+.5,4.8,p,90) for p in (61,62,67,68)]+[(N8,4.15,p,112) for p in (49,50,62,63,68,74,75,80)]+[(R1+3.4,1.8,p,80) for p in (74,75,80)]+[(EB,1.6,p,86) for p in (73,74,79)]+[(WI+3.6,1.4,p,100) for p in (61,62,74,75,86,87)],44,'s2',[(N7,8),(N7+2.6,90),(N7+3,120),(N8,84),(N8+4.1,127),(R1,10),(R1+3.3,10),(R1+3.6,80),(R1+5.2,40),(EB,40),(EB+1.5,110),(WI,20),(WI+3.6,40),(WI+5,127)]); mus+=s2*.75+rv(s2)[:N]*.55
hv=fl([(WI+.1,4.8,93,70),(WI+.1,4.8,86,54),(N9+1.,2.8,93,40)],40,'hv',[(0,30),(WI,16),(WI+3.6,74),(CH,20)]); mus+=ft(hv,5200)*.40+rv(hv)[:N]*.5
# ---- 低い音と打楽器
for a,d,f,g in ((0,9.6,36.7,.10),(P4,3.2,34.6,.15),(N6,8.,36.7,.10),(N8,4.1,36.7,.17),(R1,5.6,36.7,.07),(EB,9.,34.6,.13),(R3,7.6,36.7,.11),(CH,9.2,36.7,.14)): t=tm(d); ad(mus,(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.005*t)+.10*ft(saw(f*2,d,(-8,8)),300))*env(d,min(1.5,d*.3),.5),a,g)
def beat(t0,n,B=.75,g=1.):
    for i in range(n):
        b=t0+i*B
        if i%2==0: ad(mus,kick(),b,.60*g); ad(mus,sub(74,36.7,.7,5),b,.42*g)
        else: s=snare(); ad(mus,s,b,.30*g); ad(mus,rv(s,ROOM)*.5,b,.30*g)
        if i%4==2: ad(mus,kick(),b+B*.75,.42*g)
        for k in range(4): ad(mus,hat(.10 if k==2 else .04),b+k*B/4+(.02 if k%2 else 0),(.10,.045,.085,.05)[k]*g,.25*(-1)**k)
beat(TI,4,g=1.05); beat(CH+2.,10,g=.92)
for t,g,f in ((P4+1.,.85,34.6),(TI,1.,36.7),(TI+.86,.55,36.7),(N7+2.8,.75,34.6),(R1+3.5,.6,34.6),(WI+4.0,.85,36.7),(CH+2.,.42,36.7),(CH+3.5,.42,43.6),(CH+5.,.5,38.9),(CH+6.5,.5,36.7)): ad(mus,rv(hit(3.,f)*.3)+0,t,g*.55); ad(mus,hit(3.,f),t,g*.55)
for t,d,f,g in ((P4+1.,1.9,34.6,.20),(TI,3.1,36.7,.26),(TI+.86,2.2,73.4,.12),(N7+2.8,1.6,34.6,.16),(N8+1.9,2.1,38.9,.18),(R1+3.5,2.,34.6,.16),(WI+4.,1.,36.7,.26),(CH+6.5,2.6,36.7,.16)): b=braam(f,d); ad(mus,b,t,g); ad(mus,rv(b),t,g*.35)
for t0,t1,g in ((P4+.3,TI,.40),(N7+1.2,N7+2.8,.24),(N8+1.0,N9+.84,.42),(R1+2.4,R1+3.5,.20),(EB+.3,R2,.16),(WI+2.4,WI+4.,.26),(CH+.7,CH+2.,.22),(CH+6.8,CH+9.15,.28)): ad(mus,riser(t1-t0),t0,g)
for t in list(np.arange(EA+.05,P4,.62))+list(np.arange(N7+1.,N7+2.7,.55))+list(np.arange(EB+.1,R2,.58))+list(np.arange(R2+.3,R3+2.4,1.02))+list(np.arange(WI+.2,WI+3.9,.92)): ad(mus,heart(),t,.55)
# ---- 効果音
amb=smp('0647',30,16,.5); amb=ft(amb,3800)*env(16,1.2,.8)[:,None]; ad(fx,amb[:int(9.75*SR)]*env(9.75,.8,.12)[:,None],0,.34); ad(fx,ft(amb[:int(3.3*SR)],700)*env(3.3,.2,.1)[:,None],P4,.55)
tr=smp('0120',5.5,8,.9); pk=np.argmax(np.convolve((tr**2).mean(1),np.ones(9600)/9600,'same'))/SR; ad(fx,tr*env(8,.8,2.5)[:,None],TI-.25-pk,.95); ad(fx,ft(noise(2.2,60,900),900)*env(2.2,1.2,.5)[:,None],P4+2.4,.5)
for t in np.arange(0,9.4,.75): x=ft(rg.standard_normal(900),3000,'high')*np.exp(-np.arange(900)/70); ad(fx,x,t,.07 if int(t/.75)%2 else .05,.4) # 時計
def step(k,g=1.): # 靴音1つ
    x=smp('0514',0,10); e=np.convolve(np.abs(x).max(1),np.ones(480)/480,'same'); pks=[]; y=e.copy()
    for _ in range(9): i=int(np.argmax(y)); pks.append(i); y[max(0,i-9600):i+9600]=0
    i=sorted(pks)[k%9]; q=x[max(0,i-1200):i+9000]; return q/np.abs(q).max()*env(len(q)/SR+1e-6,.002,.08)[:len(q),None]*g
for i in range(3): ad(fx,step(i),P2+3.55+i*.60,.42,-.1-.15*i)
for i in range(3): s=step(i+3); ad(fx,ft(s,1500),P2+2.05+i*.60,.13,-.2); ad(fx,rv(s)*.5,P2+2.05+i*.60,.16,-.2) # 影の足音は遠く
for i in range(7): t=.57*i+.05; s=step(i); ad(fx,s,N6+t,.20+.045*i,.12); ad(fx,rv(s)*.4,N6+t,.25)
for i in range(4): ad(fx,step(i+2),N7+.05+i*.57,.42,-.3+.12*i)
ng=ft(noise(7.9,120,2600),2600)*(.5+.5*np.sin(2*np.pi*.21*tm(7.9)))[:,None]*env(7.9,1.,.8)[:,None]; ad(fx,ng,N6,.05); ne=smp('2118',0,8.); ne=np.concatenate([ne]*4)[:int(11.4*SR)]; ad(fx,ne*env(len(ne)/SR+1e-6,.8,.02)[:len(ne),None],N6,.16)
for t,d,g in ((N7+.7,1.3,.5),(N7+2.2,.8,.7),(R1+2.7,.9,.5),(R3+.15,.6,.45),(WI+1.0,.7,.42),(P4+.75,.6,.45),(TI+.1,.55,.6),(TI+.80,.45,.55)): w=riser(d,300,2600,1.6); w=np.concatenate([w,w[::-1]*np.linspace(1,0,len(w))[:,None]**2]); ad(fx,ft(w,2200),t-.1,g*.55); ad(fx,rv(w)*.3,t-.1,g*.4)
gr=saw(41,3.6,(-20,0,17),9)*np.interp(tm(3.6),[0,.5,2.,3.6],[0,.4,.8,1.]); gr=np.tanh(ft(gr*(1+.6*np.sin(2*np.pi*23*tm(3.6))),(90,900),'band')*4)*env(3.6,.3,.02); ad(fx,gr,N8+.5,.13); ad(fx,rv(gr)*.3,N8+.5,.13) # 影のうなり
bl=smp('2143',0,3.2); ad(fx,bl,N8+1.7,.42); ad(fx,smp('2143',0,1.),N9-.05,.5); pp=smp('2039'); i=int(np.argmax(np.abs(pp).max(1))); pp=pp[max(0,i-200):i+int(1.6*SR)]; ad(fx,pp*env(len(pp)/SR+1e-6,.001,.5)[:len(pp),None],N9+.85,1.05); ad(fx,rv(pp)*.8,N9+.85,.6); ad(fx,hit(1.8,40),N9+.85,.5)
br=smp('1103',0,6.); ad(fx,br*env(6.,.05,.6)[:,None],R1+.05,.30); br2=smp('2195',0,3.); ad(fx,br2*env(3.,.1,.5)[:,None],EB+.05,.32)
rt=noise(22.,60,420); ad(fx,rt*env(22.,1.5,.5)[:,None],R1,.045); ad(fx,rv(sub(300,900,.5,2)*.2)*.5,R1+3.5,.4)
wd=noise(5.4,200,1100)*(.6+.4*np.sin(2*np.pi*.35*tm(5.4)))[:,None]; ad(fx,wd*env(5.4,.8,.4)[:,None],WI-.2,.11); 
for k in range(4): c=saw(95+k*9,.32,(0,5),k)*np.exp(-tm(.32)*7); ad(fx,rv(ft(c*(1+np.sin(2*np.pi*31*tm(.32))),(300,1600),'band'))*.5,WI+1.65+k*.44,.10,-.5)
sts=smp('0606',0,26.); e=np.convolve(np.abs(sts).max(1),np.ones(480)/480,'same'); y=e.copy(); pks=[]
for _ in range(10): i=int(np.argmax(y)); pks.append(i); y[max(0,i-12000):i+12000]=0
for k in range(10): # 階段を上がってくる足音
    i=sorted(pks)[k%10]; q=sts[max(0,i-900):i+13000]; q=q/np.abs(q).max()*env(len(q)/SR+1e-6,.002,.12)[:len(q),None]; ad(fx,ft(q,500+130*k),CH+.45+k*.86,.16+.035*k,.35); ad(fx,rv(ft(q,900))*.4,CH+.45+k*.86,.16+.03*k,.35)
kn=smp('0374'); e=np.abs(kn).max(1); i=int(np.argmax(e>.35)); one=kn[max(0,i-150):i+int(.19*SR)]; one=one*env(len(one)/SR+1e-6,.001,.05)[:len(one),None]
for k,t in enumerate((CH+9.20,CH+9.50,CH+9.80)): x=one/np.abs(one).max(); ad(fx,x,t,.95+.03*k); ad(fx,ft(x,260)*2.2,t,.8); ad(fx,rv(x)*.6,t,.55)
ad(fx,hit(1.6,36.7),CH+9.35,.0)
# ---- 声
def rd(n): x,sr=sf.read(S+f'w/voice/{n}.wav'); return resample_poly(x,2,1)
def comp(x,th=.12,r=3.): e=np.sqrt(ft(x**2,12.,'low',1).clip(1e-9)); return x*np.where(e>th,(th/e)**(1-1/r),1.)
def evan(n,t,g=1.,room=.0): x=rd(n); x=ft(x,75,'high'); x=x+ft(x,(140,320),'band')*.35+ft(x,3200,'high')*.35; x=comp(x); x=x/np.abs(x).max(); x=x*.150/np.sqrt((x[np.abs(x)>.03]**2).mean()); x=np.tanh(x*1.1)/1.1; ad(vo,x,t,g); ad(vo,rv(x,ROOM),t,g*(.10+room)); ad(vo,rv(x)*.35,t,g*.18)
def rat(x,r): return np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x)
def whisper(x): f,_,Z=stft(x,SR,nperseg=1024); r=np.random.default_rng(3); _,y=istft(np.abs(Z)*np.exp(2j*np.pi*r.random(Z.shape)),SR,nperseg=1024); return ft(y,1100,'high')
def dusk(n,t,g=1.): # 影の声: 低く、二重、ささやき、逆回しの残響
    x=comp(ft(rd(n),60,'high')); a=rat(x,.835); b=rat(x,.822); c=rat(x,.848); a=a+ft(a,1800,'high')*.9; L=len(b)+2000; o=np.zeros((L,2)); o[:len(a)]+=st(a); o[700:700+len(b),0]+=b*.30; o[480:480+len(c),1]+=c*.30; w=whisper(a); o[:min(L,len(w))]+=st(w[:L])*.42; u=tm(len(a)/SR+.01)[:len(a)]; lo=ft(np.abs(ft(a,420)),130)*np.sin(2*np.pi*47*u); o[:len(a)]+=st(lo)*1.5; o=o/np.abs(o).max(); o=np.tanh(o*1.7); o=o/np.abs(o).max(); o=o*.172/np.sqrt((o[np.abs(o)>.03]**2).mean())
    ad(vo,o,t,g); ad(vo,rv(o),t,g*.20); p=rv(o[::-1][-int(.8*SR):])[::-1]; q=p[-int(1.*SR):] if len(p)>SR else p; pre=rv(o[:int(.5*SR)][::-1])[::-1]; pre=pre[-int(1.3*SR):]; pre=pre*np.linspace(0,1,len(pre))[:,None]**2; ad(vs,pre,t+.02-len(pre)/SR+.10,g*.55)
evan('e1a',1.0); evan('e1b',2.85); evan('e2',P2+.35); evan('e3',N6+.75); evan('e4',N9+1.35); evan('e5',R1+1.35,.85,.30); evan('e6',EB+.22,.90,.30)
dusk('d0',R1+3.95,.95); dusk('d1',R2+.35); dusk('d2',R2+2.15); dusk('d3',R2+4.65); dusk('d4',R3+.20,.85); dusk('d5',R3+1.25,.95); dusk('c0',CH+.35); dusk('c1',CH+2.05); dusk('c2',CH+3.55); dusk('c3',CH+5.12); dusk('c4',CH+7.25,1.05)
e=np.abs(vo).max(1); e=np.sqrt(ft(e**2,4.,'low',1).clip(0)); dk=1/(1+(e/.08)**1.2*1.25); dk=dk[:,None]
g=np.ones(N); i=int((CH+9.15)*SR); g[i:i+int(.03*SR)]=np.linspace(1,0,int(.03*SR)); g[i+int(.03*SR):]=0; j=int((N9+.85)*SR); g[j:j+600]*=np.linspace(1,.12,600); g[j+600:int(R1*SR)]*=np.linspace(.12,1,int(R1*SR)-j-600); g=g[:,None] # ノックと電球の瞬間は音楽を止める
tb=np.arange(N)/SR; bed=np.stack([ft(saw(73.4,DUR,(-9,0,8),5+c)*.5+saw(110.,DUR,(-7,6),7+c)*.38+saw(174.6,DUR,(-6,7),9+c)*.26,430)*(.78+.22*np.sin(2*np.pi*(.07+.02*c)*tb+c)) for c in (0,1)],1); hi=ft(noise(DUR,1500,3400),3000)*(.6+.4*np.sin(2*np.pi*.11*tb))[:,None]; bed=bed/np.sqrt((bed**2).mean())*10**(-26/20)+hi/np.sqrt((hi**2).mean())*10**(-47/20) # 全体に流れる薄い低音(曲に穴を作らない)
bed*=np.interp(tb,[0,1.,EA-.1,EA+.05,P4,TI-.05,TI,N6,N8+3,N9+.84,N9+.9,R1-.6,R1,CH+9.12,CH+9.15],[0,.8,.9,1.35,1.2,1.,.6,1.25,.8,.8,.85,1.15,1.1,.8,0])[:,None]
mus=ft(mus,28,'high')*g+bed; mix=mus*.62*dk+fx*(.42+.58*dk)*1.0+vs*.8+vo*1.12; mix[int((CH+10.6)*SR):]*=np.linspace(1,0,N-int((CH+10.6)*SR))[:,None]**1.5
print('finite',[bool(np.isfinite(q).all()) for q in (mus,fx,vo,vs,dk,g)]); mix=mix/np.percentile(np.abs(mix),99.9)*.80; mix=np.tanh(mix*1.05)*.97; mix=mix[:int((END+.5)*SR)]; sf.write(sys.argv[1],mix.astype(np.float32),SR,subtype='FLOAT')
for n,b in (('mus',mus),('fx',fx),('vo',vo)): print(n,'peak %.2f rms %.3f'%(np.abs(b).max(),np.sqrt((b**2).mean())))
r=[np.sqrt((mix[int(t*SR):int((t+1)*SR)]**2).mean()) for t in range(int(END))]; print('1秒ごとのdB',' '.join('%d'%(20*np.log10(max(x,1e-6))) for x in r))

# VOCHK: 声が音楽と効果音に埋もれていないか(300-4000Hzの大きさの差)
bp=lambda x: ft(x.mean(1),(300,4000),'band'); a=bp(vo*1.12+vs*.8); b=bp(mus*.62*dk+fx*(.55+.45*dk)*.95)
for n,t,d in (('e1a',1.,1.33),('e1b',2.85,1.08),('e2',P2+.35,1.49),('e3',N6+.75,1.87),('e4',N9+1.35,2.34),('e5',R1+1.35,.97),('d0',R1+3.95,1.59),('e6',EB+.22,1.05),('d1',R2+.35,1.34),('d2',R2+2.15,2.14),('d3',R2+4.65,1.83),('d4',R3+.2,.9),('d5',R3+1.25,2.26),('c0',CH+.35,1.49),('c1',CH+2.05,1.34),('c2',CH+3.55,1.56),('c3',CH+5.12,1.74),('c4',CH+7.25,.96)):
    i,j=int(t*SR),int((t+d)*SR); r=lambda x: 20*np.log10(np.sqrt((x[i:j]**2).mean())+1e-9); print(n,'声-ほか %.1f dB'%(r(a)-r(b)),'声 %.1f'%r(a),end=' | ')
print()
np.savez_compressed(W+'stems.npz',mus=(mus*.62*dk).astype(np.float32)[::4],fx=(fx*(.55+.45*dk)*.95).astype(np.float32)[::4],vo=(vo*1.12+vs*.8).astype(np.float32)[::4])
