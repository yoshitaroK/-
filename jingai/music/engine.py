"""演奏エンジン: 録音サンプルの再生(音高補正・持続音のループ・強弱で音色を混ぜる)、合成合唱、響き、仕上げ"""
import json, os, numpy as np, soundfile as sf
from numba import njit, prange
from scipy.signal import fftconvolve, butter, sosfiltfilt, sosfilt
SR = 48000; BPM = 72.0; BEAT = 60 / BPM
BD = os.environ.get('JB', '/tmp/claude-0/s/475846330181/scratchpad/build') + '/'
PN = os.environ.get('PIANO', '/tmp/claude-0/s/475846330181/scratchpad/npm/node_modules/@audio-samples') + '/'
NOTE = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11}
def N(s): return s if not isinstance(s, str) else NOTE[s[:-1]] + 12 * (int(s[-1]) + 1)
OCT = dict(horn=12, tbn=12, tuba=12, vln=12, vlnT=12, vla=12, vc=12, vcT=12, cb=12, vsolo=0, fl=12, ob=12, cl=12, harp=0, glock=12)
VMAP = {'1': 0, '2': 1, '3': 1, '4': 1, 'p': 0, 'f': 1, 'mp': 0, 'mf': 0, '': 0}
@njit(fastmath=True)
def _play(out, x, p0, ratio, st, env, gl, gr, la, lb, lx):
    n = len(env); m = x.shape[0] - 3; L = lb - la
    for i in range(n):
        k = st + i
        if k < 0 or k >= out.shape[0]: continue
        p = p0 + i * ratio; w = 0.0
        if L > 0:
            while p >= lb: p -= L
            if p > lb - lx and i * ratio + p0 > lb - lx - 1: w = (p - (lb - lx)) / lx
        if p >= m or p < 1: continue
        j = int(p); f = p - j; e = env[i]
        for c in range(2):
            a, b, d, g = x[j - 1, c], x[j, c], x[j + 1, c], x[j + 2, c]; v = b + .5 * f * (d - a + f * (2 * a - 5 * b + 4 * d - g + f * (3 * (b - d) + g - a)))
            if w > 0:
                q = p - L; jj = int(q); ff = q - jj
                if jj >= 1: u = x[jj, c] * (1 - ff) + x[jj + 1, c] * ff; v = v * np.sqrt(1 - w) + u * np.sqrt(w)
            out[k, c] += v * e * (gl if c == 0 else gr)
