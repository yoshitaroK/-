"""HOLD ON の音楽。8分の6拍子(1小節3秒)・変ホ長調。核は「シ♭→ソ」の下がる3度 = 世界中の子どもが呼びかける時の音程
時代をさかのぼるほど録音が古び、楽器が消え、最後は心音だけになる。答えを見つけたあと、逆に育っていく"""
import sys, os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../../jingai/music',H+'/..']
import time, numpy as np
from engine import *; import engine as E
from timeline import t as T, NBAR
SEC=NBAR*3.+4; VS=os.environ.get('VSCO','/home/user/sgossner/vsco-2-ce')+'/'; P1=VS+'VSCO 1 Percussion/'; lib=Lib(); M=Mix(SEC,lib,11); R=M.rng; t0=time.time(); Q=.5
PAN=dict(vln=-.42,vlnT=-.42,vla=.20,vc=.38,vcT=.38,cb=.45,horn=-.28,tbn=.30,tuba=.18,fl=-.08,ob=.08,cl=.12,vsolo=-.14)
GN=dict(vln=1.,vlnT=.8,vla=.85,vc=.95,vcT=.8,cb=1.1,horn=.9,tbn=.8,tuba=.9,fl=.55,ob=.5,cl=.55,vsolo=.8)
def L(n): return n if isinstance(n,(list,tuple)) else [n]
def pf(b,seq,v=.4,g=1.,bus='piano'): # seq: (8分の位置, 音, 長さ(8分), 強さの差)
    for q in seq:
        for i,z in enumerate(L(q[1])): M.hit(bus,'piano',T(b,q[0])+i*.012+R.uniform(-.006,.008),z,np.clip(v+(q[3] if len(q)>3 else 0)+R.uniform(-.02,.02),.05,1),g,dur=q[2]*Q,damp=.5)
def st(inst,b,e,l,note,d=(.4,.5,.4),att=.25,rel=.6,div=2,leg=True,g=1.,bus='str',pn=None):
    for z in L(note): M.sus(bus,inst,T(b,e),l*Q,z,d,GN[inst]*g,PAN[inst] if pn is None else pn,att=att,rel=rel,leg=leg,div=div,lead=.07)
def line(inst,b,seq,d=.5,g=1.,bus='str',div=1,att=.10,rel=.25,pn=None): # 旋律
    for i,q in enumerate(seq):
        e,n,l=q[:3]; v=q[3] if len(q)>3 else d; nx=seq[i+1][3] if i+1<len(seq) and len(seq[i+1])>3 else v
        M.sus(bus,inst,T(b,e),l*Q+.06,n,(v,min(1,v+.06) if l>=2 else v,(v+nx)/2-(.06 if l>4 else 0)),GN[inst]*g,PAN[inst] if pn is None else pn,att=att if i else att*1.5,rel=rel,leg=i>0,div=div,lead=.06)
def cho(b,e,l,notes,v=('u','a'),d=(.3,.45,.3),g=1.,att=.7,rel=1.2,nv=9,smp=.5,kind='aah',bus='choir'):
    k=len(notes)
    for i,z in enumerate(notes):
        p=(i/max(1,k-1)-.5)*.9 if k>1 else 0; sing(M,bus,T(b,e)-.12,l*Q+.12,z,v,d,g,att,rel,nv,pn=p,width=.45)
        if smp>0: M.sus(bus,kind,T(b,e),l*Q,z,d,g*smp*1.1,p,att=att,rel=rel,div=1,lead=.12)
def harp(b,notes,e=0.,step=.5,v=.4,up=0.,g=1.,l=4.): [M.hit('harp','harp',T(b,e+i*step),z,np.clip(v+up*i/len(notes)+R.uniform(-.03,.03),.1,1),g,-.3+.5*i/max(1,len(notes)),dur=l,damp=.9) for i,z in enumerate(notes)]
def box(b,e,note,v=.5,g=1.,pn=.1): # オルゴール: 細い金属の歯の響き
    f=440*2**((N(note)-69)/12); n=int(2.6*SR); x=np.arange(n)/SR; y=sum(a*np.exp(-x/d)*np.sin(2*np.pi*f*r*x+p) for r,a,d,p in ((1,1,.75,0),(2.003,.16,.42,1),(5.42,.10,.11,2),(9.1,.035,.05,.5)))*np.minimum(1,x/.0012); y+=np.exp(-x/.0016)*R.normal(0,.05,n); gl,gr=pan(pn+R.uniform(-.1,.1)); M.add('bell',T(b,e)+R.uniform(-.004,.006),np.stack([y*gl,y*gr],1)*v*.11,g); M.count+=1
