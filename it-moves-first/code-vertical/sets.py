"""舞台: mode='key'(主光だけ) 'rest'(それ以外の光) 'gb'(人物と影の計算用)"""
from gb import *; import numpy as np
MODE=['key']; BGM=[None]; BG=[]
def lin(h): h=h.lstrip('#'); c=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]); return tuple(np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))
def pm(col,rough=.6,var=.3,scale=2.,emit=0.,ecol=None,vcol=None,brick=None,wood=False,wet=False,spec=.4):
    if MODE[0]=='gb': return BGM[0]
    def f(nt,n,b,l):
        if emit>0:
            if MODE[0]=='key': b.inputs['Base Color'].default_value=(.02,.02,.02,1); return
            b.inputs['Base Color'].default_value=(0,0,0,1)
            if vcol: l(attr(n,vcol).outputs['Color'],b.inputs['Emission Color'])
            else: b.inputs['Emission Color'].default_value=(*(ecol or col),1)
            b.inputs['Emission Strength'].default_value=emit; return
        t=n.new('ShaderNodeTexCoord'); m=n.new('ShaderNodeMapping'); l(t.outputs['Object'],m.inputs[0]); m.inputs['Scale'].default_value=(scale,scale*(12 if wood else 1),scale); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=1; z.inputs['Detail'].default_value=9; z.inputs['Roughness'].default_value=.62; l(m.outputs[0],z.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.34; r.color_ramp.elements[1].position=.66; l(z.outputs[0],r.inputs[0])
        c0=np.array(col)*(1-var); c1=np.minimum(np.array(col)*(1+var),1); r.color_ramp.elements[0].color=(*c0,1); r.color_ramp.elements[1].color=(*c1,1); out=r.outputs[0]
        if vcol: mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; l(out,mx.inputs[6]); l(attr(n,vcol).outputs['Color'],mx.inputs[7]); out=mx.outputs[2]
        if brick: # 目地
            k=n.new('ShaderNodeTexBrick'); mp=n.new('ShaderNodeMapping'); l(t.outputs['Object'],mp.inputs[0]); k.inputs['Scale'].default_value=1; k.inputs['Brick Width'].default_value=brick[0]; k.inputs['Row Height'].default_value=brick[1]; k.inputs['Mortar Size'].default_value=brick[2]; k.inputs['Color1'].default_value=(1,1,1,1); k.inputs['Color2'].default_value=(.80,.80,.82,1); k.inputs['Mortar'].default_value=(.35,.33,.33,1); k.offset=brick[3] if len(brick)>3 else 0; l(mp.outputs[0],k.inputs['Vector']); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; l(out,mx.inputs[6]); l(k.outputs[0],mx.inputs[7]); out=mx.outputs[2]
        l(out,b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value=spec
        if wet: rr=n.new('ShaderNodeMapRange'); z2=n.new('ShaderNodeTexNoise'); z2.inputs['Scale'].default_value=.55; z2.inputs['Detail'].default_value=4; l(t.outputs['Object'],z2.inputs['Vector']); l(z2.outputs[0],rr.inputs[0]); rr.inputs[1].default_value=.44; rr.inputs[2].default_value=.60; rr.inputs[3].default_value=.06; rr.inputs[4].default_value=rough; l(rr.outputs[0],b.inputs['Roughness'])
        else: b.inputs['Roughness'].default_value=rough
        bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.02; l(z.outputs[0],bp.inputs['Height']); l(bp.outputs[0],b.inputs['Normal'])
    m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; f(nt,nt.nodes,nt.nodes['Principled BSDF'],lambda a,b: nt.links.new(a,b)); return m
CF=np.array([(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def boxes(L,m,col=None,name='b',shadow=True): # (cx,cy,cz,sx,sy,sz[,rotz])
    V,F,C=[],[],[]
    for i,q in enumerate(L):
        c=np.array(q[:3]); s_=np.array(q[3:6])/2; v=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)])*s_
        if len(q)>6: a=np.radians(q[6]); v=v@np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1]])
        V.append(v+c); F.append(CF+8*i); C.append(np.tile(col[i] if col is not None else (1,1,1),(8,1)))
    C=np.concatenate(C); o=mesh(name,np.concatenate(V),np.concatenate(F),m,smooth=False,attrs=dict(vc=np.c_[C,np.ones(len(C))])); o.visible_shadow=shadow; BG.append(o); return o
