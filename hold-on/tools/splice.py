"""直した所だけを、1080p の渡す用(fhd)とページ用(hd)で入れかえる(全部を圧縮し直すと20分かかるため): python3 splice.py fhd|hd 始め-終わり [始め-終わり ...](コマの番号。終わりはふくまない)
古いファイルをキーフレームで切り、変わった所だけを新しい4Kから同じ設定で圧縮して、つなぎ直す。$H/old/ に古いファイルを置いておく(fhd: 1080p.mp4、hd: hd.mp4)"""
import sys,os,subprocess,glob,shutil; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); sys.argv,ARG=[sys.argv[0]],sys.argv[1:]
import export as X; from pieces import CUTS,END
H=X.H; W=H+'/sp_'+ARG[0]; shutil.rmtree(W,ignore_errors=True); os.makedirs(W); R=[tuple(map(int,a.split('-'))) for a in ARG[1:]]
def packets(p): # (コマの番号, キーフレームか, 大きさ)
    o=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time,size,flags','-of','csv=p=0',p],capture_output=True,text=True,check=True).stdout.split(); z=[l.split(',') for l in o]; b=min(float(q[0]) for q in z); return [(round((float(q[0])-b)*24),'K' in q[2],int(q[1])) for q in z]
def run(old,encode,tail): # tail: 音などをつけて書き出す
    P=packets(old); K=sorted(n for n,k,_ in P if k)+[END]; assert len(P)==END,len(P); J=[]
    for a,b in sorted(R): a=max(k for k in K if k<=a); b=min(k for k in K if k>=b); J.append([a,b]) if not J or a>J[-1][1] else J[-1].__setitem__(1,max(b,J[-1][1]))
    B=sorted({x for j in J for x in j}-{0,END}); X.ff('-i',old,'-map','0:v','-c','copy','-f','segment','-segment_frames',','.join(map(str,B)),'-reset_timestamps','1','-segment_format','mp4','-segment_format_options','video_track_timescale=12288',W+'/p%02d.mp4'); E=[0]+B+[END]; L=[]
    for n,(a,b) in enumerate(zip(E,E[1:])):
        p=f'{W}/p{n:02d}.mp4'
        if [a,b] in J: q=f'{W}/n{n:02d}.mp4'; encode(a,b,q,sum(s for f,_,s in P if a<=f<b)*8/((b-a)/24)); p=q
        c=len(packets(p)); assert c==b-a,(p,c,b-a); L.append(p); print(('新' if p[-7]=='n' else '元'),a,b,flush=True)
    open(W+'/l.txt','w').write(''.join(f"file '{p}'\n" for p in L)); tail(['-f','concat','-safe','0','-i',W+'/l.txt']); shutil.rmtree(W)
cut=lambda a: ['-ss',f'{max(0,a/24-.01):.5f}']
def fhd():
    enc=lambda a,b,q,_: X.ff(*cut(a),'-i',X.M,'-map','0:v','-frames:v',b-a,'-vf',f'scale=1920:1080:{X.SC},format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-maxrate','20M','-bufsize','30M','-profile:v','high','-level','4.1','-g','48',*X.T,'-video_track_timescale',12288,q)
    run(H+'/old/1080p.mp4',enc,lambda I: X.ff(*I,'-i',X.M,'-map','0:v','-map','1:a','-map','1:s?','-c','copy','-metadata:s:s:0','language=jpn','-metadata:s:s:0','title=日本語','-disposition:s:0','0',*X.META,'-movflags','+faststart','-video_track_timescale',12288,os.environ.get('SPOUT',X.O+'/HoldOn_1080p.mp4')))
def hd():
    def enc(a,b,q,rate):
        key=','.join(f'{max(0,(c-a)/24-.01):.4f}' for c in CUTS if a<=c<b)
        for p in (1,2): X.ff(*cut(a),'-i',X.O+'/HoldOn_1080p.mp4','-map','0:v','-frames:v',b-a,'-vf',f'scale=1920:1080:{X.SC},hqdn3d=1.2:1.2:2.5:2.5,format=yuv420p','-c:v','libx264','-preset','medium' if p==1 else 'slow','-profile:v','high','-level','4.0','-aq-mode','3','-b:v',int(rate),'-maxrate','14M','-bufsize','20M','-qcomp','.7','-g','999','-force_key_frames',key,*X.T,'-pass',p,'-passlogfile',W+'/ps',*(['-f','null','/dev/null'] if p==1 else ['-video_track_timescale',12288,q]))
    run(H+'/old/hd.mp4',enc,lambda I: X.ff(*I,'-i',X.A,'-map','0:v','-map','1:a','-c','copy','-movflags',X.FR,'-video_track_timescale',12288,os.environ.get('SPOUT',H+'/av1/hd.mp4')))
if __name__=='__main__': {'fhd':fhd,'hd':hd}[ARG[0]](); print(ARG[0],'できた',flush=True)
