"""森で木に登る母と子(climb)、草原で立ち上がる母と子(stand): python3 apes.py climb|stand out.npz 細かさ 時刻 前 次。単位 m"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from people import *; from chain import merge
MIX=lambda a,b,u: {k:tuple(np.array(a.get(k,(1,1)))*(1-u)+np.array(b.get(k,(1,1)))*u) for k in set(a)|set(b)}
MUL=lambda a,b,u=1.: {k:tuple(np.array(a.get(k,(1,1)))*(1+(np.array(b.get(k,(1,1)))-1)*u)) for k in set(a)|set(b)}
ez=lambda a,b,t: float(sm(a,b,t)); KA=MUL(APE,KID,.62); KA['head']=(1.50,1.42); KA['neck']=(1.05,1.25); FC=dict(dress='fur',col=(.034,.022,.015),skin=(.050,.033,.026),hair='shaved',hc=(.030,.020,.014),clasp=True)
def frm(turn): R=eul(z=turn); return R@np.array([0,-1.,0]),R@np.array([1.,0,0]),np.array([0,0,1.]) # 前, 左, 上
def cling(chest,R,q,turn,look,lv,t,slip=0.,hk=.50,out=.150,hi=0.): # 背中にしがみつく子。chest: 母の胸の骨の位置と向き
    up=R@np.array([0,0,1.]); bk=R@np.array([0,1.,0]); l=R@np.array([1.,0,0]); o=chest+bk*(out*q/.8)+up*(-.10-slip+hi)*q/.8; f=Fig(kind='male',h=hk,P=KA,muz=1.1,lv=lv,**FC); pt=np.degrees(np.arctan2(-(up@frm(turn)[0])*-1,up[2])); fw=frm(turn)[0]
    ik={}; 
    for sd,sg in (('L',1),('R',-1)): lo=.105*(hi>0)*(sd=='L'); ik['arm'+sd]=(chest+up*(.135-slip*.8+hi*.45-lo)*q/.8+l*sg*(.115+.1*lo)*q/.8+bk*(.045-.35*lo)*q/.8,l*sg*.8+bk*.5-up*(.3+4*lo)); ik['thigh'+sd]=(chest+up*(-.215-slip+hi*.8)*q/.8+l*sg*.135*q/.8-bk*.005,l*sg*1.+bk*.35+up*.55)
    A=dict(pelvis=(pt,0,0),spine=(-4,0,0),chest=(6,0,0),neck=(-6-8*(hi>0),0,look*.35),head=(-10,0,look*.65),footL=(30,0,40),footR=(30,0,-40)); return f.build(0,0,0,turn=turn,A=A,ik=ik,at=o,t=t)
def climb(t,lv=2): # 幹は原点を通る。体は幹の +X 側で、-X を向く。手前(-Y)が左手
    turn=-90+20; f,l,z=frm(turn); st=lambda a,b: ez(a,b,t); pz=.95+.31*st(133.8,135.7)+.31*st(138.0,140.0)+.010*np.sin(t*1.7); w=.035*(st(133.4,134.6)-st(134.9,136.2))-.035*(st(137.7,138.8)-st(139.1,140.4)); root=-f*(.415+.03*(st(133.7,134.8)-st(135.,136.4))+.012*np.sin(t*1.1))+l*w+z*pz
    def reach(z0,z1,a,b,sg,ang): u=st(a,b); lift=np.sin(np.pi*u)*.13; an=np.radians(ang); R=.150+lift; return -f*np.cos(an)*R+l*sg*np.sin(an)*R+z*(z0+(z1-z0)*u)
    hL=reach(1.24,2.10,133.6,135.0,1,46); hR=reach(1.80,2.44,137.8,139.2,-1,40); fR=reach(.48,.80,135.2,136.2,-1,72); fL=reach(.70,1.06,139.3,140.5,1,76); ik={}; pol=lambda sg: (l*sg*.22-f*.40-z*1.)
    ik['armR']=(hR,pol(-1)); ik['armL']=(hL,pol(1)); ik['thighR']=(fR-f*.05,f*.25-l*.9+z*.35); ik['thighL']=(fL-f*.05,f*.10+l*.95+z*.30); u=st(133.6,135)-st(137.8,139.2); A=dict(pelvis=(-3,5*u-2,0),spine=(-5,-4*u,0),chest=(-4,-5*u,4*u),neck=(2,0,2),head=(-8+7*np.sin(t*.9),0,-6+9*np.sin(t*.63)),footL=(-52,0,0),footR=(-52,0,0)); aim_={}
    M=Fig(kind='female',h=1.24,P=APE,muz=1.5,lv=lv,thick=1.04,**FC); m=M.build(0,0,0,turn=turn,A=A,ik=ik,at=root,t=t); b=M.b; c=cling(b.O['chest'].copy(),b.R['chest'].copy(),M.q,turn,46+10*np.sin(t*.8),lv,t,.05+.012*np.sin(t*1.7+.6),hk=.56,out=.190,hi=.085); return m,c
def stand(t,lv=2): # +X を向いて、四つんばいから立ち上がる
    s=ez(154.6,158.4,t); g=ez(155.,161.5,t); turn=90-10*s; f,l,z=frm(turn); P=MIX(APE,MIX(AUS,{},.35),g); h=1.22+.34*g; M=Fig(kind='female',h=h,P=P,muz=1.5-1.1*g,lv=lv,thick=1.06-.06*g,**{**FC,'clasp':max(.01,round(1-ez(.30,.85,s),2))}); b,PP=M.frame(); q,zm=M.scale(); b.pose({},PP); hz=(b.J['pelvis'][0][2]-zm)*q; br=.006*np.sin(t*1.6)
    root=f*(-.02+.10*np.sin(np.pi*s)*.5)+z*(hz*(.70+.30*s)-.012*(1-s)+br-.03*np.sin(np.pi*s)); pit=58*(1-s)**1.15+3; sg_={'L':1,'R':-1}; ik={}; A=dict(pelvis=(pit,0,0),spine=(4-2*s,0,0),chest=(2,0,0),neck=(-pit*.50,0,0),head=(-pit*.58-4*s,0,-14*s*ez(158.5,160.5,t)))
    for sd,sg in sg_.items():
        ik['thigh'+sd]=(l*sg*.085*q/.8+f*(-.10 if sd=='L' else .10)*(1-.35*s)+z*.066*q,f*1.+l*sg*.35*(1-s)); A['foot'+sd]=(0,0,sg*6); up=ez(.18+.10*(sd=='R'),.72+.10*(sd=='R'),s); gr=f*(.50 if sd=='L' else .66)+l*sg*.15+z*.055; sh=root+z*(.36*q/.8+.10*s)+l*sg*.17*q/.8; hang=sh+f*(.05+.03*np.sin(t*1.3+sg))-z*(.50*q/.8)+l*sg*.05; mid=(gr+hang)/2+f*.10+z*.10; T=gr*(1-up)**2+2*mid*up*(1-up)+hang*up**2; ik['arm'+sd]=(T,-f*.9+l*sg*.5); A['hand'+sd]=(-30*(1-up),0,0)
    m=M.build(0,0,0,turn=turn,A=A,ik=ik,at=root,t=t); b=M.b; c=cling(b.O['chest'].copy(),b.R['chest'].copy(),q,turn,-(20+40*ez(157,160,t)),lv,t,.02+.10*ez(159,162,t),hk=.54,out=.138,hi=.085-.03*ez(156,160,t)); return m,c
def main(n,out,lv,t,tp,tn):
    G=dict(climb=climb,stand=stand)[n]; a=[merge(G(x,lv)) if x is not None else None for x in (tp,t,tn)]; V,F,C=a[1]; V0=merge(G({'climb':136.5,'stand':161.}[n],lv))[0]; dz=np.zeros_like(V); np.savez(out,a_V=V.astype(np.float32),a_F=F,a_C=C[:,:4].astype(np.float32),a_T=C[:,4],a_V0=V0.astype(np.float32),a_dn=((a[2][0]-V) if a[2] else dz).astype(np.float32),a_dp=((a[0][0]-V) if a[0] else dz).astype(np.float32)); return len(V)
if __name__=='__main__':
    import time; t0=time.time(); q=[float(x) if x!='-' else None for x in sys.argv[4:]]; q+=[None]*(3-len(q)); print(sys.argv[1],q,main(sys.argv[1],sys.argv[2],int(sys.argv[3]),*[q[1],q[0],q[2]]),'%.1f秒'%(time.time()-t0))