def quads(L,m,cols,shadow=False): # L: 4点ずつ
    V=np.array(L,float).reshape(-1,3); F=np.arange(len(V)).reshape(-1,4); C=np.repeat(np.array(cols,float),4,0); o=mesh('q',V,F,m,smooth=False,attrs=dict(vc=np.c_[C,np.ones(len(C))])); o.visible_shadow=shadow; BG.append(o); return o
def tubes(P,r,m,nu=8): from chars import tube; P=np.array(P,float); v,f=tube(P,np.full(len(P),r) if np.isscalar(r) else np.array(r),nu); o=mesh('t',v,f,m); BG.append(o); return o
def cable(a,b,sag,r,m): u=np.linspace(0,1,24)[:,None]; return tubes(np.array(a)*(1-u)+np.array(b)*u-np.array([0,0,1.])*sag*4*u*(1-u),r,m,6)
def disc(c,ax,r,h,m): from chars import cyl; v,f=cyl(np.array(c,float),ax,r,h,40); o=mesh('d',v,f,m,smooth=False); BG.append(o); return o
def text(s,c,size,m,rx=90,rz=0,align='CENTER'):
    if MODE[0]=='gb': return
    d=bpy.data.curves.new('tx','FONT'); d.body=s; d.size=size; d.align_x=align; d.align_y='CENTER'; o=bpy.data.objects.new('tx',d); bpy.context.scene.collection.objects.link(o); o.location=c; o.rotation_euler=(np.radians(rx),0,np.radians(rz)); d.materials.append(m); o.visible_shadow=False
KEYL=[]
def spot(l,t,ang,energy=1000.,blend=.35,r=.012):
    d=bpy.data.lights.new('K','SPOT'); d.energy=energy; d.spot_size=np.radians(ang); d.spot_blend=blend; d.shadow_soft_size=r; o=bpy.data.objects.new('K',d); bpy.context.scene.collection.objects.link(o); return aim(o,l,t)
def point(l,energy=1000.,r=.012): d=bpy.data.lights.new('K','POINT'); d.energy=energy; d.shadow_soft_size=r; o=bpy.data.objects.new('K',d); bpy.context.scene.collection.objects.link(o); o.location=l; return o
def win_grid(x0,x1,z0,z1,y,nx,nz,rng,axis='y',lit=.35,pal=None,fl=1,gap=.38): # 建物の窓
    L,C=[],[]; pal=pal or [(1.,.62,.25),(1.,.75,.42),(.55,.8,1.),(.9,.45,.3)]; dx=(x1-x0)/nx; dz=(z1-z0)/nz
    for i in range(nx):
        for j in range(nz):
            a=x0+dx*(i+gap/2); b=x0+dx*(i+1-gap/2); c=z0+dz*(j+gap/2); d=z0+dz*(j+1-gap/2); q=[(a,y,c),(b,y,c),(b,y,d),(a,y,d)] if axis=='y' else [(y,a,c),(y,b,c),(y,b,d),(y,a,d)]; L.append(q[::fl]); C.append(np.array(pal[rng.integers(len(pal))])*rng.uniform(.35,1.) if rng.random()<lit else np.array((.012,.018,.03)))
    return L,C
