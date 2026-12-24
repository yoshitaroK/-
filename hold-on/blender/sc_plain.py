"""足あとの地面を描く: python sc_plain.py mud|ash|print 形.npz 状態 出力 幅 高さ spp。状態: 1/0=足あとあり/なし, print は wet と d0..d11(乾いた地面、日の向き)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sc_line import *
def film(): # 薄い水の膜: 角度で映り込みが強まる
    def f(nt,n,b,L): g=n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.012; t=n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.80,.80,.78,1); fr=n.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.36; m=n.new('ShaderNodeMixShader'); L(fr.outputs[0],m.inputs[0]); L(t.outputs[0],m.inputs[1]); L(g.outputs[0],m.inputs[2]); c=n.new('ShaderNodeTexCoord'); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=3.; z.inputs['Detail'].default_value=3; L(c.outputs['Object'],z.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.01; L(z.outputs[0],bp.inputs['Height']); L(bp.outputs[0],g.inputs['Normal']); L(bp.outputs[0],fr.inputs['Normal']); L(m.outputs[0],n['Material Output'].inputs[0])
    return mat('film',f)
def scene(n,npz,st,w,h,spp):
    s=reset(w,h,spp,4); s.unit_settings.scale_length=1.; g=np.load(npz); c=g['cam']; V=g['V0'] if st=='0' else g['V']; s.render.film_transparent=n!='print'
    if n=='mud':
        hdri(HB+'sky/klop8_2k.hdr',.55,rot=np.radians(270+14),tint=(1.12,.93,.84),cam=True,flip=True); mesh('g',V,g['F'],pbr('m','brown_mud_03',.45,(.24,.19,.175),.012,(.42,.85),spec=.35)); lv=float(g['level']); mesh('w',[[-9e3,-9,lv],[9e3,-9,lv],[9e3,2e4,lv],[-9e3,2e4,lv]],[[0,1,2,3]],film()); camera(Vector(c[:3]),Vector(c[3:6]),c[6],None,up=(0,0,1))
    if n=='ash':
        sky('overcast_soil',.40); sun((-.42,-1,-.27),6.5,(1,.88,.74),2.5); mesh('g',V,g['F'],pbr('m','damp_sand',.45,(1.15,1.12,1.10),.004,(.85,1),sat=.18,spec=.2)); camera(Vector(c[:3]),Vector(c[3:6]),c[6],None,up=(0,0,1))
    if n=='print':
        wet=st=='wet'
        if wet: hdri(HB+'sky/klop8_2k.hdr',.62,rot=np.radians(270+14),tint=(1.12,.93,.84),cam=True,flip=True); sun((.55,-1,-.30),1.6,(1,.55,.42),2.)
        else: k=int(st[1:]); a=(k+.5)/12*np.pi; el=np.radians(13+50*np.sin(a)); az=np.pi*.5-a; d=(-np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el)*.8-.25,-np.sin(el)); q=np.sin(a); world((.30,.40,.62),.35+.35*q); sun(d,2.2+3.2*q,(1,.62+.32*q,.36+.52*q),.6)
        mesh('g',V,g['F'],pbr('m','damp_sand' if not wet else 'brown_mud_03',1.6 if not wet else 1.3,(2.1,2.02,1.90) if not wet else (.30,.25,.235),.0016 if not wet else .0022,(.75,1) if not wet else (.16,.42),sat=.45 if not wet else 1.))
        if wet: lv=float(g['level']); mesh('w',[[-9,-9,lv],[9,-9,lv],[9,9,lv],[-9,9,lv]],[[0,1,2,3]],film())
        t=Vector(c[3:6]); l=Vector(c[:3]); camera(l,t,c[6],7.1,(t-l).length,up=(0,0,1))
    return s
if __name__=='__main__':
    n,npz,st,out,w,h,spp=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],*[int(x) for x in sys.argv[5:8]]; s=scene(n,npz,st,w,h,spp)
    if out.endswith('.png'): s.render.film_transparent=False; print('%.1f 秒'%go(out))
    else: keypass(); print(out,'%.1f 秒'%gokey(out))
