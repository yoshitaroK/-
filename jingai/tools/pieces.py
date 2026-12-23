"""断片化した MP4 を、5秒ほどずつの、それぞれ単独で開ける MP4 に分ける。使い方: pieces.py hd.mp4 sd.mp4 ページのフォルダ
同じ位置で切った hd/NN.mp4 と sd/NN.mp4 を作り、page/index.html に開始コマと大きさ(KB)の表を入れて書き出す。 pieces.py cuts: 切れ目の時刻を出力(書き出しでキーフレームを置く)"""
import sys, os, struct, glob, json
FPS, PTS = 24, '6,000'  # PTS: いちばん細かいコマの光の粒の数(万個。描画記録の最大 60.6M点)
SHOTS = [0, 380, 640, 720, 1040, 1256, 1336, 2640, 2720, 2880, 3800]  # 場面の切り替わり。長いところは5秒ほどに等分する
CUTS = [round(a + (b - a) * i / n) for a, b in zip(SHOTS, SHOTS[1:]) for n in [max(1, round((b - a) / 118))] for i in range(n)]
if sys.argv[1] == 'cuts': print(','.join(f'{max(0, c / FPS - .01):.4f}' for c in CUTS)); sys.exit()
def boxes(d, a, b):
    while a < b:
        n, k = struct.unpack('>I4s', d[a:a + 8]); h = 8
        if n == 1: n, h = struct.unpack('>Q', d[a + 8:a + 16])[0], 16
        yield k, a, a + h, a + (n or b - a); a += n or b - a
def start(d, a, b):  # 断片の開始時刻(トラックごと)
    r = {}
    for k, _, x, y in boxes(d, a, b):
        if k == b'traf':
            q = {k: x for k, _, x, _ in boxes(d, x, y)}; t = q[b'tfdt']; r[struct.unpack('>I', d[q[b'tfhd'] + 4:q[b'tfhd'] + 8])[0]] = struct.unpack('>Q', d[t + 4:t + 12])[0] if d[t] else struct.unpack('>I', d[t + 4:t + 8])[0]
    return r
def read(p):
    d = open(p, 'rb').read(); init, fr = b'', []
    for k, a, x, b in boxes(d, 0, len(d)):
        if k in (b'ftyp', b'moov'): init += d[a:b]
        elif k == b'moof': fr.append([start(d, x, b), d[a:b]])
        elif k == b'mdat': fr[-1][1] += d[a:b]
    return init, fr
A = [read(p) for p in sys.argv[1:3]]; out = sys.argv[3]; table = [[c] for c in CUTS]; audio = []
for q, (init, fr) in zip(('hd', 'sd'), A):
    at = {round(f[0][1] * FPS / 12288): i for i, f in enumerate(fr)}; ix = [at[c] for c in CUTS] + [len(fr)]; audio.append([fr[i][0][2] for i in ix[:-1]])
    os.makedirs(f'{out}/{q}', exist_ok=True); [os.remove(f) for f in glob.glob(f'{out}/{q}/*')]
    for n, (i, j) in enumerate(zip(ix, ix[1:])): d = init + b''.join(f[1] for f in fr[i:j]); open(f'{out}/{q}/{n:02d}.mp4', 'wb').write(d); table[n].append(len(d) // 1000)
assert audio[0] == audio[1], '音の切れ目がそろっていない'  # そろっていないと、hd と sd を切り替えたときに音が途切れる
s = open(os.path.dirname(os.path.abspath(__file__)) + '/../page/index.html', encoding='utf-8').read(); open(out + '/index.html', 'w', encoding='utf-8').write(s.replace('__PTS__', PTS).replace('__CUT__', json.dumps(table, separators=(',', ':'))))
for k, q in ((1, 'hd'), (2, 'sd')): s = [t[k] / 1000 for t in table]; print(f'{q}: {len(s)}個、合計{sum(s):.0f}MB、最大{max(s):.1f}MB')
n = sum(os.path.getsize(os.path.join(a, f)) for a, _, b in os.walk(out) for f in b); print(f'ページ全体 {n} バイト(上限 {2**28}、残り {(2**28 - n) / 1e6:.1f}MB)')
