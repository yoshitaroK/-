"""人物と影の計算(1コマ1回): 影・法線・色・人物マスクを取り出す"""
import OpenEXR; from bl import *
def gsetup(w,h,spp=8):
    s=reset(w,h,spp,0); c=s.cycles; c.use_denoising=False; c.use_adaptive_sampling=False; c.light_sampling_threshold=0.; c.max_bounces=c.diffuse_bounces=c.glossy_bounces=0; s.render.use_persistent_data=True; s.unit_settings.scale_length=1; v=s.view_layers[0]; v.use_pass_normal=True; v.use_pass_z=True
    v.aovs.add().name='col'; q=v.aovs.add(); q.name='msk'; q.type='VALUE'
    i=s.render.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; i.exr_codec='NONE'; return s
def gmat(name='g',char=True):
    def f(nt,n,b,l):
        d=n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(1,1,1,1); l(d.outputs[0],n['Material Output'].inputs[0]); o=n.new('ShaderNodeOutputAOV'); o.aov_name='col'; 
        if char: l(attr(n,'col').outputs['Color'],o.inputs['Color'])
        else: o.inputs['Color'].default_value=(0,0,0,1)
        o2=n.new('ShaderNodeOutputAOV'); o2.aov_name='msk'; o2.inputs['Value'].default_value=1. if char else 0.
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; f(nt,nt.nodes,nt.nodes['Principled BSDF'],lambda a,b: nt.links.new(a,b)); return m
def getn(ch):
    q=[v for n,v in ch.items() if 'Normal' in n and v.ndim==3]; return q[0][...,:3] if q else np.stack([[v for n,v in ch.items() if 'Normal' in n and n.endswith('.'+a)][0] for a in 'XYZ'],-1)
def grender(tmp):
    go(tmp+'.exr'); ch={n:v.pixels for p in OpenEXR.File(tmp+'.exr').parts for n,v in p.channels.items()}
    def g(k): 
        r=[v for n,v in ch.items() if k in n]; return r[0]
    C=g('Combined'); N=getn(ch); A=g('col'); z=[v for n,v in ch.items() if 'Depth' in n or n.endswith('.Z') or n.endswith('.V')][0]; z=z if z.ndim==2 else z[...,0]; M=g('msk'); M=M if M.ndim==2 else M[...,0]; return C[...,0],N[...,:3],A[...,:3],np.clip(np.nan_to_num(M),0,1)
