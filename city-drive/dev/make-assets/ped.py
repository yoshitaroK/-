import sys,json,struct,numpy as np,cv2,os
exec(open('/tmp/claude-0/s/007589663084/scratchpad/res/py/pack.py').read().split("if __name__")[0])
import bpy
TX=A+'textures/'
mb,ob=load('base.pack');mt,ot=load('targets.pack');TG=mt['targets']
B0=ob['positions'].reshape(-1,3).astype(float);bones={b['name']:b for b in mb['bones']};BN=[b['name'] for b in mb['bones']]
nb=len(BN);W0=np.zeros((len(B0),nb));off=ob['wOff']
for i in range(len(B0)):
    s=slice(off[i],off[i+1]);np.add.at(W0[i],ob['wBone'][s],ob['wVal'][s])
W0/=np.maximum(W0.sum(1,keepdims=True),1e-6)
def tgt(n,w,P):
    s,c,k=TG[n];ix=np.cumsum(ot['idx'][s:s+c].astype(np.int64))
    d=np.stack([(ot[a+'lo'][s:s+c].astype(np.uint16)|(ot[a+'hi'][s:s+c].astype(np.uint16)<<8)).astype(np.int16) for a in 'xyz'],1)*k
    P[ix]+=d*w
def shape(g,race,age='young',we='averageweight',mu='averagemuscle'):
    P=B0.copy();tgt(f'macrodetails/universal-{g}-{age}-{mu}-{we}',1,P)
    n=f'macrodetails/{race}-{g}-{age}'
    if n in TG:tgt(n,1,P)
    return P
def proxy(f,P):
    m,o=load('proxies/'+f+'.pack');R=o['refs'].reshape(-1,3);w=o['weights'].reshape(-1,3).astype(float);of=o['offsets'].reshape(-1,3).astype(float)
    sc=np.array([abs(P[a][k]-P[b][k])/d if d else 1 for k,(a,b,d) in enumerate(m['scale'])]) if m.get('scale') and all(m['scale']) else np.ones(3)
    V=(P[R]*w[:,:,None]).sum(1)+of*sc;WW=(W0[R]*w[:,:,None]).sum(1);WW=np.maximum(WW,0);WW/=np.maximum(WW.sum(1,keepdims=True),1e-6)
    F=[];U=[];k=0
    for n in map(int,o['faceSizes']):F.append(o['faceVerts'][k:k+n]);U.append(o['faceUVs'][k:k+n]);k+=n
    return dict(V=V,W=WW,F=F,U=U,uv=o['uvs'].reshape(-1,2).astype(float),R=R,del_=o.get('deleteVerts'),m=m)
def deci(p,target,box,keep=None):
    # Blenderで面を減らす（UVと骨の重みも保つ）
    V,F,U=p['V'],p['F'],p['U']
    if keep is not None:
        q=[i for i,f in enumerate(F) if keep[f].all()];F=[F[i] for i in q];U=[U[i] for i in q]
    me=bpy.data.meshes.new('m');me.vertices.add(len(V));me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel());ln=np.array([len(f) for f in F]);me.loops.add(int(ln.sum()));me.loops.foreach_set('vertex_index',np.concatenate([np.asarray(f) for f in F]).astype(np.int32));me.polygons.add(len(F));me.polygons.foreach_set('loop_start',(np.cumsum(ln)-ln).astype(np.int32));me.update(calc_edges=True);uvl=me.uv_layers.new(name='u');k=0
    li=np.concatenate([np.asarray(u) for u in U]);uvl.data.foreach_set('uv',p['uv'][li].ravel().astype(np.float32))
    ob_=bpy.data.objects.new('o',me);bpy.context.collection.objects.link(ob_);W=p['W'];use=np.where(W.max(0)>.02)[0]
    for b in use:
        g=ob_.vertex_groups.new(name=str(b))
        for i in np.where(W[:,b]>.02)[0]:g.add([int(i)],float(W[i,b]),'REPLACE')
    bpy.context.view_layer.objects.active=ob_
    for o in bpy.context.selected_objects:o.select_set(False)
    ob_.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.delete_loose();bpy.ops.object.mode_set(mode='OBJECT')
    tm=ob_.modifiers.new('t','TRIANGULATE');nt=sum(len(f)-2 for f in F)
    if nt>target:
        d=ob_.modifiers.new('d','DECIMATE');d.ratio=target/nt
    e=ob_.evaluated_get(bpy.context.evaluated_depsgraph_get());m2=e.to_mesh();m2.calc_loop_triangles()
    P=np.array([v.co for v in m2.vertices]);T=np.array([t.vertices for t in m2.loop_triangles]).reshape(-1,3);L=np.array([t.loops for t in m2.loop_triangles]).reshape(-1,3);uv=np.array([l.uv for l in m2.uv_layers[0].data]);WW=np.zeros((len(P),nb))
    ids=[int(g.name) for g in ob_.vertex_groups]
    for i,v in enumerate(m2.vertices):
        for g in v.groups:WW[i,ids[g.group]]=g.weight
    WW/=np.maximum(WW.sum(1,keepdims=True),1e-6);tu=uv[L];tu=np.clip(tu,0.002,.998)
    x,y,w,h=box;tu=np.stack([x+tu[...,0]*w,y+tu[...,1]*h],-1);e.to_mesh_clear();bpy.data.objects.remove(ob_)
    return P,T,tu,WW