def platform(sun_el=9.,az=10.,px=(6,3),sx=-2.6,sk_=1.,cx=2.7,gl=(.34,.6),bm=False):
    r=np.random.default_rng(4); boxes([(0,-5.6,-.55,110,16.4,1.1)],pm((.36,.31,.30),gl[0],.28,1.1,brick=(.60,.60,.006),spec=gl[1])); st=[(x*.3,2.03+dy,.006,.27,.035,.012) for x in range(-150,150) for dy in (-.12,-.04,.04,.12)]; boxes([(0,2.03,.002,110,.36,.008)],pm((.78,.47,.07),.5,.2,3.)); boxes(st,pm((.88,.56,.10),.45,.1,3.)); boxes([(0,2.52,.003,110,.12,.008)],pm((.8,.78,.74),.5,.15,4.))
    boxes([(0,9.,-1.2,120,14,.2)],pm((.10,.085,.08),.9,.5,3.)); boxes([(0,y,-1.02,120,.07,.15) for y in (4.1,5.5,9.1,10.5)],pm((.34,.26,.22),.25,.2,2.)); boxes([(x*.8,yy,-1.09,.24,2.6,.10) for x in range(-60,60) for yy in (4.8,9.8)],pm((.13,.10,.09),.9,.3,3.))
    dk=pm((.050,.045,.055),.5,.25,1.5); boxes([(0,18,-.5,120,6,1.2)],pm((.20,.16,.16),.7,.2,1.)); boxes([(0,20.6,1.0,120,.06,.08),(0,20.6,1.9,120,.06,.08)]+[(x*1.6,20.6,1.0,.06,.06,2.0) for x in range(-36,37)],dk,shadow=False)
    boxes([(0,-6.4,4.42,110,14.6,.16)],pm((.10,.085,.09),.8,.2,1.)); boxes([(x*6+3,-6.4,4.12,.16,14.6,.42) for x in range(-9,9)]+[(0,y,4.2,110,.12,.26) for y in (.75,-2.2,-6)],dk); boxes([(x*px[0]+px[1],-2.2,2.0,.26,.26,4.2) for x in range(-9,9)]+[(x*px[0]+px[1],-2.2,.18,.40,.40,.36) for x in range(-9,9)],pm((.085,.080,.095),.45,.2,2.))
    if bm: boxes([(k*1.04+.1,-6.4,4.22,.10,14.6,.24) for k in range(-8,9)]+[(0,yy,4.25,40,.12,.18) for yy in (-4.6,-3.4,-1.2,-.2)],dk)
    boxes([(x*px[0]+px[1]+sg*.55,-2.2,3.6,.09,.09,1.45) for x in range(-9,9) for sg in (0,)],dk)
    boxes([(sx,.1,3.25,2.9*sk_,.14,.58*sk_)],pm((.03,.035,.05),.4,.1,2.)); boxes([(sx-1.1*sk_,.1,3.8,.03,.03,.8),(sx+1.1*sk_,.1,3.8,.03,.03,.8),(cx,.1,3.95,.03,.03,.5)],dk); tm=pm((1,1,1),emit=3.2,ecol=(1.,.66,.25)); text('PLATFORM  9',(sx,.02,3.25+.11*sk_),.27*sk_,tm); text('17:47   LAST STOP',(sx,.02,3.25-.15*sk_),.155*sk_,pm((1,1,1),emit=2.4,ecol=(.35,.85,.8)))
    disc((cx,.1,3.42),(0,1,0),.33,.12,dk); disc((cx,.03,3.42),(0,1,0),.285,.02,pm((1,1,1),emit=1.6,ecol=(1.,.88,.7))); quads([[(cx+np.sin(a)*u+np.cos(a)*v,.012,3.42+np.cos(a)*u-np.sin(a)*v) for u,v in ((-.03,-w),(l,-w*.5),(l,w*.5),(-.03,w))] for a,l,w in ((np.radians(173.5),.15,.014),(np.radians(282),.22,.010))],dk,[(0,0,0)]*2)
    boxes([(-7.2,-2.6,.44,2.2,.5,.07),(-7.2,-2.38,.85,2.2,.06,.40),(-8.1,-2.6,.2,.07,.45,.42),(-6.3,-2.6,.2,.07,.45,.42)],pm((.22,.12,.09),.5,.2,2.,wood=True)); boxes([(8.6,-2.7,.95,1.1,.75,1.9)],pm((.10,.13,.17),.4,.1,2.)); boxes([(8.5,-3.09,1.22,.72,.02,.95)],pm((1,1,1),emit=1.6,ecol=(.45,.75,.9)))
    sk=pm((.10,.075,.10),.9,.1,.1); B=[(x+r.uniform(-1,1),r.uniform(60,130),0,r.uniform(4,10),6,(lambda h_: min(h_,7.5) if abs(x-2)<9 else h_)(r.uniform(12,44)*(.34+.030*abs(x-2)))) for x in np.arange(-75,76,5.)]; boxes(B,sk,shadow=False)
    boxes([(-13,24,3,.22,.22,9),(11.5,24,3,.22,.22,9)],dk,shadow=False); [cable((-13+dx,24,z),(11.5+dx,24,z),.7,.022,dk) for dx in (-49,-24.5,0,24.5,49) for z in (6.8,6.2,5.2)]
    e,a=np.radians(sun_el),np.radians(az); d=(-np.sin(a),-np.cos(a),-np.tan(e)); return lambda: sun(d,4.,ang=.12)
