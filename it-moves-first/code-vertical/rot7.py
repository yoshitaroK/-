"""真上からの場面(N7)は、描いた絵を90度まわして縦長に使う"""
import numpy as np,glob,os
R='/tmp/claude-0/s/813403048463/scratchpad/w/'; r=lambda a: np.rot90(a,1,(0,1)).copy()
d=np.load(R+'plate/N7_1600.npz'); np.savez(R+'platev/N7_900.npz',**{k:r(d[k]) for k in d.files})
for f in sorted(glob.glob(R+'dy/N7_*.npz')):
    d=np.load(f); o={k:(r(d[k]) if d[k].ndim>=2 and k!='eye' else d[k]) for k in d.files}
    if 'box' in d.files: x0,y0,W,H=[int(v) for v in d['box']]; hh,w=d['m'].shape; x0=min(x0,W-w); y0=min(y0,H-hh); o['box']=np.array([y0,W-(x0+w),H,W])
    np.savez(R+'dyv/'+os.path.basename(f),**o)
print('ok',len(glob.glob(R+'dyv/N7_*.npz')))
