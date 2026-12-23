"""環境音と効果音。すべて計算で作る: 風・波・虫・光の粒・巨大なものの気配・大勢のざわめき → sfx.npz (amb, fx)"""
import sys, time, os, numpy as np
from numba import njit, prange
from engine import SR, BEAT, BD, make_ir, conv, eq, smooth
def hz(m): return 440 * 2 ** ((np.asarray(m, float) - 69) / 12)
t00 = time.time(); SEC = 47.5 * 4 * BEAT + 2.0; N = int(SEC * SR); tt = np.arange(N, dtype=np.float32) / SR
def T(bar, beat=0.): return ((bar - 1) * 4 + beat) * BEAT
def F(f): return f / 24.0
amb = np.zeros((N, 2), np.float32); fx = np.zeros((N, 2), np.float32); LOG = []
def db(x): return 10 ** (x / 20)
def put(bus, t, y, level, name=''): # level: いちばん大きい0.4秒のRMSを dBFS で指定
    y = np.asarray(y, np.float32); w = int(.4 * SR); m = (y ** 2).mean(1); c = np.concatenate([[0], np.cumsum(m, dtype=np.float64)]); r = np.sqrt(max(1e-14, ((c[w:] - c[:-w]) / w).max() if len(m) > w else m.mean())); g = db(level) / r
    a = int(t * SR); i0 = max(0, -a); n = min(len(y) - i0, N - max(0, a)); bus[max(0, a):max(0, a) + n] += y[i0:i0 + n] * g; LOG.append((round(t, 2), name, level, round(float(np.abs(y).max() * g), 3)))
def env(n, pts): return np.interp(np.arange(n) / SR, [p[0] for p in pts], [p[1] for p in pts]).astype(np.float32)
def noise(n, seed, tilt=-3.): # tilt: 1オクターブあたりの傾き(dB)
    r = np.random.default_rng(seed); m = int(2 ** np.ceil(np.log2(n))); f = np.fft.rfftfreq(m, 1 / SR); f[0] = f[1]; o = []
    for c in range(2): z = r.normal(size=len(f)) + 1j * r.normal(size=len(f)); z *= (f / 1000) ** (tilt / 6.02); z[f < 18] = 0; x = np.fft.irfft(z, m)[:n]; o.append(x / x.std())
    return np.stack(o, 1).astype(np.float32)
def slow(n, seed, rate, lo=0., hi=1.): # なめらかな乱数
    r = np.random.default_rng(seed); k = int(n / SR * rate) + 6; v = r.random(k); x = np.arange(n) / SR * rate + 1; i = x.astype(int); u = x - i; u = u * u * (3 - 2 * u); return (lo + (hi - lo) * (v[i] * (1 - u) + v[i + 1] * u)).astype(np.float32)
@njit(fastmath=True, parallel=True)
def svf(x, fc, q, mode):
    y = np.zeros_like(x)
    for c in prange(x.shape[1]):
        a = 0.0; b = 0.0
        for i in range(x.shape[0]):
            g = np.tan(3.14159265 * min(fc[i], 20000.) / 48000.); k = 1.0 / q; h = 1.0 / (1.0 + g * (g + k)); v3 = x[i, c] - b; v1 = h * a + g * h * v3; v2 = b + g * h * a + g * g * h * v3; a = 2 * v1 - a; b = 2 * v2 - b
            y[i, c] = v1 * k if mode == 0 else (v2 if mode == 1 else x[i, c] - k * v1 - v2)
    return y
@njit(fastmath=True)
def _grains(out, t0, f, a, d, pn, at):
    for k in range(len(t0)):
        i0 = int(t0[k] * 48000.); n = int(d[k] * 6.5 * 48000.); w = 6.2831853 * f[k] / 48000.; s = 0.0; c = 1.0; cw = np.cos(w); sw = np.sin(w); e = a[k]; de = np.exp(-1.0 / (d[k] * 48000.)); na = max(1.0, at[k] * 48000.); p = (pn[k] + 1) * .7853981; L = np.cos(p) * 1.414; R = np.sin(p) * 1.414
        for i in range(n):
            j = i0 + i
            if j < 0 or j >= out.shape[0]: break
            s, c = s * cw + c * sw, c * cw - s * sw; v = s * e * min(1.0, i / na); out[j, 0] += v * L; out[j, 1] += v * R; e *= de
