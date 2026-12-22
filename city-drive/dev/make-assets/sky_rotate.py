import json,numpy as np,sys
P='/home/user/-/city-drive/assets/sky.json';J=json.load(open(P));k,new=sys.argv[1],float(sys.argv[2]);s=J[k]
B=lambda n:np.stack([np.ones(len(n)),n[:,1],n[:,2],n[:,0],n[:,0]*n[:,1],n[:,1]*n[:,2],3*n[:,2]**2-1,n[:,0]*n[:,2],n[:,0]**2-n[:,1]**2],1)*np.array([.886227,1.023328,1.023328,1.023328,.858086,.858086,.247708,.858086,.429043])
d=np.radians(new-s['az']);n=np.random.default_rng(1).normal(size=(400,3));n/=np.linalg.norm(n,axis=1,keepdims=True)
A=np.arctan2(n[:,0],-n[:,2])-d;r=np.hypot(n[:,0],n[:,2]);m=np.stack([np.sin(A)*r,n[:,1],-np.cos(A)*r],1)
c=np.array(s['sh']);y=B(m)@c;c2,res,_,_=np.linalg.lstsq(B(n),y,rcond=None);print('誤差',np.abs(B(n)@c2-y).max());s['sh']=c2.tolist();s['az']=new;json.dump(J,open(P,'w'))
