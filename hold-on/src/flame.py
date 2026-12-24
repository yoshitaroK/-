"""たき火の炎。火の素(薪から出る熱いガス)が、のぼるほど速くなりながら運ばれて、のびて、ちぎれる様子を式でえがく。
python3 flame.py [見本の時刻...] → $H/fx/flame.npy (コマ, 高さ, 横, 3) 1ます 7/3 mm、下が先頭の行"""
import numpy as np,sys,os,time,cv2; from numba import njit,prange
H_=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h'); T0,T1=93.,105.3; NZ,NX=552,336; C=.007/3; NY=60; DY=.0112
R_=np.random.default_rng(8).random((64,64,64)).astype(np.float32)*2-1
@njit(fastmath=True,inline='always')
def n3(R,x,y,z): # なめらかな乱れ(-1〜1)
    a=np.floor(x); b=np.floor(y); c=np.floor(z); u=x-a; v=y-b; w=z-c; u=u*u*(3-2*u); v=v*v*(3-2*v); w=w*w*(3-2*w); i=int(a)&63; j=int(b)&63; k=int(c)&63; i1=(i+1)&63; j1=(j+1)&63; k1=(k+1)&63
    return ((R[k,j,i]*(1-u)+R[k,j,i1]*u)*(1-v)+(R[k,j1,i]*(1-u)+R[k,j1,i1]*u)*v)*(1-w)+((R[k1,j,i]*(1-u)+R[k1,j,i1]*u)*(1-v)+(R[k1,j1,i]*(1-u)+R[k1,j1,i1]*u)*v)*w
def fuel(t): t=np.asarray(t,float); k=np.interp(t,[92,98.,99.4,100.4,101.6,102.8,103.8],[1,1,.62,.50,.22,.07,0.]); return k*(1+.5*np.exp(-((t-99.55)/.22)**2)) # 99秒まで燃え、薪がくずれて、消えていく
W0,A0=.55,2.6 # 出るときの速さ m/s と、のぼる加速 m/s²
TAU=lambda z: (np.sqrt(W0*W0+2*A0*np.maximum(z,0))-W0)/A0
SRC=np.array([ # 場所 x,y、根元の太さ、高さ、ゆらぎの速さ、番号
 (0.,0.,.105,.98,1.,0.),(-.085,.03,.085,.70,1.2,1.),(.08,-.03,.09,.78,1.1,2.),(-.15,-.05,.065,.44,1.4,3.),(.155,.04,.065,.46,1.35,4.),(.03,.09,.08,.62,1.15,5.),(-.04,-.09,.08,.56,1.25,6.),(.215,-.02,.045,.26,1.7,7.),(-.215,.03,.045,.28,1.6,8.)],np.float32)
@njit(fastmath=True,parallel=True,cache=True)
def frame(R,S,t,tau,fu,seed,NZ,NX,NY,C,DY):
    o=np.zeros((NZ,NX,3),np.float32); ns=len(S)
    for iz in prange(NZ):
        z=(iz+.5)*C; s=t-tau[iz]; f=fu[iz]; g=min(1.,z/.30); cx=np.empty(ns); cy=np.empty(ns); rr=np.empty(ns); q=np.empty(ns)
        for k in range(ns):
            x0,y0,r0,h0,w0,id_=S[k]; a=17.3*id_; p=s*w0
            pull=1-.55*min(1.,z/.55) # まわりの炎は、まん中へ引きよせられる
            sw=.055*g*(1+1.1*z); cx[k]=x0*pull+sw*(n3(R,p*2.1,a,.5)+.6*n3(R,p*4.7,a+9.,.5))+.05*z*n3(R,s*.6,3.3,.5); cy[k]=y0*pull+sw*(n3(R,p*2.1,a+21.,.5)+.6*n3(R,p*4.7,a+33.,.5))
            hh=h0*(.30+.70*f)*(.84+.60*n3(R,p*3.6,a+41.,.5)+.38*n3(R,p*8.3,a+47.,.5)); q[k]=z/max(hh,.02); e=max(0.,1-q[k]); rr[k]=r0*(.55+.45*min(f,1.2))*np.sqrt(min(1.,z/.09+.25))*e**.62*(1+.35*np.sin(3.1416*min(1.,q[k]*1.5))) if f>.004 else 0.
        for iy in range(NY):
            for ix in range(NX):
                x=(ix+.5-NX/2)*C; y=(iy+.5+.9*(R[iz&63,ix&63,(iy+seed)&63]*.5)-NY/2)*DY
                # ひだと細い舌: のぼりながら育つ、たてにのびた乱れ
                w1=.060*g; w2=.026*min(1.,z/.10); X=x+w1*n3(R,x*7.,y*7.+11.,s*4.6)+w2*n3(R,x*19.,y*19.+5.,s*10.5+3.); Y=y+w1*n3(R,x*7.+31.,y*7.,s*4.6)+w2*n3(R,x*19.+7.,y*19.,s*10.5+13.)
                F=0.; Q=0.; WQ=1e-6; ZB=0.
                for k in range(ns):
                    if rr[k]<=.002: continue
                    dx=X-cx[k]; dy=Y-cy[k]; d=(dx*dx+dy*dy)/(rr[k]*rr[k])
                    if d<1.: m=1-d; F=F+m*(1-min(F,1.)); Q+=m*q[k]; WQ+=m; ZB+=m*max(0.,z-.022*((S[k,5]*3.)%5.))
                if F>.002:
                    Q=Q/WQ; st=.62+.75*n3(R,X*26.,Y*26.,s*6.); st=max(.06,st); a=min(1.,F/.20); a=a*a*(3-2*a); sh=np.exp(-((F-.24)/.13)**2); base=min(1.,ZB/WQ/.12); base=base*base*(3-2*base); I=a*(.26+1.15*sh)*st*(1.08-.72*Q)*base; hot=min(1.,max(0.,(1.05-Q)*(.42+.75*F))); o[iz,ix,0]+=I*DY*(1.+0.*hot); o[iz,ix,1]+=I*DY*(.185+.335*hot); o[iz,ix,2]+=I*DY*(.010+.130*hot*hot)+.003*DY*a*(1-base)*min(1.,z/.03)
    return o
def one(t,sub=4,sh=.5): # 半コマぶんのぶれ
    z=(np.arange(NZ)+.5)*C; tau=TAU(z).astype(np.float32); o=0
    for j in range(sub): tt=t+(j/sub-.5+.5/sub)*sh/24; o=o+frame(R_,SRC,tt,tau,fuel(tt-tau*.6).astype(np.float32),j*13,NZ,NX,NY,C,DY)
    return cv2.GaussianBlur(o/sub*9.,(0,0),.8)
if __name__=='__main__':
    ts=[float(x) for x in sys.argv[1:]]; n=int((T1-T0)*24); t0=time.time()
    if ts: np.save(H_+'/fx/ftest.npy',np.stack([one(t) for t in ts]).astype(np.float16)); print('%.1f秒/コマ'%((time.time()-t0)/len(ts)))
    else:
        O=np.zeros((n,NZ,NX,3),np.float16)
        for i in range(n):
            O[i]=one(T0+i/24)
            if i%48==0: print(i,'%.0f秒'%(time.time()-t0),float(O[i].max()),flush=True)
        np.save(H_+'/fx/flame.npy',O); print(O.shape,'%.0f秒'%(time.time()-t0))
