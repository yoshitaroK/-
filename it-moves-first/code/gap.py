import numpy as np
d=np.load('/tmp/claude-0/s/813403048463/scratchpad/w/au/stems.npz'); sr=12000; w=int(.1*sr); x=d['mus'].mean(1); n=len(x)//w; r=20*np.log10(np.sqrt((x[:n*w].reshape(n,w)**2).mean(1))+1e-7)
lo=[i for i in range(3,634) if r[i]<-40]; print('曲が-40dBより小さい所(0.1秒単位):',[i/10 for i in lo]); print('曲の1秒ごと',' '.join('%d'%r[i*10:i*10+10].mean() for i in range(65))); j=np.abs(np.diff(r[3:634])); print('急な変化15dB以上:',[(round((i+3)/10,1),round(float(r[i+4]-r[i+3]),1)) for i in np.where(j>15)[0]])
