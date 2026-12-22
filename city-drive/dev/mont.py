import cv2,numpy as np,sys
# mont.py out w  file[:x,y,w,h] ...  （colsで折り返し）
S='/tmp/claude-0/s/007589663084/scratchpad/';out,cols,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);T=[]
for a in sys.argv[4:]:
    f,_,c=a.partition(':');i=cv2.imread(S+f+'.png')
    if c:x,y,w,h=map(int,c.split(','));i=i[y:y+h,x:x+w]
    T.append(cv2.resize(i,(W,round(W*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA if W<i.shape[1] else cv2.INTER_CUBIC))
R=[]
for k in range(0,len(T),cols):
    r=T[k:k+cols];h=max(x.shape[0] for x in r);r=[np.vstack([x,np.zeros((h-x.shape[0],W,3),np.uint8)]) for x in r]
    while len(r)<cols:r.append(np.zeros((h,W,3),np.uint8))
    R.append(np.hstack(r))
cv2.imwrite(S+out,np.vstack(R),[1,88])
