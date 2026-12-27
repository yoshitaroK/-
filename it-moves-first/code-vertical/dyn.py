"""人物と影の動き。python3 dyn.py 場面 幅 spp 出力先 [コマ番号,...]  (1秒12コマ)"""
import sys; from sets import *; from chars import *; import time
FPS=12
def ss(a,b,t): x=np.clip((t-a)/(b-a),0,1); return x*x*(3-2*x)
def kf(t,*K): # (時刻, 値)をなめらかにつなぐ
    if t<=K[0][0]: return np.array(K[0][1],float)
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<=b: return np.array(x,float)+(np.array(y,float)-np.array(x,float))*ss(a,b,t)
    return np.array(K[-1][1],float)
def pose(t,D): return {b:tuple(kf(t,*k)) for b,k in D.items()}
EV={}; X={}
def headof(b,q,P=None,g=1.):
    O,R=b.O['head'],b.R['head']; L=lambda v: O+R@(np.array(v,float)*q); a=np.array([L((.046,-.03,.090)),L((-.046,-.03,.090)),L((0,-.03,.160))]); return a if P is None else (a-P)*g+P
def ev(phones=True): return EV.setdefault(phones,Evan(phones=phones))
CROWD=[dict(x=-3.4,y=1.05,h=1.66,dress='coat',hair='long',col=(.34,.10,.09),nod=16),dict(x=-2.15,y=.80,h=1.80,dress='tunic',hair='short',col=(.10,.13,.19)),dict(x=-1.25,y=1.25,h=1.68,dress='coat',hair='bun',col=(.30,.24,.17),nod=10),dict(x=.96,y=1.30,h=1.76,dress='tunic',hair='short',col=(.13,.19,.15),nod=18),dict(x=2.8,y=1.0,h=1.63,dress='coat',hair='long',col=(.12,.12,.22)),dict(x=3.8,y=1.2,h=1.82,dress='tunic',hair='short',col=(.25,.17,.12))]
def person(c,i):
    k=dict(kind='male',col2=(.05,.05,.07),skin=(.50,.32,.24),hc=(.04,.03,.03),seed=20+i,clasp=False); k.update({a:v for a,v in c.items() if a not in 'xy'}); f=Fig(**k); A=dict(armL=(4,11,0),armR=(4,-11,0),foreL=(-10,0,6),foreR=(-10,0,-6))
    if i%2==0: A.update(armR=(-26,-8,0),foreR=(-98,0,-24)) # 携帯を見る
    v,fc,cc=f.build(c['x'],c['y'],0,turn=180+[8,-10,14,-6,10,-12][i],A=A); return v.astype(np.float32),fc,cc[:,:3].astype(np.float32)
def hat(c): c=c[:,:3].astype(np.float32).copy(); c[np.abs(c-np.array((.20,.14,.075),np.float32)).max(1)<1e-3]=(.060,.045,.055); return c
def stand(x,y,turn,A={},eye=0,**k):
    f=Fig(**dict(MAN,**k)); v,fc,c=f.build(x,y,0,turn=turn,A=dict(dict(armL=(3,10,0),armR=(3,-10,0),foreL=(-10,0,0),foreR=(-10,0,0)),**A))
    if eye: X['eye']=headof(f.b,f.q)
    return v.astype(np.float32),fc,hat(c)
def lerp(a,b,u): return (a[0]*(1-u)+b[0]*u,a[1],a[2])
def mwalk(t,x0,y0,v=1.25,VT=1.5,A={}): # 立った姿から歩き出す(-X へ)。t<=0 は立ったまま
    s=stand(x0,y0,180-55*ss(-.25,.25,t),A)
    if t<=0: return s
    d=v*max(0,t-.12); w=manwalk((.04+d/VT)%1,VT,-90.,x0-d,y0,arm=16.,abd=-9.); w=(w[0],w[1],hat(w[2])); u=ss(0,.42,t); return lerp((s[0]-np.array([d,0,0],np.float32),s[1],s[2]),w,u) if u<1 else w
