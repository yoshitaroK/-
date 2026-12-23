"""混ぜて仕上げる: 各パートの整音 → 響き → 全体の圧縮と頭打ち → WAV。途切れと音量の検査つき"""
import sys, time, os
from engine import *
from engine import _comp, _limit
from concurrent.futures import ThreadPoolExecutor
t0 = time.time(); Z = np.load(BD + 'stems.npz'); st = {k: Z[k] for k in Z.files}
if os.path.exists(BD + 'sfx.npz') and '--nofx' not in sys.argv: F = np.load(BD + 'sfx.npz'); st.update({k: F[k] for k in F.files})
n = max(len(v) for v in st.values())
#        音量  低域切  高域棚(dB)  直接  ホール  大空間
CH = dict(str=(.62, 34, -1.5, .85, .40, .05), brass=(.44, 45, -1.0, .80, .45, .04), piano=(.80, 28, -2.5, .95, .26, .06), harp=(.62, 60, 0., .85, .42, .08), bell=(.85, 300, -3., .7, .55, .22), choir=(.42, 90, -1.0, .75, .55, .12), voice=(.62, 40, 0., .40, .30, .80), drum=(.30, 24, 0., .9, .42, .06), perc=(.85, 30, 0., .9, .40, .04), metal=(.42, 28, 0., .9, .35, .06), solo=(.95, 120, -2.0, .85, .42, .10), wood=(1.5, 120, 0., .75, .50, .06), sub=(.34, 20, 0., 1., .0, .0), amb=(1., 60, 0., 1., .15, .0), fx=(1., 25, 0., .9, .35, .25))
hall = make_ir(); cosm = make_ir((6.5, 7.5, 7.0, 5.0, 2.8, 1.4), .05, 9.0, 11, .1)
def proc(kv):
    k, v = kv; g, lo, hs, d, h, c = CH[k]; x = np.zeros((n, 2), np.float32); x[:len(v)] = v; x = eq(x, 'highpass', lo) * g
    if hs: x = shelf(x, 5500, hs)
    return k, x * d, x * h, x * c
with ThreadPoolExecutor(4) as ex: P = list(ex.map(proc, st.items()))
dry = sum(p[1] for p in P); hs = sum(p[2] for p in P); cs = sum(p[3] for p in P); hs = eq(hs, 'highpass', 110); cs = eq(eq(cs, 'highpass', 90), 'lowpass', 6500)
with ThreadPoolExecutor(2) as ex: a, b = ex.map(lambda q: conv(*q), ((hs, hall), (cs, cosm)))
mx = dry + a * .95 + b * .8; mx = eq(mx, 'highpass', 24)
BAR = 4 * BEAT; nb = 48
TG = [-31, -29, -28, -27, -26, -21.5, -24, -26, -25.5, -24, -18.5, -11.5, -16, -21, -23, -27, -18.5, -18.5, -24, -23, -21.5, -20, -16, -17, -20, -21.5, -26.5, -25.5, -24.5, -21.5, -18.5, -17, -14, -24, -22.5, -17.5, -12, -12, -11, -11, -9.5, -20.5, -23.5, -24, -23.5, -22.5, -30, -40]
if '--raw' not in sys.argv:
    w = mx; t = np.arange(n) / SR; cur = np.array([20 * np.log10(np.sqrt(np.mean(w[int(i * BAR * SR):int((i + 1) * BAR * SR)] ** 2)) + 1e-6) if int(i * BAR * SR) < n else -60 for i in range(nb)]); dl = np.clip(np.array(TG[:nb]) - cur, -9, 12); dl[46] = dl[45]; dl[47] = dl[45]; print('フェーダー', ' '.join(f'{v:.0f}' for v in dl)); xs = (np.arange(nb) + .5) * BAR; gg = np.interp(t, xs, dl); k = int(.8 * SR); kr = np.hanning(k); kr /= kr.sum(); gg = fftconvolve(np.pad(gg, k, 'edge'), kr, 'same')[k:-k]; mx = mx * (10 ** (gg / 20))[:, None].astype(np.float32)
if '-v' in sys.argv:
    print('bar  ' + ' '.join(f'{k[:5]:>5}' for k, *_ in P) + '   mix')
    for i in range(nb):
        s = slice(int(i * BAR * SR), int((i + 1) * BAR * SR)); r = lambda y: 20 * np.log10(np.sqrt(np.mean(y[s] ** 2)) + 1e-6) if len(y[s]) else -99
        print(f'{i + 1:3d}  ' + ' '.join(f'{r(p[1] / max(1e-3, CH[p[0]][3])):5.0f}' for p in P) + f'  {r(mx):5.1f}')
# 曲線: 静かな所を少し持ち上げ、頂点は余裕を残す
x = np.ascontiguousarray((mx * float(os.environ.get('GAIN', '1.0'))).astype(np.float32)); cr = _comp(x, -20., 1.9, .0006, .00004, 6.); x = shelf(x, 9000, 1.5); pre, _ = lufs(x); x *= 10 ** ((-15.2 - pre) / 20); x = np.ascontiguousarray(x.astype(np.float32)); _limit(x, .89, 240., .00025)
L, m = lufs(x); L2 = L; t = np.arange(len(x)) / SR; end = 47.5 * BAR; x *= (smooth(0, .02, t) * (1 - smooth(end - 2.6, end, t)))[:, None].astype(np.float32); x = x[:int(end * SR)]
sf.write(BD + 'music.wav', x, SR, subtype='PCM_24')
# 検査
h = int(.1 * SR); e = 20 * np.log10(np.sqrt(np.mean(x[:len(x) // h * h].reshape(-1, h, 2) ** 2, axis=(1, 2))) + 1e-7); lo = [(round(i * .1, 1), round(float(v), 1)) for i, v in enumerate(e) if v < -46 and .8 < i * .1 < end - 3]; dr = [(round(i * .1, 1), round(float(e[i] - e[i - 4]), 1)) for i in range(12, len(e) - 30) if e[i] - e[i - 4] < -9]
print(f'LUFS {L2:.1f} comp max {cr:.1f}dB peak {20 * np.log10(np.abs(x).max()):.1f} dB  静かすぎる所 {lo[:8]}  急に落ちる所 {dr[:12]}'); 
mm = [f'{np.mean(m[int(i * BAR * 10):int((i + 1) * BAR * 10)]):.0f}' for i in range(47)]; print('小節ごとの音量', ' '.join(mm)); print('time %.1f' % (time.time() - t0))
