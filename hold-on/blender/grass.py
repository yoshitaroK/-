"""草原: 逆光で金色に透ける草、地面、遠くのアカシア(すべて計算で作った形)"""
from sc_line import *
def blade(N,seed,hm=.40,hs=.11,w=.0036,R=.55): # 1区画ぶんの草(葉は先の細い帯、一部は穂)
    r=np.random.default_rng(seed); a=r.uniform(0,6.283,N); q=R*np.sqrt(r.random(N)); c=np.round(q/.11)*.11*.5+q*.5; x0=c*np.cos(a)+r.normal(0,.012,N); y0=c*np.sin(a)+r.normal(0,.012,N); h=np.clip(r.normal(hm,hs,N),.08,.95); lean=r.uniform(0,6.283,N); m=np.abs(r.normal(.22,.16,N)); tw=r.uniform(0,3.1416,N); n=7; u=np.linspace(0,1,n); W=w*r.uniform(.6,1.3,N); ear=r.random(N)<.16; h=np.where(ear,h*1.28,h); m=np.where(ear,m*.6,m); V=[];C=[]
    for k in u:
        b=m*k**2*h+.10*k**2*h; px=x0+np.cos(lean)*b+.10*k**2*h; py=y0+np.sin(lean)*b; pz=h*(k-.18*m*k**3); wd=W*np.where(ear,np.where(k>.74,1.9*np.sin(np.clip((k-.74)/.26,0,1)*np.pi)**.7+.12,.42),(1-k**1.6)*1.+.02); dx,dy=np.cos(tw)*wd,np.sin(tw)*wd; V+=[np.stack([px-dx,py-dy,pz],-1),np.stack([px+dx,py+dy,pz],-1)]; g=r.uniform(.75,1.2,(N,1)) if k==0 else g; base=np.array([.20,.17,.065])*(1-k)+np.array([.42,.31,.13])*k; C+=[g*base]*2
    V=np.stack(V,1); C=np.stack(C,1); o=np.arange(N)[:,None,None]*(2*n); f=np.array([[2*i,2*i+1,2*i+3,2*i+2] for i in range(n-1)])[None]; return V.reshape(-1,3),(o+f).reshape(-1,4),C.reshape(-1,3)
def straw():
    def f(nt,n,b,L): A=attr(n,'C').outputs['Color']; d=n.new('ShaderNodeBsdfDiffuse'); t=n.new('ShaderNodeBsdfTranslucent'); L(A,d.inputs[0]); L(A,t.inputs[0]); m=n.new('ShaderNodeMixShader'); m.inputs[0].default_value=.58; L(d.outputs[0],m.inputs[1]); L(t.outputs[0],m.inputs[2]); L(m.outputs[0],n['Material Output'].inputs[0])
    return mat('straw',f)
