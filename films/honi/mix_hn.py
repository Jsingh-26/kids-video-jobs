"""usage: mix_hn.py narr.wav music.mp3|wav sfx_dir out.wav
Honi and the Carob Tree: voice on the film timeline (with its silent holds) + "Meditation Impromptu 02" (Kevin MacLeod,
CC BY 4.0) in one run from the title on + CC0 effects -> out.wav (48 kHz stereo float, -16 LUFS)."""
import os, sys, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pl

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import film_hn as F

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
    if sec(e) - sec(a) < 2 * fd:          # never an empty stretch (two holds at one point, or one at 0.0)
        continue
    seg = v[sec(a):sec(e)].copy()
    if a > 0:
        seg[:fd] *= np.linspace(0, 1, fd)
    if e < len(v) / SR:
        seg[-fd:] *= np.linspace(1, 0, fd)
    i = sec(F.v(a + 1e-6))
    n = max(0, min(len(seg), N - i))
    voice[i:i + n] += seg[:n]
VL = loud(voice)

# ---------- music: "Meditation Impromptu 02" (4:09) from the title hold after the hook to the end, one run
m = read48(MUSIC, 2)
ML = loud(m)
S = {s.name: s for s in F.SCENES}
T_IN = F.v(F.GAPS[0][0]) + 0.05          # music in after the hook's line, under the title card
n = N - sec(T_IN)
seg = m[:n].copy()
if len(seg) < n:
    seg = np.vstack([seg, np.zeros((n - len(seg), 2))])
tt = np.arange(n) / SR
bed = np.zeros((N, 2))
bed[sec(T_IN):] = seg * (np.clip(tt / 2.5, 0, 1) ** 2)[:, None]
print('music from', round(T_IN, 1), 'track', round(len(m) / SR, 1))

BASE = (VL - 14.0) - ML            # bed about 14 dB under the voice where nobody speaks
pts = [(0.0, -60), (T_IN, 0)]
# the sleep (shot 14) is the music's fullest; the three cards are near-silences with one thin held note
pts += [(S['sleep'].start - 0.5, 0), (S['sleep'].start + 1.0, 2.5), (S['push'].start - 0.5, 2.5), (S['push'].start + 0.5, 0)]
pts += [(S['most'].start, 0), (S['most'].start + 2.0, 1.5), (DUR, 1.5)]
for (a_, e_, dip) in ((V('seventy1_e'), S['laugh'].start, -8), (V('so_e'), S['noanswer'].start, -9),
                      (V('son_e'), S['looked'].start, -9)):
    pts += [(a_ - 0.5, 0), (a_ + 0.3, dip), (e_ - 0.3, dip), (e_ + 0.3, 0)]
pts = sorted(pts)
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

# ---------- effects (CC0; see CREDITS.md)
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


rng = np.random.default_rng(3)
names = ('step.ogg', 'crickets.mp3', 'tap.wav', 'wind.wav', 'rain.ogg', 'water.ogg', 'bite.wav')
step, crickets, tap, wind, rain, water, bite = (load(n) for n in names)
step = lowpass(step, 2400)
tap = lowpass(tap, 2600)
pat = lowpass(tap, 700)              # a soft pat of dry earth
leaves = lowpass(wind, 1600)


def at(scene, key, off=0.0):
    s = S[scene]
    return s.start + s.L(F.T(key)) + off


def end_of(name):
    names_ = [s.name for s in F.SCENES]
    i = names_.index(name)
    return F.SCENES[i + 1].start if i + 1 < len(names_) else DUR


def steps(a, e, per, db, staff=True):
    k = a
    j = 0
    while k < e - 0.1:
        put(step, k + rng.uniform(0, 0.03), db + rng.uniform(-2, 1), fade_out=0.05)
        if staff and j % 2 == 0:
            put(tap, k + 0.12, db - 4, fade_out=0.05)
        k += per
        j += 1


def cicadas(a, e, db, fi=1.0, fo=1.0):
    put(loop(crickets, e - a, 2.0), a, db, fade_in=fi, fade_out=fo)


