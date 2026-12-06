"""Wisdom Tales: The Loyal Mongoose (the Panchatantra, Book 5). 16:9, 24 fps, pen line + soft wash. Machinery from the
earlier Wisdom Tales; the mother, the baby, the mongoose, the cobra and the props in figs_mo.py."""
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
    sk.wash(P, (79, 111, 168), 0.3, dur=0.6)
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
# The Loyal Mongoose (Wisdom Tales). Everything above this line is the shared machinery of the earlier Wisdom Tales.
# Shot numbers follow /mnt/project-files/wisdom-tales/mongoose/story-plan.md section 5.
# The mongoose's death is gentle and bloodless: no red anywhere, the strike off frame, it lies curled as if asleep.
# ##################################################################################################################
import figs_mo as K
from figs_mo import ARM_HANDS as AH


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


def ease(u, t0, t1, a, b):
    return a + (b - a) * ss((u - t0) / max(1e-6, t1 - t0))


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def drawn_by(S, layers):
    """scene time when every built item on these layers has finished drawing (a figure appears only after its seat)"""
    k = ('_drawn', tuple(layers))
    if not hasattr(S, '_dcache'):
        S._dcache = {}
    if k not in S._dcache:
        S._dcache[k] = max([it[-2] + it[-1] for it in S.items() if it[-3] in layers] + [0.0])
    return S._dcache[k]


def post_light(mode, glows=()):
    cols = {'morning': ((250, 236, 206), 0.10), 'paper': ((255, 255, 255), 0.0), 'dusk': ((150, 166, 190), 0.46),
            'room': ((246, 230, 200), 0.14)}
    col, s_ = cols[mode]

    def p(out, u, cam, S=None):
        g = glows(u) if callable(glows) else glows
        return tint(out, s_, col, glows=g, cam=cam)
    return p


MS = 0.7                      # the grown mongoose's scale beside the mother (0.9)
WS = 0.9                      # the mother's scale


def mom(u, x, y, f=1, s=WS, layer=40, tilt=0.0, bow=0.0, t_rev=None, speed=2600, alpha=1.0, **kw):
    return dynfig(u, t_rev, K.mother(**kw), x, y, layer=layer, seed=31, s=s, f=f, tilt=tilt, bow=bow, speed=speed,
                  alpha=alpha)


def mom_walk(u, x, y, f=1, s=WS, period=1.15, amp=0.6, layer=40, tilt=0.0, **kw):
    st, lift, bob = gait(u, period, amp)
    return dynfig(u, None, K.mother(stride=st, lift=lift, **kw), x, y + bob * s, layer=layer, seed=31, s=s, f=f,
                  tilt=tilt)


def mom_seat(u, x, y, f=1, s=WS, layer=40, tilt=0.0, bow=0.0, **kw):
    return dynfig(u, None, K.mother_seated(**kw), x, y, layer=layer, seed=31, s=s, f=f, tilt=tilt, bow=bow, **K.SEAT_KW)


def mom_kneel(u, x, y, f=1, s=WS, layer=40, tilt=0.0, bow=0.0, **kw):
    return dynfig(u, None, K.mother_kneel(**kw), x, y, layer=layer, seed=31, s=s, f=f, tilt=tilt, bow=bow, **K.KNEEL_KW)


_MNECK = {'stand': (50, -46), 'run': (58, -40), 'crouch': (52, -26), 'sit': (0, -100), 'yawn': (0, -100),
          'look': (2, -104), 'curl': (10, -20), 'lie': (40, -20)}


def mg(u, pose, x, y, f=1, s=MS, layer=44, tilt=0.0, t_rev=None, speed=2600, **kw):
    return dynfig(u, t_rev, K.mongoose(pose, **kw), x, y, layer=layer, seed=17, s=s, f=f, tilt=tilt, speed=speed,
                  neck=_MNECK[pose])


def trot(u, period=0.5):
    return 2 * math.pi * u / period


# ================================================================== location A: the room, cut open (side view)
FL = 756                       # floor (70 percent down)
CEIL = 150
RX0, RX1 = 130, 1790
DOOR_A = (250, 420, 400, FL)   # the doorway at the left of the back wall
RING = 440                     # the clay ring where the water pot stands
CR = (940, FL)                 # the cradle's middle, on the floor
CRW = 112                      # half its length
CR_TOP = FL - 80               # top edge of its low side
BABY_Y = FL - 84               # the baby's middle in the cradle: his head shows above the low side
BASKET = (570, FL)
SHELF = (1500, 400)
LAMP = (1530, 400)
GAP = (1640, FL)               # the small dark gap at the foot of the right wall
MAT = 1735


def door_light_items(a=1.0, L=2):
    """the pale square of morning light that falls in through the doorway onto the floor"""
    x0, y0, x1, y1 = DOOR_A
    P = np.array([(x0 + 10, FL + 4), (x1 + 120, FL + 4), (x1 + 210, FL + 70), (x0 + 60, FL + 70)], float)
    return [('w', P, (252, 238, 196), 0.55 * a, L)]


def cradle_sketch(sk, x=CR[0], y=FL, L=24, rock=0.0):
    """a low wooden cradle on two curved rockers (side view): drawn into a sketch"""
    for it in cradle_items(x, y, L, rock):
        sk.layer = it[-1]
        if it[0] == 's':
            sk.add(it[1], w=it[2], a=it[3], dur=0.15)
        elif it[0] == 'f':
            sk.occ(it[1])
        else:
            sk.wash(it[1], it[2], it[3])


def cradle_items(x=CR[0], y=FL, L=24, rock=0.0, front=False):
    """front=True gives only the near side board (drawn in front of the baby)"""
    c = np.array([x, y - 20])
    def R(P):
        P = np.asarray(P, float)
        if not rock:
            return P
        ca, sa = math.cos(rock), math.sin(rock)
        Q = P - (x, y)
        return np.stack([x + Q[:, 0] * ca - Q[:, 1] * sa, y + Q[:, 0] * sa + Q[:, 1] * ca], 1)
    out = []
    rocker = R(smooth((x - CRW - 30, y - 30), (x - CRW + 10, y - 6), (x, y), (x + CRW - 10, y - 6), (x + CRW + 30, y - 30)))
    side = R(np.array([(x - CRW, y - 80), (x + CRW, y - 80), (x + CRW - 14, y - 26), (x - CRW + 14, y - 26)], float))
    if not front:
        out += [('s', rocker, 3.0, 1.0, L), ('s', rocker + (0, 0) + np.array([0, -7]), 1.6, 0.6, L)]
        for dx in (-CRW + 30, CRW - 30):
            leg = R(np.array([(x + dx, y - 26), (x + dx * 0.9, y - 4)], float))
            out.append(('s', leg, 2.6, 1.0, L))
        back = R(np.array([(x - CRW + 6, y - 104), (x + CRW - 6, y - 104), (x + CRW - 18, y - 30), (x - CRW + 18, y - 30)], float))
        out += [('f', back, 1.0, L), ('w', back, K.WOOD, 0.35, L), ('s', np.vstack([back[:2]]), 2.0, 0.8, L)]
        return out
    out += [('f', side, 1.0, L + 6), ('w', side, K.WOOD, 0.62, L + 6), ('s', np.vstack([side, side[:1]]), 2.8, 1.0, L + 7)]
    for k in range(1, 4):
        xx = x - CRW + 2 * CRW * k / 4
        out.append(('s', R(np.array([(xx, y - 74), (xx - 2, y - 32)], float)), 1.2, 0.45, L + 7))
    return out


def basket_items(x=BASKET[0], y=FL, L=24, cloth=True, a=1.0):
    P = np.vstack([arc(x, y - 30, 58, 16, 0, 180, 20), smooth((x - 58, y - 30), (x - 52, y - 4), (x, y + 2),
                                                               (x + 52, y - 4), (x + 58, y - 30))[::-1]])
    out = [('f', P, a, L + 4), ('w', P, (205, 170, 112), 0.6 * a, L + 4), ('s', np.vstack([P, P[:1]]), 2.4, a, L + 5)]
    for k in range(6):
        xx = x - 46 + 18.4 * k
        out.append(('s', np.array([(xx, y - 26), (xx + 3, y - 4)], float), 1.2, 0.5 * a, L + 5))
    out.append(('s', smooth((x - 56, y - 20), (x, y - 12), (x + 56, y - 20)), 1.2, 0.5 * a, L + 5))
    if cloth:
        C = smooth((x - 44, y - 34), (x - 20, y - 46), (x + 10, y - 40), (x + 40, y - 46), (x + 50, y - 32))
        out += [('s', C, 1.8, a, L + 3), ('w', np.vstack([C, [(x + 50, y - 30), (x - 44, y - 30)]]), K.CLOTH, 0.7 * a, L + 3)]
    return out


def lamp_items(lit=0.0, L=20):
    x, y = LAMP
    bowl = np.vstack([arc(x, y - 8, 22, 10, 0, 180, 14), [(x - 22, y - 8)]])
    out = [('f', bowl, 1.0, L), ('w', bowl, K.POT, 0.6, L), ('s', np.vstack([bowl, bowl[:1]]), 2.2, 1.0, L + 1),
           ('s', smooth((x + 18, y - 10), (x + 30, y - 16), (x + 34, y - 14)), 1.8, 1.0, L + 1)]
    if lit > 0.01:
        fl = smooth((x + 32, y - 16), (x + 26, y - 30), (x + 33, y - 48), (x + 39, y - 30), (x + 32, y - 16))
        out += [('w', fl, (240, 176, 70), 0.95 * lit, L + 2), ('s', fl, 1.4, lit, L + 2),
                ('w', ellpoly(x + 32, y - 30, 120, 90, 24), K.LAMPG, 0.3 * lit, 3)]
    return out


