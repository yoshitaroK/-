"""草原の草を、奥行きごとの層に分けて描く(透過)。python sc_savanna.py 出力の頭 幅 高さ spp 層,層,... [形.npz(影を落とす人) 名前の終わり]
層ごとに別々に動かすと、カメラが進んでも草がちぎれず、風にも揺らせる(src/scenes.py の Stand)"""
from sc_apes import *; import grass
LAY=[(-9.,-1.7,-2.2),(-1.7,-.75,-1.15),(-.75,-.16,-.35),(-.16,1.,.4),(1.,2.6,1.7),(2.6,5.5,3.8),(5.5,12.,8.),(12.,30.,18.),(30.,900.,150.)] # 手前の端, 奥の端, 動かすときの面
if __name__=='__main__':
    out,w,h,spp=sys.argv[1],*[int(x) for x in sys.argv[2:5]]; N=[int(x) for x in sys.argv[5].split(',')]; who=sys.argv[6] if len(sys.argv)>6 else None; end=sys.argv[7] if len(sys.argv)>7 else ''
    s=reset(w,h,spp,5); s.unit_settings.scale_length=1.; s.render.film_transparent=True; r=s.render; r.use_persistent_data=False
    grass.savanna(ground=False); sky('qwantani_sunset',.35); sun((.05,-1,-.13),16.,(1,.62,.32),1.2); sun((.75,-.75,-.22),5.,(1,.66,.40),4.); sun((-.75,-.75,-.22),5.,(1,.66,.40),4.)
    if who: g=np.load(who); a=mesh('a',g['a_V'],g['a_F'],clay((.03,.02,.015),.8)); a.visible_camera=False
    l,T,lens,_=cam('stand',153.); camera(Vector(l),Vector(T),lens*.955,None,up=(0,0,1)); bpy.context.view_layer.update(); M=np.array(s.camera.matrix_world.inverted()); f=lens*.955/36.*w
    py=lambda y,z: h/2-(M[1]@np.array([0,y,z,1.]))/max(-(M[2]@np.array([0,y,z,1.])),1e-3)*f
    for k in N:
        t0=time.time(); y0,y1,yp=LAY[k]; q=1.+.10*max(0,y0+2); G=grass.soil(f'gd{k}',max(y0-.5*q,-4.6),y1+.25*q)
        for o,y in grass.TAG: v=y0<=y<y1; o.visible_camera=v; o.hide_render=not (v or y1<=y<y1+5.)
        for o in grass.TREE: o.hide_render=k!=8
        if who: a.hide_render=k>2
        tp=min(py(y0,.75 if k<2 else 1.35),py(y1,.75 if k<2 else 1.35)) if k<8 else py(118.,11.); bt=py(y0,-.08) if y0>-4. else h; b0,b1=int(max(0,tp-6)),int(min(h,bt+10)); r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=0.,1.,(h-b1)/h,(h-b0)/h
        i=r.image_settings; i.media_type='IMAGE'; i.file_format='OPEN_EXR'; i.color_depth='16'; i.color_mode='RGBA'; p=f'{out}{k}{end}'; go(p+'.exr')
        import OpenEXR; ch={n:v for P in OpenEXR.File(p+'.exr').parts for n,v in P.channels.items()}; C=next(iter(ch.values())).pixels if len(ch)==1 else np.stack([ch[c].pixels for c in 'RGBA'],-1); C=np.asarray(C,np.float32); C=np.nan_to_num(np.clip(C,0,60.)); np.savez(p+'.npz',rgba=C.astype(np.float16),box=np.array([b0,b1]),M=M,f=f,wh=np.array([w,h]),y=yp); os.remove(p+'.exr'); G.hide_render=True; bpy.data.objects.remove(G); print(k,C.shape,'%.0f秒'%(time.time()-t0),flush=True)
