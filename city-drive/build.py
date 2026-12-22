#!/usr/bin/env python3
# src/ と assets/ を1つの index.html にまとめる：  python3 build.py
import base64,json,os
D=os.path.dirname(os.path.abspath(__file__));R=lambda p:open(os.path.join(D,p),encoding='utf8').read()
A={}
for f in sorted(os.listdir(D+'/assets')):
    if f.endswith('.webp'):A[f[:-5]]='data:image/webp;base64,'+base64.b64encode(open(D+'/assets/'+f,'rb').read()).decode()
out=[R('src/page_top.html').rstrip('\n'),'\n<script>window.ASSET='+json.dumps(A)+';']
if os.path.exists(D+'/assets/peds.json'):
    m=json.loads(R('assets/peds.json'));m['data']=base64.b64encode(open(D+'/assets/peds.bin','rb').read()).decode();out.append('window.PEDS='+json.dumps(m)+';')
out.append('window.SKYJ='+json.dumps(json.loads(R('assets/sky.json')))+';</script>\n<script>\n')
for f in ['1_base.js','gfx.js','3_draw.js','4_town.js','5a_cars.js','5_traffic.js','6_drive.js','7_sky.js','8_ui.js','9_loop.js']:out.append(R('src/'+f))
out.append(R('src/page_end.html'))
s=''.join(out);open(D+'/index.html','w',encoding='utf8').write(s);print('index.html',round(len(s.encode())/1e6,2),'MB')
