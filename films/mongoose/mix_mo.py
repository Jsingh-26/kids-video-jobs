"""usage: mix_mo.py narr.wav music.mp3|wav sfx_dir out.wav
The Loyal Mongoose: voice on the film timeline (with its silent holds) + "Promises to Keep" (Kevin MacLeod, CC BY 4.0) in
one run from the title on, fully out from the pot's crack to "Then she understood" + quiet CC0 / public-domain effects and
a few soft sounds made here in code (the pup's squeak, the cobra's slide and short hiss, the scuffle's dust)
-> out.wav (48 kHz stereo float, -16 LUFS). The loudest effect, the pot, stays well under the voice."""
import os, sys, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pl

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import film_mo as F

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


a0 = at('hook', 'alone_e', 0.15)
n = N - sec(a0)
seg_ = m[:n].copy()
if len(seg_) < n:
    seg_ = np.vstack([seg_, np.zeros((n - len(seg_), 2))])
bed = np.zeros((N, 2))
tt = np.arange(n) / SR
bed[sec(a0):] = seg_ * (np.clip(tt / 2.5, 0, 1) ** 2)[:, None]

BASE = (VL - 15.0) - ML            # bed about 15 dB under the voice where nobody speaks
pts = [(0.0, 0), (DUR, 0)]
# near-silences: card 1 (one thin note), shot 16 and 17 (a low held note, near silence)
for (a_, e_, dip) in ((at('fought', 'still1_e', 0.2), end_of('fought') - 0.2, -8),
                      (S['mouth'].start + 0.3, end_of('callout') - 0.1, -9)):
    pts += [(a_ - 0.4, 0), (a_ + 0.3, dip), (e_ - 0.3, dip), (e_ + 0.3, 0)]
# the pot's crack to "Then she understood": no music at all; it comes back very soft, then the piano alone
c0 = S['broke'].start + 0.1
c1 = at('inside', 'understood', -0.2)
pts += [(c0 - 0.15, 0), (c0, -60), (c1, -60), (c1 + 2.5, -6), (end_of('inside'), -6), (S['backout'].start, -5),
        (end_of('wept'), -5), (S['dusk'].start + 1.0, -2), (DUR, -2)]
# the cobra's shots: the bed thins a little, no change of colour
pts += [(S['gone'].start, 0), (S['gone'].start + 1.5, -3), (end_of('fought') - 0.5, -3)]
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


def noise_shape(dur, lo, hi, env):
    n = sec(dur)
    x = lowpass(highpass(rng.normal(0, 1, (n, 2)), lo), hi)
    return x * env(np.linspace(0, 1, n))[:, None]


def squeak(dur=0.16):
    """one tiny pup squeak: a soft rising-falling chirp (made here)"""
    tt = np.arange(sec(dur)) / SR
    f = 2600 + 900 * np.sin(np.pi * tt / dur)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / dur) ** 2
    return np.c_[y, y]


def slide(dur=3.0):
    """a dry, soft slide on a mud floor (made here): low band noise, slowly swelling and fading"""
    return noise_shape(dur, 150, 900, lambda u: np.sin(np.pi * u) ** 1.2 * (1 + 0.25 * np.sin(u * 40)))


def hiss(dur=0.7):
    return noise_shape(dur, 3000, 7000, lambda u: np.clip(u / 0.15, 0, 1) * np.clip((1 - u) / 0.5, 0, 1))


def dust(dur=2.0):
    """the scuffle's dust: short soft bursts of dry noise (made here), no animal cry"""
    n = sec(dur)
    x = lowpass(highpass(rng.normal(0, 1, (n, 2)), 300), 2500)
    e = np.zeros(n)
    k = 0
    while k < n:
        L = int(rng.uniform(0.05, 0.14) * SR)
        e[k:k + L] = np.sin(np.linspace(0, np.pi, min(L, n - k))) * rng.uniform(0.4, 1.0)
        k += L + int(rng.uniform(0.0, 0.08) * SR)
    e *= np.clip(np.linspace(0, 1, n) / 0.1, 0, 1) * np.clip((1 - np.linspace(0, 1, n)) / 0.3, 0, 1)
    return x * e[:, None]


names = ('birds.ogg', 'bird.wav', 'creak.ogg', 'ropecreak.ogg', 'step.ogg', 'run.mp3', 'lap.ogg', 'crack.ogg', 'pour.ogg',
         'dip.ogg', 'cloth.wav', 'clink.wav')
birds, bird, creak, rope, step, run, lap, crack, pour, dip, cloth, clink = (load(nm) for nm in names)
step = lowpass(step, 3000)
clink = highpass(clink, 1500)
crack = lowpass(crack, 3500)


def feet(a, e, db, per=0.55, x=None, n=None, hp=None):
    src = step if x is None else x
    if hp:
        src = highpass(src, hp)
    k, i = a, 0
    L = min(len(src), sec(0.3))
    while k < e - 0.05 and (n is None or i < n):
        put(src[:L], k, db - (i % 2), fade_in=0.01, fade_out=0.1)
        k += per
        i += 1


