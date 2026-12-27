"""2Dの場面: 目のアップ、タイトル、3択"""
import skia,math; from comp import *
FT={k:skia.Typeface.MakeFromFile(R0+f'fonts/{k}.ttf') for k in ('anton','bc6','bc7','lg')}
def surf(W,H): return skia.Surface(W,H)
def arr(s): return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].astype(np.float32)/255
def lin_(a): return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32)
def pt(c,a=1.,st=0,blur=0,mode=None,sh=None):
    p=skia.Paint(AntiAlias=True,Color=skia.Color(*[int(v) for v in c],int(255*a)))
    if st: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(st); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if mode: p.setBlendMode(mode)
    if sh: p.setShader(sh)
    return p
def C(*c): return skia.Color(*[int(v) for v in c])
def lgr(a,b,cs,ps=None): return skia.GradientShader.MakeLinear(points=[a,b],colors=[C(*c) for c in cs],positions=ps)
def rgr(c,r,cs,ps=None): return skia.GradientShader.MakeRadial(center=c,radius=r,colors=[C(*c_) for c_ in cs],positions=ps)
def bez(a,b,c,d,n=60): u=np.linspace(0,1,n)[:,None]; a,b,c,d=[np.array(q,float) for q in (a,b,c,d)]; return a*(1-u)**3+3*b*u*(1-u)**2+3*c*u*u*(1-u)+d*u**3
def poly(P,close=True): p=skia.Path(); p.moveTo(*map(float,P[0])); [p.lineTo(*map(float,q)) for q in P[1:]]; close and p.close(); return p
def spike(c,a,b,w,bend,paint): # 先の細い線
    a,b=np.array(a,float),np.array(b,float); d=b-a; n=np.array([-d[1],d[0]])/np.linalg.norm(d); u=np.linspace(0,1,26)[:,None]; P=a+d*u+n*bend*np.sin(np.pi*u); r=w*(1-u)**.8*(.55+.45*np.minimum(1,u*5)); c.drawPath(poly(np.r_[P+n*r,(P-n*r)[::-1]]),paint)
def dots(c,W,H,fn,col,a,step=15,ang=.5): # 網点
    p=pt(col,a); ca,sa=math.cos(ang),math.sin(ang)
    for i in range(-int(W/step),int(2*W/step)):
        for j in range(-int(W/step),int(2*H/step)):
            x=(i*ca-j*sa)*step+W*.1; y=(i*sa+j*ca)*step
            if -10<x<W+10 and -10<y<H+10:
                r=fn(x,y)
                if r>.06: c.drawCircle(x,y,min(r,.72)*step,p)
