"""usage: mix_kg.py narr.wav music.mp3|wav sfx_dir out.wav
Karna's Gold: voice on the film timeline (with its silent holds) + "Dhaka" (Kevin MacLeod, CC BY 4.0) in one run,
ducked under the voice and dropped to near silence under the three cards + CC0 effects and a few made here in code
-> out.wav (48 kHz stereo float, -16 LUFS)."""
import os, sys, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pl

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import film_kg as F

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

# ---------- music: "Dhaka" (4:08) once, from the end of the hook line; long dips under the three cards
m = read48(MUSIC, 2)
ML = loud(m)
S = {s.name: s for s in F.SCENES}
T_IN = V('bysunset_e') + 0.4
n = N - sec(T_IN)
seg = m[:n].copy()
if len(seg) < n:
    seg = np.vstack([seg, np.zeros((n - len(seg), 2))])
tt = np.arange(n) / SR
bed = np.zeros((N, 2))
bed[sec(T_IN):] = seg * (np.clip(tt / 2.5, 0, 1) ** 2)[:, None]
print('music from', round(T_IN, 1), 'track', round(len(m) / SR, 1))

BASE = (VL - 15.0) - ML            # bed about 15 dB under the voice where nobody speaks
pts = [(0.0, -60), (T_IN, 0)]
# the weighing (shots 9-11) a little lower so its rhythm never pushes the counting; Karna's visit (14-17) lower still;
# 20-22 low and warm; the end resolves
pts += [(V('widow') - 0.3, -2), (V('touched') - 0.3, -2)]
pts += [(V('came') - 0.3, -4), (V('bowed2') - 0.3, -4), (V('bowed2') + 0.6, -1)]
pts += [(V('gavewell') - 0.3, -4), (V('oneman') - 0.3, -3), (V('oneman') + 1.0, 0), (DUR, 0)]
# near-silences: card 1 (one held note: thin), card 2 (to nothing), card 3, Karna's one breath
for (a_, e_, dip) in ((V('cannot') - 0.2, V('rest') - 0.3, -12), (V('yours') - 0.2, V('still') - 0.2, -30),
                      (V('nothing') - 0.2, V('hands') - 0.3, -12), (V('looked') - 0.1, V('farmers') - 0.1, -8)):
    pts += [(a_ - 0.5, np.interp(a_ - 0.5, *zip(*sorted(pts)))), (a_ + 0.3, dip), (e_ - 0.3, dip), (e_ + 0.3, np.interp(e_ + 0.3, *zip(*sorted(pts))))]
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


def clink(dur=0.5):
    """the balance: a tiny clink of small metal pans, made here (kept very soft)"""
    n = sec(dur)
    tt = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt / d) for f, a, d in ((2900, 1.0, 0.09), (4370, 0.6, 0.06),
                                                                          (6120, 0.3, 0.04)))
    return np.c_[x, x]


def patter(k=3, gap=0.07):
    """small gold lumps falling into cloth or a bowl, like a few pebbles, made here"""
    n = sec(gap * k + 0.2)
    x = np.zeros(n)
    for j in range(k):
        i = sec(j * gap + rng.uniform(0, 0.02))
        m_ = sec(0.05)
        x[i:i + m_] += rng.normal(0, 1, m_) * np.exp(-np.arange(m_) / SR / 0.008)
    x = lowpass(np.c_[x, x], 2200)
    return x


def spade_cut(dur=0.5):
    """a spade cutting into gravelly earth: a short crunch of filtered noise, made here"""
    n = sec(dur)
    x = rng.normal(0, 1, n) * (rng.uniform(0, 1, n) > 0.6)
    x = lowpass(np.c_[x, x], 1400) - lowpass(np.c_[x, x], 250)
    env = np.exp(-np.arange(n) / SR / 0.14) * np.clip(np.arange(n) / SR / 0.01, 0, 1)
    return x * env[:, None]


names = ('step.ogg', 'run.mp3', 'thud.ogg', 'wind.ogg', 'birds.ogg', 'insects.mp3')
step, run, thud, wind, birds, insects = (load(n) for n in names)
step = lowpass(step, 2600)
thud = lowpass(thud, 900)


def at(scene, key, off=0.0):
    s = S[scene]
    return s.start + s.L(F.T(key)) + off


