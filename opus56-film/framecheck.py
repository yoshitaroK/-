#!/usr/bin/env python3
# checks finished raw chunks: brightness jumps between frames (flicker), dead frames; writes 1:1 crops of given frames
import numpy as np,glob,os,sys
from PIL import Image
W,H=1920,1080; B0=.46875; hits=[7*B0,8*B0,12*B0,16*B0,20*B0,24*B0,28*B0]; b={}
def fr(n): return np.memmap('build/raw/%04d.rgb'%(n//60*60),np.uint8,'r').reshape(-1,H,W,3)[n%60]
for f in sorted(glob.glob('build/raw/*.rgb')):
    n0=int(os.path.basename(f)[:4]); m=np.memmap(f,np.uint8,'r').reshape(-1,H,W,3)
    for i in range(len(m)): q=m[i,::12,::12].astype(float); b[n0+i]=(q.mean(),q.std())
k=sorted(b); J=[(abs(b[n][0]-b[n-1][0]),n) for n in k if n-1 in b]
odd=[(n,round(j,1)) for j,n in J if j>6 and min(abs(n/60-h) for h in hits)>.12]
print(len(k),'frames; brightness jumps away from the planned hits:',odd[:20]); print('flat frames (no detail):',[n for n in k if b[n][1]<6])
fl=[abs(b[n][0]-(b[n-1][0]+b[n+1][0])/2) for n in k if n-1 in b and n+1 in b and min(abs(n/60-h) for h in hits)>.3]; print('frame-to-frame flicker: %.2f mean, %.2f max (0-255)'%(np.mean(fl),max(fl)))
if len(sys.argv)>1:
    a=[tuple(map(int,x.split(','))) for x in sys.argv[1:]]; s=Image.new('RGB',(960,480*len(a)))
    for i,(n,x,y) in enumerate(a): s.paste(Image.fromarray(np.array(fr(n)[y:y+480,x:x+960])),(0,480*i))
    s.save('out/crop.jpg',quality=92)
