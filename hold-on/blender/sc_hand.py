"""手の場面(closed, grip, home, end)を描く: python sc_hand.py 固定.npz 形.npz 時刻 出力 幅 高さ 枚数(spp) [カメラ]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bl import *; import skin as K
def ez(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
def cam(t,name): # 位置・注視点・焦点距離・絞り・ピント位置・上向き(cm)
    if name=='A': k=ez(0,30,t); d=Vector(lerp((-.62,.30,1.),(-.20,.52,1.),k)).normalized(); L=44-17*ez(1,28,t); T=Vector(lerp((-.1,1.9,.6),(-.35,2.75,1.0),k)); return T+d*L,T,100,2.8,Vector((-.2,3.1,1.75)),(0,1,0)
    if name=='B': k=ez(28,43,t); d=Vector(lerp((-.92,.74,.50),(-.80,.80,.74),k)).normalized(); T=Vector((-.35,3.15,.95)); return T+d*(26-3.5*k),T,100,2.4,Vector((-1.15,3.6,1.45)),(0,1,0)
    if name=='H' and os.environ.get('HC'): q=[float(x) for x in os.environ['HC'].split(',')]; T=Vector(q[4:7]); return T+Vector(q[:3]).normalized()*q[3],T,100,2.8,Vector((-.4,3.5,1.7)),(0,1,0)
    if name=='H': k=ez(221,239,t); d=Vector(lerp((-.88,.76,.58),(-.77,.84,.78),k)).normalized(); T=Vector(lerp((-.75,3.0,.55),(-2.25,2.62,-1.1),k)); return T+d*(28+15*k),T,100,2.8,Vector((-.6,3.5,1.7)),(0,1,0)
def cuff(): # 袖口: やわらかい綿。しわを寄せた筒
    nu,nv=720,420; u=np.linspace(0,2*np.pi,nu,endpoint=False); v=np.linspace(0,1,nv); U,W=np.meshgrid(u,v); y=-1.75-W*9; rng=np.random.default_rng(4); R=1.27+.62*W+.10*np.exp(-W*30); f=np.zeros_like(U)
    for i in range(26): a=rng.uniform(0,6.283); y0=rng.uniform(0,1)**1.3; tw=rng.uniform(-1.6,1.6); q=np.angle(np.exp(1j*(U-a-tw*(W-y0)))); f+=rng.uniform(.4,1.)*.13*np.exp(-((W-y0-.03*np.sin(3*U+i))/rng.uniform(.018,.05))**2)*np.exp(-(q/rng.uniform(.5,1.1))**2)
    f+=.05*np.sin(U*2+W*7)+.04*np.sin(U*5-W*11+1)+.06*np.exp(-((W-.018)/.012)**2)-.05*np.exp(-((W-.045)/.006)**2); R=R+f; P=np.stack([R*np.cos(U)+.07,y+.12*np.sin(U*2+1)+.06*np.sin(3*U),R*np.sin(U)*.92-.12],-1); inn=np.stack([(R[:1]-.16)*np.cos(U[:1])+.07,y[:1]-.02,(R[:1]-.16)*np.sin(U[:1])*.92-.12],-1); inn2=inn-np.array([0,1.2,0]); P=np.concatenate([inn2,inn,P]); m=nv+2; a=np.arange(m*nu).reshape(m,nu); F=np.stack([a[:-1],np.roll(a,-1,1)[:-1],np.roll(a,-1,1)[1:],a[1:]],-1).reshape(-1,4); uv=np.stack([np.tile(u*1.7,(m,1)),np.concatenate([[-1.2],[0],W[:,0]*9])[:,None]*np.ones((1,nu)),np.zeros((m,nu))],-1)
    def f_(nt,n,b,L): # 綿の編み目
        A=attr(n,'uv'); b.inputs['Base Color'].default_value=(.56,.53,.48,1); b.inputs['Roughness'].default_value=.95; b.inputs['Sheen Weight'].default_value=.5; b.inputs['Sheen Roughness'].default_value=.4; b.subsurface_method='BURLEY'; b.inputs['Subsurface Weight'].default_value=.35; b.inputs['Subsurface Radius'].default_value=(1,.9,.8); b.inputs['Subsurface Scale'].default_value=.12
        w=n.new('ShaderNodeTexWave'); L(A.outputs['Vector'],w.inputs['Vector']); w.bands_direction='X'; w.inputs['Scale'].default_value=3.6; w2=n.new('ShaderNodeTexWave'); L(A.outputs['Vector'],w2.inputs['Vector']); w2.bands_direction='Y'; w2.inputs['Scale'].default_value=5.2; m=n.new('ShaderNodeMath'); m.operation='MULTIPLY'; L(w.outputs[1],m.inputs[0]); L(w2.outputs[1],m.inputs[1]); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.02; L(m.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    o=mesh('cuff',P.reshape(-1,3),F[:,::-1],mat('cotton',f_),attrs=dict(uv=uv.reshape(-1,3))); K.fuzz('lint',P.reshape(-1,3),F[:,::-1],420,.10,.0011,8,lay=.5,melanin=.02,red=.2,lean=(.3,1,0)); return o
def camlights(t,name): # B と H は、カメラから見て左うしろから光を当て、形をくっきり出す
    p,T,*_=cam(t,name); d=(p-T).normalized(); r=Vector((0,1,0)).cross(d).normalized(); u=d.cross(r); c=Vector((-.3,2.9,1.)); L=lambda x,y,z,s,e,q: area(c+r*x+u*y+d*z,c,s,e,q)
    if name=='B': L(-13,8,1.,6,7600,(1,.80,.60)); L(-5,11,-13,6,9000,(1,.70,.44)); L(13,6,-10,8,2300,(.66,.80,1.)); L(14,-2,9,13,460,(.50,.68,1.))
    else: L(-13,8,1.5,7,8200,(1,.76,.52)); L(-5,11,-13,6,14000,(1,.64,.34)); L(12,6,-11,5,8000,(1,.70,.42)); L(14,-2,9,14,900,(.80,.82,1.))
def lights(t):
    c=Vector((-.2,2.6,.9));
    if t>200: # 最後の朝: 金色の光
        area(c+Vector((-14,12,-8)),c,6,14000,(1,.66,.37)); area(c+Vector((-17,11,5)),c,7,5400,(1,.80,.58)); area(c+Vector((16,2,7)),c,13,620,(.74,.80,1.)); area(c+Vector((10,12,-13)),c,5,6500,(1,.72,.45)); return
    k=ez(2.5,13,t); r=1.
    area(c+Vector((-14,12,-8)),c,6,11000*r,(1,.70,.44)) # 後ろ左上: 指が透ける縁の光
    area(c+Vector((-17,11,5)),c,7,(150+5200*k),(1,.80,.60)) # 左の窓の光
    area(c+Vector((16,2,7)),c,13,(60+330*k),(.50,.68,1.)) # 右の青い影
    area(c+Vector((10,12,-13)),c,5,2600*r,(.70,.82,1.)) # 右後ろ
def scene(st,npz,t,w,h,spp,name):
    s=reset(w,h,spp,6); s.render.film_transparent=True; world((.010,.012,.018),1.); g={**np.load(st),**np.load(npz)}; A=lambda p:{k:g[p+'_'+k] for k in ('col','ro','nm','dn','dp')}
    mesh('b',g['b_V'],g['b_F'],K.skin('baby',.20,.10),attrs=A('b')); mesh('a',g['a_V'],g['a_F'],K.skin('adult',.26,.08),attrs=A('a'))
    K.fuzz('fb',g['b_V'],g['b_F'],200,.085,.0006,1,sel=g['b_fz'],lean=(0,-1,.2),melanin=.10,red=.4,V0=g['b_V0'],dn=g['b_dn'],dp=g['b_dp']); hv=name in 'BH'; K.fuzz('fa',g['a_V'],g['a_F'],40,.08 if hv else .17,.0006 if hv else .0009,2,sel=g['a_fz'],lean=(1,.2,0),melanin=.12 if hv else .40,V0=g['a_V0'],dn=g['a_dn'],dp=g['a_dp']); cuff(); camlights(t,name) if name in 'BH' else lights(t)
    p,T,lens,fs,fo,up=cam(t,name); q=(p-T).normalized(); c=camera(p,T,lens,fs,(p-fo).dot(q),up=up)
    if name=='B' and t>38.9: z=screenray(.34,.24); k=ez(38.9,40.6,t); print('ピント',c.data.dof.focus_distance,z); c.data.dof.focus_distance+=((z or c.data.dof.focus_distance)-c.data.dof.focus_distance)*k # 赤ちゃんの指から、母の手へ
    return s
if __name__=='__main__':
    st,npz,t,out,w,h,spp=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4],*[int(x) for x in sys.argv[5:8]]; name=sys.argv[8] if len(sys.argv)>8 else 'A'; s=scene(st,npz,t,w,h,spp,name)
    if out.endswith('.png'): print('%.1f 秒'%go(out))
    else: keypass(); print(out,'%.1f 秒'%gokey(out))