def grains(dur, n, tdist, pitches, lo, hi, dec, seed, amp=2.5, pan=lambda u, r: r.uniform(-.9, .9, len(u)), at=.004, tail=2.5, rise=0.):
    """光の粒: ちいさな鈴の音の雲。tdist: 0..1→時刻の割合, rise: 時間とともに音域が昇る(オクターブ)"""
    r = np.random.default_rng(seed); u = np.sort(tdist(r.random(n), r)); P = np.array([p for o in range(0, 11) for p in (12 * o + np.array(pitches))], float); k = r.uniform(np.log2(lo), np.log2(hi), n) + rise * (u - .5); m = 69 + 12 * (k - np.log2(440)); i = np.abs(P[None] - m[:, None]).argmin(1); f = hz(P[i]) * 2 ** (r.normal(0, 4, n) / 1200)
    a = r.random(n) ** amp * (1500 / f) ** .35; out = np.zeros((int((dur + tail) * SR), 2), np.float32); _grains(out, u * dur, f, a, dec * r.uniform(.5, 1.5, n) * (2500 / f) ** .5, pan(u, r), np.full(n, at)); return out
D = [2, 4, 6, 9, 11]; Dm = [2, 5, 9, 0, 4] # ニ長調・ニ短調の五音
hall = make_ir((2.8, 2.6, 2.3, 1.9, 1.4, .9), .015, 3.5, 21, .3); far = make_ir((5.0, 5.0, 4.6, 3.6, 2.2, 1.0), .03, 6.0, 22, .0)
# ======== 風 ========
def wind(t0, t1, gust, seed, base=190., bright=1., fade=(1.5, 1.5)):
    n = int((t1 - t0) * SR); x = noise(n, seed, -3.); g = slow(n, seed + 1, .33) * .6 + slow(n, seed + 2, 1.1) * .4; ge = env(n, [(a - t0, b) for a, b in gust]); g = g * .7 + .3
    a = svf(x, base * (1 + .9 * g * ge), .9, 0) * (g * ge)[:, None]; b = svf(x[:, ::-1].copy(), base * 2.7 * (1 + .7 * slow(n, seed + 3, .5) * ge), 2.2, 0) * (.38 * g ** 2 * ge)[:, None]; c = svf(x, np.full(n, 3800., np.float32), .7, 0) * (.11 * bright * g ** 2 * ge * slow(n, seed + 4, 2.3, .4, 1.))[:, None]
    y = a + b + c; u = np.arange(n) / SR; return y * (smooth(0, fade[0], u) * (1 - smooth(t1 - t0 - fade[1], t1 - t0, u)))[:, None]
# ======== 波: 岸に寄せる小さな水音 ========
def water(t0, t1, seed, rate=.9, close=1.):
    r = np.random.default_rng(seed); n = int((t1 - t0) * SR); out = np.zeros((n, 2), np.float32); nz = noise(int(2.6 * SR), seed + 9, -2.); t = -.6
    while t < t1 - t0:
        d = r.uniform(.9, 2.0); m = int(d * SR); u = np.arange(m) / SR; f0 = r.uniform(420, 900); s0 = r.integers(0, len(nz) - m); x = nz[s0:s0 + m]; fc = (f0 * (1 + .9 * np.exp(-((u - .28 * d) / (.16 * d)) ** 2))).astype(np.float32); e = (smooth(0, .30 * d, u) * np.exp(-np.maximum(0, u - .30 * d) / (.20 * d)) * r.uniform(.35, 1.)).astype(np.float32); y = svf(x, fc, 1.1, 0) * e[:, None]; p = (np.clip(r.normal(0, .5), -.9, .9) + 1) * np.pi / 4; y = y * np.array([np.cos(p), np.sin(p)], np.float32) * 1.4
        i = int(t * SR); a = max(0, -i); k = min(m - a, n - max(0, i)); 
        if k > 0: out[max(0, i):max(0, i) + k] += y[a:a + k]
        nb = r.poisson(5 * close); tb = t + .28 * d + r.exponential(.22, nb); _grains(out, tb, r.uniform(420, 1300, nb), r.uniform(.05, .32, nb) * close, r.uniform(.006, .022, nb), np.clip(r.normal(0, .5, nb), -.9, .9), np.full(nb, .002)); t += r.exponential(1 / rate) * .7 + .3 / rate
    u = np.arange(n) / SR; return out * (smooth(0, 1.2, u) * (1 - smooth(t1 - t0 - 1.2, t1 - t0, u)))[:, None]