def end_of(name):
    names_ = [s.name for s in F.SCENES]
    i = names_.index(name)
    return F.SCENES[i + 1].start if i + 1 < len(names_) else DUR


def walk_steps(a, e, db, per=0.5):
    k = a
    while k < e - 0.1:
        put(step, k + rng.uniform(0, 0.04), db + rng.uniform(-2, 1), fade_out=0.1)
        k += per


def bed_air(a, e, db=-48, fi=0.8, fo=0.8):
    """light wind in grass, the open-air bed of a valley shot"""
    if e - a > 0.5:
        put(loop(wind, e - a, 1.5), a, db, fade_in=fi, fade_out=fo)


# 1. the hook: open-country air
bed_air(S['hook'].start, end_of('hook'), -46, fi=0.5)
# 2-6. morning: a few birds, the travellers' sandals; the open air
put(loop(birds, end_of('givethese') - S['began'].start, 2.0), S['began'].start, -45, fade_in=1.5, fade_out=1.0)
bed_air(S['began'].start, end_of('givethese'))
walk_steps(at('began', 'kepthearing', -1.4), at('began', 'kepthearing', 3.2), -42, per=0.45)
# 7. feet gathering on dry ground; 8. one spade cut and a tiny clink; 9. clink + patter, three times
walk_steps(S['called'].start + 0.2, S['called'].start + 1.0, -40, per=0.3)
walk_steps(at('called', 'called', 1.2), at('called', 'fair', 0.6), -42, per=0.22)
put(spade_cut(), at('dug', 'dug', 0.4), -34)
put(clink(), at('dug', 'weighed1', 0.5), -40)
for key in ('widow', 'family', 'lazy'):
    put(clink(), at('widow', key, 0.5), -41)
    put(patter(3 if key != 'family' else 5), at('widow', key, 1.2), -40)
# 10. spade, clink, patter in one steady round; cicadas soft (the dry insect loop, high)
put(loop(insects, end_of('noon') - S['line'].start, 2.0), S['line'].start, -46, fade_in=1.5, fade_out=2.0)
put(spade_cut(), at('line', 'dug2', 0.2), -36)
put(clink(), at('line', 'weighed2', 0.2), -42)
put(patter(3), at('line', 'judged', 0.3), -42)
# 11. one slow spade cut; wind high on the slope
put(spade_cut(0.7), at('noon', 'noon', 0.6), -36)
put(loop(wind, end_of('noon') - at('noon', 'however'), 1.5), at('noon', 'however'), -42, fade_in=1.0, fade_out=1.0)
# 12. a spade laid on earth
bed_air(S['touched'].start, end_of('still'), -49)
put(thud, at('touched', 'putdown', 0.5), -38, fade_out=0.2)
# 13. small bare feet running away; one or two evening birds
for k in range(6):
    put(step, at('rest', 'sentfor', 0.85 + 0.2 * k), -40 - k, fade_out=0.08)
put(birds, at('rest', 'rest', 0.6), -46, start=8.0, length=1.6, fade_in=0.2, fade_out=0.8)
# 14. unhurried sandals arriving; 15. a breath of wind for his look, two pairs of tired feet stopping
walk_steps(S['came'].start + 0.1, at('came', 'bowed1', -0.1), -42, per=0.55)
put(wind, at('looked', 'looked', 0.1), -44, length=2.5, fade_in=0.6, fade_out=1.0)
walk_steps(at('looked', 'farmers', -0.4), at('looked', 'calledto', 0.6), -43, per=0.5)
# 17. a hoe blade touching earth, once, softly
put(thud, S['still'].start + 1.0, -42, fade_out=0.15)
# 18. sandals going away
walk_steps(at('bowed2', 'walked', 0.3), end_of('bowed2') - 0.6, -43, per=0.55)
# 19. evening birds
put(birds, S['stared'].start + 0.3, -46, start=12.0, length=2.0, fade_in=0.3, fade_out=1.0)
# 20. a faint clink as the balance is lifted
put(clink(), at('gavewell', 'holding', 0.45), -44)
# 22-23. crickets begin, soft; the valley at dusk
put(loop(insects, DUR - S['hands'].start, 2.0), S['hands'].start, -47, fade_in=2.0, fade_out=3.0)
bed_air(S['andkarna'].start, DUR, -50, fo=3.0)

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
