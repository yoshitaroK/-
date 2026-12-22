import cv2,numpy as np,sys
sys.path.insert(0,'/tmp/claude-0/s/007589663084/scratchpad/res/py')
from gnd import rd,ortho,B
def flat(g,sig):
    m=g.mean((0,1)); b=cv2.GaussianBlur(g,(0,0),sig,borderType=cv2.BORDER_REFLECT); return g/np.maximum(b,1e-6)*m
def tile(g):
    N=g.shape[0]; m=g.mean((0,1)); r=np.roll(g,(N//2,N//2),(0,1)); t=np.abs(np.linspace(-1,1,N)); w=1-np.clip((t-.62)/.3,0,1); w=w*w*(3-2*w); w1=(w[:,None]*w[None])[...,None]; w2=1-w1
    # second layer hides the rolled image's own seam (its centre) because w1 = 1 there
    return m+((g-m)*w1+(r-m)*w2)/np.sqrt(w1**2+w2**2)
def save(n,g,mean,sat=1.,con=1.,q=82,S=1024):
    g=g/g.mean((0,1)); l=g.mean(2,keepdims=True); g=l+(g-l)*sat; g=np.maximum(1+(g-1)*con,0.02)*np.array(mean); 
    im=(np.clip(cv2.resize(g.astype(np.float32),(S,S),interpolation=cv2.INTER_AREA),0,1)**(1/2.2)*255+.5).astype(np.uint8); cv2.imwrite(B+f'as/{n}.webp',im[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q]); cv2.imwrite(B+f'out/g_{n}.jpg',im[...,::-1]); return im
out=[]
g=ortho(rd('crosswalk'),1.9,1400,cx=.1,cz=-.1); g=flat(g,120)
out.append(save('asph',tile(g),[.115,.116,.12],.5,1.25,80))
g=ortho(rd('driving_school'),1.9,1400); g=flat(g,160); out.append(save('asph2',tile(g),[.13,.13,.13],.5,1.15,78))
c=rd('canary_wharf'); g=ortho(c,2.,1400); W=int(1400*3*1.035/4); x0=int(1400*(283-141.5)/553*1.0); 
x0=int(138.5/553*1400); y0=int(106/553*1400); w=int((427.5-138.5)/553*1400*1.5); 
g=ortho(c,3.2,2240); ox=1120-700; X=lambda p:int(ox+p/553*1400); px=(427-138.5)/2; py=(450-106)/4
x1=X(138.5-px); y1=X(106-py); wx=int(4*px/553*1400); wy=int(6*py/553*1400); g=g[y1:y1+wy,x1:x1+wx]; g=flat(cv2.resize(g,(1400,1400)),220)
out.append(save('slab',g,[.34,.33,.315],.7,1.1,80)); print('slab size m',4*px/553*4,6*py/553*4)
g=ortho(rd('hansaplatz'),2.,1400,rot=2.2); g=flat(g[200:1200,200:1200],60); out.append(save('brickp',tile(g),[.30,.265,.235],.35,1.0,78))
g=ortho(rd('reichstag_1'),1.8,1400,cx=.4); g=flat(g,200); out.append(save('grass',tile(g),[.082,.118,.036],1.,1.25,72))
g=ortho(rd('crosswalk'),.9,900,cx=.9,cz=-.9); g=flat(g,60); out.append(save('conc',tile(g),[.5,.5,.5],.3,1.3,80,512))
g=ortho(rd('industrial_sunset'),1.6,1400); g=flat(g,140); out.append(save('soil',tile(g),[.17,.15,.12],.8,1.1,74))
g=ortho(rd('dresden_square'),1.75,1400,rot=-28); g=flat(g,140); out.append(save('cobble',tile(g),[.2,.185,.175],.7,1.1,76))
rows=[np.hstack([np.tile(cv2.resize(i,(260,260)),(2,2,1)) for i in out[k:k+4]]) for k in (0,4)]
cv2.imwrite(B+'out/g_all.jpg',np.vstack(rows)[...,::-1])