def timp(b,e,note,v=.6,g=1.): base={1:41.46,2:46.84,3:49.5,4:52.42}; m=N(note); k=min(base,key=lambda q:abs(base[q]-m)); vv='v4' if v>.72 and k>1 else('v3' if v>.3 else 'v1'); M.wav('perc',VS+f'Percussion/Timpani/Timpani{k}_Hit_{vv}_rr{1+int(R.integers(0,2))}_Sum.wav',T(b,e)-.012,g*10**((v-1)*22/20),.22,2**((m-base[k])/12))
def roll(b,e,l,note,env,g=1.): base={1:41.46,2:46.84,3:49.5,4:52.42}; m=N(note); k=min(base,key=lambda q:abs(base[q]-m)); M.wav('perc',VS+f'Percussion/Timpani/Rolls/Timpani{k}_Roll_v5_rr1_Sum.wav',T(b,e),g,.22,2**((m-base[k])/12),dur=l*Q,damp=1.2,start=.3,env=[(p*Q,a) for p,a in env])
def drum(b,e,v=.8,ratio=1.,g=1.): f='ff_1' if v>.75 else('f_1' if v>.55 else('mf_1' if v>.35 else 'pp_1')); M.wav('drum',P1+f'drums/other/ethnic/giant/mallet/EthnicLargeMallet_hit_{f}.wav',T(b,e)-.004,g*10**((v-1)*16/20)*2.2,0,ratio)
def cym(b,e,f,g=1.,**k): M.wav('metal',P1+f'varMetal/Cymbals/susp/susp_{f}.wav',T(b,e),g,.15,1.,**k)
def sub(b,e,l,note,g=.3,att=.02,dec=None):
    n=int((l*Q+1.5)*SR); x=np.arange(n)/SR; ph=2*np.pi*440*2**((N(note)-69)/12)*x; en=smooth(0,att,x)*(np.exp(-x/dec) if dec else 1)*(1-smooth(l*Q,l*Q+1.5,x)); y=(np.sin(ph)+.12*np.sin(2*ph+.4)+.06*np.sin(3*ph+1))*en; M.add('sub',T(b,e),np.stack([y,y],1),g)
