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
RG=[(105,9,30),(190,17,40),(300,24,54),(445,33,72),(640,44,98),(930,60,140),(1350,84,210),(2000,122,320)] # 尾根: 奥行き, 高さ, 幅
def hz(x,y): # 朝もやがたまる谷と、重なる尾根
    v=lambda a,b,q: N_.noise(Vector((a,b,q))); z=0.
    for i,(yc,h,w) in enumerate(RG): c=yc+w*1.5*v(x/(w*5.),i*3.7,.5); q=(y-c)/w; z=max(z,h*(1+.75*v(x/(w*3.1),i*5.3,2.2)+.3*v(x/(w*1.1),i*7.7,4.2))*math.exp(-q*q))
    return z+5.*v(x*.02,y*.02,3.1)
def cam(t): k=(t-123)/9.; return (-5+12*k,-30+18*k,60.-5.*k),(3+8*k,330,37.-2.*k),44.
def scene(t,w,h,spp,n=6500):
    s=reset(w,h,spp,5); s.unit_settings.scale_length=1.; s.render.film_transparent=True; s.cycles.transparent_max_bounces=12; r=np.random.default_rng(6); sky('qwantani_sunrise',.55); sun((-.12,-1,-.16),7.,(1,.66,.38),1.5); C=[]
    C=[load('searsia_burchellii','searsia_burchellii_large_LOD1'),load('searsia_burchellii','searsia_burchellii_medium_LOD1'),load('island_tree_02','island_tree_02_LOD1')]
    l,T,L=cam(127.5); pts=[]; tries=0; G_={}; cell=lambda x,y: [p for i in (-1,0,1) for j in (-1,0,1) for p in G_.get((int(x//16)+i,int(y//16)+j),())]
    while len(pts)<n and tries<90000:
        tries+=1; y=-30+1500*r.random()**1.7; x=r.uniform(-1,1)*(40+(y+60)*.62)
        d=6.2+.0042*(y+46)
        if all((x-a)**2+(y-b)**2>d*d for a,b in cell(x,y)): pts.append((x,y)); G_.setdefault((int(x//16),int(y//16)),[]).append((x,y))
    for x,y in pts:
        k=int(r.choice([0,1,2],p=[.50,.28,.22])); c,hh,ce=C[k]; e=bpy.data.objects.new('i',None); e.instance_type='COLLECTION'; e.instance_collection=c; H=r.uniform(11.,17.)*(1.55 if r.random()<.05 else 1.); q=H/hh; e.scale=(q*r.uniform(.85,1.1),q*r.uniform(.85,1.1),q); e.rotation_euler=(0,0,r.uniform(0,6.28)); e.location=(x,y,hz(x,y)); s.collection.objects.link(e)
    g=np.linspace(-1,1,260); g=np.linspace(-1,1,560); X,Y=np.meshgrid(np.sign(g)*np.abs(g)**1.3*2300,np.linspace(0,1,560)**1.5*3400-60); Z=np.array([hz(a,b) for a,b in zip(X.ravel(),Y.ravel())]); Z=Z+3.5+np.clip((Y.ravel()-900)/500,0,1)*np.array([7*abs(N_.noise(Vector((a*.045,b*.045,9.))))+4*N_.noise(Vector((a*.13,b*.13,4.))) for a,b in zip(X.ravel(),Y.ravel())]); q=np.arange(560*560).reshape(560,560); mesh('g',np.c_[X.ravel(),Y.ravel(),Z],np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4),clay((.012,.022,.009),.95)); l,T,L=cam(t); camera(Vector(l),Vector(T),L,None,up=(0,0,1)); print('木',len(pts),flush=True); return s
if __name__=='__main__':
    t,out,w,h,spp=float(sys.argv[1]),sys.argv[2],*[int(x) for x in sys.argv[3:6]]; s=scene(t,w,h,spp)
    if out.endswith('.png'): s.render.film_transparent=False; print('%.1f 秒'%go(out))
    else: keypass(); print(out,'%.1f 秒'%gokey(out))
