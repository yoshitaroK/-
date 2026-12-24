"""森で登る(climb)・草原で立つ(stand): python sc_apes.py climb|stand 形.npz 時刻 出力 幅 高さ spp [毛の長さの倍率]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sc_line import *
def tubeV(P,R,nu=48,bump=None): # 中心線にそった筒。UV は (周, 長さ)
    P=np.array(P,float); n=len(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); X=np.cross(T,[0,1.,.05]); X/=np.linalg.norm(X,axis=1,keepdims=True); Y=np.cross(T,X); a=np.linspace(0,2*np.pi,nu,endpoint=False); R=np.broadcast_to(np.array(R,float).reshape(-1,1),(n,nu)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; R=R*(1+(bump(a[None],L[:,None]) if bump else 0)); V=(P[:,None]+R[...,None]*(np.cos(a)[None,:,None]*X[:,None]+np.sin(a)[None,:,None]*Y[:,None])).reshape(-1,3); q=np.arange(n*nu).reshape(n,nu); F=np.stack([q[:-1],np.roll(q,-1,1)[:-1],np.roll(q,-1,1)[1:],q[1:]],-1).reshape(-1,4); return V,F
def bark(col=(.055,.045,.032),moss=(.035,.055,.014)):
    def f(nt,n,b,L):
        c=n.new('ShaderNodeTexCoord'); m=n.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(22,22,5.); L(c.outputs['Object'],m.inputs[0]); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=1.; z.inputs['Detail'].default_value=9; z.inputs['Roughness'].default_value=.68; z.inputs['Distortion'].default_value=.6; L(m.outputs[0],z.inputs['Vector']); w=n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=2.6; w.inputs['Detail'].default_value=6; L(c.outputs['Object'],w.inputs['Vector']); r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.46; r.inputs[2].default_value=.62; L(w.outputs[0],r.inputs[0]); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; L(r.outputs[0],x.inputs[0]); x.inputs[6].default_value=(*col,1); x.inputs[7].default_value=(*moss,1); y=n.new('ShaderNodeMix'); y.data_type='RGBA'; y.blend_type='MULTIPLY'; y.inputs[0].default_value=1.; q=n.new('ShaderNodeMapRange'); q.inputs[1].default_value=.3; q.inputs[2].default_value=.7; q.inputs[3].default_value=.35; q.inputs[4].default_value=1.7; L(z.outputs[0],q.inputs[0]); cb=n.new('ShaderNodeCombineColor'); [L(q.outputs[0],cb.inputs[i]) for i in range(3)]; L(x.outputs[2],y.inputs[6]); L(cb.outputs[0],y.inputs[7]); L(y.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.78; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1.; bp.inputs['Distance'].default_value=.018; L(z.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    return mat('bark',f)
def cam(n,t):
    if n=='climb': k=ez(131.5,141.5,t); return (.62-.18*k,-5.3+.35*k,1.02+.62*k),(.24,0,1.42+.46*k),60.,None
    k=ez(153,162.4,t); return (.12+.10*k,-5.2+2.3*k,.72+.42*k),(.10+.03*k,0,.74+.36*k),44.,None
def scene(n,npz,t,w,h,spp,fl=1.):
    s=reset(w,h,spp,5); s.unit_settings.scale_length=1.; s.render.film_transparent=True; g=np.load(npz); hq=w>1500
    m=mat('body',lambda nt,nn,b,L:(L(attr(nn,'C').outputs['Color'],b.inputs['Base Color']),setattr(b.inputs['Roughness'],'default_value',.62),setattr(b.inputs['Sheen Weight'],'default_value',.3))); mesh('a',g['a_V'],g['a_F'],m,attrs=dict(C=g['a_C'],dn=g['a_dn'],dp=g['a_dp']))
    if n=='climb':
        hairs(g,'a',1150000 if hq else 420000,rad=.00021 if hq else .00036,fl=.050,flay=.80,clump=.62,seed=5); sky('rainforest',.9) if os.path.exists(HB+'sky/rainforest_2k.hdr') else world((.30,.40,.30),.55); sun((-.55,-1,-.62),9.,(1,.93,.70),4.); sun((.85,-.8,-.35),4.5,(.80,1.,.72),8.)
        r=np.random.default_rng(3); z=np.linspace(-3.5,7.5,900); P=np.c_[.03*np.sin(z*.9)+.02*np.sin(z*2.3+1),.02*np.sin(z*1.1+2),z]; B=lambda a,l: .05*np.sin(3*a+l*.7)+.035*np.sin(7*a+1.3*np.sin(l*2.1))+.02*np.sin(13*a+l*5)+.015*np.sin(l*9+2*a); V,F=tubeV(P,.150+.006*(2-z),160,B); bk=bark(); mesh('trunk',V,F,bk)
        for k in range(5): # つる
            a=r.uniform(0,6.28); q=np.c_[(.20+.05*k)*np.cos(a+z*.5)+r.uniform(-.1,.05),(.19+.03*k)*np.sin(a+z*.5)+.12,z]; V,F=tubeV(q,.011+.006*r.random(),12); mesh('v',V,F,bk)
    else:
        hairs(g,'a',1000000 if hq else 380000,rad=.00021 if hq else .00036,fl=.040*fl,flay=.72,clump=.5,seed=5,keep=min(1.,.15+fl)); import grass; print('草',grass.savanna()); sky('qwantani_sunset',.35); sun((.05,-1,-.13),16.,(1,.62,.32),1.2); sun((.75,-.75,-.22),5.,(1,.66,.40),4.); sun((-.75,-.75,-.22),5.,(1,.66,.40),4.)
    l,T,lens,_=cam(n,t); camera(Vector(l),Vector(T),lens,None,up=(0,0,1),roll=np.radians(-4) if n=='climb' else 0.); return s
if __name__=='__main__':
    n,npz,t,out,w,h,spp=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4],*[int(x) for x in sys.argv[5:8]]; s=scene(n,npz,t,w,h,spp,float(sys.argv[8]) if len(sys.argv)>8 else 1.)
    if out.endswith('.png'): s.render.film_transparent=False; print('%.1f 秒'%go(out))
    else: keypass(); print(out,'%.1f 秒'%gokey(out))