# ======== しずく(水鏡の足音) ========
def drop(seed, f=700., g=1.):
    r = np.random.default_rng(seed); n = int(.5 * SR); u = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + .9 * (1 - np.exp(-u / .030)))) / SR; y = np.sin(ph) * np.exp(-u / .030) * smooth(0, .003, u) + .30 * np.sin(ph * 1.52 + 1) * np.exp(-u / .018); z = noise(n, seed + 1, -1.)[:, 0] * np.exp(-u / .012) * .05; y = (y + z) * g; return np.stack([y, y], 1).astype(np.float32)
# ======== 虫 ========
@njit(fastmath=True)
def _chirp(out, i0, n, f0, f1, am, ga, L, R, seed):
    np.random.seed(seed); ph = 0.0; d = 0.0
    for i in range(n):
        j = i0 + i
        if j < 0 or j >= out.shape[0]: continue
        u = i / n; d += (np.random.random() - .5) * .9 - d * .02; ph += 6.2831853 * (f0 + (f1 - f0) * u + d * 14.0) / 48000.; v = np.sin(ph) * am[i] * ga; out[j, 0] += v * L; out[j, 1] += v * R
def suzumushi(dur, seed, k=4): # 鈴虫: りーん、りーん
    r = np.random.default_rng(seed); out = np.zeros((int((dur + 1) * SR), 2), np.float32)
    for q in range(k):
        f = r.uniform(3950, 4450); p = (r.uniform(-.85, .85) + 1) * np.pi / 4; t = r.uniform(0, .7); per = r.uniform(.60, .74); ga = r.uniform(.4, 1.); ct = 0
        while t < dur:
            m = int(per * .90 * SR); u = np.arange(m) / SR; w = u / u[-1]; tr = .5 + .5 * np.sin(2 * np.pi * r.uniform(30, 34) * u); am = (np.sin(np.pi * w ** 1.6) ** .8 * tr ** 1.5 * (.45 + .55 * smooth(0, 3, ct))).astype(np.float32); _chirp(out, int(t * SR), m, f, f * 1.004, am, ga, np.cos(p), np.sin(p), int(r.integers(1, 9999))); t += per; ct += 1
            if ct > r.integers(5, 9): t += r.uniform(.35, .8); ct = 0
    return out
def higurashi(dur, seed, start=0., f=4300.): # ひぐらし: かなかなかな…
    r = np.random.default_rng(seed); out = np.zeros((int((dur + 1) * SR), 2), np.float32); p = (r.uniform(-.8, .8) + 1) * np.pi / 4; t = start
    while t < start + dur:
        w = (t - start) / dur; rate = 9.4 - 3.6 * w; m = int(.92 / rate * SR); u = np.arange(m) / SR; a = (smooth(0, .010, u) * np.exp(-u / (.045 + .02 * w)) + .55 * smooth(.040, .052, u) * np.exp(-np.maximum(0, u - .048) / .030)).astype(np.float32); ga = smooth(0, .16, w) * (1 - w) ** .9; _chirp(out, int(t * SR), m, f * (1.02 - .05 * w), f * (.985 - .05 * w), a, ga, np.cos(p), np.sin(p), int(r.integers(1, 9999))); t += 1 / rate
    return out
