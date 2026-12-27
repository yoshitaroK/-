import numpy as np, soundfile as sf, sys
from kokoro_onnx import Kokoro
D=sys.argv[1]; k=Kokoro(D+'/dl/kokoro.onnx',D+'/dl/voices.bin'); O=D+'/w/voice/'
mix=lambda **w: sum(k.get_voice_style(n)*v for n,v in w.items()); du=mix(am_fenrir=.5,bm_george=.5)
for n,v,sp,t in [('c0',du,.80,"He's coming up."),('c1',du,.80,"Kill the light."),('c2',du,.80,"Open the door."),('c3',du,.76,"Or... trust me."),('c4',du,.80,"Choose.")]:
    a,sr=k.create(t,voice=v,speed=sp,lang='en-us'); sf.write(O+n+'.wav',a,sr); e=np.abs(a)>.02; i=np.where(e)[0]; print(n,round(len(a)/sr,2),'voiced',round(i[0]/sr,2),round(i[-1]/sr,2),t)