def b_room(pre=True, t0=0.0, pot=True, dusk=False, squeeze=None, pup=None, baby=True, cradle=True):
    """the room: the floor line first, then walls, the doorway with its morning light, the clay ring (and pot), the cradle
    on its rockers, the baby's head, the basket, the right wall with the shelf and the lamp, the mat, the gap"""
    def b(sk, S):
        i0 = len(sk.items)
        sk.at(t0)
        sk.on(0)
        sk.wash(rect(RX0, CEIL, RX1, FL), K.WALL, 0.5, dur=0.8)
        sk.wash(rect(-900, -500, 2900, CEIL - 16), (214, 200, 170), 0.45, dur=0.6)
        sk.wash(rect(-900, CEIL - 16, RX0, FL), (214, 200, 170), 0.45, dur=0.4)
        sk.wash(rect(RX1, CEIL - 16, 2900, FL), (214, 200, 170), 0.45, dur=0.4)
        sk.on(5)
        sk.add(seg((RX0 - 40, FL), (RX1 + 40, FL)), w=3.0, dur=0.5)
        sk.wash(rect(-900, FL, 2900, 1500), (196, 164, 120), 0.4, dur=0.6)
        for k in range(7):
            sk.add(seg((RX0 + 60 + 240 * k, FL + 34 + 8 * (k % 2)), (RX0 + 190 + 240 * k, FL + 34 + 8 * (k % 2))), w=1.3,
                   a=0.4, dur=0.05, adv=0.4)
        sk.add(seg((RX0, CEIL), (RX0, FL)), w=2.6, dur=0.3)
        sk.add(seg((RX1, CEIL), (RX1, FL)), w=2.6, dur=0.3)
        sk.add(seg((RX0 - 40, CEIL), (RX1 + 40, CEIL)), w=3.2, dur=0.4)
        for k in range(6):                  # roof beams seen end on
            bx = RX0 + 140 + 280 * k
            sk.add(ell(bx, CEIL - 4, 14, 12), w=2.0, dur=0.05, adv=0.4)
        # the doorway (left) and the morning outside it
        x0, y0, x1, y1 = DOOR_A
        sk.on(2)
        D_ = rect(x0, y0, x1, y1)
        sk.occ(D_)
        sk.wash(D_, (252, 240, 206), 0.7 if not dusk else 0.0, dur=0.3)
        if dusk:
            sk.wash(D_, K.DUSKB, 0.75, dur=0.3)
        sk.add(seg((x0 - 30, y1 - 20 - 40), (x1 + 30, y1 - 70)), w=1.2, a=0.4, dur=0.1)     # the yard outside, far
        sk.on(6)
        sk.add(np.array([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], float), w=3.0, dur=0.4)
        sk.add(np.array([(x0 - 14, y1), (x0 - 14, y0 - 14), (x1 + 14, y0 - 14), (x1 + 14, y1)], float), w=1.8, dur=0.3)
        if not dusk:
            for it in door_light_items(L=6):
                sk.wash(it[1], it[2], it[3])
        # the clay ring on the floor beside the door, and the pot in it
        sk.on(10)
        sk.add(ell(RING, FL - 2, 46, 10), w=2.4, dur=0.15)
        sk.wash(ellpoly(RING, FL - 2, 46, 10, 24), (176, 140, 100), 0.45)
        if pot:
            for it in K.pot_items(RING, FL - 6, 1.25, L=12):
                sk.layer = it[-1]
                if it[0] == 's':
                    sk.add(it[1], w=it[2], a=it[3], dur=0.12)
                elif it[0] == 'f':
                    sk.occ(it[1])
                else:
                    sk.wash(it[1], it[2], it[3])
        # the cradle (before the baby), then the basket (before the pup)
        sk.on(24)
        if cradle:
            cradle_sketch(sk)
            seq = (K.baby_cradle_items(CR[0] + 6, BABY_Y, L=27) if baby else []) + cradle_items(front=True)
            for it in seq:
                sk.layer = it[-1]
                if it[0] == 's':
                    sk.add(it[1], w=it[2], a=it[3], dur=0.12)
                elif it[0] == 'f':
                    sk.occ(it[1])
                else:
                    sk.wash(it[1], it[2], it[3])
        for it in basket_items():
            sk.layer = it[-1]
            if it[0] == 's':
                sk.add(it[1], w=it[2], a=it[3], dur=0.12)
            elif it[0] == 'f':
                sk.occ(it[1])
            else:
                sk.wash(it[1], it[2], it[3])
        if pup is not None:
            S._pup_t = sk.t
            sk.t += 0.5
        # the right wall: the shelf with the oil lamp, the rolled mat in the corner, the gap at the foot of the wall
        sk.on(8)
        sx, sy = SHELF
        sk.add(seg((sx - 70, sy), (sx + 70, sy)), w=2.8, dur=0.15)
        sk.add(seg((sx - 56, sy), (sx - 40, sy + 22)), w=1.8, dur=0.05)
        sk.add(seg((sx + 56, sy), (sx + 40, sy + 22)), w=1.8, dur=0.05)
        sk.wash(rect(sx - 70, sy - 4, sx + 70, sy + 6), K.WOOD, 0.6)
        for it in lamp_items(0.0, L=8):
            sk.layer = it[-1]
            if it[0] == 's':
                sk.add(it[1], w=it[2], a=it[3], dur=0.1)
            elif it[0] == 'f':
                sk.occ(it[1])
            else:
                sk.wash(it[1], it[2], it[3])
        sk.on(8)
        m = rect(MAT - 30, FL - 250, MAT + 30, FL)
        sk.occ(m)
        sk.add(np.vstack([m, m[:1]]), w=2.4, dur=0.2)
        for k in range(1, 6):
            sk.add(seg((MAT - 30, FL - 250 + 42 * k), (MAT + 30, FL - 250 + 42 * k)), w=1.2, a=0.5, dur=0.03, adv=0.4)
        sk.add(ell(MAT, FL - 250, 30, 9), w=2.0, dur=0.1)
        sk.wash(m, (214, 188, 128), 0.55)
        gx, gy = GAP
        G = np.vstack([arc(gx, gy, 34, 30, 180, 360, 16)])
        sk.add(G, w=2.6, dur=0.12)
        sk.wash(np.vstack([G, [(gx + 34, gy), (gx - 34, gy)]]), (60, 52, 46), 0.8)
        if squeeze:
            sk.squeeze(i0, t0, t0 + squeeze)
        if pre:
            pre_items(sk, i0)
    return b


def baby_in_cradle(u=0.0, L=27, rock=0.0):
    out = cradle_items(L=24, rock=rock) if False else []
    out += K.baby_cradle_items(CR[0] + 6, FL - 70 + 0 * rock, L=L)
    return out


def cradle_front(rock=0.0):
    return cradle_items(front=True, rock=rock)


# ================================================================== location B: the yard, the gate and the path
GY = 734                       # the ground (68 percent down)
HW = (-300, 1120)              # the house wall (outside), its roof line at y 300
DOOR_B = (900, 460, 1040, GY)  # the same doorway, dark inside
STEP_B = (880, 1060, GY - 40)  # the doorstep (top at GY - 40)
GATE = (1500, 1640)            # the two short posts
NEEM_X = 2620
WELL = 3400
ROOFY = 380