def joint(P,n):return P[mb['joints'][n]].mean(0)
R_=lambda ax,a:cv2.Rodrigues(np.array(ax,float)*np.radians(a))[0]
F=16
def align(a,b):
    a=a/np.linalg.norm(a);b=np.array(b,float);b/=np.linalg.norm(b);v=np.cross(a,b);n=np.linalg.norm(v);c=np.clip(a@b,-1,1)
    return np.eye(3) if n<1e-6 else cv2.Rodrigues(v/n*np.arccos(c))[0]
def pose(P,WW,B,ph,idle=False):
    J={n:joint(B,b['head']) for n,b in bones.items()};G={};order=[]
    def add(n):
        if n in order:return
        p=bones[n].get('parent')
        if p:add(p)
        order.append(n)
    for n in BN:add(n)
    wrap=lambda a:(a+np.pi)%(2*np.pi)-np.pi
    D=lambda a,b:J[b]-J[a]
    L={};tw=0 if idle else 5*np.sin(ph)
    L['root']=('w',R_((0,1,0),-tw)@R_((1,0,0),0 if idle else 2));L['spine03']=('w',R_((0,1,0),tw*.9)@R_((1,0,0),0 if idle else 2));L['neck01']=('w',R_((0,1,0),tw*.2))
    for sd,k,z in(('L',0,1),('R',np.pi,-1)):
        q=ph+k;hip=20*np.sin(q)+5;kn=5+54*np.exp(-(wrap(q+.55)/.8)**2)+8*np.exp(-(wrap(q-2.3)/.5)**2);toe=-14*np.exp(-(wrap(q-1.5)/.6)**2)+38*np.exp(-(wrap(q+1.75)/.55)**2)
        if idle:hip,kn,toe=(2,4,0) if sd=='L' else (-1,1,0)
        L['upperleg01.'+sd]=('w',R_((1,0,0),-hip)@align(D('upperleg01.'+sd,'lowerleg01.'+sd),(z*.045,-1,0)))
        L['lowerleg01.'+sd]=('w',R_((1,0,0),kn-hip)@align(D('lowerleg01.'+sd,'foot.'+sd),(z*.02,-1,-.03)))
        L['foot.'+sd]=('w',R_((1,0,0),toe)@R_((0,1,0),-z*3))
        sw=-19*np.sin(q);el=14+13*max(0,-np.sin(q))
        if idle:sw,el=1,9
        u=np.radians(sw);f=np.radians(sw+el)
        L['upperarm01.'+sd]=('w',align(D('upperarm01.'+sd,'lowerarm01.'+sd),(z*.13,-np.cos(u),np.sin(u))))
        L['lowerarm01.'+sd]=('w',align(D('lowerarm01.'+sd,'wrist.'+sd),(z*.02,-np.cos(f),np.sin(f))))
        L['wrist.'+sd]=('r',R_((1,0,0),-4))
        for n in BN:
            if n.startswith('finger') and n.endswith('.'+sd):
                if n.startswith('finger1'):
                    if n.startswith('finger1-1'):L[n]=('r',R_((0,1,0),z*18))
                else:L[n]=('r',R_((0,0,1),-z*(17+4*int(n[6]))))
    for n in order:
        p=bones[n].get('parent');M=np.eye(4);r=L.get(n)
        if r is not None:
            Gp=G[p][:3,:3] if p else np.eye(3);k,R=r;R=Gp.T@R if k=='w' else Gp.T@R@Gp
            c=J[n];M[:3,:3]=R;M[:3,3]=c-R@c
        G[n]=(G[p] if p else np.eye(4))@M
    GM=np.stack([G[n] for n in BN]);H=np.c_[P,np.ones(len(P))];T=np.einsum('ij,jkl->ikl',WW,GM);return np.einsum('ikl,il->ik',T,H)[:,:3]
