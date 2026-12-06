"""usage: mix_mm.py narr.wav music.mp3|wav sfx_dir out.wav
The Old Man Who Moved Mountains: voice on the film timeline (with its silent holds) + "Ishikari Lore" (Kevin MacLeod,
CC BY 4.0) in two runs (from the title; then again from its first note when the spirit reaches Heaven), ducked under
the voice, near-silent under the three cards and after "had no answer", + one held note under the line of future
carriers, one soft chord when the light brightens + real CC0 / public-domain effects -> out.wav (48 kHz stereo, -16 LUFS)."""
import os, sys, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pl

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import film_mm as F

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

# ---------- music: "Ishikari Lore" runs 2:44 and the film about 3:50, so it starts again from its first note when the
# spirit reaches Heaven (shot 18), with a soft overlap; it comes in after the hook's line, under the title
m = read48(MUSIC, 2)
ML = loud(m)
S = {s.name: s for s in F.SCENES}
starts = {s.name: s.start for s in F.SCENES}


def at(scene, key, off=0.0):
    s = S[scene]
    return s.start + s.L(F.T(key)) + off


def loc(scene, u):
    return S[scene].start + u


def end_of(name):
    names_ = [s.name for s in F.SCENES]
    i = names_.index(name)
    return F.SCENES[i + 1].start if i + 1 < len(names_) else DUR


T_IN = V('carry_e') + 0.2
T_HEAVEN = starts['heaven']
runs = [(T_IN, T_HEAVEN + 1.5, 0, 2.5, 2.5), (T_HEAVEN - 0.6, DUR, 0, 2.5, 0.0)]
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
pts = [(0.0, 0), (DUR, 0)]
# shots 14 to 16 (the answer, the silence): a little further down
pts += [(starts['gone'] - 0.5, 0), (starts['gone'] + 0.5, -3), (starts['spirit'] - 0.5, -3), (starts['spirit'] + 0.5, 0)]
# four near-silences: card 1, card 2, after "had no answer", card 3 (each in the hold after its sentence)
NEAR = []
for key, hold in (('began', 2.0), ('notgrow', 2.5), ('noanswer', 1.5), ('notstop', 3.5)):
    a_ = V(key + '_e') - 0.2
    e_ = a_ + hold + 0.3
    NEAR.append((a_, e_))
    pts += [(a_ - 0.5, -3 if key in ('notgrow', 'noanswer') else 0), (a_ + 0.3, -12), (e_ - 0.3, -12), (e_ + 0.6, -3 if key in ('notgrow', 'noanswer') else 0)]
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


def held(length, freqs=(329.63,), amps=(1.0,)):
    n = sec(length)
    tt = np.arange(n) / SR
    x = np.zeros(n)
    for f_, a_ in zip(freqs, amps):
        x += a_ * (np.sin(2 * np.pi * f_ * tt) + 0.18 * np.sin(2 * np.pi * 2 * f_ * tt) + 0.05 * np.sin(2 * np.pi * 3 * f_ * tt))
    x *= 1 + 0.03 * np.sin(2 * np.pi * 4.6 * tt)
    env = np.clip(tt / 0.9, 0, 1) * np.clip((length - tt) / 1.4, 0, 1)
    return np.stack([x * env, x * env], 1)


# one thin held note under the line of future carriers (shot 14), and one soft chord as the light brightens (shot 18)
a_ = at('gone', 'theyhave', -0.2)
note = held(at('gone', 'onandon_e', 0.6) - a_)
note *= 10 ** ((VL - 28.0 - loud(note)) / 20)
bed[sec(a_):sec(a_) + len(note)] += note[: N - sec(a_)]
a_ = at('giants', 'heaven', 0.4)
chord = held(3.2, (261.63, 329.63, 392.0), (0.6, 0.5, 0.4))
chord *= 10 ** ((VL - 26.0 - loud(chord)) / 20)
bed[sec(a_):sec(a_) + len(chord)] += chord[: N - sec(a_)]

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


def put(x, at_, rel_db, fade_in=0.0, fade_out=0.0, length=None, start=0.0):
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
    i = sec(at_)
    if i < 0:
        x = x[-i:]; i = 0
    k = max(0, min(len(x), N - i))
    fx[i:i + k] += x[:k]


def pitch(x, k):
    """resample to raise the pitch by factor k (shorter)"""
    idx = np.arange(0, len(x) - 1, k)
    return np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(2)], 1)


names = ('wind.ogg', 'stone.ogg', 'step.ogg', 'gravel.ogg', 'ladle.wav', 'run.mp3', 'lap.ogg', 'dip.ogg', 'bird.wav',
         'birds.ogg', 'dooropen.ogg', 'block.ogg', 'thud.ogg')