def b_yard(pre=True, t0=0.0, squeeze=None, paper=False, order=('ground', 'house', 'wall', 'path', 'neem', 'well', 'step'),
           parts=None):
    """the yard, the gate and the path, about two frames wide. paper: the hook's sparse insert (ground, posts, house)"""
    parts = parts or {}

    def b(sk, S):
        i0 = len(sk.items)
        sk.at(t0)
        marks = {}
        for what in order:
            marks[what] = sk.t
            if what == 'ground':
                sk.on(0)
                if not paper:
                    sky_band(sk)
                sk.on(5)
                sk.add(smooth((-900, GY + 2), (800, GY - 3), (2000, GY + 2), (3000, GY - 2), (4400, GY + 1)), w=2.6, dur=0.6)
                sk.wash(rect(-900, GY, 4400, 1500), K.STRAW, 0.5 if not paper else 0.25, dur=0.6)
                for k in range(16):
                    xx = -600 + 300 * k + 40 * (k % 3)
                    sk.add(seg((xx, GY + 40 + 14 * (k % 3)), (xx + 90, GY + 42 + 14 * (k % 3))), w=1.2, a=0.35, dur=0.03,
                           adv=0.3)
            elif what == 'house':
                sk.on(6)
                x0, x1 = HW
                wall = rect(x0, ROOFY, x1, GY)
                sk.occ(wall)
                sk.add(np.array([(x1, GY), (x1, ROOFY)], float), w=3.0, dur=0.3)
                sk.wash(wall, K.WALL, 0.6 if not paper else 0.35, dur=0.5)
                # a thatched roof edge
                R = smooth((x0 - 40, ROOFY + 10), (x0 + 300, ROOFY - 50), (x1 + 50, ROOFY + 16))
                sk.add(R, w=2.8, dur=0.3)
                Rp = np.vstack([R, [(x1 + 50, ROOFY + 16), (x1 + 50, ROOFY + 34), (x0 - 40, ROOFY + 30)]])
                sk.occ(Rp)
                sk.wash(Rp, (206, 178, 110), 0.55 if not paper else 0.3)
                sk.add(smooth((x0 - 40, ROOFY + 30), (x0 + 300, ROOFY - 24), (x1 + 50, ROOFY + 34)), w=2.2, dur=0.2)
                for k in range(9):
                    xx = x0 + 60 + 80 * k
                    sk.add(seg((xx, ROOFY - 30 + 6 * (k % 2)), (xx + 10, ROOFY + 20)), w=1.2, a=0.5, dur=0.03, adv=0.3)
                d0, d1, d2, d3 = DOOR_B
                Dd = rect(d0, d1, d2, d3)
                sk.on(7)
                sk.occ(Dd)
                sk.wash(Dd, (52, 48, 52), 0.78, dur=0.4)
                sk.add(np.array([(d0, d3), (d0, d1), (d2, d1), (d2, d3)], float), w=3.0, dur=0.3)
            elif what == 'step':
                sk.on(8)
                a_, b_, top = STEP_B
                st = rect(a_, top, b_, GY)
                sk.occ(st)
                sk.add(np.vstack([st, st[:1]]), w=2.6, dur=0.2)
                sk.wash(st, (200, 176, 130), 0.6)
            elif what == 'wall':
                sk.on(9)
                g0, g1 = GATE
                for (a_, b_) in ((g0 - 260, g0 - 16), (g1 + 16, g1 + 260)):
                    W_ = smooth((a_, GY), (a_ + 6, GY - 92), (a_ + 40, GY - 104), ((a_ + b_) / 2, GY - 108), (b_ - 40, GY - 104),
                                (b_ - 6, GY - 92), (b_, GY))
                    sk.occ(W_)
                    sk.add(W_, w=2.6, dur=0.25)
                    sk.wash(W_, K.WALL, 0.65 if not paper else 0.0)
                for gx in GATE:
                    P_ = rect(gx - 16, GY - 150, gx + 16, GY)
                    sk.occ(P_)
                    sk.add(np.vstack([P_, P_[:1]]), w=2.8, dur=0.15)
                    sk.add(ell(gx, GY - 152, 17, 6), w=2.0, dur=0.05)
                    sk.wash(P_, (196, 168, 122), 0.6 if not paper else 0.3)
            elif what == 'path':
                sk.on(5)
                for k in range(14):
                    xx = 1800 + 150 * k
                    sk.add(smooth((xx, GY - 2), (xx + 6, GY - 16), (xx + 2, GY - 24)), w=1.4, a=0.7, dur=0.03, adv=0.3)
                    sk.add(smooth((xx + 10, GY - 2), (xx + 18, GY - 12)), w=1.4, a=0.6, dur=0.03, adv=0.3)
            elif what == 'neem':
                sk.on(4)
                neem(sk, NEEM_X, GY, h=470)
            elif what == 'well':
                sk.on(4)
                w0 = WELL
                ring = np.vstack([arc(w0, GY - 60, 90, 18, 180, 360, 20), [(w0 + 90, GY), (w0 - 90, GY)]])
                sk.occ(ring)
                sk.add(np.array([(w0 - 90, GY), (w0 - 90, GY - 60)], float), w=2.6, dur=0.1)
                sk.add(np.array([(w0 + 90, GY), (w0 + 90, GY - 60)], float), w=2.6, dur=0.1)
                sk.add(ell(w0, GY - 60, 90, 18), w=2.6, dur=0.2)
                for k in range(4):
                    sk.add(seg((w0 - 90 + 60 * k, GY - 60 + 14), (w0 - 80 + 60 * k, GY)), w=1.2, a=0.5, dur=0.03, adv=0.3)
                sk.wash(ring, (190, 186, 176), 0.6)
                sk.wash(ellpoly(w0, GY - 60, 80, 12, 20), K.WATERB, 0.6)
                for dx in (-74, 74):
                    sk.add(seg((w0 + dx, GY - 60), (w0 + dx, GY - 230)), w=3.0, dur=0.1)
                sk.add(seg((w0 - 90, GY - 230), (w0 + 90, GY - 230)), w=3.0, dur=0.1)
                sk.add(seg((w0 + 10, GY - 230), (w0 + 10, GY - 120)), w=1.6, dur=0.08)
                sk.add(np.vstack([rect(w0 - 4, GY - 120, w0 + 24, GY - 96), [(w0 - 4, GY - 120)]]), w=1.8, dur=0.05)
        S._marks = marks
        if squeeze:
            sk.squeeze(i0, t0, t0 + squeeze)
        if pre:
            pre_items(sk, i0)
    return b


def sky_band(sk):
    for k in range(4):
        yb = -400 + (GY + 400) * (k + 1) / 4
        sk.wash(rect(-900, -400, 4400, yb), K.SKY, 0.16, dur=0.8)


def birds_far(u, x0, y0, n=3, L=3, a=0.7):
    out = []
    for i in range(n):
        x = x0 + 70 * i + 30 * u
        y = y0 + 18 * math.sin(i * 2.1) + 3 * math.sin(u * 3 + i)
        for P in bird_lines(x, y, 0.8, math.sin(u * 6 + i)):
            out.append(('s', P, 1.4, a, L))
    return out


def hook_title(S, t):
    return [dict(txt='Wisdom Tales', size=50, x=960, y=110, t0=t + 0.1, dur=0.7, knock=True),
            dict(txt='The Loyal Mongoose', size=118, bold=True, x=960, y=222, t0=t + 0.35, dur=1.2, knock=True)]


# positions shared by the gate shots (1, 15, 17, 19) so they match
MOMP = 1960                    # the mother on the path, facing left
MGP = 1790                     # the mongoose sitting up two steps in front of her, facing right
PILE = 1840                    # where the shards and the water land


def head_back(F, nx=12):
    """turn only the head round over the shoulder (mirror the head parts about the neck)"""
    for p in F.parts:
        if p['g'] == 'head':
            P = p['P'].copy()
            P[:, 0] = 2 * nx - P[:, 0]
            p['P'] = P
    return F


def momF(u, F, x, y, f=1, s=WS, layer=40, tilt=0.0, bow=0.0, kw=None, t_rev=None, speed=2600):
    return dynfig(u, t_rev, F, x, y, layer=layer, seed=31, s=s, f=f, tilt=tilt, bow=bow, speed=speed, **(kw or {}))


def arm_items(p0, p1, w=22, L=50, a=1.0, cup=True):
    """a bare forearm coming into frame from p0 to the hand at p1 (the scoop of shot 3): skin wash, two bangles"""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = (p1 - p0) / max(1e-6, np.linalg.norm(p1 - p0))
    n = np.array([-d[1], d[0]])
    A = np.array([p0 + n * w, p1 + n * w * 0.8, p1 - n * w * 0.8, p0 - n * w])
    out = [('f', A, a, L), ('w', A, K.SKIN_W, 0.42 * a, L), ('s', np.array([A[0], A[1]]), 2.6, a, L + 1),
           ('s', np.array([A[3], A[2]]), 2.6, a, L + 1)]
    for k in (0.8, 0.86):
        c = p0 + (p1 - p0) * k
        out.append(('s', np.array([c + n * w * 0.95, c - n * w * 0.95]), 1.6, a, L + 1))
    # the sari's indigo edge at the top of the frame
    out.append(('w', np.array([p0 + n * w * 1.6 - d * 40, p0 + n * w * 1.6 + d * 30, p0 - n * w * 1.6 + d * 30,
                               p0 - n * w * 1.6 - d * 40]), K.SARI, 0.6 * a, L))
    if cup:          # the cupped hand: a soft hollow of palm and fingers
        H = smooth(tuple(p1 + n * w * 0.9), tuple(p1 + d * 34 + n * w * 0.7), tuple(p1 + d * 48), tuple(p1 + d * 34 - n * w * 0.8),
                   tuple(p1 - n * w * 0.9))
        Hc = np.vstack([H, [p1 + n * w * 0.9]])
        out += [('f', Hc, a, L + 2), ('w', Hc, K.SKIN_W, 0.45 * a, L + 2), ('s', H, 2.4, a, L + 3)]
        out.append(('s', smooth(tuple(p1 + d * 20 + n * w * 0.5), tuple(p1 + d * 32), tuple(p1 + d * 20 - n * w * 0.5)), 1.3,
                    0.6 * a, L + 3))
    return out


# ================================================================== S1 the hook: the gate on paper, drawn fast
def b_hook(sk, S):
    b_yard(pre=False, paper=True, order=('ground', 'wall'), squeeze=1.1)(sk, S)
    ta = S.L(T('alone')) - 0.1
    b_yard(pre=False, paper=True, t0=ta, order=('house',), squeeze=1.3)(sk, S)


def d_hook(u, S):
    ts, ta = S.L(T('stain')), S.L(T('alone'))
    out = []
    # the mother inks in on the path first, then the mongoose at the gate (with its small dark smudge)
    look = 0.26 if u < ta + 0.2 else ease(u, ta + 0.2, ta + 1.4, 0.26, -0.04)
    out += mom(u, MOMP, GY, f=-1, t_rev=1.0, speed=9000, arm='m_pot', pot='head', tilt=look)
    out += mg(u, 'look', MGP, GY, f=1, t_rev=max(1.6, ts - 0.9), speed=7000, stain=True, tilt=-0.18)
    return out