class Lib:
    def __init__(s):
        s.r = {}; s.cache = {}
        for q in json.load(open(BD + 'samples.json')):
            i = q['inst']; ce = q['oct'].get(str(OCT[i] if i != 'glock' else 0), q['oct']['0'])[1]
            if i == 'glock': ce = 13
            if i == 'cl' and ce < -60: pass
            s.r.setdefault(i, []).append(dict(m=q['nom'] + OCT[i] + ce / 100, v=VMAP.get(q['vel'], 0), vr=q['vel'], p=q['path'], on=q['on'], end=q['end'], rms=q['rms']))
        P = []
        for v in (2, 4, 6, 8, 10, 12, 14):
            for f in os.listdir(PN + f'piano-velocity{v}/audio'): P.append(dict(m=N(f.split('v')[0]), v=v, p=PN + f'piano-velocity{v}/audio/' + f, on=None))
        s.r['piano'] = P
        for k, f in (('aah', 'choir_aah'), ('ooh', 'choir_ooh')):
            if os.path.exists(BD + f + '.wav'):
                x, _ = sf.read(BD + f + '.wav', dtype='float32', always_2d=True); L = []
                for i, n in enumerate(range(38, 90, 2)): a = int(i * 9 * SR); y = x[a:a + int(8.9 * SR)]; L.append(dict(m=float(n), v=0, vr='1', data=y, on=.02, end=7.9, rms=float(np.sqrt(np.mean(y[SR:6 * SR] ** 2)) + 1e-9)))
                s.r[k] = L
    def load(s, q):
        if 'data' in q: return q['data'], SR
        if q['p'] not in s.cache:
            x, sr = sf.read(q['p'], dtype='float32', always_2d=True); x = x if x.shape[1] == 2 else np.repeat(x, 2, 1); s.cache[q['p']] = (x, sr)
        return s.cache[q['p']]
    def near(s, inst, m, v, k=0):
        c = [q for q in s.r[inst] if q['v'] == v] or s.r[inst]; c = sorted(c, key=lambda q: (abs(q['m'] - m), q['p'] if 'p' in q else '')); u = []; 
        for q in c:
            if all(abs(q['m'] - w['m']) > .6 for w in u): u.append(q)
        return u[min(k, len(u) - 1)]
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def pan(p): a = (p + 1) * np.pi / 4; return np.cos(a) * 1.414, np.sin(a) * 1.414
class Mix:
    def __init__(s, sec, lib, seed=1): s.n = int(sec * SR); s.lib = lib; s.bus = {}; s.rng = np.random.default_rng(seed); s.count = 0
    def b(s, name): return s.bus.setdefault(name, np.zeros((s.n, 2), np.float32))
    def sus(s, bus, inst, t, dur, note, d=(.5, .5, .5), g=1., pn=0., att=.10, rel=.35, leg=False, div=1, det=4., range_db=23., lead=.05):
        """持続音。d=(始め,中,終わり)の強さ(0..1)。強さで音量と弱奏/強奏の音色を混ぜる"""
        m = N(note); s.count += 1
        for k in range(div):
            tt = t - lead + (s.rng.uniform(-.012, .012) if k == 0 else s.rng.uniform(.004, .030)); nn = int((dur + lead + rel) * SR); x = np.arange(nn) / SR; u = np.clip(x / max(.01, dur + lead), 0, 1); c0, c1, c2 = d; dy = np.where(u < .5, c0 + (c1 - c0) * smooth(0, .5, u), c1 + (c2 - c1) * smooth(.5, 1, u))
            en = smooth(0, att, x) * (1 - smooth(dur + lead, dur + lead + rel, x)) * 10 ** ((dy - 1) * range_db / 20); lm = smooth(.42, .85, dy); q0 = s.lib.near(inst, m, 0, k); q1 = s.lib.near(inst, m, 1, k); 
            for q, w in ([(q0, np.ones(nn))] if q0 is q1 else [(q0, np.sqrt(1 - lm)), (q1, np.sqrt(lm))]):
                if w.max() < 1e-3: continue
                data, sr = s.lib.load(q); ra = 2 ** ((m - q['m'] + (s.rng.uniform(-det, det) if k else s.rng.uniform(-1.5, 1.5)) / 100) / 12) * sr / SR; o = q['on'] + (.16 if leg else 0.0) + (s.rng.uniform(.0, .12) if k else 0); la = (q['on'] + 1.3) * sr; lb = max(la + .5 * sr, (q['end'] - .75) * sr); lx = min(.9 * sr, (lb - la) * .45, la - 2)
                e = (en * w * g * .1 / q['rms'] / np.sqrt(div)).astype(np.float32); p2 = np.clip(pn + (0 if div == 1 else (-.18 if k % 2 == 0 else .18)), -1, 1); gl, gr = pan(p2); _play(s.b(bus), data, o * sr, ra, int(tt * SR), e, gl, gr, la, lb, lx)
    def hit(s, bus, inst, t, note, v=.5, g=1., pn=0., dur=6., damp=.3, bright=1.):
        """減衰音(ピアノ・ハープ・鉄琴)"""
        m = N(note); s.count += 1
        if inst == 'piano':
            lay = np.interp(v, [0, .18, .34, .50, .66, .82, 1], [2, 4, 6, 8, 10, 12, 14]); vs = [2, 4, 6, 8, 10, 12, 14]; L = min(vs, key=lambda z: abs(z - lay)); q = min((q for q in s.lib.r['piano'] if q['v'] == L), key=lambda q: abs(q['m'] - m)); data, sr = s.lib.load(q)
            if q['on'] is None: e0 = np.abs(data).max(1); q['on'] = max(0, int(np.argmax(e0 > e0.max() * .03)) - int(.003 * sr)) / sr; q['pk'] = float(np.sqrt(np.mean(data[int(q['on'] * sr):int((q['on'] + .5) * sr)] ** 2)) + 1e-9)
            amp = 10 ** ((v - 1) * 28 / 20) * .16 / q['pk'] * (1 + .0 * m); gn = g * amp; w = np.clip((m - 60) / 40, -.5, .6); gl, gr = pan(pn + w * .35)
        else:
            q = s.lib.near(inst, m, 0); data, sr = s.lib.load(q); pk = q.get('pk')
            if pk is None: a = int(q['on'] * sr); pk = q['pk'] = float(np.sqrt(np.mean(data[a:a + int(.4 * sr)] ** 2)) + 1e-9)
            gn = g * 10 ** ((v - 1) * 24 / 20) * .16 / pk; gl, gr = pan(pn)
        n = int((dur + damp) * SR); x = np.arange(n) / SR; e = (gn * (1 - smooth(dur, dur + damp, x)) * np.minimum(1, x / .002 + .2)).astype(np.float32); _play(s.b(bus), data, q['on'] * sr + 1, 2 ** ((m - q['m']) / 12) * sr / SR, int((t + s.rng.uniform(-.004, .004)) * SR), e, gl, gr, 0, 0, 1)
    def wav(s, bus, path, t, g=1., pn=0., ratio=1., dur=None, damp=.5, start=0., att=0., rev=False, env=None):
        key = path; 
        if key not in s.lib.cache: x, sr = sf.read(path, dtype='float32', always_2d=True); s.lib.cache[key] = (x if x.shape[1] == 2 else np.repeat(x, 2, 1), sr)
        x, sr = s.lib.cache[key]; x = np.ascontiguousarray(x[::-1]) if rev else x; L = (len(x) / sr - start) / ratio * 1.0; dur = L if dur is None else dur; n = int((dur + damp) * SR); u = np.arange(n) / SR; e = g * (1 - smooth(dur, dur + damp, u)) * (smooth(0, att, u) if att > 0 else 1)
        if env is not None: e = e * np.interp(u, [p[0] for p in env], [p[1] for p in env])
        gl, gr = pan(pn); _play(s.b(bus), x, start * sr + 1, ratio * sr / SR, int(t * SR), (e * np.ones(n)).astype(np.float32), gl, gr, 0, 0, 1)
    def add(s, bus, t, y, g=1.): # y: (n,2)
        a = int(t * SR); b = s.b(bus); i0 = max(0, -a); n = min(len(y) - i0, s.n - max(0, a)); 
        if n > 0: b[max(0, a):max(0, a) + n] += (y[i0:i0 + n] * g).astype(np.float32)
