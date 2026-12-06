"""usage: mix_og.py narr.wav music.mp3|wav sfx_dir out.wav
Honi and the Carob Tree: voice on the film timeline (with its silent holds) + "Nu Flute" (Kevin MacLeod, CC BY 4.0)
in three runs (day, dawn, spring) + CC0 effects and a few made here in code -> out.wav (48 kHz stereo float, -16 LUFS)."""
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

# ---------- music: "Nu Flute" (1:23) from the title on, starting again from its first note at the dawn (shot 13)
# and at the spring (shot 22); a run longer than the track loops it with a long crossfade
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
T_IN = V('notturn_e') + 0.4
T_DAWN, T_SPR = S['morning'].start, S['spring'].start
runs = [(T_IN, T_DAWN + 1.5, 0, 2.5, 2.0), (T_DAWN - 0.5, T_SPR + 1.5, 0, 2.5, 2.0), (T_SPR - 0.5, DUR, 0, 2.0, 0.0)]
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
# shot 7 thins, shot 9 drops to one held note (a dip), shot 15 very low, spring lifts gently, the end resolves
pts += [(V('bargain'), 0), (V('walk1'), -3), (V('grim') - 0.3, -3), (V('grim'), 0)]
pts += [(V('fell') - 0.3, 0), (V('fell') + 0.5, -6), (V('went') - 0.3, -6), (V('went') + 0.5, 0)]
pts += [(V('kingof') - 0.3, -10), (V('mother') - 0.3, -6)]
pts += [(V('rise') - 0.3, -6), (V('rise') + 0.6, 0)]
pts += [(V('spring') - 0.3, 0), (V('spring') + 1.0, 2), (DUR, 2)]
# near-silences: card 1 (to "He did not send another"), card 2 (to "The king could not speak"), the cook's stop
for (a_, e_, dip) in ((V('passed') - 0.2, V('didnot') - 0.3, -14), (V('came') - 0.3, V('speak') - 0.3, -16),
                      (V('himself_e'), V('ran') - 0.3, -8)):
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


names = ('step.ogg', 'hoof.ogg', 'crickets.mp3', 'birds.ogg', 'door_open.ogg', 'gate.ogg', 'tap.wav', 'wind.wav')
step, hoof, crickets, birds, door_open, gate, tap, wind = (load(n) for n in names)
step = lowpass(step, 2600)
hoof = lowpass(hoof, 1800)[:sec(0.12)]
tap = lowpass(tap, 3000)


def at(scene, key, off=0.0):
    s = S[scene]
    return s.start + s.L(F.T(key)) + off


def end_of(name):
    names_ = [s.name for s in F.SCENES]
    i = names_.index(name)
    return F.SCENES[i + 1].start if i + 1 < len(names_) else DUR


def hooves(a, e, db, per=0.45, jitter=0.12):
    k = a
    while k < e - 0.1:
        put(hoof, k + rng.uniform(0, jitter), db + rng.uniform(-2, 1), fade_out=0.05)
        k += per


# 1. the hook: one far bird at dawn
put(birds, S['hook'].start + 1.0, -42, start=3.0, length=2.0, fade_in=0.3, fade_out=0.8)
# 2. the city: town air very faint; one light arrow whisper
put(wind, S['city'].start, -48, length=end_of('city') - S['city'].start, fade_in=0.8, fade_out=0.8)
put(whisper(1.0), at('city', 'hunt', 0.5), -34)
# 3. many light hooves on grass; the wooden gate closing, soft
hooves(S['people'].start + 0.4, at('people', 'shut', 0.3), -38, per=0.13, jitter=0.1)
put(gate, at('people', 'shut', 0.5), -32, fade_out=0.3)
# 4. grazing and birds through the day shots (4 to 10), one soft plucked note on each name
put(loop(birds, end_of('went') - S['each'].start, 2.0), S['each'].start, -44, fade_in=1.5, fade_out=1.5)
put(pluck(392), at('each', 'banyan1'), -30)
put(pluck(440), at('each', 'branch1'), -30)
# 5. one soft low drum beat on "never"
put(thump(), at('these', 'harmed', 0.2), -28)
# 6. three arrow whispers; a rush of hooves that rises and stops
for i, d in enumerate((0.2, 0.7, 1.2)):
    put(whisper(1.2), at('arrows', 'arrows', d), -33)
hooves(at('arrows', 'arrows', 0.5), at('arrows', 'arrows', 2.9), -34, per=0.07, jitter=0.06)
# 7. the leaf's small soft wooden tick; slow single hooves going away (the same sound as shot 12)
put(tap, at('bargain', 'lot1', 1.9), -36, fade_out=0.05)
hooves(at('bargain', 'walk1', 0.3), end_of('bargain'), -40, per=0.5, jitter=0.0)
# 9. the same tick
put(tap, at('fell', 'fell', 2.0), -36, fade_out=0.05)
# 11-12. evening crickets, soft; slow single hooves going away
put(loop(crickets, end_of('didnot') - at('sowent', 'sowent', 1.0), 2.0), at('sowent', 'sowent', 1.0), -44, fade_in=2.0,
    fade_out=1.5)
hooves(S['didnot'].start + 2.0, end_of('didnot'), -40, per=0.55, jitter=0.0)
# 13-14. a plank door, two footsteps, then nothing; quick footsteps going away
put(door_open, S['morning'].start + 0.1, -34, fade_out=0.3)
for k in (0.3, 1.0):
    put(step, S['morning'].start + k, -36, fade_out=0.15)
for k in range(5):
    put(step, S['ran'].start + 0.3 + 0.27 * k, -36 - k, fade_out=0.12)
# 17. one bird in the silence
put(birds, at('speak', 'speak', 1.6), -42, start=6.0, length=1.4, fade_in=0.2, fade_out=0.6)
# 19. a soft plucked note on each of the king's answers, each a step higher; 21 resolves on a fourth
put(pluck(330), at('didrise', 'sparethem', 0.1), -31)
put(pluck(370), at('didrise', 'themtoo', 0.1), -31)
put(pluck(415), at('allof', 'allof1', 0.1), -31)
put(pluck(494, 2.4), at('allof', 'onlythen', 0.2), -30)
# 20. wings, light; two small water plips
put(wings(1.8), at('beyond', 'birds', 0.1), -40)
for k in (0.0, 0.25):
    put(plip(), at('beyond', 'fish', 0.1 + k), -36)
# 22-23. spring birds, grazing, light wind
put(loop(birds, DUR - S['spring'].start, 2.0), S['spring'].start, -41, fade_in=1.5, fade_out=3.0)
put(wind, S['safe'].start, -48, length=min(len(wind) / SR, DUR - S['safe'].start), fade_in=1.0, fade_out=2.0)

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