S1 = scene('hook', start_v=V('hook') - 0.3, build=b_hook, dyn=d_hook, seed=3, speed=11000)
S1._cam = camk([(0.0, (1.3, 1440, 560)), (S1.L(T('alone_e')) + 2.0, (1.36, 1400, 556))])
S1.texts = hook_title(S1, S1.L(GAPS[0][0]) - 0.05)


# ================================================================== S2 the yard established; she sits on the step with him
def d_long(u, S):
    out = birds_far(u, 3000 - 120 * u, 300, n=3)
    if u > drawn_by(S, (8,)) + 0.05:           # the step is drawn before she sits on it
        bend = ease(u, S.L(T('babyson')) - 0.2, S.L(T('babyson')) + 0.9, 0.0, 0.32)
        out += mom_seat(u, 950, STEP_B[2], f=1, arm='m_babe', baby='chest', legh=40 / WS, tilt=bend, eyes='down')
    return out


S2 = scene('longago', start_v=V('longago') - 0.3, dyn=d_long, seed=5, speed=12000,
           build=b_yard(pre=False, order=('ground', 'well', 'neem', 'path', 'wall', 'house', 'step'), squeeze=3.4))
_e2 = S2.L(T('babyson_e'))
S2._cam = camk([(0.0, (1.0, 3000, 540)), (_e2 - 0.4, (1.35, 1150, 560)), (_e2 + 1.5, (1.4, 1120, 560))])
S2.post = post_light('morning')


# ================================================================== S3 insert: the pup alone at the foot of a wall
def b_pup(sk, S):
    sk.at(0.0)
    sk.on(1)
    sk.wash(rect(-400, -400, 2400, 700), K.WALL, 0.45, dur=0.4)
    sk.on(3)
    sk.add(smooth((-200, 700), (600, 696), (1300, 702), (2200, 698)), w=2.6, dur=0.4)
    sk.wash(rect(-400, 700, 2400, 1400), K.STRAW, 0.4, dur=0.4)
    for k in range(9):
        xx = 300 + 170 * k
        sk.add(smooth((xx, 700), (xx + 6, 680), (xx + 2, 668)), w=1.4, a=0.7, dur=0.03, adv=0.3)
        sk.add(smooth((xx + 12, 700), (xx + 20, 686)), w=1.4, a=0.6, dur=0.03, adv=0.3)
    sk.squeeze(0, 0.0, 0.9)


PUPX, PUPY = 900, 700


def cupped_hands(cx, cy, L=50, a=1.0, front=False):
    """her two hands together, cupped, seen from the side: a shallow bowl of palms and fingers centred at (cx, cy).
    front=True gives only the near rim of fingers (drawn in front of what lies in the bowl)."""
    if front:
        F = smooth((cx - 92, cy - 18), (cx - 60, cy + 6), (cx, cy + 14), (cx + 60, cy + 6), (cx + 96, cy - 22))
        Fp = np.vstack([F, smooth((cx + 96, cy - 22), (cx + 60, cy - 6), (cx, cy), (cx - 60, cy - 6), (cx - 92, cy - 18))])
        out = [('f', Fp, a, L + 4), ('w', Fp, K.SKIN_W, 0.58 * a, L + 4), ('s', F, 2.6, a, L + 5),
               ('s', smooth((cx + 96, cy - 22), (cx + 60, cy - 6), (cx, cy), (cx - 60, cy - 6), (cx - 92, cy - 18)), 2.0, a, L + 5)]
        for k in range(4):
            xx = cx - 40 + 26 * k
            out.append(('s', np.array([(xx, cy + 1), (xx + 4, cy + 12)]), 1.2, 0.55 * a, L + 5))
        return out
    B = smooth((cx - 96, cy - 30), (cx - 80, cy + 18), (cx, cy + 34), (cx + 80, cy + 18), (cx + 100, cy - 34))
    Bp = np.vstack([B, [(cx + 100, cy - 34), (cx - 96, cy - 30)]])
    out = [('f', Bp, a, L), ('w', Bp, K.SKIN_W, 0.55 * a, L), ('s', B, 2.6, a, L + 1)]
    out.append(('s', smooth((cx + 70, cy - 30), (cx + 92, cy - 52), (cx + 104, cy - 46), (cx + 100, cy - 34)), 2.2, a, L + 1))
    return out


def forearm(p0, p1, w=26, L=48, a=1.0, bangles=True):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = (p1 - p0) / max(1e-6, np.linalg.norm(p1 - p0))
    n = np.array([-d[1], d[0]])
    A = np.array([p0 + n * w, p1 + n * w * 0.8, p1 - n * w * 0.8, p0 - n * w])
    out = [('f', A, a, L), ('w', A, K.SKIN_W, 0.42 * a, L), ('s', np.array([A[0], A[1]]), 2.6, a, L + 1),
           ('s', np.array([A[3], A[2]]), 2.6, a, L + 1)]
    if bangles:
        for k in (0.8, 0.86):
            c = p0 + (p1 - p0) * k
            out.append(('s', smooth(tuple(c + n * w * 0.98), tuple(c + d * 4), tuple(c - n * w * 0.98)), 1.6, a, L + 1))
    return out


def d_pup(u, S):
    tk = S.L(T('tookit'))
    out = []
    sniff = 0.1 * math.sin(u * 7) if u < tk + 0.5 else 0.0
    # her two hands come down into frame from the top right, cupped, arms long, forward and down; they scoop it up
    # (ease the forearms); it uncurls in her palms and looks up
    k_in = ss((u - (tk - 0.6)) / 0.9)
    k_up = ss((u - (tk + 0.5)) / 0.9)
    cx = PUPX + 10 + 420 * (1 - k_in)
    cy = PUPY - 10 - 560 * (1 - k_in) - 140 * k_up
    if u > tk - 0.6:
        out += forearm((cx + 300, cy - 760), (cx + 64, cy - 30), L=46)
        out += forearm((cx + 430, cy - 720), (cx + 96, cy - 36), L=42, bangles=False)
        out += cupped_hands(cx, cy, L=50)
    if u < tk + 0.35:
        out += mg(u, 'lie', PUPX, PUPY - 2, f=1, s=1.15, layer=52, tilt=-0.25 + sniff, eye='open')
    else:
        out += mg(u, 'look', cx - 10, cy + 6, f=1, s=0.85, layer=52, tilt=ease(u, tk + 0.35, tk + 1.0, 0.0, -0.35))
    if u > tk - 0.6:
        out += cupped_hands(cx, cy, L=50, front=True)
    return out


S3 = scene('pup', start_v=V('veryday') - 0.3, build=b_pup, dyn=d_pup, seed=9, speed=9000)
S3._cam = camk([(0.0, (1.5, 960, 560)), (S3.L(T('tookit_e')) + 0.8, (1.6, 980, 540))])
S3.post = post_light('paper')


# ================================================================== S4 the room drawn; the pup in its basket grows
def d_raised(u, S):
    out = []
    tp = getattr(S, '_pup_t', 1.0)
    tg = S.L(T('sidebyside'))
    bx, by = BASKET
    if tp + 0.1 < u < tg:
        out += mg(u, 'curl', bx, by - 26, f=1, s=0.4, layer=28)
    elif u >= tg:          # redrawn once, larger: nearly grown, too big for the basket, the tail over the edge
        out += mg(u, 'lie', bx + 6, by - 24, f=1, s=0.6, layer=28, eye='closed', t_rev=tg, speed=5000)
    return out


S4 = scene('raised', start_v=V('raised') - 0.3, build=b_room(pre=False, squeeze=2.6, pup=True), dyn=d_raised, seed=7,
           speed=12000)
S4._cam = camk([(0.0, (1.0, 960, 480)), (S4.L(T('sidebyside_e')) + 0.6, (1.6, 780, 620))])
S4.post = post_light('room')

MGS = 900                      # the mongoose's place on the floor, in front of the cradle's rocker


# ================================================================== S5 it sleeps by the cradle; it follows the boy
def d_follow(u, S):
    tf = S.L(T('followed'))
    out = []
    # she crosses right to left with the baby on her hip; stops once; goes on (the mongoose stops when she stops)
    a, b1, b2, e = tf - 0.5, tf + 2.0, tf + 2.8, tf + 5.0
    X0, XS, X1 = 1600, 700, 330
    if u < a:
        out += mg(u, 'curl', MGS, FL, f=1, layer=44)
        return out
    if u < b1:
        x, walking = X0 + (XS - X0) * (u - a) / (b1 - a), True
    elif u < b2:
        x, walking = XS, False
    else:
        x = XS + (X1 - XS) * min(1, (u - b2) / (e - b2))
        walking = u < e
    if walking:
        out += mom_walk(u, x, FL, f=-1, arm='m_hip', baby='hip', far_arm='m_swing')
    else:
        out += mom(u, x, FL, f=-1, arm='m_hip', baby='hip')
    # the mongoose uncurls (snap) as she passes it, then trots at her heel
    if x > MGS + 30:
        out += mg(u, 'curl', MGS, FL, f=1, layer=44)
    else:
        mx = min(MGS, x + 160)
        moving = walking and mx < MGS
        out += mg(u, 'run' if moving else 'stand', mx, FL, f=-1, layer=46, legs=trot(u, 0.42) if moving else 0.0,
                  tail=0.8, tilt=0.0 if moving else -0.1)
    return out