S=lambda b,seq,**k: [st(i,b,e,l,n,**{**k,**(z[0] if z else {})}) for i,e,l,n,*z in seq]
# 主題(8小節)。a: 呼びかけ → 答え
A=[[(0,'Bb4',3),(3,'G4',3)],[(0,'Bb4',3),(3,'G4',3)],[(0,'C5',2),(2,'Bb4',1),(3,'Ab4',2),(5,'F4',1)],[(0,'G4',6)],[(0,'Bb4',3),(3,'Eb5',3)],[(0,'D5',2),(2,'C5',1),(3,'Bb4',3)],[(0,'Ab4',2),(2,'C5',1),(3,'Bb4',2),(5,'F4',1)],[(0,'Eb4',6)]]
def tr(seq,k): return [(q[0],N(q[1])+k,*q[2:]) for q in seq]
CH=[('Eb2',['Bb3','Eb4','G4']),('C2',['Bb3','Eb4','G4']),('Ab1',['Ab3','C4','Eb4']),('Bb1',['Bb3','D4','F4']),('Ab1',['Ab3','C4','Eb4','G4']),('G1',['Bb3','D4','F4']),('F1',['Ab3','C4','Eb4']),('Eb2',['Bb3','Eb4','G4'])]
# ==== I. 閉じた手(1-13) ====
st('cb',1,2,30,'Eb2',(.02,.20,.18),att=4.,rel=3.,div=1,leg=False); st('vc',2,0,24,['Eb2','Bb2'],(.02,.20,.16),att=4.,rel=3.,leg=False); sub(1,0,34,'Eb1',.11,att=5.)
pf(3,[(2,'Bb4',4),(5,'G4',7)],.26); pf(5,[(0,'Bb4',4),(3,'G4',9),(3,'Eb3',9,-.04)],.26); st('vlnT',4,0,14,['G5','Bb5'],(.02,.12,.10),att=3.,rel=2.5,leg=False,g=.6)
S(6,[('vc',0,12,['Ab2','Eb3'],dict(d=(.10,.24,.22))),('vla',0,12,['C4','G4'],dict(d=(.06,.18,.16)))],att=1.6,rel=1.4); [box(6,e,n,.36) for e,n in ((0,'Bb5'),(3,'G5'))]; [box(7,e,n,.34) for e,n in ((0,'C6'),(3,'Ab5'),(5,'F5'))]; pf(6,[(0,['Ab2','Eb3'],12)],.22)
# 触れる(7小節目の後半)→ ひと息 → 握る(8小節目)
S(8,[('cb',0,12,'Ab1'),('vc',0,12,['Ab2','Eb3']),('vla',0,12,['C4','G4']),('vln',0,12,['Eb4','G4','Bb4'],dict(g=.8))],d=(.12,.44,.34),att=1.4,rel=1.6); pf(8,[(0,['Ab1','Ab2'],12,.04),(0,'Bb4',3,.06),(3,'G4',9,.04)],.34); [box(8,e,n,.42) for e,n in ((0,'Bb5'),(3,'G5'))]; cho(8,0,12,['Eb4','G4','C5'],('m','u'),(.05,.26,.18),.8,att=1.6,rel=2.,smp=.4,kind='ooh')
S(10,[('cb',0,12,'C2',dict(div=1)),('vc',0,6,['C3','G3']),('vc',6,6,['Bb2','F3']),('vla',0,6,['Eb4','Bb3']),('vla',6,6,['D4','Bb3'])],d=(.24,.32,.24),att=1.,rel=1.); line('vsolo',10,[(3,'G4',3),(6,'Bb4',2),(8,'Ab4',1),(9,'F4',4)],.34,bus='solo',att=.2); pf(10,[(0,['C2','G2'],6),(6,['Bb1','F2'],6)],.24)
S(12,[('cb',0,12,'F2',dict(div=1)),('vc',0,12,['F2','C3']),('vla',0,6,['Ab3','Eb4']),('vla',6,7,['Bb3','Eb4']),('vln',0,13,['C5','G4'],dict(g=.7))],d=(.20,.30,.12),att=1.,rel=1.6); pf(12,[(0,'Bb4',3),(3,'G4',3),(6,'Bb4',3),(9,'D5',5)],.30); box(13,4,'D6',.26)
# ==== II-1. 写真のある時代(14-19): 録音がだんだん古くなる(bus old は mix で加工) ====
O=dict(bus='old')
for i,b in enumerate((14,15,16,17,18)):
    lo,ch=CH[[0,1,2,3,0][i]]; pf(b,[(0,lo,6),(1,ch,1.6,-.06),(2,ch,1.2,-.08),(4,ch,1.6,-.07),(5,ch,1.2,-.09)],.36,**O); pf(b,[(q[0],[N(q[1]),N(q[1])+12],q[2],.03) for q in A[i if i<4 else 0]],.44,**O)
    line('vsolo',b,tr(A[i if i<4 else 0],0),.46,.9,bus='old',pn=0.); st('vc',b,0,6,N(lo)+12,(.3,.38,.3),bus='old',div=1,pn=0.); st('vla',b,0,6,ch[:2],(.26,.32,.26),bus='old',div=1,pn=0.)