# ======== うなり: 巨大なものが空気を押す ========
def whoosh(dur, f, e, seed, q=1.0, tilt=-3., pan=(0, 0), wid=.6):
    n = int(dur * SR); x = noise(n, seed, tilt); y = svf(x, np.exp(np.interp(np.arange(n) / SR, [p[0] for p in f], [np.log(p[1]) for p in f])).astype(np.float32), q, 0) * env(n, e)[:, None]; m = y.mean(1, keepdims=True); y = m + (y - m) * wid * 1.4; p = (np.interp(np.arange(n) / n, [0, 1], pan) + 1) * np.pi / 4; return y * np.stack([np.cos(p), np.sin(p)], 1).astype(np.float32) * 1.414
def rumble(dur, e, seed, lo=30., hi=95.): n = int(dur * SR); x = noise(n, seed, -4.); y = eq(eq(x, 'lowpass', hi, 3), 'highpass', lo); return y * (env(n, e) * slow(n, seed + 1, 3.0, .55, 1.))[:, None]
def bloom(dur, notes, seed, att=.10, dec=2.6): # やわらかな和音の光
    r = np.random.default_rng(seed); n = int(dur * SR); u = np.arange(n) / SR; o = np.zeros((n, 2), np.float32)
    for m in notes:
        for k in range(3): f = hz(m) * 2 ** (r.normal(0, 5) / 1200); p = (r.uniform(-.8, .8) + 1) * np.pi / 4; v = np.sin(2 * np.pi * f * u + r.uniform(0, 6.28) + .5 * np.sin(2 * np.pi * r.uniform(.1, .3) * u)) * (440 / f) ** .55 * (1 + .3 * np.sin(2 * np.pi * r.uniform(.3, 1.2) * u + k)); o += (v[:, None] * [np.cos(p), np.sin(p)]).astype(np.float32)
    return o * (smooth(0, att, u) * np.exp(-u / dec) * (1 - smooth(dur - .6, dur, u)))[:, None].astype(np.float32)
# ======== 大勢のざわめき(ことばにならない声の重なり) ========
VOW = np.array([[760, 1250, 2600], [330, 2250, 3000], [370, 1350, 2400], [500, 1900, 2550], [470, 860, 2500]], float)
@njit(fastmath=True, parallel=True)
def _babble(n, nv, f0, sy, T0, T1, V, am, L, R):
    acc = np.zeros((nv, n, 2), np.float32)
    for v in prange(nv):
        ph = 0.0; F = np.array([500., 1500., 2500.]); a = np.zeros(3); b = np.zeros(3); e = 0.0; k = 0; lp = 0.0
        for i in range(n):
            t = i / 48000.
            while k < sy and t > T1[v, k]: k += 1
            on = k < sy and t >= T0[v, k]; tg = am[v, k] if on else 0.0; e += (tg - e) * (.0016 if tg > e else .0009)
            if on:
                for j in range(3): F[j] += (V[v, k, j] - F[j]) * .0009
            f = f0[v] * (1 + .10 * np.sin(1.7 * t + v) + .07 * np.sin(4.3 * t + v * 2) - (.12 * (t - T0[v, k]) if on else 0)); ph += f / 48000.; ph -= int(ph); s = ph * 2 - 1; lp += (s - lp) * .18; o = 0.0
            for j in range(3):
                g = 3.14159 * F[j] / 48000.; q = 6.0 + 3 * j; h = 1.0 / (1.0 + g * (g + 1 / q)); v3 = lp - b[j]; v1 = h * a[j] + g * h * v3; v2 = b[j] + g * h * a[j] + g * g * h * v3; a[j] = 2 * v1 - a[j]; b[j] = 2 * v2 - b[j]; o += v1 * (1.0 if j == 0 else (.55 if j == 1 else .22))
            acc[v, i, 0] = o * e * L[v]; acc[v, i, 1] = o * e * R[v]
    out = np.zeros((n, 2), np.float32)
    for v in range(nv):
        for i in range(n): out[i, 0] += acc[v, i, 0]; out[i, 1] += acc[v, i, 1]
    return out
