"""素材(背景・人物)と仕上げを、空いた順に走らせる"""
import subprocess,glob,time,os
S='/tmp/claude-0/s/813403048463/scratchpad/'; PY=S+'bl/bin/python'; D=S+'w/dyv/'; G=S+'w/segv/'; NF=dict(P1=1,P2=62,P4=38,N6=48,N7=48,N8=40,R1=67,R2=84,R3=31,W=60); PLT=dict(R3='R1')
DY=[('R1','1/2',900),('N8','0/2',900),('N8','1/2',900),('R3','0/1',900),('P1','0/1',900),('P2','0/2',900),('P2','1/2',900),('P4','0/2',900),('P4','1/2',900),('W','0/2',900),('W','1/2',900),('N6','0/1',900),('R2','0/2',540),('R2','1/2',540)]
FS=[('n7',516,612,'N7'),('ti',344,420,''),('ea',231,267,''),('eb',915,953,''),('n9',692,780,'N9'),('r1a',780,848,'R1'),('r1b',848,915,'R1'),('n8',612,692,'N8'),('r3',1121,1184,'R3'),('p1',0,106,'P1'),('p2a',106,168,'P2'),('p2b',168,231,'P2'),('p4',267,344,'P4'),('w1',1184,1244,'W'),('w2',1244,1304,'W'),('n6a',420,468,'N6'),('n6b',468,516,'N6'),('r2a',953,1037,'R2'),('r2b',1037,1121,'R2'),('c0',1304,1392,''),('c1',1392,1482,''),('c2',1482,1572,'')]
PL=['P1','P2','P4','W','N6','R2']
def ready(k):
    if not k: return True
    if not os.path.exists(S+f'w/platev/{PLT.get(k,k)}_900.npz') or time.time()-os.path.getmtime(S+f'w/platev/{PLT.get(k,k)}_900.npz')<4: return False
    if k=='N9': return True
    g=glob.glob(D+f'{k}_*.npz'); return len(g)>=NF[k]+1 and time.time()-max(os.path.getmtime(f) for f in g)>4
R=[]; HOLD=S+'w/hold2d'
def go(n,c,nice,env,log): R.append((n,subprocess.Popen(['nice','-n',str(nice)]+c,stdout=open(log,'a'),stderr=subprocess.STDOUT,env=dict(os.environ,HB=S+'w',**env),cwd=S+'w/blv'))); print(n,'開始',time.strftime('%T'),flush=True)
while DY or FS or R or PL:
    for r in [r for r in R if r[1].poll() is not None]: print(r[0],'終了',r[1].returncode,time.strftime('%T'),flush=True); R.remove(r)
    nd=len([r for r in R if r[0][:2]=='d:']); nf=len([r for r in R if r[0][:2]=='f:']); np_=len([r for r in R if r[0][:2]=='p:'])
    if PL and np_<1 and not subprocess.run("pgrep -f '[p]late.py 900 8 N8,R1,N9'",shell=True,capture_output=True).stdout: k=PL.pop(0); go('p:'+k,[PY,'plate.py','900','8',k],4,{},S+f'log/vp_{k}.log'); continue
    lim=5
    f=next((q for q in FS if ready(q[3]) and not (q[3]=='' and os.path.exists(HOLD))),None)
    if f and nd+nf+np_*2<lim and (nf<2 or not DY): FS.remove(f); go('f:'+f[0],[PY,'film.py','1080',G+f[0]+'.mkv',str(f[1]),str(f[2])],6,dict(TH='1'),S+f'log/vs_{f[0]}.log'); continue
    if DY and nd+nf+np_<lim: q=DY.pop(0); go('d:'+q[0]+' '+q[1],[PY,'dyn.py',q[0],str(q[2]),'2',D[:-1],q[1]],0,dict(TH='1'),S+f'log/vd_{q[0]}_{q[1].replace("/","-")}.log'); continue
    time.sleep(1.5)
print('全部終了',time.strftime('%T'),flush=True)
