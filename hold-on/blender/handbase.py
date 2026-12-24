# 手の土台: WebXR generic-hand(MIT)を読み、細分割し、正準座標(手首=原点, 指先=+Y, 手のひら=+Z, 単位 cm)にする
import json,struct,numpy as np,scipy.sparse as sp
def _glb(src):
    f=open(src,'rb').read(); l=struct.unpack('<III',f[:12])[2]; o=12; ch=[]
    while o<l: n,t=struct.unpack('<II',f[o:o+8]); ch.append(f[o+8:o+8+n]); o+=8+n
    j=json.loads(ch[0]); b=ch[1]; CT={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
    def acc(i):
        a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]; off=bv.get('byteOffset',0)+a.get('byteOffset',0); n=NC[a['type']]; dt=np.dtype(CT[a['componentType']]); st=bv.get('byteStride',0) or n*dt.itemsize
        return np.stack([np.frombuffer(b,dt,n,off+k*st) for k in range(a['count'])])
    return j,acc
def loop(D,F): # Loop細分割(D: 頂点ごとの値を横に並べた表)
    n=len(D); e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); op=np.concatenate([F[:,2],F[:,0],F[:,1]])
    E,inv,cnt=np.unique(e,axis=0,return_inverse=True,return_counts=True); inv=inv.reshape(-1); m=len(E); bnd=cnt==1
    r=np.arange(m); so=sp.csr_matrix((np.ones(len(op)),(inv,op)),(m,n))
    a=np.where(bnd,.5,.375); ne=(D[E[:,0]]+D[E[:,1]])*a[:,None]+np.where(bnd,0,.125)[:,None]*(so@D)
    A=sp.csr_matrix((np.ones(2*m),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)); k=np.asarray(A.sum(1)).ravel()
    be=np.where(k==3,3/16,3/(8*np.maximum(k,1))); nv=D*(1-k*be)[:,None]+be[:,None]*(A@D)
    Eb=E[bnd]; B=sp.csr_matrix((np.ones(2*len(Eb)),(np.r_[Eb[:,0],Eb[:,1]],np.r_[Eb[:,1],Eb[:,0]])),(n,n)); kb=np.asarray(B.sum(1)).ravel()>0; nv[kb]=.75*D[kb]+.125*(B@D)[kb]
    q=len(F); x,y,z=inv[:q]+n,inv[q:2*q]+n,inv[2*q:]+n; a,b,c=F.T
    return np.concatenate([nv,ne]),np.concatenate([np.c_[a,x,z],np.c_[b,y,x],np.c_[c,z,y],np.c_[x,y,z]])
def qrot(q,v): u=np.array(q[:3]); return v+2*np.cross(u,np.cross(u,v)+q[3]*np.asarray(v,float))
def load(src,length=18.0):
    j,acc=_glb(src); pr=j['meshes'][0]['primitives'][0]; at=pr['attributes']; V=acc(at['POSITION']).astype(float); J=acc(at['JOINTS_0']).astype(int); Wt=acc(at['WEIGHTS_0']).astype(float); F=acc(pr['indices']).reshape(-1,3).astype(int)
    _,idx,inv=np.unique(np.round(V*1e6).astype(np.int64),axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); V=V[idx]; F=inv[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
    W=np.zeros((len(V),25)); [np.add.at(W,(np.arange(len(V)),J[idx][:,k]),Wt[idx][:,k]) for k in range(4)]; W/=W.sum(1,keepdims=True)
    T=np.array([n.get('translation',[0,0,0]) for n in j['nodes'][:25]],float); Q=[n.get('rotation',[0,0,0,1]) for n in j['nodes'][:25]]; AX=np.array([[qrot(q,e) for e in np.eye(3)] for q in Q])
    up=T[11]-T[0]; up/=np.linalg.norm(up); back=AX[0][1]-up*np.dot(AX[0][1],up); back/=np.linalg.norm(back); palm=-back; X=np.cross(up,palm); M=np.stack([X,up,palm]); s=length/np.linalg.norm(T[14]-T[0])
    return (V-T[0])@M.T*s,W,F,(T-T[0])@M.T*s,np.einsum('jak,lk->jal',AX,M),[n.get('name') for n in j['nodes'][:25]]
