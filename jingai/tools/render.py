"""本番の描画。1小節(80コマ)ずつ可逆圧縮(FFV1 10bit)で書き出す。途中で止まっても、同じコマンドでできていない小節から続けられる
使い方: python3 tools/render.py <ビルドフォルダ> <出力フォルダ> [小節,小節-小節,...]"""
import subprocess, sys, os, time
B, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); END = 3800
bars = []
for q in (sys.argv[3] if len(sys.argv) > 3 else '1-48').split(','): a, _, b = q.partition('-'); bars += range(int(a), int(b or a) + 1)
def count(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p], capture_output=True, text=True); return int(r.stdout.strip().strip(',') or 0) if r.returncode == 0 else 0
for b in bars:
    f0, f1 = (b - 1) * 80, min(END, b * 80); p = f'{O}/b{b:02d}.mkv'
    if f0 >= END or (os.path.exists(p) and count(p) == f1 - f0): continue
    t = time.time(); tmp = f'{O}/tmp_b{b:02d}.mkv'; e = dict(os.environ, GRAIN='0', OMP_WAIT_POLICY='passive')
    v = subprocess.Popen([B + '/film_final', B, '1920', '1080', '-', str(f0), str(f1)], stdout=subprocess.PIPE, stderr=open(f'{O}/b{b:02d}.log', 'w'), env=e)
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'ffv1', '-level', '3', '-slices', '16', '-g', '1', '-pix_fmt', 'gbrp10le', tmp], stdin=v.stdout); v.wait()
    n = count(tmp)
    if v.returncode or r.returncode or n != f1 - f0: print(f'小節{b}: 失敗 film={v.returncode} ffmpeg={r.returncode} コマ={n}', flush=True); sys.exit(1)
    os.replace(tmp, p); print(f'小節{b}: {n}コマ {time.time() - t:.0f}秒 {os.path.getsize(p) / 1e6:.0f}MB', flush=True)
print('完了', flush=True)
