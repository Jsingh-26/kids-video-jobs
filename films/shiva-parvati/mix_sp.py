"""usage: mix_sp.py narr48.wav music48.wav sfx_dir out.wav
What Do You See? voice + music bed (Ishikari Lore, paused through the two key silences) + real CC0/PD effects
-> out.wav (48 kHz stereo float)"""
import sys
import numpy as np, soundfile as sf, pyloudnorm as pl

import timing_sp as F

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


# ---------- voice on the film timeline (narration time n -> video time v(n))
v, _ = sf.read(NARR)
# the cut line (both ends sit in silence; a short crossfade keeps the room tone even)
c0, c1 = F.TIMES['_cut']
xf = sec(0.02)
r = np.linspace(0, 1, xf)
v = np.concatenate([v[:sec(c0)], v[sec(c0):sec(c0) + xf] * (1 - r) + v[sec(c1):sec(c1) + xf] * r, v[sec(c1) + xf:]])
bounds = [0.0] + [g[0] for g in F.GAPS] + [len(v) / SR]
voice = np.zeros(N)
fd = sec(0.015)   # each piece fades in and out over 15 ms, in silence, so no step at the gap edges
for a, e in zip(bounds[:-1], bounds[1:]):
    seg = v[sec(a):sec(e)].copy()
    if a > 0:
        seg[:fd] *= np.linspace(0, 1, fd)
    if e < len(v) / SR:
        seg[-fd:] *= np.linspace(1, 0, fd)
    i = sec(F.v(a + 1e-6))
    n = max(0, min(len(seg), N - i))
    voice[i:i + n] += seg[:n]
VL = M.integrated_loudness(np.c_[voice, voice])

# ---------- music: the track plays in three runs and pauses (holding its place) through the two key silences
m, _ = sf.read(MUSIC)
OUT1, IN1 = V('mortal') - 0.4, V('fleshis') - 0.8        # out before "I see mortal flesh", back for the explanation
OUT2, IN2 = V('creation') - 0.3, V('think') - 0.6        # out for the creation question and its hold
runs = [(0.0, OUT1, 0.0, 0.5), (IN1, OUT2, 1.8, 0.8), (IN2, DUR, 2.0, 0.0)]  # (start, end, fade in, fade out)
bed = np.zeros((N, 2))
pos = 0
for a, e, fi, fo in runs:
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
    pos += n
print('music used', round(pos / SR, 1), 'of', round(len(m) / SR, 1))

BASE = (VL - 13.0) - (-22.5)   # undducked bed ~13 dB under the voice (track is -22.5 LUFS)
pts = [(0.0, -60), (1.0, 0),
       (V('both0_e') + 0.1, 0), (V('both0_e') + 0.7, 3), (V('high') - 0.8, 3), (V('high') + 0.4, 0),   # title swell
       (IN1, -3), (V('flowers') - 1.0, -3), (V('flowers'), 0),                                         # low under S7a
       (IN2, -4), (V('weadd') - 0.5, -4),                                                              # grey world lower
       (V('paints') - 0.6, 0), (V('paints') + 0.6, 2), (V('rangoli') - 0.5, 2), (V('rangoli') + 0.5, 0),  # flame swell
       (V('true2') - 0.3, 0), (V('true2_e') + 0.2, 3), (DUR, 3)]                                       # card 4 into fade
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

# ---------- effects: real recordings (licences in audio/sfx/LICENSES.md), levels set relative to the voice
fx = np.zeros((N, 2))


def load(name):
    x, _ = sf.read(f'{SFX}/{name}.wav')
    return x if x.ndim == 2 else np.c_[x, x]


def loud(x):
    try:
        return M.integrated_loudness(x)
    except Exception:
        return -40.0


def put(x, at, rel_db, fade_in=0.0, fade_out=0.0, length=None):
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


def loop(x, length, xf=1.0):
    """crossfaded loop of x to length seconds"""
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


wind = load('mountain-wind-loop')
# soft mountain wind under the Kailash opening, and again faintly as it closes
w0, w1 = V('high') - 1.2, V('atlast') + 0.5
put(loop(wind, w1 - w0), w0, -24, fade_in=2.5, fade_out=2.5)
w2, w3 = V('saidnothing') - 0.6, V('subscribe') - 0.6
put(loop(wind, w3 - w2), w2, -27, fade_in=2.5, fade_out=2.5)
# singing bowl as Shiva opens his eyes
put(load('singing-bowl-1'), V('opened') - 0.3, -12, fade_out=2.0, length=8.0)
# meltwater trickle as the snow melts
put(load('stream-1-trickle'), V('snow') - 0.3, -22, fade_in=0.8, fade_out=1.5, length=5.5)
# temple bell in the hold after "What is creation without imagination?"
put(load('temple-bell-1'), V('creation_e') + 0.9, -13, fade_out=0.6)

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
print('LUFS in', round(lv, 2), '-> -16; peak', round(float(np.abs(mix).max()), 3))
print('voice', round(VL, 1), 'bed', round(M.integrated_loudness(bed), 1), 'fx', round(loud(fx), 1))
print('OUT1', round(OUT1, 2), 'IN1', round(IN1, 2), 'OUT2', round(OUT2, 2), 'IN2', round(IN2, 2), 'bell',
      round(V('creation_e') + 0.9, 2), 'DUR', round(DUR, 2))