S5 = scene('follow', start_v=V('slept') - 0.3, build=b_room(baby=False), dyn=d_follow, seed=7, speed=99999)
_t5 = lambda k: S5.L(T(k))
S5._cam = camk([(0.0, (1.5, 960, 600)), (_t5('followed') - 0.3, (1.5, 1000, 600)), (_t5('followed') + 2.0, (1.35, 1100, 590)),
                (_t5('followed') + 5.0, (1.35, 640, 590))])
S5.post = post_light('room')


# ================================================================== S6 a wild thing: the beetle, the pounce, the yawn
def d_wild(u, S):
    tw, tt = S.L(T('wild')), S.L(T('teeth'))
    out = []
    # the mother's head and shoulder at the top left, turned toward it, the brow lowered a little
    out += mom(u, 860, FL, f=1, arm='m_babe', baby='chest', brow='stern', tilt=0.3, layer=60)
    MX = 1300
    # a small beetle walks along the floor line toward it
    bx = 1180 + 22 * u
    t_crouch, t_pounce = tw + 0.1, tw + 1.0
    if u < t_pounce + 0.05:
        B = ellpoly(bx, FL - 6, 9, 6, 14)
        out += [('f', B, 1.0, 50), ('w', B, (70, 66, 60), 0.8, 50), ('s', np.vstack([B, B[:1]]), 1.6, 1.0, 51)]
        for k in range(3):
            ph = 3 * math.sin(u * 14 + k)
            out.append(('s', np.array([(bx - 6 + 6 * k, FL - 4), (bx - 8 + 6 * k + ph, FL + 1)]), 1.2, 1.0, 51))
    if u < t_crouch:
        out += mg(u, 'stand', MX, FL, f=-1, tilt=0.15)
    elif u < t_pounce:
        out += mg(u, 'crouch', MX, FL, f=-1)
    elif u < t_pounce + 0.5:
        out += mg(u, 'run', MX - 70, FL, f=-1, legs=1.6)
    elif u < tt - 0.1:
        out += mg(u, 'sit', MX - 80, FL, f=-1, tilt=0.15)
    else:
        yawn = tt - 0.1 < u < tt + 1.3
        out += mg(u, 'yawn' if yawn else 'sit', MX - 80, FL, f=-1, tilt=-0.25 if yawn else 0.1)
    return out


S6 = scene('wild', start_v=V('wild') - 0.3, build=b_room(baby=False), dyn=d_wild, seed=7, speed=99999)
S6._cam = camk([(0.0, (2.3, 1150, 620)), (S6.L(T('teeth')), (2.3, 1150, 620)), (S6.L(T('teeth_e')) + 0.8, (2.45, 1170, 625))])
S6.post = post_light('room')


# ================================================================== S7 she never quite trusted it
BABY_FLOOR = 1290


def d_trust(u, S):
    tt = S.L(T('trusted'))
    out = []
    t_bend, t_lift, t_turn, t_look = tt + 0.5, tt + 1.1, tt + 1.9, tt + 2.5
    # the baby on a cloth on the floor until she lifts him
    if u < t_lift:
        C = ellpoly(BABY_FLOOR, FL - 4, 90, 12, 24)
        out += [('w', C, (232, 222, 196), 0.6, 30), ('s', smooth((BABY_FLOOR - 90, FL - 2), (BABY_FLOOR, FL + 6),
                                                                 (BABY_FLOOR + 90, FL - 2)), 1.4, 0.6, 30)]
        out += K.baby_cradle_items(BABY_FLOOR, FL - 18, L=31)
    # the mongoose trots up to him from the cradle, nose toward him, tail up; then sits back, head tilted, looking up
    MX = 1150
    if u < 0.7:
        out += mg(u, 'run', 960 + (MX - 960) * u / 0.7, FL, f=1, legs=trot(u, 0.4), tail=0.9)
    elif u < t_lift + 0.2:
        out += mg(u, 'stand', MX, FL, f=1, tail=0.9, tilt=0.15)
    else:
        out += mg(u, 'look', MX + 10, FL, f=1, tilt=ease(u, t_lift + 0.2, t_lift + 0.8, 0.0, -0.35))
    # the mother steps in from the right, bends, lifts him into both arms, turns a half step away, looks back down at it
    # (the standing bow could not bring her hands to the floor: the baby vanished into her arms from a metre up,
    # sweep Dec 6) she kneels beside him, bows and takes him in both hands, rises with him at her chest
    XM = BABY_FLOOR + 130 * WS
    if u < t_bend - 0.25:
        x = 1580 + (XM - 1580) * min(1.0, u / max(0.3, t_bend - 0.25))
        out += mom_walk(u, x, FL, f=-1, arm='m_side') if u < t_bend - 0.3 else mom(u, XM, FL, f=-1, arm='m_side')
    elif u < t_lift:
        k = ss((u - (t_bend - 0.25)) / (t_lift - t_bend + 0.25))
        hand = K.hand_at((30 + (115 - 30) * k, -128 + (-60 + 128) * k))
        out += mom_kneel(u, XM, FL, f=-1, arm=hand, far_arm=hand, bow=0.6 * k, tilt=0.3 * k, eyes='down')
    elif u < t_turn - 0.3:
        out += mom_kneel(u, XM, FL, f=-1, arm='m_babe', baby='chest', bow=0.15, tilt=0.2, eyes='down')
    elif u < t_turn:
        out += mom(u, XM, FL, f=-1, arm='m_babe', baby='chest', tilt=0.2)
    else:
        x = XM + 40 * ss((u - t_turn) / 0.4)
        F = K.mother(arm='m_babe', baby='chest')
        if u > t_look:
            head_back(F)
        out += momF(u, F, x, FL, f=1, tilt=0.25 if u > t_look else 0.0)
    return out


S7 = scene('trust', start_v=V('trusted') - 0.3, build=b_room(baby=False), dyn=d_trust, seed=7, speed=99999)
S7._cam = camk([(0.0, (1.7, 1300, 560))])
S7.post = post_light('room')


# ================================================================== S8 the doorway, the empty pot; the husband far off
def d_morning(u, S):
    th = S.L(T('husband'))
    out = birds_far(u, 1400 + 40 * u, 280, n=2)
    F = K.mother(arm='m_hip', pot='hip')
    back = u > th + 2.4
    if back:                              # she looks back over her shoulder into the dark room
        head_back(F)
    out += momF(u, F, 970, STEP_B[2], f=1, tilt=-0.05 if not back else 0.05)
    if th - 0.4 < u < th + 4.0:           # the husband, small and far off near the well, walking away out of frame
        x = WELL + 60 + 120 * (u - th + 0.4)
        st, lift, bob = gait(u, 1.0, 0.6)
        out += dynfig(u, None, K.husband(stride=st, lift=lift), x, GY + bob * 0.5, layer=30, seed=41, s=0.5, f=1)
    return out


S8 = scene('morning', start_v=V('morning') - 0.3, build=b_yard(), dyn=d_morning, seed=5, speed=99999)
_t8 = lambda k: S8.L(T(k))
S8._cam = camk([(0.0, (1.2, 1300, 540)), (_t8('morning_e') - 0.2, (1.2, 1450, 540)), (_t8('husband') + 0.4, (1.2, 3050, 540)),
                (_t8('husband_e') + 1.2, (1.2, 3050, 540)), (_t8('husband_e') + 3.0, (1.2, 1300, 540))])
S8.post = post_light('morning')


# ================================================================== S9 she stands at the door for a long moment; then goes
def jamb_occ(L=48):
    """the wall left of the doorway (and the yard beyond it), drawn over a figure that walks out through the door"""
    x0 = DOOR_A[0]
    out = [('f', rect(-900, CEIL - 16, x0, FL + 300), 1.0, L),
           ('w', rect(-900, CEIL - 16, RX0, FL), (214, 200, 170), 0.45, L), ('w', rect(RX0, CEIL, x0, FL), K.WALL, 0.5, L),
           ('w', rect(-900, FL, x0, FL + 300), (196, 164, 120), 0.4, L),
           ('s', np.array([(x0, FL), (x0, DOOR_A[1])], float), 3.0, 1.0, L + 1),
           ('s', np.array([(x0 - 14, FL), (x0 - 14, DOOR_A[1] - 14)], float), 1.8, 1.0, L + 1),
           ('s', np.array([(RX0, CEIL), (RX0, FL)], float), 2.6, 1.0, L + 1),
           ('s', np.array([(RX0 - 40, FL), (x0, FL)], float), 3.0, 1.0, L + 1)]
    return out