pf(19,[(0,'Bb4',3),(3,'G4',3)],.36,**O); pf(19,[(0,['C3','G3'],6)],.28,**O); line('vsolo',19,[(0,'Bb4',3),(3,'G4',3)],.36,.8,bus='old',pn=0.)
st('cb',19,2,24,'C2',(.02,.18,.14),att=3.,rel=2.5,div=1,leg=False); st('vc',19,4,20,['C2','G2'],(.02,.16,.12),att=3.,rel=2.5,leg=False)
# ==== II-2. 名前(20-22): 竪琴だけ ====
harp(20,['C3','G3','C4','Eb4','G4','Bb4'],0,1,.40,l=5); harp(21,['Ab2','Eb3','Ab3','C4','G4','Eb4'],0,1,.36,l=5); harp(22,['F2','C3','G3','Bb3','F4','G4'],0,1,.32,-.10,l=6); harp(20,['Bb4'],0,1,.40); harp(20,['G4'],3,1,.36); harp(21,['Bb4'],0,1,.36); harp(21,['G4'],3,1,.34)
# ==== II-3. 泥の上(23-27): 笛と太鼓 ====
FL=dict(bus='wood',div=1); st('cb',22,3,34,'C2',(.05,.22,.12),att=3.,rel=3.,div=1,leg=False); st('vc',22,4,32,['C2','G2'],(.04,.20,.12),att=3.,rel=3.,leg=False)
line('fl',23,[(1,'G4',4,.40),(6,'Bb4',3,.46),(9,'G4',3,.42),(12,'Bb4',3,.48),(15,'G4',2,.42),(17,'F4',1,.40),(18,'Eb4',5,.40)],.44,1.1,**FL,att=.16,rel=.5); line('fl',26,[(0,'C5',3,.48),(3,'Bb4',2,.44),(5,'G4',1,.40),(6,'F4',2,.38),(8,'G4',5,.34)],.42,1.1,**FL,att=.16,rel=.7); line('fl',24,[(3,'Eb4',4,.26)],.26,.8,**FL,att=.3,rel=.8,pn=.3)
[drum(b,e,v,1.12,.55) for b,e,v in ((23,0,.42),(24,0,.40),(25,0,.40),(25,3,.26),(26,0,.38),(27,0,.34))]
# ==== II-4. 眠る子(28-31): 母のハミングだけ ====
def hum(b,seq,d=.42,g=1.):
    for e,n,l in seq: sing(M,'voice',T(b,e)-.08,l*Q+.10,n,('m','m'),(d*.8,d,d*.75),g,.22,.5,3,pn=0.,width=.22,vib=16)
hum(28,[(1,'Bb3',3),(4,'G3',3)],.5,1.3); hum(29,[(1,'Bb3',3),(4,'G3',3)],.5,1.3); hum(30,[(0,'C4',2),(2,'Bb3',1),(3,'Ab3',2),(5,'F3',1)],.52,1.3); hum(31,[(0,'G3',7)],.46,1.3); st('vc',28,0,24,['Eb2','Bb2'],(.05,.18,.10),att=2.5,rel=3.,leg=False); st('vla',30,0,12,['Eb3','G3'],(.04,.15,.08),att=2.,rel=2.5,leg=False)
# ==== II-5. 火(32-35) ====
cho(32,0,14,['Bb2','F3','Bb3'],('m','u'),(.10,.34,.16),1.,att=1.6,rel=2.5,smp=.4,kind='ooh'); cho(34,0,8,['Ab2','Eb3'],('m','m'),(.18,.20,.04),.8,att=1.6,rel=3.,smp=.3,kind='ooh'); [drum(b,e,v,.88,.6) for b,e,v in ((32,0,.60),(32,3,.40),(33,0,.56),(33,3,.36),(34,0,.42),(35,0,.28))]; st('cb',32,0,22,'Bb1',(.10,.28,.04),att=1.5,rel=3.,div=1,leg=False); st('vlnT',34,0,14,['F5','C6'],(.04,.16,.03),att=2.5,rel=3.,leg=False,g=.6); [box(35,e,n,.18,pn=p) for e,n,p in ((1,'C6',-.5),(3,'F6',.5),(5,'Bb6',0))]
# ==== II-6. 灰(36-39) ====
st('cb',36,0,24,['C2'],(.06,.40,.20),att=2.5,rel=3.,div=1,leg=False); st('vc',36,0,24,['C2','G2'],(.05,.34,.14),att=2.5,rel=3.,leg=False); st('vcT',37,0,16,['Ab2','C3'],(.03,.26,.08),att=2.5,rel=3.,leg=False); sub(36,0,24,'C1',.24,att=2.); pf(36,[(0,['C1','C2'],12,.0)],.34); pf(38,[(0,['Ab0','Ab1'],12,.0)],.32); line('horn',37,[(0,'Bb3',3,.30),(3,'G3',6,.26)],.3,.9,bus='brass',att=.3,rel=1.); line('horn',38,[(3,'Bb3',3,.28),(6,'G3',6,.22)],.3,.9,bus='brass',att=.3,rel=1.2)
sub(40,0,12,'Eb1',.10,att=2.); st('cb',40,0,16,'Eb2',(.10,.10,.16),att=2.,rel=2.,div=1,leg=False)
# ==== III. 森(42-51) ====
st('vln',41,3,17,['Bb5'],(.02,.18,.22),att=2.5,rel=1.5,leg=False,g=.6); st('vc',42,0,18,['Eb2','Bb2'],(.06,.30,.34),att=2.5,rel=1.2,leg=False); st('vla',42,0,18,['G3','Eb4'],(.05,.26,.32),att=2.5,rel=1.2,leg=False); st('cb',42,0,18,'Eb2',(.05,.3,.36),att=2.,rel=1.2,div=1,leg=False)
line('fl',42,[(3,'Bb5',1.5,.34),(4.5,'G5',3,.30)],.32,.9,bus='wood',att=.08,rel=.6,pn=.35); line('horn',43,[(1,'G3',2,.32),(3,'Bb3',5,.36)],.34,1.,bus='brass',att=.25,rel=.9); line('fl',44,[(0,'Bb5',1.5,.34),(1.5,'G5',2.5,.30)],.32,.9,bus='wood',att=.08,rel=.6,pn=.35)
for i,b in enumerate(range(42,45)): harp(b,['Eb3','Bb3','Eb4','G4','Bb4','Eb5','G5','Bb5','G5','Eb5','Bb4','G4'],0,.5,.26+.03*i,.06)
HP=[['Eb3','Bb3','Eb4','G4','Bb4','G4'],['C3','G3','C4','Eb4','Bb4','Eb4'],['Ab2','Eb3','Ab3','C4','Eb4','C4'],['Bb2','F3','Bb3','D4','F4','D4'],['Ab2','Eb3','Ab3','C4','G4','C4'],['G2','D3','G3','Bb3','F4','Bb3'],['F2','C3','F3','Ab3','Eb4','Ab3'],['Eb2','Bb2','Eb3','G3','Bb3','G3']]
for i in range(8): # 主題: はじめの4小節はチェロとホルン、あとの4小節は弦の全員
    b=44+i; lo,ch=CH[i]; v=(.36,.38,.42,.44,.50,.56,.56,.50)[i]; harp(b,HP[i],0,1,.34+.02*i,l=3)
    if b>44 or 1: st('cb',b,0,6,lo if N(lo)>27 else N(lo)+12,(v-.08,v,v-.04),att=.5,rel=.6,div=1); st('vla',b,0,6,ch,(v-.14,v-.04,v-.10),att=.6,rel=.6,div=1)
    if i<4: line('vc',b,tr(A[i],-12),v+.04,1.1,div=2,rel=.4); line('horn',b,tr(A[i],-12),v-.10,.8,bus='brass',att=.2,rel=.5)
    else: line('vln',b,A[i],v,1.,div=2,rel=.4); line('vln',b,tr(A[i],12),v-.06,.7,div=2,rel=.4); line('vc',b,tr(A[i],-12),v-.04,.9,div=2,rel=.4); st('horn',b,0,6,ch[:2],(v-.2,v-.1,v-.16),att=.6,rel=.7,div=1,bus='brass'); cho(b,0,6,ch,('u','o'),(v-.24,v-.10,v-.18),.8,att=.7,rel=1.,smp=.45,kind='ooh')
    pf(b,[(0,[N(lo)+12],6)],.24+.02*i)