def inst(o,loc,rot,sc): p=o.copy(); bpy.context.collection.objects.link(p); p.location=loc; p.rotation_euler=(0,0,rot); p.scale=sc; return p
def acacia(seed): # 傘のような形の木
    r=np.random.default_rng(seed); V,F=[],[]; k=0; H=r.uniform(5.5,7.5)
    def tube(P,R):
        nonlocal k; P=np.array(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; X=np.cross(T,[.3,1,.1]); X/=np.linalg.norm(X,axis=1,keepdims=True); Y=np.cross(T,X); a=np.linspace(0,6.283,7)[:-1]; v=(P[:,None]+np.asarray(R)[:,None,None]*(np.cos(a)[None,:,None]*X[:,None]+np.sin(a)[None,:,None]*Y[:,None])).reshape(-1,3); q=np.arange(len(P)*6).reshape(len(P),6)+k; V.append(v); F.append(np.stack([q[:-1],np.roll(q,-1,1)[:-1],np.roll(q,-1,1)[1:],q[1:]],-1).reshape(-1,4)); k+=len(v)
    u=np.linspace(0,1,8)[:,None]; top=np.array([r.normal(0,.5),r.normal(0,.5),H*.42]); tube(top*u+np.array([.15,0,0])*np.sin(u*3),.17-.06*u[:,0]); D=[]
    for i in range(r.integers(7,10)):
        a=i/8*6.283+r.normal(0,.3); d=r.uniform(1.6,4.); e=np.array([top[0]+d*np.cos(a),top[1]+d*np.sin(a),H*r.uniform(.84,.97)]); tube(top+(e-top)*np.c_[u**.9,u**.9,u**.62],.09*(1-.8*u[:,0])); D.append((e,r.uniform(1.0,1.9)))
        for _ in range(3): b=top+(e-top)*r.uniform(.45,.8); g=e+r.normal(0,.9,3)*np.array([1,1,.12]); tube(b+(g-b)*u,.04*(1-.8*u[:,0])); D.append((g,r.uniform(.6,1.2)))
    for e,s in D: # 葉の小さなかたまり
        n=int(5200*s); a=r.uniform(0,6.283,n); q=s*np.sqrt(r.random(n)); p=e+np.c_[q*np.cos(a),q*np.sin(a),r.normal(0,.10,n)*s+.16*(1-(q/s)**2)]; p=p[r.random(n)<.55+.45*np.sin(p[:,0]*5)*np.sin(p[:,1]*5+1)]; n=len(p); w=r.uniform(.022,.06,n); t=r.normal(0,1,(n,3)); t/=np.linalg.norm(t,axis=1,keepdims=True); b=np.cross(t,r.normal(0,1,(n,3))); b/=np.linalg.norm(b,axis=1,keepdims=True); v=np.stack([p-t*w[:,None]-b*w[:,None]*.5,p+t*w[:,None]-b*w[:,None]*.5,p+t*w[:,None]+b*w[:,None]*.5,p-t*w[:,None]+b*w[:,None]*.5],1).reshape(-1,3); V.append(v); F.append(np.arange(n*4).reshape(n,4)+k); k+=n*4
    return np.concatenate(V),np.concatenate(F)
TAG=[]; TREE=[] # 草の株と奥行き、木(層に分けて描くとき用)
def soil(name,y0=-7.,y1=893.): # 地面(奥行き y0〜y1 の帯)
    u=np.linspace(0,1,300)**2.4*900-7; u=np.unique(np.clip(u,y0,y1)); X=np.linspace(-1,1,240); P=np.array([[a*(18+.75*(b+7)),b,.035*np.sin(b*.8+a*9)*np.sin(b*.31+2)*(1 if b<60 else .5)] for b in u for a in X]); q=np.arange(len(u)*240).reshape(len(u),240); return mesh(name,P,np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4),pbr('soil2','dry_ground_01',.5,(.30,.24,.16),.02))
def savanna(clear=.62,cy=-5.2,seed=2,ground=True): # 足もとだけ低い草にする
    r=np.random.default_rng(seed); m=straw(); A=[]; lo=[]
    for i in range(6): V,F,C=blade(620,seed*10+i); A.append(mesh(f'gr{i}',V,F,m,attrs=dict(C=C)))
    for i in range(3): V,F,C=blade(900,90+i,.13,.045,.0026); lo.append(mesh(f'gl{i}',V,F,m,attrs=dict(C=C)))
    y=-2.7; k=0
    while y<70:
        st=.46+.055*max(0,y+1.); hw=(y-cy)*.47+1.2; x=-hw
        while x<hw:
            px,py=x+r.normal(0,.12*st),y+r.normal(0,.14*st); d=np.hypot((px-.05)/1.25,(py+.05)); near=py<-.7; s=st/.46
            if d<clear or (near and abs(px)<1.6): o=lo[k%3]; z=1.
            else: o=A[k%6]; z=min(1.25,.62+.5*r.random()+.02*py)*(.55 if near else 1.)*min(1.,(d-clear)/.8+.45)
            q_=inst(o,(px,py,-.02),r.uniform(-.5,.5) if o in A else r.uniform(0,6.28),(s*1.05,s*1.05,z*(1+.10*(s-1)))); TAG.append((q_,py)); k+=1; x+=st
        y+=st*.92
    for o in A+lo: o.location=(0,-500,-50)
    if ground: soil('gd')
    tm=mat('leaf',lambda nt,n,b,L:(setattr(b.inputs['Base Color'],'default_value',(.035,.032,.016,1)),setattr(b.inputs['Roughness'],'default_value',.9)))
    for i,(x,yy,s) in enumerate(((-34,118,1.),(-62,190,1.15),(30,150,.92),(74,235,1.2),(-9,330,1.05),(52,420,1.1),(-120,380,1.2))): V,F=acacia(20+i%4); o=mesh(f'ac{i}',V*s,F,tm); TREE.append(o); o.location=(x,yy,0); o.rotation_euler=(0,0,i*1.7)
    return k
