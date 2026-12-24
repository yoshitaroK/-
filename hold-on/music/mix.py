"""混ぜて仕上げる → music.wav(48kHz 24bit)。古い録音の加工、響き、音量の設計、検査つき"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../../jingai/music',H+'/..']
import time; from engine import *; import engine as E; from engine import _comp,_limit; from concurrent.futures import ThreadPoolExecutor; from scipy.ndimage import map_coordinates
from timeline import NBAR
t0=time.time(); BAR=3.; Z=np.load(E.BD+'stems.npz'); st={k:Z[k] for k in Z.files}; F=np.load(E.BD+'sfx.npz'); st.update({k:F[k] for k in F.files}); n=max(len(v) for v in st.values())
# 古い録音: 時代ごとに帯域がせまくなり、左右の広がりが消え、最後は回転が落ちて止まる
o=np.zeros((n,2),np.float32); o[:len(st['old'])]=st['old']; tt=np.arange(n)/SR; sp=np.interp(tt,[0,53.6,56.4,56.5,n/SR],[1,1,.25,0,0]); pos=np.cumsum(sp)/SR; pos+=np.interp(tt,[42,45,56],[0,.0006,.0022])*np.sin(2*np.pi*1.3*tt)+np.interp(tt,[42,45,56],[0,.0002,.0005])*np.sin(2*np.pi*6.1*tt); a,b=int(38*SR),int(58*SR); w=o.copy(); 
for c in range(2): w[a:b,c]=map_coordinates(o[:,c],[pos[a:b]*SR],order=1,mode='constant')
EB=[(39,42,40,16000,1.),(42,45,70,9000,.6),(45,46.5,130,6000,0),(46.5,48,190,4600,0),(48,48.75,240,4100,0),(48.75,49.5,290,3700,0),(49.5,50.25,330,3300,0),(50.25,58,380,2900,0)]; y=np.zeros_like(o)
for a_,b_,lo,hi,wd in EB:
    s=slice(max(0,int((a_-3)*SR)),int((b_+3.5)*SR)); x=w[s]; m=x.mean(1,keepdims=True); x=m+(x-m)*wd; x=eq(eq(x,'highpass',lo,2 if lo<100 else 3),'lowpass',hi,2 if hi>8000 else 3); x=x*(1. if wd else 1.35); u=tt[s]; g=(smooth(a_-.03,a_+.03,u) if a_>39 else 1)*(1-smooth(b_-.03,b_+.03,u) if b_<58 else 1); y[s]+=(x*np.reshape(g*np.ones(len(u)),(-1,1))).astype(np.float32)
st['old']=y
#        音量 低域切 高域棚 直接 ホール 大空間
CH=dict(str=(.62,34,-1.5,.85,.42,.06),brass=(.44,45,-1.,.8,.45,.05),piano=(.80,28,-2.5,.95,.28,.06),harp=(.70,60,0.,.85,.45,.10),bell=(1.,300,-2.,.75,.5,.25),choir=(.42,90,-1.,.75,.55,.14),voice=(1.1,110,-2.,.55,.55,.55),drum=(.30,24,0.,.9,.45,.08),perc=(.85,30,0.,.9,.4,.04),metal=(.42,28,0.,.9,.35,.06),solo=(.95,120,-2.,.85,.42,.10),wood=(1.5,120,0.,.7,.45,.40),sub=(.34,20,0.,1.,0.,0.),old=(.95,30,0.,1.,.12,0.),amb=(1.,30,0.,1.,.06,0.),fx=(1.,25,0.,1.,.08,0.))
hall=make_ir(); cosm=make_ir((6.5,7.5,7.,5.,2.8,1.4),.05,9.,11,.1)
def proc(kv):
    k,v=kv; g,lo,hs,d,h,c=CH[k]; x=np.zeros((n,2),np.float32); x[:len(v)]=v; x=eq(x,'highpass',lo)*g; x=shelf(x,5500,hs) if hs else x; return k,x*d,x*h,x*c
with ThreadPoolExecutor(4) as ex: P=list(ex.map(proc,st.items()))
FXS=('amb','fx'); dry=sum(p[1] for p in P if p[0] not in FXS); hs=eq(sum(p[2] for p in P if p[0] not in FXS),'highpass',110); cs=eq(eq(sum(p[3] for p in P if p[0] not in FXS),'highpass',90),'lowpass',6500)
with ThreadPoolExecutor(2) as ex: a,b=ex.map(lambda q:conv(*q),((hs,hall),(cs,cosm)))
mu=eq(dry+a*.95+b*.8,'highpass',24); fxs=sum(p[1]+p[2]*0 for p in P if p[0] in FXS)
# 小節ごとの音楽の目標音量(dB, RMS)。効果音は別
TG=[-40,-36,-32,-31,-30,-28,-28,-25,-26,-28,-28,-28,-29, -24,-24,-25,-26,-27,-30, -27,-27,-29, -27,-26,-26,-26,-28, -28,-28,-28,-29, -26,-26,-28,-31, -26,-25,-25,-27, -34,-34, -29,-27,-25,-24,-23,-22,-21,-20,-20,-22, -20,-18.5,-17.5,-23,-28,-34,-40,-22,-18.5, -15,-15,-14.5,-14,-13.5,-13,-12.5,-13,-11.5,-11.5,-11,-11,-10.5,-14, -26,-28,-28,-27,-22,-23,-26,-25,-28,-34]
assert len(TG)==NBAR; cur=np.array([20*np.log10(np.sqrt(np.mean(mu[int(i*BAR*SR):int((i+1)*BAR*SR)]**2))+1e-6) for i in range(NBAR)]); dl=np.clip(np.array(TG)-cur,-10,13); gg=np.interp(tt,(np.arange(NBAR)+.5)*BAR,dl); k=int(.9*SR); kr=np.hanning(k); kr/=kr.sum(); gg=fftconvolve(np.pad(gg,k,'edge'),kr,'same')[k:-k]; mu=mu*(10**(gg/20))[:,None].astype(np.float32)
mx=mu+fxs; x=np.ascontiguousarray(mx.astype(np.float32)); cr=_comp(x,-20.,1.8,.0006,.00004,6.); x=shelf(x,9000,1.); pre,_=lufs(x); x*=10**((-15.5-pre)/20); x=np.ascontiguousarray(x.astype(np.float32)); _limit(x,.89,240.,.00025); L,m=lufs(x); end=NBAR*BAR+1.5; x*=(smooth(0,.05,tt)*(1-smooth(end-2.,end,tt)))[:,None].astype(np.float32); x=x[:int(end*SR)]; sf.write(E.BD+'music.wav',x,SR,subtype='PCM_24')
h=int(.1*SR); e=20*np.log10(np.sqrt(np.mean(x[:len(x)//h*h].reshape(-1,h,2)**2,axis=(1,2)))+1e-7); print(f'LUFS {L:.1f} 圧縮最大 {cr:.1f}dB ピーク {20*np.log10(np.abs(x).max()):.1f}dB 長さ {len(x)/SR:.1f}s'); print('フェーダー',' '.join(f'{v:.0f}' for v in dl)); print('小節の音量',' '.join(f'{np.mean(m[int(i*BAR*10):int((i+1)*BAR*10)]):.0f}' for i in range(NBAR)))
print('静かすぎる所',[(round(i*.1,1),round(float(v))) for i,v in enumerate(e) if v<-58 and 1<i*.1<end-2.5][:10],'急に落ちる所',[(round(i*.1,1),round(float(e[i]-e[i-4]))) for i in range(12,len(e)-30) if e[i]-e[i-4]<-12][:12],'%.0f秒'%(time.time()-t0))
