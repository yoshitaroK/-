"""縦長版に焼きこむ英語字幕(画面の下4分の1は、アプリの文字がかぶるので避ける)"""
import re; S='/tmp/claude-0/s/813403048463/scratchpad/'; src=open(S+'w/subs.py',encoding='utf-8').read(); ns={}; exec(src[src.index('P1,P2,EA'):src.index("f=lambda t:")],ns); L,CH=ns['L'],ns['CH']
g=lambda t: '%d:%02d:%05.2f'%(t//3600,t%3600//60,t%60); BR={'That night, something followed me home.':'That night,\\Nsomething followed me home.','But the light died, before it could finish.':'But the light died,\\Nbefore it could finish.'}
st='Style: %s,Barlow Condensed,%d,%s,&H00FFFFFF,%s,&H00000000,1,%d,0,0,100,100,1,0,1,%s,0,2,90,90,%d,1'
o=['[Script Info]','ScriptType: v4.00+','PlayResX: 1080','PlayResY: 1920','WrapStyle: 0','','[V4+ Styles]','Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding',
 st%('E',92,'&H00F2FBFF','&H00180A14',0,6,500),st%('S',98,'&H00FFC9DC','&H00560A34',1,6,500),st%('C',98,'&H00FFC9DC','&H00560A34',1,6,376),'','[Events]','Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text']
for a,b,en,_ in L:
    sh=en.startswith('SHADOW: '); t=en.replace('SHADOW: ',''); k='S' if sh else 'E'
    if a>=CH:
        if t.startswith(('Kill','Open','Choose')): continue # 画面の文字と同じなので出さない
        k='C'; b=min(b,CH+6.5)
    o.append(f'Dialogue: 0,{g(a)},{g(b)},{k},,0,0,0,,{{\\blur0.8}}{BR.get(t,t)}')
open(S+'w/en_v.ass','w',encoding='utf-8').write('\n'.join(o)+'\n'); print(len(o)-14,'行')
