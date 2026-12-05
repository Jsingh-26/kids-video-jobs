"""usage: mix_wl.py narr.wav music.mp3|wav sfx_dir out.wav
Where Love Is: voice on the film timeline (with its silent holds) + "Fresh Air" (Kevin MacLeod, CC BY 4.0) in one run
from the title on + quiet CC0 / public-domain effects and a few soft sounds made here in code (the shovel's scrape,
the kettle's note, the three warm notes) -> out.wav (48 kHz stereo float, -16 LUFS)."""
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

# ---------- music: one run from the title (after the hook's line) to the end card; "Fresh Air" runs 4:54, no loop
m = read48(MUSIC, 2)
ML = loud(m)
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


a0 = at('hook', 'wrong_e', 0.15)
n = N - sec(a0)
seg_ = m[:n].copy()
if len(seg_) < n:
    seg_ = np.vstack([seg_, np.zeros((n - len(seg_), 2))])
bed = np.zeros((N, 2))
tt = np.arange(n) / SR
bed[sec(a0):] = seg_ * (np.clip(tt / 2.5, 0, 1) ** 2)[:, None]

BASE = (VL - 14.0) - ML            # bed about 14 dB under the voice where nobody speaks
pts = [(0.0, 0), (DUR, 0)]
# under the long runs of talk at the window and in the street (plan: duck further in shots 8 to 14)
for (a_, e_) in ((S['soldier'].start, end_of('together')),):
    pts += [(a_ - 0.5, 0), (a_, -2.5), (e_ - 1.0, -2.5), (e_, 0)]
# four near-silences: card 1 (the voice), card 2 (the question), the empty street, the line from the page
for (a_, e_, dip) in ((at('voice', 'voice'), end_of('voice') - 0.2, -9), (at('letgo', 'restofus_e'), end_of('letgo') - 0.2, -9),
                      (at('evening', 'noone_e'), end_of('evening') - 0.2, -9), (at('page', 'stranger') - 0.3, end_of('page') - 0.2, -10)):
    pts += [(a_ - 0.4, 0), (a_ + 0.3, dip), (e_ - 0.3, dip), (e_ + 0.3, 0)]
# shot 21: the music comes back, warm and full; and resolves under the last window
pts += [(S['three'].start + 0.4, 0), (S['three'].start + 2.0, 3.0), (DUR, 3.0)]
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

# ---------- effects (CC0 / public domain, see CREDITS.md; three made here in code)
fx = np.zeros((N, 2))


def load(name):
    return read48(os.path.join(SFX, name), 2)


def lowpass(x, fc):
    from scipy.signal import lfilter
    a = np.exp(-2 * np.pi * fc / SR)
    return np.stack([lfilter([1 - a], [1, -a], x[:, c]) for c in range(x.shape[1])], 1)


def highpass(x, fc):
    return x - lowpass(x, fc)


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
    k = max(0, min(n, N - i))
    fx[i:i + k] += x[:k]


def bed_between(x, a, e, db, fi=1.5, fo=1.5):
    if e - a > 0.5:
        put(loop(x, e - a, 1.5), a, db, fade_in=fi, fade_out=fo)


rng = np.random.default_rng(3)


def scrape(dur=0.7):
    """a wooden shovel scraping packed snow: soft band-passed noise, swelling and dying (made here)"""
    n = sec(dur)
    x = rng.normal(0, 1, (n, 2))
    x = lowpass(highpass(x, 500), 2400)
    env = np.sin(np.linspace(0, np.pi, n)) ** 1.5 * (1 + 0.3 * np.sin(np.linspace(0, 40, n)))
    return x * env[:, None]


def note(f0, dur=3.2):
    """one soft low warm note, piano-like: a few harmonics with a gentle attack and a long decay (made here)"""
    tt = np.arange(sec(dur)) / SR
    y = sum((0.6 ** k) * np.sin(2 * np.pi * f0 * (k + 1) * tt) for k in range(4))
    y *= np.clip(tt / 0.03, 0, 1) * np.exp(-tt / 1.1)
    return np.c_[y, y]


def kettle(dur=3.0):
    """a kettle just beginning to sing: a faint breathy high tone, rising in (made here)"""
    tt = np.arange(sec(dur)) / SR
    y = np.sin(2 * np.pi * (1850 + 30 * np.sin(2 * np.pi * 0.7 * tt)) * tt) * 0.4 + rng.normal(0, 0.25, len(tt))
    y = y * np.clip(tt / (dur * 0.7), 0, 1) * np.clip((dur - tt) / 0.6, 0, 1)
    x = np.c_[y, y]
    return lowpass(highpass(x, 1200), 4000)


names = ('wind.wav', 'snow.ogg', 'fire.wav', 'door_open.ogg', 'door_close.ogg', 'tap.wav', 'hammer.ogg', 'pour.ogg',
         'dishes.ogg', 'paper.ogg')