# ---- 合成合唱: 声帯の倍音を母音の共鳴でかたどり、大勢を少しずつずらして重ねる ----
FORM = {'a': ((730, 90, 1), (1150, 110, .55), (2650, 160, .22), (3500, 220, .10)), 'o': ((430, 80, 1), (820, 90, .42), (2500, 160, .08), (3300, 220, .04)), 'u': ((330, 70, 1), (720, 90, .20), (2350, 170, .03), (3200, 220, .015)), 'm': ((250, 60, 1), (1000, 140, .06), (2200, 200, .015), (3000, 260, .006))}
def table(f0, v0, v1, w, rng):
    h = np.arange(1, max(2, min(60, int(7000 / f0)))) ; f = h * f0
    def res(v): return sum(a / (1 + ((f - c) / b) ** 2) for c, b, a in FORM[v]) + .012
    A = (res(v0) * (1 - w) + res(v1) * w) * h ** -.85; A /= np.sqrt((A ** 2).sum()); ph = rng.uniform(0, 2 * np.pi, len(h)); x = np.arange(2048) / 2048; return (A[:, None] * np.sin(2 * np.pi * h[:, None] * x[None] + ph[:, None])).sum(0).astype(np.float32)
@njit(fastmath=True, parallel=True)
def _sing(out, T0, T1, f0, vr, vd, vp, dr, dp, am, ap, pl, pr, mv, env, st, sr):
    nv = len(f0); n = out.shape[0]; bl = 4096
    acc = np.zeros((nv, n, 2), np.float32)
    for s in prange(nv):
        ph = ap[s] * .5; 
        for i in range(n):
            t = i / sr - st[s]
            if t < 0: continue
            on = min(1.0, t / 1.2); f = f0[s] * 2 ** ((vd[s] * on * np.sin(6.2831853 * vr[s] * t + vp[s]) + dr[s] * np.sin(6.2831853 * .31 * t + dp[s]) + 6 * np.sin(6.2831853 * 1.13 * t + dp[s] * 3)) / 1200); ph += f / sr; ph -= int(ph); x = ph * 2048; j = int(x); u = x - j; k = (j + 1) & 2047; w = mv[i]; v = (T0[s, j] * (1 - u) + T0[s, k] * u) * (1 - w) + (T1[s, j] * (1 - u) + T1[s, k] * u) * w
            v *= env[i] * (1 + am[s] * np.sin(6.2831853 * .47 * t + ap[s]) + .10 * np.sin(6.2831853 * vr[s] * t + vp[s] + .6)); acc[s, i, 0] = v * pl[s]; acc[s, i, 1] = v * pr[s]
    for s in range(nv):
        for i in range(n): out[i, 0] += acc[s, i, 0]; out[i, 1] += acc[s, i, 1]