def d_door(u, S):
    tm, tw = S.L(T('moment')), S.L(T('went'))
    out = []
    head_up = ease(u, tm - 0.1, tm + 0.6, 0.0, 1.0) if u < tw + 0.8 else ease(u, tw + 0.8, tw + 1.6, 1.0, 0.0)
    after = u > tw + 1.0
    out += mg(u, 'lie', MGS, FL, f=-1 if not after else 1, eye='open', tail=head_up if not after else 0.0)
    xd = 330
    if u < tw:
        out += mom(u, xd, FL, f=1, arm='m_hip', pot='hip', tilt=0.12 if u > tm else 0.05)
    else:                                  # she turns (snap) and steps out of the doorway and out of frame
        x = xd - 300 * (u - tw - 0.15) / 1.1 if u > tw + 0.15 else xd
        if x > DOOR_A[0] - 140:
            if u > tw + 0.15:
                out += mom_walk(u, x, FL, f=-1, arm='m_hip', pot='hip')
            else:
                out += mom(u, x, FL, f=-1, arm='m_hip', pot='hip')
        out += jamb_occ()
    return out


S9 = scene('door', start_v=V('asleep') - 0.3, build=b_room(pot=False), dyn=d_door, seed=7, speed=99999)
_t9 = lambda k: S9.L(T(k))
S9._cam = camk([(0.0, (1.45, 660, 590)), (_t9('went_e') + 0.8, (1.45, 660, 590)), (_t9('went_e') + 3.0, (1.7, 860, 620))])
S9.post = post_light('room')


# ================================================================== S10 the cobra comes in through the gap in the wall
COBRA_L = 340
COBRA_HEAD = 1300               # where its head stops, well short of the cradle


def cobra_in(u, t0, t1, t2):
    """head position: out of the gap from t0, the whole length in by t1, sliding left to COBRA_HEAD by t2"""
    gx = GAP[0] - 10
    if u < t0:
        return None
    if u < t1:
        return gx - COBRA_L * (u - t0) / (t1 - t0)
    return gx - COBRA_L - (gx - COBRA_L - COBRA_HEAD) * ss((u - t1) / max(0.1, t2 - t1))


def cobra_at(u, xh, rise=0.0, hood=0.0, L=40):
    gx = GAP[0] - 6
    C = K.snake_line(xh + COBRA_L, xh, FL + 6, amp=12, ph=u * 3.0 * (1 - rise), rise=rise)
    if C[:, 0].max() > gx:                  # the part still inside the gap is not seen
        C = C[C[:, 0] <= gx]
    if len(C) < 3:
        return []
    return K.cobra_items(C, hood=hood, L=L)


def d_gone(u, S):
    tc, tt = S.L(T('cobra')), S.L(T('toward'))
    out = []
    xh = cobra_in(u, tc, tc + 2.2, tt + 2.2)
    if xh is not None:
        out += cobra_at(u, xh)
    up = ease(u, tt + 0.6, tt + 1.4, 0.0, 1.0)
    out += mg(u, 'lie', MGS, FL, f=1, eye='open', tail=up)
    return out


S10 = scene('gone', start_v=V('gone') - 0.3, build=b_room(pot=False), dyn=d_gone, seed=7, speed=99999)
_t10 = lambda k: S10.L(T(k))
S10._cam = camk([(0.0, (1.6, 1380, 620)), (_t10('cobra'), (1.6, 1380, 620)), (_t10('toward_e') + 1.0, (1.6, 1160, 620))])
S10.post = post_light('room')


# ================================================================== S11 the mongoose rose; it was small; the snake was not
LOWCAM = (2.3, 1180, 756 - 162 / 2.3)    # the floor line raised to about 65 percent of the frame
MGF = 1110                                # where it stands, between the cobra and the cradle


def d_rose(u, S):
    tr, tn = S.L(T('rose')), S.L(T('snakenot'))
    out = []
    rise = ease(u, tn - 0.1, tn + 0.8, 0.0, 1.0)
    out += cobra_at(0.0, COBRA_HEAD, rise=rise, hood=ease(u, tn + 0.3, tn + 0.9, 0.0, 1.0))
    if u < tr:
        out += mg(u, 'lie', MGS, FL, f=1, eye='open', tail=1.0)
    else:
        k = ss((u - tr) / 0.6)
        x = MGS + (MGF - MGS) * k
        out += mg(u, 'stand', x, FL, f=1, bristle=True, tail=0.3, legs=trot(u, 0.35) if k < 1 else 0.0,
                  breathe=math.sin(u * 5) * (k >= 1))
    return out


S11 = scene('rose', start_v=V('rose') - 0.3, build=b_room(pot=False), dyn=d_rose, seed=7, speed=99999)
S11._cam = camk([(0.0, LOWCAM), (S11.L(T('snakenot_e')) + 0.6, (2.4, 1185, 756 - 162 / 2.4))])
S11.post = post_light('room')


# ================================================================== S12 it fought anyway, until the snake lay still
SW_C = (1200, FL - 52)


