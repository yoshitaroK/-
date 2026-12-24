"""朝もやの森を上から(canopy): python sc_canopy.py 時刻 出力 幅 高さ spp"""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sc_line import *
from mathutils import noise as N_
def load(i,name,loc=None): # Poly Haven の木を1つだけ読み込む(まとめて部品にして、たくさん並べる)
    with bpy.data.libraries.load(HB+f'ph/model/{i}/{i}.blend') as (a,b): b.objects=[n for n in a.objects if n==name]
    o=b.objects[0]; o.parent=None
    for m in o.data.materials: # 葉を濃く、深い緑に
        if not m or not m.node_tree: continue
        nt=m.node_tree
        for n in [n for n in nt.nodes if n.type=='BSDF_PRINCIPLED']:
            k=n.inputs['Base Color']; l=k.links[0].from_socket if k.links else None; x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1.; x.inputs[7].default_value=(.30,.46,.26,1); (nt.links.new(l,x.inputs[6]) if l else setattr(x.inputs[6],'default_value',k.default_value)); nt.links.new(x.outputs[2],k)
    o.matrix_world=Matrix(); c=bpy.data.collections.new('T_'+name); c.objects.link(o); v=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); print(name,len(o.data.polygons),v.min(0).round(1),v.max(0).round(1),flush=True); return c,v.max(0)[2]-v.min(0)[2],(v.max(0)+v.min(0))[:2]/2
RG=[(110,9,30),(205,19,42),(325,33,60),(485,50,84),(730,64,122),(1090,92,180),(1650,140,270),(2600,225,430),(4000,370,680)] # 尾根: 奥行き, 高さ, 幅
def hz(x,y):
    v=lambda a,b,q: N_.noise(Vector((a,b,q))); z=0.
    for i,(yc,h,w) in enumerate(RG):
        c=yc+w*1.5*v(x/(w*5.),i*3.7,.5); q=(y-c)/w
        if abs(q)<3: z=max(z,h*(1+.95*v(x/(w*3.1),i*5.3,2.2)+.42*v(x/(w*1.1),i*7.7,4.2)+.18*v(x/(w*.42),i*2.9,6.2))*math.exp(-q*q))
    return z+5.*v(x*.02,y*.02,3.1)
def cam(t): k=(t-123)/9.; return (-5+12*k,-30+20*k,64.-5.*k),(3+8*k,330,49.-2.*k),40.
def scene(t,w,h,spp,n=12000,mix=None):
    s=reset(w,h,spp,5); s.unit_settings.scale_length=1.; s.render.film_transparent=True; s.cycles.transparent_max_bounces=12; r=np.random.default_rng(6); sky('qwantani_sunrise',.55); sun((-.12,-1,-.16),7.,(1,.66,.38),1.5)
    K=[('jacaranda_tree','jacaranda_tree_LOD1',(13,20)),('searsia_burchellii','searsia_burchellii_large_LOD1',(12,17)),('island_tree_02','island_tree_02_LOD1',(12,18))]; D=[load(a,b) for a,b,_ in K]
    l,T,L=cam(127.5); pts=[]; tries=0; G_={}; cell=lambda x,y: [p for i in (-1,0,1) for j in (-1,0,1) for p in G_.get((int(x//24)+i,int(y//24)+j),())]
    while len(pts)<n and tries<260000:
        tries+=1; y=-30+3000*r.random()**1.7; x=r.uniform(-1,1)*(50+(y+60)*.62); d=6.3+.0040*(y+46)
        if all((x-a)**2+(y-b)**2>d*d for a,b in cell(x,y)): pts.append((x,y)); G_.setdefault((int(x//24),int(y//24)),[]).append((x,y))
    for x,y in pts:
        k=int(r.choice([0,1,2],p=[.62,.20,.18])); c,hh,ce=D[k]; e=bpy.data.objects.new('i',None); e.instance_type='COLLECTION'; e.instance_collection=c; H_=r.uniform(*K[k][2])*(1.55 if r.random()<.05 else 1.)*(1+min(y,2200)/3200); q=H_/hh; e.scale=(q*r.uniform(.9,1.15),q*r.uniform(.9,1.15),q); e.rotation_euler=(r.normal(0,.05),r.normal(0,.05),r.uniform(0,6.28)); e.location=(x-0*ce[0],y,hz(x,y)); s.collection.objects.link(e)
    g=np.linspace(-1,1,700); X,Y=np.meshgrid(np.sign(g)*np.abs(g)**1.3*3600,np.linspace(0,1,560)**1.6*5200-60); Z=np.array([hz(a,b) for a,b in zip(X.ravel(),Y.ravel())]); Z=Z+3.5+np.clip((Y.ravel()-900)/900,0,1)*np.array([22*abs(N_.noise(Vector((a*.030,b*.030,9.))))+13*N_.noise(Vector((a*.075,b*.075,4.))) for a,b in zip(X.ravel(),Y.ravel())]); q=np.arange(560*700).reshape(560,700); mesh('g',np.c_[X.ravel(),Y.ravel(),Z],np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4),clay((.006,.012,.005),1.)); l,T,L=cam(t); camera(Vector(l),Vector(T),L,None,up=(0,0,1)); print('木',len(pts),tries,flush=True); return s
if __name__=='__main__':
    t,out,w,h,spp=float(sys.argv[1]),sys.argv[2],*[int(x) for x in sys.argv[3:6]]; s=scene(t,w,h,spp)
    if out.endswith('.png'): s.render.film_transparent=False; print('%.1f 秒'%go(out))
    else: keypass(); print(out,'%.1f 秒'%gokey(out))