def sing(mix, bus, t, dur, note, v=('u', 'a'), d=(.4, .6, .4), g=1., att=.5, rel=.9, nv=9, pn=0., width=.8, vib=22, range_db=20.):
    rng = mix.rng; f0 = 440 * 2 ** ((N(note) - 69) / 12); n = int((dur + rel) * SR); x = np.arange(n) / SR; u = np.clip(x / dur, 0, 1); dy = np.where(u < .5, d[0] + (d[1] - d[0]) * smooth(0, .5, u), d[1] + (d[2] - d[1]) * smooth(.5, 1, u)); env = (smooth(0, att, x) * (1 - smooth(dur, dur + rel, x)) * 10 ** ((dy - 1) * range_db / 20)).astype(np.float32)
    sh = rng.normal(0, 7, nv); fs = f0 * 2 ** (sh / 1200); T0 = np.stack([table(f0, v[0], v[0], 0, rng) for _ in range(nv)]); T1 = []
    for s in range(nv): T1.append(table(f0, v[1], v[1], 0, rng))
    T1 = np.stack(T1); p = np.clip(pn + rng.uniform(-width, width, nv), -1, 1); a = (p + 1) * np.pi / 4; out = np.zeros((n, 2), np.float32); mv = smooth(.10, .55, dy).astype(np.float32)
    _sing(out, T0, T1, fs.astype(np.float64), rng.uniform(4.7, 6.1, nv), rng.uniform(.6, 1.3, nv) * vib, rng.uniform(0, 6.28, nv), rng.uniform(2, 7, nv), rng.uniform(0, 6.28, nv), rng.uniform(.05, .16, nv), rng.uniform(0, 6.28, nv), np.cos(a).astype(np.float32), np.sin(a).astype(np.float32), mv, env, rng.uniform(0, .07, nv), float(SR)); mix.add(bus, t, out, g * .16 / np.sqrt(nv)); mix.count += 1