cym(47,3,'hit_softmall_mp',.30,dur=5.,damp=2.5)
# ==== IV. 立ち上がる → つかめない → 抱く(52-60) ====
for i,(lo,ch,m) in enumerate([('Ab1',['Ab3','C4','Eb4'],'Eb4'),('Bb1',['Bb3','D4','F4'],'F4'),('C2',['C4','Eb4','G4'],'G4')]):
    b=52+i; v=.40+.07*i; st('cb',b,0,6,N(lo)+(12 if N(lo)<28 else 0),(v,v+.06,v),div=1,att=.4); st('vc',b,0,6,[N(lo)+12,N(lo)+19],(v,v+.04,v),att=.4); st('vla',b,0,6,ch,(v-.1,v,v-.04),att=.4); line('horn',b,[(0,N(m),3,v),(3,N(m)+(4 if i<2 else 3),3,v+.05)],v,1.,bus='brass',att=.15,rel=.5); st('vln',b,0,6,[N(m)+12],(v-.1,v+.02,v),att=.5,g=.9); drum(b,0,.44+.06*i,.94,.6); harp(b,[N(z)+12*o for o in (-1,0) for z in ch],0,1,.38,l=3); pf(b,[(0,[lo,N(lo)+12],6)],.36+.03*i)
st('vc',55,0,12,['F2','C3'],(.34,.26,.12),att=.8,rel=2.); st('vla',55,0,12,['Ab3','Eb4','G4'],(.30,.24,.08),att=.8,rel=2.); st('cb',55,0,12,'F2',(.34,.24,.08),att=.8,rel=2.,div=1); line('vsolo',55,[(0,'C5',3,.42),(3,'Ab4',3,.38),(6,'Bb4',3,.36),(9,'G4',4,.30)],.36,1.,bus='solo',att=.18,rel=.9); pf(56,[(3,'G4',6)],.20)
line('vsolo',57,[(0,'Bb5',4,.26),(4,'G5',12,.18)],.2,.8,bus='solo',att=.4,rel=2.); st('vlnT',57,0,13,['Bb6'],(.10,.09,.04),att=1.5,rel=2.,leg=False,g=.5); sub(57,0,11,'F1',.06,att=2.)
S(59,[('cb',0,6,'Ab1',dict(div=1)),('vc',0,6,['Ab2','Eb3']),('vla',0,6,['C4','G4']),('vln',0,6,['Eb4','Bb4'],dict(g=.9)),('cb',6,6,'Bb1',dict(div=1)),('vc',6,6,['Bb2','F3']),('vla',6,6,['Bb3','Eb4']),('vln',6,6,['F4','Bb4'],dict(g=.9))],d=(.30,.50,.52),att=.7,rel=.9); sub(59,0,12,'Ab1',.20,att=.3); pf(59,[(0,['Ab1','Ab2','Eb3'],6,.05),(0,'Bb4',3,.05),(3,'G4',3,.02),(6,['Bb1','Bb2','F3'],6,.05),(6,'Bb4',3,.06),(9,'D5',3,.06)],.40); cho(59,0,12,['Eb4','G4','Bb4'],('m','o'),(.12,.32,.40),.9,att=1.2,rel=1.,smp=.45,kind='ooh'); roll(60,0,6,'Bb1' if 0 else 'Bb2',[(0,0),(3,.25),(6,.9)],.35)
# ==== V. 手の列(61-74) ====
def full(b,lo,ch,mel,v,k=0,choir=True,cnt=None):
    lo=N(lo)+k; ch=[N(z)+k for z in ch]; mel=tr(mel,k); lo2=lo+(12 if lo<28 else 0); st('cb',b,0,6,lo2,(v-.06,v,v-.04),div=1,att=.18,rel=.4); st('vc',b,0,6,[lo2+(0 if lo2>35 else 12),lo2+(7 if lo2>35 else 19)],(v-.08,v,v-.06),att=.2,rel=.4); line('vln',b,mel,v+.04,1.05,div=2,rel=.3); line('vln',b,tr(mel,12),v,.85,div=2,rel=.3); st('vla',b,0,6,ch,(v-.14,v-.04,v-.1),att=.25,rel=.4)
    line('horn',b,cnt if cnt else tr(mel,-12),v-.02,1.05,bus='brass',div=2,att=.12,rel=.35); st('tbn',b,0,6,ch[:2],(v-.22,v-.1,v-.16),att=.25,rel=.45,div=1,bus='brass',g=.8); st('tuba',b,0,6,lo2,(v-.2,v-.1,v-.16),att=.25,rel=.4,div=1,bus='brass',g=.8)
    if choir: cho(b,0,6,ch+[ch[0]+12],('u','a'),(v-.18,v-.02,v-.1),1.,att=.35,rel=.7,smp=.5)
    harp(b,[lo2+12]+ch+[ch[0]+12,ch[1]+12]+([ch[2]+12] if len(ch)>2 else []),0,.75,.44,.1,l=3); timp(b,0,lo2+(12 if lo2<40 else 0),min(1,v+.12),.9); timp(b,3,lo2+(12 if lo2<40 else 0),v-.16,.7); drum(b,0,min(1,v+.14),1.,.7); pf(b,[(0,[lo,lo+12],6,.06)]+[(e,ch,1.4,-.1) for e in (1,2,4,5)],v)