CRE=dict(arm=(1.45,.75),fore=(1.75,.62),hand=(1.9,.8),thigh=(1.25,.7),shin=(1.5,.6),foot=(1.2,.8),neck=(1.8,.7),head=(1.0,.85),spine=(1.15,.72),chest=(1.05,.85),pelvis=(1,.75))
def creature(x,y,ang,t,sc=1.,reach=1.): # 地面をすべる影。上から見た形だけを使う
    b=bodyn('male',1); w=np.sin(t*9.); A=dict(pelvis=(90,0,0),spine=(-6,7*w,0),chest=(-8,8*w,0),neck=(-20,-8*w,0),head=(-20,-6*w,0),armL=(-150-14*w,-24*reach,0),armR=(-150+14*w,24*reach,0),foreL=(-18-16*w,12,0),foreR=(-18+16*w,-12,0),thighL=(12*w,-9,0),thighR=(-12*w,9,0),shinL=(18+12*w,0,0),shinR=(18-12*w,0,0),footL=(50,0,0),footR=(50,0,0))
    V=b.pose(A,CRE,(0,0,0),{},0.,sc); V=V-b.O['head']; c,s=np.cos(np.radians(ang)),np.sin(np.radians(ang)); V=V@np.array([[c,s,0],[-s,c,0],[0,0,1]]); V=V*[1,1,.012]+[x,y,.02]; return V.astype(np.float32),b.F,np.zeros((len(V),3),np.float32)
def reach(sg,up): return
HANDS0=dict(armL=(-38,4,0),armR=(-38,-4,0),foreL=(-78,0,26),foreR=(-78,0,-26),handL=(0,-60,0),handR=(0,60,0),neck=(16,0,0),head=(22,0,0),spine=(7,0,0),chest=(6,0,0))
REST0=dict(armL=(3,13,0),armR=(3,-13,0),foreL=(-16,0,8),foreR=(-16,0,-8),handL=(0,0,0),handR=(0,0,0),neck=(6,0,0),head=(8,0,0),spine=(3,0,0),chest=(2,0,0))
def tw(t,*K): # 姿勢の辞書をつなぐ
    ks=set().union(*[set(k[1]) for k in K]); return {b:tuple(kf(t,*[(a,p.get(b,(0,0,0))) for a,p in K])) for b in ks}
def sh_P1(t): return [('m%d'%i,person(c,i),'both') for i,c in enumerate(CROWD)]+[('man',stand(.22,.85,180),'both'),('ev',ev()(dict(neck=(4,0,-14),head=(6,0,-18)),(.87,-3.4,ev().b.J['pelvis'][0][2]*ev().q+.012),turn=164),'both')]
def sh_P2(t):
    L=[('m%d'%i,person(dict(CROWD[i],x=-1.4 if i==2 else 1.65),i),'both') for i in (2,3)] if t==0 else []
    hd=dict(neck=(0,0,30*ss(1.2,1.55,t)),head=(0,0,38*ss(1.2,1.55,t))); return L+[('mv',mwalk(t-3.35,.45,.55),'vis'),('ms',mwalk(t-1.95,.45,.55,A=hd),'sh')]
def sh_P4(t):
    u=ss(.75,1.35,t); A=dict(armL=(3,10-48*u,0),armR=(3,-10+48*u,0),foreL=(-10,-26*u,0),foreR=(-10,26*u,0),neck=(0,16*u,0),head=(0,14*u,0)); L=[('m%d'%i,person(c,i),'both') for i,c in enumerate(CROWD) if i in ()] if t==0 else []
    return L+[('ms',stand(.15,1.2,180-180*u,A,eye=1),'sh'),('mv',stand(.15,1.2,180-185*ss(1.95,2.55,t)),'vis')]
