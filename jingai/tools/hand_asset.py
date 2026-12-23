# WebXR generic-hand(MIT)を読み、細分割して、正準座標(手首=原点, 指先=+Y, 手のひら=+Z)に直して書き出す
import json,struct,sys,numpy as np
src,dst=sys.argv[1:3]
f=open(src,'rb').read(); l=struct.unpack('<III',f[:12])[2]; o=12; ch=[]
while o<l: n,t=struct.unpack('<II',f[o:o+8]); ch.append(f[o+8:o+8+n]); o+=8+n
j=json.loads(ch[0]); b=ch[1]; CT={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def acc(i):
    a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]; off=bv.get('byteOffset',0)+a.get('byteOffset',0); n=NC[a['type']]; dt=np.dtype(CT[a['componentType']]); st=bv.get('byteStride',0) or n*dt.itemsize
    return np.stack([np.frombuffer(b,dt,n,off+k*st) for k in range(a['count'])])
p=j['meshes'][0]['primitives'][0]['attributes']; V=acc(p['POSITION']).astype(float); J=acc(p['JOINTS_0']).astype(int); Wt=acc(p['WEIGHTS_0']).astype(float); F=acc(j['meshes'][0]['primitives'][0]['indices']).reshape(-1,3).astype(int)
# 重複頂点(UVの継ぎ目)を統合
key=np.round(V*1e6).astype(np.int64); _,idx,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); V=V[idx]; J=J[idx]; Wt=Wt[idx]; F=inv[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
nJ=25; W=np.zeros((len(V),nJ)); 
for k in range(4): np.add.at(W,(np.arange(len(V)),J[:,k]),Wt[:,k])
W/=W.sum(1,keepdims=True)
def loop(V,W,F): # Loop細分割
    E={}; 
    for fi,t in enumerate(F):
        for a,b_,c in ((t[0],t[1],t[2]),(t[1],t[2],t[0]),(t[2],t[0],t[1])): E.setdefault((min(a,b_),max(a,b_)),[]).append(c)
    ks=list(E); eid={k:i+len(V) for i,k in enumerate(ks)}; D=np.concatenate([V,W],1); ne=np.zeros((len(ks),D.shape[1])); bnd=np.zeros(len(V),bool); nb=[set() for _ in V]; bn=[[] for _ in V]
    for i,(a,b_) in enumerate(ks):
        o=E[(a,b_)]; nb[a].add(b_); nb[b_].add(a)
        if len(o)==2: ne[i]=.375*(D[a]+D[b_])+.125*(D[o[0]]+D[o[1]])
        else: ne[i]=.5*(D[a]+D[b_]); bnd[a]=bnd[b_]=True; bn[a].append(b_); bn[b_].append(a)
    nv=D.copy()
    for v in range(len(V)):
        if bnd[v]:
            if len(bn[v])>=2: nv[v]=.75*D[v]+.125*(D[bn[v][0]]+D[bn[v][1]])
        else:
            n=len(nb[v]); be=3/16 if n==3 else 3/(8*n); nv[v]=(1-n*be)*D[v]+be*D[list(nb[v])].sum(0)
    G=[]; 
    for a,b_,c in F:
        x=eid[(min(a,b_),max(a,b_))]; y=eid[(min(b_,c),max(b_,c))]; z=eid[(min(c,a),max(c,a))]; G+=[(a,x,z),(b_,y,x),(c,z,y),(x,y,z)]
    D=np.concatenate([nv,ne]); return D[:,:3],D[:,3:],np.array(G)
for _ in range(2): V,W,F=loop(V,W,F)
def qrot(q,v): x,y,z,w=q; u=np.array([x,y,z]); return v+2*np.cross(u,np.cross(u,v)+w*np.asarray(v,float))
T=np.array([n.get('translation',[0,0,0]) for n in j['nodes'][:25]],float); Q=[n.get('rotation',[0,0,0,1]) for n in j['nodes'][:25]]
AX=np.array([[qrot(q,e) for e in np.eye(3)] for q in Q]) # [関節][軸x,y,z]
up=T[11]-T[0]; up/=np.linalg.norm(up); back=AX[0][1]-up*np.dot(AX[0][1],up); back/=np.linalg.norm(back); palm=-back; X=np.cross(up,palm)
M=np.stack([X,up,palm]); C=lambda v:(v@M.T)
s=1/np.linalg.norm(T[14]-T[0]) # 手首から中指先=1
V=C(V-T[0])*s; Tj=C(T-T[0])*s; A=np.einsum('jak,lk->jal',AX,M)
print('verts',len(V),'faces',len(F)); print('thumb tip',Tj[4],'index tip',Tj[9],'pinky',Tj[24]); print('bbox',V.min(0),V.max(0)); print('index axes',A[6])
k=np.argsort(-W,1)[:,:4]; w4=np.take_along_axis(W,k,1); w4/=w4.sum(1,keepdims=True)
with open(dst,'wb') as g:
    np.array([len(V),len(F),25],np.int32).tofile(g); V.astype(np.float32).tofile(g); k.astype(np.int32).tofile(g); w4.astype(np.float32).tofile(g); F.astype(np.int32).tofile(g); Tj.astype(np.float32).tofile(g); A.astype(np.float32).tofile(g)