def lamp_post(x,y,h,dx,m,mg): tubes([(x,y,0),(x,y,h*.5),(x,y,h-.35),(x+dx*.12,y,h-.08),(x+dx*.5,y,h+.03),(x+dx,y,h)],[.075,.06,.052,.05,.045,.045],m,12); boxes([(x+dx,y,h-.03,.56,.26,.13)],m); boxes([(x+dx,y,h-.105,.42,.19,.03)],mg,shadow=False)
def street(lit=True,lamp=(1.9,3.2,4.7,-1.0),e=1400):
    r=np.random.default_rng(9); boxes([(0,18,-.1,8.4,60,.2)],pm((.050,.054,.066),.55,.45,1.6,wet=True,spec=.7)); boxes([(-6,18,-.03,3.6,60,.34),(6,18,-.03,3.6,60,.34)],pm((.13,.125,.14),.7,.25,1.5,brick=(.5,.5,.008))); boxes([(x,1.2,.004,.46,3.4,.006) for x in np.arange(-3.6,3.7,.92)],pm((.58,.57,.55),.6,.35,5.)); boxes([(-4.1,18,.06,.16,60,.2),(4.1,18,.06,.16,60,.2)],pm((.24,.23,.24),.7,.2,2.))
    dk=pm((.035,.036,.05),.5,.25,1.5); mg=pm((1,1,1),emit=40.,ecol=(1.,.72,.38)); lx,ly,lh,ld=lamp; lamp_post(4.55,ly,lh,lx-1.0-4.55+0,dk,mg) if False else lamp_post(lx+1.0+1.2,ly,lh,-(2.2),dk,mg)
    wl=[]; wc=[]; fr=[]
    for sd in (-1,1):
        y=5.5 if sd<0 else 6.5
        while y<50:
            w=r.uniform(4,7.5); h=r.uniform(6.5,15); x=sd*(5.6+3); fr.append((x,y+w/2,h/2,6.4,w-.12,h)); L,C=win_grid(y+.4,y+w-.5,2.9,h-.5,x-sd*3.22,int(w/1.5),max(2,int(h/2.7)),r,axis='x',lit=.33); wl+=L; wc+=C; fr.append((x-sd*3.3,y+w/2,2.55,.5,w-.6,.16)); y+=w
    boxes(fr,pm((.060,.062,.085),.8,.35,.8)); quads(wl,pm((1,1,1),emit=1.7,vcol='vc'),wc)
    N=[(-7.3,7.6,4.6,.34,.95,3.0,(1.,.10,.35)),(7.25,9.2,5.2,.34,.95,3.4,(.08,.75,.85)),(-7.3,14.5,6.0,.34,1.0,2.6,(1.,.45,.08)),(7.25,17.5,4.4,.34,1.0,2.4,(.9,.12,.5)),(-7.3,22,5.4,.34,1.1,3.,(.15,.7,.9))]; N=[(n[0]-np.sign(n[0])*2.4,)+n[1:] for n in N]; boxes([n[:6] for n in N],dk); 
    for (x,y,z,a,b,c,col),tx in zip(N,('H\nO\nT\nE\nL','B\nA\nR','2\n4\nH','R\nA\nM\nE\nN','I\nN\nN')): text(tx,(x,y-b/2-.01,z),.52,pm((1,1,1),emit=9.,ecol=col)); boxes([(x-np.sign(x)*.18,y,z,.02,b-.06,c-.06)],pm((1,1,1),emit=2.6,ecol=col),shadow=False)
    boxes([(-4.8,5.0,1.0,.8,1.1,1.95)],pm((.35,.05,.05),.4,.1,2.)); boxes([(-4.39,5.0,1.25,.02,.9,1.1),(-4.8,4.44,1.25,.6,.02,1.1)],pm((1,1,1),emit=4.5,ecol=(.75,.9,1.)),shadow=False)
    boxes([(0,30,6.9,60,3.2,1.5),(0,30,8.1,60,3.4,.12)],dk); boxes([(x,30,3.1,.9,.9,6.2) for x in (-5.6,5.6)],dk); boxes([(x,28.36,7.0,.10,.10,1.5) for x in range(-20,21,2)],dk)
    for x in (-4.75,): 
        for y in (3.8,15,27): tubes([(x,y,0),(x,y,8.6)],.10,dk,10); boxes([(x,y,7.9,1.7,.09,.09),(x,y,7.3,1.3,.09,.09),(x+.33,y,6.5,.36,.36,.72)],dk)
        [cable((x+dx,3.8+a,z),(x+dx,3.8+a+11.2,z),.5,.017,dk) for a in (-11.2,0,11.2) for dx,z in ((-.8,7.95),(.8,7.95),(-.6,7.35),(.6,7.35),(0,6.4))]; [cable((x,3.8,6.6),(9,7.5+3*i,5.2+i),.35,.014,dk) for i in range(3)]
    boxes([(5.2,1.1,.45,.5,.42,.9),(5.75,1.3,.40,.45,.45,.8)],pm((.06,.075,.09),.6,.2,2.)); 
    return lambda: spot((lx-1.0+1.0-.0,ly,lh-.14),(lx,ly,0),130,e,.55)
