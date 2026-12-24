"""粘土板: python sc_tablet.py 形.npz on|off(文字あり・なし) 光(1|2) 出力 幅 高さ spp"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sc_line import *; W_,H_=11.0,8.4
def mud(off):
    def f(nt,n,b,L):
        c=n.new('ShaderNodeTexCoord'); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=.55; z.inputs['Detail'].default_value=9; z.inputs['Roughness'].default_value=.6; L(c.outputs['Object'],z.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.33; r.color_ramp.elements[1].position=.68; r.color_ramp.elements[0].color=(.150,.088,.052,1); r.color_ramp.elements[1].color=(.285,.180,.108,1); L(z.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.34 if off else .60; b.inputs['Specular IOR Level'].default_value=.5 if off else .42; w=n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=34.; w.inputs['Detail'].default_value=6; L(c.outputs['Object'],w.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.0045 if off else .010; L(w.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    return mat('mud',f)
def cam(): return (.55,-7.6,12.2),(.15,-.22,0.),50.
def scene(npz,st,lt,w,h,spp):
    s=reset(w,h,spp,4); g=np.load(npz); Z=g[st]; ny,nx=Z.shape; X,Y=np.meshgrid((np.arange(nx)+.5)/nx*W_-W_/2,H_/2-(np.arange(ny)+.5)/ny*H_); q=np.arange(nx*ny).reshape(ny,nx); F=np.stack([q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]],-1); k=(g['rr'][:-1,:-1]<.998); mesh('t',np.stack([X,Y,Z],-1).reshape(-1,3),F[k],mud(st=='off'))
    mesh('f',[[-90,-60,-.93],[90,-60,-.93],[90,120,-.93],[-90,120,-.93]],[[0,1,2,3]],mat('cloth',lambda nt,n,b,L:(setattr(b.inputs['Base Color'],'default_value',(.020,.014,.010,1)),setattr(b.inputs['Roughness'],'default_value',.9)))); world((.10,.13,.20),.05); A=Vector((0,0,0))
    if lt=='1': area(A+Vector((-15,7,4.6)),A,2.2,5200,(1,.66,.34)); area(A+Vector((11,-6,9)),A,8,160,(.50,.66,1))
    else: area(A+Vector((-6,14,3.4)),A,2.2,5200,(1,.62,.30)); area(A+Vector((11,-6,9)),A,8,160,(.50,.66,1))
    l,T,L=cam(); camera(Vector(l),Vector(T),L,5.6,(Vector(l)-Vector((0,.2,0))).length,up=(0,0,1),roll=np.radians(-3.5)); return s
if __name__=='__main__':
    npz,st,lt,out,w,h,spp=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],*[int(x) for x in sys.argv[5:8]]; s=scene(npz,st,lt,w,h,spp)
    if out.endswith('.png'): print('%.1f 秒'%go(out))
    else: keypass(); print(out,'%.1f 秒'%gokey(out))
