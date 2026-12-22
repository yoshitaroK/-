import numpy as np,cv2,json,sys
S='/tmp/claude-0/s/007589663084/scratchpad/res/ped/';O=sys.argv[1];CW,CH=768,512;C,R=4,2
AT=np.zeros((CH*R,CW*C,4),np.uint8);K=[];b=b''
for k in range(8):
    z=np.load(S+f'k{k}.npz');a=np.load(S+f'a{k}.npy');cx,cy=k%C,k//C;AT[cy*CH:(cy+1)*CH,cx*CW:(cx+1)*CW]=a
    I,uv,W,fr=z['I'],z['uv'].copy(),z['W'],z['fr']
    uv[:,0]=(cx+uv[:,0])/C;uv[:,1]=1-(cy+1-uv[:,1])/R
    K.append(dict(v=len(uv),t=len(I)//3,f=fr.shape[0],w=fr.shape[1]))
    b+=I.astype('<u2').tobytes()+np.round(np.clip(uv,0,1)*65535).astype('<u2').tobytes()+W.astype('<u2').tobytes()+np.round(np.clip(fr*16000,-32767,32767)).astype('<i2').tobytes()
from PIL import Image
AT[...,:3]=cv2.cvtColor(AT[...,:3],cv2.COLOR_BGR2RGB)
Image.fromarray(AT).save(O+'/ped.webp',quality=82,method=6,alpha_quality=60)
json.dump({'k':K},open(O+'/peds.json','w'));open(O+'/peds.bin','wb').write(b);print(K,len(b));cv2.imwrite(S+'../../at.jpg',cv2.resize(AT[...,2::-1],(1536,512)))