# 1. the hook: one soft bite of bread, a cicada; after the cut a light breeze
cicadas(S['hook'].start + 0.3, S['hook2'].start, -40, fi=0.5, fo=0.2)
put(bite, V('bread1') + 0.3, -32, fade_out=0.05)
put(wind, S['hook2'].start, -42, length=4.0, fade_in=0.3, fade_out=1.5)
# 2-3. footsteps on a dusty road and the staff; cicadas far; hands in dry earth
cicadas(S['road'].start, end_of('beside'), -44, fi=1.5)
steps(S['road'].start + 1.3, end_of('road'), 0.5, -36)
steps(S['beside'].start, S['beside'].start + S['beside'].L(F.T('planting_e')) - 0.4, 0.62, -38)
put(pat, at('beside', 'beside', 1.4), -40); put(pat, at('beside', 'beside', 2.2), -42)
# 4. the staff comes to rest; 5-8. cicadas, thinning on "Seventy years"; two soft pats on the earth
put(tap, at('sapling', 'stopped', 0.15), -36, fade_out=0.05)
cicadas(S['sapling'].start, V('seventy1') + 0.4, -44, fi=0.5, fo=1.5)
cicadas(S['laugh'].start, end_of('press'), -48, fi=1.0)
for k in range(2):
    put(pat, at('press', 'pressed', 0.8 + 0.9 * k), -34, fade_out=0.05)
# 9. a breeze in far leaves; 10. water poured on dry earth
put(leaves, S['found'].start + 1.0, -42, length=end_of('found') - S['found'].start, fade_in=1.0, fade_out=1.0)
put(water, at('so', 'so', 0.8), -36, length=1.6, fade_in=0.15, fade_out=0.5)
# 11. cicadas return, low; 12. footsteps and staff to the rock; 13. cicadas steady
cicadas(S['noanswer'].start + 0.5, S['sleep'].start + 0.5, -45, fi=1.0, fo=1.0)
w0 = S['walk'].start
steps(w0 + 0.3, w0 + F._walk12[1], 0.45, -36)
# 14. soft rain, then none; wind in dry thorns; one pair of footsteps passing
put(loop(rain, at('sleep', 'andwent', 0.9) - at('sleep', 'rains', -0.2), 1.0), at('sleep', 'rains', -0.2), -36,
    fade_in=0.4, fade_out=0.8)
put(leaves, at('sleep', 'thorns'), -40, length=6.0, fade_in=1.0, fade_out=2.0)
steps(at('sleep', 'nobody', -0.1), at('sleep', 'nobody', 4.4), 0.48, -42, staff=False)
# 15. thorn stems rustling; 16-17. slower footsteps and staff; wind in a big tree's leaves, pods knocking softly
put(leaves, at('push', 'woke', 0.1), -34, length=1.4, fade_in=0.1, fade_out=0.6)
steps(S['back'].start + 0.6, end_of('back'), 0.58, -38)
steps(S['where'].start, S['where'].start + 3.3, 0.6, -38)
put(leaves, S['where'].start + 2.0, -38, length=end_of('looked') - S['where'].start - 2.0, fade_in=2.0, fade_out=1.0)
for d in (3.4, 4.3, 5.6):
    put(tap, S['where'].start + d, -42, fade_out=0.05)
# 18. a pod snapped from its stem and dropped in a basket, twice
for d in (0.2 + 0.55, 0.2 + 2.4 + 0.55):
    put(tap, S['picking'].start + d, -38, fade_out=0.05); put(pat, S['picking'].start + d + 0.4, -40)
# 20. one pod landing in the basket; 21. a dry pod bitten; 22. the same two pats as shot 8
put(pat, S['basket'].start + 1.2, -34)
put(bite, at('pod', 'atefrom', 0.6), -32, fade_out=0.05)
for k in range(2):
    put(pat, at('knelt', 'seed', 1.1 + 0.9 * k), -34, fade_out=0.05)
# 23. wind in leaves as the music resolves
put(leaves, S['most'].start, -40, length=end_of('most') - S['most'].start + 2.0, fade_in=1.5, fade_out=2.5)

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
