"""書き出した区間($H/seg/*.mkv)をつないで仕上げる。python3 export.py master|small|hd|av1|join|page [出力フォルダ]
master: 渡す用の4K(HEVC 10bit、再圧縮なし)と1080p(H.264)。av1: ページ用の4K(5秒ほどずつ、CRF=)。hd: ページ用の1080p。join/page: 分割してページのフォルダを作る"""
import sys,os,re,subprocess,glob,time,shutil,ast; from concurrent.futures import ThreadPoolExecutor
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); from pieces import CUTS,END,S
H=os.environ.get('HB','/tmp/claude-0/s/475846330181/scratchpad/h'); O=sys.argv[2] if len(sys.argv)>2 else H+'/out'; os.makedirs(O+'/page',exist_ok=True); os.makedirs(H+'/av1',exist_ok=True)
T='-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv'.split(); SC='out_color_matrix=bt709:in_color_matrix=bt709:in_range=tv:out_range=tv:flags=lanczos+accurate_rnd'
META=['-metadata','title=Hold On','-metadata','comment=Made with programs written by Claude. Photographs: Library of Congress; Cleveland Museum of Art (CC0). Earth: NASA. Skies and textures: Poly Haven (CC0). Piano: Salamander Grand Piano, Alexander Holm (CC BY 3.0)']
PFX=['setpriv','--bounding-set','-sys_nice'] if os.geteuid()==0 and shutil.which('setpriv') else [] # SVT-AV1 は root だと最優先で動いて、ほかの描画を止めてしまうので、その権限を外す
def ff(*a): t=time.time(); subprocess.run(PFX+['nice','-n',os.environ.get('NICE','5'),'ffmpeg','-y','-v','error']+[str(x) for x in a],check=True); print(os.path.basename(str(a[-1])),'%.0f秒'%(time.time()-t),f'{os.path.getsize(a[-1])/1e6:.1f}MB' if os.path.exists(a[-1]) else '',flush=True)
seg=lambda a: f'{H}/seg/{a:05d}.mkv'
def lst():
    m=[seg(a) for a in S[:-1] if not os.path.exists(seg(a))]; assert not m,('まだない',m[:5],len(m)); p=H+'/seg/list.txt'; open(p,'w').write(''.join(f"file '{seg(a)}'\n" for a in S[:-1])); return ['-f','concat','-safe','0','-i',p]
M=O+'/HoldOn_4K.mp4'; A=H+'/out_audio.m4a'; KEY=','.join(f'{max(0,c/24-.01):.4f}' for c in CUTS); FR='+frag_keyframe+empty_moov+default_base_moof+negative_cts_offsets'
def srt(): # ページの日本語字幕(page/index.html の JA)から、渡す用の映像に入れる字幕(はじめは消えている)を作る
    J=ast.literal_eval(re.search(r'const JA=(\[\[.*?\]\]);',open(D+'/../page/index.html',encoding='utf-8').read(),re.S).group(1)); f=lambda t: f'{int(t//3600):02d}:{int(t//60%60):02d}:{int(t%60):02d},{int(round(t%1*1000)):03d}'
    open(H+'/ja.srt','w',encoding='utf-8').write(''.join(f'{i+1}\n{f(a)} --> {f(b)}\n{x}\n\n' for i,(a,b,x) in enumerate(J))); print('字幕',len(J))
SUB=['-c:s','mov_text','-metadata:s:s:0','language=jpn','-metadata:s:s:0','title=日本語','-disposition:s:0','0']
def master(): # 2回目の setts: mkv のミリ秒の端数をなくし、コマの間隔をぴったり 1/24 秒にする(1回目で1/12288秒きざみにしてから)
    srt(); q=M+'.tmp.mp4'; ff(*lst(),'-i',H+'/mus/music.wav','-i',H+'/ja.srt','-map','0:v','-map','1:a','-map','2:s','-c:v','copy','-c:a','aac','-b:a','320k','-c:s','mov_text','-t',END/24,'-video_track_timescale',12288,q)
    ff('-i',q,'-map','0','-c','copy','-bsf:v','setts=pts=round(PTS*TB*24)/(24*TB):dts=round(DTS*TB*24)/(24*TB)','-tag:v','hvc1',*SUB[2:],*META,'-movflags','+faststart','-video_track_timescale',12288,M); os.remove(q)
