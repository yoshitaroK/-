"""肌・爪・産毛。形の細部(爪のくぼみ、しわ)と材質"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np; from hand import *
# ---- 材質(Blender): 色・つやは頂点に焼き付けてある(col, ro, nm)
def skin(name,sss=.22,coat=.10,radius=(1.,.34,.17),dark=1.):
    from bl import mat,attr
    def f(nt,n,b,L):
        L(attr(n,'col').outputs['Color'],b.inputs['Base Color']); L(attr(n,'ro').outputs['Fac'],b.inputs['Roughness']); b.subsurface_method='RANDOM_WALK_SKIN'; b.inputs['Subsurface Weight'].default_value=1.; b.inputs['Subsurface Radius'].default_value=radius; b.inputs['Subsurface Anisotropy'].default_value=.75; b.inputs['IOR'].default_value=1.42; m=n.new('ShaderNodeMapRange'); L(attr(n,'nm').outputs['Fac'],m.inputs[0]); m.inputs[3].default_value=sss; m.inputs[4].default_value=sss*.45; L(m.outputs[0],b.inputs['Subsurface Scale']); q=n.new('ShaderNodeMapRange'); L(attr(n,'nm').outputs['Fac'],q.inputs[0]); q.inputs[3].default_value=coat; q.inputs[4].default_value=.35; L(q.outputs[0],b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value=.2
    return mat(name,f)
def fuzz(name,V,F,den,ln,rad,seed=0,sel=None,lean=(0,-1,0),lay=.75,melanin=.35,red=.3,V0=None,dn=None,dp=None): # 産毛。den: 1cm^2 あたりの本数。V0: 生える場所を決める形(いつも同じ場所に生やす)
    import bpy; from bl import mat; r=np.random.default_rng(seed); a=V[F]; q=np.cross(a[:,2]-a[:,0],a[:,3]-a[:,1])*.5; a0=(V if V0 is None else V0)[F]; ar=np.linalg.norm(np.cross(a0[:,2]-a0[:,0],a0[:,3]-a0[:,1]),axis=1)*.5; w=ar*(1 if sel is None else sel[F].mean(1)); n=int(w.sum()*den); fi=r.choice(len(F),n,p=w/w.sum()); u,v=r.random(n),r.random(n); P=(a[fi,0]*((1-u)*(1-v))[:,None]+a[fi,1]*(u*(1-v))[:,None]+a[fi,2]*(u*v)[:,None]+a[fi,3]*((1-u)*v)[:,None]); N=nz(q[fi]); t=np.array(lean,float); t=t-N*(N@t)[:,None]; t=nz(t+r.normal(0,.35,(n,3))); l=ln*r.uniform(.5,1.35,n); K=6; s=np.linspace(0,1,K); Q=P[:,None]+N[:,None]*(l[:,None]*(s*(1-lay*s*.62)))[...,None]+t[:,None]*(l[:,None]*lay*s**1.6)[...,None]
    bw=np.stack([(1-u)*(1-v),u*(1-v),u*v,(1-u)*v],1)
    c=bpy.data.hair_curves.new(name); c.add_curves([K]*n); c.points.foreach_set('position',Q.astype(np.float32).ravel()); ra=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(rad*(1-.75*s),n).astype(np.float32)); o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o)
    for nme,D in (('dn',dn),('dp',dp)):
        if D is not None: q_=c.attributes.new(nme,'FLOAT_VECTOR','CURVE'); q_.data.foreach_set('vector',(D[F[fi]]*bw[...,None]).sum(1).astype(np.float32).ravel())
    def f(nt,nn,b,L): h=nn.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='MELANIN'; h.inputs['Melanin'].default_value=melanin; h.inputs['Melanin Redness'].default_value=red; h.inputs['Roughness'].default_value=.35; L(h.outputs[0],nn['Material Output'].inputs[0])
    c.materials.append(mat(name,f)); return o
