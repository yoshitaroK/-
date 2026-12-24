"""肌・爪・産毛。形の細部(爪のくぼみ、しわ)と材質"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np; from hand import *; from scipy.interpolate import LinearNDInterpolator
NAIL=dict(thumb=1.25,index=1.0,middle=1.04,ring=.98,pinky=.80)
def distal(H,V,f): # 指先の骨の向きと、曲げたあとの断面の座標
    i=FN.index(f); k=np.where((H.lab==i)&(H.dj[f][2]>0))[0]; r=H.V[k]; J=H.J[f]; d=nz(J[3]-J[2]); c=r.mean(0); q=V[k]; U,_,Vt=np.linalg.svd((r-c).T@(q-q.mean(0))); D=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); R=(U@D@Vt); side=H.ax[f][2]; dor=np.cross(side,d); ref=np.array([-.45,.1,-.9]) if f=='thumb' else np.array([0,0,-1.]); dor=dor*np.sign(dor@ref); T=lambda p:(p-c)@R+q.mean(0); return k,T(J[3][None])[0],d@R,dor@R,side@R
def nails(H,V,F,scale,shape=(.60,.80),wl=1.,only=None,free=.05):
    """V(曲げた形)に爪のくぼみと縁を作り、爪の板を返す。scale: 指の太さの基準(cm)"""
    V=V.copy(); N=normals(V,F); out=[]; mask=np.zeros(len(V)); fold=np.zeros(len(V))
    for f in (only or FN):
        k,o,d,n,b=distal(H,V,f); g=NAIL[f]*scale; W2=.52*g*wl; L=1.08*g; P=V[k]-o; h=P@d; r=np.sqrt((P@n)**2+(P@b)**2); ph=np.arctan2(P@b,P@n); top=h.max(); R=np.median(r[(np.abs(ph)<.5)&(h<top-.45*g)&(h>top-1.4*g)]); x=ph*R; y=h-(top-.10*g) # x:横, y: 先端=0 から根元へ負
        def sd(x,y): # 爪の輪郭までの距離(内側が負): 角の丸い四角、根元は半円
            q=np.stack([np.abs(x)-(W2-.30*W2),np.abs(y+L/2)-(L/2-.36*W2)],-1); rr=.36*W2; e=np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(np.maximum(q[...,0]+.0,q[...,1]),0); return e-rr
        s=sd(x,y); w=g; pr=sm(.10*g,-.30*g,y+0*s); dz=-.045*g*sm(.02*g,-.10*g,s)+.050*g*np.exp(-((s-.055*g)/(.055*g))**2)*sm(-.05*g,-.35*g,y); m=(np.abs(ph)<1.9)&(h>top-2.2*g); V[k]+=N[k]*(dz*m)[:,None]; mask[k]=np.maximum(mask[k],sm(.05*g,-.02*g,s)*m); fold[k]=np.maximum(fold[k],np.exp(-((s-.03*g)/(.07*g))**2)*m)
        P2=V[k]-o; ok=np.abs(ph)<1.7; I=LinearNDInterpolator(np.c_[x[ok],y[ok]],np.c_[P2[ok]@n,P2[ok]@b,P2[ok]@d,x[ok]]); nu,nv=49,61; u=np.linspace(-1,1,nu); v=np.linspace(0,1,nv); UU,VV=np.meshgrid(u,v); X=UU*W2; Y=-L+VV*(L+free*g)
        lim=W2*np.sqrt(np.clip(1-np.clip((-Y-(L-.62*W2))/(.62*W2),0,1)**2*.86,0,1))*(1-.10*np.clip((Y+.2*W2)/(.2*W2+free*g),0,1)**2); X=UU*lim; A=R*1.0
        yy=np.linspace(-L,-.15*g,12); hh=np.array([np.nanmean(I(np.array([0.,.08*g,-.08*g]),np.full(3,q))[:,0]) for q in yy]); cf=np.polyfit(yy,hh,2); H0=np.polyval(cf,np.clip(Y,-L,-.1*g))+np.clip(Y+.1*g,0,9)*(-.10); curv=X**2/(2*A*.92); Z=H0+.052*g-curv-.05*g*sm(.70,1.,np.abs(UU))*sm(.0,-.4*g,Y)-.055*g*sm(.16,0.,VV); PT=o+Z[...,None]*n+X[...,None]*b+(Y+top-.10*g)[...,None]*d
        a=np.arange(nu*nv).reshape(nv,nu); G=np.stack([a[:-1,:-1],a[:-1,1:],a[1:,1:],a[1:,:-1]],-1).reshape(-1,4); G=G if np.cross(b,d)@n>0 else G[:,::-1]; T=PT.reshape(-1,3); under=T-n*.030*g-(sm(.7,1,np.abs(UU))*0).reshape(-1,1)*n; e=np.concatenate([a[0,:],a[1:,-1],a[-1,-2::-1],a[-2:0:-1,0]]); m0=nu*nv; S=np.stack([e,np.roll(e,-1),np.roll(e,-1)+m0,e+m0],1); S=S if np.cross(b,d)@n<0 else S[:,::-1]; VV_=np.r_[VV.ravel(),VV.ravel()]; UU_=np.r_[UU.ravel(),UU.ravel()]; out.append((np.r_[T,under],np.r_[G,G[:,::-1]+m0,S],UU_,VV_,f))
    return V,mask,fold,out
def dense(H,V,extra,lv=2,keep=None): # 細かく分ける。extra: 頂点ごとの値の表
    F=H.F; 
    if keep is not None: ix=np.cumsum(keep)-1; F=ix[F[keep[F].all(1)]]; V=V[keep]; extra=extra[keep]
    D=np.c_[V,extra]
    for _ in range(lv): D,F=cc(D,F)
    return D[:,:3],F,D[:,3:]
def attrs(H): # 肌の色むらに使う値: 関節の近さ, 指先の近さ, 甲(+1)/ひら(-1)
    h,ph,rd=H.chain(); jp=np.zeros(len(h)); 
    for i,f in enumerate(FN):
        for j in range(3): jp=np.maximum(jp,(H.lab==i)*np.exp(-(H.dj[f][j]/(.9*H.sc))**2)*(1 if j else .7)*sm(6.*H.sc,3*H.sc,np.linalg.norm(H.V-H.J[f][j],axis=1)))
    return np.c_[jp,np.exp(-h/(1.1*H.sc)),np.cos(ph)*(h<90),h,ph]
# ---- 材質(Blender) ----
def skin_mat(name='skin',tone=(.55,.30,.20),red=(.62,.17,.11),sss=.22,rough=.44,scale=1.,relief=1.,mottle=.5,coat=.12,dark=0.):
    from bl import mat
    def f(nt,n,b,L):
        A=lambda s:(lambda q:(setattr(q,'attribute_name',s),q)[1])(n.new('ShaderNodeAttribute')); rest=A('rest'); jp=A('jp'); tp=A('tp'); 
        def math(op,a,b_=None,clamp=False): m=n.new('ShaderNodeMath'); m.operation=op; m.use_clamp=clamp; [(L(x,m.inputs[i]) if hasattr(x,'links') else setattr(m.inputs[i],'default_value',x)) for i,x in enumerate((a,b_)) if x is not None]; return m.outputs[0]
        def noise(sc,det=4,ro=.55,dist=0.): t=n.new('ShaderNodeTexNoise'); L(rest.outputs['Vector'],t.inputs['Vector']); t.inputs['Scale'].default_value=sc/scale; t.inputs['Detail'].default_value=det; t.inputs['Roughness'].default_value=ro; t.inputs['Distortion'].default_value=dist; return t.outputs['Fac'] if 'Fac' in t.outputs else t.outputs[0]
        def mix(fa,a,b_,bt='MIX'): m=n.new('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type=bt; (L(fa,m.inputs[0]) if hasattr(fa,'links') else setattr(m.inputs[0],'default_value',fa)); [(L(x,m.inputs[i]) if hasattr(x,'links') else setattr(m.inputs[i],'default_value',(*x,1))) for i,x in ((6,a),(7,b_))]; return m.outputs[2]
        big=noise(1.1,3); mid=noise(5.,4); r=math('ADD',math('MULTIPLY',jp.outputs['Fac'],.42),math('MULTIPLY',tp.outputs['Fac'],.50)); r=math('ADD',r,math('MULTIPLY',math('SUBTRACT',big,.5),mottle*1.5)); r=math('ADD',r,math('MULTIPLY',math('SUBTRACT',mid,.5),mottle*.6),clamp=True); c=mix(r,tone,red); c=mix(math('MULTIPLY',math('SUBTRACT',noise(16.,3),.35),.35,clamp=True),c,tuple(x*.72 for x in tone)); L(c,b.inputs['Base Color'])
        b.subsurface_method='RANDOM_WALK_SKIN'; b.inputs['Subsurface Weight'].default_value=1.; b.inputs['Subsurface Radius'].default_value=(1.,.34,.17); b.inputs['Subsurface Scale'].default_value=sss; b.inputs['Subsurface Anisotropy'].default_value=.75; b.inputs['IOR'].default_value=1.42
        rr=math('ADD',math('MULTIPLY',math('SUBTRACT',noise(22.,3),.5),.22),rough); L(rr,b.inputs['Roughness']); b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.28
        # 肌理: 細かい網目のしわ + 毛穴
        vo=n.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; mp=n.new('ShaderNodeVectorMath'); mp.operation='ADD'; nn=n.new('ShaderNodeTexNoise'); L(rest.outputs['Vector'],nn.inputs['Vector']); nn.inputs['Scale'].default_value=9/scale; sc=n.new('ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs['Scale'].default_value=.10*scale; L(nn.outputs['Color'] if 'Color' in nn.outputs else nn.outputs[1],sc.inputs[0]); L(rest.outputs['Vector'],mp.inputs[0]); L(sc.outputs[0],mp.inputs[1]); L(mp.outputs[0],vo.inputs['Vector']); vo.inputs['Scale'].default_value=13./scale; e=n.new('ShaderNodeMapRange'); L(vo.outputs['Distance'],e.inputs['Value']); e.inputs['From Max'].default_value=.10; v2=n.new('ShaderNodeTexVoronoi'); v2.feature='DISTANCE_TO_EDGE'; L(mp.outputs[0],v2.inputs['Vector']); v2.inputs['Scale'].default_value=34./scale; e2=n.new('ShaderNodeMapRange'); L(v2.outputs['Distance'],e2.inputs['Value']); e2.inputs['From Max'].default_value=.12
        hh=math('ADD',math('MULTIPLY',e.outputs[0],.55),math('ADD',math('MULTIPLY',e2.outputs[0],.22),math('MULTIPLY',noise(60.,3),.35))); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=min(1,.55*relief); bp.inputs['Distance'].default_value=.0045*scale*relief; L(hh,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    return mat(name,f)
def nail_mat(name='nail',tone=(.72,.38,.30),sss=.10):
    from bl import mat
    def f(nt,n,b,L):
        a=n.new('ShaderNodeAttribute'); a.attribute_name='nv'; r=n.new('ShaderNodeValToRGB'); L(a.outputs['Fac'],r.inputs[0]); e=r.color_ramp.elements; e[0].position=.10; e[0].color=(min(1,tone[0]*1.25),min(1,tone[1]*1.7),min(1,tone[2]*1.8),1); e[1].position=.26; e[1].color=(*tone,1); q=e.new(.90); q.color=(*tone,1); q=e.new(.955); q.color=(.86,.76,.66,1); L(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.26; b.subsurface_method='RANDOM_WALK'; b.inputs['Subsurface Weight'].default_value=1; b.inputs['Subsurface Radius'].default_value=(1,.5,.35); b.inputs['Subsurface Scale'].default_value=sss; b.inputs['Coat Weight'].default_value=.35; b.inputs['Coat Roughness'].default_value=.12
        u=n.new('ShaderNodeAttribute'); u.attribute_name='nu'; w=n.new('ShaderNodeTexNoise'); w.noise_dimensions='1D'; L(u.outputs['Fac'],w.inputs['W']); w.inputs['Scale'].default_value=14; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.004; L(w.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    return mat(name,f)
def fuzz(name,V,F,den,ln,rad,seed=0,sel=None,lean=(0,-1,0),lay=.75,melanin=.35,red=.3): # 産毛。den: 1cm^2 あたりの本数
    import bpy; from bl import mat; r=np.random.default_rng(seed); a=V[F]; q=np.cross(a[:,2]-a[:,0],a[:,3]-a[:,1])*.5; ar=np.linalg.norm(q,axis=1); w=ar*(1 if sel is None else sel[F].mean(1)); n=int(w.sum()*den); fi=r.choice(len(F),n,p=w/w.sum()); u,v=r.random(n),r.random(n); P=(a[fi,0]*((1-u)*(1-v))[:,None]+a[fi,1]*(u*(1-v))[:,None]+a[fi,2]*(u*v)[:,None]+a[fi,3]*((1-u)*v)[:,None]); N=nz(q[fi]); t=np.array(lean,float); t=t-N*(N@t)[:,None]; t=nz(t+r.normal(0,.35,(n,3))); l=ln*r.uniform(.5,1.35,n); K=6; s=np.linspace(0,1,K); Q=P[:,None]+N[:,None]*(l[:,None]*(s*(1-lay*s*.62)))[...,None]+t[:,None]*(l[:,None]*lay*s**1.6)[...,None]
    c=bpy.data.hair_curves.new(name); c.add_curves([K]*n); c.points.foreach_set('position',Q.astype(np.float32).ravel()); ra=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(rad*(1-.75*s),n).astype(np.float32)); o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o)
    def f(nt,nn,b,L): h=nn.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='MELANIN'; h.inputs['Melanin'].default_value=melanin; h.inputs['Melanin Redness'].default_value=red; h.inputs['Roughness'].default_value=.35; L(h.outputs[0],nn['Material Output'].inputs[0])
    c.materials.append(mat(name,f)); return o
