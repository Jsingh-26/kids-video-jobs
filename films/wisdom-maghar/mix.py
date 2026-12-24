"""The Last Journey to Maghar (Wisdom Tales): the approved sound mix, made on the runner.
Voice (audio/wisdom-maghar.wav) placed on the film timeline, music bed: Kevin MacLeod "Dhaka"
under the Kashi part, crossfading into "Meditation Impromptu 02" (both CC BY 4.0, in music/).
Level curve and 4.5 dB duck as approved; -16 LUFS. Usage: python3 mix.py narr48.wav dhaka48.wav mi02_48.wav out.wav"""
import sys
import numpy as np, soundfile as sf, pyloudnorm as pl

SR = 48000
DUR = 199.691
SEGS = [(0.0, 6.53, 3.600001), (6.53, 51.17, 13.130001), (51.17, 98.87, 58.370001), (98.87, 137.0, 108.870001), (137.0, 139.805, 148.000001), (139.805, 143.05, 151.805001), (143.05, 145.41, 155.850001), (145.41, 162.95, 160.410001), (162.95, 173.35, 179.150001), (173.35, 177.490958, 191.550001)]   # (narration start, end, film time) in seconds
PTS = [(0.0, -60), (1.0, 0), (10.23, 0), (10.83, 3), (12.93, 3), (13.73, 0), (50.073, 0), (50.373, -2), (54.092, -2), (55.177, 0), (81.64, 0), (82.44, 2), (94.088, 2), (96.12, 0), (98.159, 0), (98.959, -4), (109.82, -4), (110.32, 0), (117.78, 0), (118.08, -2), (130.224, -2), (132.84, 0), (133.24, 2), (144.663, 2), (147.3, 0), (148.3, -60), (154.9, -60), (155.6, -3), (159.66, 3), (162.04, 0), (184.603, 0), (185.503, 3), (199.691, 3)]    # music level keys (film time s, dB)
XF = (46.373, 50.373)     # Dhaka -> Meditation Impromptu 02 crossfade (film time s)
BASE, DUCK = -4.0, 4.5
narr, dhaka, mi02, out = sys.argv[1:5]
N = int(round(DUR * SR)); t = np.arange(N) / SR
sec = lambda x: int(round(x * SR))
M = pl.Meter(SR)

v, _ = sf.read(narr)
if v.ndim > 1:
    v = v.mean(axis=1)
voice = np.zeros(N)
for a, e, d in SEGS:
    seg = v[sec(a):sec(e)]; i = sec(d); n = max(0, min(len(seg), N - i))
    voice[i:i + n] += seg[:n]

def st(x):
    return x if x.ndim > 1 else np.c_[x, x]
d, _ = sf.read(dhaka); m, _ = sf.read(mi02); d = st(d); m = st(m)
d = d * 10 ** ((-20 - M.integrated_loudness(d[:60 * SR])) / 20)
m = m * 10 ** ((-20 - M.integrated_loudness(m)) / 20)
NB = N + SR
gd = np.clip((XF[1] - np.arange(NB) / SR) / (XF[1] - XF[0]), 0, 1)
music = np.zeros((NB, 2)); music[:min(NB, len(d))] += d[:NB] * np.sqrt(gd[:min(NB, len(d))])[:, None]
s = sec(XF[0]); n = min(NB - s, len(m))
music[s:s + n] += m[:n] * np.sqrt(1 - gd[s:s + n])[:, None]
bed = music[:N].copy()

px, py = zip(*PTS)
curve = np.interp(t, px, py) + BASE
win = sec(0.05)
env = np.sqrt(np.convolve(voice ** 2, np.ones(win) / win, 'same'))
active = (env > 10 ** (-45 / 20)).astype(float)
g = np.zeros(N); cur = 0.0
aa, rr, step = 1 / (0.4 * SR), 1 / (1.2 * SR), 240
for i in range(0, N, step):
    tgt = active[i:i + step].max()
    cur = min(tgt, cur + aa * step) if tgt > cur else max(tgt, cur - rr * step)
    g[i:i + step] = cur
curve -= DUCK * g
bed *= (10 ** (curve / 20) * np.clip((DUR - t) / 4.0, 0, 1))[:, None]

mix = bed + voice[:, None]
lv = M.integrated_loudness(mix)
mix *= 10 ** ((-16.0 - lv) / 20)
if np.abs(mix).max() > 0.89:
    thr = 0.8; a = np.abs(mix); over = a > thr
    mix[over] = np.sign(mix[over]) * (thr + (0.99 - thr) * np.tanh((a[over] - thr) / (0.99 - thr)))
sf.write(out, mix.astype(np.float32), SR, subtype='FLOAT')
print('mix', round(lv, 2), 'LUFS -> -16, peak', round(float(np.abs(mix).max()), 3))
