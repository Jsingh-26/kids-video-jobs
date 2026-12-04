"""usage: mix_ag.py narr.wav music.mp3|wav sfx_dir out.wav
Angulimala: voice on the film timeline (with its silent holds) + "Meditation Impromptu 02" (Kevin MacLeod, CC BY 4.0)
in one run + real CC0 / public-domain effects -> out.wav (48 kHz stereo float, -16 LUFS)."""
import os, sys, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pl

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import film_ag as F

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
runs = [(0.6, DUR, 0, 2.0, 0.0)]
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


pts = [(0.0, -60), (1.2, 0)] + H('never', 'longago', 3) + H('noone', 'morning1', 1) + H('stop', 'kept', 0) + \
      H('running', 'fell', 1) + H('never2', 'followed', 2) + H('hisdid', 'village', 0) + H('forgive', 'bear', 1) + \
      H('nowstop', 'next', 2) + H('didnot', 'moment', 1) + \
      [(V('stay_e') + 0.1, 0), (V('stay_e') + 0.6, 3), (DUR, 3)]
# three near-silences: card 2, the stones, the door. The music thins to almost nothing there.
for (a_, e_) in ((V('nowyou_e') - 0.2, V('youare') - 0.3), (V('stones'), V('hurt') - 0.4), (V('didnot_e'), V('moment') - 0.3)):
    pts += [(a_ - 0.4, 0), (a_ + 0.3, -7), (e_ - 0.3, -7), (e_ + 0.3, 0)]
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


names = ('birds.ogg', 'gravel.ogg', 'wind.ogg', 'run.mp3', 'thud.ogg', 'stone.ogg', 'crack.ogg', 'door.ogg', 'creak.ogg',
         'crickets.mp3')
birds, gravel, wind, run, thud, stone, crack, door, creak, crickets = (load(n) for n in names)
thud = lowpass(thud, 700)             # iron on earth and grass: a dull thud, no ring
stone = lowpass(stone, 1600)
run_fast = run


def walk(a, e, db):
    """THE walk: the same recording at the same tempo for the Buddha and, later, for Angulimala"""
    if e - a > 0.3:
        put(loop(gravel, e - a, 0.4), a, db, fade_in=0.3, fade_out=0.6)


def running(a, e, db):
    if e - a > 0.3:
        put(loop(run_fast, e - a, 0.3), a, db, fade_in=0.15, fade_out=0.25)


S = {s.name: s for s in F.SCENES}
# hook: the even walk against the running feet, both quiet
walk(V('hook') - 0.1, S['edge'].start, -36)
running(V('hook') + 0.1, S['edge'].start, -36)
# the forest edge: open-air birds and a light wind
put(loop(birds, S['deep'].start - S['edge'].start + 0.3, 2.0), S['edge'].start, -36, fade_in=1.5, fade_out=0.3)
put(loop(birds, S['sees'].start - S['comes'].start + 0.3, 2.0), S['comes'].start, -37, fade_in=0.8, fade_out=0.3)
# the deep forest: birdsong stops; low wind in leaves only, from the bandit's road to the dropped sword
put(loop(wind, S['comes'].start - S['deep'].start + 0.2, 1.5), S['deep'].start, -33, fade_in=1.0, fade_out=0.3)
put(loop(wind, S['sword'].start - S['sees'].start + 0.2, 1.5), S['sees'].start, -34, fade_in=1.0, fade_out=0.4)
# the monk comes walking: the walk motif, clearly heard
walk(V('morning1') - 0.1, S['farmers'].start, -31)
walk(V('walkedon'), S['sees'].start, -31)
# he takes his sword and runs: running feet through the chase, dead stop on "stood still"
t_stop = S['stop'].start + S['stop'].L(F.T('atlast')) + 0.5
running(V('ran'), S['feet'].start, -31)
running(S['chase2'].start, t_stop, -30)
walk(S['chase1'].start, S['face'].start - 0.2, -33)
walk(S['feet'].start, S['chase2'].start, -29)        # the feet close-up: only the walk motif and a little wind
# the walk slows and ends on card 2; then near silence
# the sword falls: one dull thud on earth
put(thud, S['sword'].start + S['sword'].L(F.T('fell')) + 0.85, -26, fade_out=0.6)
# out of the forest: birdsong returns, two sets of footsteps in one tempo
put(loop(birds, S['bowl'].start - S['follow'].start + 0.2, 2.0), S['follow'].start, -36, fade_in=1.2, fade_out=0.5)
walk(S['follow'].start, S['bowl'].start, -32)
# the village: he walks in; four door thuds; stones landing, few and light; one clay crack
walk(S['village'].start, V('knew') - 0.2, -32)
for j in range(4):
    put(door, V('doors') + 0.25 * j + 0.15, -30 - 2 * j, fade_out=0.3)
for i in range(11):
    put(stone, V('stones') + 0.2 + 0.16 * i, -36 - 3 * (i % 3), fade_out=0.25, length=0.35)
put(crack, V('stones') + 0.2 + 0.16 * 5 + 0.1, -33, fade_out=0.5)
# evening under the tree: soft insects, his slow steps
put(loop(crickets, S['again'].start - S['return'].start + 0.3, 1.5), S['return'].start, -38, fade_in=1.5, fade_out=1.0)
walk(S['return'].start + 0.2, S['return'].start + S['return'].L(F.T('hurt')) + 3.2, -34)
# the same village again: the same walk; one small wooden creak when the door opens
walk(S['again'].start, V('didnot_e'), -31)
put(creak, V('didnot_e') + 0.7, -34, fade_out=0.4)
# the road alive: birds among the trees for the first time; the walk far away
put(loop(birds, S['end'].start - S['alive'].start + 1.0, 2.0), S['alive'].start, -35, fade_in=1.5, fade_out=2.0)
walk(S['alive'].start + 1.0, S['end'].start, -40)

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
