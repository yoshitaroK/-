"""区間の一部を描き直したもの(patch.py)を、もとの区間に差しこむ: python3 regop.py もとの区間.mkv 区間の始めのコマ 描き直し.mkv 描き直しの始めのコマ 出力.mkv(再圧縮なし)"""
import sys,subprocess,os,shutil
A,s,B,b,O=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),sys.argv[5]; W=O+'.w'; shutil.rmtree(W,ignore_errors=True); os.makedirs(W); ff=lambda *a: subprocess.run(['ffmpeg','-y','-v','error',*map(str,a)],check=True)
n=lambda p: len(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time','-of','csv=p=0',p],capture_output=True,text=True,check=True).stdout.split())
N,m=n(A),n(B); i=b-s; j=i+m; E=[x for x in (i,j) if 0<x<N]; ff('-i',A,'-c','copy','-f','segment','-segment_frames',','.join(map(str,E)),'-reset_timestamps','1',W+'/%d.mkv'); e=[0]+E+[N]; L=[]
for k,(x,y) in enumerate(zip(e,e[1:])): p=B if x==i else f'{W}/{k}.mkv'; assert n(p)==y-x,(p,n(p),y-x); L.append(p)
open(W+'/l.txt','w').write(''.join(f"file '{os.path.abspath(p)}'\nduration {(y-x)/24:.6f}\n" for p,x,y in zip(L,e,e[1:]))); ff('-f','concat','-safe','0','-i',W+'/l.txt','-c','copy',O+'.tmp.mkv'); assert n(O+'.tmp.mkv')==N; os.replace(O+'.tmp.mkv',O); shutil.rmtree(W); print('差しこんだ',os.path.basename(O),N,'コマのうち',i,'〜',j)