KIND=json.loads(sys.argv[1]);kd=int(sys.argv[2])
g,race,out,shoe,hair,skin,we=KIND
Bm=shape(g,race,we=we);S=512
body=proxy('body_%s'%('male1591' if g=='male' else 'female1605'),Bm);o_=proxy(out,Bm);sh=proxy(shoe,Bm);ha=proxy(hair,Bm);ey=proxy('eyes_low-poly',Bm)
dl=np.zeros(len(B0),bool)
for q in(o_,sh):
    if q['del_'] is not None:dl[q['del_']]=True
keep=~(dl[body['R']].all(1))
# 1人分の絵 768x512：左=服512、右上=肌256、右下=髪128と靴128
parts=[deci(o_,820,(0,0,512/768,1)),deci(body,600,(512/768,.5,256/768,.5),keep),deci(sh,150,(640/768,0,128/768,.25)),deci(ha,300,(512/768,0,128/768,.25)),deci(ey,48,(512/768,.25,64/768,.125))]
def img(p,sz,alpha=False):
    f=p['m'].get('material',{}).get('diffuse');i=cv2.imread(TX+f,cv2.IMREAD_UNCHANGED) if f else np.full((8,8,3),128,np.uint8)
    if i.ndim==2:i=cv2.cvtColor(i,cv2.COLOR_GRAY2BGR)
    if i.shape[2]==3:i=np.dstack([i,np.full(i.shape[:2],255,np.uint8)])
    return cv2.resize(i,(sz,sz),interpolation=cv2.INTER_AREA)
import glob
def eyimg():
    i=cv2.imread(TX+('eyes_blue.png' if race=='caucasian' and g=='female' else 'eyes_grey.png'))[...,:3].astype(np.float32)
    if race!='caucasian':
        v=i.max(2,keepdims=True);sat=(v-i.min(2,keepdims=True))/np.maximum(v,1);k=np.clip((sat-.10)*7,0,1)*np.clip((235-v)/50,0,1);i=i*(1-k)+k*v*np.array([[[.28,.42,.62]]],np.float32)
    i=np.clip(i,0,255).astype(np.uint8);return np.dstack([cv2.resize(i,(64,64),interpolation=cv2.INTER_AREA),np.full((64,64),255,np.uint8)])
