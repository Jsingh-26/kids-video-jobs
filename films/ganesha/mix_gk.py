"""usage: mix_gk.py narr.wav music.mp3|wav sfx_dir out.wav
You Are My World: voice on the film timeline (with its silent holds) + "Ishikari Lore" (Kevin MacLeod, CC BY 4.0)
in two runs + real CC0 / public-domain effects -> out.wav (48 kHz stereo float, -16 LUFS)."""
import os, sys, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pl

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import film_gk as F

NARR, MUSIC, SFX, OUTWAV = sys.argv[1:5]
SR = 48000
DUR = F.DUR
N = int(round(DUR * SR))
t = np.arange(N) / SR
M = pl.Meter(SR)


def sec(x):
    return int(round(x * SR))


def V(key):
    return F.v(F.T(key))


def read48(path, ch):
    """decode any audio file to 48 kHz float with ch channels"""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    return x.reshape(-1, ch) if ch > 1 else x


def loud(x):
    try:
        return M.integrated_loudness(x if x.ndim == 2 else np.c_[x, x])
    except Exception:
        return -40.0


# ---------- voice on the film timeline (narration time n -> video time v(n))
v = read48(NARR, 1)
bounds = [0.0] + [g[0] for g in F.GAPS] + [len(v) / SR]
voice = np.zeros(N)
fd = sec(0.015)
for a, e in zip(bounds[:-1], bounds[1:]):
    seg = v[sec(a):sec(e)].copy()
    if a > 0:
        seg[:fd] *= np.linspace(0, 1, fd)
    if e < len(v) / SR:
        seg[-fd:] *= np.linspace(1, 0, fd)
    i = sec(F.v(a + 1e-6))
    n = max(0, min(len(seg), N - i))
    voice[i:i + n] += seg[:n]
VL = loud(voice)

# ---------- music: run 1 for the first traveller; it starts again from the top for the second (the story repeats);
# it gives way to the market in the town, and comes back for the dusk and the end.
m = read48(MUSIC, 2)
ML = loud(m)
R1 = (0.6, V('heard_e') + 1.8)
R2 = (V('true') - 0.6, DUR)
runs = [(R1[0], R1[1], 0, 1.5, 3.0), (R2[0], R2[1], sec(R1[1] - R1[0]) - sec(2.0), 2.5, 0.0)]
bed = np.zeros((N, 2))
for a, e, pos, fi, fo in runs:
    n = sec(e) - sec(a)
    seg = m[pos:pos + n].copy()
    if len(seg) < n:
        seg = np.vstack([seg, np.zeros((n - len(seg), 2))])
    tt = np.arange(n) / SR
    env = np.ones(n)
    if fi > 0:
        env *= np.clip(tt / fi, 0, 1) ** 2
    if fo > 0:
        env *= np.clip((e - a - tt) / fo, 0, 1)
    bed[sec(a):sec(a) + n] += seg * env[:, None]
print('music runs', [(round(a, 1), round(e, 1), round(p / SR, 1)) for a, e, p, _, _ in runs], 'track', round(len(m) / SR, 1))

BASE = (VL - 14.0) - ML            # bed about 14 dB under the voice where nobody speaks
def H(k, nxt, up=3):
    return [(V(k + '_e') + 0.1, 0), (V(k + '_e') + 0.6, up), (V(nxt) - 0.6, up), (V(nxt) - 0.1, 0)]


pts = [(0.0, -60), (1.2, 0)] + H('ways', 'high', 3) + H('satdown', 'notleft', 2) + H('myworld', 'placed', 3) + \
      H('real', 'crown', 2) + H('hill', 'true', 2) + H('fruitis', 'tamil', 3) + [(V('who_e') + 0.1, 0), (V('who_e') + 0.6, 3), (DUR, 3)]
px, py = zip(*pts)
curve = np.interp(t, px, py) + BASE
win = sec(0.05)
envv = np.sqrt(np.convolve(voice ** 2, np.ones(win) / win, 'same'))
active = (envv > 10 ** (-45 / 20)).astype(float)
g = np.zeros(N); cur = 0.0
aa, rr, step = 1 / (0.4 * SR), 1 / (1.2 * SR), 240
for i in range(0, N, step):
    tgt = active[i:i + step].max()
    cur = min(tgt, cur + aa * step) if tgt > cur else max(tgt, cur - rr * step)
    g[i:i + step] = cur
curve -= 4.5 * g
fade_end = np.clip((DUR - t) / 4.0, 0, 1)
bed *= (10 ** (curve / 20) * fade_end)[:, None]

