"""音源ライブラリ: 録音サンプルの音高・音量・立ち上がりを測って索引にし、演奏できるようにする"""
import os, re, glob, json, sys
import numpy as np, soundfile as sf
from concurrent.futures import ProcessPoolExecutor
SR = 48000
VS = os.environ.get('VSCO', '/home/user/sgossner/vsco-2-ce') + '/'
PN = os.environ.get('PIANO', '/tmp/claude-0/s/475846330181/scratchpad/npm/node_modules/@audio-samples') + '/'
NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
def midi(name):
    m = re.match(r'([A-G]#?)(-?\d)$', name); return NOTE[m[1]] + 12 * (int(m[2]) + 1)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
# 楽器: (フォルダ, 名前の型, 強弱の型)
INST = {
 'horn': ('Brass/F Horn/sus', r'_([A-G]#?\d)_v(\d)'), 'tbn': ('Brass/Tenor Trombone/sus', r'_([A-G]#?\d)_v(\d)'), 'tuba': ('Brass/Tuba/sus', r'_([A-G]#?\d)_v(\d)'),
 'vln': ('Strings/Violin Section/susVib', r'_([A-G]#?\d)_v(\d)'), 'vlnT': ('Strings/Violin Section/Trem', r'_([A-G]#?\d)_v(\d)'), 'vla': ('Strings/Viola Section/susvib', r'_([A-G]#?\d)_v(\d)'),
 'vc': ('Strings/Cello Section/susvib', r'_([A-G]#?\d)_v(\d)'), 'vcT': ('Strings/Cello Section/trem', r'_([A-G]#?\d)_v(\d)'), 'cb': ('Strings/Solo Contrabass/SusVib', r'_([A-G]#?\d)_v(\d)'),
 'vsolo': ('Strings/Solo Violin/Arco Vib', r'_([A-G]#?\d)_([pf])'), 'fl': ('Woodwinds/Flute/susvib', r'_([A-G]#?\d)_v(\d)'), 'ob': ('Woodwinds/Oboe/Vib', r'_([A-G]#?\d)_v(\d)'), 'cl': ('Woodwinds/Clarinet/susLong', r'_([A-G]#?\d)_v(\d)'),
 'harp': ('Strings/Harp', r'_([A-G]#?\d)_(mp|mf|f)'), 'glock': ('Percussion/Glock', r'_([A-G]#?\d)()\.'),
}
def yin(x, sr, lo, hi):
    """自己相関にもとづく基本周波数"""
    n = len(x); f = np.fft.rfft(x * np.hanning(n), 2 * n); ac = np.fft.irfft(np.abs(f) ** 2)[:n]; w = np.fft.irfft(np.abs(np.fft.rfft(np.hanning(n), 2 * n)) ** 2)[:n]
    ac = ac / np.maximum(w, w[0] * 1e-3); ac /= ac[0]; a, b = int(sr / hi), min(n - 2, int(sr / lo)); k = a + int(np.argmax(ac[a:b])); y0, y1, y2 = ac[k - 1], ac[k], ac[k + 1]; d = (y0 - y2) / (2 * (y0 - 2 * y1 + y2) + 1e-12); return sr / (k + d), y1
def analyse(a):
    inst, path, name, vel = a; x, sr = sf.read(path, dtype='float32', always_2d=True); m = x.mean(1); h = int(sr * .01); e = np.sqrt(np.convolve(m ** 2, np.ones(h) / h, 'same')); pk = e.max(); on = int(np.argmax(e > pk * .06)); on = max(0, on - int(sr * .004))
    nom = midi(name); best = None; L = int(sr * .35)
    segs = [on + int(sr * t) for t in ((.05, .15) if inst in ('harp', 'glock') else (.6, 1.2, 1.9, 2.6))]
    fs = []
    for s in segs:
        if s + L > len(m): continue
        # 名前の音高(オクターブ違いを許す)のまわりだけを探す
        c = []
        for o in (-12, 0, 12): f, v = yin(m[s:s + L], sr, hz(nom + o - 1), hz(nom + o + 1)); c.append((v, o, f))
        fs.append(c)
    bo = {}
    for c in fs:
        for v, o, f in c: bo.setdefault(o, []).append((v, f))
    r = {o: (float(np.mean([v for v, _ in l])), float(np.median([12 * np.log2(f / hz(nom + o)) * 100 for _, f in l]))) for o, l in bo.items()}
    st = m[on + int(sr * .3):on + int(sr * 3)]; rms = float(np.sqrt(np.mean(st ** 2)) + 1e-9); end = len(m) - int(np.argmax(e[::-1] > pk * .02))
    return dict(inst=inst, path=path, nom=nom, vel=str(vel), sr=sr, on=on / sr, end=end / sr, rms=rms, oct=r)
def build(out):
    jobs = []
    for k, (d, rx) in INST.items():
        for p in sorted(glob.glob(VS + d + '/*.wav')):
            m = re.search(rx, os.path.basename(p))
            if m: jobs.append((k, p, m[1], m[2]))
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(analyse, jobs, chunksize=4))
    json.dump(R, open(out, 'w')); return R
if __name__ == '__main__':
    R = build(sys.argv[1])
    for k in INST:
        q = [r for r in R if r['inst'] == k]; print(k, 'n', len(q), {o: round(float(np.mean([r['oct'][o][0] for r in q])), 2) for o in (-12, 0, 12)}, 'cents(0)', [int(r['oct'][0][1]) for r in q][:30], 'dB', int(20 * np.log10(np.mean([r['rms'] for r in q]))))
