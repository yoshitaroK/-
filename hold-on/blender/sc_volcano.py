"""遠くの火山を立体で描く(透過): python sc_volcano.py 出力の頭 幅 高さ spp [見本]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sc_line import *; from mathutils import noise as N_
HT=1000. # 山の高さ(m)。画の幅は 5600 m
def shape(na=1500,nr=440):
    a=np.linspace(0,2*np.pi,na,endpoint=False); q=np.linspace(0,1,nr); r=(.002+1.0*q**1.15)*2.75; v=np.empty((nr,na,3),np.float32); C=np.empty((nr,na,4),np.float32); n3=lambda x,y,z: N_.noise(Vector((x,y,z)))
    for j,A in enumerate(a):
        c,s=np.cos(A),np.sin(A); rim=1.+.050*n3(c*1.3,s*1.3,3.)+.016*n3(c*4,s*4,9.)-.060*max(0,np.cos(A-4.4))**6; rc=.150*(1+.16*n3(c*1.3,s*1.3,6.)); R=1.62*(1+.10*n3(c*.9,s*.9,1.)); w1,w2,w3,w4=n3(c*2,s*2,5.),n3(c*4.5,s*4.5,8.),n3(c*9,s*9,2.),0.
        for i,x in enumerate(r):
            u=max(0.,(x-rc)/R); z=rim*max(0.,1-min(u,1.)**.62) if x>rc else rim-.10*(1-(x/rc)**2.2); d=min(1.,u*4.5)*min(1.,max(0.,1.35-u)); X,Y=x*c+.86,x*s-.18; rr=np.hypot(X,Y); z=max(z,.40*max(0.,1-min(rr/1.15,1.)**.80)) if x>rc else z
            K=x*.55+.12*n3(c*x*2.2,s*x*2.2,4.); g1=1-abs(n3(c*3.6+w1*.35,s*3.6+w1*.35,K))*3.2; g2=1-abs(n3(c*8.5+w2*.3,s*8.5+w2*.3,K*1.6+7.))*3.; g3=1-abs(n3(c*19.,s*19.,K*2.5+3.))*2.8; f=n3(c*x*16,s*x*16,z*16)+.5*n3(c*x*37,s*x*37,z*37)
            z+=d*(.030*g1+.020*g2*(.5+.5*g1)+.009*g3)+.0045*f*(1.2-.5*u); z*=1. if u<.95 else max(0.,1-(u-.95)*2.2); v[i,j]=(x*c,x*s,z-.02*u); e=max(0.,min(1.,.40+.55*n3(c*x*3.1,s*x*3.1,z*4+2.)+.35*(g2-.5)-.12*u)); k=.055+.13*e; C[i,j]=(k*1.02,k*.95,k*.90,1)
    V=v.reshape(-1,3)*HT; q=np.arange(nr*na).reshape(nr,na); F=np.stack([q[:-1],q[1:],np.roll(q,-1,1)[1:],np.roll(q,-1,1)[:-1]],-1).reshape(-1,4); return V,F,C.reshape(-1,4)
def scene(w,h,spp,tr=True):
    s=reset(w,h,spp,3); s.unit_settings.scale_length=1.; s.render.film_transparent=tr; V,F,C=shape(); m=mat('rock',lambda nt,n,b,L:(L(attr(n,'C').outputs['Color'],b.inputs['Base Color']),setattr(b.inputs['Roughness'],'default_value',.95),setattr(b.inputs['Specular IOR Level'],'default_value',.1))); mesh('v',V,F,m,attrs=dict(C=C)); sky('overcast_soil',.40); sun((-.62,-1,-.36),7.5,(1,.86,.70),1.5); sun((.8,-.35,-.5),.8,(.75,.85,1.),6.)
    asp=h/w; camera((0,-20000.,2.),(0,0,HT*.5),36*20000/5600.,None,up=(0,0,1)); return s
if __name__=='__main__':
    o,w,h,spp=sys.argv[1],*[int(a) for a in sys.argv[2:5]]; pv='見本' in sys.argv; s=scene(w,h,spp,not pv); q=s.render.image_settings; q.file_format='PNG' if pv else 'OPEN_EXR'; q.color_mode='RGBA'; q.color_depth='16'; t=go(o+('.png' if pv else '.exr'))
    if not pv: import OpenEXR; C=OpenEXR.File(o+'.exr').parts[0].channels; C=list(C.values())[0].pixels; np.savez_compressed(o+'.npz',rgb=np.minimum(C[...,:3],6e4).astype(np.float16),a=np.clip(C[...,3]*255+.5,0,255).astype(np.uint8)); os.remove(o+'.exr')
    print('%.1f 秒'%t)
