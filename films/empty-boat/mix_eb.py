"""usage: mix_eb.py narr.wav music.mp3|wav sfx_dir out.wav
The Empty Boat: voice on the film timeline (with its silent holds) + "Ishikari Lore" (Kevin MacLeod, CC BY 4.0)
in one run + real CC0 / public-domain effects -> out.wav (48 kHz stereo float, -16 LUFS)."""
import os, sys, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pl

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import film_eb as F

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
# "Ishikari Lore" runs 2:44 and the film about 3:50: the track starts again from its first note on the paper
# insert (shot 11), as the day turns to evening, so the evening opens the way the morning did
T_EVE = [s.start for s in F.SCENES if s.name == 'post'][0]
runs = [(0.6, T_EVE + 1.5, 0, 2.0, 2.0), (T_EVE - 0.5, DUR, 0, 2.5, 0.0)]
assert DUR - T_EVE < len(m) / SR - 1, 'evening run longer than the track'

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


pts = [(0.0, -60), (1.2, 0)] + H('saw', 'longago', 3) + H('jar', 'morning', 1) + H('tipped', 'jumped', 0) + \
      H('laughed', 'tied', 2) + H('tied', 'most', 1) + H('sunset', 'rose', 0) + H('pulls', 'home', 2) + \
      H('home', 'strikes', 2) + \
      [(V('harm_e') + 0.1, 0), (V('harm_e') + 0.6, 3), (DUR, 3)]
# near-silences (plan section 10): the unanswered shout, card 1, the paper insert, the shout that does not come, card 2
for (a_, e_, dip) in ((V('again_e'), V('thinned') - 0.2, -8), (V('rope'), V('mouth') - 0.3, -9),
                      (V('hisday'), V('evening') - 0.3, -5), (V('rose') - 0.2, V('blame') - 0.1, -14),
                      (V('aim_e'), V('steadied') - 0.3, -7)):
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


names = ('lap.ogg', 'dip.ogg', 'knock.ogg', 'clink.ogg', 'clunk.ogg', 'glug.wav', 'creak.ogg', 'ropecreak.ogg',
         'bump.ogg', 'tap.ogg', 'breath.wav')
lap, dip, knock, clink, clunk, glug, creak, ropecreak, bump, tap, breath = (load(n) for n in names)
lap = lowpass(lowpass(lap, 1300), 1300)   # gentle lapping against a hull, not a stream
dip = lowpass(dip, 2400)                  # an oar blade easing through the water
knock = lowpass(knock, 900)               # wood on wood, dull and round: a bump, never a crash
clunk = lowpass(clunk, 1600)
glug = lowpass(glug, 1800)
bump = lowpass(bump, 1100)
S = {s.name: s for s in F.SCENES}


def at(scene, key, off=0.0):
    """video time of a narration key inside a scene (scene-local clocks run at their own pace)"""
    s = S[scene]
    return s.start + s.L(F.T(key)) + off


def end_of(name):
    names_ = [s.name for s in F.SCENES]
    i = names_.index(name)
    return F.SCENES[i + 1].start if i + 1 < len(names_) else DUR


# 1. the water bed: one loop under every river and landing shot, very low; it nearly drops away in shots 3, 6 and 8
lap_bed = loop(lap, DUR - S['hook'].start, 2.0)
lap_bed *= 10 ** ((VL - 41 - loud(lap_bed)) / 20)
g_pts = [(0.0, -60), (S['hook'].start + 0.6, 0),
         (S['mist'].start + 0.5, 0), (S['mist'].start + 2.0, -6), (S['knock'].start - 0.3, -6), (S['knock'].start, 0),
         (V('noone') - 0.3, 0), (V('noone') + 0.4, -7), (V('thinned') - 0.5, -7), (V('thinned') + 0.4, 0),
         (V('rope'), 0), (V('rope') + 0.6, -6), (V('mouth') - 0.6, -6), (V('mouth'), 0),
         (S['post'].start, 0), (S['post'].start + 0.6, -5), (S['eknock'].start - 0.4, -5), (S['eknock'].start, 0),
         (S['drift'].start, 0), (S['drift'].start + 1.0, -3), (DUR - 3.0, -3), (DUR, -40)]
gx, gy = zip(*sorted(g_pts))
lap_env = 10 ** (np.interp(t, gx, gy) / 20)
i0 = sec(S['hook'].start)
fx[i0:i0 + len(lap_bed)] += lap_bed[:N - i0] * lap_env[i0:i0 + len(lap_bed), None]


def strokes(a, e, per, db, first=0.3, src=None):
    """oar dips every `per` seconds from a to e"""
    x = dip if src is None else src
    k = a + first
    while k < e - 0.6:
        put(x, k, db, fade_out=0.4, length=1.4)
        k += per


# 2. shot 1: one soft wooden knock as the hidden bow touches his
put(knock, S['hook'].start + 1.9, -33, fade_out=0.2)
# shot 2: one oar creak as he settles at the stern
put(creak, at('longago', 'longago_e', 0.6), -37, fade_out=0.2)
# shot 3: two slow dips, then nothing while he listens
strokes(S['mist'].start, at('mist', 'listened'), 2.4, -38, first=0.6)
# 3-5. shot 4: THE knock (same recording, same level as shot 12), the jars, the tipped jar and its glug
KNOCK_DB = -27
put(knock, at('knock', 'struck', 0.35), KNOCK_DB, fade_out=0.2)
put(clink, at('knock', 'jars', 0.05), -34, length=1.3, fade_out=0.5)
put(clunk, at('knock', 'tipped', 0.3), -33, fade_out=0.2)
put(glug, at('knock', 'tipped', 0.6), -38, fade_out=0.3)
# shot 5: water slapping the two hulls (the lap rises a little), no echo on the shout
put(loop(lap, end_of('shout') - S['shout'].start, 1.0), S['shout'].start, -40, fade_in=0.4, fade_out=0.4)
# 6. shot 7: the rope dragging softly through water as the empty boat turns
put(dip, at('thin', 'rope', 0.1), -39, fade_in=0.2, fade_out=0.8, length=1.8)
# shot 10: oars, then the rope takes the strain, then the hull meets the jetty
strokes(S['tow'].start, at('tow', 'tied_e', -0.6), 2.2, -37)
put(ropecreak, S['tow'].start + 1.2, -38, fade_out=0.3)
put(bump, at('tow', 'tied_e', 0.2), -34, fade_out=0.2)
# shot 12: he sculls home; then the SAME knock at the SAME level; the two standing jars ring; neither falls
strokes(S['eknock'].start, at('eknock', 'knock', 0.3), 2.2, -37)
put(knock, at('eknock', 'knock', 0.5), KNOCK_DB, fade_out=0.2)
put(clink, at('eknock', 'rang', 0.05), -34, length=1.1, fade_out=0.5)
# shot 13: the boy's paddle knocks softly on his gunwale as he turns
put(tap, at('eknock', 'sunset_e', 0.3), -38, fade_out=0.2)
# 8. shot 14: one breath drawn in, the shout that does not come (music already out)
put(breath, at('rose', 'rose', 0.5), -37, start=0.5, length=0.9, fade_in=0.08, fade_out=0.35)
# shot 18: two oar rhythms, one slow and one quick, falling into step
strokes(S['home'].start, end_of('home'), 2.2, -38)
strokes(S['home'].start, end_of('home'), 1.1, -42, first=0.85)
# 7. shot 19: the empty boat bumping gently at the post, twice
put(bump, S['dusk'].start + 1.4, -39, fade_out=0.2)
put(bump, S['dusk'].start + 4.6, -41, fade_out=0.2)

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
