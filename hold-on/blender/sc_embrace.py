"""reach, held: python sc_embrace.py 固定.npz 形.npz 時刻 出力 幅 高さ spp"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bl import *; import skin as K
def ez(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def cam(t): # 小さな手がのぼってくるのを低い所から見て、包む手が来るあいだに、上からの眺めへゆっくり回りこむ
    k=ez(161.5,173,t); m=ez(168.5,176,t); n=ez(175,181.8,t); v=lambda a,b,u: Vector(a).lerp(Vector(b),u); d=v(v((.26,-.44,-1.),(.16,-.34,-1.),k).normalized(),Vector((-.25,0.,-1.)).normalized(),m).normalized(); T=v(v((.1,3.3,.0),(-.1,2.7,0.),k),(-1.2,1.9,0.),m); L=(54-7*k)*(1-m)+45*m+3.5*n; f=v((-.4,2.0-1.2*ez(168.7,171.8,t),-.9),(.2,1.5,-3.),ez(173.6,175.,t))
    return T+d*L,T,85,2.6,f,(0,1,0)
def scene(st,npz,t,w,h,spp):
    s=reset(w,h,spp,6); s.render.film_transparent=True; world((.10,.12,.17),.55); g={**np.load(st),**np.load(npz)}; A=lambda p,z=('col','ro','nm','dn','dp'):{k:g[p+'_'+k] for k in z if p+'_'+k in g}
    ms=K.skin('sk',.22,.12); mesh('b',g['b_V'],g['b_F'],ms,attrs=A('b')); mesh('c',g['c_V'],g['c_F'],ms,attrs=A('c'))
    if 'a_V' in g: mesh('a',g['a_V'],g['a_F'],ms,attrs=A('a')); K.fuzz('fa',g['a_V'],g['a_F'],38,.22,.0009,2,sel=g['a_fz'],lean=(.6,-1,0),melanin=.8,V0=g['a_V0'],dn=g['a_dn'],dp=g['a_dp'])
    K.fuzz('fb',g['b_V'],g['b_F'],170,.10,.0006,1,sel=g['b_fz'],lean=(0,-1,.2),melanin=.6,V0=g['b_V0'],dn=g['b_dn'],dp=g['b_dp']); K.fuzz('fc',g['c_V'],g['c_F'],30,.13,.0006,4,lean=(.4,-1,0),melanin=.6,V0=g['c_V0'])
    a=Vector((0,1.5,0)); wm=ez(173,177,t); area(a+Vector((-20,21,-9)),a,9,30000,(1,.62,.32)); area(a+Vector((-9,24,2.5)),a,8,17000,(1,.66,.36)); area(a+Vector((17,-6,-19)),a,17,2300,(.74,.80,1.)); area(a+Vector((5,17,-24)),a,14,5400,(1,.82,.64))
    p,T,lens,fs,fo,up=cam(t); q=(p-T).normalized(); camera(p,T,lens,fs,(p-fo).dot(q),up=up); return s
if __name__=='__main__':
    st,npz,t,out,w,h,spp=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4],*[int(x) for x in sys.argv[5:8]]; s=scene(st,npz,t,w,h,spp)
    if out.endswith('.png'): s.render.film_transparent=False; print('%.1f 秒'%go(out))
    else: keypass(); print(out,'%.1f 秒'%gokey(out))
