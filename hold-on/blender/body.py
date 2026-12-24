"""体: Human Base Meshes(CC0)に骨を入れ、比率(祖先・子ども)と姿勢を変える。単位 m、+Z 上、-Y 前、+X が体の左"""
import numpy as np,os,sys; HB=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/'
PAR=dict(pelvis=None,spine='pelvis',chest='spine',neck='chest',head='neck',clavL='chest',armL='clavL',foreL='armL',handL='foreL',clavR='chest',armR='clavR',foreR='armR',handR='foreR',thighL='pelvis',shinL='thighL',footL='shinL',thighR='pelvis',shinR='thighR',footR='shinR'); BN=list(PAR)
def joints(k):
    if k=='female': c=dict(pelvis=((0,.02,.90),(0,.01,1.02)),spine=((0,.01,1.02),(0,.02,1.17)),chest=((0,.02,1.17),(0,.03,1.37)),neck=((0,.03,1.37),(0,-.02,1.465)),head=((0,-.02,1.465),(0,-.04,1.64))); L=dict(clav=((.03,.0,1.35),(.155,.02,1.335)),arm=((.155,.02,1.335),(.245,.035,1.075)),fore=((.245,.035,1.075),(.345,-.02,.835)),hand=((.345,-.02,.835),(.41,-.06,.70)),thigh=((.085,.02,.86),(.115,.0,.455)),shin=((.115,.0,.455),(.14,.045,.075)),foot=((.14,.045,.075),(.165,-.12,.015)))
    else: c=dict(pelvis=((0,.02,.91),(0,.01,1.03)),spine=((0,.01,1.03),(0,.02,1.19)),chest=((0,.02,1.19),(0,.04,1.40)),neck=((0,.04,1.40),(0,-.01,1.50)),head=((0,-.01,1.50),(0,-.04,1.684))); L=dict(clav=((.03,.02,1.385),(.185,.04,1.37)),arm=((.185,.04,1.37),(.285,.045,1.085)),fore=((.285,.045,1.085),(.375,-.02,.85)),hand=((.375,-.02,.85),(.435,-.07,.72)),thigh=((.095,.02,.87),(.15,.01,.46)),shin=((.15,.01,.46),(.18,.055,.08)),foot=((.18,.055,.08),(.22,-.11,.015)))
    for a,(p,q) in L.items(): c[a+'L']=(p,q); c[a+'R']=((-p[0],p[1],p[2]),(-q[0],q[1],q[2]))
    return {b:np.array(c[b],float) for b in BN}
def rot(ax,deg): a=np.radians(deg); ax=np.array(ax,float); ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def eul(x=0,y=0,z=0): return rot((0,0,1),z)@rot((0,1,0),y)@rot((1,0,0),x)
def align(a,b): # a を b に向ける回転
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; s=np.linalg.norm(v); return np.eye(3) if s<1e-9 else rot(v,np.degrees(np.arctan2(s,c)))
class Body:
    def __init__(s,k='female',lv=1): d=np.load(HB+f'rig{lv}_{k}.npz'); s.V=d['V']; s.F=d['F']; s.W=d['W']; s.J=joints(k); s.k=k; s.H=s.V[:,2].max()
    def pose(s,A={},P={},root=None,ik={},turn=0.,scale=1.,face=None,aimh={}):
        """A: 骨→(x,y,z)度 または 3x3。P: 骨→(長さの倍率, 太さの倍率)。ik: 'armL' などの手先・足先の目標(世界座標)と肘・膝の向き。root: 腰の位置"""
        S={b:P.get(b,P.get(b[:-1],(1,1)) if b[-1] in 'LR' else (1,1)) for b in BN}; R,O={},{}; R0=eul(z=turn); M={}
        def fk(b):
            p=PAR[b]; a=A.get(b,(0,0,0)); a=eul(*a) if np.ndim(a)==1 else a
            if p is None: R[b]=R0@a; O[b]=np.zeros(3)
            else: R[b]=R[p]@a; O[b]=O[p]+R[p]@sc(p,s.J[b][0]-s.J[p][0])
        def sc(b,v): d=s.J[b][1]-s.J[b][0]; d=d/np.linalg.norm(d); l,t=S[b]; u=v@d; return (np.outer(u,d)*l+(v-np.outer(u,d))*t) if v.ndim==2 else u*d*l+(v-u*d)*t
        for b in BN: fk(b)
        r=np.array(root,float) if root is not None else s.J['pelvis'][0]
        for q,(tg,pole) in ik.items(): # 2本の骨の逆運動学
            b1,b2,b3={'arm':('arm','fore','hand'),'thigh':('thigh','shin','foot')}[q[:-1]]; e=q[-1]; b1,b2,b3=b1+e,b2+e,b3+e; o=O[b1]*scale+r; T=np.array(tg,float); l1=np.linalg.norm(s.J[b1][1]-s.J[b1][0])*S[b1][0]*scale; l2=np.linalg.norm(s.J[b2][1]-s.J[b2][0])*S[b2][0]*scale; d=T-o; D=np.clip(np.linalg.norm(d),abs(l1-l2)+1e-3,(l1+l2)*.999); d=d/np.linalg.norm(d); c=(l1*l1+D*D-l2*l2)/(2*l1*D); pl=np.array(pole,float); pl=pl-d*(pl@d); pl=pl/np.linalg.norm(pl); k=o+d*l1*c+pl*l1*np.sqrt(max(0,1-c*c)); t=o+d*D; p=PAR[b1]
            for b,(x,y) in ((b1,(o,k)),(b2,(k,t))): v0=R[PAR[b]]@(s.J[b][1]-s.J[b][0]); R[b]=align(v0,y-x)@R[PAR[b]]
            O[b2]=(k-r)/scale; O[b3]=(t-r)/scale; ah=aimh.get(b3); a=A.get(b3,(0,0,0)); R[b3]=(R0 if b3.startswith('foot') else R[b2])@(eul(*a) if np.ndim(a)==1 else a)
            if ah is not None: v0=R[b3]@(s.J[b3][1]-s.J[b3][0]); R[b3]=align(v0,np.array(ah,float)-t)@R[b3]
        out=np.zeros_like(s.V)
        for i,b in enumerate(BN):
            k=s.W[:,i]>1e-4; out[k]+=s.W[k,i:i+1]*(sc(b,s.V[k]-s.J[b][0])@R[b].T+O[b])
        s.R,s.O={b:R[b] for b in BN},{b:O[b]*scale+r for b in BN}; s.S=S; s.sc=scale; return out*scale+r
    def tip(s,b): return s.O[b]+s.R[b]@(s.J[b][1]-s.J[b][0])*s.S[b][0]*s.sc