def sh_N6(t): e=ev(); v=1.12; VT=1.28; d=v*t; return [('ev',e.walk((.1+d/VT)%1,VT,0.,.38,5.4-d,arm=15.,A=dict(neck=(9,0,0),head=(12,0,0))),'both')]
def sh_N7(t):
    e=ev(); v=1.12; VT=1.28; T0=2.05; d=v*min(t,T0); w=e.walk((.1+d/VT)%1,VT,90.,-2.45+d,.45,arm=16.,A=dict(neck=(6,0,0),head=(8,0,0))); x=-2.45+v*T0; hz=e.b.J['pelvis'][0][2]*e.q+.012; jk=ss(2.75,2.95,t); q=np.sin(t*41)*jk*3
    st=e(tw(t,(T0,REST0),(2.75,REST0),(3.0,dict(armL=(-20,-48,0),armR=(-20,48,0),foreL=(-62,0,0),foreR=(-62,0,0),spine=(-10+q,0,0),chest=(-12,q,0),neck=(-14,0,0),head=(-22,q,0))),(4.,dict(armL=(-30,-66+q,0),armR=(-30,66+q,0),foreL=(-80,0,0),foreR=(-80,0,0),spine=(-13+q,0,0),chest=(-15,q,0),neck=(-18,0,0),head=(-30,q,0)))),(x,.45,hz),turn=90); a=lerp(w,st,ss(T0-.15,T0+.25,t)) if t<T0+.25 else st
    hx,hy=2.0,-2.35; p=kf(t,(.55,(6.2,-3.3)),(1.5,(4.1,-1.2)),(2.2,(3.1,-2.0)),(2.8,(1.75,-1.75)),(3.3,(.75,-.55)),(4.,(.2,.1))); p2=kf(t+.06,(.55,(6.2,-3.3)),(1.5,(4.1,-1.2)),(2.2,(3.1,-2.0)),(2.8,(1.75,-1.75)),(3.3,(.75,-.55)),(4.,(.2,.1))); dv=p2-p; ang=np.degrees(np.arctan2(dv[0],-dv[1])) if np.hypot(*dv)>1e-4 else 215.
    return [('ev',a,'both'),('cr',creature(p[0],p[1],ang,t,1.05),'sh')]
def sh_N8(t):
    e=ev(); q=np.sin(t*47)*2.*ss(.2,.6,t); up=.30*ss(1.95,3.0,t); hz=e.b.J['pelvis'][0][2]*e.q+.012+up
    A=tw(t,(0,dict(REST0,neck=(18,0,0),head=(26,0,0),armL=(-14,-10,0),armR=(-14,10,0),foreL=(-52,0,0),foreR=(-52,0,0))),(.7,dict(armL=(-34,2,0),armR=(-34,-2,0),foreL=(-104,0,34),foreR=(-104,0,-34),neck=(16,0,0),head=(20,0,0),spine=(12,0,0),chest=(8,0,0))),(1.45,dict(armL=(-46,-4,0),armR=(-46,4,0),foreL=(-122,0,44),foreR=(-122,0,-44),neck=(-8,0,0),head=(-12,0,0),spine=(-2,0,0),chest=(-6,0,0))),(2.15,dict(armL=(26,-30,0),armR=(26,30,0),foreL=(-22,0,0),foreR=(-22,0,0),neck=(-12,0,0),head=(-20,0,0),spine=(-17,0,0),chest=(-17,0,0),footL=(30,0,0),footR=(30,0,0),thighL=(4,-3,0),thighR=(4,3,0),shinL=(14,0,0),shinR=(20,0,0))),(3.3,dict(armL=(34,-40,0),armR=(34,40,0),foreL=(-14,0,0),foreR=(-14,0,0),neck=(-14,0,0),head=(-24,0,6),spine=(-21,0,0),chest=(-21,0,0),footL=(44,0,0),footR=(44,0,0),thighL=(6,-3,0),thighR=(2,3,0),shinL=(18,0,0),shinR=(30,0,0))))
    A={b:(v[0]+q*(.6 if b[:3] in ('arm','for') else .35),v[1]+q*.4,v[2]) for b,v in A.items()}; V,F,C=e(A,(1.30,2.0,hz),turn=6); lv=kf(t,(0,(-.05,)),(.5,(.22,)),(1.5,(.90,)),(2.3,(1.35,)),(3.1,(1.80,)))[0]; Q=V.astype(float); Q[:,2]-=up; n=nz3(Q*[7,7,2.2]+[0,0,-t*1.2],5)*.20+nz3(Q*[19,19,5]+3,6)*.10; far=np.abs(V[:,0]-1.30); lv_=np.where(far>.24,lv+.10-.55*(far-.24),lv); k=np.clip((lv_+n-Q[:,2])/.012+.5,0,1)[:,None]; C=C*(1-k)+np.array([.004,.002,.010])*k; return [('ev',(V,F,C.astype(np.float32)),'both')]
