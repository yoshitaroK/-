"""手をつないだ列の下ごしらえ: python3 line.py 場面 out.npz 時刻 [前] [次]。+Y が朝日の方向、人びとは朝日を向く"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from chain import *; from noise import noise,fbm
D=lambda k,**u: {**k,**u}
FULL=[NOW[3],NOW[4],NOW[2],D(NOW[0],col=(.13,.11,.10),hair='bun'),NOW[1],NOW[6],NOW[7],NOW[5],D(NOW[9],col=(.20,.05,.04)),D(NOW[4],col=(.16,.10,.22),hair='braid',skin=SKIN[1]),NOW[8],D(NOW[2],h=1.70,col=(.20,.22,.20),hair='curly'),D(NOW[7],h=1.04,col=(.40,.11,.05)),D(NOW[0],col=(.06,.10,.07),hair='long',hc=HC[0],skin=SKIN[5]),D(NOW[3],col=(.24,.05,.10),bend=4),D(NOW[1],h=.96,col=(.24,.30,.36),skin=SKIN[4],hair='curly',hc=HC[4]),D(NOW[9],h=1.72,skin=SKIN[4],hair='curly',hc=HC[4],col=(.22,.17,.11))]
SEG={'old':OLD,'now':FULL,'mix':OLD[:4]+FULL[5:9]+OLD[4:]+FULL[1:4]}
def turn(L,x,M): return [(v*np.array([-1,-1,1]),f,c) for v,f,c in L],-x,[m*np.array([-1,-1,1]) for m in M]
def ground(n,size,h,x0=0,y0=0,p=1.): # 目のこまかさが手前ほど細かい地面
    u=np.linspace(-1,1,n); g=np.sign(u)*np.abs(u)**p*size/2; X,Y=np.meshgrid(g+x0,g+y0); Z=h(X.ravel(),Y.ravel()); q=np.arange(n*n).reshape(n,n); return np.stack([X.ravel(),Y.ravel(),Z],1).astype(np.float32),np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4).astype(np.int32)
def ridge(x,y): P=np.stack([x,y,0*x],1); y=np.asarray(y); return -.010*np.maximum(0,y-.6)**1.7*.9-.0045*np.maximum(0,-y-1.)**1.5+.05*noise(P*.35,3)+.012*noise(P*1.7,4)
CR=[(0,8.5,30.,1.),(95,13.,48.,1.3),(215,20.,70.,1.7),(400,30.,110.,2.4),(700,46.,170.,3.4),(1150,70.,260.,5.),(-70,5.5,32.,1.)] # 稜線: 位置, 高さ, 幅, 曲がりの大きさ
CR5=[(0,6.,13.,.55),(34,7.6,16.,.75),(76,9.8,21.,1.),(130,12.6,29.,1.3),(205,16.4,40.,1.7),(310,22.,56.,2.2),(470,31.,80.,3.),(720,45.,120.,4.),(1100,64.,190.,5.5),(-34,3.8,15.,.6)]
def cy(i,x): yc,h,w,a=CR[i]; P=np.stack([x*.0085/a**.6,np.full(len(x),i*9.7),0*x],1); return yc+a*(17*noise(P,11)+6*noise(P*2.7,12))
def ch(i,x): yc,h,w,a=CR[i]; P=np.stack([x*.0065/a**.6,np.full(len(x),i*5.1),0*x],1); return h*(1+.42*noise(P,13)+.10*noise(P*3.1,17))
def dune(x,y,fine=True): # 稜線のある砂丘。日の側(+Y)はなだらか、手前(-Y)は急
    x=np.asarray(x,float); y=np.asarray(y,float); r=np.zeros(len(x))
    for i,(yc,h,w,a) in enumerate(CR): d=y-cy(i,x); s=np.where(d<0,w*.46,w*1.05); q=np.abs(d)/s; p=np.exp(-q**1.22)*(1-.0*q); r=r+np.maximum(0,ch(i,x)*p-0)*(1 if i==0 else 1); 
    if fine: P=np.stack([x*.79-y*.61,x*.61+y*.79,0*x],1); Q=P+np.stack([noise(P*.05+3,21),noise(P*.05+9,22),0*x],1)*9; r=r+.30*noise(Q*.040,14)+.13*noise(Q*np.array([.79,.61,1])*.11,18)+.016*np.sin((y*1.+x*.35+1.6*noise(P*.22,15)+4*noise(P*.03,16))*2*np.pi/.62)*np.clip(1.6-np.abs(y)/90,0,1)
    return r
def along(i,xs): # 稜線にそった場所
    y=cy(i,xs); return y,dune(xs,y,False)
def main(sc,out,t,tp=None,tn=None):
    global CR
    if sc=='line5': CR=CR5
    o={}
    def seg(name,specs,seed,q,**k): L,M,x=chain(specs,q,seed=seed,**k); L,x,M=turn(L,x,M); V,F,C=merge(L); return V,F,mute(C).astype(np.float32),x,np.array(M)
    def put(name,specs,seed,**k):
        V,F,C,x,M=seg(name,specs,seed,t,**k); o.update({f'{name}_V':V,f'{name}_F':F,f'{name}_C':C[:,:4],f'{name}_T':C[:,4],f'{name}_x':x,f'{name}_M':M,f'{name}_V0':seg(name,specs,seed,0.,**k)[0] if t else V})
        for n,q in (('dp',tp),('dn',tn)): o[f'{name}_{n}']=(seg(name,specs,seed,q,**k)[0]-V).astype(np.float16) if q is not None else np.zeros_like(V,np.float16)
        return x,M
    if sc in ('line1','line2'):
        lv=2 if sc=='line1' else 1; sp=[D(k,lv=lv) for k in ({'line1':OLD,'line2':FULL}[sc])]; put('a',sp,3 if sc=='line1' else 5,wind=(.05,.13),z=lambda a: float(ridge(np.array([-a]),np.array([0.]))[0])); V,F=ground(700,120,ridge,0,8,2.6); o.update(g_V=V,g_F=F)
    if sc=='line3':
        for n,k,sd in (('a',FULL,5),('b',OLD+[OLD[0],OLD[4]],3),('c',SEG['mix'],9)): put(n,k,sd,wind=(.04,.08))
    if sc in ('line4','line5'):
        for n,k,sd in (('a',FULL,5),('b',OLD+[OLD[0],OLD[4]],3),('c',SEG['mix'],9)):
            V,F,C,x,M=seg(n,k,sd,t,wind=(.06,.10)); V=V-np.array([x.min(),0,0]); o.update({f'{n}_T':C[:,4],f'{n}_V0':seg(n,k,sd,0.,wind=(.06,.10))[0].astype(np.float32),f'{n}_V':V.astype(np.float32),f'{n}_F':F,f'{n}_C':C[:,:4],**{f'{n}_{a}':(seg(n,k,sd,q,wind=(.06,.10))[0]-np.array([x.min(),0,0])-V).astype(np.float16) if q is not None else np.zeros_like(V,np.float16) for a,q in (('dp',tp),('dn',tn))}}); o[n+'_L']=x.max()-x.min()+.70
        ins=[]; r=np.random.default_rng(2)
        for i,(x0,x1) in ({'line4':[(0,(-60,430))],'line5':[(0,(-60,90)),(1,(-90,120)),(2,(-130,160)),(3,(-190,220)),(4,(-270,300)),(5,(-390,420)),(6,(-560,590)),(7,(-820,850)),(8,(-1100,1100))]}[sc]): # 稜線ごとに、列を曲がりにそって並べる
            X=np.linspace(x0,x1,6000); Y=cy(i,X); s=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]; ps=[0.]; ns=[]
            while ps[-1]<s[-1]-16: n=int(r.integers(3)) if i or ns else 0; ns.append(n); ps.append(ps[-1]+float(o['abc'[n]+'_L']))
            e=np.interp(ps,s,X); ye=np.interp(e,X,Y); ze=dune(e,ye,False); [ins.append((e[k],ye[k],min(ze[k],ze[k+1])-.10,np.arctan2(ye[k+1]-ye[k],e[k+1]-e[k]),n)) for k,n in enumerate(ns)]
        o['inst']=np.array(ins); print('列',len(ins),'組')
        if sc=='line4': # 稜線にそって、ゆっくり進みながら昇る
            V,F=ground(1500,420,dune,60,20,1.6); V2,F2=ground(900,4600,lambda x,y: dune(x,y)-np.where((np.abs(x-60)<200)&(np.abs(y-20)<200),2.,0),60,20,1.6); o.update(h_V=V2,h_F=F2); T=np.linspace(197.5,204.5,8); u=(T-198)/6; q=[float(v) for v in os.environ.get('C4','-30,6,8,1.5,6.2,3.4,34,1.5,-.4,32,2.2').split(',')]; c0,z0=float(cy(0,np.array([q[0]+3.]))[0]),float(dune(np.array([q[0]+3.]),cy(0,np.array([q[0]+3.])),False)[0]); a=q[0]+q[6]+3.; c1=float(cy(0,np.array([a]))[0]); z1=float(dune(np.array([a]),np.array([c1]),False)[0]); cx=q[0]+q[1]*u; o['cam']=np.c_[T,cx,c0-q[2]-q[3]*u,z0+q[4]+q[5]*u,cx+q[6],c1+q[7]+0*u,z1+q[8]+q[10]*u,np.full(8,q[9])]
        else: V,F=ground(1400,420,dune,10,110,1.5); V2,F2=ground(900,4600,lambda x,y: dune(x,y)-np.where((np.abs(x-10)<200)&(np.abs(y-110)<200),2.,0),10,1500,1.6); o.update(h_V=V2,h_F=F2); T=np.linspace(203.5,213.5,11); u=np.clip((T-204)/9,0,1); e=u*u*(3-2*u); cx=6+0*u; y0=cy(0,np.array([6.]))[0]; z0=dune(np.array([6.]),np.array([y0]),False)[0]; o['cam']=np.c_[T,cx-1.5*e,y0-6.6-8.4*e,z0+1.45+3.7*e,cx+1.5*e,y0+24+0*e,z0+2.2+.5*e,np.full(11,32.)-2*e]
        o.update(g_V=V,g_F=F)
    np.savez(out,**o)
if __name__=='__main__':
    import time; t0=time.time(); q=[float(x) if x!='-' else None for x in sys.argv[3:]]; main(sys.argv[1],sys.argv[2],*q); print(sys.argv[1],q,'%.1f秒'%(time.time()-t0))
