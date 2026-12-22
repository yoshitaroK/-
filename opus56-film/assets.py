# Builds signed-distance-field textures for every glyph / label used in the film.
import struct, numpy as np, os
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt
FS='node_modules/@fontsource/'
def ttf(src,dst):
    if not os.path.exists(dst):
        f=TTFont(src);f.flavor=None;f.save(dst)
    return dst
IT=lambda w:ttf(f'{FS}inter-tight/files/inter-tight-latin-{w}-normal.woff2',f'it{w}.ttf')
JP=lambda w:ttf(f'{FS}noto-sans-jp/files/noto-sans-jp-japanese-{w}-normal.woff2',f'jp{w}.ttf')
SS=4
out=[];blob=[];off=0
def add(name,runs,cap,padc=.28,track=0.,sizeJP=1.0):
    """runs: list of (text, fontpath). cap = cap height in px of the final tile"""
    global off
    # font size so that Inter cap height (0.727em) == cap*SS
    def fnt(p):
        size=cap*SS/0.727
        if '/jp' in p or p.startswith('jp'): size*=sizeJP*0.90
        return ImageFont.truetype(p,int(round(size)))
    pad=int(round(cap*padc))
    pen=0;parts=[]
    for text,p in runs:
        f=fnt(p)
        for ch in text:
            parts.append((ch,f,pen));pen+=f.getlength(ch)+track*cap*SS
    pen-=track*cap*SS
    W=int(np.ceil(pen/SS))+2*pad;H=cap+2*pad
    im=Image.new('L',(W*SS,H*SS),0);d=ImageDraw.Draw(im)
    for ch,f,x in parts:d.text((pad*SS+x,(H-pad)*SS),ch,font=f,fill=255,anchor='ls')
    m=np.asarray(im)>127
    s=(edt(~m)-edt(m)).astype(np.float32)/SS
    s=s.reshape(H,SS,W,SS).mean((1,3))[::-1]  # row 0 = bottom
    out.append((name,off,W,H,float(cap),float(pad),pen/SS/cap));blob.append(s.ravel().astype(np.float32));off+=s.size
def mixed(text,wjp,wit):
    runs=[]
    for ch in text:
        p=JP(wjp) if ord(ch)>0x2000 and ch not in '→' else IT(wit)
        if runs and runs[-1][1]==p:runs[-1]=(runs[-1][0]+ch,p)
        else:runs.append((ch,p))
    return runs
for ch in '0123456789.%':add('B'+ch,[(ch,IT(800))],300)
add('B倍',[('倍',JP(700))],220,.3)
for ch in 'ClaudeOps':add('T'+ch,[(ch,IT(500))],160,.4)
for i,t in enumerate(['3D設計','ロボット操作','業務の自動化']):add(f'L{i}',mixed(t,700,700),110,.35,.10)
for i,t in enumerate(['BenchCAD 2.1 (with tools)','RoboDojo Sim','AutomationBench 1.5']):add(f'E{i}',[(t,IT(500))],80,.4,.05)
add('S55',[('Opus 5.5',IT(600))],100,.35);add('S56',[('Opus 5.6',IT(600))],100,.35)
add('SRC0',mixed('出典:Anthropic公式発表(2026年12月21日)',400,400),64,.5,.04)
add('SRC1',mixed('出典:Anthropic公式発表(2026年12月21日)・同社による測定',400,400),64,.5,.04)
add('CRED',mixed('映像も音楽も、すべてコードで生成',400,400),64,.5,.14)
with open('assets.bin','wb') as f:
    f.write(struct.pack('<ii',len(out),off))
    for n,o,w,h,c,p,a in out:f.write(struct.pack('<16siiifff',n.encode(),o,w,h,c,p,a))
    f.write(np.concatenate(blob).tobytes())
print(len(out),'textures',off*4/1e6,'MB');print([(o[0],o[2],o[3],round(o[6],2)) for o in out])