VV=[.56,.58,.62,.66,.68,.72,.76,.72]
for i in range(8): full(61+i,*CH[i],A[i],VV[i],choir=i>1)
cym(60,0,'hit_softmall_roll2_cresc',.45,dur=5.,damp=2.5)
B2=[[(0,'Eb5',3),(3,'G5',3)],[(0,'F5',2),(2,'Eb5',1),(3,'D5',2),(5,'Bb4',1)],[(0,'G5',3),(3,'Bb5',3)],[(0,'Ab5',2),(2,'G5',1),(3,'F5',2),(5,'Eb5',1)],[(0,'G5',6)],[(0,'G5',6)]]
C2=[('Ab1',['Ab3','C4','Eb4','G4']),('Bb1',['Bb3','D4','F4']),('C2',['C4','Eb4','G4']),('Ab1',['Ab3','C4','Eb4']),('Eb2',['Bb3','Eb4','G4']),('Eb2',['Bb3','Eb4','G4'])]
for i in range(5): full(69+i,*C2[i],tr(B2[i],-12 if 0 else 0),[.78,.80,.86,.88,.92][i],k=2,cnt=tr([[(0,'C4',3),(3,'Eb4',3)],[(0,'D4',3),(3,'F4',3)],[(0,'Eb4',2),(2,'F4',1),(3,'G4',3)],[(0,'C4',2),(2,'Eb4',1),(3,'F4',3)],[(0,'Bb3',2),(2,'Eb4',1),(3,'G4',3)]][i],2))
roll(68,0,6,'C3',[(0,.1),(6,1)],.5); roll(71,0,12,'C3',[(0,.2),(12,1)],.4); cym(61,0,'hit_softmall_f',.45,dur=6.,damp=2.5); cym(68,0,'hit_softmall_roll2_cresc',.6,dur=5.,damp=2.5); cym(69,0,'hit_softmall_ff',.55,dur=6.,damp=2.5); cym(73,0,'hit_softmall_ff',.6,dur=7.,damp=2.5)
st('vln',74,0,7,['A5','C6'],(.80,.62,.34),att=.1,rel=2.6); st('vla',74,0,7,['F4','A4','C4'],(.74,.56,.30),att=.1,rel=2.6); st('vc',74,0,7,['F2','C3'],(.80,.60,.36),att=.1,rel=2.8); st('cb',74,0,7,'F2',(.8,.6,.34),att=.1,rel=2.8,div=1); cho(74,0,7,['F4','A4','C5'],('a','u'),(.72,.52,.22),1.,att=.2,rel=2.8,smp=.5); st('horn',74,0,6,['F3','C4'],(.66,.5,.26),bus='brass',att=.1,rel=2.2); timp(74,0,'F3',.9)
# ==== VI. HOLD ON(75-84) ヘ長調 ====
st('vc',75,0,30,['F2','C3'],(.24,.18,.20),att=2.,rel=3.,leg=False); st('vla',75,3,27,['A3','E4'],(.10,.16,.16),att=2.5,rel=3.,leg=False); sub(75,0,30,'F1',.08,att=2.)
pf(76,[(0,'C5',3),(3,'A4',9)],.30); pf(77,[(3,['D3','A3'],9,-.06)],.28); pf(78,[(0,'C5',3),(3,'A4',9)],.32); pf(78,[(0,['Bb2','F3'],9,-.06)],.30); [box(78,e,n,.30) for e,n in ((0,'C6'),(3,'A5'))]
# 「Hold on.」(79小節目): 二つの音
S(79,[('cb',0,18,'Bb1',dict(div=1)),('vc',0,18,['Bb2','F3']),('vla',0,18,['D4','A3']),('vln',0,18,['F4','A4','C5'],dict(g=.85))],d=(.12,.40,.18),att=1.2,rel=2.8); pf(79,[(0,['Bb1','Bb2','F3'],12,.0),(0,'C5',3,.10),(3,'A4',9,.08)],.34); [box(79,e,n,.42) for e,n in ((0,'C6'),(3,'A5'))]; cho(79,0,16,['F4','A4','D5'],('m','u'),(.05,.24,.08),.8,att=1.6,rel=3.,smp=.4,kind='ooh')
pf(81,[(3,'D5',2),(5,'C5',1)],.26); S(82,[('cb',0,14,'F2',dict(div=1)),('vc',0,14,['F2','C3']),('vla',0,14,['A3','C4']),('vln',0,14,['F4','A4'],dict(g=.8))],d=(.12,.30,.02),att=1.,rel=3.); pf(82,[(0,['F2','C3','A3'],14,.0),(0,'A4',14,.05)],.30); box(82,0,'A5',.34); box(83,0,'C6',.20); box(83,3,'A5',.18)
D=E.BD+'stems.npz'; np.savez(D,**M.bus); print('音',M.count,'秒 %.0f'%(time.time()-t0),{k:round(float(np.abs(v).max()),2) for k,v in M.bus.items()})
