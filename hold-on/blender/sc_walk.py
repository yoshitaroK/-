"""歩く人の小さな画(透過)を描く: python sc_walk.py 名前 形.npz 出力の頭 幅 高さ spp [見本]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sc_line import *
CAM=dict(mud=((0,-11.,1.35),(0,0,.80),190),ash=((-.4,-10.,1.86),(.12,0,.74),190))
def scene(n,npz,w,h,spp,i):
    s=reset(w,h,spp,4); s.unit_settings.scale_length=1.; s.render.film_transparent=True; g=np.load(npz); V=g[f'V{i}']; G=dict(p_V=V,p_F=g['F'],p_C=g['C'],p_T=g['T'],p_V0=g[f"V{g['idx'][0]}"],p_dn=np.zeros_like(V),p_dp=np.zeros_like(V)); m=cloth(); mesh('p',V,g['F'],m,attrs=dict(C=g['C'])); hairs(G,'p',{'mud':110000,'ash':170000}[n],rad={'mud':.0005,'ash':.0006}[n],seed=3,**{'mud':{},'ash':dict(fl=.021,flay=.84,clump=.40)}[n])
    if n=='mud': hdri(HB+'sky/kloppenheim_06_2k.hdr',.30,rot=np.radians(270+14),tint=(1.12,.93,.84),cam=True,flip=True); [sun((-np.sin(np.radians(a)),-np.cos(np.radians(a)),-e),p,c,2.5) for a,e,p,c in ((14,.17,9.,(1,.62,.36)),(-34,.25,2.5,(1,.70,.56)))]
    else: sky('overcast_soil',.34); sun((-.42,-1,-.27),6.5,(1,.88,.74),2.5)
    c=CAM[n]; camera(c[0],c[1],c[2],None,up=(0,0,1)); return s
if __name__=='__main__': # 出力: rgb(半精度) と a を詰めた npz
    n,npz,out,w,h,spp=sys.argv[1],sys.argv[2],sys.argv[3],*[int(a) for a in sys.argv[4:7]]; pv='見本' in sys.argv
    for i in np.load(npz)['idx']:
        o=f"{out}{i:03d}"
        if os.path.exists(o+'.npz') and not pv: continue
        s=scene(n,npz,w,h,spp,i); s.render.film_transparent=not pv; q=s.render.image_settings; q.file_format='PNG' if pv else 'OPEN_EXR'; q.color_mode='RGBA'; q.color_depth='16'; t=go(o+('.png' if pv else '.exr'))
        if not pv: import OpenEXR; C=OpenEXR.File(o+'.exr').parts[0].channels; C=list(C.values())[0].pixels; np.savez_compressed(o+'.part.npz',rgb=np.minimum(C[...,:3],6e4).astype(np.float16),a=np.clip(C[...,3]*255+.5,0,255).astype(np.uint8)); os.replace(o+'.part.npz',o+'.npz'); os.remove(o+'.exr')
        print(i,'%.1f 秒'%t,flush=True)
