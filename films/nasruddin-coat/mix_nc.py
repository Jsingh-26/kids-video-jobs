"""usage: mix_nc.py narr.wav music.mp3|wav sfx_dir out.wav
Eat, My Coat!: voice on the film timeline (with its silent holds) + "Morning" (Kevin MacLeod, CC BY 4.0) in two runs
(the street and the first feast; the walk back and the second feast) + CC0 effects and a few made here in code
(the feast murmur, the plips and drips) -> out.wav (48 kHz stereo float, -16 LUFS)."""
import os, sys, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pl

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import film_nc as F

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

# ---------- music: "Morning" (2:33) from the title on, starting again from its first note on the walk back
m = read48(MUSIC, 2)
ML = loud(m)
XF_LOOP = 4.0
if len(m) / SR < DUR:
    k = sec(XF_LOOP)
    ramp = np.linspace(0, 1, k)[:, None]
    long_m = m.copy()
    while len(long_m) / SR < DUR + 5:
        nxt = m.copy()
        long_m[-k:] = long_m[-k:] * (1 - ramp) + nxt[:k] * ramp
        long_m = np.vstack([long_m, nxt[k:]])
    m = long_m
S = {s.name: s for s in F.SCENES}
T_IN = V('reason_e') + 0.3
T_BACK = S['back'].start
runs = [(T_IN, T_BACK + 1.5, 0, 2.5, 2.5), (T_BACK - 0.5, DUR, 0, 2.5, 0.0)]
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
print('music runs', [(round(a, 1), round(e, 1)) for a, e, *_ in runs], 'track', round(len(m) / SR, 1))

BASE = (VL - 14.0) - ML            # bed about 14 dB under the voice where nobody speaks
pts = [(0.0, -60), (T_IN, 0)]
# the wait and the first laugh beat thin a little; from the best soup to the second card the music drops to one thin
# held level (the near-silences: the wait, card 1, the frozen table, card 2); it comes back lighter with the laugh
pts += [(V('waited') - 0.3, 0), (V('waited') + 0.3, -4), (V('dishes') - 0.3, -4), (V('dishes') + 0.5, 0)]
pts += [(V('best') - 0.3, 0), (V('everyone'), -10), (V('eat2_e') + 0.2, -16), (V('silent') - 0.2, -22),
        (V('feeding') - 0.3, -16), (V('invited_e') + 0.2, -18), (V('spoke') + 0.5, -18), (V('laugh'), -12),
        (V('laugh') + 1.2, 0)]
pts += [(V('same') - 0.3, 0), (V('same') + 1.0, 2), (DUR, 2)]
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

# ---------- effects (CC0; see CREDITS.md) and a few made here in code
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


def pluck(freq, dur=1.6):
    """a soft plucked string (Karplus-Strong), made here"""
    n, p = sec(dur), int(SR / freq)
    buf = rng.uniform(-1, 1, p)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    out = lowpass(np.c_[out, out], 2400)
    return out * np.exp(-np.arange(n) / SR / 0.9)[:, None]


def whisper(dur=0.7):
    """an arrow's whisper: filtered noise that swells and passes, made here"""
    n = sec(dur)
    x = rng.normal(0, 1, n)
    x = lowpass(np.c_[x, x], 1800) - lowpass(np.c_[x, x], 500)
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    return x * env[:, None]


def thump():
    """one soft low drum beat, made here"""
    n = sec(0.8)
    tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * (70 - 25 * tt) * tt) * np.exp(-tt / 0.18)
    return np.c_[x, x]


def plip():
    n = sec(0.25)
    tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * (900 + 1400 * tt) * tt) * np.exp(-tt / 0.04)
    return np.c_[x, x]


def wings(dur=1.6):
    n = sec(dur)
    x = rng.normal(0, 1, n)
    x = lowpass(np.c_[x, x], 900)
    tt = np.arange(n) / SR
    env = (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt)) * np.sin(np.linspace(0, np.pi, n))
    return x * env[:, None]




def murmur(dur):
    """a feast's murmur, made here: several soft voice-band noises, each swelling and fading slowly, no words"""
    n = sec(dur)
    out = np.zeros((n, 2))
    tt = np.arange(n) / SR
    for j in range(6):
        x = rng.normal(0, 1, n)
        lo_ = lowpass(np.c_[x, x], 900 + 120 * j) - lowpass(np.c_[x, x], 260 + 30 * j)
        env = 0.5 + 0.5 * np.sin(2 * np.pi * (0.35 + 0.11 * j) * tt + j) * np.sin(2 * np.pi * (2.1 + 0.4 * j) * tt + 2 * j)
        env = np.clip(env, 0, 1) ** 1.5
        pan = 0.3 + 0.4 * (j % 3) / 2
        out[:, 0] += lo_[:, 0] * env * (1 - pan)
        out[:, 1] += lo_[:, 1] * env * pan
    return out


def drip():
    n = sec(0.18)
    tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * (1300 + 2200 * tt) * tt) * np.exp(-tt / 0.03)
    return np.c_[x, x]


def swish():
    n = sec(0.5)
    x = rng.normal(0, 1, n)
    x = lowpass(np.c_[x, x], 1200) - lowpass(np.c_[x, x], 300)
    return x * (np.sin(np.linspace(0, np.pi, n)) ** 2)[:, None]


