"""Blender(Cycles)の共通の道具"""
import bpy,numpy as np,time,os,sys,warnings; from mathutils import Vector,Matrix; warnings.filterwarnings('ignore')
HB=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h')+'/'
def reset(w=960,h=540,spp=16,bounces=4,view='AgX'):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=w,h; r.resolution_percentage=100; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter=os.environ.get('PREF','ACCURATE'); c.max_bounces=bounces; c.diffuse_bounces=min(3,bounces); c.glossy_bounces=min(3,bounces); c.transmission_bounces=6; c.transparent_max_bounces=24; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=6.; c.use_light_tree=True; r.use_persistent_data=False; r.threads_mode='AUTO'; s.view_settings.view_transform=view; s.unit_settings.scale_length=.01; w_=bpy.data.worlds.new('w'); s.world=w_; w_.use_nodes=True; w_.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1); return s
def world(col,st=1.): b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=st
def hdri(path,st=1.,rot=0.,sat=1.,tint=(1,1,1),cam=True,flip=False):
    nt=bpy.context.scene.world.node_tree; n=nt.nodes; e=n.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(path); m=n.new('ShaderNodeMapping'); t=n.new('ShaderNodeTexCoord'); m.inputs['Rotation'].default_value[2]=rot; m.inputs['Scale'].default_value[0]=-1 if flip else 1; nt.links.new(t.outputs['Generated'],m.inputs[0]); nt.links.new(m.outputs[0],e.inputs[0]); h=n.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; nt.links.new(e.outputs[0],h.inputs['Color']); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*tint,1); nt.links.new(h.outputs[0],x.inputs[6]); b=n['Background']; nt.links.new(x.outputs[2],b.inputs[0]); b.inputs[1].default_value=st
    if not cam: lp=n.new('ShaderNodeLightPath'); q=n.new('ShaderNodeBackground'); q.inputs[0].default_value=(0,0,0,1); mx=n.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(q.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],n['World Output'].inputs[0])
def mesh(name,V,F,mat=None,smooth=True,attrs={}):
    V=np.asarray(V,np.float32); F=np.asarray(F,np.int32); me=bpy.data.meshes.new(name); n,k=F.shape; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(n*k); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(n,dtype=np.int32)*k); me.update(calc_edges=True); 
    if smooth: me.shade_smooth()
    for a,v in attrs.items():
        v=np.asarray(v,np.float32); t='FLOAT' if v.ndim==1 else ('FLOAT_VECTOR' if v.shape[1]==3 else 'FLOAT_COLOR'); q=me.attributes.new(a,t,'POINT'); q.data.foreach_set('value' if v.ndim==1 else ('vector' if v.shape[1]==3 else 'color'),v.ravel())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); 
    if mat: me.materials.append(mat)
    return o
def aim(o,l,t,roll=0.,up=(0,0,1)):
    o.location=l; z=(Vector(l)-Vector(t)).normalized(); x=Vector(up).cross(z); x=x.normalized() if x.length>1e-4 else Vector((1,0,0)); y=z.cross(x); o.rotation_euler=(Matrix((x,y,z)).transposed()@Matrix.Rotation(roll,3,'Z')).to_euler(); return o
def area(l,t,size,power,col=(1,1,1),size_y=None,cam=False,group=None,spread=None):
    d=bpy.data.lights.new('L','AREA'); d.size=size; d.energy=power; d.color=col
    if size_y: d.shape='RECTANGLE'; d.size_y=size_y
    if spread: d.spread=spread
    o=bpy.data.objects.new('L',d); bpy.context.scene.collection.objects.link(o); o.visible_camera=cam
    if group: o.lightgroup=group
    return aim(o,l,t)
def sun(dirn,power,col=(1,1,1),ang=.53,group=None): d=bpy.data.lights.new('S','SUN'); d.energy=power; d.color=col; d.angle=np.radians(ang); o=bpy.data.objects.new('S',d); bpy.context.scene.collection.objects.link(o); aim(o,(0,0,0),dirn); o.lightgroup=group or ''; return o
def camera(l,t,lens=85,fstop=None,focus=None,roll=0.,sensor=36.,up=(0,0,1)):
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); aim(o,l,t,roll,up); c.lens=lens; c.sensor_width=sensor; c.clip_start=.05; c.clip_end=1e6; s.camera=o
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus if focus else (Vector(t)-Vector(l)).length; c.dof.aperture_blades=0
    return o