def babble(dur, nv, seed):
    r = np.random.default_rng(seed); sy = int(dur * 6); T0 = np.full((nv, sy), 1e9); T1 = np.full((nv, sy), 1e9); V = np.zeros((nv, sy, 3)); am = np.zeros((nv, sy + 1))
    for v in range(nv):
        t = r.uniform(-1, 1.5); c = 0; sc = r.uniform(.92, 1.18)
        for k in range(sy):
            d = r.uniform(.11, .24); T0[v, k] = t; T1[v, k] = t + d; V[v, k] = VOW[r.integers(0, 5)] * sc * r.uniform(.96, 1.04, 3); am[v, k] = r.uniform(.35, 1.); t += d + r.uniform(.0, .05); c += 1
            if c > r.integers(5, 14): t += r.uniform(.5, 1.8); c = 0
    f0 = np.where(r.random(nv) < .45, r.uniform(95, 145, nv), np.where(r.random(nv) < .75, r.uniform(175, 250, nv), r.uniform(260, 330, nv))); p = (r.uniform(-.95, .95, nv) + 1) * np.pi / 4; g = r.uniform(.3, 1., nv); return _babble(int(dur * SR), nv, f0, sy, T0, T1, V, am, (np.cos(p) * g).astype(np.float32), (np.sin(p) * g).astype(np.float32))