def cross(lamp=(-2.6,3.3,3.9),e=900): # 真上から見る横断歩道
    boxes([(0,0,-.1,30,30,.2)],pm((.075,.080,.098),.6,.42,1.3,spec=.5)); boxes([(x,.1,.004,.52,4.3,.006) for x in np.arange(-8.32,8.4,1.04)],pm((.62,.60,.57),.6,.38,4.)); disc((2.6,-3.35,.004),(0,0,1),.36,.012,pm((.11,.11,.12),.5,.3,9.)); boxes([(0,-4.6,.004,30,.14,.006)],pm((.55,.42,.12),.6,.4,4.)); boxes([(0,5.2,.05,30,.25,.18)],pm((.24,.23,.24),.7,.2,2.)); boxes([(0,8.3,.03,30,6,.16)],pm((.13,.125,.14),.7,.25,1.5,brick=(.5,.5,.012))); r=np.random.default_rng(2)
    return lambda: spot(lamp,(.6,-.9,0),150,e,.6)
def room(lamp=(-.9,-1.6,.5),e=70):
    boxes([(0,0,-.05,6.4,8,.1)],pm((.23,.125,.075),.42,.3,1.1,wood=True,brick=(1.6,.16,.004,.5))); wl=pm((.42,.40,.43),.85,.10,.9); boxes([(0,2.1,2.0,6.4,.2,4.1)],wl); boxes([(-3.2,-1,2.0,.2,8,4.1),(3.3,-1,2.0,.2,8,4.1)],wl); boxes([(0,-1,3.58,6.4,8,.06)],pm((.5,.48,.5),.9,.05,1.)); dk=pm((.05,.045,.06),.5,.2,2.); boxes([(0,1.985,.06,6.4,.03,.12)],pm((.16,.12,.11),.5,.2,2.))
    boxes([(-1.60,1.1,.22,1.9,1.7,.24)],pm((.13,.075,.05),.5,.2,2.,wood=True)); 
    if MODE[0]!='x': # ふとん
        from noise import fold; x,y=np.meshgrid(np.linspace(-3.05,-1.08,90),np.linspace(.22,1.95,80)); P=np.c_[x.ravel(),y.ravel(),np.zeros(x.size)]; ed=np.minimum(np.minimum(x+3.05,-1.08-x),np.minimum(y-.22,1.95-y)); z=.50+.07*fold(P*3.1+4).reshape(x.shape)-.20*np.exp(-ed/.035); q=np.arange(x.size).reshape(x.shape); F=np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4); BG.append(mesh('du',np.c_[x.ravel()+.45,y.ravel(),z.ravel()],F,pm((.10,.17,.23),.9,.15,3.)))
    boxes([(-.86,1.96,2.30,.60,.03,.84),(1.50,1.96,2.62,.40,.03,.52)],pm((1,1,1),.6,.25,5.,vcol='vc'),col=[(.62,.13,.10),(.10,.34,.36)]); boxes([(-.86,1.94,2.39,.36,.012,.36),(1.50,1.94,2.62,.23,.012,.23)],pm((1,1,1),.6,.25,5.,vcol='vc'),col=[(.85,.70,.45),(.86,.55,.20)])
    boxes([(2.17,1.72,.38,1.0,.5,.05),(2.17,1.72,.80,1.0,.5,.05),(2.17,1.72,1.22,1.0,.5,.05),(1.70,1.72,.66,.05,.5,1.3),(2.62,1.72,.66,.05,.5,1.3)],pm((.20,.11,.07),.5,.2,2.,wood=True)); r=np.random.default_rng(6); bk=[]; bc=[]
    for zb in (.405,.825,1.245):
        x=1.75
        while x<2.55: w=r.uniform(.025,.055); h=r.uniform(.20,.32); bk.append((x+w/2,1.70,zb+h/2,w*.92,.24,h)); bc.append(np.array([(.5,.10,.08),(.09,.2,.27),(.55,.42,.22),(.10,.09,.12),(.42,.40,.38),(.62,.32,.06)][r.integers(6)])); x+=w+(.12 if r.random()<.12 else 0)
    boxes(bk,pm((1,1,1),.6,.2,6.,vcol='vc'),col=bc)
    boxes([(-.2,-.1,.006,2.4,1.7,.012)],pm((.30,.09,.09),.95,.3,6.)); boxes([(-1.30,-.35,.03,.30,.11,.06,30),(-1.05,-.52,.03,.30,.11,.06,12)],pm((.75,.13,.09),.6,.1,4.)); boxes([(.9,1.55,.012,.32,.24,.02,25),(1.05,1.40,.03,.28,.20,.02,-12)],pm((.55,.50,.42),.7,.2,4.))
    return lambda: point(lamp,e,.010)