wind, snow, fire, dopen, dclose, tap, hammer, pour, dishes, paper = (load(nm) for nm in names)
wind = lowpass(wind, 900)
snow = lowpass(snow, 2200)                 # gravel heard soft and close: packed snow
fire = lowpass(fire, 3000)
tap = lowpass(tap, 4000)
hammer = lowpass(hammer, 3500)


def steps(a, e, db, per=0.55, n=None):
    k, i = a, 0
    L = sec(0.32)
    while k < e - 0.1 and (n is None or i < n):
        s0 = int(rng.uniform(0, max(1, len(snow) - L - 1)))
        put(snow[s0:s0 + L], k, db - (i % 2), fade_in=0.02, fade_out=0.12)
        k += per
        i += 1


# 7. the stove: a low bed under every indoor shot (not under card 1 or the line from the page)
for nm in ('room', 'through', 'old', 'dawn', 'soldier', 'tea', 'coat', 'evening', 'lit', 'corner1', 'corner2',
           'corner3', 'three', 'infront'):
    bed_between(fire, S[nm].start, end_of(nm), -40 if nm not in ('tea', 'coat') else -37, 0.8, 0.8)
put(loop(fire, at('voice', 'voice') - S['voice'].start, 1.0), S['voice'].start, -41, fade_in=0.5, fade_out=1.0)
put(loop(fire, at('page', 'stranger', -0.6) - S['page'].start, 1.0), S['page'].start, -41, fade_in=0.5, fade_out=0.8)
# 1. winter wind: the street, faint indoors
for nm, db in (('street', -36), ('mother', -33), ('apple', -37), ('letgo', -44), ('together', -38), ('evening', -42),
               ('old', -44)):
    bed_between(wind, S[nm].start, end_of(nm), db)
# 2. footsteps on packed snow
steps(at('hook', 'visitor', -0.4), at('hook', 'visitor', 1.0), -36, n=2)
steps(at('hook', 'wrong', -1.4), at('hook', 'wrong'), -37, per=0.6, n=2)
tt_ = at('through', 'through', -0.2)
steps(tt_, tt_ + 1.2, -38, per=0.5)
steps(tt_ + 1.2, tt_ + 2.2, -40, per=0.3)
steps(at('through', 'passing', -1.2), at('through', 'passing', 0.6), -37, per=0.9)
steps(loc('soldier', 0.2), at('soldier', 'tired'), -38, per=0.83)
th = at('apple', 'hurried')
steps(th + 0.6, th + 1.8, -38, per=0.4)
steps(at('apple', 'shout', 0.1), at('apple', 'shout', 0.9), -39, per=0.25)
steps(at('together', 'together'), end_of('together'), -39, per=0.5)
steps(at('together', 'together', 0.2), end_of('together'), -41, per=0.4)
ti = at('infront', 'infront', -0.4)
for k_ in range(5):
    put(snow[:sec(0.32)], ti + 0.6 * k_ * (1 + 0.15 * k_), -38 - k_, fade_in=0.02, fade_out=0.12)
# 3. the shovel scraping, twice, then resting
for k_ in (0.5, 1.6):
    put(scrape(0.8), loc('soldier', k_), -36, fade_in=0.05, fade_out=0.2)
# 4. two small taps on the glass
tp = at('soldier', 'tapped')
for k_ in (0.45, 0.8):
    put(tap, tp + k_, -32, length=0.18, fade_out=0.08)
# 5. the plank door: closing softly as the soldier comes in; opening as Martin goes out
put(dclose, S['tea'].start + 0.1, -38, fade_out=0.2)
put(dopen, at('apple', 'hurried', -0.3), -38, length=1.0, fade_out=0.3)
# 6. the kettle beginning to sing (dawn, and at the stove); tea poured; a spoon on the bowl
put(kettle(3.0), at('dawn', 'woke', 1.0), -44, fade_in=1.0, fade_out=0.8)
put(kettle(2.5), S['tea'].start + 0.2, -46, fade_in=0.6, fade_out=0.6)
put(pour, S['tea'].start + 0.3, -38, start=1.0, length=1.4, fade_in=0.1, fade_out=0.4)
put(dishes, at('coat', 'soup', 0.6), -38, length=0.25, fade_out=0.1)
# 8. the cobbler's hammer, three light taps; a page turned (evening, and the lamp lit)
for k_ in (0.6, 1.2, 1.8):
    put(hammer, at('room', 'room', k_), -36, length=0.25, fade_out=0.1)
put(paper, at('old', 'lamplight', 0.2), -40, length=0.6, fade_out=0.2)
put(paper, at('lit', 'opened'), -39, length=0.6, fade_out=0.2)
# 9. one soft low warm note, three times, a step higher each time (the three figures in the corner)
for nm, f0 in (('corner1', 261.6), ('corner2', 293.7), ('corner3', 329.6)):
    put(note(f0), S[nm].start + 0.08, -33, fade_out=1.0)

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