at=np.zeros((512,768,4),np.uint8);at[...,3]=255;at[:512,:512]=img(o_,512);at[...,3]=255
sk=cv2.imread(TX+skin,cv2.IMREAD_UNCHANGED);sk=sk[...,:3];at[:256,512:,:3]=cv2.resize(sk,(256,256),interpolation=cv2.INTER_AREA);hi=img(ha,128);at[384:,512:640]=hi;at[384:,640:]=img(sh,128);at[384:,640:,3]=255;at[320:384,512:576]=eyimg();at[320:384,512:576,3]=255
LOGO={1:(404,120,54),2:(286,86,44),4:(276,88,48),5:(404,120,54)}
TOP={1:(.80,.76,.68),2:(.20,.23,.30),4:(.55,.40,.17),5:(.62,.20,.18)};BOT={2:(.42,.42,.46,1),4:(1.35,1.12,.80,0),1:(.75,.78,.86,1),6:(.62,.60,.60,.3)}
c=at[:512,:512,:3].copy()
if kd in LOGO:
    x,y,r=LOGO[kd];yy,xx=np.mgrid[:512,:512];rg=(xx-x)**2+(yy-y)**2<r*r;h=cv2.cvtColor(c,cv2.COLOR_BGR2HSV);blue=(h[...,0]>95)&(h[...,0]<125)&(h[...,1]>120)
    m=(rg&~blue).astype(np.uint8);m=cv2.dilate(m,np.ones((7,7),np.uint8))*rg.astype(np.uint8);c=cv2.inpaint(c,m,5,cv2.INPAINT_TELEA)
    h=cv2.cvtColor(c,cv2.COLOR_BGR2HSV);sh_=((h[...,0]>95)&(h[...,0]<125)&(h[...,1]>150))|((h[...,0]<25)&(h[...,1]>120));sh_&=(yy<236)|(xx>384);k_=cv2.GaussianBlur(sh_.astype(np.float32),(0,0),1.2)[...,None]
    v=cv2.GaussianBlur(c[...,0].astype(np.float32),(0,0),.6);v=v/np.median(v[sh_]);v=np.clip(v,.45,1.35)[...,None];t=np.array(TOP[kd][::-1],np.float32)*255;c=np.clip(c*(1-k_)+k_*np.clip(t*(.25+.75*v),0,255),0,255).astype(np.uint8)
if kd in BOT:
    b_=BOT[kd];yy,xx=np.mgrid[:512,:512];low=((yy>236)&(xx<384))[...,None] if kd!=6 else ((yy>280)&(xx<300))[...,None];f=c.astype(np.float32);g_=f.mean(2,keepdims=True);f2=(g_*(1-b_[3])+f*b_[3])*np.array(b_[:3][::-1],np.float32);c=np.where(low,np.clip(f2,0,255),f).astype(np.uint8)
at[:512,:512,:3]=c
if race=='asian':at[384:,512:640,:3]=(at[384:,512:640,:3]*.42).astype(np.uint8)
sk_=at[:256,512:,:3].astype(np.float32);at[:256,512:,:3]=np.clip(sk_.mean(2,keepdims=True)*.22+sk_*.78,0,255).astype(np.uint8)
np.save(f'/tmp/claude-0/s/007589663084/scratchpad/res/ped/a{kd}.npy',at)
P=[];T=[];U=[];WW=[];n=0
for p,t,u,w in parts:P.append(p);T.append(t+n);U.append(u);WW.append(w);n+=len(p)
P=np.concatenate(P);T=np.concatenate(T);U=np.concatenate(U);WW=np.concatenate(WW)
H=(Bm[:13380,1].max()-Bm[:13380,1].min());k=(1.74 if g=='male' else 1.62)/H;fr=[]
for f in range(F+1):
    q=pose(P,WW,Bm,f/F*2*np.pi,f==F)*k;q[:,1]-=q[:,1].min();q[:,0]-=0;fr.append(q)
fr=np.stack(fr);c=fr[-1][:,[0,2]].mean(0);fr[:,:,0]-=c[0];fr[:,:,2]-=c[1]
key={};idx=[];vu=[];vw=[]
for t,u in zip(T,U):
    for a,b in zip(t,u):
        kk=(int(a),int(b[0]*4096),int(b[1]*4096))
        if kk not in key:key[kk]=len(vu);vu.append(b);vw.append(a)
        idx.append(key[kk])
np.savez(f'/tmp/claude-0/s/007589663084/scratchpad/res/ped/k{kd}.npz',I=np.array(idx),uv=np.array(vu),W=np.array(vw),fr=fr);print(kd,len(T),len(vu),fr.shape,fr.min((0,1)),fr.max((0,1)))