def attr(n,s,t='GEOMETRY'): q=n.new('ShaderNodeAttribute'); q.attribute_name=s; q.attribute_type=t; return q
XF=[False] # 向きを変えて並べる場面では、動きも一緒に回す
def turned(nt,v): x=nt.nodes.new('ShaderNodeVectorTransform'); x.vector_type='VECTOR'; x.convert_from='OBJECT'; x.convert_to='WORLD'; nt.links.new(v,x.inputs[0]); return x.outputs[0]
def mat(name,f=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; f and f(nt,nt.nodes,nt.nodes['Principled BSDF'],lambda a,b: nt.links.new(a,b))
    for a in ('dn','dp'): o=nt.nodes.new('ShaderNodeOutputAOV'); o.aov_name=a; v=attr(nt.nodes,a).outputs['Vector']; v=turned(nt,v) if XF[0] else v; nt.links.new(v,o.inputs['Color'])
    return m
def keypass(): # 奥行きと、前後の静止画への動き(dn, dp)も書き出す
    s=bpy.context.scene; v=s.view_layers[0]; v.use_pass_z=True; [setattr(v.aovs.add(),'name',a) for a in ('dn','dp')]; i=s.render.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='32'; i.exr_codec='ZIP'
def camdata(): s=bpy.context.scene; c=s.camera; W,H=s.render.resolution_x,s.render.resolution_y; f=c.data.lens/c.data.sensor_width*W; bpy.context.view_layer.update(); M=np.array(c.matrix_world.inverted()); return np.r_[M.ravel(),f,W,H,c.data.shift_x*W,c.data.shift_y*W]
def gokey(out): # 1枚描いて、色(半精度)・奥行き・動き・カメラを npz に
    import OpenEXR; s_=bpy.context.scene; t=go(out+'.exr'); ch={n:v for p in OpenEXR.File(out+'.exr').parts for n,v in p.channels.items()}; g=lambda k:[v.pixels for n,v in ch.items() if k in n][0]; C=g('Combined'); rgb=C[...,:3]; ex={'a':np.clip(C[...,3]*255+.5,0,255).astype(np.uint8)} if s_.render.film_transparent else {}; z=[v.pixels for n,v in ch.items() if 'Depth' in n or n.endswith('.Z') or n.endswith('.V')][0]; z=z if z.ndim==2 else z[...,0]; dn,dp=g('dn')[...,:3],g('dp')[...,:3]; np.savez(out+'.part.npz',rgb=np.minimum(rgb,6e4).astype(np.float16),z=np.minimum(z[::2,::2],1e9).astype(np.float32),dn=dn[::2,::2].astype(np.float16),dp=dp[::2,::2].astype(np.float16),cam=camdata(),**ex); os.replace(out+'.part.npz',out+'.npz'); os.remove(out+'.exr'); return t
def clay(col=(.62,.5,.44),r=.42): return mat('clay',lambda nt,n,b,l:(setattr(b.inputs['Base Color'],'default_value',(*col,1)),setattr(b.inputs['Roughness'],'default_value',r)))
def go(path,quiet=True):
    s=bpy.context.scene; s.render.filepath=path; t=time.time()
    if os.environ.get('AOV'): c=s.cycles; c.use_denoising=False; c.max_bounces=c.diffuse_bounces=c.glossy_bounces=c.transmission_bounces=0 # 動きの情報だけ要るとき
    if os.environ.get('CROP'): q=[float(x) for x in os.environ['CROP'].split(',')]; r=s.render; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=q
    if quiet: fd=os.dup(1); nul=os.open(os.devnull,os.O_WRONLY); sys.stdout.flush(); os.dup2(nul,1)
    try: bpy.ops.render.render(write_still=True)
    finally:
        if quiet: os.dup2(fd,1); os.close(fd); os.close(nul)
    return time.time()-t
def sheet(files,out,cols=3,w=None):
    from PIL import Image; a=[Image.open(f).convert('RGB') for f in files]; W,H=a[0].size; r=(w/W) if w else 1; W,H=int(W*r),int(H*r); m=Image.new('RGB',(W*min(cols,len(a)),H*((len(a)+cols-1)//cols))); [m.paste(x.resize((W,H),Image.LANCZOS),((i%cols)*W,(i//cols)*H)) for i,x in enumerate(a)]; m.save(out,quality=90)

def screenray(u,v): # 画面の点(左下0,0)の先にある物までの奥行き(カメラの向きに沿った距離)
    s=bpy.context.scene; c=s.camera; bpy.context.view_layer.update(); d=c.data; w,h=s.render.resolution_x,s.render.resolution_y; x=(u-.5)*d.sensor_width/d.lens; y=(v-.5)*d.sensor_width*h/w/d.lens; q=c.matrix_world.to_3x3()@Vector((x,y,-1)); ok,p,*_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),c.matrix_world.translation,q.normalized()); return -(c.matrix_world.inverted()@p).z if ok else None
