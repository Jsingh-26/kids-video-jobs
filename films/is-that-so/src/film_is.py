"""Wisdom Tales: Is That So? (a Zen story about the master Hakuin). 16:9, 24 fps, pen line + soft wash. Machinery from
the earlier Wisdom Tales (Only a Guest is the template); the people, the baby and the props in figs_is.py."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ink2
from ink2 import (W, H, Sketch, at_time, render_items, compose, seg, poly, arc, ell, ellpoly, bez, quad, smooth,
                  wave, rot, clip_below, clip_poly_below, plen, cut)
from figs_mg import *
from figs_tp import *
from figs_mg import _hand
from figs_tp import head_bust
from figs_ag import *
import figs_ag as K

import json, os

FPS = 24
XF = 0.7          # camera hold at a shot's start
XC = 0.0          # shots meet on a clean cut (Gemini, round 1: the 0.7 s dissolve read as a double exposure)
NOFF = 3.6
# ---- narration timing (filled from mix/narration.timings.jsonl)
TIMES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'times.json')))
NARR_END = TIMES['_end']
GAPS = TIMES['_gaps']          # [(narration time, gap length)]
TAIL = 4.0


def T(key):
    return TIMES[key]


def v(n):
    return n + NOFF + sum(g for (at, g) in GAPS if n > at)


DUR = v(NARR_END) + TAIL

FONT_DIR = __file__.rsplit('/', 1)[0] + '/fonts/'
_FONTS = {}


def font(size, bold=False):
    k = (size, bold)
    if k not in _FONTS:
        _FONTS[k] = ImageFont.truetype(FONT_DIR + ('Kalam-Bold.ttf' if bold else 'Kalam-Regular.ttf'), size)
    return _FONTS[k]


# ------------------------------------------------------------------ easing and keyframes
def ss(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def env(u, keys):
    """keys: [(t, value)], smooth between keys"""
    if u <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if u <= t1:
            k = ss((u - t0) / max(1e-6, t1 - t0))
            if isinstance(a, tuple):
                return tuple(x + (y - x) * k for x, y in zip(a, b))
            return a + (b - a) * k
    return keys[-1][1]


def lin(u, t0, t1, a, b):
    k = min(1.0, max(0.0, (u - t0) / max(1e-6, t1 - t0)))
    return a + (b - a) * k


def gait(u, period=1.15, amp=0.8):
    p = 2 * math.pi * u / period
    st = amp * math.sin(p)
    c = math.cos(p)
    return st, (6 * max(0, c), 6 * max(0, -c)), -3 * abs(c)


def talking(u, windows, rate=7.0):
    for a, b in windows:
        if a <= u <= b:
            return int((u - a) * rate) % 2 == 0
    return False


# ------------------------------------------------------------------ dynamic figures
def dynfig(u, t_rev, fig, x, y, layer=20, seed=7, speed=2600, alpha=1.0, xf=False, **kw):
    """a figure built fresh at scene time u, revealed from t_rev (or fully drawn if t_rev is None)"""
    sk = Sketch(seed, speed=speed)
    sk.on(layer)
    sk.at(-100 if t_rev is None else t_rev)
    place(sk, fig, x, y, **kw)
    items = at_time(sk.items, u if t_rev is not None else 1e9)
    if alpha < 0.999:
        items = fade(items, alpha, keep_occ=xf)
    return items


def fade(items, a, keep_occ=False):
    """keep_occ: a pose cross-dissolve keeps occluders solid so the figure never turns see-through"""
    out = []
    for it in items:
        if keep_occ and it[0] == 'f':
            out.append(it)
            continue
        if it[0] == 's':
            out.append(('s', it[1], it[2], it[3] * a, it[4]))
        elif it[0] == 'w':
            out.append(('w', it[1], it[2], it[3] * a, it[4]))
        else:
            out.append((it[0], it[1], it[2] * a, it[3]))
    return out


def dyn_lines(lines, w=2.0, a=1.0, L=10):
    return [('s', np.asarray(P, float), w, a, L) for P in lines if len(P) > 1]


# ------------------------------------------------------------------ props
def ridge(sk, pts, a=1.0, w=2.6, col=(150, 165, 185), wa=0.25, hatch=True, base=1080, occ=False, fade=None):
    """a ridge line with a wash below it; fade=(y0, y1) makes the wash a band that thins out downward"""
    P = smooth(*pts)
    poly_ = np.vstack([P, [(P[-1][0], base), (P[0][0], base)]])
    if occ:
        sk.occ(poly_)
    sk.add(P, w=w, a=a)
    if fade:
        y0 = P[:, 1]
        for k in range(4):
            off = (fade[1] - fade[0]) * (k + 1) / 4
            band = np.vstack([P, (P + (0, off))[::-1]])
            sk.wash(band, col, wa * 0.3)
    else:
        sk.wash(poly_, col, wa)
    if hatch:
        rng = sk.rng
        lines = []
        for i in range(2, len(P) - 2, 3):
            x, y = P[i]
            dx, dy = P[i + 1] - P[i - 1]
            if dx == 0:
                continue
            slope = dy / dx
            if abs(slope) > 0.15 and rng.random() < 0.6:
                L = rng.uniform(14, 34)
                d = np.array([-0.35 if slope > 0 else 0.35, 1.0])
                d /= np.linalg.norm(d)
                lines.append(seg((x, y + 4), (x + d[0] * L, y + 4 + d[1] * L)))
        for q in lines:
            sk.add(q, w=1.4, a=a * 0.55, dur=0.05, adv=0.4)


def pine(sk, x, y, h=300, flip=1, a=1.0):
    """a Japanese pine: leaning trunk, flat foliage pads"""
    s = h / 300.0
    trunk = smooth((x, y), (x + flip * 10 * s, y - 90 * s), (x - flip * 8 * s, y - 180 * s), (x + flip * 20 * s, y - 280 * s))
    sk.add(trunk, w=3.2, a=a)
    sk.add(trunk + (12 * s, 4 * s), w=2.6, a=a)
    sk.add(smooth((x + 4 * s, y - 60 * s), (x + 6 * s, y - 120 * s)), w=1.4, a=0.5 * a)
    pads = [(-60, -150, 70, 22), (50, -210, 80, 24), (-30, -268, 70, 22), (30, -300, 56, 18), (-80, -220, 50, 16)]
    for (px, py, rx, ry) in pads:
        cx, cy = x + flip * px * s, y + py * s
        rx, ry = rx * s, ry * s
        top = []
        n = 6
        for i in range(n + 1):
            t = i / n
            top.append((cx - rx + 2 * rx * t, cy - ry * (0.6 + 0.4 * math.sin(math.pi * t)) - (sk.rng.uniform(0, 6) * s if 0 < i < n else 0)))
        top = smooth(*top)
        bot = smooth((cx + rx, cy), (cx + rx * 0.3, cy + ry * 0.35), (cx - rx * 0.4, cy + ry * 0.3), (cx - rx, cy))
        padp = np.vstack([top, bot])
        sk.occ(padp)
        sk.add(top, w=2.4, a=a)
        sk.add(bot, w=2.0, a=a * 0.8)
        for k in range(5):
            xx = cx - rx * 0.7 + k * rx * 0.35
            sk.add(seg((xx, cy - ry * 0.2), (xx + 6 * s, cy + ry * 0.15)), w=1.3, a=a * 0.6, dur=0.04, adv=0.4)
        sk.wash(padp, GREEN, 0.5)
        # branch to the trunk
        sk.add(smooth((cx, cy + ry * 0.2), ((cx + x) / 2, cy + 8 * s), (x + flip * 4 * s, cy + 20 * s)), w=1.8, a=a * 0.8)


def cloud(sk, x, y, s=1.0, a=0.8):
    """a curled Japanese cloud"""
    sk.add(smooth((x - 120 * s, y), (x - 60 * s, y - 4 * s), (x, y), (x + 70 * s, y - 2 * s), (x + 130 * s, y)), w=2.0, a=a)
    sk.add(arc(x - 50 * s, y - 22 * s, 30 * s, 22 * s, 150, 390), w=2.0, a=a)
    sk.add(arc(x + 10 * s, y - 34 * s, 40 * s, 32 * s, 170, 400), w=2.0, a=a)
    sk.add(arc(x + 66 * s, y - 18 * s, 26 * s, 18 * s, 190, 420), w=2.0, a=a)
    sk.add(arc(x + 10 * s, y - 30 * s, 14 * s, 12 * s, 180, 470), w=1.4, a=a * 0.7)


def temple(sk, x, y, s=1.0, a=1.0):
    """small temple hall: base, posts, sweeping roof"""
    sk.add(poly((x - 90 * s, y), (x + 90 * s, y)), w=2.4 * s ** 0.5, a=a)
    sk.add(poly((x - 80 * s, y - 10 * s), (x + 80 * s, y - 10 * s)), w=2.0 * s ** 0.5, a=a)
    for k in range(5):
        xx = x - 60 * s + k * 30 * s
        sk.add(seg((xx, y - 10 * s), (xx, y - 62 * s)), w=2.0 * s ** 0.5, a=a)
    roof = smooth((x - 120 * s, y - 70 * s), (x - 90 * s, y - 66 * s), (x - 50 * s, y - 92 * s), (x, y - 120 * s),
                  (x + 50 * s, y - 92 * s), (x + 90 * s, y - 66 * s), (x + 120 * s, y - 70 * s))
    eave = smooth((x - 120 * s, y - 70 * s), (x - 70 * s, y - 60 * s), (x + 70 * s, y - 60 * s), (x + 120 * s, y - 70 * s))
    sk.occ(np.vstack([roof, eave[::-1]]))
    sk.add(roof, w=2.6 * s ** 0.5, a=a)
    sk.add(eave, w=2.2 * s ** 0.5, a=a)
    sk.add(seg((x - 8 * s, y - 122 * s), (x + 8 * s, y - 122 * s)), w=2.4 * s ** 0.5, a=a)
    sk.wash(np.vstack([roof, eave[::-1]]), (110, 110, 130), 0.45)
    sk.wash(np.array([(x - 80 * s, y - 62 * s), (x + 80 * s, y - 62 * s), (x + 80 * s, y - 10 * s), (x - 80 * s, y - 10 * s)]), (200, 90, 60), 0.35)


def gate(sk, x, y, s=1.0):
    """a temple gate (sanmon) with two posts and a heavy roof"""
    for dx in (-150, 150):
        X = x + dx * s
        sk.add(poly((X - 18 * s, y), (X - 16 * s, y - 330 * s)), w=3.2)
        sk.add(poly((X + 18 * s, y), (X + 16 * s, y - 330 * s)), w=3.2)
        sk.add(poly((X - 30 * s, y), (X + 30 * s, y), (X + 30 * s, y - 16 * s), (X - 30 * s, y - 16 * s), (X - 30 * s, y)), w=2.4)
        sk.wash(np.array([(X - 17 * s, y - 16 * s), (X + 17 * s, y - 16 * s), (X + 16 * s, y - 330 * s), (X - 16 * s, y - 330 * s)]), (180, 70, 50), 0.45)
    sk.add(poly((x - 200 * s, y - 300 * s), (x + 200 * s, y - 300 * s)), w=3.0)
    sk.add(poly((x - 200 * s, y - 330 * s), (x + 200 * s, y - 330 * s)), w=3.0)
    sk.wash(np.array([(x - 200 * s, y - 330 * s), (x + 200 * s, y - 330 * s), (x + 200 * s, y - 300 * s), (x - 200 * s, y - 300 * s)]), (180, 70, 50), 0.45)
    for k in range(7):
        xx = x - 120 * s + k * 40 * s
        sk.add(seg((xx, y - 330 * s), (xx, y - 360 * s)), w=2.0)
    roof = smooth((x - 300 * s, y - 380 * s), (x - 250 * s, y - 386 * s), (x - 160 * s, y - 430 * s), (x, y - 456 * s),
                  (x + 160 * s, y - 430 * s), (x + 250 * s, y - 386 * s), (x + 300 * s, y - 380 * s))
    eave = smooth((x - 300 * s, y - 380 * s), (x - 220 * s, y - 360 * s), (x + 220 * s, y - 360 * s), (x + 300 * s, y - 380 * s))
    rp = np.vstack([roof, eave[::-1]])
    sk.occ(rp)
    sk.add(roof, w=3.4)
    sk.add(eave, w=3.0)
    for k in range(13):
        xx = x - 210 * s + k * 35 * s
        top_y = np.interp(xx, roof[:, 0], roof[:, 1])
        bot_y = np.interp(xx, eave[:, 0], eave[:, 1])
        sk.add(seg((xx, top_y + 4), (xx, bot_y - 4)), w=1.4, a=0.6, dur=0.04, adv=0.4)
    sk.add(smooth((x - 60 * s, y - 452 * s), (x, y - 462 * s), (x + 60 * s, y - 452 * s)), w=3.0)
    sk.wash(rp, (90, 90, 110), 0.5)
    # steps
    for k in range(3):
        yy = y + 14 * k * s
        sk.add(seg((x - 230 * s - 20 * k * s, yy), (x + 230 * s + 20 * k * s, yy)), w=2.2)


def lantern(sk, x, y, s=1.0):
    """stone lantern (toro); returns the window centre"""
    sk.add(poly((x - 34 * s, y), (x + 34 * s, y), (x + 26 * s, y - 16 * s), (x - 26 * s, y - 16 * s), (x - 34 * s, y)), w=2.4)
    sk.add(poly((x - 10 * s, y - 16 * s), (x - 10 * s, y - 100 * s)), w=2.4)
    sk.add(poly((x + 10 * s, y - 16 * s), (x + 10 * s, y - 100 * s)), w=2.4)
    sk.add(poly((x - 30 * s, y - 100 * s), (x + 30 * s, y - 100 * s), (x + 24 * s, y - 112 * s), (x - 24 * s, y - 112 * s), (x - 30 * s, y - 100 * s)), w=2.2)
    sk.add(poly((x - 22 * s, y - 112 * s), (x - 22 * s, y - 160 * s), (x + 22 * s, y - 160 * s), (x + 22 * s, y - 112 * s)), w=2.4)
    win = np.array([(x - 12 * s, y - 118 * s), (x + 12 * s, y - 118 * s), (x + 12 * s, y - 152 * s), (x - 12 * s, y - 152 * s)])
    sk.add(np.vstack([win, win[:1]]), w=1.8)
    sk.wash(win, GOLD, 0.9)
    roof = smooth((x - 46 * s, y - 158 * s), (x - 20 * s, y - 176 * s), (x, y - 192 * s), (x + 20 * s, y - 176 * s), (x + 46 * s, y - 158 * s))
    sk.add(roof, w=2.6)
    sk.add(seg((x - 46 * s, y - 158 * s), (x + 46 * s, y - 158 * s)), w=2.2)
    sk.add(ell(x, y - 200 * s, 7 * s, 9 * s), w=2.0)
    sk.wash(np.array([(x - 34 * s, y), (x + 34 * s, y), (x + 30 * s, y - 192 * s), (x - 30 * s, y - 192 * s)]), (150, 150, 150), 0.25)
    return (x, y - 135 * s)


def tufts(sk, x0, x1, y, n, a=0.8, seedoff=0):
    rng = np.random.default_rng(100 + seedoff)
    for _ in range(n):
        x = rng.uniform(x0, x1)
        for k in range(3):
            sk.add(quad((x + k * 5, y), (x + k * 5 + (k - 1) * 3, y - 12), (x + k * 7 - 4, y - 18 - 4 * (k == 1))), w=1.4, a=a, dur=0.04, adv=0.3)


def flower(sk, x, y, col=(220, 120, 140), s=1.0):
    sk.add(quad((x, y), (x + 3 * s, y - 14 * s), (x, y - 26 * s)), w=1.4)
    for k in range(5):
        a_ = k * 72
        sk.add(ell(x + 6 * s * math.cos(math.radians(a_)), y - 30 * s + 6 * s * math.sin(math.radians(a_)), 4 * s, 4 * s), w=1.3, dur=0.04, adv=0.4)
    sk.wash(ellpoly(x, y - 30 * s, 11 * s, 11 * s), col, 0.6)


def sun(sk, x, y, r=50, col=GOLD, a=0.7):
    sk.add(ell(x, y, r, r), w=2.6)
    sk.wash(ellpoly(x, y, r, r), col, a)


def stars(sk, pts, a=0.8):
    for (x, y, s) in pts:
        sk.add(seg((x - 6 * s, y), (x + 6 * s, y)), w=1.6, a=a, dur=0.05, adv=0.3)
        sk.add(seg((x, y - 6 * s), (x, y + 6 * s)), w=1.6, a=a, dur=0.05, adv=0.3)


def bird_lines(x, y, s, flap):
    """an 'm' bird, flap in [-1, 1]"""
    k = 10 * s * flap
    return [smooth((x - 22 * s, y - 2 * s + k), (x - 11 * s, y - 10 * s), (x, y)),
            smooth((x, y), (x + 11 * s, y - 10 * s), (x + 22 * s, y - 2 * s + k))]


def petal(x, y, ang, s=1.0):
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([-d[1], d[0]])
    p0, p1 = np.array([x, y]) - d * 9 * s, np.array([x, y]) + d * 9 * s
    return [bez(p0, p0 + d * 4 * s + n * 7 * s, p1 - d * 4 * s + n * 7 * s, p1), bez(p0, p0 + d * 4 * s - n * 6 * s, p1 - d * 4 * s - n * 6 * s, p1)]



# ------------------------------------------------------------------ scene machinery
_GRID = {}


def grid():
    if 'g' not in _GRID:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        _GRID['g'] = (yy, xx)
    return _GRID['g']


def to_screen(p, cam):
    z, cx, cy = cam
    return ((p[0] - cx) * z + W / 2, (p[1] - cy) * z + H / 2)


def tint(out, s, col, glows=(), cam=(1, 960, 540)):
    """multiply the frame toward col (strength s, stronger at the top); glows (x, y, r) are left warm"""
    if s <= 0.001:
        return out
    yy, xx = grid()
    sy = s * (0.7 + 0.45 * (1 - yy / H))
    c = 1 - np.array(col, np.float32) / 255.0
    T = 1 - sy[..., None] * c[None, None, :]
    if glows:
        g = np.zeros((H, W), np.float32)
        for (x, y, r) in glows:
            sx, sy_ = to_screen((x, y), cam)
            rr = r * cam[0]
            g = np.maximum(g, np.exp(-((xx - sx) ** 2 + (yy - sy_) ** 2) / (rr * rr)))
        warm = np.array([1.06, 0.98, 0.84], np.float32)
        T = T * (1 - g[..., None] * 0.85) + warm[None, None, :] * g[..., None] * 0.85
    return out * T


class Scene:
    def __init__(self, name, start, build=None, dyn=None, cam=(1.0, 960, 540), texts=(), post=None, seed=1, speed=1700.0):
        self.name, self.start = name, start
        self._build, self._dyn, self._cam = build, dyn, cam
        self.texts, self.post, self.seed, self.speed = list(texts), post, seed, speed
        self._items = None

    def L(self, n):
        """narration time n -> scene time"""
        return v(n) - self.start

    def items(self):
        if self._items is None:
            sk = Sketch(self.seed, speed=self.speed)
            if self._build:
                self._build(sk, self)
            self._items = sk.items
        return self._items

    def cam(self, u):
        return self._cam(u) if callable(self._cam) else self._cam

    def frame(self, u):
        its = at_time(self.items(), u)
        if getattr(self, 'dim', None):
            dd = self.dim(u)
            if dd < 0.999:
                its = fade(its, dd)
        if self._dyn:
            its = its + self._dyn(u, self)
        cam = self.cam(u)
        D, WF = render_items(its, cam)
        for t in self.texts:
            draw_text(D, t, u)
        out = compose(D, WF)
        if self.post:
            out = self.post(out, u, cam)
        return out


SCENES = []


def scene(name, start_n=None, start_v=None, **kw):
    st = start_v if start_v is not None else v(start_n)
    sc = Scene(name, st, **kw)
    SCENES.append(sc)
    return sc


def blend(u, keys, xf=0.0):
    """keys [(t, kw)] -> [(kw, alpha)] with a short cross-dissolve at each switch"""
    i = 0
    for j, (t, kw) in enumerate(keys):
        if u >= t:
            i = j
    t, kw = keys[i]
    if i > 0 and u - t < xf:
        k = ss((u - t) / xf)
        return [(keys[i - 1][1], 1 - k), (kw, k)]
    return [(kw, 1.0)]


def figs_blend(u, keys, maker, x, y, layer=20, seed=7, xf=0.0, t_rev=None, speed=2600, **pl):
    out = []
    for kw, al in blend(u, keys, xf):
        if al > 0.01:
            out += dynfig(u, t_rev, maker(**kw), x, y, layer=layer, seed=seed, speed=speed, alpha=al, xf=True, **pl)
    return out


def camk(keys):
    keys = list(keys)
    if len(keys) > 1 and keys[0][0] <= 0.0 and keys[1][0] > XF + 0.3:
        keys.insert(1, (XF, keys[0][1]))
    return lambda u: env(u, keys)




# ================================================================== Maghar: palette and shared props



DUST = (214, 184, 134)
from ink2 import HIC


def walkfig(u, maker, x, y, s, f=1, period=1.3, amp=0.55, layer=20, seed=7, alpha=1.0, t_rev=None, bow=0.0, **kw):
    st, lift, bob = gait(u, period, amp)
    fig = maker(stride=st, lift=lift, **kw)
    return dynfig(u, t_rev, fig, x, y + bob * s, layer=layer, seed=seed, s=s, f=f, alpha=alpha, bow=bow)


def standfig(u, maker, x, y, s, f=1, layer=20, seed=7, alpha=1.0, t_rev=None, bow=0.0, water=None, **kw):
    return dynfig(u, t_rev, maker(**kw), x, y, layer=layer, seed=seed, s=s, f=f, alpha=alpha, bow=bow, water=water)


def blendfig(u, keys, maker, x, y, s, f=1, layer=20, seed=7, xf=0.25, t_rev=None, bow=0.0, water=None):
    """keys [(t, kw)] -> figure with a short cross-dissolve between poses"""
    out = []
    for kw, al in blend(u, keys, xf):
        if al > 0.01:
            kw = dict(kw)
            b = kw.pop('_bow', bow)
            out += dynfig(u, t_rev, maker(**kw), x, y, layer=layer, seed=seed, alpha=al, xf=True, s=s, f=f, bow=b,
                          water=water)
    return out


def soft_wash(sk, x0, x1, y0, y1, col, a, n=4, ramp=260):
    for k in range(n):
        xa = x0 + ramp * k / n
        sk.wash(np.array([(xa, y0), (x1, y0), (x1, y1), (xa, y1)]), col, a / n)


def ground(sk, y, x0=-800, x1=2800, col=DUST, a=0.3, line=True, wa=None):
    if line:
        sk.add(smooth((x0, y), ((x0 + x1) / 2, y - 3), (x1, y)), w=2.0, a=0.6)
    sk.wash(np.array([(x0, y), (x1, y), (x1, 1800), (x0, 1800)]), col, a if wa is None else wa)



_TXT = {}
def text_img(txt, size, bold):
    k = (txt, size, bold)
    if k not in _TXT:
        f = font(size, bold)
        l, t, r, b = f.getbbox(txt)
        im = Image.new('L', (r - l + 120, b - t + 120), 0)
        ImageDraw.Draw(im).text((60 - l, 60 - t), txt, font=f, fill=255)
        _TXT[k] = np.asarray(im, np.float32) / 255.0
    return _TXT[k]


_HALO = {}


def text_halo(txt, size, bold):
    """soft clear zone around the letters, so lines behind a card never run through the words"""
    k = (txt, size, bold)
    if k not in _HALO:
        from scipy import ndimage
        A = text_img(txt, size, bold)
        r = max(10, int(size * 0.42))
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        h = ndimage.grey_dilation((A > 0.3).astype(np.float32), footprint=(xx ** 2 + yy ** 2) <= r * r)
        h = ndimage.gaussian_filter(h, r * 0.3)
        _HALO[k] = np.clip(h * 1.3, 0, 1).astype(np.float32)
    return _HALO[k]


def draw_text(D, spec, u, stage='both'):
    """spec: dict(txt, size, x, y, t0, bold=False, cps=16, t_out=None, a=1)"""
    t0 = spec['t0']
    if u < t0:
        return
    A = text_img(spec['txt'], spec['size'], spec.get('bold', False))
    h, w = A.shape
    dur = spec.get('dur', max(0.3, len(spec['txt']) / spec.get('cps', 16)))
    p = (u - t0) / dur
    alpha = spec.get('a', 1.0)
    if spec.get('t_out') is not None and u > spec['t_out']:
        alpha *= max(0.0, 1 - (u - spec['t_out']) / 0.5)
    if alpha <= 0:
        return
    xs = np.arange(w, dtype=np.float32)
    ramp = 40.0
    m = np.clip((p * (w + ramp) - xs) / ramp, 0, 1)
    x0 = int(spec['x'] - w / 2) if spec.get('align', 'c') == 'c' else int(spec['x'])
    y0 = int(spec['y'] - h / 2)
    ya, yb = max(0, y0), min(H, y0 + h)
    xa, xb = max(0, x0), min(W, x0 + w)
    if ya >= yb or xa >= xb:
        return
    if stage in ('both', 'knock') and spec.get('knock', False):
        Hh = text_halo(spec['txt'], spec['size'], spec.get('bold', False))
        mh = np.clip((p * (w + ramp) - xs + 60) / ramp, 0, 1)
        kn = Hh[ya - y0:yb - y0, xa - x0:xb - x0] * mh[None, xa - x0:xb - x0] * alpha
        D[ya:yb, xa:xb] = D[ya:yb, xa:xb] * (1 - kn)
    if stage == 'knock':
        return
    sub = A[ya - y0:yb - y0, xa - x0:xb - x0] * m[None, xa - x0:xb - x0] * alpha
    D[ya:yb, xa:xb] = np.maximum(D[ya:yb, xa:xb], sub)



# ================================================================== opening light and end card (from What Do You See?)
GOLD = (236, 196, 90)
def V(k):
    return v(T(k))


def b_glow(sk, S):
    sk.at(-5)
    sk.add(ell(960, 420, 62, 62), w=3.4, dur=0.01)
    sk.wash(ellpoly(960, 420, 60, 60), GOLD, 0.35, dur=0.01)
    sk.at(0.3)
    for k in range(12):
        a = math.radians(k * 30 - 90)
        sk.add(seg((960 + 84 * math.cos(a), 420 + 84 * math.sin(a)), (960 + 112 * math.cos(a), 420 + 112 * math.sin(a))), w=3.0, dur=0.06, adv=0.6)
    sk.at(0.4)
    sk.wash(ellpoly(960, 420, 60, 60), GOLD, 0.6, dur=0.8)
    sk.wash(ellpoly(960, 420, 130, 130), (250, 220, 150), 0.25, dur=1.0)


def b_end(sk, S):
    rng = np.random.default_rng(2)
    cx, cy = 960, 440
    for j in range(11):
        r = 330 + j * 3.4
        a0 = -70 + rng.uniform(-6, 6) + j * 1.5
        a1 = a0 + 318 - j * 4 + rng.uniform(-8, 8)
        sk.at(0.25 + j * 0.015)
        sk.add(arc(cx, cy, r, r * 0.97, a0, a1, 120), w=3.2, a=0.55 + 0.45 * rng.uniform(0.5, 1), dur=1.3, adv=0)
    sk.at(1.0)
    sk.wash(ellpoly(cx, cy, 322, 314), (245, 225, 170), 0.35, dur=1.2)
    tb = S.L(T('subscribe'))
    sk.at(tb)
    x0, x1, y0, y1, r = 640, 1280, 860, 980, 40
    P = np.vstack([seg((x0 + r, y0), (x1 - r, y0)), arc(x1 - r, y0 + r, r, r, 270, 360), seg((x1, y0 + r), (x1, y1 - r)),
                   arc(x1 - r, y1 - r, r, r, 0, 90), seg((x1 - r, y1), (x0 + r, y1)), arc(x0 + r, y1 - r, r, r, 90, 180),
                   seg((x0, y1 - r), (x0, y0 + r)), arc(x0 + r, y0 + r, r, r, 180, 270)])
    sk.add(P, w=3.2, dur=0.7)
    sk.wash(P, (225, 90, 80), 0.3, dur=0.6)
    bx, by = 1360, 920
    sk.at(tb + 0.8)
    bell = smooth((bx - 30, by + 22), (bx - 24, by - 6), (bx - 16, by - 26), (bx, by - 32), (bx + 16, by - 26), (bx + 24, by - 6), (bx + 30, by + 22))
    sk.add(np.vstack([bell, [(bx - 30, by + 22)]]), w=3.0, dur=0.4)
    sk.add(ell(bx, by + 30, 8, 7), w=2.6, dur=0.15)
    sk.add(seg((bx, by - 32), (bx, by - 42)), w=2.6, dur=0.1)
    sk.wash(np.vstack([bell, [(bx - 30, by + 22)]]), GOLD, 0.8)
    for k in (1, 2):
        sk.add(arc(bx, by - 2, 42 + 14 * k, 42 + 14 * k, -40, 20, 12), w=2.2, dur=0.1)
        sk.add(arc(bx, by - 2, 42 + 14 * k, 42 + 14 * k, 160, 220, 12), w=2.2, dur=0.1)





def mouth_at(u, base, windows, rate=5.0):
    return 'open' if talking(u, windows, rate) else base


def posed(u, keys, maker, x, y, s, f=1, layer=20, seed=7, xf=0.3, t_rev=None, speed=2600, waist=-150, pivot=(8, -150),
          neck=(10, -258), extra=None, tilt=0.0, bow=0.0):
    """keys [(t, kw)] blended with a short cross-dissolve; extra(u) adds per-frame kw (a talking mouth);
    tilt / bow: numbers, or functions of u"""
    out = []
    tl = tilt(u) if callable(tilt) else tilt
    bw = bow(u) if callable(bow) else bow
    for kw, al in blend(u, keys, xf):
        if al > 0.01:
            kw = dict(kw)
            if extra:
                kw.update(extra(u))
            b = kw.pop('_bow', 0.0) + bw
            t_ = kw.pop('_tilt', 0.0) + tl
            ff = kw.pop('_f', f)
            out += dynfig(u, t_rev, maker(**kw), x, y, layer=layer, seed=seed, speed=speed, alpha=al, xf=True, s=s, f=ff,
                          bow=b, tilt=t_, waist=waist, pivot=pivot, neck=neck)
    return out



def path(u, t0, t1, p0, p1, ease=False):
    k = (ss if ease else (lambda z: min(1.0, max(0.0, z))))((u - t0) / max(1e-6, t1 - t0))
    return tuple(a + (b - a) * k for a, b in zip(p0, p1)), k


def post_tint(col, s0, s1=None, t0=0.0, t1=1.0):
    def p(out, u, cam, S=None):
        s = s0 if s1 is None else s0 + (s1 - s0) * ss((u - t0) / max(1e-6, t1 - t0))
        return tint(out, s, col)
    return p


def dotted(P, k=1.0, col=(240, 196, 60), a=1.0, L=30, r=5.0, gap=26.0, w=None):
    """dots along a path, the first fraction k of them; w (wash) draws a soft band under them"""
    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = int(d[-1] / gap)
    out = []
    for i in range(int(n * k)):
        s_ = i * gap
        j = min(len(P) - 2, np.searchsorted(d, s_) - 1)
        j = max(0, j)
        t = (s_ - d[j]) / max(1e-6, d[j + 1] - d[j])
        x, y = P[j] + (P[j + 1] - P[j]) * t
        out.append(('w', ellpoly(x, y, r, r * 0.8, 10), col, 0.9 * a, L))
        out.append(('s', ell(x, y, r, r * 0.8), 1.2, 0.6 * a, L))
    return out




def sky_wash(sk, y1, a=0.2, col=(165, 195, 222)):
    for k in range(5):
        yb = -300 + (y1 + 300) * (k + 1) / 5
        sk.wash(np.array([(-600, -300), (2500, -300), (2500, yb), (-600, yb)]), col, a * 0.32, dur=1.2)


# ================================================================== palette for this film
SAFF = SAFFRON
NIGHTC = (46, 62, 112)
EMBER = (232, 120, 60)
SMOKEC = (136, 124, 156)
ROSEP = (226, 112, 136)
SANDW = (217, 194, 154)
TILE = TURQ
DAWNC = (238, 214, 190)
WALLC = (222, 200, 160)
DOMEC = (70, 168, 170)
EVE = (36, 52, 104)
TINK_CARD = dict(size=100, x=960, y=200)      # cards 1 and 2: same words, same size, same place


def card(txt, t0, size=100, x=960, y=200, dur=1.6, t_out=None):
    return dict(txt=txt, size=size, x=x, y=y, t0=t0, dur=dur, t_out=t_out, bold=True, knock=True)


# ================================================================== S0 Glow Films
S0 = scene('glow', start_v=0.0, build=b_glow, cam=camk([(0.0, (1.04, 960, 560)), (4.3, (1.0, 960, 540))]),
           texts=[dict(txt='Glow Films', size=124, bold=True, x=960, y=610, t0=1.0, dur=1.0)])


# ================================================================== small pieces
def smoke_cloud(x, y, s=1.0, a=1.0, L=20, k=1.0):
    """a small dark cloud of smoke: three puffs and two rising wisps"""
    circ = [(x - 60 * s, y + 10 * s, 46 * s), (x, y - 18 * s, 58 * s), (x + 62 * s, y + 6 * s, 44 * s)]
    P = cloud_outline(circ, (x, y))
    m = max(2, int(len(P) * min(1, k)))
    out = [('w', P, SMOKEC, 0.55 * a * min(1, k * 1.5), L), ('s', P[:m], 2.4, a, L + 1)]
    for j, dx in enumerate((-30, 30)):
        Q = smooth((x + dx * s, y - 60 * s), (x + (dx + 14) * s, y - 100 * s), (x + (dx - 6) * s, y - 140 * s),
                   (x + (dx + 10) * s, y - 176 * s))
        if k > 0.6:
            out.append(('s', cut(Q, min(1, (k - 0.6) / 0.4)), 1.8, 0.7 * a, L + 1))
    return out


def cloud_outline(circles, c, n=140):
    pts = []
    for kk in range(n):
        th = 2 * math.pi * kk / n
        d = np.array([math.cos(th), math.sin(th)])
        best = 0.0
        for (x, y, r) in circles:
            o = np.array([x - c[0], y - c[1]])
            b = o @ d
            disc = b * b - (o @ o - r * r)
            if disc >= 0:
                best = max(best, b + math.sqrt(disc))
        pts.append((c[0] + d[0] * best, c[1] + d[1] * best))
    pts.append(pts[0])
    return np.array(pts)


def sun_items(x, y, r=70, a=1.0, L=20, k=1.0, rays=True, clip=None):
    out = []
    P = ellpoly(x, y, r, r, 60)
    if clip is not None:
        P = P[P[:, 1] <= clip]
        if len(P) < 3:
            return out
    m = max(2, int(len(P) * min(1, k)))
    out += [('w', P, SAFF, 0.7 * a * min(1, k * 1.5), L), ('s', P[:m], 2.6, a, L + 1)]
    if rays and k > 0.7:
        q = min(1, (k - 0.7) / 0.3)
        for j in range(10):
            an = math.radians(j * 36 - 90)
            p0 = (x + (r + 18) * math.cos(an), y + (r + 18) * math.sin(an))
            p1 = (x + (r + 18 + 26 * q) * math.cos(an), y + (r + 18 + 26 * q) * math.sin(an))
            if clip is None or max(p0[1], p1[1]) <= clip:
                out.append(('s', np.array([p0, p1]), 2.4, a, L + 1))
    return out


def petals_items(u, x0, x1, y0, y1, n=40, a=1.0, L=80, seed=3, t0=0.0, speed=60):
    """rose petals drifting down over the frame"""
    rng = np.random.default_rng(seed)
    out = []
    if u < t0:
        return out
    k = min(1.0, (u - t0) / 1.0)
    for i in range(n):
        if rng.uniform() > k + 0.02:
            rng.uniform(size=4)
            continue
        x = rng.uniform(x0, x1)
        yb = rng.uniform(y0 - 300, y1)
        ph = rng.uniform(0, 6.28)
        y = y0 + ((yb - y0 + (u - t0) * speed * rng.uniform(0.7, 1.3)) % (y1 - y0 + 300)) - 150
        xx = x + 18 * math.sin(u * 1.3 + ph)
        ang = u * 2 + ph
        for P in petal(xx, y, ang, 1.0):
            out.append(('s', P, 1.3, 0.8 * a, L))
        out.append(('w', ellpoly(xx, y, 8, 5, 10), ROSEP, 0.75 * a, L))
    return out


# ##################################################################################################################
# Is That So? (Wisdom Tales). Everything above this line is the shared machinery of the earlier Wisdom Tales films.
# Shot numbers follow /mnt/project-files/wisdom-tales/is-that-so/story-plan.md section 5.
# ##################################################################################################################
import figs_is as I
from figs_is import STRAW, PERSIMMON, PLUM, OCHRE, SHUN, PINE, RIDGE, MOTHER, FATHER, LANTERN


def V(k):
    return v(T(k))


def snap(u, keys):
    val = keys[0][1]
    for t, x in keys:
        if u >= t:
            val = x
    return val


def pre_items(sk, i0):
    sk.items[i0:] = [it[:-2] + (-50.0, it[-1]) for it in sk.items[i0:]]


def recol(F, col):
    """a figure with its robe wash in another colour (the neighbours: ochre when they honour him, grey when they
    turn their backs)"""
    for p in F.parts:
        if p['k'] == 'w' and tuple(p['col']) in (I.OCHRE, I.SHUN):
            p['col'] = col
    return F


def jfig(u, kind, x, y, s=0.9, f=1, layer=40, seed=7, t_rev=None, bow=0.0, tilt=0.0, col=None, speed=9000, **kw):
    F = I.jp(kind, col=col, **kw)
    return dynfig(u, t_rev, F, x, y, layer=layer, seed=seed, s=s, f=f, bow=bow, tilt=tilt, neck=I.J_NECK, speed=speed)


def jwalk(u, kind, x, y, s=0.9, f=1, period=1.2, amp=0.6, layer=40, seed=7, **kw):
    st, lift, bob = gait(u, period, amp)
    return jfig(u, kind, x, y + bob * s, s=s, f=f, layer=layer, seed=seed, stride=st, lift=lift, **kw)


def kfig(u, kind, x, y, s=0.9, f=1, layer=40, seed=7, bow=0.0, tilt=0.0, **kw):
    F = I.jp_kneel(kind, **kw)
    return dynfig(u, None, F, x, y, layer=layer, seed=seed, s=s, f=f, bow=bow, tilt=tilt, waist=-70, pivot=(0, -70),
                  neck=I.K_NECK)


def hk_seat(u, x, y, s=0.9, f=-1, layer=40, t_rev=None, tilt=0.0, bow=0.0, speed=9000, **kw):
    return dynfig(u, t_rev, I.hakuin_seated(**kw), x, y, layer=layer, seed=11, s=s, f=f, tilt=tilt, bow=bow, speed=speed,
                  waist=-90, pivot=(8, -90), neck=I.M_NECK)


def hk_stand(u, x, y, s=0.9, f=-1, layer=40, tilt=0.0, bow=0.0, walk=False, period=1.5, amp=0.5, **kw):
    st, lift, bob = gait(u, period, amp) if walk else (0.0, (0.0, 0.0), 0.0)
    return dynfig(u, None, I.hakuin_standing(stride=st, lift=lift, **kw), x, y + bob * s, layer=layer, seed=11, s=s,
                  f=f, tilt=tilt, bow=bow, neck=I.H_NECK)


def hand_w(kind, hand, x, y, s=0.9, f=1, kneel=False):
    """world point of a named hand"""
    if kneel:
        hx, hy = I.KHANDS[hand] if isinstance(hand, str) else hand
        return (x + f * hx * s, y + hy * s * (0.96 if I.KIT[kind][5] < 0.95 else 1.0))
    hx, hy = I.HANDS[hand] if isinstance(hand, str) else hand
    h = I.KIT[kind][5]
    return (x + f * hx * s * (0.8 if kind == 'boy' else 1.0), y + hy * s * h)


def dip(u, t0, a=0.22, d=1.0):
    """his one small head dip (the same for a bow, a turned back and a shut door): down and back up"""
    if u < t0 or u > t0 + d:
        return 0.0
    return a * math.sin(math.pi * (u - t0) / d)


def bow_env(u, t0, a=0.6, down=0.6, hold=0.6, up=0.6):
    if u < t0:
        return 0.0
    if u < t0 + down:
        return a * ss((u - t0) / down)
    if u < t0 + down + hold:
        return a
    return a * (1 - ss((u - t0 - down - hold) / up))


def cardtxt(txt, t0, x=1220, y=160, size=96, dur=1.4):
    return dict(txt=txt, size=size, x=x, y=y, t0=t0, dur=dur, bold=True, knock=True)


# ================================================================== palette pieces
SANDG = (226, 214, 186)
SKYB = (205, 220, 232)
WALLW = (232, 218, 190)
REED = (196, 172, 120)
GREYW = (196, 196, 192)
EVEP = (246, 200, 170)
EVEB = (176, 196, 226)

# ================================================================== location A: the temple yard (one drawing, three framings)
GY = 790              # ground line (about 73% of the frame)
STEP_Y = 735          # top of the wide step: Hakuin's seat for the whole film
STEP = (1250, 1740)
VER_Y = 698           # the veranda floor behind the step
HALL_X = 1520
HX = 1420             # where he sits
LANT_X = 1840
PINE_X = 300
MTN_X = 820
WIDE = (1.0, 960, 540)
MED = (1.5, 1200, 590)
LOW = (2.0, 1240, 640)
CLOSE = (3.0, 1395, 565)
MX, FX = 1150, 1040
MXK, FXK = MX - 40, FX - 40      # kneeling, they sit back a little from where they stood   # where the parents stand (shots 7 to 10) and kneel (17, 18)
DX = 880              # the young woman behind them (17, 18, 20, 21)
VX1, VX2 = 1000, 1110 # the two neighbours who bring offerings (3, 22)
CARD = dict(x=1120, y=150, size=92)      # cards 1 and 2: the same words, the same place, the same size


def mountain_pts():
    return smooth((MTN_X - 300, 470), (MTN_X - 120, 380), (MTN_X - 22, 300), (MTN_X, 292), (MTN_X + 22, 300),
                  (MTN_X + 120, 380), (MTN_X + 300, 470))


def b_yard(pre=True, t_draw=0.0, evening=False):
    def b(sk, S):
        i0 = len(sk.items)
        t = t_draw
        sk.on(0)
        sk.at(t)
        sk.wash(np.array([(-700, -400), (2700, -400), (2700, GY), (-700, GY)]), SKYB, 0.16, dur=1.0)
        sk.on(3)
        # the ground line first: everything stands on it
        sk.add(smooth((-600, GY), (960, GY - 3), (2600, GY)), w=2.6, dur=0.7)
        sk.wash(np.array([(-700, GY), (2700, GY), (2700, 1500), (-700, 1500)]), SANDG, 0.42, dur=0.9)
        # the step (his seat), the veranda behind it, then the hall and its roof
        sk.at(t + 0.4)
        sk.on(12)
        st = np.array([(STEP[0], STEP_Y), (STEP[1], STEP_Y), (STEP[1], GY), (STEP[0], GY)], float)
        sk.occ(st)
        sk.add(np.vstack([st, st[:1]]), w=2.6, dur=0.5)
        sk.add(seg((STEP[0] + 6, STEP_Y + 10), (STEP[1] - 6, STEP_Y + 10)), w=1.3, a=0.5, dur=0.2)
        sk.wash(st, (176, 140, 100), 0.5)
        sk.on(6)
        vf = np.array([(HALL_X - 30, VER_Y), (2600, VER_Y), (2600, GY), (HALL_X - 30, GY)], float)
        sk.occ(vf)
        sk.add(seg((HALL_X - 30, VER_Y), (2600, VER_Y)), w=2.6, dur=0.3)
        sk.add(seg((HALL_X - 30, VER_Y), (HALL_X - 30, STEP_Y)), w=2.2, dur=0.1)
        sk.wash(vf, (170, 136, 98), 0.5)
        for k in range(10):
            xx = HALL_X - 10 + 60 * k
            sk.add(seg((xx, VER_Y + 6), (xx, STEP_Y - 4)), w=1.2, a=0.5, dur=0.03, adv=0.4)
        sk.on(4)
        for k, xx in enumerate((HALL_X + 30, HALL_X + 240, HALL_X + 450)):
            sk.add(seg((xx, VER_Y), (xx, 452)), w=2.6, dur=0.2)
            sk.add(seg((xx + 14, VER_Y), (xx + 14, 452)), w=1.6, a=0.7, dur=0.15)
            sk.wash(np.array([(xx, VER_Y), (xx + 14, VER_Y), (xx + 14, 452), (xx, 452)]), (150, 108, 76), 0.55)
        for (a_, b_) in ((HALL_X + 44, HALL_X + 240), (HALL_X + 254, HALL_X + 450)):
            Pn = np.array([(a_, 470), (b_, 470), (b_, VER_Y - 4), (a_, VER_Y - 4)], float)
            sk.add(np.vstack([Pn, Pn[:1]]), w=1.8, dur=0.2)
            sk.wash(Pn, (246, 240, 224), 0.7)
            for j in range(1, 4):
                xx = a_ + (b_ - a_) * j / 4
                sk.add(seg((xx, 474), (xx, VER_Y - 8)), w=1.0, a=0.55, dur=0.03, adv=0.4)
            for j in range(1, 5):
                yy = 470 + (VER_Y - 474) * j / 5
                sk.add(seg((a_ + 4, yy), (b_ - 4, yy)), w=1.0, a=0.55, dur=0.03, adv=0.4)
        sk.on(8)
        roof = smooth((HALL_X - 50, 468), (HALL_X + 60, 448), (HALL_X + 260, 372), (HALL_X + 520, 338), (2400, 330))
        eave = smooth((HALL_X - 50, 468), (HALL_X + 60, 462), (2400, 456))
        rp = np.vstack([roof, eave[::-1]])
        sk.occ(rp)
        sk.add(roof, w=3.0, dur=0.5)
        sk.add(eave, w=2.6, dur=0.4)
        for k in range(14):
            xx = HALL_X + 20 + 50 * k
            ty = np.interp(xx, roof[:, 0], roof[:, 1])
            sk.add(seg((xx, ty + 5), (xx, 452)), w=1.2, a=0.55, dur=0.03, adv=0.35)
        sk.wash(rp, (120, 122, 138), 0.5)
        # the stone lantern beside the step
        sk.at(t + 1.3)
        sk.on(10)
        s_ = 0.72
        x, y = LANT_X, GY
        sk.add(poly((x - 34 * s_, y), (x + 34 * s_, y), (x + 26 * s_, y - 16 * s_), (x - 26 * s_, y - 16 * s_), (x - 34 * s_, y)), w=2.2, dur=0.1)
        sk.add(seg((x - 10 * s_, y - 16 * s_), (x - 10 * s_, y - 100 * s_)), w=2.2, dur=0.08)
        sk.add(seg((x + 10 * s_, y - 16 * s_), (x + 10 * s_, y - 100 * s_)), w=2.2, dur=0.08)
        sk.add(poly((x - 30 * s_, y - 100 * s_), (x + 30 * s_, y - 100 * s_), (x + 24 * s_, y - 112 * s_), (x - 24 * s_, y - 112 * s_), (x - 30 * s_, y - 100 * s_)), w=2.0, dur=0.1)
        box = np.array([(x - 22 * s_, y - 112 * s_), (x - 22 * s_, y - 160 * s_), (x + 22 * s_, y - 160 * s_), (x + 22 * s_, y - 112 * s_)])
        sk.occ(np.vstack([box, [(x + 34 * s_, y), (x - 34 * s_, y)]]))
        sk.add(box, w=2.2, dur=0.1)
        win = np.array([(x - 11 * s_, y - 120 * s_), (x + 11 * s_, y - 120 * s_), (x + 11 * s_, y - 152 * s_), (x - 11 * s_, y - 152 * s_)])
        sk.add(np.vstack([win, win[:1]]), w=1.6, dur=0.06)
        lroof = smooth((x - 46 * s_, y - 158 * s_), (x - 20 * s_, y - 176 * s_), (x, y - 192 * s_), (x + 20 * s_, y - 176 * s_), (x + 46 * s_, y - 158 * s_))
        sk.add(lroof, w=2.4, dur=0.1)
        sk.add(seg((x - 46 * s_, y - 158 * s_), (x + 46 * s_, y - 158 * s_)), w=2.0, dur=0.06)
        sk.add(ell(x, y - 200 * s_, 7 * s_, 9 * s_), w=1.8, dur=0.05)
        sk.wash(np.array([(x - 34 * s_, y), (x + 34 * s_, y), (x + 30 * s_, y - 192 * s_), (x - 30 * s_, y - 192 * s_)]), (160, 160, 158), 0.3)
        # the far ridge and the one cone mountain, very faint
        sk.at(t + 1.7)
        sk.on(1)
        sk.add(smooth((-600, 500), (100, 470), (MTN_X - 300, 470)), w=1.8, a=0.45, dur=0.4)
        M = mountain_pts()
        sk.add(M, w=1.8, a=0.5, dur=0.5)
        sk.add(smooth((MTN_X + 300, 470), (1300, 486), (2000, 470), (2600, 490)), w=1.8, a=0.45, dur=0.4)
        sk.wash(np.vstack([smooth((-600, 500), (100, 470), (MTN_X - 300, 470)), M, smooth((MTN_X + 300, 470), (1300, 486), (2000, 470), (2600, 490)),
                           [(2600, GY), (-600, GY)]]), RIDGE, 0.32)
        for (dx, dy) in ((-14, 312), (0, 306), (14, 314)):          # three small strokes of snow on the cone
            sk.add(seg((MTN_X + dx - 8, dy + 8), (MTN_X + dx + 2, dy)), w=1.5, a=0.6, dur=0.05)
        # the old pine over the path, and the path's two soft lines
        sk.at(t + 2.1)
        sk.on(14)
        pine(sk, PINE_X, GY, h=470, flip=1, a=0.95)
        sk.on(2)
        sk.add(smooth((-300, 1060), (120, 920), (520, 838), (900, 806)), w=1.8, a=0.6, dur=0.4)
        sk.add(smooth((-300, 900), (100, 850), (480, 816), (860, 797)), w=1.6, a=0.55, dur=0.4)
        sk.wash(np.vstack([smooth((-300, 1060), (120, 920), (520, 838), (900, 806)), smooth((-300, 900), (100, 850), (480, 816), (860, 797))[::-1]]),
                (210, 190, 150), 0.25)
        tufts(sk, -200, 1200, GY + 3, 9, a=0.6)
        if pre:
            pre_items(sk, i0)
    return b


def yard_season(u, t0, per=1.0):
    """four season washes on the pine, the mountain and the ground, each held about a second (shot 14)"""
    out = []
    k = (u - t0) / per
    if k < 0 or k > 4.6:
        return out
    i = min(3, int(k))
    fade = min(1.0, (k - i) / 0.3) if i == 0 else 1.0
    if k > 4.0:
        fade = max(0.0, 1 - (k - 4.0) / 0.6)
    sc = 470 / 300.0
    pads = [(-60, -150, 70, 22), (50, -210, 80, 24), (-30, -268, 70, 22), (30, -300, 56, 18), (-80, -220, 50, 16)]
    pad_polys = [ellpoly(PINE_X + px * sc, GY + py * sc - 4, rx * sc * 0.95, ry * sc * 1.1, 24) for (px, py, rx, ry) in pads]
    M = np.vstack([mountain_pts(), [(MTN_X + 300, 471)]])
    ground = np.array([(-600, GY), (2600, GY), (2600, 1300), (-600, 1300)])
    cols = [((250, 252, 255), (236, 240, 246), (236, 240, 246)),    # winter: white
            ((196, 222, 160), (200, 224, 190), (204, 226, 170)),    # spring: pale green
            ((96, 150, 80), (150, 186, 150), (150, 190, 110)),      # summer: deep green
            ((214, 186, 110), (210, 196, 160), (220, 196, 130))]    # autumn: thin straw
    cp, cm, cg = cols[i]
    out += [('w', P_, cp, 0.55 * fade, 20) for P_ in pad_polys] + [('w', M, cm, 0.35 * fade, 2), ('w', ground, cg, 0.28 * fade, 4)]
    if i == 0:     # white dots of snow on the pine
        rng = np.random.default_rng(5)
        for _ in range(30):
            P_ = pad_polys[rng.integers(0, len(pad_polys))]
            x, y = P_[rng.integers(0, len(P_))] * 0.8 + P_.mean(0) * 0.2
            out.append(('w', ellpoly(x, y, 5, 4, 8), (255, 255, 255), 0.95 * fade, 22))
            out.append(('s', ell(x, y, 5, 4, 0, 8), 1.0, 0.35 * fade, 22))
    return out


def yard_evening(out, u, cam, lantern=True):
    yy, xx = grid()
    k = np.clip((yy / H - 0.25) / 0.6, 0, 1)[..., None]
    col = (1 - k) * (np.array(EVEB, np.float32) / 255.0) + k * (np.array(EVEP, np.float32) / 255.0)
    T_ = 1 - 0.32 * (1 - col)
    out = out * T_
    if lantern:
        lx, ly = to_screen((LANT_X, GY - 98), cam)
        r = 60 * cam[0]
        g = np.exp(-((xx - lx) ** 2 + (yy - ly) ** 2) / (r * r))[..., None]
        out = out * (1 - 0.25 * g) + np.array([255, 214, 140], np.float32) * 0.25 * g
    return out


def lantern_lit(a=1.0):
    s_ = 0.72
    win = np.array([(LANT_X - 11 * s_, GY - 120 * s_), (LANT_X + 11 * s_, GY - 120 * s_), (LANT_X + 11 * s_, GY - 152 * s_),
                    (LANT_X - 11 * s_, GY - 152 * s_)])
    return [('w', win, (244, 176, 70), 0.95 * a, 30), ('w', ellpoly(LANT_X, GY - 98, 9, 12, 16), (250, 200, 110), 0.6 * a, 30)]


def seat_props(u, t_rev=None):
    """his bowl and his sandals beside him on the step: all he owns that we can see"""
    if t_rev is not None and u < t_rev:
        return []
    k = 1.0 if t_rev is None else min(1.0, (u - t_rev) / 0.5)
    out = I.bowl_items(HX + 150, STEP_Y, 1.0, L=30) + I.sandals_items(HX + 200, STEP_Y, 1.0, L=30)
    return fade(out, k) if k < 1 else out


# ================================================================== location B: the village lane
GYB = 790
WALL_TOP = 540
HOUSES = ((120, 620), (680, 1250), (1300, 1820))
DOOR1 = (380, 470)                 # on the first house (shot 11's door)
DOORS = ((1130, 1220), (1350, 1440), (1600, 1690))    # the three doors of the mornings (shot 13)
COUNTER = (700, 1060, 680)
POLES = (690, 1080)
LANT_B = (1084, 508)
FAR_T = (1720, 414)


def b_lane(pre=True, grey=False, t_draw=0.0):
    wall = GREYW if grey else WALLW
    reed = (172, 172, 168) if grey else REED
    def b(sk, S):
        i0 = len(sk.items)
        t = t_draw
        sk.on(0)
        sk.at(t)
        sk.wash(np.array([(-700, -400), (2700, -400), (2700, GYB), (-700, GYB)]), (210, 212, 214) if grey else SKYB,
                0.2 if grey else 0.16, dur=1.0)
        sk.on(3)
        sk.add(smooth((-600, GYB), (960, GYB - 3), (2600, GYB)), w=2.6, dur=0.7)
        sk.wash(np.array([(-700, GYB), (2700, GYB), (2700, 1500), (-700, 1500)]), (204, 202, 196) if grey else SANDG, 0.42, dur=0.9)
        # three house fronts
        sk.at(t + 0.6)
        for j, (a_, b_) in enumerate(HOUSES):
            sk.on(5)
            P = np.array([(a_, GYB), (b_, GYB), (b_, WALL_TOP), (a_, WALL_TOP)], float)
            sk.occ(P)
            sk.add(np.vstack([P, P[:1]]), w=2.4, dur=0.4)
            sk.wash(P, wall, 0.55)
            for xx in np.arange(a_ + 90, b_ - 40, 140):
                sk.add(seg((xx, WALL_TOP + 6), (xx, GYB - 4)), w=1.4, a=0.6, dur=0.05, adv=0.4)
            R_ = np.array([(a_ - 36, WALL_TOP + 6), (b_ + 36, WALL_TOP + 6), (b_ - 10, WALL_TOP - 104), (a_ + 10, WALL_TOP - 104)], float)
            sk.on(7)
            sk.occ(R_)
            sk.add(np.vstack([R_, R_[:1]]), w=2.6, dur=0.4)
            sk.wash(R_, reed, 0.6)
            for xx in np.arange(a_ - 20, b_ + 30, 22):
                xt = a_ + 10 + (xx - (a_ - 36)) * (b_ - a_ - 20) / (b_ - a_ + 72)
                sk.add(seg((xx, WALL_TOP + 2), (xt, WALL_TOP - 100)), w=1.0, a=0.45, dur=0.02, adv=0.25)
        # the doors
        sk.on(6)
        for (a_, b_) in (DOOR1,) + DOORS:
            D = np.array([(a_, GYB - 2), (b_, GYB - 2), (b_, 590), (a_, 590)], float)
            sk.add(np.vstack([D, D[:1]]), w=2.0, dur=0.15)
            sk.wash(D, (200, 196, 190) if grey else (214, 196, 160), 0.5)
            for yy in (640, 690, 740):
                sk.add(seg((a_ + 4, yy), (b_ - 4, yy)), w=1.0, a=0.5, dur=0.02, adv=0.3)
            sk.add(seg(((a_ + b_) / 2, 594), ((a_ + b_) / 2, GYB - 6)), w=1.2, a=0.6, dur=0.03)
        # the food stall: the counter (before anyone stands behind it), bowls and the covered pot, the awning, the lantern
        sk.at(t + 1.8)
        sk.on(30)
        c0, c1, ct = COUNTER
        C = np.array([(c0, ct), (c1, ct), (c1, GYB), (c0, GYB)], float)
        sk.occ(C)
        sk.add(np.vstack([C, C[:1]]), w=2.6, dur=0.4)
        sk.add(seg((c0 - 10, ct), (c1 + 10, ct)), w=2.8, dur=0.2)
        sk.wash(C, (176, 150, 112) if not grey else (176, 174, 168), 0.6)
        for xx in np.arange(c0 + 60, c1 - 20, 80):
            sk.add(seg((xx, ct + 8), (xx, GYB - 6)), w=1.2, a=0.5, dur=0.03, adv=0.4)
        sk.on(32)
        for xx in (740, 800, 860):
            for it in I.bowl_items(xx, ct - 2, 1.0, L=32, col=(196, 150, 100) if not grey else (180, 178, 172)):
                if it[0] == 'w':
                    sk.wash(it[1], it[2], it[3])
                elif it[0] == 'f':
                    sk.occ(it[1])
                else:
                    sk.add(it[1], w=it[2], a=it[3], dur=0.08)
        px, py = 990, ct - 2
        pot = smooth((px - 40, py), (px - 46, py - 30), (px - 36, py - 56), (px + 36, py - 56), (px + 46, py - 30), (px + 40, py))
        sk.occ(np.vstack([pot, pot[:1]]))
        sk.add(pot, w=2.4, dur=0.2)
        sk.wash(pot, (120, 96, 80) if not grey else (150, 150, 148), 0.6)
        lid = smooth((px - 38, py - 56), (px - 20, py - 74), (px + 20, py - 74), (px + 38, py - 56))
        sk.occ(np.vstack([lid, [(px - 38, py - 56)]]))
        sk.add(lid, w=2.2, dur=0.15)
        sk.add(ell(px, py - 78, 6, 4), w=2.0, dur=0.05)
        sk.wash(np.vstack([lid, [(px - 38, py - 56)]]), (150, 120, 96) if not grey else (160, 160, 158), 0.55)
        sk.on(34)
        for xx in POLES:
            sk.add(seg((xx, GYB), (xx, 420)), w=2.6, dur=0.15)
        if pre:
            pre_items(sk, i0)
        i1 = len(sk.items)
        # the far temple roof and the top of the pine, with the cone behind, over the house roofs
        sk.at(t + 2.8)
        sk.on(1)
        fx, fy = FAR_T
        M = smooth((fx - 360, 330), (fx - 120, 230), (fx - 30, 176), (fx, 170), (fx + 30, 176), (fx + 120, 230), (fx + 360, 330))
        sk.add(M, w=1.6, a=0.45, dur=0.3)
        sk.wash(np.vstack([M, [(fx + 360, 440), (fx - 360, 440)]]), RIDGE, 0.3)
        for (dx, dy) in ((-10, 186), (0, 182), (10, 188)):
            sk.add(seg((fx + dx - 6, dy + 6), (fx + dx + 2, dy)), w=1.3, a=0.55, dur=0.04)
        sk.on(2)
        body = np.array([(fx - 62, fy + 4), (fx + 62, fy + 4), (fx + 62, fy + 40), (fx - 62, fy + 40)], float)
        sk.occ(body)
        sk.add(np.vstack([body, body[:1]]), w=1.6, a=0.7, dur=0.1)
        sk.wash(body, (196, 160, 130), 0.35)
        tr = smooth((fx - 104, fy - 6), (fx - 84, fy - 4), (fx - 50, fy - 22), (fx, fy - 40), (fx + 50, fy - 22),
                    (fx + 84, fy - 4), (fx + 104, fy - 6))
        ev = smooth((fx - 104, fy - 6), (fx - 60, fy + 4), (fx + 60, fy + 4), (fx + 104, fy - 6))
        tp = np.vstack([tr, ev[::-1]])
        sk.occ(tp)
        sk.add(tr, w=2.0, a=0.85, dur=0.2)
        sk.add(ev, w=1.6, a=0.8, dur=0.15)
        sk.add(seg((fx - 8, fy - 42), (fx + 8, fy - 42)), w=1.8, a=0.8, dur=0.05)
        sk.wash(tp, (120, 122, 138), 0.5)
        pine(sk, fx - 150, fy + 60, h=150, flip=1, a=0.75)
        sk.add(smooth((fx + 70, fy - 10), (fx + 82, fy - 40), (fx + 74, fy - 70), (fx + 90, fy - 104)), w=1.0, a=0.35, dur=0.1)        # a thin thread of chimney smoke
        if pre:
            pre_items(sk, i1)
    return b


def awning_items(drop=0.0, grey=False, L=36):
    """the short cloth awning over the stall; drop 0..1 pulls its front edge down like a blind (shot 11)"""
    y0, y1 = 420, 480 + 170 * drop
    P = np.array([(POLES[0] - 24, y0), (POLES[1] + 24, y0), (POLES[1] + 30, y1), (POLES[0] - 30, y1)], float)
    edge = wave(POLES[0] - 30, POLES[1] + 30, y1, 6, 60)
    col = (126, 136, 170) if not grey else (166, 166, 164)
    return [('f', P, 1.0, L), ('w', P, col, 0.55, L), ('s', np.vstack([P[3], P[0], P[1], P[2]]), 2.4, 1.0, L + 1),
            ('s', edge, 2.0, 1.0, L + 1)]


def lane_lantern(lit=1.0, L=38):
    x, y = LANT_B
    P = ellpoly(x, y, 15, 21, 20)
    out = [('s', np.array([(x, 470), (x, y - 21)]), 1.4, 1.0, L), ('f', P, 1.0, L), ('s', ell(x, y, 15, 21), 1.8, 1.0, L + 1),
           ('s', seg((x - 13, y - 8), (x + 13, y - 8)), 1.0, 0.6, L + 1), ('s', seg((x - 13, y + 8), (x + 13, y + 8)), 1.0, 0.6, L + 1)]
    out.append(('w', P, (246, 240, 228), 0.6, L))
    if lit > 0:
        out.append(('w', ellpoly(x, y, 12, 17, 16), (244, 176, 70), 0.9 * lit, L + 1))
        out.append(('w', ellpoly(x, y, 70, 70, 24), LANTERN, 0.22 * lit, L - 2))
    return out


# ================================================================== S0 Glow Films (shared)


# ================================================================== S1 hook: paper insert; the village turns its back; three blanks
def b_hook(sk, S):
    sk.on(5)
    sk.at(0.0)
    sk.add(seg((560, 720), (1360, 720)), w=2.4, dur=0.45)


def d_hook(u, S):
    tt, t3 = S.L(T('turned')), S.L(T('three'))
    out = hk_seat(u, 960, 720, s=0.85, f=-1, t_rev=0.0, speed=9000)
    turned = u > tt + 0.15
    col = SHUN if turned else OCHRE
    for j, (x, f0, kind) in enumerate(((620, 1, 'villager'), (760, 1, 'villager2'), (1250, -1, 'villager'))):
        bw = 0.0 if turned else 0.55
        out += dynfig(u, None if turned else 0.1 + 0.06 * j, recol(I.jp(kind, near='fold'), col), x, 720, layer=40,
                      seed=13 + j, s=0.85, f=(-f0 if turned else f0), bow=bw, neck=I.J_NECK, speed=30000)
    if u > t3:
        k = min(1.0, (u - t3) / 0.9)
        for j in range(3):
            kk = min(1.0, max(0.0, k * 3 - j))
            if kk > 0:
                x0 = 1020 + 44 * j
                out.append(('s', np.array([(x0, 470), (x0 + 28 * kk, 470)]), 3.0, 1.0, 60))
    return out


S1 = scene('hook', start_v=v(0.0), build=b_hook, dyn=d_hook, seed=3, speed=4200)
S1._cam = camk([(0.0, (1.12, 960, 560)), (S1.L(T('three_e')) + 2.0, (1.22, 980, 560))])
_tt = S1.L(min(g[0] for g in GAPS if g[0] > T('three'))) - 0.05      # the hold after the hook sentence
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=110, t0=_tt + 0.1, dur=0.7, knock=True),
            dict(txt='Is That So?', size=124, bold=True, x=960, y=222, t0=_tt + 0.35, dur=1.1, knock=True)]


# ================================================================== S2 the yard drawn stroke by stroke; he sits on his step
def d_master(u, S):
    ts = S.L(T('simply'))
    out = hk_seat(u, HX, STEP_Y, t_rev=S.L(T('named')) - 0.2)
    out += seat_props(u, ts + 0.3)
    return out


S2 = scene('master', start_v=V('longago') - 0.4, build=b_yard(pre=False), dyn=d_master, seed=5, speed=4200)
S2._cam = camk([(0.0, (1.5, 860, 500)), (S2.L(T('named')) - 0.4, (1.5, 1200, 590))])


# ================================================================== S3 the wide yard; the village honours him
def d_honour(u, S):
    tp = S.L(T('people'))
    out = []
    arr = (0.1 + (VX1 + 80) / 300, 0.5 + (VX2 + 80) / 300)        # when each neighbour reaches the centre
    t_bow = arr[1] + 0.3
    t_set = t_bow + 1.2
    # two neighbours come up the path, stop at centre, bow; offerings set down before the step
    for j, (x_end, kind, seed) in enumerate(((VX1, 'villager', 21), (VX2, 'villager2', 22))):
        t0 = 0.1 + 0.4 * j
        x = min(x_end, -80 + 300 * (u - t0))
        bw = bow_env(u, t_bow + 0.15 * j, 0.55, 0.5, 0.8, 0.5)
        if x < x_end:
            out += jwalk(u, kind, x, GY + 6, f=1, seed=seed, near='side')
        else:
            out += jfig(u, kind, x_end, GY + 6, f=1, seed=seed, near='offer' if t_bow - 0.1 < u < t_set + 0.3 else 'fold', bow=bw)
    if u > t_set:
        out += I.radish_items(1214, GY + 4, 1.0, L=50) + I.rice_items(1262, GY + 4, 1.0, L=50)
    out += hk_seat(u, HX, STEP_Y, tilt=dip(u, t_bow + 0.3))
    out += seat_props(u)
    # a third neighbour and a child pass along the path and bow as they go
    if u > tp - 0.6:
        for j, (kind, seed, dx) in enumerate((('villager', 23, 0), ('boy', 24, -90))):
            x = -120 + dx + 200 * (u - tp + 0.6)
            if -150 < x < 900:
                out += jwalk(u, kind, x, GY + 24, f=1, seed=seed, layer=46, near='side', bow=bow_env(u, tp + 1.6, 0.4, 0.4, 0.3, 0.4))
    return out


S3 = scene('honour', start_v=V('whole') - 0.3, build=b_yard(), dyn=d_honour, seed=5, speed=99999)
S3._cam = camk([(0.0, WIDE)])


# ================================================================== S4 the lane drawn stroke by stroke; the stall; the news
FL_X, ML_X, DL_X = 740, 1022, 884      # father, mother, daughter behind the counter


def d_stall(u, S):
    td, to = S.L(T('daughter')), S.L(T('oneday'))
    out = []
    if u > 2.4:
        out = awning_items() + lane_lantern(min(1.0, max(0.0, (u - 2.8) / 0.6)) if u > 2.8 else 0.0)
        if u < 2.9:
            out = fade(out, (u - 2.4) / 0.5)
    news = u > to + 0.6
    # the father at the left end, the mother at the right ladling from the pot
    fr = 1 if news else -1
    out += jfig(u, 'father', FL_X, GYB, f=fr, layer=20, seed=31, t_rev=3.2, near='stall' if not news else 'side',
                tilt=0.05 if news else 0.0)
    lad = 'ladle' if not news else (78, -200)
    hy = (-212 - 12 * abs(math.sin(u * 2.2))) if not news else -228
    out += jfig(u, 'mother', ML_X, GYB, f=-1, layer=20, seed=32, t_rev=3.4, near=(78, hy))
    hx, hyw = hand_w('mother', (78, hy), ML_X, GYB, f=-1)
    if u > 3.6:
        out.append(('s', np.array([(hx + 2, hyw + 4), (hx - 18, hyw + 40)]), 2.2, 1.0, 26))
        out.append(('s', arc(hx - 22, hyw + 44, 8, 5, 0, 180), 1.8, 1.0, 26))
    # the daughter: in on the second sentence, wiping a bowl; on the news her hands stop, she sets it down
    if u > td:
        if not news:
            out += jfig(u, 'young', DL_X, GYB, f=1, layer=21, seed=33, t_rev=td, near='wipe', far='wipe')
            bx, by = hand_w('young', 'wipe', DL_X, GYB, f=1)
            out += I.bowl_items(bx + 6, by + 12, 1.0, L=28)
        else:
            out += jfig(u, 'young', DL_X, GYB, f=1, layer=21, seed=33, near='fold', far='fold', eyes='down',
                        tilt=0.22 * ss(min(1, (u - to - 0.6) / 0.8)))
            out += I.bowl_items(DL_X + 40, COUNTER[2] - 2, 1.0, L=33)
    return out


S4 = scene('stall', start_v=V('near') - 0.4, build=b_lane(pre=False), dyn=d_stall, seed=7, speed=4200)
S4._cam = camk([(0.0, (1.15, 700, 560)), (3.6, (1.15, 900, 580)), (S4.L(T('oneday')), (1.15, 900, 580)),
                (S4.L(T('oneday_e')) + 0.6, (1.3, 890, 600))])


# ================================================================== S5 the three-shot: "Who is the father?"
P5F, P5M, P5D = 850, 960, 1300      # father, mother (side by side at the left), the daughter alone at the right


def d_who(u, S):
    tw = S.L(T('who'))
    out = awning_items() + lane_lantern(1.0)
    out += I.bowl_items(DL_X + 40, COUNTER[2] - 2, 1.0, L=33)
    out += jfig(u, 'father', P5F, GYB, f=1, layer=50, seed=31, brow='angry', near='demand' if u > tw else 'side')
    out += jfig(u, 'mother', P5M, GYB, f=1, layer=52, seed=32, brow='angry', near='apron', far='apron')
    out += jfig(u, 'young', P5D, GYB, f=-1, layer=50, seed=33, near='fold', far='fold', eyes='down', tilt=0.22)
    return out


S5 = scene('who', start_v=V('furious') - 0.3, build=b_lane(), dyn=d_who, seed=7, speed=99999)
S5._cam = camk([(0.0, (1.6, 1090, 590))])


# ================================================================== S6 close on her; the lie; the far temple roof
def d_lie(u, S):
    out = awning_items() + lane_lantern(1.0)
    out += jfig(u, 'young', P5D, GYB, f=-1, layer=50, seed=33, near='fold', far='fold', eyes='down', brow='raised',
                tilt=0.28)
    return out


S6 = scene('lie', start_v=V('fright') - 0.3, build=b_lane(), dyn=d_lie, seed=7, speed=99999)
_t6 = lambda k: S6.L(T(k))
S6._cam = camk([(0.0, (2.8, 1290, 585)), (_t6('hakuin1') - 0.3, (2.8, 1290, 585)), (_t6('hakuin1') + 1.6, (2.6, 1700, 410))])


# ================================================================== S7 the parents come up the path with the baby; hard words
PATH_Y = GY + 6


def parents_walk(u, t0, speed=330, mx_end=MX, fx_end=FX, daughter=False):
    """the hurried walk up the path (shots 7 and 17: the same walk to the same spot)"""
    out = []
    xm = min(mx_end, -120 + speed * (u - t0))
    xf = min(fx_end, -240 + speed * (u - t0))
    return xm, xf


def d_shout(u, S):
    ts = S.L(T('shouted'))
    t0 = 0.0
    xm, xf = parents_walk(u, t0)
    out = hk_seat(u, HX, STEP_Y)
    out += seat_props(u)
    arrived = xm >= MX
    if not arrived:
        out += jwalk(u, 'mother', xm, PATH_Y, f=1, seed=32, period=0.8, amp=0.75, near='chest', far='chest', brow='angry', layer=42)
        out += I.baby_items(*hand_w('mother', (60, -206), xm, PATH_Y), s=0.9, L=48, f=1, ang=-0.15)
    else:
        out += jfig(u, 'mother', MX, PATH_Y, f=1, seed=32, near='chest', far='chest', brow='angry', layer=42,
                    bow=0.18 * ss(min(1, max(0, (u - ts - 1.2) / 0.4))))
        out += I.baby_items(*hand_w('mother', (60, -206), MX, PATH_Y), s=0.9, L=48, f=1, ang=-0.15)
    lean = 0.28 * ss(min(1, max(0, (u - ts) / 0.4)))
    if xf < FX:
        out += jwalk(u, 'father', xf, PATH_Y, f=1, seed=31, period=0.8, amp=0.75, near='side', brow='angry', layer=40)
    else:
        out += jfig(u, 'father', FX, PATH_Y, f=1, seed=31, near='side', brow='angry', layer=40, bow=lean,
                    mouth='open' if u > ts else 'flat')
    if u > ts + 0.2:
        out += I.ticks(FX + 80, PATH_Y - 270, 1, 3, s=1.0, L=60, k=min(1, (u - ts - 0.2) / 0.5), a=max(0.0, 1 - (u - ts - 1.4) / 0.4) if u > ts + 1.4 else 1.0)
    if u > ts + 1.1:
        out += I.ticks(MX + 50, PATH_Y - 250, 1, 3, s=1.0, L=60, k=min(1, (u - ts - 1.1) / 0.5))
    return out


S7 = scene('shout', start_v=V('born') - 0.3, build=b_yard(), dyn=d_shout, seed=5, speed=99999)
S7._cam = camk([(0.0, WIDE), (S7.L(T('shouted_e')) + 0.4, (1.12, 1060, 560))])


# ================================================================== S8 the two-shot: "This child is yours. You look after it."
def d_yours(u, S):
    ty, tl = S.L(T('yours')), S.L(T('lookafter'))
    out = hk_seat(u, HX, STEP_Y)
    out += seat_props(u)
    held = u > ty + 0.2
    mh = 'offer' if held else 'chest'
    out += jfig(u, 'mother', MX, PATH_Y, f=1, seed=32, near=mh, far=mh, brow='angry', layer=42)
    bp = hand_w('mother', (90, -188), MX, PATH_Y) if held else hand_w('mother', (60, -206), MX, PATH_Y)
    out += I.baby_items(*bp, s=0.9, L=48, f=1, ang=-0.15 if not held else 0.0)
    out += jfig(u, 'father', FX + 20, PATH_Y, f=1, seed=31, near='point' if u > tl + 0.1 else 'side', brow='angry',
                layer=46 if u > tl + 0.1 else 40, bow=0.15)
    if ty < u < ty + 1.4:
        out += I.ticks(FX + 70, PATH_Y - 262, 1, 2, s=0.8, L=60, k=min(1, (u - ty) / 0.5))
    return out


S8 = scene('yours', start_v=V('yours') - 0.3, build=b_yard(), dyn=d_yours, seed=5, speed=99999)
S8._cam = camk([(0.0, MED)])


# ================================================================== S9 close on Hakuin: the hard words fade before they reach him
def d_listen(u, S):
    out = hk_seat(u, HX, STEP_Y, eyes='open' if u < 1.6 else 'down', tilt=0.0 if u < 1.6 else 0.12 * ss(min(1, (u - 1.6) / 0.6)))
    for j in range(4):
        t0 = 0.05 + 0.4 * j
        z = u - t0
        if 0 < z < 1.4:
            x = 1240 + 90 * z
            a = 1.0 if x < 1310 else max(0.0, 1 - (x - 1310) / 50)
            y = 520 + 14 * (j % 2) - 10
            for k in range(2):
                out.append(('s', np.array([(x, y + 16 * k), (x + 16, y + 16 * k - 3)]), 2.2, a, 60))
    return out


S9 = scene('listen', start_v=V('listened') - 0.3, build=b_yard(), dyn=d_listen, seed=5, speed=99999)
S9._cam = camk([(0.0, CLOSE)])


# ================================================================== S10 the low two-shot: "Is that so?" He takes the child.
def d_take(u, S):
    ti, tt = S.L(T('isthat1')), S.L(T('took'))
    out = []
    tilt = 0.1 * ss(min(1, max(0, (u - ti) / 0.5)))
    took = u > tt + 0.9
    if not took:
        out += hk_seat(u, HX, STEP_Y, near='reach' if u > tt + 0.2 else 'lap', far='reach' if u > tt + 0.2 else None,
                       tilt=tilt)
    else:
        out += hk_seat(u, HX, STEP_Y, near='cradle', baby='small', eyes='down',
                       tilt=tilt + 0.16 * ss(min(1, (u - tt - 0.9) / 0.6)))
    out += seat_props(u)
    empty = took and u < tt + 2.2
    mh = 'offer' if (not took or empty) else 'side'
    out += jfig(u, 'mother', MX, PATH_Y, f=1, seed=32, near=mh, far=mh, brow='soft', layer=42)
    if not took:
        out += I.baby_items(*hand_w('mother', (90, -188), MX, PATH_Y), s=0.9, L=48, f=1)
    out += jfig(u, 'father', FX, PATH_Y, f=1, seed=31, near='side', brow='soft', layer=40)
    return out


S10 = scene('take', start_v=V('isthat1') - 0.3, build=b_yard(), dyn=d_take, seed=5, speed=99999)
S10._cam = camk([(0.0, LOW)])
S10.texts = [cardtxt('Is that so?', S10.L(T('isthat1')) + 0.05, **CARD)]


# ================================================================== S11 the grey lane; he walks with the child; backs turn
def d_backs(u, S):
    tn = S.L(T('nobody'))
    x = 1760 - 175 * u
    out = hk_stand(u, x, GYB + 6, f=-1, walk=True, near='chest', far='chest', baby='small', layer=46,
                   tilt=dip(u, (1760 - 1520) / 175, 0.2) + dip(u, (1760 - 1060) / 175, 0.2))
    for (vx, kind, seed) in ((1400, 'villager', 41), (940, 'villager2', 42)):
        t_turn = (1760 - (vx + 160)) / 175
        out += jfig(u, kind, vx, GYB + 2, f=1 if u < t_turn else -1, seed=seed, layer=44, near='side',
                    col=OCHRE if u < t_turn else SHUN)
    # the father pulls the awning cloth down like a blind
    t_aw = (1760 - 1200) / 175
    drop = ss(min(1, max(0, (u - t_aw) / 0.5)))
    out += jfig(u, 'father', FL_X, GYB, f=1, layer=20, seed=31, near='raise' if t_aw - 0.4 < u < t_aw + 0.7 else 'side')
    out += awning_items(drop, grey=True) + lane_lantern(0.0)
    return out


S11 = scene('backs', start_v=V('after') - 0.3, build=b_lane(grey=True), dyn=d_backs, seed=7, speed=99999)
S11._cam = lambda u: (1.25, max(700, min(1360, 1620 - 175 * max(0.0, u - 0.6))), 580)


# ================================================================== S12 the empty yard; he rocks the child
def d_rock(u, S):
    tt = S.L(T('troubled'))
    rock = 6 * math.sin(2 * math.pi * (u - tt) / 1.8) * ss(min(1, max(0, (u - tt) / 0.6))) if u > tt else 0.0
    out = hk_seat(u, HX, STEP_Y, near='cradle', baby='small', eyes='down', tilt=0.14, rock=rock)
    out += seat_props(u)
    for (x, y, a_) in ((1010, GY + 12, 0.3), (1060, GY + 20, -0.4), (1120, GY + 14, 0.9), (980, GY + 24, 1.6)):
        out += I.needle_items(x, y, a_, L=30)
    return out


S12 = scene('rock', start_v=V('learn') - 0.3, build=b_yard(), dyn=d_rock, seed=5, speed=99999)
S12._cam = camk([(0.0, WIDE), (S12.L(T('troubled_e')) + 1.0, (1.05, 1010, 545))])


# ================================================================== S13 the grey lane, early: door to door for milk
STAND = (1060, 1280, 1530)


def d_doors(u, S):
    tm, te = S.L(T('milk')), S.L(T('everything'))
    # times: at door 1 until t1, walk to door 2 (t1..t2), door 2 (milk) until t3, walk to door 3 (t3..t4), cloth
    t1, t2 = 1.5, 2.5
    t4 = te
    t3 = t4 - 1.1
    if u < t1:
        x, walk = STAND[0], False
    elif u < t2:
        x, walk = STAND[0] + (STAND[1] - STAND[0]) * (u - t1) / (t2 - t1), True
    elif u < t3:
        x, walk = STAND[1], False
    elif u < t4:
        x, walk = STAND[1] + (STAND[2] - STAND[1]) * (u - t3) / (t4 - t3), True
    else:
        x, walk = STAND[2], False
    milk = u > t2 + 1.4
    jug_out = t2 + 0.6 < u < t2 + 1.3          # the jug in the old woman's hand
    cloth = u > te + 1.0
    out = awning_items(0.0, grey=True) + lane_lantern(0.0)
    out += hk_stand(u, x, GYB + 6, f=1, walk=walk, near='low' if not jug_out else 'side', far='chest', baby='small',
                   jug=not jug_out, milk=milk, cloth=cloth, layer=46,
                   bow=bow_env(u, 0.5, 0.3, 0.3, 0.1, 0.3) + bow_env(u, t2 + 1.6, 0.3, 0.3, 0.1, 0.3) + bow_env(u, te + 1.3, 0.3, 0.3, 0.1, 0.3))
    # door 2 slides open a hand's width: an old woman's face and one arm, a warm wash round her hand
    a_, b_ = DOORS[1]
    if u > t2 + 0.1:
        k = ss(min(1, (u - t2 - 0.1) / 0.4))
        gap = 54 * k
        G = np.array([(a_, 594), (a_ + gap, 594), (a_ + gap, GYB - 4), (a_, GYB - 4)], float)
        out += [('f', G, 1.0, 20), ('w', G, (90, 86, 84), 0.55, 20)]
        if True:
            out += jfig(u, 'old', a_ + 30, GYB, f=-1, s=0.86, layer=21, seed=51, near=(46, -170) if jug_out else 'side')
            if jug_out:
                hx, hy = hand_w('old', (46, -170), a_ + 30, GYB, s=0.86, f=-1)
                out += I.jug_items(hx - 4, hy + 24, 0.9, L=40)
                out.append(('w', ellpoly(hx, hy, 40, 34, 20), OCHRE, 0.35, 19))
        Pn = np.array([(a_ + gap, 590), (b_ + gap, 590), (b_ + gap, GYB - 2), (a_ + gap, GYB - 2)], float)
        out += [('f', Pn, 1.0, 23), ('w', Pn, (200, 196, 190), 0.55, 23), ('s', np.vstack([Pn, Pn[:1]]), 2.0, 1.0, 24)]
        for yy in (640, 690, 740):
            out.append(('s', seg((a_ + gap + 4, yy), (b_ + gap - 4, yy)), 1.0, 0.5, 24))
    # door 3: a folded cloth passed out
    a3, b3 = DOORS[2]
    if te < u < te + 1.0:
        k = ss(min(1, (u - te) / 0.3))
        G = np.array([(a3, 594), (a3 + 40 * k, 594), (a3 + 40 * k, GYB - 4), (a3, GYB - 4)], float)
        out += [('f', G, 1.0, 20), ('w', G, (90, 86, 84), 0.55, 20)]
        if k > 0.9:
            C = np.array([(a3 - 30, 660), (a3 + 20, 656), (a3 + 22, 672), (a3 - 28, 676)], float)
            out += [('f', C, 1.0, 50), ('w', C, (238, 232, 216), 0.85, 50), ('s', np.vstack([C, C[:1]]), 1.8, 1.0, 51)]
    return out


S13 = scene('doors', start_v=V('morning') - 0.3, build=b_lane(grey=True), dyn=d_doors, seed=7, speed=99999)
_t13 = lambda k: S13.L(T(k))
S13._cam = camk([(0.0, (1.5, 1130, 580)), (_t13('everything') - 1.1, (1.5, 1260, 580)), (_t13('everything') + 0.6, (1.5, 1420, 580))])
S13.post = lambda out, u, cam: tint(out, 0.06, (250, 236, 214))


# ================================================================== S14 a year goes by; the child grows; it holds his eyebrow
def d_year(u, S):
    ty, tg = S.L(T('year')), S.L(T('grew'))
    out = yard_season(u, ty, 1.05)
    big = u > tg
    if not big:
        out += hk_seat(u, HX, STEP_Y, near='cradle', baby='small', eyes='down', tilt=0.12)
    else:
        k = ss(min(1, max(0, (u - tg - 0.6) / 0.8)))
        tilt = 0.12 + 0.12 * k
        # the brow point after the head tips (fig coords), for the small hand to hold
        bx, by = I.BROW_PT
        c, s_ = math.cos(tilt), math.sin(tilt)
        nx, ny = I.M_NECK
        qx, qy = bx - nx, by - ny
        brow = (nx + qx * c - qy * s_, ny + qx * s_ + qy * c)
        base = (34, -150)
        reach = (base[0] + (brow[0] - base[0]) * k, base[1] + (brow[1] + 6 - base[1]) * k)
        out += hk_seat(u, HX, STEP_Y, near='cradle', baby='big', eyes='down', tilt=tilt, hand_to=reach, smile=k > 0.6)
    out += seat_props(u)
    return out


S14 = scene('year', start_v=V('year') - 0.3, build=b_yard(), dyn=d_year, seed=5, speed=99999)
S14._cam = camk([(0.0, (1.25, 980, 560))])


# ================================================================== S15 the grey lane: she watches him pass
def d_watch(u, S):
    out = awning_items(0.0, grey=True) + lane_lantern(0.0)
    x = 830 - 115 * u                 # small and far, he crosses the lane and is gone off the left
    if x > 300:
        out += hk_stand(u, x, GYB - 18, s=0.66, f=-1, walk=True, near='low', far='chest', baby='small', jug=True,
                        layer=16)
    t_gone = (830 - 380) / 115
    gone = u > t_gone
    look = 0.05 + 0.15 * min(1, max(0, (830 - x) / 450))
    k = ss(min(1, max(0, (u - t_gone - 0.2) / 0.7)))
    hy = -150 + 30 * k
    out += jfig(u, 'young', 1124, GYB, f=-1, layer=50, seed=33, near=(44, hy), far='fold', eyes='open' if not gone else 'down',
                tilt=(look if not gone else 0.2 + 0.12 * k))
    out += [('s', seg((POLES[1], GYB), (POLES[1], 420)), 2.8, 1.0, 56)]
    return out


S15 = scene('watch', start_v=V('bear') - 0.4, build=b_lane(grey=True), dyn=d_watch, seed=7, speed=99999)
S15._cam = camk([(0.0, (1.5, 960, 590)), (S15.L(T('bear_e')) + 1.0, (1.62, 1010, 600))])


# ================================================================== S16 the three-shot again: the truth; the fish seller; they look up
def d_truth(u, S):
    tt, tf = S.L(T('truth')), S.L(T('fish'))
    out = awning_items(0.0, grey=True) + lane_lantern(min(1.0, max(0.0, (u - tt - 0.6) / 0.6)) if u > tt + 0.6 else 0.0)
    out += I.bowl_items(DL_X + 40, COUNTER[2] - 2, 1.0, L=33)
    out += kfig(u, 'young', P5D, GYB, f=-1, layer=50, seed=33, near='thighs', mouth='open' if tt < u < tf else 'flat')
    shock = u > tf + 0.6
    up = -0.32 * ss(min(1, max(0, (u - S.L(T('fish_e')) - 0.2) / 0.7)))
    out += jfig(u, 'father', P5F, GYB, f=1, layer=50, seed=31, near='side', brow='raised' if shock else 'stern',
                eyes='wide' if shock else 'open', tilt=up)
    out += jfig(u, 'mother', P5M, GYB, f=1, layer=52, seed=32, near='apron', far='apron', brow='raised' if shock else 'stern',
                eyes='wide' if shock else 'open', tilt=up)
    if u > tf + 0.3:
        k = min(1.0, (u - tf - 0.3) / 0.8)
        F = I.jp('fish', near='side')
        out += dynfig(u, tf + 0.3, F, 1640, GYB - 24, layer=12, seed=61, s=0.58, f=-1, tilt=0.25, neck=I.J_NECK, speed=12000)
        # the carrying pole across his shoulder, a round basket at each end with two fish-tail ticks
        sx, sy = 1640 - 6, GYB - 24 - 250 * 0.58 * 0.98
        out += [('s', np.array([(sx - 70, sy + 6), (sx + 70, sy - 6)]), 2.2, k, 13)]
        for bx in (sx - 66, sx + 66):
            out += [('s', np.array([(bx, sy), (bx, sy + 40)]), 1.2, k, 13)]
            B = ellpoly(bx, sy + 52, 18, 13, 16)
            out += [('f', B, k, 13), ('w', B, (196, 170, 120), 0.6 * k, 13), ('s', ell(bx, sy + 52, 18, 13), 1.6, k, 14)]
            for dx in (-6, 6):
                out.append(('s', np.array([(bx + dx - 3, sy + 34), (bx + dx, sy + 40), (bx + dx + 3, sy + 34)]), 1.2, k, 14))
    return out


S16 = scene('truth', start_v=V('truth') - 0.3, build=b_lane(grey=True), dyn=d_truth, seed=7, speed=99999)
S16._cam = camk([(0.0, (1.6, 1090, 590)), (S16.L(T('fish_e')) + 0.2, (1.6, 1090, 590)), (S16.L(T('fish_e')) + 1.6, (1.8, 1000, 560))])


# ================================================================== S17 the same wide as shot 7: they hurry up the path and kneel
def d_kneel(u, S):
    tb = S.L(T('bowed'))
    out = hk_seat(u, HX, STEP_Y, near='cradle', baby='big', eyes='open')
    out += seat_props(u)
    xm, xf = parents_walk(u, 0.0)
    xd = min(DX, -420 + 330 * u)
    if xm < MX:
        out += jwalk(u, 'mother', xm, PATH_Y, f=1, seed=32, period=0.8, amp=0.75, near='side', layer=42)
    if xf < FX:
        out += jwalk(u, 'father', xf, PATH_Y, f=1, seed=31, period=0.8, amp=0.75, near='side', layer=40)
    if xm >= MX:
        if u < tb:
            out += jfig(u, 'mother', MX, PATH_Y, f=1, seed=32, near='fold', layer=42)
            out += jfig(u, 'father', FX, PATH_Y, f=1, seed=31, near='side', layer=40)
        else:
            bw = 0.95 * ss(min(1, (u - tb - 0.2) / 0.9))
            out += kfig(u, 'mother', MXK, PATH_Y, f=1, seed=32, near='floor', far='floor', bow=bw, eyes='down', layer=42)
            out += kfig(u, 'father', FXK, PATH_Y, f=1, seed=31, near='floor', far='floor', bow=bw, eyes='down', layer=40)
    if xd < DX:
        out += jwalk(u, 'young', xd, PATH_Y, f=1, seed=33, period=0.8, amp=0.7, near='side', layer=38)
    else:
        out += jfig(u, 'young', DX, PATH_Y, f=1, seed=33, near='fold', far='fold', eyes='down', tilt=0.2, layer=38)
    return out


S17 = scene('kneel', start_v=V('hurried') - 0.3, build=b_yard(), dyn=d_kneel, seed=5, speed=99999)
S17._cam = camk([(0.0, WIDE), (S17.L(T('bowed_e')) + 0.4, (1.12, 1060, 560))])


# ================================================================== S18 the same two-shot as shot 8: the same hands, asking
def d_ask(u, S):
    tn, tm = S.L(T('notyours')), S.L(T('may'))
    out = hk_seat(u, HX, STEP_Y, near='cradle', baby='big', eyes='open')
    out += seat_props(u)
    fb = 0.95 - (0.35 * math.sin(math.pi * min(1, max(0, (u - tn) / 1.6))) if u > tn else 0.0)
    ask = u > tm
    out += kfig(u, 'mother', MXK, PATH_Y, f=1, seed=32, near='ask' if ask else 'floor', far='ask' if ask else 'floor',
                bow=0.95 * (1 - 0.7 * ss(min(1, max(0, (u - tm) / 0.6)))), eyes='down', layer=42)
    out += kfig(u, 'father', FXK, PATH_Y, f=1, seed=31, near='floor', far='floor', bow=fb, eyes='down', layer=40)
    out += jfig(u, 'young', DX, PATH_Y, f=1, seed=33, near='fold', far='fold', eyes='open' if ask else 'down',
                tilt=0.2 if not ask else 0.0, layer=38)
    return out


S18 = scene('ask', start_v=V('notyours') - 0.3, build=b_yard(), dyn=d_ask, seed=5, speed=99999)
S18._cam = camk([(0.0, (1.4, 1150, 590))])


# ================================================================== S19 close: the small hand round his finger
def d_finger(u, S):
    sq = math.sin(math.pi * min(1, max(0, (u - 1.6) / 0.7))) if u > 1.6 else 0.0
    tip = (76 + 26, -132 - 6)
    out = hk_seat(u, HX, STEP_Y, near='finger', baby='big', eyes='down', tilt=0.16, hand_to=(tip[0] - 6, tip[1] + 2),
                  squeeze=sq)
    return out


S19 = scene('finger', start_v=V('fed') - 0.3, build=b_yard(), dyn=d_finger, seed=5, speed=99999)
S19._cam = camk([(0.0, CLOSE), (4.0, (3.15, 1385, 585))])


# ================================================================== S20 he stands, walks to her, and lays the child in her arms
WALK_Y = GY + 16


def d_give(u, S):
    tl = S.L(T('lifted'))
    t_up = 0.5
    t_w0, t_w1 = 1.0, 3.4
    x0, x1 = 1330, 930
    out = seat_props(u)
    t_lay = S.L(T('lifted_e')) - 0.9
    if u < t_up:
        out += hk_seat(u, HX, STEP_Y, near='cradle', baby='big', eyes='down', tilt=0.12)
    else:
        given = u > t_lay + 0.5
        x = x0 if u < t_w0 else (x1 if u > t_w1 else x0 + (x1 - x0) * (u - t_w0) / (t_w1 - t_w0))
        walking = t_w0 < u < t_w1
        arms = 'chest' if u < t_lay else ('give' if u < t_lay + 2.0 + 1.0 else 'side')
        if u > t_lay + 2.0:          # his arms still a little out, empty; then they fall
            arms = (96, -176) if u < t_lay + 2.4 else 'side'
        out += hk_stand(u, x, WALK_Y, f=-1, walk=walking, period=1.6, amp=0.4,
                        near=arms if not given else ((96, -176) if u < t_lay + 2.4 else 'side'),
                        far=arms if not given else ((96, -176) if u < t_lay + 2.4 else 'side'),
                        baby='big' if u < t_lay else None, layer=50, tilt=0.1)
        if t_lay <= u < t_lay + 0.5:
            hx, hy = hand_w('villager', 'give', x, WALK_Y, f=-1)
            out += I.baby_items(hx + 4, hy - 10, s=0.9, L=58, f=-1, big=True)
    out += kfig(u, 'mother', MXK, PATH_Y, f=1, seed=32, near='fold', bow=0.3, eyes='down', layer=42)
    out += kfig(u, 'father', FXK, PATH_Y, f=1, seed=31, near='thighs', bow=0.3, eyes='down', layer=40)
    has = u > t_lay + 0.5
    out += jfig(u, 'young', DX - 100, PATH_Y, f=1, seed=33, near='take' if u > t_lay - 0.6 else 'fold',
                far='take' if u > t_lay - 0.6 else 'fold', eyes='down', tilt=0.25 if has else 0.1, layer=38)
    if has:
        hx, hy = hand_w('young', 'take', DX - 100, PATH_Y)
        out += I.baby_items(hx - 10, hy - 16, s=0.9, L=48, f=1, big=True, ang=0.15)
    return out


S20 = scene('give', start_v=V('lifted') - 0.3, build=b_yard(), dyn=d_give, seed=5, speed=99999)
S20._cam = camk([(0.0, (1.3, 1120, 580))])


# ================================================================== S21 the same low two-shot as shot 10: "Is that so?"
def d_again(u, S):
    ti = S.L(T('isthat2'))
    tilt = 0.1 * ss(min(1, max(0, (u - ti) / 0.5)))
    out = seat_props(u)
    out += hk_stand(u, 1380, GY, f=-1, near='side', layer=50, tilt=tilt)
    out += kfig(u, 'mother', MXK, PATH_Y, f=1, seed=32, near='thighs', bow=0.1, eyes='open', tilt=-0.15, layer=42)
    out += kfig(u, 'father', FXK, PATH_Y, f=1, seed=31, near='thighs', bow=0.1, eyes='open', tilt=-0.15, layer=40)
    out += jfig(u, 'young', DX - 60, PATH_Y, f=1, seed=33, near='take', far='take', eyes='down', tilt=0.2, layer=38)
    hx, hy = hand_w('young', 'take', DX - 60, PATH_Y)
    out += I.baby_items(hx - 10, hy - 16, s=0.9, L=48, f=1, big=True, ang=0.15)
    return out


S21 = scene('again', start_v=V('isthat2') - 0.3, build=b_yard(), dyn=d_again, seed=5, speed=99999)
S21._cam = camk([(0.0, LOW)])
S21.texts = [cardtxt('Is that so?', S21.L(T('isthat2')) + 0.05, **CARD)]


# ================================================================== S22 the village honours him again; a pine needle falls
def d_again2(u, S):
    tn = S.L(T('notice'))
    out = []
    t_set = 3.0
    for j, (x_end, kind, seed) in enumerate(((VX1, 'villager', 21), (VX2, 'villager2', 22))):
        t0 = 0.0 + 0.3 * j
        x = min(x_end, -80 + 300 * (u - t0))
        bw = bow_env(u, 2.3 + 0.2 * j, 0.55, 0.5, 0.7, 0.5)
        if x < x_end:
            out += jwalk(u, kind, x, GY + 6, f=1, seed=seed, near='side')
        else:
            out += jfig(u, kind, x_end, GY + 6, f=1, seed=seed, near='offer' if 2.1 < u < t_set + 0.4 else 'fold', bow=bw)
    if u > t_set:
        out += I.radish_items(1214, GY + 4, 1.0, L=50) + I.rice_items(1262, GY + 4, 1.0, L=50)
    look = 0.0
    if u > tn + 0.4:
        look = 0.22 * ss(min(1, (u - tn - 0.4) / 1.6))
    out += hk_seat(u, HX, STEP_Y, tilt=dip(u, tn) + look)
    out += seat_props(u)
    if u > tn + 0.3:      # a single pine needle drifting down past him to the ground
        z = min(1.0, (u - tn - 0.3) / 2.0)
        x = 1300 - 40 * z + 14 * math.sin(z * 9)
        y = 420 + (GY + 6 - 420) * z
        out += I.needle_items(x, y, 0.6 + 2.0 * z if z < 1 else 0.2, L=60)
    return out


S22 = scene('again2', start_v=V('again') - 0.3, build=b_yard(), dyn=d_again2, seed=5, speed=99999)
S22._cam = camk([(0.0, WIDE)])


# ================================================================== S23 paper insert: blame on one side, praise on the other
def b_halves(sk, S):
    sk.on(1)
    sk.at(-50)
    sk.add(seg((560, 720), (1360, 720)), w=2.4, dur=0.01)
    sk.add(seg((960, 200), (960, 900)), w=1.2, a=0.25, dur=0.01)


def d_halves(u, S):
    # the four villagers ink in quickly, whole (Gemini, Short 1 round 3: a slow stroke reveal read as legs with no torso)
    tb, tp = S.L(T('blame')), S.L(T('praise'))
    out = hk_seat(u, 960, 720, s=0.85, f=-1)
    for j, (x, seed) in enumerate(((560, 71), (720, 72))):
        out += dynfig(u, tb + 0.2 + 0.3 * j, recol(I.jp('villager' if j == 0 else 'villager2', near='fold'), SHUN), x, 720,
                      layer=40, seed=seed, s=0.85, f=-1, neck=I.J_NECK, speed=12000)
    for j, (x, seed) in enumerate(((1200, 73), (1360, 74))):
        out += dynfig(u, tp + 0.2 + 0.3 * j, recol(I.jp('villager2' if j == 0 else 'villager', near='fold'), OCHRE), x, 720,
                      layer=40, seed=seed, s=0.85, f=-1, bow=0.55, neck=I.J_NECK, speed=12000)
    return out


S23 = scene('halves', start_v=V('blame') - 0.3, build=b_halves, dyn=d_halves, seed=9, speed=4200)
S23._cam = camk([(0.0, (1.3, 960, 540)), (S23.L(T('praise_e')) + 1.0, (1.0, 960, 520))])


# ================================================================== S24 evening; card 3; she walks home with the child
def d_evening(u, S):
    ts = S.L(T('sameman'))
    out = hk_seat(u, HX, STEP_Y)
    out += seat_props(u)
    out += lantern_lit(min(1.0, u / 1.0))
    if True:
        x = 520 - 55 * u
        if x > -60:
            out += jwalk(u, 'young', x, GY + 40, s=0.42, f=-1, seed=33, near='chest', far='chest', layer=30, period=1.0)
            hx, hy = hand_w('young', (60, -206), x, GY + 40, s=0.42, f=-1)
            out += [('w', ellpoly(hx, hy - 4, 9, 7, 12), PERSIMMON, 0.95, 36), ('s', ell(hx, hy - 4, 9, 7), 1.2, 1.0, 37)]
    return out


S24 = scene('evening', start_v=V('samewords') - 0.3, build=b_yard(), dyn=d_evening, seed=5, speed=99999)
S24._cam = camk([(0.0, (1.06, 1000, 545)), (S24.L(T('sameman_e')) + 3.0, (1.0, 960, 540))])
S24.post = lambda out, u, cam: yard_evening(out, u, cam)
S24.texts = [cardtxt('The same three words.', S24.L(T('samewords')) + 0.2, x=1330, y=190, size=86, dur=1.8)]


# ================================================================== S25 end card
S25 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=29)
S25.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S25.L(T('subscribe')) + 0.55, dur=1.0)]

SCENES.sort(key=lambda s: s.start)