APE=dict(arm=(1.18,1.22),fore=(1.30,1.20),hand=(1.25,1.15),thigh=(.70,1.12),shin=(.70,1.05),foot=(1.12,1.15),spine=(1.0,1.18),chest=(1.02,1.16),pelvis=(1.0,1.05),neck=(.62,1.35),head=(.80,.98)) # 森の祖先
AUS=dict(arm=(1.05,1.05),fore=(1.10,1.05),hand=(1.05,1.05),thigh=(.86,1.0),shin=(.86,1.0),neck=(.85,1.12),head=(.82,.95),spine=(1.,1.05),chest=(1.,1.05)) # 300万年前ごろ
KID=dict(arm=(.88,1.12),fore=(.88,1.12),hand=(.95,1.1),thigh=(.84,1.12),shin=(.84,1.12),foot=(.95,1.1),spine=(1.0,1.12),chest=(.98,1.08),pelvis=(1.,1.08),neck=(.8,1.0),head=(1.36,1.36)) # 幼い子(全体を縮めて使う)
RAD=dict(pelvis=.13,spine=.12,chest=.13,neck=.055,head=.085,clav=.05,arm=.05,fore=.038,hand=.032,thigh=.075,shin=.052,foot=.04)
if __name__=='__main__': # 骨の重み: いちばん近い骨を選んでから、表面に沿ってなめらかに広げる
    from hand import adj; import scipy.sparse as sp
    for k in ('female','male'):
        for lv in (1,2):
            g=np.load(HB+f'body{lv}_{k}.npz'); V,F=g['V'],g['F']; J=joints(k); D=np.empty((len(V),len(BN)))
            for i,b in enumerate(BN):
                p,q=J[b]; d=q-p; u=np.clip((V-p)@d/(d@d),0,1); D[:,i]=np.linalg.norm(V-p-u[:,None]*d,axis=1)/RAD[b[:-1] if b[-1] in 'LR' else b]
                if b[-1]=='L': D[V[:,0]<-.004,i]+=9
                if b[-1]=='R': D[V[:,0]>.004,i]+=9
                if b.startswith('clav'): D[:,i]+=.45
            sh=J['armL'][0]; e=J['armL'][1]; ax=(e-sh)/np.linalg.norm(e-sh)
            for sd,sg in (('L',1),('R',-1)): # 脇の下: 腕の付け根の面より内側は胸
                q=V*[sg,1,1]; ins=((q-sh)@ax<.02)|(q[:,0]<sh[0]-.012); D[ins,BN.index('arm'+sd)]+=6; tor=(q[:,0]>sh[0]+.03)&(V[:,2]>.7)&(((q-sh)@ax)>.05); D[tor,BN.index('chest')]+=6; D[tor,BN.index('spine')]+=6; D[tor,BN.index('pelvis')]+=6
            W=np.eye(len(BN))[np.argmin(D,1)]; A=adj(len(V),F); M=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
            for _ in range(14 if lv==1 else 40): W=.35*W+.65*(M@W)
            W/=W.sum(1,keepdims=True); np.savez(HB+f'rig{lv}_{k}.npz',V=V,F=F,W=W.astype(np.float32)); print(k,lv,len(V))
