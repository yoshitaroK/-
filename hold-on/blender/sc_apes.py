"""森で登る(climb)・草原で立つ(stand): python sc_apes.py climb|stand 形.npz 時刻 出力 幅 高さ spp [毛の長さの倍率]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sc_line import *
def tubeV(P,R,nu=48,bump=None): # 中心線にそった筒。UV は (周, 長さ)
    P=np.array(P,float); n=len(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); X=np.cross(T,[0,1.,.05]); X/=np.linalg.norm(X,axis=1,keepdims=True); Y=np.cross(T,X); a=np.linspace(0,2*np.pi,nu,endpoint=False); R=np.broadcast_to(np.array(R,float).reshape(-1,1),(n,nu)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; R=R*(1+(bump(a[None],L[:,None]) if bump else 0)); V=(P[:,None]+R[...,None]*(np.cos(a)[None,:,None]*X[:,None]+np.sin(a)[None,:,None]*Y[:,None])).reshape(-1,3); q=np.arange(n*nu).reshape(n,nu); F=np.stack([q[:-1],np.roll(q,-1,1)[:-1],np.roll(q,-1,1)[1:],q[1:]],-1).reshape(-1,4); return V,F
def bark(col=(.055,.045,.032),moss=(.035,.055,.014)):
    def f(nt,n,b,L):
        c=n.new('ShaderNodeTexCoord'); m=n.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(22,22,5.); L(c.outputs['Object'],m.inputs[0]); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=1.; z.inputs['Detail'].default_value=9; z.inputs['Roughness'].default_value=.68; z.inputs['Distortion'].default_value=.6; L(m.outputs[0],z.inputs['Vector']); w=n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=2.6; w.inputs['Detail'].default_value=6; L(c.outputs['Object'],w.inputs['Vector']); r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.46; r.inputs[2].default_value=.62; L(w.outputs[0],r.inputs[0]); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; L(r.outputs[0],x.inputs[0]); x.inputs[6].default_value=(*col,1); x.inputs[7].default_value=(*moss,1); y=n.new('ShaderNodeMix'); y.data_type='RGBA'; y.blend_type='MULTIPLY'; y.inputs[0].default_value=1.; q=n.new('ShaderNodeMapRange'); q.inputs[1].default_value=.3; q.inputs[2].default_value=.7; q.inputs[3].default_value=.35; q.inputs[4].default_value=1.7; L(z.outputs[0],q.inputs[0]); cb=n.new('ShaderNodeCombineColor'); [L(q.outputs[0],cb.inputs[i]) for i in range(3)]; L(x.outputs[2],y.inputs[6]); L(cb.outputs[0],y.inputs[7]); L(y.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.78; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1.; bp.inputs['Distance'].default_value=.018; L(z.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    return mat('bark',f)
def rind(name,tile=(2.,1.),tint=(.62,.60,.52),moss=(.050,.085,.018),amt=.5): # 写真の樹皮。UV は 'uvw'
    D=HB+'ph/model/jacaranda_tree/textures/jacaranda_tree_branches_'
    def f(nt,n,b,L):
        m=n.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(*tile,1); L(attr(n,'uvw').outputs['Vector'],m.inputs[0]); v=m.outputs[0]; c=tex(nt,L,D+'diff_2k.png',v); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*tint,1); L(c.outputs[0],x.inputs[6]); g=n.new('ShaderNodeTexCoord'); w=n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=3.1; w.inputs['Detail'].default_value=7; L(g.outputs['Object'],w.inputs['Vector']); q=n.new('ShaderNodeMapRange'); q.inputs[1].default_value=.50; q.inputs[2].default_value=.66; q.inputs[4].default_value=amt; L(w.outputs[0],q.inputs[0]); y=n.new('ShaderNodeMix'); y.data_type='RGBA'; L(q.outputs[0],y.inputs[0]); L(x.outputs[2],y.inputs[6]); y.inputs[7].default_value=(*moss,1); L(y.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.80; b.inputs['Specular IOR Level'].default_value=.35; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.0045; L(c.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    return mat(name,f)
def tree(s): # 幹、からまる つる、こけ、しだ
    from PIL import Image; from scipy.ndimage import gaussian_filter,map_coordinates; from mathutils import noise as N_
    r=np.random.default_rng(3); q=np.asarray(Image.open(HB+'ph/model/jacaranda_tree/textures/jacaranda_tree_branches_diff_2k.png').convert('L').resize((1024,1024)),float)/255; h_=gaussian_filter(q,2.,mode='wrap')-gaussian_filter(q,45,mode='wrap'); h_=np.clip(h_/h_.std(),-2.4,1.5)
    TL=.47; U0=lambda a,l: a/(2*np.pi)*2+.035*np.sin(l*2.3)+.02*np.sin(l*5.1+1); V0=lambda a,l: l/TL+.03*np.sin(3*a+l*3.); ht=lambda a,l: map_coordinates(h_,[((1-V0(a,l))%1)*1024,(U0(a,l)%1)*1024],order=1,mode='wrap')
    z=np.arange(-.3,3.9,.0028); P=np.c_[.03*np.sin(z*.9)+.02*np.sin(z*2.3+1),.02*np.sin(z*1.1+2),z]; B=lambda a,l: .045*np.sin(3*a+l*.7)+.030*np.sin(5*a+1.3*np.sin(l*2.1))+.018*np.sin(11*a+l*4)+.012*np.sin(l*9+2*a)+.045*ht(a+0*l,l+0*a); nu=400
    V,F=tubeV(P,.150+.006*(2-z),nu,B); a=np.linspace(0,2*np.pi,nu,endpoint=False); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; A,LL=np.meshgrid(a,L); uv=np.c_[U0(A,LL).ravel(),V0(A,LL).ravel(),0*A.ravel()]; ok=(F%nu).max(1)-(F%nu).min(1)<nu-1; o=mesh('trunk',V,F[ok],rind('bark'),attrs=dict(uvw=uv)); k=(np.arange(len(z))[:,None]*nu+np.array([nu-1,0])[None]); Vs=V[k.ravel()]; us=uv[k.ravel()].copy(); us[1::2,0]+=2; Fs=np.stack([np.arange(0,2*len(z)-2,2),np.arange(1,2*len(z)-1,2),np.arange(3,2*len(z)+1,2),np.arange(2,2*len(z),2)],1); mesh('seam',Vs,Fs,bpy.data.materials['bark'],attrs=dict(uvw=us)) # 継ぎ目の1列は、UV が巻き戻らないように別に張る
    vm=rind('vine',(1.,1.),(.46,.42,.34),amt=.25)
    for x0,y0,am,ra,sd in ((-.235,-.06,.055,.0125,1),(-.30,.10,.10,.0095,2),(.10,-.175,.05,.0075,3)): # つる: まっすぐではなく、ゆるく波うつ
        zz=np.arange(-.3,3.9,.006); n1=lambda f,q_: np.array([N_.noise(Vector((c*f,sd*7.3,q_))) for c in zz]); Pv=np.c_[x0+am*n1(.75,1.)*2+.018*n1(3.1,5.),y0+am*n1(.8,9.)*1.6+.015*n1(2.7,3.),zz]; Rv=ra*(1+.35*n1(5.,2.)+.18*n1(17.,4.)); Bv=lambda a,l: .16*np.sin(2*a+l*16)+.09*np.sin(5*a-l*31); V,F=tubeV(Pv,Rv,28,Bv); A,LL=np.meshgrid(np.linspace(0,1,28,endpoint=False),zz); mesh(f'v{sd}',V,F,vm,attrs=dict(uvw=np.c_[A.ravel()*.35+sd*.3,LL.ravel()*1.6,0*A.ravel()]))
    def parts(i,names):
        with bpy.data.libraries.load(HB+f'ph/model/{i}/{i}.blend') as (a_,b_): b_.objects=[n for n in a_.objects if n in names]
        C=[]
        for o in b_.objects: o.parent=None; o.matrix_world=Matrix(); c=bpy.data.collections.new('P_'+o.name); c.objects.link(o); C.append(c)
        return C
    def put(c,p,M,q): e=bpy.data.objects.new('i',None); e.instance_type='COLLECTION'; e.instance_collection=c; e.matrix_world=Matrix.Translation(Vector(p))@M.to_4x4()@Matrix.Scale(q,4); s.collection.objects.link(e)
    co=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty_like(co).ravel(); o.data.vertices.foreach_get('normal',no); no=no.reshape(-1,3); C=parts('moss_01',[f'moss_01_{k}_LOD0' for k in 'abcdef']); c_=r.choice(len(co),60000,replace=False); n_=0
    for i in c_: # こけ: 光の来ない左がわと、くぼみに多く
        p=co[i]; w=N_.noise(Vector((p[0]*3.,p[1]*3.,p[2]*2.2)))+.35*N_.noise(Vector(p*11))+.25*(-no[i][0])
        if w<.30+.25*r.random() or p[2]>3.4: continue
        nrm=Vector(no[i]); up=(nrm+Vector((0,0,.55+.3*r.random()))+Vector(r.normal(0,.22,3))).normalized(); M=up.to_track_quat('Z','Y').to_matrix()@Matrix.Rotation(r.uniform(0,6.28),3,'Z'); put(C[int(r.integers(6))],p-no[i]*.002,M,r.uniform(.55,1.25)); n_+=1
        if n_>=int(os.environ.get('MOSS',9000)): break
    print('こけ',n_,flush=True)
FIG=bool(os.environ.get('WHOLE')) # 草原は、草を層に分けて別に描く(sc_savanna.py)。WHOLE=1 で全部いっしょに
dark=lambda g,k: {n:(v if n!='a_C' else v*np.array([k,k,k,1.],np.float32)) for n,v in g.items()} # 黒い毛
def cam(n,t):
    if n=='climb': k=ez(131.5,141.5,t); return (.62-.18*k,-5.3+.35*k,1.02+.62*k),(.24,0,1.42+.46*k),60.,None
    k=ez(153,162.4,t); return (.12+.07*k,-5.2+1.2*k,.72+.34*k),(.10+.03*k,0,.74+.32*k),44.,None
def scene(n,npz,t,w,h,spp,fl=1.):
    s=reset(w,h,spp,5); s.unit_settings.scale_length=1.; s.render.film_transparent=True; g=np.load(npz); hq=w>1500 or 'HQ' in os.environ
    m=mat('body',lambda nt,nn,b,L:(L(attr(nn,'C').outputs['Color'],b.inputs['Base Color']),setattr(b.inputs['Roughness'],'default_value',.62 if n=='climb' else .74),setattr(b.inputs['Specular IOR Level'],'default_value',.5 if n=='climb' else .28),setattr(b.inputs['Sheen Weight'],'default_value',.3))); mesh('a',g['a_V'],g['a_F'],m,attrs=dict(C=g['a_C'],dn=g['a_dn'],dp=g['a_dp']))
    if n=='climb':
        hairs(dark(g,.45),'a',1200000 if hq else 420000,rad=.00021 if hq else .00036,fl=.045,flay=.88,clump=.55,seed=5); sky('rainforest',.9) if os.path.exists(HB+'sky/rainforest_2k.hdr') else world((.30,.40,.30),.55); sun((-.55,-1,-.62),9.,(1,.93,.70),4.); sun((.85,-.8,-.35),4.5,(.80,1.,.72),8.)
        tree(s)
    else:
        hairs(dark(g,.5),'a',1100000 if hq else 380000,rad=.00020 if hq else .00036,fl=.040*(.30+.70*fl),flay=.80,clump=.5*fl,seed=5,keep=min(1.,.30+fl),top=(.040-.012*(1-fl),1-fl)); import grass; print('草',grass.savanna()); FIG or [setattr(o,'hide_render',not -.16<py<6.) or setattr(o,'visible_camera',False) for o,py in grass.TAG] and [setattr(o,'visible_camera',False) for o in [bpy.data.objects['gd'],*grass.TREE]]; sky('qwantani_sunset',.35); sun((.05,-1,-.13),16.,(1,.62,.32),1.2); sun((.75,-.75,-.22),5.,(1,.66,.40),4.); sun((-.75,-.75,-.22),5.,(1,.66,.40),4.)
    l,T,lens,_=cam(n,t); camera(Vector(l),Vector(T),lens,None,up=(0,0,1),roll=np.radians(-4) if n=='climb' else 0.); return s
if __name__=='__main__':
    n,npz,t,out,w,h,spp=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4],*[int(x) for x in sys.argv[5:8]]; s=scene(n,npz,t,w,h,spp,float(sys.argv[8]) if len(sys.argv)>8 else 1.)
    if out.endswith('.png'): s.render.film_transparent=False; print('%.1f 秒'%go(out))
    else: keypass(); print(out,'%.1f 秒'%gokey(out))