RX,RY,RT=-.02,.45,150
SLIM=dict(arm=(1.10,.80),fore=(1.22,.72),hand=(1.5,.85),neck=(1.22,.80),spine=(1.04,.76),chest=(1.04,.84),pelvis=(1.,.78),thigh=(1.07,.74),shin=(1.10,.72),clav=(1.,.9))
def slim(u): return {a:(1+(x-1)*u,1+(y-1)*u) for a,(x,y) in SLIM.items()}
def room_ev(t,shot):
    e=ev(False); hz=e.b.J['pelvis'][0][2]*e.q+.012; br=1.1*np.sin(t*4.4); H=dict(HANDS0,spine=(7+br,0,0),chest=(6+br*.7,0,0)); 
    if shot=='R1':
        a=tw(t,(0,H),(1.5,H),(2.25,dict(REST0,neck=(18,0,0),head=(26,0,0),spine=(9,0,0),chest=(7,0,0))),(3.55,dict(REST0,neck=(18,0,0),head=(26,0,0),spine=(9,0,0),chest=(7,0,0))),(3.85,dict(REST0,neck=(-4,0,-14),head=(-6,0,-20),armL=(-6,-16,0),armR=(-6,16,0),foreL=(-46,0,0),foreR=(-46,0,0),spine=(-3,0,0),chest=(-3,0,0))),(5.6,dict(REST0,neck=(-6,0,-16),head=(-8,0,-22),armL=(-8,-20,0),armR=(-8,20,0),foreL=(-52,0,0),foreR=(-52,0,0),spine=(-6,0,0),chest=(-6,0,0)))); bk=.0; 
        s=tw(t,(0,H),(2.6,H),(3.4,dict(armL=(-4,4,0),armR=(-4,-4,0),foreL=(-22,-4,0),foreR=(-22,4,0),neck=(0,12,0),head=(0,14,0),spine=(0,0,0),chest=(0,0,0))),(5.6,dict(armL=(-4,-10,0),armR=(-4,10,0),foreL=(-34,-14,0),foreR=(-34,14,0),neck=(4,15,0),head=(4,17,0),spine=(4,0,0),chest=(4,0,0)))); g=1+.06*ss(2.7,5.4,t); st=RT+(-RT+184)*ss(2.7,3.4,t); sl=ss(2.7,3.8,t)
    elif shot=='R2':
        a=dict(REST0,neck=(-8,0,-16),head=(-10,0,-24),spine=(-6+br*.6,0,0),chest=(-6,0,0)); w=np.sin(t*1.7); s=dict(armL=(-4,-12-5*w,0),armR=(-4,12-5*w,0),foreL=(-36,-16,0),foreR=(-36,16,0),neck=(4,8+9*np.sin(t*.9+1.2),0),head=(4,6+12*np.sin(t*.9+1.6),0),spine=(4,3*w,0),chest=(4,3*w,0)); g=1.06+.05*ss(0,7,t); st=184; sl=1.
    else:
        u=ss(.15,.7,t); a=tw(t,(0,dict(REST0,neck=(-8,0,-16),head=(-10,0,-24),spine=(-6,0,0),chest=(-6,0,0))),(1.1,dict(REST0,neck=(-8,0,-16),head=(-10,0,-24),spine=(-6,0,0),chest=(-6,0,0))),(1.6,dict(REST0,neck=(0,0,46),head=(0,0,52),spine=(0,0,14),chest=(0,0,18),armL=(-8,-18,0),armR=(-8,18,0),foreL=(-46,0,0),foreR=(-46,0,0)))); s=tw(t,(0,dict(armL=(-4,-12,0),armR=(-4,12,0),foreL=(-36,-16,0),foreR=(-36,16,0),neck=(4,12,0),head=(4,12,0))),(.65,dict(armL=(-4,-84,0),armR=(-4,24,0),foreL=(-4,-6,0),foreR=(-26,10,0),neck=(2,-16,0),head=(2,-18,0),chest=(0,-4,0)))); g=1.07; st=184; sl=1.
    A_=e(a,(RX,RY,hz),turn=RT); hz=hz*(1+.085*sl); b=e(s,(RX,RY,hz*g),turn=st,P=slim(sl)); V=b[0].copy(); V[:]=(V-[RX,RY,0])*1.; k=np.array([g,g,1.],np.float32) if g!=1 else 1; P=np.array([RX,RY,hz*g]); V=(b[0]-P)*g+P; X['eye']=headof(e.b,e.q,P,g); return ([] if shot=='R2' else [('ev',A_,'vis')])+[('ds',(V.astype(np.float32),b[1],b[2]),'sh')]
