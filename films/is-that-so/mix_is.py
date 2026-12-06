"""usage: mix_is.py narr.wav music.mp3|wav sfx_dir out.wav
Is That So?: voice on the film timeline (with its silent holds) + "Ishikari Lore" (Kevin MacLeod, CC BY 4.0) at one
level in two runs (the first half; then from "A year went by") + one thin held note under both "Is that so?" cards
+ real CC0 / public-domain effects -> out.wav (48 kHz stereo float, -16 LUFS)."""
import os, sys, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pl

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import film_is as F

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
    if sec(e) - sec(a) < 2 * fd:          # a gap at 0.0 (the breath before the hook) leaves an empty first stretch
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

# ---------- music: one track, one level for the whole film (plan section 10: it does not darken for the disgrace or
# brighten for the honour). "Ishikari Lore" runs 2:44 and the film about 3:35, so it starts again from its first note
# at the turn of the year (shot 14), with a soft overlap.
m = read48(MUSIC, 2)
ML = loud(m)
starts = {s.name: s.start for s in F.SCENES}
T_YEAR = starts['year']
runs = [(0.6, T_YEAR + 1.5, 0, 2.0, 2.5), (T_YEAR - 0.6, DUR, 0, 2.5, 0.0)]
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
print('music runs', [(round(a, 1), round(e, 1)) for a, e, p, _, _ in runs], 'track', round(len(m) / SR, 1))

BASE = (VL - 14.0) - ML            # bed about 14 dB under the voice where nobody speaks
pts = [(0.0, -60), (1.2, 0), (V('three_e') + 0.1, 0), (V('three_e') + 0.6, 2), (V('longago') - 0.6, 2), (V('longago') - 0.1, 0),
       (V('sameman_e') + 0.1, 0), (V('sameman_e') + 0.8, 2), (DUR, 2)]
# the music thins under the lie (shot 6) and under the shouting it never answers (shots 7, 8)
for (a_, e_, dip) in ((V('fright') - 0.3, V('born') - 0.4, -5), (V('shouted'), V('lookafter_e') + 0.3, -3)):
    pts += [(a_ - 0.4, 0), (a_ + 0.3, dip), (e_ - 0.3, dip), (e_ + 0.3, 0)]
# the two "Is that so?" moments: the same near-silence, the same depth, the same length of fade
NEAR = []
for k, ke in (('isthat1', 'took_e'), ('isthat2', 'isthat2_e')):
    a_ = V(k) - 0.6
    e_ = starts['backs' if k == 'isthat1' else 'again2'] - 0.2
    NEAR.append((a_, e_))
    pts += [(a_ - 0.5, 0), (a_ + 0.3, -16), (e_ - 0.5, -16), (e_ + 0.2, 0)]
pts = sorted(pts)
px, py = zip(*pts)
curve = np.interp(t, px, py) + BASE
win = sec(0.05)
envv = np.sqrt(np.convolve(voice ** 2, np.ones(win) / win, 'same'))
active = (envv > 10 ** (-45 / 20)).astype(float)
g = np.zeros(N); cur = 0.0
aa, rr, step_ = 1 / (0.4 * SR), 1 / (1.2 * SR), 240
for i in range(0, N, step_):
    tgt = active[i:i + step_].max()
    cur = min(tgt, cur + aa * step_) if tgt > cur else max(tgt, cur - rr * step_)
    g[i:i + step_] = cur
curve -= 4.5 * g
fade_end = np.clip((DUR - t) / 4.0, 0, 1)
bed *= (10 ** (curve / 20) * fade_end)[:, None]

# one thin held note (E, the track's own home note), identical under both cards
def held(length):
    n = sec(length)
    tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * 329.63 * tt) + 0.18 * np.sin(2 * np.pi * 659.26 * tt) + 0.05 * np.sin(2 * np.pi * 988.9 * tt)
    x *= 1 + 0.03 * np.sin(2 * np.pi * 4.6 * tt)
    env = np.clip(tt / 0.9, 0, 1) * np.clip((length - tt) / 1.4, 0, 1)
    return np.stack([x * env, x * env], 1)


note_len = min(e - a for a, e in NEAR)
note = held(note_len)
note *= 10 ** ((VL - 27.0 - loud(note)) / 20)
for a_, e_ in NEAR:
    i = sec(a_)
    bed[i:i + len(note)] += note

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


def pitch(x, k):
    """resample to raise the pitch by factor k (shorter)"""
    idx = np.arange(0, len(x) - 1, k)
    return np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(2)], 1)


names = ('wind.ogg', 'bird.wav', 'step.ogg', 'cloth.wav', 'kneel.wav', 'potlid.ogg', 'ladle.wav', 'clay.ogg',
         'doorshut.ogg', 'dooropen.ogg', 'knock.ogg', 'trickle.wav', 'block.ogg', 'crickets.mp3', 'chime.wav', 'creak.ogg')
