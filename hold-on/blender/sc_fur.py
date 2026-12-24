"""毛皮をにぎる手(fur): python sc_fur.py 下ごしらえ.npz 時刻 出力 幅 高さ spp"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bl import *; import skin as K
def ez(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def curves(name,X,rad,mt,taper=.8,seed=0): # X: (本数, 点, 3)
    n,k=X.shape[:2]; c=bpy.data.hair_curves.new(name); c.add_curves([k]*n); c.points.foreach_set('position',X.astype(np.float32).ravel()); r=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); s=np.linspace(0,1,k); v=np.random.default_rng(seed).uniform(.7,1.25,n)[:,None]*rad*(1-taper*s**1.4)[None]; r.data.foreach_set('value',v.astype(np.float32).ravel()); o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o); c.materials.append(mt); return o
def hair(name,mel,red,rough=.30,rr=.35,coat=0.,tint=(1,1,1)):
    def f(nt,n,b,L):
        h=n.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='MELANIN'; h.inputs['Melanin'].default_value=mel; h.inputs['Melanin Redness'].default_value=red; h.inputs['Roughness'].default_value=rough; h.inputs['Radial Roughness'].default_value=rr; h.inputs['Random Color'].default_value=.35; h.inputs['Random Roughness'].default_value=.2; h.inputs['Tint'].default_value=(*tint,1); i=n.new('ShaderNodeHairInfo'); L(i.outputs['Random'],h.inputs['Random']); L(h.outputs[0],n['Material Output'].inputs[0])
    return mat(name,f)
def cam(t): k=ez(141,153.5,t); d=Vector((-.30+.22*k,.42+.10*k,1.)).normalized(); T=Vector((-.45+.25*k,2.75+.30*k,.75)); return T+d*(37-11*k),T,100,2.4,Vector((-.2,3.2,1.75)),(0,1,0)
def scene(npz,t,w,h,spp):
    s=reset(w,h,spp,7); s.render.film_transparent=True; s.cycles.transparent_max_bounces=48; world((.05,.085,.045),.9); g=np.load(npz); mesh('h',g['h_V'],g['h_F'],K.skin('ape',.10,.12),attrs={k:g['h_'+k] for k in ('col','ro','nm')})
    a=Vector((0,2.6,.9)); bh=hair('fur',.86,.42); curves('fur',g['fur'],.0052,bh,.85,1); curves('tuft',g['tuft'],.0050,bh,.85,2)
    K.fuzz('arm',g['h_V'],g['h_F'],150,1.5,.0040,3,sel=g['h_sel'],lean=(0,-1,.05),lay=.86,melanin=.88,red=.4,V0=g['h_V0'])
    # 母の体の地肌
    u,v=np.meshgrid(np.linspace(0,2*np.pi,160,endpoint=False),np.linspace(.02,np.pi-.02,90)); import fur_const as FC; P=np.stack([FC.EC[0]+FC.ER[0]*.995*np.sin(v)*np.cos(u),FC.EC[1]+FC.ER[1]*.995*np.cos(v),FC.EC[2]+FC.ER[2]*.995*np.sin(v)*np.sin(u)],-1).reshape(-1,3); q=np.arange(160*90).reshape(90,160); F=np.stack([q[:-1],np.roll(q,-1,1)[:-1],np.roll(q,-1,1)[1:],q[1:]],-1).reshape(-1,4); mesh('body',P,F,clay((.045,.032,.026),.5))
    area(a+Vector((-9,20,-13)),a,7,52000,(1,.80,.46)); area(a+Vector((-14,17,9)),a,9,9500,(1,.88,.62)); area(a+Vector((17,5,10)),a,14,2600,(.62,.92,.66)); area(a+Vector((13,15,-12)),a,6,26000,(.95,1.,.62)); p,T,lens,fs,fo,up=cam(t); q=(p-T).normalized(); camera(p,T,lens,fs,(p-fo).dot(q),up=up); return s
if __name__=='__main__':
    npz,t,out,w,h,spp=sys.argv[1],float(sys.argv[2]),sys.argv[3],*[int(x) for x in sys.argv[4:7]]; s=scene(npz,t,w,h,spp)
    if out.endswith('.png'): s.render.film_transparent=False; print('%.1f 秒'%go(out))
    else: keypass(); print(out,'%.1f 秒'%gokey(out))