def fhd(): ff('-i',M,'-map','0:v','-map','0:a','-map','0:s?',*SUB,'-vf',f'scale=1920:1080:{SC},format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-maxrate','20M','-bufsize','30M','-profile:v','high','-level','4.1','-g','48',*T,'-c:a','copy',*META,'-movflags','+faststart',O+'/HoldOn_1080p.mp4')
def audio(): ff('-i',H+'/mus/music.wav','-c:a','aac','-b:a','160k','-t',END/24,A)
def small(): ff('-i',O+'/HoldOn_1080p.mp4','-i',A,'-map','0:v','-map','1:a','-vf',f'scale=960:540:{SC}','-c:v','libx264','-preset','slow','-crf','27','-maxrate','1100k','-bufsize','2200k','-profile:v','high','-g','96',*T,'-c:a','copy','-movflags','+faststart',O+'/page/small.mp4')
def hd(): # 1080p の渡す用があれば、そこから(4Kを2回ほどく時間がいらない)
    I=O+'/HoldOn_1080p.mp4'; I=I if os.path.exists(I) else M
    for p in (1,2): ff('-i',I,'-i',A,'-map','0:v',*([] if p==1 else ['-map','1:a','-c:a','copy']),'-vf',f'scale=1920:1080:{SC},hqdn3d=1.2:1.2:2.5:2.5,format=yuv420p','-c:v','libx264','-preset','medium' if p==1 else 'slow','-profile:v','high','-level','4.0','-aq-mode','3','-b:v',os.environ.get('KHD','3900k'),'-maxrate','14M','-bufsize','20M','-qcomp','.7','-g','999','-force_key_frames',KEY,*T,'-pass',p,'-passlogfile',H+'/av1/p_hd',*(['-f','null','/dev/null'] if p==1 else ['-movflags',FR,'-video_track_timescale',12288,H+'/av1/hd.mp4']))
def av1(only=None): # 5秒ほどの断片ごとに、2つずつ並べて圧縮
    C=os.environ.get('CRF','36'); P=os.environ.get('PRE','10'); E=CUTS+[END]
    def one(n):
        a,b=E[n],E[n+1]; q=f'{H}/av1/{n:02d}_{C}.mp4'
        if os.path.exists(q): return os.path.getsize(q)
        s=max(x for x in S if x<=a); ph=42*24<=a<57*24 # 写真は、紙の粒で大きくなるので少し強めに(38MB → 17MB)
        ff('-i',seg(s),'-an','-vf',f'trim=start_frame={a-s}:end_frame={b-s},setpts=PTS-STARTPTS','-c:v','libsvtav1','-preset',P,'-crf',int(C)+6 if ph else C,'-g','999','-pix_fmt','yuv420p10le','-svtav1-params',f'tune=0:film-grain={14 if ph else 9}:film-grain-denoise=1:lp=2:scd=0:enable-overlays=0',*T,'-video_track_timescale',12288,q+'.tmp.mp4'); os.rename(q+'.tmp.mp4',q); return os.path.getsize(q)
    N=only or range(len(CUTS))
    with ThreadPoolExecutor(2) as ex: z=list(ex.map(one,N))
    print('4K AV1 合計 %.1fMB'%(sum(z)/1e6),'全体の見込み %.0fMB'%(sum(z)/1e6*END/sum(E[n+1]-E[n] for n in N)))
def join():
    C=os.environ.get('CRF','36'); p=H+'/av1/list.txt'; open(p,'w').write(''.join(f"file '{H}/av1/{n:02d}_{C}.mp4'\n" for n in range(len(CUTS)))); ff('-f','concat','-safe','0','-i',p,'-i',A,'-map','0:v','-map','1:a','-c','copy','-movflags',FR,'-video_track_timescale',12288,H+'/av1/uhd.mp4')
def page(): shutil.copy(D+'/../page/poster.jpg',O+'/page/poster.jpg'); r=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=level,profile','-of','csv=p=0',H+'/av1/uhd.mp4'],capture_output=True,text=True).stdout; print(r); lv=re.search(r'(\d+)\s*$',r.strip()).group(1); keys=str(sum(not re.match(r'line3w_|wash_shadow|.*tmp',os.path.basename(q)) for q in glob.glob(H+'/kf/*.npz')+glob.glob(H+'/kf/*/*.npz'))); subprocess.run([sys.executable,D+'/pieces.py',H+'/av1/uhd.mp4',H+'/av1/hd.mp4',O+'/page',f'av01.0.{int(lv):02d}M.10',keys],check=True)
if __name__=='__main__':
    for f in sys.argv[1].split(','): globals()[f.split(':')[0]](*([[int(x) for x in f.split(':')[1].split('+')]] if ':' in f else []))