(wind, bird, step, cloth, kneel, potlid, ladle, clay, doorshut, dooropen, knock, trickle, block, crickets, chime,
 creak) = (load(n) for n in names)
wind = lowpass(lowpass(wind, 700), 700)          # a soft breath of wind in the pine, no whoosh
step = lowpass(step, 2400)                      # sandals on dry earth
doorshut = lowpass(doorshut, 3000)              # a light wooden sliding door, not a slam
dooropen = lowpass(dooropen, 3000)
chime = lowpass(chime, 4000)
S = {s.name: s for s in F.SCENES}


def at(scene, key, off=0.0):
    s = S[scene]
    return s.start + s.L(F.T(key)) + off


def loc(scene, u):
    return S[scene].start + u


def end_of(name):
    names_ = [s.name for s in F.SCENES]
    i = names_.index(name)
    return F.SCENES[i + 1].start if i + 1 < len(names_) else DUR


def walk(a, e, db, per=0.6):
    k = a
    while k < e - 0.1:
        put(step, k, db, fade_out=0.12)
        k += per


YARD = ('master', 'honour', 'shout', 'yours', 'listen', 'take', 'rock', 'year', 'kneel', 'ask', 'finger', 'give',
        'again', 'again2', 'evening')
# 1. wind in the pine: the bed of every temple-yard shot (alone under shots 9 and 12)
for nm in YARD:
    a_, e_ = S[nm].start, end_of(nm)
    put(loop(wind, e_ - a_ + 0.4, 1.5), a_, -40 if nm in ('listen', 'rock') else -44, fade_in=0.3, fade_out=0.4)
# 2. one small bird (shots 2, 12, 22); it is gone when the parents arrive and back when the village is
for (nm, off) in (('master', 4.6), ('rock', 1.2), ('again2', 1.0)):
    put(bird, loc(nm, off), -38, start=0.2, length=0.9, fade_in=0.05, fade_out=0.3)
# 3. footsteps: the neighbours (3, 22), the same hurried steps for the parents (7 and 17), his unhurried sandals
walk(loc('honour', 0.1), loc('honour', 0.5 + (1110 + 80) / 300), -42, per=0.6)
walk(loc('again2', 0.0), loc('again2', 0.3 + (1110 + 80) / 300), -42, per=0.6)
for nm in ('shout', 'kneel'):
    walk(loc(nm, 0.0), loc(nm, (1150 + 120) / 330), -38, per=0.4)
walk(loc('backs', 0.0), end_of('backs'), -40, per=0.75)
walk(loc('give', 1.0), loc('give', 3.4), -40, per=0.8)
# cloth on the bows; knees on earth (shot 17)
for nm, off in (('honour', (1110 + 80) / 300 + 0.8), ('again2', (1110 + 80) / 300 + 0.6)):
    put(cloth, loc(nm, off), -40, fade_out=0.2)
put(kneel, at('kneel', 'bowed', 0.25), -38, fade_out=0.2)
put(cloth, loc('give', S['give'].L(F.T('lifted_e')) - 0.9), -40, fade_out=0.2)
# 4. the stall: a pot lid and the ladle on clay (shot 4), thinning out on the news; one clay knock (shot 5)
put(potlid, loc('stall', 4.2), -40, fade_out=0.1)
put(ladle, loc('stall', 5.4), -42, fade_out=0.2)
put(ladle, at('stall', 'daughter', 0.8), -44, fade_out=0.2)
put(clay, at('who', 'furious', 0.1), -38, fade_out=0.15)
# 5. a sliding door shut once (shot 11); in the mornings a knuckle on wood twice, a door opening a little (shot 13)
put(doorshut, loc('backs', (1760 - 1060) / 175 + 0.3), -38, fade_out=0.1)
put(knock, loc('doors', 0.3), -38, fade_out=0.08)
put(knock, loc('doors', 0.55), -39, fade_out=0.08)
put(dooropen, loc('doors', 2.6), -40, fade_out=0.15)
# 6. milk poured into the jug: one short soft trickle
put(trickle, loc('doors', 3.5), -42, start=3.0, length=1.1, fade_in=0.15, fade_out=0.4)
# 8. one soft wooden temple block on the first stroke of the hook; evening crickets under the last shot
put(block, loc('hook', 0.02), -34, fade_out=0.2)
put(loop(crickets, end_of('evening') - S['evening'].start + 3.0, 2.0), S['evening'].start, -42, fade_in=1.5, fade_out=3.0)
# four light rising chime notes for the season turns (shot 14)
ty = at('year', 'year')
for j, k in enumerate((1.0, 1.122, 1.26, 1.335)):
    put(pitch(chime, k), ty + 1.05 * j, -44, length=1.0, fade_out=0.6)
# the fish seller's pole basket, creaking far off (shot 16)
put(lowpass(creak, 1500), at('truth', 'fish', 0.5), -44, fade_out=0.2)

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
