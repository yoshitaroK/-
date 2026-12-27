import soundfile as sf,numpy as np,sys
from scipy.signal import resample_poly
from pocketsphinx import Decoder,Config,get_model_path
W='/tmp/claude-0/s/813403048463/scratchpad/w/'; x,sr=sf.read(sys.argv[1]); x=x.mean(1) if x.ndim>1 else x
P1,P2,EA,P4,TI,N6,N7,N8,N9,R1,EB,R2,R3,WI,CH=0.,4.4,9.6,11.1,14.3,17.5,21.5,25.5,28.8,32.5,38.1,39.7,46.7,49.3,54.3
L=[('e1a',1.,1.33,'your shadow follows you'),('e1b',2.85,1.08,'everybody knows that'),('e2',P2+.35,1.49,'so watch closely'),('e3',N6+.75,1.87,'that night something followed me home'),('e4',N9+1.35,2.34,'but the light died before it could finish'),('e5',R1+1.35,.97,'just a dream'),('d0',R1+3.95,1.59,"no it wasn't"),('e6',EB+.22,1.05,'what are you'),('d1',R2+.35,1.34,'half of you'),('d2',R2+2.15,2.14,'the light died too soon'),('d3',R2+4.65,1.83,'the others finished'),('d4',R3+.2,.9,'quiet'),('d5',R3+1.25,2.26,'one of them is outside'),('c0',CH+.35,1.49,"he's coming up"),('c1',CH+2.05,1.34,'kill the light'),('c2',CH+3.55,1.56,'open the door'),('c3',CH+5.12,1.74,'or trust me'),('c4',CH+7.25,.96,'choose')]
D=['follow the light','call the doctor','feel the night','open the box','he is going home','half an hour','nothing else matters','the lights are too strong','lose','just the train','what were you','crisis','all the others furnished','one of us is inside']
g='#JSGF V1.0; grammar g; public <s> = '+' | '.join([l[3] for l in L]+D)+';'
import os; c=Config(hmm=get_model_path('en-us/en-us'),dict=get_model_path('en-us/cmudict-en-us.dict'),logfn='/dev/null'); d=Decoder(c); d.add_jsgf_string('g',g); d.activate_search('g'); ok=0
for n,t,du,txt in L:
    y=x[int(max(0,t-.18)*sr):int((t+du+.25)*sr)]; y=resample_poly(y,1,sr//16000); y=y/np.abs(y).max()*.7; d.start_utt(); d.process_raw((y*32767).astype(np.int16).tobytes(),full_utt=True); d.end_utt(); h=d.hyp(); h=h.hypstr if h else None; ok+=h==txt; print(n,'OK ' if h==txt else 'NG ',txt,'' if h==txt else f'-> {h}')
print('正解',ok,'/',len(L))