def swirl(u, t0, t1, L=60):
    """a round swirl of fast ink strokes and dust ticks turning on the spot; out of it show, in turn, only a tail tip,
    a loop of charcoal line, a pair of ears. No teeth, no strike, no bite is drawn. It thins stroke by stroke after t1."""
    out = []
    cx, cy = SW_C
    rng = np.random.default_rng(int(u * 24) // 2)
    n = 26
    keep = 1.0 if u < t1 else max(0.0, 1 - (u - t1) / 1.1)
    k_in = min(1.0, (u - t0) / 0.25)
    for i in range(int(n * keep * k_in)):
        r = rng.uniform(40, 125)
        a0 = rng.uniform(0, 360) + u * 400
        span = rng.uniform(90, 230)
        out.append(('s', arc(cx + rng.uniform(-14, 14), cy + rng.uniform(-10, 10), r, r * 0.62, a0, a0 + span, 24), 
                    rng.uniform(1.6, 3.2), 0.9, L))
    for i in range(int(18 * keep * k_in)):          # dust ticks
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(110, 160)
        x, y = cx + r * math.cos(a), cy + r * 0.55 * math.sin(a)
        if y > FL + 4:
            continue
        out.append(('s', np.array([(x, y), (x + 8 * math.cos(a), y + 5 * math.sin(a))]), 1.4, 0.6, L))
        out.append(('w', ellpoly(x, y, 10, 6, 10), K.STRAW, 0.5, L - 1))
    out.append(('f', ellpoly(cx, cy, 128 * keep, 82 * keep, 40), 1.0, L - 2)) if keep > 0.05 else None
    out.append(('w', ellpoly(cx, cy + 20, 150 * keep, 40 * keep, 30), K.STRAW, 0.35 * keep, L - 2)) if keep > 0.05 else None
    if u < t1:
        ph = int((u - t0) / 0.5) % 3
        if ph == 0:     # the tail tip
            T_ = smooth((cx + 60, cy - 30), (cx + 110, cy - 70), (cx + 150, cy - 80))
            out += [('s', T_, 9, 1.0, L + 1), ('s', T_, 5.5, 1.0, L + 1)] if False else []
            C = smooth((cx + 70, cy - 40), (cx + 110, cy - 70), (cx + 150, cy - 82), n=16)
            F = K.Fig()
            K._ftube(F, C - (cx, cy), 8, 1, lo=0)
            out += K.fig_items(F, cx, cy, L + 1)
        elif ph == 1:   # a loop of charcoal line
            Cc = np.vstack([arc(cx - 60, cy - 40, 46, 26, 160, 400, 30)])
            out += K.tube(Cc, 7, 9, L=L + 1)
        else:           # a pair of ears
            for dx in (-14, 4):
                out.append(('s', arc(cx + 30 + dx, cy - 92, 7, 6.5, 150, 390, 14), 2.2, 1.0, L + 1))
            out.append(('w', ellpoly(cx + 25, cy - 82, 24, 10, 16), K.MONG, 0.6, L + 1))
    return out


def d_fought(u, S):
    tf, ts = S.L(T('fought')), S.L(T('still1'))
    out = []
    t_clear = ts + 0.3
    if u < tf + 0.05:
        out += cobra_at(0.0, COBRA_HEAD, rise=1.0, hood=1.0)
        out += mg(u, 'stand', MGF, FL, f=1, bristle=True, tail=0.3, breathe=math.sin(u * 5))
    elif u < tf + 0.3:      # it springs (snap to the stretched pose)
        out += cobra_at(0.0, COBRA_HEAD, rise=1.0, hood=1.0)
        out += mg(u, 'run', MGF + 60, FL - 10, f=1, legs=1.2, tail=0.5)
    if u >= tf + 0.2:
        out += swirl(u, tf + 0.2, t_clear)
    if u > t_clear + 0.3:   # the snake lies still, a loose S, whole; the mongoose stands over it, sides going in and out
        out += K.cobra_still(1150, 1150 + COBRA_L, FL + 8, L=40)
        out += mg(u, 'stand', 1150, FL + 2, f=1, layer=50, stain=True, breathe=math.sin(u * 4.2), tilt=0.28, tail=0.0)
    return out


S12 = scene('fought', start_v=V('fought') - 0.3, build=b_room(pot=False), dyn=d_fought, seed=7, speed=99999)
S12._cam = camk([(0.0, (2.4, 1185, 756 - 162 / 2.4))])
S12.post = post_light('room')
S12.texts = [card('It fought anyway.', S12.L(T('fought')) + 0.2, size=100, x=960, y=190, dur=1.4)]


# ================================================================== S13 the baby slept through all of it
def d_slept(u, S):
    out = []
    rock = 0.05 * math.exp(-u * 0.9) * math.sin(u * 4.4)
    out += cradle_items(rock=rock, L=24) + cradle_items(front=True, rock=rock)
    bx, by = CR[0] + 6, BABY_Y
    ca, sa = math.cos(rock), math.sin(rock)
    px, py = bx - CR[0], by - FL
    out += K.baby_cradle_items(CR[0] + px * ca - py * sa, FL + px * sa + py * ca, L=27)
    # its nose and front paws come up on the cradle's edge at the right (its muzzle seen from behind), it looks in,
    # and drops down again
    t0, t1 = 0.9, 2.6
    up = ss((u - t0) / 0.4) * (1 - ss((u - t1) / 0.35))
    if up > 0.01:
        out += mg(u, 'look', CR[0] + CRW + 36, FL - 36 + 70 * (1 - up), f=-1, layer=26, tilt=0.35, s=0.62)
    return out


S13 = scene('slept', start_v=V('slept2') - 0.3, dyn=d_slept, seed=7, speed=99999,
            build=b_room(pot=False, cradle=False))
S13._cam = camk([(0.0, (2.5, 960, 650)), (S13.L(T('slept2_e')) + 1.2, (2.65, 965, 650))])
S13.post = post_light('room')


# ================================================================== S14 proud and worn out, it runs to the gate
def d_proud(u, S):
    tp, tm = S.L(T('proud')), S.L(T('meet'))
    out = birds_far(u, 900 + 30 * u, 280, n=2)
    t_out, t_shake, t_run, t_gate = 0.1, 0.9, 1.6, tm + 0.1
    gx = (GATE[0] + GATE[1]) / 2
    if u < t_shake:
        x = 960 + 140 * ss((u - t_out) / 0.8)
        out += mg(u, 'stand', x, STEP_B[2] if x < 1065 else GY, f=1, legs=trot(u, 0.4), stain=True)
    elif u < t_run:
        wig = 0.12 * math.sin((u - t_shake) * 30) * (1 - (u - t_shake) / 0.7)
        out += mg(u, 'stand', 1100, GY, f=1, tilt=wig, stain=True, bristle=0.2 < u - t_shake < 0.5)
    elif u < t_gate:
        x = 1100 + (gx - 1100) * min(1, (u - t_run) / (t_gate - t_run))
        out += mg(u, 'run', x, GY, f=1, legs=trot(u, 0.32), tail=0.6, stain=True)
    else:
        out += mg(u, 'look', gx, GY, f=1, tilt=-0.2, stain=True)
    return out


S14 = scene('proud', start_v=V('proud') - 0.3 - 0.0, build=b_yard(), dyn=d_proud, seed=5, speed=99999)
S14._cam = camk([(0.0, (1.4, 1180, 560)), (S14.L(T('meet_e')), (1.4, 1380, 560))])
S14.post = post_light('morning')


# ================================================================== S15 she comes up the path; it runs to meet her
def d_path(u, S):
    tr = S.L(T('running'))
    out = birds_far(u, 2100 + 30 * u, 260, n=2)
    t_stop = tr + 1.6
    if u < t_stop:
        x = 2560 + (MOMP - 2560) * min(1, u / t_stop)
        out += mom_walk(u, x, GY, f=-1, arm='m_pot', far_arm='m_swing', pot='head', period=1.2, amp=0.5)
    else:
        out += mom(u, MOMP, GY, f=-1, arm='m_pot', pot='head', tilt=0.15)
    gx = (GATE[0] + GATE[1]) / 2
    if u < tr:
        out += mg(u, 'look', gx, GY, f=1, tilt=-0.2, stain=True)
    elif u < tr + 1.0:
        out += mg(u, 'run', gx + (MGP - gx) * (u - tr) / 1.0, GY, f=1, legs=trot(u, 0.3), tail=0.6, stain=True)
    else:
        out += mg(u, 'look', MGP, GY, f=1, tilt=-0.3, stain=True)
    return out


S15 = scene('path', start_v=V('path') - 0.3, build=b_yard(), dyn=d_path, seed=5, speed=99999)
S15._cam = camk([(0.0, (1.15, 2150, 560)), (S15.L(T('running')) + 1.6, (1.15, 1860, 560))])
S15.post = post_light('morning')


# ================================================================== S16 insert: its mouth, stained dark; her fear
def d_mouth(u, S):
    ts, tf = S.L(T('stained')), S.L(T('feared'))
    out = []
    F = K.mong_head_big(eye='open', stain=True)
    out += dynfig(u, None, F, 470, 760, layer=30, seed=17, s=1.6, f=1)
    wide = u > ts - 0.05
    out += mom(u, 1420, 600 + 298 * 2.3, f=-1, s=2.3, arm='m_pot', pot='head', eyes='wide' if wide else 'open',
               brow='raised' if wide else 'soft', tilt=0.18, layer=40)
    if u > tf - 0.1:          # the yawn from shot 6 comes back in thin grey line only, small, above her head
        G = K.Fig()
        K._mhead(G, 0, 0, eye='open', yawn=True, line_only=True, s=4.2, a=0.5)
        out += dynfig(u, tf - 0.1, G, 1080, 200, layer=60, seed=19, s=1.0, f=1, speed=1100)
    return out


S16 = scene('mouth', start_v=V('mouth') - 0.3, dyn=d_mouth, seed=11, speed=99999, build=None)
S16._cam = camk([(0.0, (1.0, 960, 540))])
S16.post = post_light('paper')


# ================================================================== S17 she did not call out; she did not go in and look
GATECAM = (1.25, 1420, 560)


def fear_face():
    return dict(eyes='wide', brow='raised')


def d_callout(u, S):
    tl = S.L(T('look'))
    out = []
    out += mg(u, 'look', MGP, GY, f=1, tilt=-0.3, stain=True)
    out += mom(u, MOMP, GY, f=-1, arm='m_pot', far_arm='m_potb', pot='head', tilt=0.15, **fear_face())
    # on "go in and look" the doorway's dark inside lightens very slightly for a moment, as if the room were waiting
    k = math.sin(math.pi * min(1, max(0, (u - tl) / 1.6)))
    if k > 0:
        d0, d1, d2, d3 = DOOR_B
        out.append(('w', rect(d0 + 4, d1 + 4, d2 - 4, d3), (250, 240, 214), 0.0, 8))
        out.append(('w', ellpoly((d0 + d2) / 2, (d1 + d3) / 2 + 40, 50, 110, 20), (255, 250, 230), 0.0, 8))
        S._door_k = k
    return out


def p_callout(out, u, cam, S=None):
    out = post_light('morning')(out, u, cam)
    tl = S17.L(T('look'))
    k = math.sin(math.pi * min(1, max(0, (u - tl) / 1.6)))
    if k > 0.001:              # lift the doorway's darkness a touch (screen space)
        d0, d1, d2, d3 = DOOR_B
        x0, y0 = to_screen((d0, d1), cam)
        x1, y1 = to_screen((d2, d3), cam)
        x0, x1, y0, y1 = int(max(0, x0)), int(min(W, x1)), int(max(0, y0)), int(min(H, y1))
        if x1 > x0 and y1 > y0:
            out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - 0.18 * k) + 235 * 0.18 * k
    return out


S17 = scene('callout', start_v=V('callout') - 0.3, build=b_yard(), dyn=d_callout, seed=5, speed=99999)
S17._cam = camk([(0.0, GATECAM)])
S17.post = p_callout
S17.texts = [card('She did not look.', S17.L(T('look')) + 0.4, size=100, x=520, y=190, dur=1.3)]


# ================================================================== S18 she threw the heavy pot (the mongoose not in frame)
def d_threw(u, S):
    tt = S.L(T('threw'))
    out = []
    # the arms come forward and down from the head in one eased arc; the pot leaves her hands and drops out of frame
    k = ss((u - (tt + 0.05)) / 0.6)
    hp = np.array(AH['m_pot'], float)
    hq = np.array(AH['m_open'], float)
    a0, a1 = math.atan2(hp[1] + 246, hp[0] - 12), math.atan2(hq[1] + 246, hq[0] - 12)
    r0, r1 = math.hypot(*(hp - (12, -246))), math.hypot(*(hq - (12, -246)))
    a, r = a0 + (a1 - a0) * k, r0 + (r1 - r0) * k
    near = (12 + r * math.cos(a), -246 + r * math.sin(a))
    bp = np.array(AH['m_potb'], float)
    b0 = math.atan2(bp[1] + 242, bp[0] + 2)
    rb0 = math.hypot(bp[0] + 2, bp[1] + 242)
    bq = hq + (-14, 4)
    b1 = math.atan2(bq[1] + 242, bq[0] + 2) - 2 * math.pi * (1 if b0 > 0 else 0)
    rb1 = math.hypot(bq[0] + 2, bq[1] + 242)
    if b1 < b0 - math.pi:
        b1 += 2 * math.pi
    ab, rb = b0 + (b1 - b0) * k, rb0 + (rb1 - rb0) * k
    far = (-2 + rb * math.cos(ab) + 14, -242 + rb * math.sin(ab) - 4)
    AH['_mo2'] = far
    x0, y0, s_ = MOMP, GY, WS * 1.0
    out += mom(u, x0, y0, f=-1, arm=K.hand_at(near), far_arm='_mo2', tilt=0.1, **fear_face())
    # the pot: on her head, then carried by the hands, then free, falling out of the bottom of the frame
    rel = 0.55
    if k < rel:
        q = min(1.0, k / rel)
        px = 14 * (1 - q) + (near[0] - 10) * q
        py = -362 * (1 - q) + (near[1] - 16) * q
        out += K.pot_items(x0 - px * s_, y0 + (py + 30) * s_, s_, L=46)
    else:
        tr = tt + 0.05 + 0.6 * (0.55 + 0.1)
        dt = max(0.0, u - tr)
        px = near[0] + 30 + 300 * dt
        py = near[1] - 16 + 900 * dt * dt + 200 * dt
        if py < 400:
            out += K.pot_items(x0 - px * s_, y0 + (py + 30) * s_, s_, L=46)
    return out


