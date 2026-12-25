"""2つの映像のコマがずれていないかを確かめる: python3 same.py A B [飛ばす数]  絵の数・時刻の間隔・音の長さと、同じ番号のコマどうしの近さ(PSNR)を出す"""
import sys,subprocess,re,json
A,B=sys.argv[1:3]; k=int(sys.argv[3]) if len(sys.argv)>3 else 12
for p in (A,B):
    o=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time','-of','csv=p=0',p],capture_output=True,text=True).stdout.split(); t=sorted(float(x.strip(',')) for x in o); d=[round((b-a)*24,3) for a,b in zip(t,t[1:])]; j=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,duration,start_time,nb_frames:stream_disposition=default','-of','json',p],capture_output=True,text=True).stdout)['streams']
    print(p.split('/')[-1],'絵',len(t),'始まり %.4f'%t[0],'間隔',min(d),max(d),[(s['codec_name'],s.get('start_time'),s.get('duration'),s.get('disposition',{}).get('default')) for s in j])
f=f"[0:v]select=not(mod(n\\,{k})),setpts=N/24/TB,scale=960:540,format=yuv420p[a];[1:v]select=not(mod(n\\,{k})),setpts=N/24/TB,scale=960:540,format=yuv420p[b];[a][b]psnr=stats_file=-"
o=subprocess.run(['ffmpeg','-v','error','-i',A,'-i',B,'-lavfi',f,'-f','null','/dev/null'],capture_output=True,text=True).stdout; v=[(int(m[1])-1)*k for m in re.finditer(r'n:(\d+)',o)]; q=[99. if m[1]=='inf' else float(m[1]) for m in re.finditer(r'psnr_avg:(\S+)',o)]; z=list(zip(v,q)); print('比べたコマ',len(z),'最小 %.1fdB'%min(q),'38dB より低い所:',[(n,x) for n,x in z if x<38][:20])