def wavearm(t,t0): u=ss(t0,t0+.55,t); w=np.sin((t-t0-.55)*7.2)*ss(t0+.5,t0+.8,t); return dict(armL=(-8*u+3,10-128*u,0),foreL=(-8,-34*u-30*w*u,0),handL=(0,-14*w*u,0))
def sh_W(t): return [('ms',stand(.15,0,0,dict(wavearm(t,1.0),neck=(0,10*ss(.6,1.,t),0),head=(-14*ss(.6,1.,t),10*ss(.6,1.,t),0)),eye=1),'sh'),('mv',stand(.15,0,0,dict(wavearm(t,2.75),neck=(-10*ss(2.3,2.7,t),0,0),head=(-20*ss(2.3,2.7,t),0,0))),'vis')]
SHOT=dict(P1=(sh_P1,'P1',1/12),P2=(sh_P2,'P2',5.2),P4=(sh_P4,'P4',3.2),N6=(sh_N6,'N6',4.0),N7=(sh_N7,'N7',4.0),N8=(sh_N8,'N8',3.3),R1=(lambda t: room_ev(t,'R1'),'R1',5.6),R2=(lambda t: room_ev(t,'R2'),'R2',7.0),R3=(lambda t: room_ev(t,'R3'),'R1',2.6),W=(sh_W,'W',5.0))
import comp as CP
def bbox(k,L):
    P=[]
    l,x,y,z,f=CP.basis(k); T,Q=CP.KEY[k]
    def pj(V): v=V-l; d=np.maximum(-(v@z),.05); return np.c_[.5+(v@x)/d*f/36*16/9,.5+(v@y)/d*f/36]
    for n,(V,F,C),role in L:
        V=V[::7].astype(float); V=V.copy()
        if role!='sh': P.append(pj(V))
        if role!='vis':
            D=np.tile(np.array(Q),(len(V),1)) if T=='s' else V-np.array(Q); D[:,2]=np.minimum(D[:,2],-1e-3) if k[0]!='R' else D[:,2]; u=np.minimum(-np.maximum(V[:,2],0)/D[:,2],60) if k[0]!='R' else None
            if k[0]=='R': uw=(2-V[:,1])/np.maximum(D[:,1],.02); uf=np.where(D[:,2]<-1e-3,-V[:,2]/np.minimum(D[:,2],-1e-3),99); u=np.minimum(uw,uf)
            P.append(pj(V+D*u[:,None]))
    P=np.concatenate(P); a=np.clip(P.min(0)-.025,0,1); b=np.clip(P.max(0)+.025,0,1); return a[0],b[0],a[1],b[1]
