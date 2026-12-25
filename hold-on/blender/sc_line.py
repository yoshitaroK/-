"""手をつないだ列の場面(line1..5): python sc_line.py 場面 形.npz 時刻 出力 幅 高さ spp"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bl import *; T_=HB+'ph/tex/'
def ez(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def cloth(): 
    def f(nt,n,b,L): L(attr(n,'C').outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.82; b.inputs['Sheen Weight'].default_value=.25; b.inputs['Sheen Roughness'].default_value=.5; T=n.new('ShaderNodeBsdfTranslucent'); L(attr(n,'C').outputs['Color'],T.inputs[0]); m=n.new('ShaderNodeMath'); m.operation='MULTIPLY'; m.inputs[1].default_value=.42; L(attr(n,'C').outputs['Alpha'],m.inputs[0]); x=n.new('ShaderNodeMixShader'); L(m.outputs[0],x.inputs[0]); L(b.outputs[0],x.inputs[1]); L(T.outputs[0],x.inputs[2]); L(x.outputs[0],n['Material Output'].inputs[0]) # 逆光で透ける布
    def g(nt,n,b,L): # 布のしわと織り目(肌には出さない)
        f(nt,n,b,L); c=n.new('ShaderNodeTexCoord'); al=attr(n,'C').outputs['Alpha']; last=None
        for sc_,dt,di,st in (((24.,24.,5.),3.,.016,.85),((310.,310.,210.),2.,.0011,.8)):
            m=n.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=sc_; L(c.outputs['Object'],m.inputs[0]); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=1.; z.inputs['Detail'].default_value=dt; L(m.outputs[0],z.inputs['Vector']); q=n.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=st; L(al,q.inputs[0]); u=n.new('ShaderNodeBump'); u.inputs['Distance'].default_value=di; L(q.outputs[0],u.inputs['Strength']); L(z.outputs[0],u.inputs['Height']); last and L(last,u.inputs['Normal']); last=u.outputs[0]
        L(last,b.inputs['Normal']); [L(last,x.inputs['Normal']) for x in n if x.type=='BSDF_TRANSLUCENT']
    return mat('cloth',g if os.environ.get('CLOTH','1')=='1' else f)
def tex(nt,L,path,vec=None,nonc=False,scale=1.): 
    e=nt.nodes.new('ShaderNodeTexImage'); e.image=bpy.data.images.load(path,check_existing=True)
    if nonc: e.image.colorspace_settings.name='Non-Color'
    if vec is not None: L(vec,e.inputs['Vector'])
    return e
def pbr(name,tid,scale,tint=(1,1,1),bump=.02,rough=(0,1),sat=1.,spec=.5): # Poly Haven の素材を世界座標(XY)で貼る
    def f(nt,n,b,L):
        g=n.new('ShaderNodeTexCoord'); m=n.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(scale,)*3; L(g.outputs['Object'],m.inputs[0]); v=m.outputs[0]; d=T_+tid+'/'; ex=lambda k: next((d+k+e for e in ('.jpg','.png','.exr') if os.path.exists(d+k+e)),None); c=tex(nt,L,ex('Diffuse'),v); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*tint,1); hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; L(c.outputs[0],hs.inputs['Color']); L(hs.outputs[0],x.inputs[6]); L(x.outputs[2],b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value=spec
        r=tex(nt,L,ex('Rough'),v,True); q=n.new('ShaderNodeMapRange'); q.inputs[3].default_value,q.inputs[4].default_value=rough; L(r.outputs[0],q.inputs[0]); L(q.outputs[0],b.inputs['Roughness'])
        if ex('Displacement'): h=tex(nt,L,ex('Displacement'),v,True); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1.; bp.inputs['Distance'].default_value=bump; L(h.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    return mat(name,f)
def sky(name,st=1.,az=0.): hdri(HB+f'sky/{name}_2k.hdr',st,rot=np.radians(270+az),cam=True) # 太陽の方位を +Y に
def strands(name,V,F,T,C,V0,dn,dp,den,rad=.00022,seed=0,gray=None,fl=.015,flay=.62,keep=None,clump=0.,top=None,edge=.034): # 髪と毛皮。T: 1 短い 2 ちぢれ 3 長い 4 毛皮
    r=np.random.default_rng(seed); nz=lambda v: v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12); t=T[F].min(1); a0=V0[F]; ar=np.linalg.norm(np.cross(a0[:,2]-a0[:,0],a0[:,3]-a0[:,1]),axis=1)*.5; w=ar*np.array([0,1.,1.5,.28,.26])[np.clip(t,0,4).astype(int)]; n=int(w.sum()*den); fi=r.choice(len(F),n,p=w/w.sum()); u,v=r.random(n),r.random(n); bw=np.stack([(1-u)*(1-v),u*(1-v),u*v,(1-u)*v],1); a=V[F[fi]]; P=(a*bw[...,None]).sum(1); N=nz(np.cross(a[:,2]-a[:,0],a[:,3]-a[:,1])); ty=t[fi].astype(int); down=np.array([0,-.12,-1.]); d=down-N*(N@down)[:,None]; d=nz(d+r.normal(0,1,(n,3))*np.array([0,.30,1.5,.10,.35])[ty][:,None]); l=np.array([0,.013,.024,.055,fl])[ty]*r.uniform(.55,1.35,n); lay=np.array([0,.80,.25,.97,flay])[ty]; hs=t[fi]>4.2 if top else np.zeros(n,bool) # hs: 頭の毛(長さ, ちぢれ 0〜1)
    hv=np.isin(np.asarray(T,float),(1.,2.)); hf=hv[F]; bi=np.unique(F[hf.any(1)&~hf.all(1)]); bi=bi[~hv[bi]]; thin=np.ones(n) # 生えぎわは、短く、まばらに
    if edge and len(bi):
        from scipy.spatial import cKDTree; hr_=(ty==1)|(ty==2); e_=np.clip(cKDTree(V[bi]).query(P)[0]/edge,0,1); l=np.where(hr_,l*(.20+.80*e_**.8),l); thin=np.where(hr_,.30+.70*np.clip(e_*1.8,0,1),1.)
    if top: l=np.where(hs,l/fl*top[0],l); lay=np.where(hs,flay*(1-top[1])+.30*top[1],lay)
    K=8; s=np.linspace(0,1,K); wind=np.array([-.25,-.1,0])*np.array([0,.2,.05,.55,.25])[ty][:,None]; Q=P[:,None]+N[:,None]*(l[:,None]*s*(1-lay[:,None]*s*.6))[...,None]+(d+wind)[:,None]*(l[:,None]*lay[:,None]*s**1.4)[...,None]; q=r.uniform(0,6.28,n)[:,None]+s*r.uniform(5,11,n)[:,None]; e1=nz(np.cross(d,N)); cu=(np.where(ty==2,.0045,0)+(hs*.0042*top[1] if top else 0))[:,None]*np.minimum(1,s*3); Q=Q+e1[:,None]*(cu*np.cos(q))[...,None]+N[:,None]*(cu*np.sin(q))[...,None]
    if clump>0: # 毛束に寄せる
        nc=max(1,n//36); ci=r.choice(n,nc,replace=False); from scipy.spatial import cKDTree; k_=ci[cKDTree(P[ci]).query(P)[1]]; w_=(clump*s**1.2)[None,:,None]; Q=Q+((Q[k_]-P[k_][:,None])+(P[k_]*.72+P*.28)[:,None]-Q)*w_
    if keep is not None or thin.min()<1: m_=(r.random(n)<thin*(1. if keep is None else keep))|hs; Q,P,ty,fi,bw=Q[m_],P[m_],ty[m_],fi[m_],bw[m_]; n=len(P)
    c=bpy.data.hair_curves.new(name); c.add_curves([K]*n); c.points.foreach_set('position',Q.astype(np.float32).ravel()); ra=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',(np.array([0,1,1,1,1.7])[ty][:,None]*rad*(1-.7*s)).astype(np.float32).ravel()); o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o); cc=(C[F[fi],:3]*bw[...,None]).sum(1)
    for nm,D in (('dn',dn),('dp',dp)): q_=c.attributes.new(nm,'FLOAT_VECTOR','CURVE'); q_.data.foreach_set('vector',(D[F[fi]].astype(np.float32)*bw[...,None]).sum(1).astype(np.float32).ravel())
    q_=c.attributes.new('hc','FLOAT_COLOR','CURVE'); q_.data.foreach_set('color',np.c_[np.clip(cc*r.uniform(.6,1.2,n)[:,None]*.8,0,1),np.ones(n)].astype(np.float32).ravel())
    def f(nt,nn,b,L): h=nn.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='COLOR'; L(attr(nn,'hc').outputs['Color'],h.inputs['Color']); h.inputs['Roughness'].default_value=.32; L(h.outputs[0],nn['Material Output'].inputs[0])
    c.materials.append(mat(name,f)); return o
def hairs(g,n,den=60000,**k): return strands('hair_'+n,g[n+'_V'],g[n+'_F'],g[n+'_T'],g[n+'_C'],g[n+'_V0'],g[n+'_dn'],g[n+'_dp'],den,**k)
def people(g,names='a',m=None):
    m=m or cloth(); return {n:mesh('p_'+n,g[n+'_V'],g[n+'_F'],m,attrs=dict(C=g[n+'_C'],dn=g[n+'_dn'],dp=g[n+'_dp'])) for n in names}
def inst(o,x,y=0.,z=0.,rz=0.): q=o.copy(); bpy.context.scene.collection.objects.link(q); q.location=(x,y,z); q.rotation_euler=(0,0,rz); return q
def scene(sc,npz,t,w,h,spp):
    s=reset(w,h,spp,4); s.unit_settings.scale_length=1.; s.render.film_transparent=True; g=np.load(npz); V3=Vector
    def rim(p=9.,el=11,az=34,c=(1,.62,.34)): return [sun((np.sin(np.radians(a)),-np.cos(np.radians(a)),-np.tan(np.radians(el))),p,c,2.) for a in (az,-az)] # 左右の後ろから縁を光らせる
    def only(L,obs): # その光を、人だけに当てる
        c=bpy.data.collections.new('only'); [c.objects.link(o) for o in obs]
        for o in L: o.light_linking.receiver_collection=c; o.light_linking.blocker_collection=c
    if sc=='line1': # 握った手から引いていく
        sky('rocky_ridge',.10); rim(); sun((.0,-1,-np.tan(np.radians(5.2))),7.,(1,.66,.36),.9); people(g); hairs(g,'a',90000); mesh('g',g['g_V'],g['g_F'],pbr('sand','dry_ground_01',.35,(.34,.29,.25),.02)); M=V3(g['a_M'][0]); k=ez(179.4,186.4,t); D=1.05+3.5*k**1.15; T=M.lerp(V3((float(g['a_x'][2])+.1,0,.80)),k); p=T+V3((-.10+.55*k,-D,-.09*D+.02)); camera(p,T+V3((0,0,.015*D)),50,2.0+1.5*k,D,up=(0,0,1))
    if sc=='line2': # 列にそって進む
        sky('industrial_sunset_02',.12); rim(); sun((.0,-1,-np.tan(np.radians(4.))),7.,(1,.60,.30),.9); people(g); hairs(g,'a',60000,rad=.0003); mesh('g',g['g_V'],g['g_F'],pbr('sand','dry_ground_01',.35,(.34,.29,.25),.02)); x=g['a_x']; u=(t-186)/6; X=float(x.min())+2.6+u*5.2; D=4.1-.35*u; camera(V3((X-.35,-D,.62)),V3((X+.15,0,.97)),42,2.4,D,up=(0,0,1))
    if sc=='line3': # 水鏡の上の長い列
        sky('belfast_sunset',.45); rim(5.); sun((.12,-1,-np.tan(np.radians(4.))),3.,(1,.62,.42),1.5); P=people(g,'abc'); X=0; order='cabcabca'; L={n:(float(g[n+'_x'].min()),float(g[n+'_x'].max())) for n in 'abc'}; X=-46.
        for i,n in enumerate(order): lo,hi=L[n]; q=inst(P[n],X-lo); X+=hi-lo+.72
        for n in P: P[n].location=(0,-900,-50)
        def f(nt,n,b,L_): b.inputs['Base Color'].default_value=(.035,.03,.032,1); b.inputs['Roughness'].default_value=.045; b.inputs['IOR'].default_value=1.6; b.inputs['Specular IOR Level'].default_value=1.; c=n.new('ShaderNodeTexCoord'); m=n.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(.5,1.6,1); L_(c.outputs['Object'],m.inputs[0]); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=1.4; z.inputs['Detail'].default_value=5; L_(m.outputs[0],z.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.02; L_(z.outputs[0],bp.inputs['Height']); L_(bp.outputs[0],b.inputs['Normal'])
        mesh('w',[[-3000,-200,0],[3000,-200,0],[3000,9000,0],[-3000,9000,0]],[[0,1,2,3]],mat('water',f)); u=(t-192)/6; camera(V3((-14+3.2*u,-21+2.*u,1.05+.25*u)),V3((-13.2+3.6*u,0,.86)),42,5.6,21-2.*u,up=(0,0,1))
    if sc in ('line4','line5'): # 砂丘の稜線をどこまでも続く列
        XF[0]=True; A4=float(os.environ.get('AZ','50')) # line4 の太陽の方位(+Y から +X へ)
        sky({'line4':'rocky_ridge','line5':'kloppenheim_06'}[sc],{'line4':.42,'line5':.35}[sc],A4 if sc=='line4' else 0.); el={'line4':8.,'line5':6.}[sc]; az=np.radians(A4 if sc=='line4' else 0.); sun((-np.sin(az),-np.cos(az),-np.tan(np.radians(el))),{'line4':13.,'line5':14.}[sc],(1,.62,.36),.7); P=people(g,'abc'); [setattr(P[n],'location',(0,-9000,-500)) for n in P]
        Q=[inst(P['abc'[int(n)]],x,y,z,rz) for x,y,z,rz,n in g['inst']]; R_=float(os.environ.get('RIM','26')) # 前の列にも、朝日の縁取りを
        if os.environ.get('HAIR','1')=='1': # カメラに近い列には、髪を1本ずつ
            c=g['cam']; e=np.array([np.interp(t,c[:,0],c[:,k]) for k in (1,2,3)]); hh={n:hairs(g,n,float(os.environ.get('DEN','16000')),rad=.0006) for n in 'abc'}; Q+=[inst(hh['abc'[int(n)]],x,y,z,rz) for x,y,z,rz,n in g['inst'] if abs(y-e[1])<60 and abs(x-e[0])<60]; [setattr(o,'location',(0,-9000,-500)) for o in hh.values()]
        if R_ and sc=='line4': a_=np.radians(A4+8); only([sun((-np.sin(a_),-np.cos(a_),-np.tan(np.radians(14.))),R_,(1,.66,.38),2.)],Q)
        if R_ and sc=='line5': only(rim(R_,9,30,(1,.60,.30)),Q)
        mesh('g',g['g_V'],g['g_F'],pbr('dune','aerial_sand',.11,(.86,.62,.44),.05,(.6,1))); 
        mesh('g2',g['h_V'],g['h_F'],clay((.40,.27,.18),.9))
        c=g['cam']; tt=c[:,0]; q=[float(np.interp(t,tt,c[:,k])) for k in range(1,8)]; camera(V3(q[:3]),V3(q[3:6]),q[6],None,up=(0,0,1))
    return s
if __name__=='__main__':
    sc,npz,t,out,w,h,spp=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4],*[int(x) for x in sys.argv[5:8]]; s=scene(sc,npz,t,w,h,spp)
    if out.endswith('.png'): s.render.film_transparent=False; print('%.1f 秒'%go(out))
    else: keypass(); print(out,'%.1f 秒'%gokey(out))
