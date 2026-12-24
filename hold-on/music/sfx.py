"""効果音と環境音。すべて計算で作る → sfx.npz(amb: 環境, fx: 近い音)"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../../jingai/music',H+'/..']
import time,numpy as np; from numba import njit,prange
from engine import SR,make_ir,conv,eq,smooth; import engine as E; from timeline import t as T,NBAR
t00=time.time(); SEC=NBAR*3.+4; N=int(SEC*SR); amb=np.zeros((N,2),np.float32); fx=np.zeros((N,2),np.float32)
hall=make_ir((2.6,2.4,2.2,1.8,1.3,.9),.015,3.2,21,.3); far=make_ir((5.,5.,4.6,3.6,2.2,1.),.03,6.,22,.0); cave=make_ir((3.6,3.4,3.,2.4,1.6,.9),.02,4.2,23,.5)
def noise(n,seed,tilt=-3.): # tilt: 1オクターブあたりの傾き(dB)
    r=np.random.default_rng(seed); m=int(2**np.ceil(np.log2(n))); f=np.fft.rfftfreq(m,1/SR); f[0]=f[1]; o=[]
    for c in range(2): z=r.normal(size=len(f))+1j*r.normal(size=len(f)); z*=(f/1000)**(tilt/6.02); z[f<18]=0; x=np.fft.irfft(z,m)[:n]; o.append(x/x.std())
    return np.stack(o,1).astype(np.float32)
def slow(n,seed,rate,lo=0.,hi=1.): r=np.random.default_rng(seed); k=int(n/SR*rate)+6; v=r.random(k); x=np.arange(n)/SR*rate+1; i=x.astype(int); u=x-i; u=u*u*(3-2*u); return (lo+(hi-lo)*(v[i]*(1-u)+v[i+1]*u)).astype(np.float32)
def band(x,a,b): return eq(eq(x,'highpass',a),'lowpass',b)
def env(n,p): return np.interp(np.arange(n)/SR,[q[0] for q in p],[q[1] for q in p]).astype(np.float32)
def put(bus,t,y,level,ir=None,wet=.3): # level: いちばん大きい0.4秒の音量(dBFS)
    y=np.asarray(y,np.float32); y=y if y.ndim==2 else np.stack([y,y],1)
    if ir is not None: k=len(ir); z=np.concatenate([y,np.zeros((k,2),np.float32)]); w=conv(z,ir); y=z*(1-wet*.5)+w*wet*(np.sqrt((y**2).mean())/max(1e-9,np.sqrt((w[:len(y)]**2).mean())))
    w=int(.4*SR); m=(y**2).mean(1); c=np.concatenate([[0],np.cumsum(m,dtype=np.float64)]); r=np.sqrt(max(1e-14,((c[w:]-c[:-w])/w).max() if len(m)>w else m.sum()/w)); g=10**(level/20)/r; a=int(t*SR); i0=max(0,-a); n=min(len(y)-i0,N-max(0,a)); bus[max(0,a):max(0,a)+n]+=y[i0:i0+n]*g
@njit(fastmath=True)
def _gr(out,t0,f,a,d,pn,at,ch):
    for k in range(len(t0)):
        i0=int(t0[k]*48000.); n=int(d[k]*6.*48000.); p=(pn[k]+1)*.7853981; Lg=np.cos(p); Rg=np.sin(p); ph=0.
        for i in range(n):
            j=i0+i
            if j<0 or j>=out.shape[0]: continue
            u=i/48000.; ph+=6.2831853*f[k]*(1+ch[k]*np.exp(-u/d[k]))/48000.; v=np.sin(ph)*a[k]*np.exp(-u/d[k])*min(1.,u/at[k]); out[j,0]+=v*Lg; out[j,1]+=v*Rg
def grains(n,t,f,a,d,pn,at=.0006,ch=0.): out=np.zeros((n,2),np.float32); k=len(t); _gr(out,np.asarray(t,float),np.broadcast_to(np.asarray(f,float),k).copy(),np.broadcast_to(np.asarray(a,float),k).copy(),np.broadcast_to(np.asarray(d,float),k).copy(),np.broadcast_to(np.asarray(pn,float),k).copy(),np.full(k,at),np.broadcast_to(np.asarray(ch,float),k).copy()); return out
def fade(y,a,b): n=len(y); u=np.arange(n)/SR; return y*(smooth(0,a,u)*(1-smooth(n/SR-b,n/SR,u)))[:,None]
def wind(t0,t1,gust,seed,base=190.,lv=-34,air=.10,f=(2.,2.)):
    n=int((t1-t0)*SR); x=noise(n,seed,-3.); g=.35+.65*(.6*slow(n,seed+1,.33)+.4*slow(n,seed+2,1.1)); ge=env(n,[(a-t0,b) for a,b in gust]); y=band(x,base*.4,base*2.2)*(g*ge)[:,None]+band(x[:,::-1],base*2.5,base*5)*(.35*g*g*ge)[:,None]+eq(x,'highpass',3200)*(air*g*ge)[:,None]; put(amb,t0,fade(y,*f),lv)
def beat(t,v=1.,fast=False,lv=-24,mu=False): # 心音
    n=int(.55*SR); u=np.arange(n)/SR; y=np.zeros(n)
    for dt,f,a,d in (((0,52,1,.055),(.30,64,.62,.040)) if not fast else ((0,78,1,.034),(.17,95,.55,.026))): w=np.maximum(0,u-dt); on=u>=dt; y+=on*a*np.exp(-w/d)*np.sin(2*np.pi*(f*w-f*.22*d*(np.exp(-w/d)-1)))*np.minimum(1,w/.006); y+=on*a*.35*np.exp(-w/(d*.6))*np.sin(2*np.pi*f*2.6*w)*np.minimum(1,w/.004)
    y=np.stack([y,y],1); put(fx,t,eq(y,'lowpass',160 if mu else 420),lv+20*np.log10(max(v,.01)))
def breath(t,lv=-46,s=1.,seed=0): # 赤ちゃんの息
    n=int(1.35*s*SR); x=noise(n,900+seed,0.); u=np.arange(n)/SR/s; a=band(x,1100,4200)*(np.sin(np.pi*np.clip(u/.5,0,1))**2*.8)[:,None]; b=band(x,600,2600)*(np.sin(np.pi*np.clip((u-.62)/.7,0,1))**1.5)[:,None]; put(fx,t,a+b,lv,hall,.12)
def rustle(t,d,lv,seed,lo=500,hi=6500): n=int(d*SR); x=noise(n,seed,-1.); e=slow(n,seed+1,14)**2*np.sin(np.pi*np.arange(n)/n); put(fx,t,band(x,lo,hi)*e[:,None],lv,hall,.10)
def thud(t,f=70,d=.12,lv=-30,ir=None,wet=.3): n=int(d*7*SR); u=np.arange(n)/SR; y=np.sin(2*np.pi*(f*u-f*.5*d*(np.exp(-u/d)-1)*.6))*np.exp(-u/d)*np.minimum(1,u/.004); put(fx,t,np.stack([y,y],1),lv,ir,wet)
r=np.random.default_rng(5)
# ---- I. 胎内 → 誕生 ----
n=int(8*SR); u=np.arange(n)/SR; w=eq(noise(n,1,-6.),'lowpass',260)*(.45+.55*np.exp(-((u%1.)/.22)**2)+.3*np.exp(-(((u-.3)%1.)/.15)**2))[:,None]*(smooth(0,2.2,u)*(1-smooth(5.2,7.2,u)))[:,None]; put(amb,0,w,-27)
for k in range(0,39): beat(k+.0,[.7,1][k<7] if k<20 else .55,lv=-23 if k<7 else -31,mu=k<7)
room=fade(band(noise(int(37*SR),2,-4.),60,2400),3.,2.); put(amb,6.,room,-52)
for i,k in enumerate(np.arange(6.4,38.5,1.62)): breath(k+r.uniform(-.1,.1),-45 if i else -38,1. if i else 1.5,i)
rustle(17.6,1.5,-44,31); rustle(20.6,1.6,-40,32,300,4200); thud(22.2,60,.18,-33)
# ---- II. 録音の時代: ヒスとパチパチ ----
t0,t1=42.,57.5; n=int((t1-t0)*SR); u=np.arange(n)/SR+t0; h=band(noise(n,40,0.),900,7000)*np.interp(u,[42,42.5,45,48,52,56.4,56.9],[0,.35,.6,.9,1,1,0])[:,None]; put(amb,t0,h,-41)
k=5200; tt=r.random(k)**.62*(t1-t0-1.1)+2.4; a=r.pareto(2.1,k)*.10*np.interp(tt+t0,[44,46,50,56],[.1,.6,1,1.2]); a=np.minimum(a,1.6); c=grains(n,tt,r.uniform(1200,5200,k),a,r.uniform(.0003,.0012,k),0.,.00008); th=np.arange(4,t1-t0-1.4,1/1.3); c+=grains(n,th,95,.5,.02,0.,.003); put(amb,t0,c,-37); thud(56.55,210,.02,-34); rustle(56.5,.35,-42,41,1200,7000)
wind(56.0,67.5,[(56,0),(57.6,1),(60,.7),(67.5,.6)],50,210,-36); 
nb=9; put(fx,58.,grains(int(8*SR),np.sort(r.random(nb)*6+.6),r.uniform(180,340,nb),r.uniform(.5,1,nb),.018,r.uniform(-.4,.4,nb),.006,.6),-44,hall,.15)
for i in range(7): x=np.arange(int(.32*SR))/SR; put(fx,58.9+i*.82+r.uniform(-.1,.1),band(noise(len(x),60+i,-1.),500,3800)*(np.exp((x-.32)/.07)*(1-smooth(.30,.32,x)))[:,None],-41,hall,.15) # くさび形の跡が消える(逆再生の筆記音)
# ---- 泥の上 ----
wind(65.,85.,[(65,0),(68,1),(72,.75),(76,1),(81,.8),(85,0)],70,150,-31,.07)
for i,k in enumerate(np.arange(66.3,75.,.75)): x=np.arange(int(.42*SR))/SR; s=band(noise(len(x),80+i,-2.),240,2600)*(np.exp(-x/.07)*np.minimum(1,x/.012)+.5*np.exp(-((x-.22)/.05)**2))[:,None]; put(fx,k,s,-37 if i%2 else -39,far,.18); thud(k,68,.05,-39)
for k,l in ((69.,-33),(79.5,-34)): n=int(7*SR); x=np.arange(n)/SR; put(amb,k,eq(noise(n,99+int(k),-6.),'lowpass',150)*(smooth(0,.4,x)*np.exp(-x/2.1)*(.5+.5*slow(n,98,6.)))[:,None],l) # 遠い雷
k=46; tt=np.sort(r.random(k)*6.4); put(fx,75.2,grains(int(8*SR),tt,r.uniform(650,1700,k),r.uniform(.2,1,k),r.uniform(.012,.04,k),r.uniform(-.8,.8,k),.002,.7),-39,hall,.25)
# ---- 洞窟の雨 ----
n=int(15*SR); x=noise(n,110,-1.); put(amb,81.5,fade(band(x,700,7500)*(.7+.3*slow(n,111,.6))[:,None]+eq(noise(n,112,-4.),'lowpass',500)*.5,2.4,3.),-36)
k=60; put(amb,82,grains(int(14*SR),np.sort(r.random(k)*12.5),r.uniform(500,1500,k),r.random(k)**2+.1,r.uniform(.012,.03,k),r.uniform(-.9,.9,k),.002,.8),-41,cave,.6)
# ---- 火 → 消える ----
def fire(t0,t1,e,lv,seed):
    n=int((t1-t0)*SR); u=np.arange(n)/SR+t0; g=np.interp(u,[p[0] for p in e],[p[1] for p in e]); y=band(noise(n,seed,-4.),50,420)*(g*(.55+.45*slow(n,seed+1,7.)))[:,None]*.7+band(noise(n,seed+2,-1.),900,6000)*(g*slow(n,seed+3,11.)**2*.3)[:,None]; q=int(34*(t1-t0)); tt=r.random(q)*(t1-t0); a=r.pareto(1.7,q)*.35*np.interp(tt+t0,[p[0] for p in e],[p[1]**.6 for p in e]); y+=grains(n,tt,r.uniform(500,3800,q),np.minimum(a,6),r.uniform(.0006,.005,q),r.uniform(-.5,.5,q),.0002); put(amb,t0,y.astype(np.float32),lv,hall,.1)
fire(82.,96.,[(82,0),(84,.5),(92,.5),(96,0)],-42,120); fire(94.,107.,[(94,0),(95.5,1),(99,1),(103,.35),(106,.05),(107,0)],-29,130)
m=int(2.6*SR); x=np.arange(m)/SR; y=np.zeros((m,2),np.float32) # 薪がくずれて、火の粉が舞い上がる(99.5秒)
for i,(dt,a_,fr,dc) in enumerate(((0.,1.,150,.05),(.09,.6,240,.035),(.22,.8,110,.07),(.41,.35,300,.03))): w=np.maximum(0,x-dt); on=x>=dt; y+=((np.sin(2*np.pi*fr*w)*np.exp(-w/dc)+.6*np.sin(2*np.pi*fr*2.7*w)*np.exp(-w/dc*1.8))*on*a_)[:,None]; y+=band(noise(m,510+i,-2.),400,5200)*(on*np.exp(-w/(dc*.9))*a_*.5)[:,None]
y+=band(noise(m,530,-.5),1800,9000)*(smooth(.1,.5,x)*np.exp(-np.maximum(0,x-.5)/.55)*.12)[:,None]; put(fx,99.5,y,-28,far,.2)
n=int(18*SR); u=np.arange(n)/SR; cr=np.zeros((n,2),np.float32)
for i in range(9): f=r.uniform(2900,4700); p=r.uniform(-.9,.9); rt=r.uniform(13,24); ch=r.uniform(.7,1.5); g=(np.maximum(0,np.sin(2*np.pi*rt*u))**2)*(np.sin(2*np.pi*u/ch+i)>r.uniform(-.2,.5)); y=np.sin(2*np.pi*f*u+i)*eq(np.stack([g,g],1).astype(np.float32),'lowpass',60)[:,0]*r.uniform(.3,1); cr[:,0]+=y*(1-p)*.5; cr[:,1]+=y*(1+p)*.5
put(amb,93.,fade(cr,5.,5.),-45,far,.35)
# ---- 灰 ----
n=int(17*SR); u=np.arange(n)/SR; put(amb,105.,fade(eq(noise(n,140,-7.),'lowpass',90)*(.5+.5*slow(n,141,.7))[:,None],2.5,4.),-25); put(amb,105.5,fade(eq(noise(n,142,1.),'highpass',4200)*(.6+.4*slow(n,143,.4))[:,None],3.,4.),-49)
for k,l in ((108.,-24),(114.6,-26)): m=int(8*SR); x=np.arange(m)/SR; put(amb,k,eq(noise(m,150+int(k),-7.),'lowpass',110)*(smooth(0,.12,x)*np.exp(-x/1.9))[:,None],l,far,.3)
for i,k in enumerate(np.arange(106.4,119.,1.)): x=np.arange(int(.4*SR))/SR; s=band(noise(len(x),160+i,-2.),150,1500)*(np.exp(-x/.08)*np.minimum(1,x/.02))[:,None]; put(fx,k,s,-36,far,.15); thud(k,58,.06,-37)
for i,k in enumerate(np.arange(106.65,119.,.6667)): x=np.arange(int(.3*SR))/SR; s=band(noise(len(x),190+i,-2.),260,2400)*(np.exp(-x/.05)*np.minimum(1,x/.015))[:,None]; put(fx,k,s,-42,far,.15)
# ---- 闇 → 森の夜明け ----
for k in np.arange(118.5,125.,.5): beat(k,1.,True,-31)
wind(121.,157.,[(121,0),(126,.6),(135,.7),(144,.35),(157,0)],210,420,-42,.30,(3.,4.))
def birds(t0,t1,cnt,seed,lv):
    n=int((t1-t0+1)*SR); y=np.zeros((n,2),np.float32); q=np.random.default_rng(seed)
    for _ in range(cnt):
        s=q.random()*(t1-t0); f=q.uniform(1700,5200); k=q.integers(1,7); sp=q.uniform(.07,.22); p=q.uniform(-.95,.95); up=q.uniform(-.35,.45); a=q.random()**1.6+.08; d=q.uniform(.03,.11)
        for i in range(k): m=int(d*SR); x=np.arange(m)/m; ph=2*np.pi*np.cumsum(f*(1+up*(x-.5)+.05*np.sin(2*np.pi*q.uniform(2,5)*x)))/SR; z=np.sin(ph)*np.sin(np.pi*x)**1.3*a; j=int((s+i*sp)*SR); e=min(m,n-j); 
        # 同じ鳥が続けて鳴く
        for i in range(k):
            j=int((s+i*sp)*SR); e=min(m,n-j)
            if e>0: y[j:j+e,0]+=z[:e]*(1-p)*.6; y[j:j+e,1]+=z[:e]*(1+p)*.6
    return y
y=fade(birds(123.,156.,150,300,0),3.,6.); put(amb,123.,y,-40,far,.55)
n=int(34*SR); u=np.arange(n)/SR; put(amb,122.5,fade(band(noise(n,310,1.),5200,9000)*(.55+.45*np.sin(2*np.pi*23*u)*slow(n,311,.5))[:,None],4.,6.),-52)
rustle(134.4,1.3,-39,320,400,5200); rustle(138.6,1.1,-39,321,400,5200)
for k in np.arange(141.,152.,1.): beat(k,1.,lv=-30)
for k in np.arange(141.25,152.,.5): beat(k,.6,True,-36)
rustle(143.2,2.6,-43,322,600,7500); rustle(147.6,2.2,-45,323,600,7500)
# ---- 草原 → つかめない → 抱く ----
wind(151.,178.,[(151,0),(153,.8),(158,1),(162,.7),(168,.25),(172,.05),(178,0)],330,260,-33,.22)
for i,k in enumerate(np.concatenate([np.arange(162.5,168.,.5),np.arange(168.,174.2,.4286)])): beat(k,1.,True,-31 if k<168 else -28)
for i,k in enumerate((163.5,165.4,167.2,168.9,170.4,171.8,173.0)): breath(k,-41,.8,40+i)
rustle(166.4,.9,-44,340,900,6000); rustle(169.6,1.,-45,341,900,6000); rustle(174.0,2.4,-37,342,250,3800); thud(174.6,52,.3,-29)
for k in np.arange(175.,184.,1.): beat(k,1.,lv=-26)
for k in (174.6,175.2,175.9,176.7,177.6): beat(k+.15,.7,True,-33)
# ---- 手の列 ----
wind(180.,224.,[(180,0),(184,.7),(196,.8),(207,1),(214,.5),(224,0)],350,230,-33,.18,(3.,5.))
for k,f in ((183.,46),(207.,44),(216.,41)): thud(k,f,.55,-24)
# ---- 最後 ----
room=fade(band(noise(int(32*SR),3,-4.),60,2200),4.,3.); put(amb,220.,room,-51)
for i,k in enumerate(np.arange(224.5,244.,1.9)): breath(k+r.uniform(-.1,.1),-43,1.15,60+i)
rustle(229.6,1.8,-42,360,300,4200)
for k in np.arange(224.,243.,1.): beat(k,.8,lv=-32)
for k,v in ((246.,.9),(247.,.8),(248.,.65)): beat(k,v,lv=-28)
np.savez(E.BD+'sfx.npz',amb=amb,fx=fx); print('効果音 %.0f秒'%(time.time()-t00),'peak',round(float(np.abs(amb).max()),2),round(float(np.abs(fx).max()),2))
