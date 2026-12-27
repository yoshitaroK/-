"""素材がそろった場面から順に、本番を書き出す"""
import subprocess,glob,time,os
S='/tmp/claude-0/s/813403048463/scratchpad/'; PY=S+'bl/bin/python'; NF=dict(P1=1,P2=62,P4=38,N6=48,N7=48,N8=40,R1=67,R2=84,R3=31,W=60)
Q=[('n7',516,612,'N7'),('n8',612,692,'N8'),('n9',692,780,''),('r1a',780,848,'R1'),('r1b',848,915,'R1'),('eb',915,953,''),('r2a',953,1037,'R2'),('r2b',1037,1121,'R2'),('w1',1184,1244,'W'),('w2',1244,1304,'W'),('r3',1121,1184,'R3'),('n6a',420,468,'N6'),('n6b',468,516,'N6'),('c2',1482,1572,'')]
def ok(k):
    if not k: return True
    g=[f for f in glob.glob(S+f'w/dy/{k}_*.npz')]; return len(g)>=NF[k]+1 and time.time()-max(os.path.getmtime(f) for f in g)>5
def cnt(p): return int(subprocess.run(f"pgrep -fc '{p}'",shell=True,capture_output=True,text=True).stdout or 0)
R=[]
while Q or R:
    R=[r for r in R if r[1].poll() is None or print(r[0],'終了',r[1].returncode,time.strftime('%T'),flush=True)]
    dyn=cnt('[p]ython dyn.py'); film=cnt('[f]ilm[FG].py 1920'); lim=5 if dyn>=3 else 5 if dyn==2 else 5
    if film<lim:
        for q in Q:
            if ok(q[3]): Q.remove(q); R.append((q[0],subprocess.Popen(['nice','-n','14',PY,S+'w/bl/film.py','1920',S+f'w/seg/{q[0]}.mkv',str(q[1]),str(q[2])],stdout=open(S+f'log/seg_{q[0]}.log','w'),stderr=subprocess.STDOUT,env=dict(os.environ,TH='1'),cwd=S+'w/bl'))); print(q[0],'開始',time.strftime('%T'),flush=True); break
    time.sleep(1.5)
print('全部終了',time.strftime('%T'),flush=True)
