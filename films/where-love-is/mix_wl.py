"""usage: mix_og.py narr.wav music.mp3|wav sfx_dir out.wav
Only a Guest: voice on the film timeline (with its silent holds) + "Nu Flute" (Kevin MacLeod, CC BY 4.0)
in three runs (night, hall, orchard) + real CC0 / public-domain effects -> out.wav (48 kHz stereo float, -16 LUFS)."""
import os, sys, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pl

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import film_wl as F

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

# ---------- music: one run from the hook to the end card
m = read48(MUSIC, 2)
ML = loud(m)
# "Nu Flute" runs 1:23 and the film about 3:40: the track starts again from its first note at each of the story's
# three places (the palace at night, the great hall by day, the orchard years later), with a soft overlap at each turn.
# A section longer than the track loops it with a long crossfade.
XF_LOOP = 4.0
if len(m) / SR < DUR:
    k, c = sec(XF_LOOP), 0
    ramp = np.linspace(0, 1, k)[:, None]
    long_m = m.copy()
    while len(long_m) / SR < DUR + 5:
        nxt = m.copy()
        long_m[-k:] = long_m[-k:] * (1 - ramp) + nxt[:k] * ramp
        long_m = np.vstack([long_m, nxt[k:]])
    m = long_m
starts = {s.name: s.start for s in F.SCENES}
T_HALL, T_ORCH = starts['walkin'], starts['road']
runs = [(0.6, T_HALL + 1.5, 0, 2.0, 2.0), (T_HALL - 0.5, T_ORCH + 1.5, 0, 2.5, 2.0), (T_ORCH - 0.5, DUR, 0, 2.5, 0.0)]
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


pts = [(0.0, -60), (1.2, 0)] + H('prove', 'longago', 3) + H('rest', 'night', 1) + H('awake', 'nextday', 2) + \
      H('verystill', 'soon', 0) + H('life', 'years', 2) + H('wasking', 'easy', 1) + \
      [(V('guest_e') + 0.1, 0), (V('guest_e') + 0.6, 3), (DUR, 3)]
# the flute ducks further under the long dialogue runs (plan section 10: shots 9 to 13 and 18 to 20)
for (a_, e_) in ((V('want'), V('what_e')), (V('brought'), V('taste_e'))):
    pts += [(a_ - 0.5, 0), (a_, -3), (e_, -3), (e_ + 0.5, 0)]
# three near-silences: card 1 (golden bed), "Gone", card 3 (not to taste)
for (a_, e_, dip) in ((V('goldbed_e'), V('away') - 0.3, -8), (V('gone') - 0.3, V('people') - 0.3, -10),
                      (V('taste_e'), V('stared') - 0.3, -8)):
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


names = ('roofstep.ogg', 'step.ogg', 'staff.ogg', 'crickets.mp3', 'birds.ogg', 'bundle.wav', 'clink.wav',
         'snap.ogg', 'split.wav')
roofstep, step, staff, crickets, birds, bundle, clink, snap, split = (load(n) for n in names)
roofstep = lowpass(lowpass(roofstep, 380), 380)   # heavy steps heard from below, through the ceiling: dull, no boom
step = lowpass(step, 2600)                         # bare feet on stone
staff = lowpass(staff, 2800)                       # the wooden staff's tip on stone
clink = lowpass(clink, 5000)                       # a small clean clink, no ring-out (cut short below)
snap = snap[:sec(0.16)]                            # the first crack only: a small dry twig snap
S = {s.name: s for s in F.SCENES}


def at(scene, key, off=0.0):
    s = S[scene]
    return s.start + s.L(F.T(key)) + off


def loc(scene, u):
    """video time of scene-local time u"""
    return S[scene].start + u


def end_of(name):
    names_ = [s.name for s in F.SCENES]
    i = names_.index(name)
    return F.SCENES[i + 1].start if i + 1 < len(names_) else DUR


def walk(a, e, db, staff_db=None, per=0.7):
    """steps every `per` s (the drawn gait has two steps a period of 1.4 s); with the staff on every other step"""
    k, i = a, 0
    while k < e - 0.1:
        put(step, k, db, fade_out=0.15)
        if staff_db is not None and i % 2 == 0:
            put(staff, k + 0.12, staff_db, fade_out=0.12)
        k += per
        i += 1


def roof_steps(times, db=-30):
    for j, tt in enumerate(times):
        put(roofstep, tt, db - (j % 2), fade_out=0.25)


# 2. night crickets, far, under the whole palace night (shots 2 to 7); the same recording, near, at the orchard dusk
put(loop(crickets, end_of('dawn') - S['norest'].start, 2.0), S['norest'].start, -42, fade_in=2.0, fade_out=2.0)
put(loop(crickets, DUR - S['sleep'].start, 2.0), S['sleep'].start, -36, fade_in=2.0, fade_out=3.0)
# 1. the roof steps: four one way, four back (each one lands with its dust tick from the ceiling)
ts, tb = S['steps'].L(F.T('steps')) - 0.6, S['steps'].L(F.T('back'))
roof_steps([loc('steps', ts + 0.5 * i) for i in range(4)] + [loc('steps', tb + 0.5 * i) for i in range(4)])
# shot 4: the walker on the roof until "A friend"
t_f = S['roof'].L(F.T('friend'))
roof_steps([loc('roof', 0.2 + 0.7 * i) for i in range(int((t_f - 0.2) / 0.7))], -34)
# shot 7: the footsteps go away (three ticks, then fading off the roof)
ta = S['dawn'].L(F.T('away'))
roof_steps([loc('dawn', ta + 0.45 * i) for i in range(3)] + [loc('dawn', ta + 1.35 + 0.7 * i) for i in range(3)], -33)
# 6. one early bird as the window pales (end of shot 7)
put(birds, at('dawn', 'awake_e', 0.3), -40, start=2.0, length=1.6, fade_in=0.2, fade_out=0.6)
# 3. the traveller walks into the hall with his staff, and sets his bundle down
t_in = S['walkin'].L(F.T('traveller')) - 0.2
walk(loc('walkin', t_in), loc('walkin', t_in + (780 - 200) / 170), -36, -38)
put(bundle, at('inn', 'want', -0.4), -36, fade_out=0.2)
# shot 14: he walks out the same way
t_out = S['out'].L(F.T('turned')) + 0.2
walk(loc('out', t_out), min(end_of('out'), loc('out', t_out + (780 - 200) / 160)), -37, -39)
# 5. shot 15: the crown set on the throne, then the king walks out on bare feet, no staff
t_c = S['crown'].L(F.T('crown'))
put(clink, loc('crown', t_c + 0.8), -34, length=0.22, fade_out=0.12)
walk(loc('crown', t_c + 1.2), min(end_of('crown'), loc('crown', t_c + 1.2 + (1360 - 300) / 210)), -37)
# 6. the orchard: open-air birds (shots 17 to 21), never in the near-silence of card 3
t_card = at('sour', 'taste_e', 0.2)
put(loop(birds, t_card - S['orchard'].start, 2.0), S['orchard'].start, -38, fade_in=1.5, fade_out=1.2)
put(loop(birds, end_of('sour') - at('sour', 'stared'), 2.0), at('sour', 'stared', -0.2), -39, fade_in=1.2, fade_out=1.5)
# 7. fruit picked twice (a dry snap each), and the split of the first fruit
for k_ in ('brought', 'another'):
    put(snap, at('sour', k_, 0.55), -36, fade_out=0.05)
put(split, at('sour', 'sour', -0.1), -37, fade_out=0.1)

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
