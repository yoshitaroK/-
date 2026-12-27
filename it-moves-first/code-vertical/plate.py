"""背景を1枚ずつ: 主光(key)と、それ以外(rest)、線画のための法線と奥行き"""
import sys; from sets import *; import time
O='/tmp/claude-0/s/813403048463/scratchpad/w/platev/'; os.makedirs(O,exist_ok=True)
def one(k,W,H,spp):
    D={}; T=time.time()
    for mode in ('key','rest'):
        s=reset(W,H,spp,3,'Raw'); s.unit_settings.scale_length=1; s.render.film_transparent=True; s.cycles.denoising_prefilter='FAST'; s.cycles.adaptive_threshold=.05; kl=build(k,mode)
        if mode=='key': kl()
        else: world_rest(k)
        cam(k,W,H); v=s.view_layers[0]; i=s.render.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; i.exr_codec='NONE'
        if mode=='key': v.use_pass_normal=True; v.use_pass_z=True
        go('/dev/shm/pl_%s.exr'%k); ch={n:q.pixels for p in OpenEXR.File('/dev/shm/pl_%s.exr'%k).parts for n,q in p.channels.items()}; g=lambda a:[q for n,q in ch.items() if a in n][0]
        C=g('Combined'); D[mode]=C[...,:3].astype(np.float16)
        if mode=='key': D['a']=C[...,3].astype(np.float16); D['n']=getn(ch).astype(np.float16); z=[q for n,q in ch.items() if 'Depth' in n or n.endswith('.Z') or n.endswith('.V')][0]; D['z']=np.minimum(z if z.ndim==2 else z[...,0],6e4).astype(np.float16)
        os.remove('/dev/shm/pl_%s.exr'%k)
    np.savez(O+f'{k}_{W}.npz',**D); print(k,W,round(time.time()-T,1),'s',flush=True)
if __name__=='__main__':
    W=int(sys.argv[1]); [one(k,W,W*16//9,int(sys.argv[2])) for k in (sys.argv[3].split(',') if len(sys.argv)>3 else SH)]
