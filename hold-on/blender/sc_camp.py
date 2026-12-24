"""たき火の夜(fire): python sc_camp.py 形.npz 光(f1|f2|n) 出力 幅 高さ spp。カメラは動かさず、広く撮っておいて後で切り出す"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sc_canopy import *
CAM=((0.,-5.5,.66),(0.,10.,.66),29.95,-.0455) # 水平に向ける。横 62 度、縦 -15〜+9 度(4096x1456)
def many(i,names,pts,s,zf,r,sc=(.8,1.3)): # 同じ部品をたくさん置く
    C=[load(i,n)[0] for n in names]
    for x,y in pts: e=bpy.data.objects.new('i',None); e.instance_type='COLLECTION'; e.instance_collection=C[int(r.integers(len(C)))]; q=r.uniform(*sc); e.scale=(q,q,q*r.uniform(.8,1.2)); e.rotation_euler=(0,0,r.uniform(0,6.28)); e.location=(x,y,zf(x,y)); s.collection.objects.link(e)
def gz(x,y): v=lambda a,b,q: N_.noise(Vector((a,b,q))); r=math.hypot(x,y); w=min(1,max(0,(r-1.6)/3)); return .10*w*v(x*.35,y*.35,3.)+.018*v(x*1.9,y*1.9,5.)+.006*v(x*7,y*7,1.)+max(0,(r-7)*.012)*(1+v(x*.12,y*.12,8.))
def scene(npz,st,w,h,spp):
    s=reset(w,h,spp,4); s.unit_settings.scale_length=1.; s.render.film_transparent=True; g=np.load(npz); r=np.random.default_rng(12); hq=w>2400; dV=g['a_V'].copy(); people(g); hairs(g,'a',420000 if hq else 120000,rad=.0003 if hq else .0006,fl=.020,flay=.7,clump=.35,seed=3)
    u=np.linspace(-1,1,560); u=np.sign(u)*np.abs(u)**2.1; X,Y=np.meshgrid(u*46,u*46); Z=np.array([gz(a,b) for a,b in zip(X.ravel(),Y.ravel())]); q=np.arange(560*560).reshape(560,560); mesh('g',np.c_[X.ravel(),Y.ravel(),Z],np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4),pbr('soil','dry_ground_01',.42,(.52,.42,.34),.014,(.85,1)))
    P=[(-4.6,2.6),(5.2,1.9),(6.4,4.8),(-7.6,5.5),(-3.3,6.8),(2.6,7.4),(9.5,8.),(-11,9.),(3.4,-2.6)]; many('boulder_01',['boulder_01_LOD1'],P[:-1],s,lambda x,y: gz(x,y)-.25,r,(.45,1.35)); many('shrub_02',['shrub_02_a_LOD1','shrub_02_c_LOD1','shrub_02_d_LOD1'],[(-5.9,4.3),(4.1,4.6),(7.9,6.2),(-8.8,7.8),(-2.2,8.8),(0.9,10.5),(-13,6.),(13,7.),(6.2,11),(-6.,12)],s,gz,r,(.8,1.5)); G=[]
    while len(G)<900: x,y=r.uniform(-9,9),r.uniform(-4.6,9); (G.append((x,y)) if math.hypot(x,y)>2.2 and N_.noise(Vector((x*.45,y*.45,2.)))>r.uniform(-.1,.45) else None)
    many('grass_medium_01',['grass_medium_01_tall_a_LOD1','grass_medium_01_tall_b_LOD1','grass_medium_01_mid_a_LOD1','grass_medium_01_small_a_LOD1'],G,s,gz,r,(.7,1.5))
    for k in range(7): # 薪
        a=k*.9+r.uniform(-.2,.2); d=Vector((math.cos(a),math.sin(a),0)); L=r.uniform(.42,.62); t=np.linspace(0,1,40)[:,None]; A=np.array(d*L)+[0,0,.035]; B=np.array(d*-.03)+[0,0,.13+.03*r.random()]; c=A*(1-t)+B*t+np.c_[.012*np.sin(9*t+k),.012*np.cos(7*t+k),0*t]; rd=.026+.018*r.random(); c=np.concatenate([c[:1],c,c[-1:]-(c[-1]-c[-2])*.02]); c[0]-=(c[1]-c[2])*-.02; R_=np.full(len(c),rd); R_[0]=R_[-1]=.001; v,f=__import__('sc_apes').tubeV(c,R_,18,lambda a,l: .16*np.sin(3*a+9*l+k)+.09*np.sin(8*a-31*l)); mesh('log',v,f,mat('char',lambda nt,n,b,L:(setattr(b.inputs['Base Color'],'default_value',(.0050,.0036,.0028,1)),setattr(b.inputs['Roughness'],'default_value',.95),setattr(b.inputs['Specular IOR Level'],'default_value',.06))))
    if st=='n': hdri(HB+'sky/rogland_clear_night_2k.hdr',1.,rot=np.radians(90+360*(.468-.25)),sat=.6,tint=(.62,.80,1.25),cam=False)
    else:
        sx=dict(f1=-1,f2=1)[st]; world((0,0,0),0.)
        for x,y,z,p,rr in ((.07*sx,.05*sx,.24,62.,.10),(-.05*sx,-.04,.44,46.,.11),(.02,.0,.08,16.,.14)): d=bpy.data.lights.new('F','POINT'); d.energy=p; d.color=(1,.47,.155); d.shadow_soft_size=rr; o=bpy.data.objects.new('F',d); o.location=(x,y,z); s.collection.objects.link(o); o.visible_camera=False
    l,T,L,sh=CAM; o=camera(Vector(l),Vector(T),L,None,up=(0,0,1)); o.data.shift_y=sh; return s
if __name__=='__main__':
    npz,st,out,w,h,spp=sys.argv[1],sys.argv[2],sys.argv[3],*[int(x) for x in sys.argv[4:7]]; s=scene(npz,st,w,h,spp)
    if os.environ.get('CROP'): a=[float(x) for x in os.environ['CROP'].split(',')]; q=s.render; q.use_border=q.use_crop_to_border=True; q.border_min_x,q.border_max_x,q.border_min_y,q.border_max_y=a
    if out.endswith('.png'): s.render.film_transparent=False; print('%.1f 秒'%go(out))
    else: keypass(); print(out,'%.1f 秒'%gokey(out))
