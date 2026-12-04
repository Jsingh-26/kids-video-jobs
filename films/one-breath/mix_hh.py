"""usage: mix_hh.py narr.wav music.mp3|wav sfx_dir out.wav
One Breath Apart: voice on the film timeline (with its silent holds) + "Ishikari Lore" (Kevin MacLeod, CC BY 4.0)
in two runs (it stops dead when the sword is drawn and comes back only after heaven's bell) + real CC0 / public-domain
effects -> out.wav (48 kHz stereo float, -16 LUFS). The sheathing plays alone, with nothing under it."""
import os, sys, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pl

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import film_hh as F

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

# ---------- music: run 1 from after the hook until the sword is drawn (thinning under the insults);
# silence from the draw to heaven's bell; run 2 from after the bell to the end, carrying on where run 1 stopped.
m = read48(MUSIC, 2)
ML = loud(m)
R1 = (V('breath_e') + 0.4, V('flew') + 0.05)
R2 = (V('gateheaven_e') + 1.4, DUR)
p2 = sec(min(R1[1] - R1[0], len(m) / SR - (R2[1] - R2[0]) - 1.0))
runs = [(R1[0], R1[1], 0, 2.5, 0.25), (R2[0], R2[1], max(0, p2), 3.0, 0.0)]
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
pts = [(0.0, 0), (V('waiting_e'), 0), (V('waiting_e') + 0.5, 2), (V('garden') - 0.4, 2), (V('garden') + 0.6, 0),
       (V('looked'), 0), (V('looked') + 1.5, -3), (V('flew'), -4),
       (V('apart_e') + 0.1, 0), (V('apart_e') + 0.8, 3), (DUR, 3)]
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


def first(stem):
    for f in sorted(os.listdir(SFX)):
        if f.startswith(stem + '.'):
            return load(f)
    print('missing effect', stem)
    return None


bell, pines, steps, garden, broom, draw, sheath = (first(k) for k in ('bell', 'pines', 'steps', 'garden', 'broom', 'draw', 'sheath'))
# the temple bell: once on the first stroke of the hook, once far off after "the gate of heaven"
if bell is not None:
    put(bell, V('hook') - 0.05, -18, fade_out=1.5, length=min(7.0, len(bell) / SR))
    put(bell, V('gateheaven_e') + 0.4, -24, fade_out=2.0, length=min(7.0, len(bell) / SR))
# wind in the pines: the path, a breath of it in the garden, alone under "the gate of hell"
if pines is not None:
    a0, a1 = V('longago') - 0.5, V('night') + 0.4
    put(loop(pines, a1 - a0, 1.5), a0, -27, fade_in=1.5, fade_out=1.2)
    a0, a1 = V('garden') - 0.4, V('notstep') - 0.4
    put(loop(pines, a1 - a0, 1.5), a0, -36, fade_in=2.0, fade_out=1.0)
    a0, a1 = V('notstep') - 0.4, V('gateheaven_e') + 1.0
    put(loop(pines, a1 - a0, 1.5), a0, -31, fade_in=1.0, fade_out=2.0)
    a0 = V('climbedmt') - 0.4
    put(loop(pines, DUR - a0, 1.5), a0, -35, fade_in=2.0, fade_out=3.0)
# footsteps: up the stone path, and into the garden
if steps is not None:
    for a0, a1, db in ((V('climbed'), V('afraid_e') + 0.5, -26), (V('people') - 0.6, V('bowed') - 0.3, -24)):
        put(loop(steps, a1 - a0, 0.3), a0, db, fade_in=0.3, fade_out=0.6)
# the garden: distant birds and a trickle of water, until the insults start; back after heaven
if garden is not None:
    a0, a1 = V('garden') - 0.4, V('looked') + 1.0
    put(loop(garden, a1 - a0, 2.0), a0, -30, fade_in=2.0, fade_out=2.0)
    a0 = V('gateheaven_e') + 1.0
    put(loop(garden, DUR - a0, 2.0), a0, -32, fade_in=3.0, fade_out=3.0)
# the broom: the film's pulse. It stops when Hakuin first speaks, and comes back only at the end
if broom is not None:
    a0, a1 = V('sweeping') - 0.2, V('who') - 0.2
    put(loop(broom, a1 - a0, 0.2), a0, -27, fade_in=0.5, fade_out=0.4)
    a0 = V('found') - 0.2
    put(loop(broom, DUR - a0, 0.2), a0, -30, fade_in=1.5, fade_out=3.0)
# the draw: one short bright ring, kept comfortable
if draw is not None:
    put(draw, V('flew') + 0.02, -17, fade_out=0.4, length=min(1.6, len(draw) / SR))
# THE sound of the film: the blade slid home, alone
if sheath is not None:
    sl = min(2.2, len(sheath) / SR)
    put(sheath, V('slid') + 0.15, -18, fade_in=0.05, fade_out=0.3, length=sl)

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