# ---------- effects (CC0 / public domain; see CREDITS.md)
fx = np.zeros((N, 2))


def load(name):
    return read48(os.path.join(SFX, name), 2)


def lowpass(x, fc):
    from scipy.signal import lfilter
    a = np.exp(-2 * np.pi * fc / SR)
    return np.stack([lfilter([1 - a], [1, -a], x[:, c]) for c in range(x.shape[1])], 1)


def loop(x, length, xf=1.0):
    n, c = sec(length), sec(xf)
    out = np.zeros((n, 2)); i = 0
    ramp = np.linspace(0, 1, c)[:, None]
    while i < n:
        seg = x.copy()
        if i > 0:
            seg[:c] *= ramp
        seg[-c:] *= 1 - ramp
        k = min(len(seg), n - i)
        out[i:i + k] += seg[:k]
        i += len(seg) - c
    return out


def put(x, at, rel_db, fade_in=0.0, fade_out=0.0, length=None, start=0.0):
    x = x[sec(start):]
    if length is not None:
        x = x[:sec(length)]
    x = x * 10 ** ((VL + rel_db - loud(x)) / 20)
    n = len(x); tt = np.arange(n) / SR
    env = np.ones(n)
    if fade_in > 0:
        env *= np.clip(tt / fade_in, 0, 1)
    if fade_out > 0:
        env *= np.clip((n / SR - tt) / fade_out, 0, 1)
    x = x * env[:, None]
    i = sec(at)
    k = max(0, min(n, N - i))
    fx[i:i + k] += x[:k]


birds, gravel, wind, bell, bowl = (load(n) for n in ('birds.ogg', 'gravel.ogg', 'wind.ogg', 'bell.flac', 'bowl.ogg'))
# the mountain wind, low, whenever we are on Kailash
for (a, e) in ((V('high') - 0.5, V('forests') - 0.4), (V('glook') - 0.5, V('placed_e') + 1.6), (V('sunset') - 0.6, V('south') - 0.6)):
    put(loop(wind, e - a, 1.5), a, -30, fade_in=1.2, fade_out=1.2)
# the mango's bell: when it appears, when the sage holds it out, when it is placed in his hands
for at, db in ((0.0 + V('hook') - 0.3, -24), (V('mango') - 0.1, -25), (V('placed') + 1.2, -24)):
    put(bell, at, db, fade_out=1.5)
# take-off, the flight, and the landing: the wind rushing
put(wind[:sec(2.5)], V('kpea') - 0.1, -21, fade_in=0.1, fade_out=1.4)
put(loop(wind, V('glook') - V('forests') - 0.2, 1.0), V('forests') - 0.4, -27, fade_in=0.6, fade_out=1.2)
put(wind[:sec(2.5)], V('landed') - 1.6, -22, fade_in=0.6, fade_out=1.0)
# footsteps: round his parents; away to the south; the parents' long walk
for (a, e, db) in ((V('walked') - 0.2, V('once_e') + 0.2, -26), (V('walkaway'), V('hill') - 0.2, -25),
                   (V('left') - 0.2, V('nobring') - 0.6, -26)):
    put(loop(gravel, e - a, 0.4), a, db, fade_in=0.3, fade_out=0.8)
# the hill at dawn: one bird, then a few; a soft bowl when he is called the fruit
put(loop(birds, V('twoways') - V('saidonly') + 1.0, 2.0), V('saidonly'), -31, fade_in=2.0, fade_out=2.0)
put(bowl, V('fruitis_e') + 0.3, -27, fade_out=3.0)

# ---------- sum, loudness, peaks
mix = bed + voice[:, None] + fx
lv = M.integrated_loudness(mix)
mix *= 10 ** ((-16.0 - lv) / 20)
pk = np.abs(mix).max()
if pk > 0.89:
    thr = 0.8
    a = np.abs(mix)
    over = a > thr
    mix[over] = np.sign(mix[over]) * (thr + (0.99 - thr) * np.tanh((a[over] - thr) / (0.99 - thr)))
sf.write(OUTWAV, mix.astype(np.float32), SR, subtype='FLOAT')
if os.environ.get('BED_OUT'):     # music and effects without the voice, at the same gain (for the teaser's end card)
    sf.write(os.environ['BED_OUT'], ((bed + fx) * 10 ** ((-16.0 - lv) / 20)).astype(np.float32), SR, subtype='FLOAT')
print('LUFS in', round(lv, 2), '-> -16; peak', round(float(np.abs(mix).max()), 3))
print('voice', round(VL, 1), 'bed', round(loud(bed), 1), 'fx', round(loud(fx), 1), 'DUR', round(DUR, 2))
