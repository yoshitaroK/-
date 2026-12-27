"""字幕(英語・日本語)を作る"""
S='/tmp/claude-0/s/813403048463/scratchpad/'
P1,P2,EA,P4,TI,N6,N7,N8,N9,R1,EB,R2,R3,WI,CH=0.,4.4,9.6,11.1,14.3,17.5,21.5,25.5,28.8,32.5,38.1,39.7,46.7,49.3,54.3
L=[(1.,2.55,'Your shadow follows you.','影は、あなたについてくる。'),(2.85,4.35,'Everybody knows that.','そんなの、誰でも知ってる。'),(P2+.35,P2+2.3,'So... watch closely.','だから……よく見て。'),(N6+.75,N6+3.2,'That night, something followed me home.','あの夜、「何か」が家までついてきた。'),(N9+1.35,R1-.02,'But the light died, before it could finish.','でも、そいつが「終える」前に、明かりが消えた。'),(R1+1.35,R1+2.7,'Just a dream.','ただの夢だ。'),(R1+3.95,EB-.02,'SHADOW: No. It wasn\'t.','影「いや。夢じゃない」'),(EB+.22,EB+1.55,'What... are you?','お前……何なんだ？'),(R2+.35,R2+1.95,'SHADOW: Half of you.','影「お前の、半分だ」'),(R2+2.15,R2+4.5,'SHADOW: The light died too soon.','影「明かりが消えるのが、早すぎた」'),(R2+4.65,R2+6.9,'SHADOW: The others... finished.','影「ほかの奴らは……終わらせた」'),(R3+.2,R3+1.15,'SHADOW: Quiet.','影「静かに」'),(R3+1.25,R3+3.9,'SHADOW: One of them is outside.','影「外に、一人いる」'),(CH+.35,CH+1.95,'SHADOW: He\'s coming up.','影「上がってくるぞ」'),(CH+2.05,CH+3.45,'SHADOW: Kill the light.','影「明かりを消せ」（A）'),(CH+3.55,CH+5.02,'SHADOW: Open the door.','影「ドアを開けろ」（B）'),(CH+5.12,CH+6.95,'SHADOW: Or... trust me.','影「それとも……俺を信じるか」（C）'),(CH+7.25,CH+8.35,'SHADOW: Choose.','影「選べ」')]
f=lambda t: '%02d:%02d:%02d,%03d'%(t//3600,t%3600//60,t%60,round(t%1*1000)%1000)
for lang,k in (('en',2),('ja',3)):
    e=0
    with open(S+f'out/IT_MOVES_FIRST_ep1_{lang}.srt','w',encoding='utf-8') as o:
        for i,l in enumerate(L,1): assert l[0]>=e and l[1]>l[0]; e=l[1]; o.write(f'{i}\n{f(l[0])} --> {f(l[1])}\n{l[k]}\n\n')
print(open(S+'out/IT_MOVES_FIRST_ep1_ja.srt').read()[-420:])

# 確認用の動画に焼きこむ版(題名と画面の文字の訳も入れ、3択の間は上に出す)
g=lambda t: '%d:%02d:%05.2f'%(t//3600,t%3600//60,t%60)
B=sorted([(a,b_,'T' if a>CH else 'B',t) for a,b_,_,t in L if a<CH+7]+[(TI+1.2,N6-.1,'B','『それは、先に動く』　第1話'),(CH+7.05,CH+10.3,'T','影「選べ」　コメントで A・B・C を。あなたの選択が第2話になる')])
st='Style: %s,Zen Kaku Gothic New,42,&H00F4FAFF,&H00F4FAFF,&H00180A14,&H00000000,1,0,0,0,100,100,0,0,1,4.5,0,%d,20,20,%d,1'
with open(S+'w/ja_burn.ass','w',encoding='utf-8') as o:
    o.write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1280\nPlayResY: 720\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n'+st%('B',2,32)+'\n'+st%('T',8,4)+'\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n')
    for a,b_,k,t in B: o.write(f'Dialogue: 0,{g(a)},{g(b_)},{k},,0,0,0,,{t}\n')