# ---- 響き ----
def make_ir(rt=(3.4, 3.0, 2.6, 2.0, 1.3, .8), pre=.022, dur=4.5, seed=3, early=.5, wid=1.):
    rng = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR; ir = np.zeros((n, 2)); ed = [20, 180, 500, 1400, 3500, 8000, 20000]; f = np.fft.rfftfreq(n, 1 / SR)
    for c in range(2):
        z = np.fft.rfft(rng.normal(0, 1, n))
        for k, r in enumerate(rt): w = np.exp(-.5 * (np.log2((f + 1) / np.sqrt(ed[k] * ed[k + 1])) / (np.log2(ed[k + 1] / ed[k]) * .5)) ** 2); ir[:, c] += np.fft.irfft(z * w, n) * 10 ** (-3 * t / r)
    ir *= smooth(0, .045, t)[:, None]; mono = ir.mean(1, keepdims=True); ir = mono + (ir - mono) * wid; ir /= np.sqrt((ir ** 2).sum(0)).mean()
    for k in range(14): i = int((.006 + .075 * rng.random() ** 1.2) * SR); c = rng.integers(0, 2); ir[i, c] += early * rng.uniform(.05, .22) * rng.choice([-1, 1]); ir[i + 9, 1 - c] += early * rng.uniform(.02, .10)
    p = int(pre * SR); return np.concatenate([np.zeros((p, 2)), ir]).astype(np.float32)
def conv(x, ir): return np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1).astype(np.float32)
def eq(x, kind, f, order=2): return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x, axis=0).astype(np.float32)
def shelf(x, f, db, hi=True): y = sosfilt(butter(1, f, 'highpass' if hi else 'lowpass', fs=SR, output='sos'), x, axis=0); return (x + y * (10 ** (db / 20) - 1)).astype(np.float32)
@njit(fastmath=True)
def _comp(x, th, ratio, at, re, knee):
    n = x.shape[0]; g = 0.0; e = 0.0; mn = 0.0
    for i in range(n):
        p = .5 * (x[i, 0] ** 2 + x[i, 1] ** 2); e += (p - e) * .0004; L = 10 * np.log10(e + 1e-12); o = L - th; r = 0.0
        if o > knee: r = o * (1 - 1 / ratio)
        elif o > -knee: r = (o + knee) ** 2 / (4 * knee) * (1 - 1 / ratio)
        g += (r - g) * (at if r > g else re); mn = max(mn, g); a = 10 ** (-g / 20); x[i, 0] *= a; x[i, 1] *= a
    return mn
@njit(fastmath=True)
def _limit(x, ce, la, re):
    n = x.shape[0]; q = np.ones(n, np.float32)
    for i in range(n): p = max(abs(x[i, 0]), abs(x[i, 1])); q[i] = ce / p if p > ce else 1.0
    m = np.ones(n, np.float32); 
    for i in range(n - 1, -1, -1): m[i] = q[i] if i == n - 1 else min(q[i], 1 - (1 - m[i + 1]) * (1 - 1 / la)) if q[i] >= m[i + 1] else q[i]
    g = 1.0
    for i in range(n): t = m[i]; g = t if t < g else g + (t - g) * re; x[i, 0] *= g; x[i, 1] *= g
def lufs(x):
    y = sosfilt(np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585], [1, -2, 1, 1, -1.99004745483398, .99007225036621]]), x, axis=0); h = int(.1 * SR); p = (y ** 2).sum(1); c = np.concatenate([[0], np.cumsum(p)]); b = [(c[i + 4 * h] - c[i]) / (4 * h) for i in range(0, len(x) - 4 * h, h)]; b = np.array(b); L = -.691 + 10 * np.log10(b + 1e-12); k = L > -70; r = -.691 + 10 * np.log10(b[k].mean()) - 10; return -.691 + 10 * np.log10(b[L > r].mean()), L