def run(shot,W,spp,out,frames=None,part=(0,1)):
    fn,pl,dur=SHOT[shot]; H=W*16//9; os.makedirs(out,exist_ok=True); s=gsetup(W,H,spp); s.render.threads_mode='FIXED'; s.render.threads=int(os.environ.get('TH','4')); BGM[0]=gmat('bg',False); M=gmat(); 
    if shot=='W': pass
    kl=build(pl,'gb'); 
    for o in BG: o.visible_shadow=False if o.name.startswith('q') else o.visible_shadow
    cam(pl,W,H); mk=lambda n: bpy.data.collections.new(n); cb,cs,cc=mk('bg'),mk('sh'),mk('ch'); [cb.objects.link(o) for o in BG]; sc_=bpy.context.scene
    lb,lc=kl(),kl(); blk=mk('b1'); [blk.objects.link(o) for o in BG if o.visible_shadow]; blk2=mk('b2')
    lb.light_linking.receiver_collection=cb; lb.light_linking.blocker_collection=blk; lc.light_linking.receiver_collection=cc; lc.light_linking.blocker_collection=blk2; [blk2.objects.link(o) for o in BG if o.visible_shadow and shot[0]!='R']
    OB={}; tmp=f'/dev/shm/dy_{shot}_{os.getpid()}'
    def put(L):
        for n,(V,F,C),role in L:
            o=OB.get(n)
            if o is None:
                o=mesh(n,V,F,M,attrs=dict(col=np.c_[C,np.ones(len(C))])); OB[n]=o; o.visible_camera=role!='sh'; 
                if role in('vis','both'): cc.objects.link(o); blk2.objects.link(o)
                if role in('sh','both'): blk.objects.link(o)
            else:
                me=o.data; me.vertices.foreach_set('co',V.ravel()); me.attributes['col'].data.foreach_set('color',np.c_[C,np.ones(len(C))].astype(np.float32).ravel()) if shot=='N8' else None; me.update()
    n=max(1,int(round(dur*FPS))); fr=frames if frames is not None else [i for i in range(n) if i%part[1]==part[0]]
    if not os.path.exists(out+f'/{shot}_base.npz'): lc.hide_render=True; K,N,A,z=grender(tmp); lc.hide_render=False; np.savez(out+f'/{shot}_base.npz',K=K.astype(np.float16)); print('base',shot,flush=True)
    ST=fn(0.); put(ST); PV=[]
    for i in fr:
        f=out+f'/{shot}_{i:03d}.npz'
        if os.path.exists(f): continue
        t=time.time(); Lq=fn(i/FPS); sg_=[(n,V.tobytes(),C.tobytes()) for n,(V,F,C),r_ in Lq]
        if PV and PV[0]==sg_ and shot[0] in 'PW': import shutil; shutil.copy(PV[1],f+'.tmp'); os.replace(f+'.tmp',f); print(shot,i,'same',flush=True); continue
        PV[:]=[sg_,f]; st0=[q for q in ST if q[0] not in [w[0] for w in Lq]]; put(Lq); bx=bbox(pl,Lq+st0); r=sc_.render; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=[float(v) for v in bx]; t1=time.time(); K,N,A,z=grender(tmp); m=z; np.savez(f,box=np.array([round(bx[0]*W),round((1-bx[3])*H),W,H]),K=K.astype(np.float16),m=(m*255).astype(np.uint8),N=N.astype(np.float16),A=np.maximum(A,0).astype(np.float16),eye=np.array(X.get('eye',np.zeros((3,3))))); print(shot,i,'pose %.2f draw %.2f area %.2f'%(t1-t,time.time()-t1,(bx[1]-bx[0])*(bx[3]-bx[2])),flush=True)
    if os.path.exists(tmp+'.exr'): os.remove(tmp+'.exr')
if __name__=='__main__':
    a=sys.argv; fr=[int(x) for x in a[5].split(',')] if len(a)>5 and '/' not in a[5] else None; pt=tuple(int(x) for x in a[5].split('/')) if len(a)>5 and '/' in a[5] else (0,1)
    for q in a[1].split(','): run(q,int(a[2]),int(a[3]),a[4],fr,pt)