S18 = scene('threw', start_v=V('threw') - 0.3, build=b_yard(), dyn=d_threw, seed=5, speed=99999)
S18._cam = camk([(0.0, (2.5, MOMP - 70, 486))])
S18.post = post_light('morning')


def d_broke(u, S):
    out = K.pool_items(PILE, GY + 4, min(1.0, 0.15 + u / 2.6), L=4)
    out += K.shards_items(PILE, GY + 4, u, L=40)
    return out


S18b = scene('broke', start_v=V('broke') - 0.2, build=b_yard(), dyn=d_broke, seed=5, speed=99999)
S18b._cam = camk([(0.0, (2.4, PILE, GY - 40))])
S18b.post = post_light('morning')


# ================================================================== S19 the mongoose lay still (as if asleep)
def d_still2(u, S):
    out = []
    k = min(1.0, 0.75 + (u + 2.0) / 12.0)
    out += K.pool_items(PILE, GY + 4, k, L=4, wide=1.15)
    out += K.shards_items(PILE, GY + 4, 9.0, L=40)
    # curled on its side in its sleeping ring, nose tucked under its tail, eyes one closed stroke; no mark, no stain
    out += mg(u, 'curl', MGP + 10, GY + 4, f=1, eye='closed', layer=44)
    out += mom(u, MOMP, GY, f=-1, arm='m_open', far_arm='m_open', tilt=0.22, eyes='wide', brow='raised')
    return out


S19 = scene('still2', start_v=V('still2') - 0.3, build=b_yard(), dyn=d_still2, seed=5, speed=99999)
S19._cam = camk([(0.0, GATECAM)])
S19.post = post_light('morning')


# ================================================================== S20 she ran inside; the baby; the cobra; she understood
COBRA_LIE = (1180, 1180 + COBRA_L, FL + 10)


def d_inside(u, S):
    tr, tc, tf, tu = (S.L(T(k)) for k in ('raninside', 'cradle', 'floor', 'understood'))
    out = []
    out += K.cobra_still(COBRA_LIE[0], COBRA_LIE[1], COBRA_LIE[2], L=40)
    XS = 730
    t_stop = tr + 1.1
    if u < t_stop:
        x = 180 + (XS - 180) * min(1, (u - 0.0) / t_stop)
        st, lift, bob = gait(u, 0.6, 0.9)
        out += dynfig(u, None, K.mother(stride=st, lift=lift, arm='m_reach', far_arm='m_swing', eyes='wide',
                                        brow='raised'), x, FL + bob, layer=40, seed=31, s=WS, f=1, bow=0.18)
        if x < DOOR_A[0] + 40:
            out += jamb_occ()
    else:
        drop = ease(u, tc + 0.6, tc + 1.6, 0.0, 0.12)
        look = 0.3 if u < tf + 0.6 else ease(u, tf + 0.6, tf + 1.4, 0.3, 0.55)
        F = K.mother(arm=K.hand_at((112, -104)), far_arm=(98, -108), eyes='open', brow='raised')
        turned = u > tu + 0.8
        if u > tu:
            look = ease(u, tu, tu + 0.8, look, -0.05)
        if turned:
            head_back(F)
            look = ease(u, tu + 0.8, tu + 1.8, -0.05, -0.1)
        out += momF(u, F, XS, FL, f=1, bow=drop, tilt=look)
    return out


S20 = scene('inside', start_v=V('raninside') - 0.3, build=b_room(pot=False), dyn=d_inside, seed=7, speed=99999)
_t20 = lambda k: S20.L(T(k))
S20._cam = camk([(0.0, (1.1, 760, 500)), (_t20('raninside_e') + 0.4, (1.25, 820, 520)),
                 (_t20('cradle'), (2.4, 930, 640)), (_t20('unharmed_e'), (2.4, 930, 640)),
                 (_t20('floor') + 0.3, (2.3, 1240, 700)), (_t20('floor_e') + 0.6, (2.3, 1340, 700)),
                 (_t20('understood') - 0.2, (2.0, 780, 520)), (_t20('understood_e') + 2.0, (2.0, 770, 515))])
S20.post = post_light('room')


# ================================================================== S21 she went back out, knelt, lifted it, held it
def d_backout(u, S):
    tk, tl, th = S.L(T('knelt')), S.L(T('lifted')), S.L(T('held'))
    out = []
    out += K.pool_items(PILE, GY + 4, 1.0, L=4, wide=1.15)
    out += K.shards_items(PILE, GY + 4, 9.0, L=40)
    XK = MGP - 100
    if u < tk:
        x = 1060 + (XK - 1060) * min(1, u / tk)
        out += mom_walk(u, x, GY, f=1, arm='m_side', period=1.4, amp=0.45, tilt=0.15)
    elif u < tl:
        out += mom_kneel(u, XK, GY + 4, f=1, arm='m_side', tilt=0.25)
    elif u < tl + 0.9:
        k = ss((u - tl) / 0.9)
        out += mom_kneel(u, XK, GY + 4, f=1, arm=K.hand_at((60 + 70 * k, -150 + 110 * k)), bow=0.5 * k, tilt=0.3)
    if u < tl + 0.9:
        out += mg(u, 'curl', MGP + 10, GY + 4, f=1, eye='closed')
    else:               # gathered up against her chest: only its curled back and the tip of its tail show over her arm
        bow = ease(u, th - 0.3, th + 0.8, 0.1, 0.22)
        out += mom_kneel(u, XK, GY + 4, f=1, arm=None, mong=True, bow=bow, tilt=ease(u, tl + 0.9, th + 0.8, 0.2, 0.45))
    return out


S21 = scene('backout', start_v=V('backout') - 0.3, build=b_yard(), dyn=d_backout, seed=5, speed=99999)
S21._cam = camk([(0.0, (1.4, 1560, 560)), (S21.L(T('held_e')) + 0.5, (1.5, 1620, 570))])
S21.post = post_light('morning')


# ================================================================== S22 she wept. It changed nothing.
def d_wept(u, S):
    tw = S.L(T('wept'))
    out = K.pool_items(PILE, GY + 4, 1.0, L=4, wide=1.15)
    out += K.shards_items(PILE, GY + 4, 9.0, L=40)
    sob = 0.05 * math.sin(math.pi * min(2, max(0, (u - tw) / 0.7))) ** 2 if u > tw else 0.0
    out += mom_kneel(u, MGP - 100, GY + 4, f=1, arm=None, mong=True, bow=0.22 + sob, tilt=0.45)
    if u > S.L(T('changed')):
        out += birds_far(u, 2600 + 40 * u, 250, n=3)
    return out


S22 = scene('wept', start_v=V('wept') - 0.3, build=b_yard(), dyn=d_wept, seed=5, speed=99999)
S22._cam = camk([(0.0, (1.3, 1640, 590)), (S22.L(T('changed_e')) + 2.0, (0.52, 1700, 470))])
S22.post = post_light('morning')


# ================================================================== S23 dusk: the lamp, the cradle, the empty basket
def d_dusk(u, S):
    tc = S.L(T('carried'))
    rock = 0.025 * math.sin(u * 1.6)
    out = cradle_items(rock=rock, L=24) + cradle_items(front=True, rock=rock)
    bx, by = CR[0] + 6, BABY_Y
    ca, sa = math.cos(rock), math.sin(rock)
    px, py = bx - CR[0], by - FL
    out += K.baby_cradle_items(CR[0] + px * ca - py * sa, FL + px * sa + py * ca, L=27)
    out += lamp_items(1.0, L=20)
    look = 0.32 if u < tc else ease(u, tc, tc + 1.4, 0.32, 0.04)
    XM = CR[0] + CRW + 100       # close enough that the arm rests on the edge, elbow low (not a straight reach)
    hx = (XM - (CR[0] + CRW - 16)) / WS
    out += mom_kneel(u, XM, FL, f=-1, arm=K.hand_at((hx, -104)), tilt=look, bow=0.04 * math.sin(u * 1.6))
    return out


S23 = scene('dusk', start_v=V('onemoment') - 0.3, build=b_room(pot=False, dusk=True, cradle=False), dyn=d_dusk, seed=7,
            speed=99999)
S23._cam = camk([(0.0, (1.05, 940, 480)), (S23.L(T('carried_e')) + 1.0, (1.4, 880, 560))])
S23.post = post_light('dusk', glows=[(LAMP[0] + 32, LAMP[1] - 30, 260), (CR[0], FL - 80, 300)])
S23.texts = [card('One moment to look.', S23.L(T('onemoment')) + 0.3, size=100, x=600, y=190, dur=1.4)]


# ================================================================== end card
SE = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=29)
SE.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
            dict(txt='Subscribe for more', size=60, x=960, y=918, t0=SE.L(T('subscribe')) + 0.55, dur=1.0)]

SCENES.sort(key=lambda s: s.start)
