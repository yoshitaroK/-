"""断片化した MP4 を、3小節(10秒)ずつの、それぞれ単独で開ける MP4 に分ける。使い方: pieces.py 入力.mp4 出力フォルダ"""
import sys, os, struct, glob
d = open(sys.argv[1], 'rb').read(); out = sys.argv[2]; os.makedirs(out, exist_ok=True); i, init, fr = 0, b'', []
for f in glob.glob(out + '/*.mp4'): os.remove(f)
while i < len(d):
    n, k = struct.unpack('>I4s', d[i:i + 8]); n = struct.unpack('>Q', d[i + 8:i + 16])[0] if n == 1 else n or len(d) - i
    if k in (b'ftyp', b'moov'): init += d[i:i + n]
    elif k == b'moof': fr.append(d[i:i + n])
    elif k == b'mdat': fr[-1] += d[i:i + n]
    i += n
for j in range(0, len(fr), 3): open(f'{out}/{j // 3:02d}.mp4', 'wb').write(init + b''.join(fr[j:j + 3]))
s = [os.path.getsize(f) / 1e6 for f in sorted(glob.glob(out + '/*.mp4'))]; print(f'{len(fr)}断片 → {len(s)}個、合計{sum(s):.0f}MB、最大{max(s):.1f}MB')
