"""たき火を囲む人びと(fire, 約100万年前)の下ごしらえ: 座った姿勢・子を抱く人。単位 m。python3 camp.py out.npz [細かさ]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from people import *; from chain import merge; from noise import fbm
def frm(turn): R=eul(z=turn); return R@np.array([0,-1.,0]),R@np.array([1.,0,0]),np.array([0,0,1.])
HD=[(.20,.125,.070),(.115,.070,.040),(.26,.18,.115),(.15,.10,.065)]; SKN=(.046,.023,.0145)
def fig(i,h,kind='female',kid=0.,lv=1,**k): return Fig(seed=i,**{**dict(kind=kind,h=h,kid=kid,dress='wrap',col=HD[i%4],skin=SKN,hair=('curly','curly','short')[i%3],hc=(.012,.009,.008),lv=lv,clasp=True,muz=1.,soft=1),**k})
def face(p,to=(0,0)): d=np.array(to,float)-np.array(p,float); d/=np.linalg.norm(d)+1e-9; return np.degrees(np.arctan2(d[0],-d[1]))
def hide(F,r): # 皮の服の所に、短い毛を生やす
    V,f,C=r; m=np.abs(C[:,:3]-np.array(F.k['col'])).max(1)<.03; C[m,4]=4.; n=fbm(V,9.,4,F.seed)[:,None]; C[m,:3]*=(1+.55*n[m]); return V,f,C
def seat(F,p,pose,dt=0.,A={},hands=None,lean=0.,look=0.,nod=0.): # pose: K ひざを立てる / C あぐら / W しゃがんで火に手をかざす
    turn=face(p)+dt; f,l,z=frm(turn); b,P=F.frame(); q,zm=F.scale(); u=q/.95; o=np.array([p[0],p[1],0.])+z*(.115 if pose!='W' else .27)*u; ik={}; g=lambda a,s,h: np.array([p[0],p[1],0.])+f*a*u+l*s*u+z*h*u
    for sd,sg in (('L',1),('R',-1)):
        if pose=='K': ik['thigh'+sd]=(g(.40+.05*sg,sg*.10,.075),f*.5+z*1.+l*sg*.10); ik['arm'+sd]=(g(.40,sg*.045,.33+.03*sg),l*sg*1.-z*.35-f*.1)
        if pose=='C': ik['thigh'+sd]=(g(.20+.05*sg,-sg*.13,.065),l*sg*1.+f*.55+z*.22); ik['arm'+sd]=(g(.27,sg*.10,.20),l*sg*1.-z*.4-f*.1)
        if pose=='W': ik['thigh'+sd]=(g(.13+.07*sg,sg*.14,.075),f*1.+l*sg*.55+z*.35); ik['arm'+sd]=(g(.60,sg*.13,.50+.03*sg),l*sg*.5-z*1.)
    if hands: ik.update({k:(g(*a),l*(1 if k[-1]=='L' else -1)*1.-z*.5-f*.15) for k,a in hands.items()})
    B={'K':dict(pelvis=(-14,0,0),spine=(20,0,0),chest=(16,0,0),neck=(6,0,look*.4),head=(4+nod,0,look*.6)),'C':dict(pelvis=(-8,0,0),spine=(12,0,0),chest=(12,0,0),neck=(6,0,look*.4),head=(8+nod,0,look*.6)),'W':dict(pelvis=(26,0,0),spine=(12,0,0),chest=(8,0,0),neck=(-8,0,look*.4),head=(-10+nod,0,look*.6))}[pose]; B={k:(v[0],v[1]+(lean if k in ('spine','chest') else 0),v[2]) for k,v in B.items()}; B.update(footL=(-6,0,0),footR=(-6,0,0)); B.update(A); return hide(F,F.build(0,0,0,turn=turn,A=B,ik=ik,at=o))
def inlap(F,m,mt,dt=78.,h=.13,fw=.17,sd=0.): # 母のひざの上の子。横向きに、胸へもたれる
    f0,l0,z=frm(mt); o=np.array([m[0],m[1],0])+f0*fw+l0*sd+z*(.115+h); turn=mt+dt; f,l,_=frm(turn); b,P=F.frame(); q,zm=F.scale(); u=q/.95; ik={}
    for s,sg in (('L',1),('R',-1)): ik['thigh'+s]=(o+f*(.36+.05*sg)*u+l*sg*.07*u-z*.06*u,f*.6+z*1.); ik['arm'+s]=(o+f*.24*u+l*sg*.06*u+z*(.27+.03*sg)*u,l*sg*.6-z*1.)
    sg=1 if np.dot(l,-f0)>0 else -1; return hide(F,F.build(0,0,0,turn=turn,A=dict(pelvis=(-16,sg*10,0),spine=(12,sg*8,0),chest=(12,sg*6,0),neck=(8,sg*8,0),head=(10,sg*12,0)),ik=ik,at=o))
def camp(lv=1):
    M=[]; p=(1.28,.42); m=fig(0,1.56,lv=lv,hair='curly'); mt=face(p); M+=[seat(m,p,'C',look=10,nod=12,hands=dict(armL=(.40,.10,.40),armR=(.36,-.14,.30))),inlap(fig(5,.84,'male',1.,lv),p,mt)] # 子を抱く母
    M+=[seat(fig(1,1.70,'male',lv=lv),(-1.36,.22),'K',look=-8)] # ひざを抱える人
    M+=[seat(fig(6,1.02,'male',.85,lv),(-1.16,.80),'K',lean=-9,nod=4)] # となりの子
    M+=[seat(fig(2,1.52,lv=lv),(.42,1.38),'W')] # 手をかざす人
    M+=[seat(fig(3,1.60,'male',lv=lv,hc=(.05,.045,.04)),(-.52,1.46),'C',nod=8)] # 年寄り
    M+=[seat(fig(7,1.58,lv=lv),(1.80,-.72),'C',look=16,hands=dict(armL=(.28,.10,.2),armR=(.26,-.12,.2))),seat(fig(9,.92,'male',1.,lv),(1.42,-1.06),'K',dt=-6,lean=8)] # 手前の影
    return M
if __name__=='__main__':
    import time; t0=time.time(); V,F,C=merge(*[camp(int(sys.argv[2]) if len(sys.argv)>2 else 1)]); z=np.zeros_like(V,np.float32); np.savez(sys.argv[1],a_V=V.astype(np.float32),a_F=F,a_C=C[:,:4].astype(np.float32),a_T=C[:,4],a_V0=V.astype(np.float32),a_dn=z,a_dp=z); print(len(V),V.min(0).round(2),V.max(0).round(2),'%.1f秒'%(time.time()-t0))