def below(lamp=(2.9,.9,3.5),e=600): # 部屋の窓から見おろす道
    boxes([(0,0,-.1,30,9,.2)],pm((.060,.064,.080),.55,.45,1.4,wet=True,spec=.6)); boxes([(0,7.,-.02,30,5,.32),(0,-6.6,-.02,30,4,.32)],pm((.14,.135,.15),.7,.25,1.5,brick=(.5,.5,.012))); boxes([(0,4.45,.05,30,.18,.24),(0,-4.55,.05,30,.18,.24)],pm((.24,.23,.24),.7,.2,2.)); boxes([(x,0,.004,1.5,.13,.006) for x in np.arange(-13.5,14,3.4)],pm((.6,.58,.54),.6,.3,4.)); dk=pm((.035,.036,.05),.5,.25,1.5); mg=pm((1,1,1),emit=30.,ecol=(1.,.72,.38)); lamp_post(lamp[0]+.9,4.9,lamp[2]+.14,-.9,dk,mg) if False else None
    tubes([(lamp[0]+.5,5.0,0),(lamp[0]+.5,5.0,lamp[2]-.4),(lamp[0]+.4,4.6,lamp[2]+.1),(lamp[0],lamp[1]+.3,lamp[2]+.16)],[.07,.055,.05,.04],dk,12); boxes([(lamp[0],lamp[1],lamp[2]+.13,.26,.56,.12)],dk,shadow=False)
    boxes([(-4,11.,3.,30,3,6.4)],pm((.085,.080,.10),.8,.3,.9)); L,C=win_grid(-12,10,.6,3.0,9.47,12,1,np.random.default_rng(5),lit=.18); quads(L,pm((1,1,1),emit=1.2,vcol='vc'),C); boxes([(-2.9,3.45,.62,3.9,1.65,.62),(-3.05,3.45,1.12,2.1,1.45,.55)],pm((.16,.035,.04),.25,.1,2.,spec=.8)); boxes([(-4.2,2.65,.34,.62,.16,.62),(-1.65,2.65,.34,.62,.16,.62)],dk); boxes([(3.9,5.6,.55,.55,.5,.8),(4.6,5.7,.5,.5,.5,.7)],pm((.06,.085,.10),.6,.2,2.))
    return lambda: spot(lamp,(0,-1.1,0),130,e*1.5,.6)
