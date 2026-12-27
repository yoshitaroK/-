"""3択の横長の絵のための人物(上半身を大きく)"""
from dyn import *; O='/tmp/claude-0/s/813403048463/scratchpad/w/silv/'; os.makedirs(O,exist_ok=True); CW,CH_=760,480
from vcam import SILC as CC
def shot(n,a,sund):
    s=gsetup(CW,CH_,16); s.render.threads_mode='FIXED'; s.render.threads=2; M=gmat(); mesh('a',*a[:2],M,attrs=dict(col=np.c_[a[2],np.ones(len(a[2]))])); sun(sund,3.,ang=.1); camera(*CC[n]); K,N,A,m=grender('/dev/shm/silv'); np.savez(O+n+'.npz',K=K,N=N,A=A,m=m)
if __name__=='__main__':
    e=ev(False); hz=e.b.J['pelvis'][0][2]*e.q+.012
    shot('A',e(dict(REST0,armR=(-28,132,0),foreR=(-30,-18,0),handR=(0,0,0),neck=(-14,0,-10),head=(-22,0,-12),spine=(-3,0,0),chest=(-4,0,0)),(0,0,hz),turn=162),(.1,.35,-1.))
    shot('B',stand(0,0,0,dict(armR=(-52,-14,0),foreR=(-88,0,-10),neck=(4,0,0),head=(8,0,0))),(0,-1,-.2))
    P=slim(1.); b=e(dict(armL=(4,4,0),armR=(-66,-6,0),foreL=(-24,-6,0),foreR=(-26,0,0),handR=(0,70,0),neck=(10,8,0),head=(8,8,0),spine=(8,0,0),chest=(8,0,0)),(0,0,hz*1.08),turn=8,P=P); shot('C',b,(.4,1,-.6)); np.save(O+'eyeC.npy',headof(e.b,e.q)); print('ok')
