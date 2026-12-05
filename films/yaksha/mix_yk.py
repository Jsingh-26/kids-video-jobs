"""usage: mix_yk.py narr.wav music.mp3|wav sfx_dir out.wav
Which Brother Would You Save?: voice on the film timeline (with its silent holds) + "Dhaka" (Kevin MacLeod,
CC BY 4.0) in one run from the hook, ducked well under the voice and further under the riddles and the choice,
with three near-silences (card 1 and the long silence, card 2, card 3) + real CC0 effects -> out.wav (48 kHz, -16 LUFS)."""
import os, sys, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pl

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import film_yk as F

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

# ---------- music: one run from the hook to the end card ("Dhaka" runs 4:08, the film about 3:53: no loop)
m = read48(MUSIC, 2)
ML = loud(m)
starts = {s.name: s.start for s in F.SCENES}
a0 = starts['hook'] + 0.4
n = N - sec(a0)
seg = m[:n].copy()
if len(seg) < n:
    seg = np.vstack([seg, np.zeros((n - len(seg), 2))])
bed = np.zeros((N, 2))
tt = np.arange(n) / SR
bed[sec(a0):] = seg * (np.clip(tt / 3.0, 0, 1) ** 2)[:, None]

BASE = (VL - 15.0) - ML            # bed about 15 dB under the voice where nobody speaks
def H(k, nxt, up=3):
    return [(V(k + '_e') + 0.1, 0), (V(k + '_e') + 0.6, up), (V(nxt) - 0.6, up), (V(nxt) - 0.1, 0)]


pts = [(0.0, -60), (1.2, 0)] + H('choose', 'longago', 3) + H('eachdrank', 'last', 1) + H('woke', 'where', 2) + \
      H('dharma', 'riddles', 1) + [(V('lastq_e') + 0.1, 0), (V('lastq_e') + 0.6, 3), (DUR, 3)]
# duck further under the riddles and the choice (plan section 10: shots 8 to 13 and 16 to 19)
for (a_, e_) in ((V('ask'), V('everyday')), (V('nakq'), V('allfour_e'))):
    pts += [(a_ - 0.5, 0), (a_, -3), (e_, -3), (e_ + 0.5, 0)]
# near-silences: card 1 and the long silence after "The crane was silent", card 2 (music to nothing), card 3
for (a_, e_, dip) in ((V('everyday') + 0.3, V('answered') - 0.3, -10), (V('letnak') - 0.2, V('nakq') - 0.3, -30),
                      (V('fair_e'), V('woke') - 0.3, -7)):
    pts += [(a_ - 0.4, 0), (a_ + 0.3, dip), (e_ - 0.3, dip), (e_ + 0.3, 0)]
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


names = ('lap.ogg', 'dip.ogg', 'step.ogg', 'run.mp3', 'thud.ogg', 'staff.ogg', 'wind.ogg', 'birds.ogg', 'insects.mp3')
lap, dip, step, run, thud, staff, wind, birds, insects = (load(n) for n in names)
note = lowpass(lowpass(dip, 500), 500)            # the voice's water note: one soft, low, round drop in deep water
scoop = lowpass(dip, 3000)[:sec(0.5)]               # a cupped handful of water
step = lowpass(step, 1800)                          # bare feet on grass
run = lowpass(run, 2200)
staff = lowpass(staff, 1600)                        # a staff tapped into soft earth
thud = lowpass(thud, 900)                           # the mace set down on grass
insects = lowpass(insects, 7000)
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


def walk(a, e, db, per=0.6, snd=None):
    k = a
    while k < e - 0.1:
        put(snd if snd is not None else step, k, db, fade_out=0.15, length=0.4)
        k += per


def notes(t0, db=-34, n=1, gap=0.35):
    for j in range(n):
        put(note, t0 + j * gap, db - 2 * j, fade_out=0.3, length=1.2)


lake = [s.name for s in F.SCENES if s.name not in ('glow', 'camp', 'nowater', 'wind', 'earth', 'endcard')]
# 1. the lake lapping: the bed of every lake shot, very low; out for a beat when a brother falls still and under the cards
for name in lake:
    a, e = S[name].start, end_of(name)
    put(loop(lap, e - a, 1.0), a, -44, fade_in=0.4, fade_out=0.4)
# 2. dry insects of the hot forest, far and soft (shots 2, 3), fading as the lake comes into view
put(loop(insects, end_of('nowater') - S['camp'].start + 1.5, 2.0), S['camp'].start, -46, fade_in=2.0, fade_out=2.0)
put(loop(insects, 2.0, 0.5), at('nowater', 'burning', 0.2), -44, fade_in=0.4, fade_out=1.2)
# 3. bare feet: on dry leaves going away (shot 3); Nakula hurrying down (shot 4); three arrivals (shot 6); Yudhishthira (7, 16)
ta = S['nowater'].L(F.T('ahead'))
walk(loc('nowater', ta + 0.6), end_of('nowater') - 0.2, -42, 0.45)
s4 = S['lake4']
walk(loc('lake4', s4.path_t + 1.15), at('lake4', 'bent', -0.2), -42, 0.32, snd=run)
s6 = S['more']
to6, td6, tl6 = s6.L(F.T('onebyone')), s6.L(F.T('eachdrank')), s6.L(F.T('last')) - 0.4
walk(loc('more', to6 + 0.6), at('more', 'eachsaw', 0.2), -42, 0.55)
span = (tl6 - (td6 + 0.4)) / 2
for j in range(2):
    b0 = td6 + 0.4 + j * span
    walk(loc('more', b0), loc('more', b0 + span * 0.5), -42, 0.45)
put(thud, loc('more', td6 + 0.4 + span + span * 0.62), -36, fade_out=0.2)
walk(at('eldest', 'last', -0.2), at('eldest', 'throat', -0.1), -40, 0.75)
walk(at('letnak', 'letnak', -1.7), at('letnak', 'letnak', 0.1), -40, 0.6)
# 4. the voice's water note with each set of rings: lighter in shot 17, fuller in shot 19
for sc, k in (('lake4', 'voice'), ('lake4', 'mine'), ('lake4', 'answer'), ('more', 'eachheard'), ('eldest', 'throat'),
              ('wonder', 'wonder'), ('answered', 'answered'), ('answered', 'chooseone')):
    notes(at(sc, k, 0.3), -34)
for k in ('nakq', 'strong', 'archer'):
    put(lowpass(dip, 1200), at('nakq', k, 0.1), -38, fade_out=0.3, length=0.8)
notes(at('fair', 'allfour', 0.3), -31)
# 5. a cupped handful scooped (shots 5, 6, 22)
put(scoop, at('crane5', 'drank', 0.2), -38, fade_out=0.2)
put(scoop, loc('more', s6.L(F.T('eachdrank')) + 0.1), -39, fade_out=0.2)
for j in range(3):
    put(scoop, at('end', 'riddles', 0.4 + 1.3 * j), -40 - j, fade_out=0.2)
# 6. a staff tapped into soft earth (shot 8)
put(staff, at('ask', 'ask', 0.1), -36, fade_out=0.15)
# 7. light wind for the wind riddle (shot 9), grass stirring (shot 10)
put(wind, at('wind', 'wind', 0.0), -36, fade_in=0.4, fade_out=1.0, length=2.4)
put(wind, at('grass', 'grass', 0.0), -44, fade_in=0.5, fade_out=1.0, length=2.6, start=3.0)
# 8. evening birds, a few gentle calls (shots 20 to 22)
put(loop(birds, DUR - S['woke'].start, 2.0), S['woke'].start, -42, fade_in=2.5, fade_out=3.0)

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