names = ('step.ogg', 'gravel.ogg', 'cloth.wav', 'clothh.wav', 'dishes.ogg', 'ladle.wav', 'pour.ogg', 'creak.ogg',
         'door.ogg', 'birds.ogg', 'wind.wav')
step, gravel, cloth, clothh, dishes, ladle, pour, creak, door, birds, wind = (load(n) for n in names)
step = lowpass(step, 2400)
gravel = lowpass(gravel, 2600)


def at(scene, key, off=0.0):
    s = S[scene]
    return s.start + s.L(F.T(key)) + off


def end_of(name):
    names_ = [s.name for s in F.SCENES]
    i = names_.index(name)
    return F.SCENES[i + 1].start if i + 1 < len(names_) else DUR


def steps(a, e, db, per=0.52, jitter=0.04, snd=None):
    k = a
    while k < e - 0.1:
        put(snd if snd is not None else step, k + rng.uniform(0, jitter), db + rng.uniform(-2, 1), fade_out=0.06)
        k += per


# 1. the hook: one soft plip as the cuff goes in (the same sound as shot 14)
put(plip(), at('hook', 'fed', 0.9), -36)
put(drip(), at('hook', 'tocoat', 0.9), -40)
# 2, 4, 10. evening town, far and soft: a bird, sandals on a dirt road
put(birds, S['town'].start + 0.5, -46, start=2.0, length=end_of('town') - S['town'].start - 0.5, fade_in=1.0, fade_out=1.0)
steps(S['town'].start + 1.3, end_of('town'), -40)
put(birds, S['door'].start, -48, start=8.0, length=end_of('door') - S['door'].start, fade_in=0.6, fade_out=0.6)
steps(S['door'].start + 0.05, S['door'].start + 1.3, -40)
put(clothh, S['door'].start + 1.6, -40, fade_out=0.1)            # the hoe against the wall (a soft cloth knock)
for k in (2.3, 2.6):
    put(cloth, S['door'].start + k, -38, fade_out=0.08)          # two soft pats on dusty cloth
put(birds, S['back'].start, -46, start=12.0, length=end_of('back') - S['back'].start, fade_in=0.6, fade_out=0.8)
steps(S['back'].start + 0.1, end_of('back'), -40, per=0.58)
steps(at('back', 'endof', -0.1), end_of('back'), -42, per=0.28, snd=gravel[:sec(0.2)])
# 3-12. the feast murmur, low and warm, the bed of every hall shot until shot 13 (it fades to nothing there);
# further away at the door end; back in shot 20
hall = [n for n in ('feast', 'nobody', 'waited', 'dishes', 'home', 'welcome', 'stood', 'lead')]
mu = murmur(end_of('lead') - S['feast'].start + 1.0)
for n in hall:
    a_, e_ = S[n].start, end_of(n)
    db = -38 if n in ('feast', 'dishes', 'stood', 'lead') else -42
    x = mu[sec(a_ - S['feast'].start):sec(e_ - S['feast'].start)]
    put(x, a_, db, fade_in=0.15, fade_out=0.15)
x = murmur(end_of('best') - S['best'].start)
put(x, S['best'].start, -40, fade_out=max(0.5, at('best', 'everyone') - S['best'].start))
# the door end: murmur under shot 8 does not change at all (it is the same bed); sandals going away
steps(S['home'].start + 1.6, S['home'].start + 3.4, -42)
# spoons, bowls, the stool
put(ladle, S['feast'].start + 3.0, -42)
put(creak, at('nobody', 'led', 1.9), -42, fade_out=0.2)
put(dishes, at('waited', 'stopped', 0.3), -40)
put(ladle, at('waited', 'stopped_e', 0.8), -44)
put(dishes, S['best'].start + 1.3, -40)
# 9. water in a basin, twice; cloth settling
for k in (0.4, 2.0):
    put(pour, S['room'].start + k, -42, length=0.9, fade_in=0.05, fade_out=0.4)
put(clothh, at('room', 'puton', 0.1), -42, fade_out=0.2)
# 11. the rustle of the bow
put(cloth, S['welcome'].start + 0.5, -40)
# 14-19: only small wet sounds in the silence
put(plip(), at('dip', 'dipped', 0.9), -36)
put(swish(), at('eat', 'eat2', 0.1), -42)
put(drip(), S['stared'].start + 1.1, -40)
put(door, at('feeding', 'noseat', 0.5), -46, fade_out=0.3)      # the far door creaking once in the draught
for k in (0.3, 0.55):
    put(cloth, at('both', 'invited', k), -44, fade_out=0.05)      # two small wet pats
put(drip(), at('spoke', 'dripping', 0.4), -40)
# 20. the room unfreezes (the murmur comes back, low)
x = murmur(end_of('same') - S['laugh'].start)
put(x, S['laugh'].start + 0.8, -42, fade_in=1.2, fade_out=1.5)
# 21. a bowl set down, a spoon lifted
put(dishes, at('second', 'thisone', 1.2), -40)
put(ladle, at('second', 'fornas_e', 0.5), -44)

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