SH=dict( # カメラ: 位置, 注視点, レンズ, (絞り, 焦点距離)
 P1=(lambda: platform(9.,9.),((.2,-8.6,.72),(.35,3.,1.62),30,None)),
 P2=(lambda: platform(21.,6.,gl=(.70,.22)),((.35,-7.3,3.35),(.45,-1.35,.0),35,None)),
 P4=(lambda: platform(22.,3.,gl=(.70,.22)),((.15,-7.4,1.45),(.15,-.6,.62),33,None)),
 N6=(lambda: street(),((-.55,-5.2,.42),(.25,6.,2.15),30,None)),
 N7=(lambda: cross(),((0,-.35,8.6),(0,-.349,0),34,None)),
 N8=(lambda: street(e=900),((.75,-1.75,.42),(1.28,2.2,1.28),30,(2.0,3.9))),
 N9=(lambda: street(),((.2,-.4,1.2),(2.15,3.2,4.75),58,None)),
 R1=(lambda: room(),((1.45,-2.45,1.28),(.62,1.8,1.36),27,None)),
 R2=(lambda: room(),((.95,-.85,1.62),(1.16,2.,1.98),28,None)),
 W=(lambda: below(),((.6,-9.6,8.0),(-.95,.15,.45),58,None)))
from vcam import *
BLD=dict(P1=lambda: platform(*SUN1,(3.1,1.68),-.95,.72,1.5,bm=True),P2=lambda: platform(21.,6.,gl=(.70,.22)),P4=lambda: platform(22.,3.,gl=(.70,.22)),N6=lambda: street(),N7=lambda: cross(),N8=lambda: street(e=900),N9=lambda: street(),R1=lambda: room(LR),R2=lambda: room(LR),W=lambda: below(LW)); SH={k:(BLD[k],CAMV[k]) for k in CAMV}
def world_rest(k):
    if k[0]=='P': world((.62,.42,.50),.42); s=sun((-.1,-.9,-.5),.35,(1.,.55,.35),ang=40)
    elif k[0]=='N': world((.10,.20,.34),.30); sun((.5,.5,-1),.10,(.35,.6,1.),ang=20)
    elif k=='W': world((.10,.20,.34),.42); sun((.5,.3,-1),.16,(.35,.6,1.),ang=20)
    else: world((.05,.08,.13),.20); area((2.6,-3.6,2.2),(-.5,1.6,1.2),1.3,34,(.25,.50,.85),1.5); area((-2.9,-2.5,2.2),(1,1.6,1.),.8,9,(.75,.16,.45),1.2)
def build(k,mode): BG.clear(); MODE[0]=mode; return SH[k][0]()
def cam(k,W,H): l,t,f,dof=SH[k][1]; up=(0,1,0) if k=='N7' else (0,0,1); return camera(l,t,f,*(dof or (None,None)),up=up)