def patter(a, e, db):
    """a small animal's quick light patter: very short, high, quiet taps"""
    feet(a, e, db, per=0.13, hp=1800)


# 1. morning birds: the yard; faint through the door in the room; gone from the cobra to shot 13; back in 13-15; gone
# from shot 16; back in shot 22 "as on any other day"
put(bird, S['hook'].start + 0.4, -40, length=1.2, fade_out=0.4)
for nm, db in (('longago', -38), ('raised', -48), ('follow', -48), ('wild', -48), ('trust', -48), ('morning', -38),
               ('door', -48), ('slept', -48), ('proud', -39), ('path', -40), ('wept', -40)):
    a_ = S[nm].start if nm != 'wept' else at('wept', 'wept', 0.4)
    bed_between(birds, a_, end_of(nm), db, fi=1.0 if nm != 'wept' else 2.5, fo=1.0)
put(loop(birds, at('gone', 'cobra') - S['gone'].start, 1.0), S['gone'].start, -48, fade_in=0.4, fade_out=1.2)
# 2. the cradle creaking, slow and soft
for k_ in (0.0, 1.4):
    put(creak, at('raised', 'sidebyside', k_ - 0.2), -40, length=0.9, fade_out=0.3)
put(creak, at('door', 'went', 1.4), -42, length=1.0, fade_out=0.4)
put(creak, S['slept'].start + 0.2, -40, length=1.2, fade_out=0.6)
put(creak, S['slept'].start + 1.7, -44, length=1.0, fade_out=0.6)
for k_ in range(3):
    put(creak, S['dusk'].start + 1.0 + 3.9 * k_, -46, length=1.0, fade_out=0.6)
# 3. bare feet: walking (5, 9, 15, 21), running (20)
tf = at('follow', 'followed')
feet(tf - 0.5, tf + 2.0, -40, per=0.58)
feet(tf + 2.8, tf + 5.0, -40, per=0.58)
patter(tf - 0.2, tf + 2.0, -44)
patter(tf + 2.8, tf + 5.0, -44)
feet(at('door', 'went', 0.15), at('door', 'went', 1.4), -41, per=0.55)
feet(S['path'].start, at('path', 'running', 1.6), -40, per=0.6)
feet(S['inside'].start, at('inside', 'raninside', 1.1), -38, per=0.3, x=run)
feet(S['backout'].start + 0.2, at('backout', 'knelt'), -42, per=0.7)
put(cloth, at('backout', 'knelt', 0.05), -40, length=0.5, fade_out=0.2)
# 4. the small animal: patter (14, 15, 7), the pup's one squeak (3)
patter(S['proud'].start + 0.1, S['proud'].start + 0.9, -45)
patter(S['proud'].start + 1.6, at('proud', 'meet', 0.1), -43)
pr = at('path', 'running')
patter(pr, pr + 1.0, -43)
patter(S['trust'].start, S['trust'].start + 0.7, -45)
put(squeak(), at('pup', 'tookit', -0.2), -40, fade_out=0.05)
# 5. the cobra: a dry soft slide (10), one short quiet hiss (11); both far below the voice
tc = at('gone', 'cobra')
put(slide(at('gone', 'toward', 2.2) - tc), tc, -42, fade_in=0.6, fade_out=0.8)
put(hiss(), at('rose', 'snakenot', 0.5), -46, fade_out=0.3)
# 6. the scuffle: about 2 s of dry dust, soft, then nothing
put(dust(2.0), at('fought', 'fought', 0.2), -40)
put(cloth, at('fought', 'fought', 0.3), -44, length=0.4, fade_out=0.2)
# 7. water: moving in the full pot as she walks (15); the pot's one short dull crack and a rush of water (18);
# shallow water under her knees (21). The crack is soft and brief, quieter than the voice.
bed_between(lap, S['path'].start, at('path', 'running', 1.6), -46, fi=0.6, fo=0.6)
put(crack, S['broke'].start + 0.05, -33, length=0.6, fade_out=0.25)
put(pour, S['broke'].start + 0.12, -38, start=0.4, length=1.6, fade_in=0.05, fade_out=1.0)
put(dip, at('backout', 'knelt', 0.1), -42, length=0.6, fade_out=0.3)
put(dip, at('backout', 'lifted', 0.6), -46, length=0.5, fade_out=0.3)
# 8. thin bangles, a soft clink (3, 7); a far well rope creaking (2)
put(clink, at('pup', 'tookit', -0.3), -46, length=0.4, fade_out=0.2)
put(clink, S['trust'].start + S['trust'].L(F.T('trusted')) + 1.1, -46, length=0.4, fade_out=0.2)
put(rope, S['longago'].start + 0.6, -46, length=1.2, fade_out=0.5)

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