# ================= 配置 =================
# S01 虚空 / S02 光の稜線
put(amb, 0, wind(0, 17.4, [(0, .1), (3, .5), (9, .6), (12, .9), (17, .7)], 101, 150, .3, (4., 1.6)), -44, '虚空の気配')
put(fx, 1.0, grains(9., 60, lambda u, r: u ** .8, D, 2400, 7500, .30, 102, 2.2), -49, '塵')
put(fx, F(226), grains(7.4, 1500, lambda u, r: u ** .75, Dm, 2600, 9500, .10, 103, 3.2, pan=lambda u, r: np.clip(-.7 + 1.4 * u + r.normal(0, .35, len(u)), -.95, .95)), -39, '光の流れ')
put(fx, F(230), whoosh(7.6, [(0, 500), (3, 1500), (5, 1100), (7.6, 2600)], [(0, 0), (2.2, .7), (4.2, .6), (6.6, 1.), (7.3, .1), (7.6, 0)], 104, .8, -2., (-.5, .5)), -43, '稜線をすべる風')
# S03 目がひらく
put(fx, F(390), whoosh(4.2, [(0, 110), (.42, 300), (1.0, 900), (2.2, 420), (4.2, 180)], [(0, 0), (.38, .5), (.62, 1.), (1.4, .55), (4.2, 0)], 111, .8, -3., (0, 0), .9), -31, 'まぶた')
put(fx, F(400), rumble(5.5, [(0, 0), (.08, 1), (1.6, .5), (5.5, 0)], 112, 26, 80), -27, '目の重さ')
put(fx, F(405), grains(3.0, 520, lambda u, r: u ** 1.7, Dm, 1800, 8500, .35, 113, 2.6), -38, '虹彩')
put(fx, F(500), bloom(3.5, [81, 88, 93], 114, .12, 1.2), -40, '瞳の灯')
# S04 島: 風と水
def night(t0, t1, s, lv=(-43, -45), rate=.9, gust=None, br=1.): put(amb, t0, wind(t0, t1, gust or [(t0, .8), (t1, .8)], s, 210, br), lv[0], '風'); put(amb, t0, water(t0, t1, s + 5, rate), lv[1], '波')
night(F(552), F(760), 120, (-41, -42))
put(amb, F(740), water(F(740), F(1440), 128, 1.1), -44, '波')
# S05 千の手がひらく
put(fx, F(730), rumble(F(880 - 730) + 6.5, [(0, 0), (2.5, .30), (5.0, .75), (6.2, 1.), (6.35, 1.), (9., .45), (12.6, 0)], 131, 28, 100), -23, '地鳴り')
r = np.random.default_rng(5)
for k in range(30): t = F(752) + 5.0 * (k / 29) ** .72; d = r.uniform(1.3, 2.3); c = r.uniform(170, 420) ; put(fx, t, whoosh(d, [(0, c * .6), (d * .45, c * 1.9), (d, c * .7)], [(0, 0), (d * .45, 1), (d, 0)], 140 + k, 1.3, -3., ((s := (-1) ** k) * .15, s * r.uniform(.5, .95)), .4), -37 + 7 * (k / 29), '腕')
put(fx, F(862), whoosh(.90, [(0, 300), (.75, 5200), (.9, 6000)], [(0, 0), (.72, 1), (.76, 0), (.9, 0)], 171, .7, -1.), -30, '吸いこみ')
put(fx, F(880), whoosh(5.5, [(0, 1600), (.5, 700), (2.5, 260), (5.5, 160)], [(0, 0), (.02, 1), (.5, .6), (2.2, .25), (5.5, 0)], 172, .6, -2.5, (0, 0), 1.), -24, '風圧')
put(fx, F(881), grains(6.0, 2600, lambda u, r: u ** 2.4, D, 1900, 9800, .42, 173, 3.0, pan=lambda u, r: np.clip(r.normal(0, .15 + .7 * u, len(u)), -.95, .95)), -31, 'ひらいた光')
# S06 降りてくる手 → 息をのむ
put(fx, F(1040), rumble(F(1276 - 1040), [(0, 0), (2, .5), (4.5, .85), (7.4, 1.), (9.1, .30), (9.8, 0)], 181, 27, 85), -27, '降下')
put(amb, F(1030), wind(F(1030), F(1286), [(F(1030), .4), (F(1110), .9), (F(1160), 1.6), (F(1205), 1.4), (F(1256), .35), (F(1286), .1)], 182, 230, 1.2, (1.5, .8)), -33, '手が押す風')
put(fx, F(1250), grains(1.25, 330, lambda u, r: u ** .38, D, 2200, 8200, .16, 183, 2.6, tail=.8), -40, '指先へ集まる光')
# S07 ふれる
put(fx, F(1280), bloom(6.5, [50, 57, 62, 66, 69, 76, 78, 81, 86, 90], 191, .045, 2.6), -30, 'ふれた光')
put(fx, F(1280), grains(6.0, 1700, lambda u, r: u ** 1.9, D, 1500, 9000, .50, 192, 2.8, pan=lambda u, r: np.clip(r.normal(0, .08 + .8 * u, len(u)), -.95, .95), rise=.6), -33, '金色の波')
put(fx, F(1282), whoosh(6.4, [(0, 300), (1.4, 1200), (4, 800), (6.4, 300)], [(0, 0), (.9, 1), (3.2, .7), (6.4, 0)], 193, .7, -3., (0, 0), 1.), -36, '波のひろがり')
# S08 ひとの一生: 季節の音
B = lambda b: (T(b) - .5, T(b + 1) + .5)
put(amb, T(19) - .8, wind(T(19) - .8, T(28) + 1, [(T(19), .7), (T(21), .8), (T(22), .5), (T(23), .9), (T(25), 1.1), (T(26), .5), (T(27), .6), (T(28), .6)], 201, 230, 1.1), -42, '風')
put(amb, T(19) - .8, water(T(19) - .8, T(28) + 1, 205, .8), -46, '波')
for b, t0, fr, lv in ((20, .1, 4350, -45), (24, -.1, 4400, -45), (24, 1.0, 4050, -51)): put(amb, T(b) + t0, conv(higurashi(3.4, 210 + b + int(fr), 0., fr), hall) * .8 + higurashi(3.4, 210 + b + int(fr), 0., fr) * .35, lv, 'ひぐらし')
for b in (21, 25): y = suzumushi(3.3, 220 + b, 4); u = np.arange(len(y)) / SR; y = y * (smooth(0, .7, u) * (1 - smooth(2.8, 3.6, u)))[:, None].astype(np.float32); put(amb, T(b) - .1, y * .5 + conv(y, hall) * .7, -47, '鈴虫')
for b in (22, 26): put(amb, T(b) - .4, whoosh(4.4, [(0, 380), (2, 560), (3, 470), (4.4, 340)], [(0, 0), (1.2, .8), (2.4, 1.), (4.4, 0)], 230 + b, 5., -3., (-.5, .4)), -47, '冬の風')
for b in range(20, 28): put(fx, T(b) - .75, whoosh(1.7, [(0, 260), (.75, 1100), (1.7, 350)], [(0, 0), (.75, 1), (1.7, 0)], 240 + b, .8, -3., (-.6, .6) if b % 2 else (.6, -.6)), -42, '季節がめくれる')
put(fx, T(26, 1.0), grains(4.4, 420, lambda u, r: u ** .9, [2, 7, 10, 4], 1300, 5200, .40, 251, 2.2, pan=lambda u, r: np.clip(.25 - .25 * u + r.normal(0, .2, len(u)), -.9, .9), rise=1.6), -40, '灯がのぼる')
# S09 灯がはなれる
night(T(28) - .5, T(32) + .6, 260, (-43, -43), .8)
put(fx, F(2205), rumble(F(2500 - 2205), [(0, 0), (2.4, .7), (4.8, .9), (6.5, .45), (9., .9), (12., 0)], 271, 27, 80), -30, '海の向こうの手')
put(fx, F(2212), whoosh(7.5, [(0, 240), (3, 620), (5, 420), (7.5, 260)], [(0, 0), (2.4, 1), (5, .6), (7.5, 0)], 272, .7, -2.5, (.6, .3)), -38, '水がわかれる')
put(fx, F(2240), grains(5.2, 480, lambda u, r: u, D, 1500, 6000, .45, 273, 2.2, pan=lambda u, r: np.clip(-.35 + .8 * u + r.normal(0, .15, len(u)), -.9, .9), rise=1.2), -41, '灯がのぼる')
put(fx, F(2350), grains(5.2, 1300, lambda u, r: u ** .8, D, 1700, 8000, .32, 274, 2.8, pan=lambda u, r: np.clip(-.35 + .5 * u + r.normal(0, .3, len(u)), -.9, .9), rise=1.4), -37, 'からだが光になる')
# S10 指紋へ
dv = F(2640 - 2480); put(fx, F(2470), whoosh(dv + 1.0, [(0, 120), (2, 260), (4, 700), (dv + .30, 3400), (dv + 1., 500)], [(0, 0), (1.5, .35), (4, .7), (dv + .30, 1.), (dv + .46, .12), (dv + 1.0, 0)], 281, .8, -2.5, (0, 0), 1.2), -26, '落ちていく')
put(fx, F(2470), rumble(dv + 1.2, [(0, 0), (3, .6), (dv + .3, 1.), (dv + .5, .2), (dv + 1.2, 0)], 282, 30, 110), -25, '落下のうなり')
for q in range(8): put(fx, F(2480 + 20 * q) - .20, whoosh(.95, [(0, 500 + 160 * q), (.22, 1700 + 420 * q), (.95, 420 + 90 * q)], [(0, 0), (.22, 1), (.95, 0)], 290 + q, .9, -2., ((-1) ** q * .8, -(-1) ** q * .8)), -35 + .7 * q, '稜線をくぐる')
put(fx, F(2480), grains(dv, 3400, lambda u, r: u ** .55, [1, 4, 7, 10], 1500, 9500, .12, 299, 2.8, pan=lambda u, r: r.choice([-1, 1], len(u)) * (.1 + .85 * r.random(len(u))), rise=1.6, tail=1.2), -33, '流れすぎる灯')
# S11 再会: 大勢の気配。ふれる前に、しずまる
bb = babble(11.0, 96, 301); u = np.arange(len(bb)) / SR; bb = bb * (smooth(.0, 1.8, u) * (1 - .55 * smooth(3.2, 5.0, u)) * (1 - smooth(8.2, 9.9, u)))[:, None].astype(np.float32); bb = eq(eq(bb, 'lowpass', 2100), 'highpass', 170); put(amb, F(2632), conv(bb, far) * .9 + bb * .12, -39, 'ざわめき')
put(amb, F(2636), wind(F(2636), F(2890), [(F(2636), .5), (F(2700), .6), (F(2850), .4), (F(2890), .1)], 303, 170, .4, (1., .8)), -45, 'てのひらの上の風')
for f, h, g, p in ((2646, 520, 1., -.05), (2674, 760, .75, .08), (2686, 700, .8, .06), (2698, 640, .9, .02)): d = drop(310 + f, h, g); d = np.concatenate([d, np.zeros((int(3.5 * SR), 2), np.float32)]); a = (p + 1) * np.pi / 4; put(fx, F(f), (d * .35 + conv(d, far) * .8) * np.array([np.cos(a), np.sin(a)], np.float32) * 1.4, -42 if f > 2650 else -36, '水鏡の足音')
# S12 ふれる → 金色がひろがる
put(fx, F(2856), grains(1.0, 420, lambda u, r: u ** .40, D, 2200, 8200, .16, 321, 2.6, tail=.8), -37, 'ゆびさき')
put(fx, F(2880), bloom(7., [50, 57, 62, 66, 69, 74, 78, 81, 86, 90], 322, .04, 2.8), -26, 'ふれた光')
put(fx, F(2880), rumble(17., [(0, 0), (.1, .9), (3, .45), (8, .6), (13.2, 1.), (15.2, .9), (17., 0)], 323, 28, 90), -25, '引きのうなり')
put(fx, F(2884), grains(15.6, 9000, lambda u, r: u ** .72, D, 1500, 9800, .30, 324, 3.0, pan=lambda u, r: np.clip(r.normal(0, .12 + .75 * u, len(u)), -.95, .95), rise=.8, tail=4.), -28, '灯が金色に変わっていく')
put(fx, F(2900), whoosh(16.5, [(0, 200), (4, 500), (9, 1100), (13.5, 2200), (16.5, 500)], [(0, 0), (3, .4), (8, .7), (13.6, 1.), (14.6, .7), (16.5, 0)], 325, .7, -2.5, (0, 0), 1.3), -29, '引いていく風')
put(fx, F(3212), whoosh(4.5, [(0, 700), (1.2, 3000), (4.5, 700)], [(0, 0), (1.15, 1), (4.5, 0)], 326, .6, -2., (0, 0), 1.3), -29, '全身が灯る')
# S13 つぎのこども / S14 題
night(F(3280), F(3790), 330, (-42, -43), .85, [(F(3280), .8), (F(3440), .8), (F(3530), 1.1), (F(3620), .8), (F(3790), .5)])
for f, m, p in ((3400, [93, 105], -.25), (3420, [98, 110], -.2)): put(fx, F(f), bloom(3.5, m, 340 + f, .008, .9), -43, '星がこたえる')
put(fx, F(3440), grains(2.7, 900, lambda u, r: u ** .8, [4, 7, 11, 2], 2200, 9000, .10, 351, 2.8, tail=1.5, pan=lambda u, r: np.clip(r.normal(-.2 + .5 * u, .25, len(u)), -.9, .9)), -43, '字が集まる')
put(fx, F(3524), grains(4.6, 2200, lambda u, r: u ** 1.15, [2, 7, 10, 4], 2000, 9800, .14, 352, 3.0, tail=2.5, pan=lambda u, r: np.clip(.15 + .75 * u + r.normal(0, .12, len(u)), -.9, .95), rise=1.0), -40, '外がほどける')
put(fx, F(3520), whoosh(5.2, [(0, 500), (1.8, 1700), (5.2, 700)], [(0, 0), (1.6, 1), (5.2, 0)], 353, .7, -2., (.1, .9), .5), -43, '風にさらわれる')
put(fx, F(3603), bloom(7., [62, 69, 74, 78, 81], 354, .25, 2.6), -38, '人の灯')
np.savez(BD + 'sfx.npz', amb=amb, fx=fx)
if '-v' in sys.argv:
    for l in sorted(LOG): print(*l)
print('peak', round(float(np.abs(amb).max()), 3), round(float(np.abs(fx).max()), 3), 'nan', int(np.isnan(fx).sum() + np.isnan(amb).sum()), 'time %.1fs' % (time.time() - t00))
