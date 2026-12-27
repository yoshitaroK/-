import numpy as np, soundfile as sf, sys
from kokoro_onnx import Kokoro
D=sys.argv[1]; k=Kokoro(D+'/dl/kokoro.onnx',D+'/dl/voices.bin'); O=D+'/w/voice/'
mix=lambda **w: sum(k.get_voice_style(n)*v for n,v in w.items())
ev=mix(am_michael=.65,am_puck=.35); du=mix(am_fenrir=.5,bm_george=.5)
L=[('e1a',ev,.92,"Your shadow follows you."),('e1b',ev,.95,"Everybody knows that."),('e2',ev,.86,"So... watch closely."),
('e3',ev,.88,"That night, something followed me home."),('e4',ev,.88,"But the light died, before it could finish."),
('e5',ev,.85,"Just a dream."),('e6',ev,.85,"What... are you?"),
('d1',du,.80,"Half of you."),('d2',du,.80,"The light died too soon."),('d3',du,.80,"The others... finished."),('d4',du,.82,"Quiet."),('d5',du,.80,"One of them is outside."),('d0',du,.80,"No. It wasn't.")]
for n,v,sp,t in L:
    a,sr=k.create(t,voice=v,speed=sp,lang='en-us'); sf.write(O+n+'.wav',a,sr); e=np.abs(a)>.02; i=np.where(e)[0]; print(n,sr,round(len(a)/sr,2),'voiced',round(i[0]/sr,2),round(i[-1]/sr,2),t)