_dc={}
def eye(t,var,W): # var 'A': 夕方の駅  'B': 夜の部屋
    s=surf(1080,1920); c=s.getCanvas(); c.translate(-440,440); r=np.random.default_rng(int(t*12)%3); j=lambda k=2.: r.normal(0,k,2); A=var=='A'; op=(.62+.50*ss(.10,.30,t)) if A else (.80+.34*ss(.25,.45,t)); pu=1-.52*ss(.18,.42,t) if A else .95-.45*ss(.3,.6,t); sh=np.array([math.sin(t*61)*3,math.cos(t*53)*2])*ss(.25,.5,t)
    sk1,sk2,shd,ln=((222,134,84),(188,92,62),(108,44,66),(38,14,26)) if A else ((206,132,92),(150,82,64),(44,34,72),(20,12,26)); rimc=(255,190,96) if A else (255,186,120)
    c.drawRect(skia.Rect.MakeLTRB(0,-450,1920,1500),pt((0,0,0),sh=lgr((1560,-300),(520,1480),[sk1,sk1,sk2],[0,.35,1])))
    I=np.array([540,628.])+sh; O=np.array([1420,560.])+sh; u1=np.array([740,628-330*op])+sh; u2=np.array([1130,560-318*op])+sh; l1=np.array([800,628+128*op])+sh; l2=np.array([1210,560+190*op])+sh; up=bez(I,u1,u2,O); lo=bez(O,l2,l1,I); E=poly(np.r_[up,lo[1:]])
    # 影(鼻の側と眉の下)
    c.drawPath(poly(np.r_[[(0,-450),(640,-450)],bez((640,-450),(700,-150),(560,210),(470,430)),bez((470,430),(430,560),(330,660),(470,1080)),bez((470,1080),(560,1230),(620,1360),(600,1500)),[(0,1500)]]),pt(shd,.80)); br=up+np.array([0,-1])*(np.interp(np.linspace(0,1,60),[0,.3,.7,1],[26,120,130,70])[:,None]); c.drawPath(poly(np.r_[up,br[::-1]]),pt(shd,.55)); c.drawPath(poly(np.r_[lo[::-1],lo+np.array([0,1])*(26*np.sin(np.linspace(0,np.pi,60)))[:,None]]),pt(shd,.42))
    k=('d',var)
    if k not in _dc: q=surf(1920,1960); qc=q.getCanvas(); qc.clear(0); dots(qc,1920,1960,lambda x,Y: (lambda y: .62*max(0,1-abs(x-(470+.10*(y-430)))/210)*(1 if x>400 else 0)+.45*max(0,1-abs(y-(880+.1*x*.3))/150)*max(0,(x-700)/1200)+.70*max(0,(y-1010-.25*(1500-x))/520))(Y-450),shd,.75,13); _dc[k]=q.makeImageSnapshot()
    c.drawImage(_dc[k],0,-450); [c.drawLine(560+i*34,850+i*4+j()[0],600+i*34,800+i*3,pt(ln,.45,3)) for i in range(9)]
    c.drawPath(E,pt((0,0,0),sh=lgr((0,330),(0,760),[(150,96,100),(244,216,190),(250,228,204)] if A else [(70,58,96),(196,176,176),(224,200,184)],[0,.42,1])))
    c.save(); c.clipPath(E,True); ic=np.array([1000,560-30*(op-.8)])+sh*1.6; R=214.; c.drawCircle(*ic,R+7,pt((14,10,18))); c.drawCircle(*ic,R,pt((0,0,0),sh=rgr(tuple(ic),R,[(236,170,74),(196,112,44),(30,96,98),(12,40,52)] if A else [(214,150,78),(120,84,66),(22,74,92),(8,24,40)],[0,.36,.66,1])))
    rr=np.random.default_rng(5)
    for a in np.linspace(0,2*np.pi,120,endpoint=False): a+=rr.normal(0,.02); x0=rr.uniform(.42,.6); x1=rr.uniform(.72,.98); d=np.array([math.cos(a),math.sin(a)]); q=ic+d*R*x0; w=ic+d*R*x1; c.drawLine(*map(float,q),*map(float,w),pt((255,206,120) if rr.random()<.45 else (8,20,28),.32,rr.uniform(1.5,4.5)))
    c.drawCircle(*ic,96*pu,pt((6,3,10))); c.drawCircle(*ic,96*pu+5,pt((20,10,20),.6,6))
    if A: # 映りこみ: 夕日と、帽子の男と、その影
        q=ic+[34,-34]; c.save(); c.clipPath(skia.Path().addOval(skia.Rect.MakeLTRB(q[0]-128,q[1]-108,q[0]+128,q[1]+128)),True); c.drawRect(skia.Rect.MakeLTRB(q[0]-140,q[1]-120,q[0]+140,q[1]+34),pt((255,120,44),.60)); c.drawCircle(float(q[0]+40),float(q[1]-6),40,pt((255,236,176))); c.drawRect(skia.Rect.MakeLTRB(q[0]-140,q[1]+34,q[0]+140,q[1]+140),pt((226,112,50),.66)); bk=pt((16,6,18)); x,y=q[0]-14,q[1]+36
        c.drawPath(poly([(x-13,y),(x-17,y-46),(x-11,y-60),(x+11,y-60),(x+17,y-46),(x+13,y)]),bk); c.drawCircle(float(x),float(y-69),9.5,bk); c.drawRect(skia.Rect.MakeLTRB(x-20,y-77,x+20,y-73),bk); c.drawRect(skia.Rect.MakeLTRB(x-10,y-88,x+10,y-74),bk); c.drawPath(poly([(x-13,y),(x+13,y),(x+30,y+66),(x+12,y+92),(x-22,y+92),(x-34,y+66)]),bk); o=ss(.45,.6,t); c.drawPath(poly([(x-19,y+72),(x-5,y+72+8*o),(x-6,y+78)]),pt((255,255,255),o)); c.drawPath(poly([(x+13,y+72),(x-1,y+72+8*o),(x+0,y+78)]),pt((255,255,255),o)); c.restore()
    else:
        o=ss(.05,.22,t); D=96; 
        for bl,al in ((22,.8),(7,.8),(0,1.)):
            for g in (-1,1): e0=ic+[g*D*.98,-52]; e1=ic+[g*D*.10,-2]; u=np.linspace(0,1,20)[:,None]; T=e0*(1-u)+e1*u; f=np.sin(np.pi*u**.8); c.drawPath(poly(np.r_[T-[0,1]*f*20*o,(T+[0,1]*f*26*o)[::-1]]),pt((150,90,255) if bl else (255,250,244),al*o,blur=bl))
    c.drawPath(poly(np.r_[up,(up+np.array([0,1])*(np.interp(np.linspace(0,1,60),[0,.3,.7,1],[14,66,70,30])[:,None]))[::-1]]),pt(shd,.62)); c.restore()
    if A: c.drawOval(skia.Rect.MakeXYWH(ic[0]-104,ic[1]-116,52,40),pt((255,250,238),.95)); 
    else: c.drawOval(skia.Rect.MakeXYWH(ic[0]-140,ic[1]-118,46,34),pt((255,226,180),.9))
    c.drawOval(skia.Rect.MakeXYWH(ic[0]+84,ic[1]+92,24,16),pt((255,240,220),.65))
    w=np.interp(np.linspace(0,1,60),[0,.12,.5,.82,1],[4,20,38,34,10])[:,None]; n=np.array([-.10,-1.]); c.drawPath(poly(np.r_[up+[0,7],(up+n*w)[::-1]]),pt(ln)); 
    for u in np.linspace(.50,.985,11): q=up[int(u*59)]; l=34+66*(u-.4); spike(c,q+[0,-14],q+[l*1.05,-l*(1.25-u*.62)]+j(1.5),13,-9,pt(ln))
    cr=up+np.array([0,-1])*(np.interp(np.linspace(0,1,60),[0,.3,.7,1],[40,86,88,52])[:,None])+j(1.); w=(5*np.sin(np.linspace(.2,np.pi-.1,60)))[:,None]; c.drawPath(poly(np.r_[cr-[0,1]*w,(cr+[0,1]*w)[::-1]]),pt(ln,.85)); w=np.interp(np.linspace(0,1,60),[0,.3,.7,1],[12,8,3,2])[:,None]; c.drawPath(poly(np.r_[lo,(lo+[0,1]*w)[::-1]]),pt(ln,.9)); c.drawPath(poly((lo+[0,-7])[6:50],False),pt((255,232,214),.55,4)); c.drawPath(poly(np.r_[bez((520,612),(500,622),(490,640),(470,650))+sh,bez((470,650),(500,664),(530,650),(556,632))+sh]),pt((150,60,60) if A else (90,44,66)))
    # 眉と髪
    b0=-46*ss(.1,.35,t); r2=np.random.default_rng(8); bu=np.linspace(0,1,50); bx_=np.c_[600+880*bu,268-92*np.sin(bu*2.3)+60*bu*bu+b0+10]; bw=(np.interp(bu,[0,.06,.3,.7,1],[8,34,44,28,3]))[:,None]; c.drawPath(poly(np.r_[bx_-[0,.55]*bw,(bx_+[0,.75]*bw)[::-1]]),pt(ln))
    for u in np.linspace(0,1,64): a=np.array([600+850*u,268-92*math.sin(u*2.3)+60*u*u+b0]); th=48*(1-u)**.55*(.5+.5*min(1,u*7))+9; q=a+[r2.uniform(-9,9),th*r2.uniform(-.6,.9)]; spike(c,q,q+[96,-34+96*u+r2.normal(0,9)],11,-5,pt(ln if r2.random()<.7 else tuple(np.minimum(np.array(ln)*1.6+10,255))))
    hc=(30,20,36) if A else (24,18,38); r3=np.random.default_rng(12); sw=math.sin(t*3.)*9
    for i,(x,L_,w,bd) in enumerate([(90,900,96,60),(300,760,88,90),(500,560,74,-50),(700,430,66,60),(930,330,60,-40),(1180,300,62,46),(1400,420,72,-60),(1620,640,86,-90),(1830,860,100,-70)]): a=(x+(x-960)*.16,-800); w=w*1.36; b=(x+(960-x)*.10+sw+r3.uniform(-40,40),L_); spike(c,a,b,w,bd,pt(hc)); spike(c,(a[0]+w*.42,a[1]),(b[0]+4,b[1]-30),7 if x>500 else 4,bd,pt(rimc,.9 if x>400 else .35))
    if not A: y=700+60*t; c.drawPath(poly(np.r_[bez((1432,y-40),(1414,y),(1410,y+26),(1432,y+28)),bez((1432,y+28),(1454,y+26),(1450,y),(1432,y-40))]),pt((255,226,196),.75))
    a=lin_(arr(s)); return cv2.resize(a,(W,W*16//9),interpolation=cv2.INTER_AREA) if W!=1080 else a
def tx(c,s,x,y,sz,f,paint,sp=0.,al='c'): # 字間を空けた文字
    F=skia.Font(FT[f],sz); w=[F.measureText(ch) for ch in s]; T=sum(w)+sp*(len(s)-1); X=x-T/2 if al=='c' else x
    for ch,a in zip(s,w): c.drawString(ch,X,y,F,paint); X+=a+sp
    return T
def _ln(txt,w): F=skia.Font(FT['anton'],100); z=100*w/F.measureText(txt); F=skia.Font(FT['anton'],z); return F,F.getMetrics().fCapHeight
def _gb(F,txt,i): x=F.measureText(txt[:i]) if i else 0; b=F.getPath(F.textToGlyphs(txt[i])[0]).getBounds(); return x+b.left(),x+b.right()
def title(t,W): # 縦長: 2段の題名と、手前へのびる影
    s=surf(1080,1920); c=s.getCanvas(); hy=1090; X0,TW=92,896; c.drawRect(skia.Rect.MakeWH(1080,1920),pt((0,0,0),sh=lgr((0,0),(0,hy),[(74,14,48),(196,44,34),(250,128,40)],[0,.5,1]))); c.drawCircle(540,712,424,pt((255,206,112))); c.drawCircle(540,712,424,pt((255,240,190),.8,blur=60)); c.drawRect(skia.Rect.MakeLTRB(0,hy,1080,1920),pt((0,0,0),sh=lgr((0,hy),(0,1920),[(240,132,52),(168,54,44),(80,18,44)],[0,.5,1])))
    if 't' not in _dc: q=surf(1080,1920); qc=q.getCanvas(); qc.clear(0); dots(qc,1080,1920,lambda x,y: (.72*max(0,1-y/640) if y<hy else .62*max(0,(y-1240)/620)),(52,8,44),.55,18); _dc['t']=q.makeImageSnapshot()
    c.drawImage(_dc['t'],0,0); c.drawRect(skia.Rect.MakeLTRB(410,hy,670,1920),pt((255,214,130),.45,blur=40))
    e=lambda a,b: 1-(1-np.clip((t-a)/(b-a),0,1))**4; X1=-1500*(1-e(.10,.62)); X2=-1500*(1-e(.86,1.30)); F1,h1=_ln('IT MOVES',TW); F2,h2=_ln('FIRST',TW); gap=36; T=h1+h2+gap; ink=pt((16,6,20)); wob=math.sin(t*5)*10*(1-ss(.6,1.4,t))
    src=[skia.Point(X0,hy),skia.Point(X0+TW,hy),skia.Point(X0+TW,hy-T),skia.Point(X0,hy-T)]; dst=[skia.Point(X0+X1,hy),skia.Point(X0+TW+X1,hy),skia.Point(1500+X1*1.25+wob*3,1880),skia.Point(-420+X1*1.25+wob*3,1880)]; M=skia.Matrix(); M.setPolyToPoly(src,dst); c.save(); c.concat(M); P_=pt((34,6,44),.96); c.drawString('FIRST',X0,hy,F2,P_); c.drawString('IT MOVES',X0,hy-h2-gap,F1,P_); c.restore()
    c.save(); c.translate(X2,0); c.drawString('FIRST',X0,hy,F2,ink); c.drawString('IT MOVES',X0,hy-h2-gap,F1,ink); c.restore()
    if t>1.25: tx(c,'EPISODE 1',540,244,82,'bc7',pt((255,222,160),float(ss(1.35,1.65,t))),26)
    a=lin_(arr(s)); H=W*16//9; a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA) if W!=1080 else a; o=ss(1.95,2.15,t)*(1-ss(2.72,2.78,t)*ss(2.90,2.84,t)); q=W/1080
    if t>1.9: i0,i1=_gb(F2,'FIRST',1); r0,_=_gb(F2,'FIRST',2); P=lambda x,y: np.array([M.mapXY(x,y).x(),M.mapXY(x,y).y()])*q; a=eyes(a,P(X0+(i0+i1)/2,hy-h2*.62),P(X0+r0+(i1-i0)/2,hy-h2*.62),o,q*1.2,wd=1.15)
    d=noise(W,H,60*q,60*q,70+int(t*12)%5)*2.2*q; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); return cv2.remap(a,xx+d,yy+np.roll(d,40,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*1.15
_sl={}
def sil(n):
    if n not in _sl: d=np.load(R0+f'silv/{n}.npz'); _sl[n]={k:np.nan_to_num(d[k].astype(np.float32)) for k in d.files}
    return _sl[n]
def edge(a): x=cv2.Sobel(a,cv2.CV_32F,1,0,ksize=3); y=cv2.Sobel(a,cv2.CV_32F,0,1,ksize=3); r=x*x+y*y; return np.sqrt(r.sum(2) if r.ndim==3 else r)/4
SC_=SILC
def _pc(p,cl,ct,lens,W=760,H=480):
    cl,ct,p=np.array(cl),np.array(ct),np.array(p); f=ct-cl; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); d=p-cl; k=lens/36*max(W,H); z=d@f; return np.array([W/2+k*(d@r)/z,H/2-k*(d@u)/z])
EC=[_pc(q,*SC_['C']) for q in np.load(R0+'silv/eyeC.npy')[:2]]; EC=sorted(EC,key=lambda q:q[0])
PWD,PHT=1080,400 # 1枚の絵の大きさ(まわりに余白)
FX_=dict(A=(700,206),B=(770,214),C=(812,204)) # 人物の絵の中心を置く場所
def panel(n,t,on):
    d=sil(n); W,H=PWD,PHT; ox,oy=FX_[n]; z_,tx_,ty_=(.80,876-.80*505.2,140-.80*169.9) if n=='C' else (1.,ox-380,oy-240); Z=np.float32([[z_,0,tx_],[0,z_,ty_]]); d={k:cv2.warpAffine(v,Z,(W,H),flags=cv2.INTER_LINEAR) for k,v in d.items()}; m=d['m']; N=d['N']; A=d['A']/np.maximum(m,.25)[...,None]; s=surf(W,H); c=s.getCanvas(); fl=1-.16*(math.sin(t*37)>.93); HX=lambda x,y: (x*z_+tx_,y*z_+ty_)
    if n=='A':
        hx,hy=HX(*HA); sw=math.sin(t*2.1)*.05; bx,by=hx+118+sw*40,78; c.drawRect(skia.Rect.MakeWH(W,H),pt((0,0,0),sh=rgr((bx,by),820,[(255,190,88),(214,104,38),(92,30,36),(40,12,30)],[0,.24,.62,1]))); c.drawPath(poly([(bx-40,by+20),(bx+40,by+20),(bx+330,H),(bx-480,H)]),pt((255,206,110),.20)); c.drawLine(bx-4,-10,bx,by-40,pt((20,8,16),1,7)); c.drawRect(skia.Rect.MakeLTRB(bx-17,by-54,bx+17,by-16),pt((20,8,16))); c.drawCircle(bx,by+18,50,pt((255,236,170),.9,blur=26)); c.drawCircle(bx,by+18,38,pt((255,248,220))); c.drawPath(poly(bez((bx-14,by-34),(bx-50,by-24),(hx+30,by-20),(hx,hy)),False),pt((20,8,16),1,5)); c.drawLine(hx,hy,hx+4,hy+64,pt((20,8,16),1,5)); c.drawCircle(hx+4,hy+70,9,pt((20,8,16)))
    elif n=='B': c.drawRect(skia.Rect.MakeWH(W,H),pt((26,6,14))); c.drawRect(skia.Rect.MakeLTRB(548,-20,978,H+20),pt((0,0,0),sh=lgr((0,0),(0,H),[(255,92,54),(228,40,42),(170,20,38)]))); c.drawRect(skia.Rect.MakeLTRB(548,-20,978,H+20),pt((255,120,70),.6,16,blur=9)); c.drawPath(poly([(548,-20),(440,-60),(440,H+60),(548,H+20)]),pt((58,14,24))); c.drawCircle(464,150,10,pt((255,150,90)))
    else: c.drawRect(skia.Rect.MakeWH(W,H),pt((0,0,0),sh=rgr((880,170),640,[(150,92,214),(86,44,150),(34,16,70),(14,8,32)],[0,.34,.72,1])))
    bg=lin_(arr(s)); li=ss(.05,.12,d['K']/3.)
    if n=='A': col=A*(np.array((.19,.095,.10))+np.array((1.35,.72,.30))*li[...,None])
    elif n=='B': col=np.tile(np.array((.010,.003,.007),np.float32),(H,W,1))+np.array((.9,.12,.08))*(ss(.55,.8,np.abs(N[...,0]))*.35)[...,None]
    else: st=int(t*12); ik=noise(W,H,150,34,60+(st//2)%6); col=np.tile(np.array((.010,.005,.022),np.float32),(H,W,1))+(ss(.05,.32,ik)*.030)[...,None]*np.array((.55,.25,1.))+np.array((.30,.10,.75))*(ss(.60,.80,1-np.abs(N[...,1]))*.22)[...,None]
    e=np.maximum(ss(.35,.8,edge(gb(N*m[...,None],.7))),ss(.1,.4,edge(m)))*(.85 if n!='B' else .3); col=col*(1-e[...,None])+np.array((.012,.004,.012))*e[...,None]; im=bg*(1-m[...,None])+col*m[...,None]
    if n=='C': dd=9; l=m; im=im+(np.clip(np.roll(l,dd,1)-l,0,1)[...,None]*np.array((.95,.04,.42))+np.clip(np.roll(l,-dd,1)-l,0,1)[...,None]*np.array((.03,.42,.95)))*.8; bl=1-ss(.0,.05,(t*1. % 3.1))*ss(.16,.10,(t*1. % 3.1)); im=eyes(im.astype(np.float32),HX(*EC[0]),HX(*EC[1]),.25+.75*bl,.90,wd=.95)
    x=np.arange(W,dtype=np.float32); im=im*(1-.90*(ss(770,570,x) if n=="C" else ss(730,430,x)))[None,:,None] # 文字の側を暗く
    return (im*(.10+.90*on)*fl).astype(np.float32)
_m=sil('A')['m']>.5; _x=int(np.where(_m.any(0))[0][-1]); HA=(_x-14,float(np.where(_m[:,_x-10])[0].mean())+4); EYC=((444.,214.),(636.,214.))
def choice(t,W): # 10秒。縦に3つ並べる(下の約400は、アプリの文字がかぶるので空けておく)
    H,W0=1920,1080; T0=dict(A=2.0,B=3.5,C=5.0); al=ss(6.7,7.0,t); im=np.zeros((H,W0,3),np.float32)+np.array((.006,.003,.012),np.float32); n1=noise(W0+320,H,700,260,80); im=im+(ss(.0,.5,n1[:,int(t*22):int(t*22)+W0])*.012)[...,None]*np.array((.6,.3,1.)); op=ss(.15,.45,t)*(1-.35*al); bk=(t%2.9); op=op*(1-ss(0,.05,bk-2.6)*ss(.16,.10,bk-2.6)); dy=5*math.sin(t*1.3); im=eyes(im.astype(np.float32),(EYC[0][0],EYC[0][1]+dy),(EYC[1][0],EYC[1][1]+dy),op*.9,1.15,wd=.80,glow=1.25)
    s=surf(W0,H); c=s.getCanvas(); c.clear(0); kn=max([math.exp(-(t-k)*16) if t>=k else 0 for k in (9.20,9.50,9.80)])
    for i,n in enumerate('ABC'):
        a0=T0[n]; on=ss(a0-.03,a0+.10,t); cur=on*(1-ss(a0+1.5,a0+1.8,t)) if n!='C' else on*(1-ss(6.3,6.6,t)); lv=on*(.42+.58*max(cur,al)); z=1+.05*(1-ss(a0,a0+.30,t))*on+.010*math.sin(t*1.4+i); p=panel(n,t,lv); x0,w,h,g=58,964,322,14; y0=338+i*356; sx=math.sin(t*90)*12*kn if n=='B' else 0
        Q=cv2.warpAffine(p,np.float32([[z,0,540+sx-z*540],[0,z,y0+h/2-z*200]]),(W0,H),flags=cv2.INTER_LINEAR); P=[(x0+g,y0),(x0+w+g,y0),(x0+w-g,y0+h),(x0-g,y0+h)]; k=np.zeros((H,W0),np.uint8); cv2.fillPoly(k,[np.round(np.array(P)*16).astype(np.int32)],255,cv2.LINE_AA,4); k=(k/255.).astype(np.float32)[...,None]; im=im*(1-k)+Q*k
        o=on; col={'A':(255,206,120),'B':(255,120,96),'C':(196,160,255)}[n]; c.drawPath(poly(P),pt(col,(.25+.75*max(cur,al))*o,6)); br=.55+.45*max(cur,al); tx(c,n,x0+58,y0+168,170,'anton',pt((255,250,240),o*(.7+.3*max(cur,al))),0,'l'); lab={'A':'KILL THE LIGHT','B':'OPEN THE DOOR','C':'TRUST THE SHADOW'}[n]; tx(c,lab,x0+54,y0+276,79,'lg',pt((255,250,240),o*br),3,'l')
    b=float(ss(6.6,6.85,t))
    if b>0: tx(c,'COMMENT  A,  B  OR  C',540,1476,81,'bc7',pt((255,250,240),b),9); tx(c,'YOUR CHOICE BECOMES EPISODE 2',540,1544,47,'bc6',pt((206,192,226),b),9)
    q=s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)/255; a_=q[...,3:]; im=im*(1-a_)+lin_(q[...,:3])*a_*1.05; return cv2.resize(im.astype(np.float32),(W,W*16//9),interpolation=cv2.INTER_AREA) if W!=1080 else im.astype(np.float32)
TR=[] # 窓の光は長くぼかして帯にする(速い点滅を避けるため)
def train(im,t,q): # 目の前を横切る電車
    H,W=im.shape[:2]
    if not TR:
        r=np.random.default_rng(3); L=5200; s=surf(L,700); c=s.getCanvas(); c.clear(0); c.drawRect(skia.Rect.MakeLTRB(0,20,L,690),pt((26,14,26))); c.drawRect(skia.Rect.MakeLTRB(0,470,L,520),pt((190,60,40)))
        for k in range(4):
            x0=k*1300; c.drawRect(skia.Rect.MakeLTRB(x0-14,20,x0+14,690),pt((6,3,8)))
            for i in range(5): x=x0+90+i*238; dr=i==2; c.drawRoundRect(skia.Rect.MakeLTRB(x,130,x+(120 if dr else 176),660 if dr else 390),14,14,pt((70,34,44) if dr else (255,214,140))); dr and c.drawRoundRect(skia.Rect.MakeLTRB(x+18,150,x+102,390),10,10,pt((255,214,140)))
        a=lin_(arr(s)); al=np.zeros((700,L),np.float32); al[20:690]=1; TR.append((cv2.blur(cv2.blur(a,(650,1)),(220,1))*.86+cv2.blur(a,(61,1))*.14)*1.45)
    x=(t*9600-300)*q; w=int(5200*q*2.2); h=int(700*q*2.2); T=cv2.resize(TR[0],(w,h)); X=int(W-x); y=int(H*.02); a=max(0,X); b=min(W,X+w); out=im.copy()
    if b>a: y1=min(H,y+h); out[y:y1,a:b]=T[:y1-y,a-X:b-X]; out[y1:,a:b]*=.05
    return out