(wind, stone, step, gravel, ladle, run, lap, dip, bird, birds, dooropen, block, thud) = (load(n) for n in names)
wind = lowpass(lowpass(wind, 700), 700)           # cold still air: a soft breath, no whoosh
step = lowpass(step, 1800)                       # straw sandals on frozen ground
gravel = lowpass(gravel, 2600)
run = lowpass(run, 2400)
thud = lowpass(lowpass(thud, 160), 160)          # the giants' footfalls: felt more than heard
dooropen = lowpass(dooropen, 3000)
stone_s = lowpass(stone, 5000)


def walk(a, e, db, per=0.6, x=None):
    k = a
    while k < e - 0.1:
        put(x if x is not None else step, k, db, fade_out=0.12)
        k += per


A_WINTER = ('hook', 'longago', 'way', 'door', 'morning', 'level')
B_SHOTS = ('diggings', 'began', 'broke', 'river', 'fool', 'down', 'gone', 'grow', 'none', 'spirit')
# 1. wind: cold still air at the house, wind high on the peaks in shot 2, the diggings' open air
for nm in A_WINTER + B_SHOTS:
    a_, e_ = S[nm].start, end_of(nm)
    db = -38 if nm == 'longago' else (-44 if nm in A_WINTER else -45)
    put(loop(wind, e_ - a_ + 0.4, 1.5), a_, db, fade_in=0.3, fade_out=0.4)
# 2. the hook: one small stone clicking into the basket as he lifts it
put(stone_s, at('hook', 'basket1', 0.75), -36, fade_out=0.1)
# 3. footsteps on frozen ground, the long way around (shot 3)
walk(at('way', 'togo', 0.1), end_of('way'), -40, per=0.58)
# 4. the ladle on the bowl, once, on her question (shot 6)
put(ladle, at('level', 'where', 0.9), -38, fade_out=0.2)
# 5. the hammer: one clean tap and the stone landing (shot 8); far-apart taps (shot 9); taps start again (shot 16)
put(stone, at('began', 'began', 0.6), -33, fade_out=0.1)
put(pitch(stone_s, 0.8), at('began', 'began', 0.95), -40, fade_out=0.1)
s9, e9 = S['broke'].start, end_of('broke')
k = s9 + 0.88
while k < e9 - 0.2:
    put(stone, k, -40, fade_out=0.1)
    k += 1.6
te = at('none', 'noanswer_e')
put(stone, te + 1.0, -41, fade_out=0.1)
put(stone, te + 2.6, -41, fade_out=0.1)
# 6. small running feet (shots 9, 22); the clean cloth shoes on gravel (shot 11)
put(run, at('broke', 'neighbour', -0.1), -42, length=1.5, fade_out=0.3)
put(run, at('begun', 'neverfeared', 0.0), -42, length=1.6, fade_out=0.3)
walk(at('river', 'river', 0.9), at('river', 'came'), -44, per=0.62, x=gravel[:sec(0.35)])
# 7. the sea: footsteps, then small waves and stones dropping into the water (shot 10)
walk(S['sea'].start + 0.3, end_of('sea') - 1.5, -46, per=0.45)
put(loop(lap, end_of('sea') - at('sea', 'journey') + 0.5, 1.0), at('sea', 'journey'), -44, fade_in=1.0, fade_out=0.8)
for j in range(5):
    put(dip, at('sea', 'summer_e', -0.4 + 0.25 * j), -44, length=0.5, fade_out=0.2)
# 8. the basket settling on gravel (shot 13)
put(lowpass(stone, 2000), at('down', 'putdown', 1.2), -40, fade_out=0.15)
# 9. the spirit: a tiny scrabble of pebbles, one soft comic wooden "tok" on the jump (shot 17)
tj = at('spirit', 'never', 0.9)
put(block, tj, -36, fade_out=0.15)
for j in range(6):
    put(pitch(stone_s, 1.6 + 0.1 * j), tj + 0.3 + 0.12 * j, -46, fade_out=0.05)
put(stone, at('spirit', 'never', 0.6), -40, fade_out=0.1)
# 10. the giants: two deep, soft, slow footfalls as they walk off (shot 18)
tc = at('giants', 'carried', 0.2)
put(thud, tc + 0.4, -34, fade_out=0.4)
put(thud, tc + 2.0, -36, fade_out=0.4)
# 11. dawn: one bird (shot 19); the door, wooden and soft, and birds (shot 20 on)
put(bird, S['dawn'].start + 0.3, -38, start=0.2, length=0.9, fade_in=0.05, fade_out=0.3)
put(dooropen, at('next', 'opened', -0.1), -38, fade_out=0.2)
put(loop(birds, DUR - S['next'].start, 2.0), S['next'].start, -46, fade_in=1.5, fade_out=3.0)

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
