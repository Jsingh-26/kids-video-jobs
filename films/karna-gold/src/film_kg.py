"""Wisdom Tales: Karna's Gold (a folk tale told of the Mahabharata). 16:9, 24 fps, pen line + soft wash.
Machinery from the earlier Wisdom Tales; Krishna, Arjuna, Karna, the farmers and the villagers in figs_kg.py."""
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
    if spec.get('fade'):       # whole line fades in: a left-to-right wipe showed "I" alone (read as a stray stroke)
        alpha *= min(1.0, max(0.0, p))
        m = np.ones_like(m)
        p = 1.0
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
    return dict(txt=txt, size=size, x=x, y=y, t0=t0, dur=dur, t_out=t_out, bold=True, knock=True, fade=True)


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
# Karna's Gold (Wisdom Tales). Everything above this line is the shared machinery of the earlier Wisdom Tales films.
# Shot numbers follow /mnt/project-files/wisdom-tales/karna-gold/story-plan.md section 5.
# ##################################################################################################################
import figs_kg as K
from figs import place
from figs_kg import hero, hero_seated, villager, gold_lump, balance_items, balance_lying, spade_items


def V(k):
    return v(T(k))


def snap(u, keys):
    val = keys[0][1]
    for t, x in keys:
        if u >= t:
            val = x
    return val


def ease(u, t0, t1, a, b):
    return a + (b - a) * ss((u - t0) / max(1e-6, t1 - t0))


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def clip_above(P, ymin):
    """keep the part of polygon P with y >= ymin (the gold rising from the foot)"""
    Q = np.asarray(P, float) * np.array([1, -1])
    R = clip_poly_below(Q, -ymin)
    return None if R is None else R * np.array([1, -1])


def rot_items(items, c, ang):
    if not ang:
        return items
    ca, sa = math.cos(ang), math.sin(ang)
    out = []
    for it in items:
        Q = np.asarray(it[1], float) - c
        P = np.stack([c[0] + Q[:, 0] * ca - Q[:, 1] * sa, c[1] + Q[:, 0] * sa + Q[:, 1] * ca], 1)
        out.append((it[0], P) + tuple(it[2:]))
    return out


def line_only(items, a=0.5):
    """a figure drawn without colour: grey line only, no fills, no washes"""
    return [(it[0], it[1], it[2] * 0.8, a, it[-1]) for it in items if it[0] == 's']


def hand_world(x, y, s, f, pose, far=False):
    hx, hy = K.ARM_HANDS[pose]
    if far:
        hx, hy = hx - 14, hy + 4
    return (x + f * (hx + 8) * s, y + hy * s)


# ================================================================== palette
SKY_MORN = (247, 235, 200)
SKY_NOON = (251, 244, 220)
APRICOT = (242, 178, 122)
PEACH = (245, 198, 160)
DUSKBLUE = (175, 195, 218)
STRAW = K.STRAW
OLIVE = K.OLIVE
EARTHH = (196, 184, 130)          # the hills before they turn: dusty olive and straw
GOLDC = K.GOLD
GOLDHI = K.GOLDHI
LEAFG = (128, 150, 96)
TRUNKC = (150, 118, 88)
SHADOWC = (140, 128, 160)

# ================================================================== location A: the valley (one wide side view)
GY = 735                  # the far ground line: the village and the hills stand on it
RY = GY + 48              # the road (where people stand and walk)
TREE_X = 740              # the big shade tree
ROCK_X = 560              # the flat rock under it (Arjuna's seat)
KR_X = 930                # Krishna's place under the tree
S_V = 0.72                # people in the valley
HUTS = (1180, 1360, 1540)
WELL_X = 1270
LH = (1700, 3000, 2300, GY - 470)     # left hill: foot x0, x1, peak x, peak y
RH = (2560, 3880, 3220, GY - 392)     # right hill
SUN_SET = (330, GY - 88)
SUN_MORN = (3430, 250)
SUN_R = 48
WORK = 1860               # the work site at the foot of the left hill (seen small from shot 12)
CAM_HOME = (1.45, 745, 619)           # the two-shot under the tree: Arjuna left third, Krishna right third


def cam_ground(z, cx, frac=0.68, y=GY):
    """camera at zoom z, centre x cx, with world height y at the given fraction of the frame"""
    return (z, cx, y - (frac * 1080 - 540) / z)


def hill_poly(h, n=60):
    x0, x1, px, py = h
    xs = np.linspace(x0, x1, n)
    ys = []
    for x in xs:
        if x <= px:
            k = (x - x0) / (px - x0)
            ys.append(GY - (GY - py) * math.sin(k * math.pi / 2) ** 1.6)
        else:
            k = (x1 - x) / (x1 - px)
            ys.append(GY - (GY - py) * math.sin(k * math.pi / 2) ** 1.6)
    return np.stack([xs, ys], 1)


_HL, _HR = hill_poly(LH), hill_poly(RH)


def hill_top(h, x):
    P = _HL if h is LH else _HR
    return float(np.interp(x, P[:, 0], P[:, 1]))


def hills_items(gold=1.0, light='sunset', rise=None, L=2):
    """the two hills' washes: earth before, gold after. rise=(kL, kR): the gold climbing each from the foot (0..1)"""
    out = []
    for h, P, k in ((RH, _HR, 1.0 if rise is None else rise[1]), (LH, _HL, 1.0 if rise is None else rise[0])):
        poly_ = np.vstack([P, [(P[-1][0], GY + 2), (P[0][0], GY + 2)]])
        out.append(('f', poly_, 1.0, L))
        if gold <= 0 or k <= 0:
            out.append(('w', poly_, EARTHH, 0.55, L))
            continue
        if k < 1.0:
            out.append(('w', poly_, EARTHH, 0.55, L))
            ycut = GY - (GY - h[3] + 6) * ss(k)
            for j in range(4):
                G = clip_above(poly_, ycut + 14 * j)
                if G is not None:
                    out.append(('w', G, GOLDC, 0.85 / 4 * (1.6 if j == 3 else 0.8), L))
        else:
            dim = {'dusk': 0.7, 'sunset': 0.95}.get(light, 0.85)
            out.append(('w', poly_, GOLDC, dim, L))
            # a paler highlight along the ridge
            R = P[3:-3]
            hi = np.vstack([R, (R + np.array([0, 26]))[::-1]])
            out.append(('w', hi, GOLDHI if light != 'dusk' else (236, 200, 120), 0.85, L))
            if light == 'sunset':
                out.append(('w', np.vstack([P[: len(P) // 2], [(h[2], GY), (h[0], GY)]]), (250, 200, 120), 0.25, L))
    return out


def _grad(out, x0, x1, ytop, ybot, col, a, n=14, down=True):
    """a soft vertical gradient of wash: n overlapping strips, strongest at ybot (down) or at ytop"""
    for j in range(n):
        if down:
            out.append(('w', rect(x0, ytop + (ybot - ytop) * j / n, x1, ybot), col, a / n, 0))
        else:
            out.append(('w', rect(x0, ytop, x1, ybot - (ybot - ytop) * j / n), col, a / n, 0))


def sky_items(light, x0=-1400, x1=5200, yb=GY + 2):
    out = []
    if light == 'morning':
        _grad(out, x0, x1, GY - 700, yb, SKY_MORN, 0.9)
    elif light == 'noon':
        _grad(out, x0, x1, -1600, yb, SKY_NOON, 0.7)
    elif light == 'sunset':
        _grad(out, x0, x1, -1200, yb, (248, 226, 196), 0.35)
        _grad(out, x0, x1, GY - 640, yb, APRICOT, 0.75)
    elif light == 'dusk':
        _grad(out, x0, x1, GY - 460, yb, PEACH, 1.3)
        _grad(out, x0, x1, -1400, GY - 240, (150, 176, 214), 1.4, down=False)
    return out


def sun_disc(x, y, r=SUN_R, k=1.0, a=1.0, L=1, col=(240, 170, 90)):
    """the sun: one plain circle, no rays, no face"""
    if k <= 0:
        return []
    P = ellpoly(x, y, r, r, 60)
    m = max(2, int(len(P) * min(1, k)))
    return [('w', P, col, 0.75 * a * min(1, k * 1.4), L), ('s', np.vstack([P, P[:1]])[:m + 1], 2.4, a, L)]


def shadow(x, y, h, light, a=1.0, f=1):
    """a figure's soft shadow on the ground: long to the right at sunset, short to the left in the morning,
    a small pool at noon"""
    if light == 'sunset':
        L_, dy = 2.4 * h, 0.12 * h
        P = np.array([(x - 14, y), (x + 14, y), (x + 14 + L_, y + dy), (x - 8 + L_, y + dy + 6)])
        return [('w', P, SHADOWC, 0.22 * a, 3)]
    if light == 'morning':
        P = np.array([(x + 12, y), (x - 12, y), (x - 12 - 0.8 * h, y + 0.05 * h), (x + 4 - 0.8 * h, y + 0.05 * h + 5)])
        return [('w', P, SHADOWC, 0.16 * a, 3)]
    if light == 'noon':
        return [('w', ellpoly(x, y + 4, 0.28 * h, 0.04 * h + 3, 20), SHADOWC, 0.22 * a, 3)]
    return []


def far_trees(sk):
    """the line of low trees along the far left horizon (where the sun sets)"""
    rng = np.random.default_rng(12)
    for k, x in enumerate(np.arange(-400, 520, 70.0)):
        h = rng.uniform(40, 70)
        c = cloud_outline([(x - 20, GY - h * 0.6, h * 0.45), (x + 14, GY - h * 0.8, h * 0.5), (x + 40, GY - h * 0.5, h * 0.4)],
                          (x + 10, GY - h * 0.6))
        c = np.array([p for p in c if p[1] <= GY])
        if len(c) < 3:
            continue
        P = np.vstack([c, [(c[-1][0], GY), (c[0][0], GY)]])
        sk.occ(P, dur=0.01)
        sk.add(c, w=1.8, a=0.8, dur=0.04, adv=0.4)
        sk.wash(P, (110, 130, 90), 0.5, dur=0.3)


def shade_tree(sk, x, y, s=0.95, a=1.0):
    """the big shade tree: a thick trunk, a few boughs, a wide flat crown (no hanging roots)"""
    rng = np.random.default_rng(31)
    tr1 = smooth((x - 46 * s, y + 4), (x - 30 * s, y - 120 * s), (x - 40 * s, y - 250 * s), (x - 70 * s, y - 330 * s))
    tr2 = smooth((x + 46 * s, y + 4), (x + 30 * s, y - 120 * s), (x + 36 * s, y - 240 * s), (x + 80 * s, y - 330 * s))
    trunk = np.vstack([tr1, tr2[::-1]])
    sk.occ(trunk)
    sk.add(tr1, w=3.4, a=a)
    sk.add(tr2, w=3.4, a=a)
    for k in range(4):
        x0 = x - 24 * s + k * 16 * s
        sk.add(smooth((x0, y - 20 * s), (x0 + rng.uniform(-6, 6) * s, y - 120 * s), (x0 + rng.uniform(-8, 8) * s, y - 220 * s)),
               w=1.4, a=0.5 * a, dur=0.08, adv=0.4)
    sk.wash(trunk, TRUNKC, 0.5)
    for dx, L in ((-46, -70), (-30, -40), (46, 80), (30, 50)):
        sk.add(smooth((x + dx * s, y), (x + (dx + L * 0.5) * s, y + 6), (x + (dx + L) * s, y + 4)), w=2.4, a=a)
    for (bx, by, ex, ey) in ((-40, -250, -230, -350), (36, -240, 240, -345)):
        sk.add(smooth((x + bx * s, y + by * s), (x + (bx + ex) / 2 * s, y + (by + ey) / 2 * s - 20 * s), (x + ex * s, y + ey * s)),
               w=2.8, a=a)
    blobs = [(-60, -500, 150, 60), (120, -495, 140, 56), (-200, -430, 150, 66), (200, -430, 160, 66), (-300, -380, 120, 50),
             (310, -380, 120, 50), (0, -420, 200, 70), (-130, -370, 140, 46), (140, -370, 140, 46)]
    base = sk.layer
    for bi, (bx, by, rx, ry) in enumerate(blobs):
        sk.on(base + 1 + bi)
        cx, cy = x + bx * s, y + by * s
        n = 13
        P = []
        for k in range(n + 1):
            t = 2 * math.pi * k / n
            r = 1 + 0.1 * math.sin(3 * t + rng.uniform(0, 6)) + 0.05 * math.sin(7 * t)
            P.append((cx + rx * s * r * math.cos(t), cy + ry * s * r * math.sin(t)))
        P = smooth(*P)
        sk.occ(P)
        sk.add(P, w=2.2, a=a)
        sk.wash(P, (118, 150, 96), 0.55)
        for k in range(6):
            px, py = cx + rng.uniform(-0.6, 0.6) * rx * s, cy + rng.uniform(-0.5, 0.5) * ry * s
            sk.add(arc(px, py, 8 * s, 5 * s, 200, 340, 8), w=1.2, a=0.5 * a, dur=0.03, adv=0.3)
    sk.on(base)


def flat_rock(sk, x, y, a=1.0):
    R = smooth((x - 96, y + 4), (x - 88, y - 34), (x - 30, y - 48), (x + 60, y - 44), (x + 100, y - 24), (x + 104, y + 4))
    sk.occ(np.vstack([R, R[:1]]))
    sk.add(R, w=2.6, a=a, dur=0.25)
    sk.wash(np.vstack([R, R[:1]]), (170, 160, 140), 0.55, dur=0.4)
    sk.add(smooth((x - 60, y - 30), (x, y - 38), (x + 60, y - 32)), w=1.2, a=0.45, dur=0.1)


ROCK_TOP = RY - 44


def well(sk, x, y, s=0.6):
    P = rect(x - 40 * s, y - 50 * s, x + 40 * s, y)
    sk.occ(P)
    sk.add(np.vstack([P, P[:1]]), w=2.2, dur=0.1)
    sk.wash(P, (190, 170, 140), 0.55, dur=0.2)
    sk.add(ell(x, y - 50 * s, 40 * s, 8 * s), w=2.0, dur=0.1)
    for dx in (-34, 34):
        sk.add(seg((x + dx * s, y - 50 * s), (x + dx * s, y - 120 * s)), w=2.0, dur=0.05)
    sk.add(seg((x - 40 * s, y - 120 * s), (x + 40 * s, y - 120 * s)), w=2.2, dur=0.05)


def hut_small(sk, x, y, s=0.5):
    """a small hut with a sloped thatch roof, far off behind the road"""
    w, h = 300 * s, 150 * s
    wall = np.array([(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 4, y - h), (x - w / 2 + 4, y - h)])
    sk.occ(wall)
    sk.add(np.vstack([wall, wall[:1]]), w=2.2, dur=0.12)
    sk.wash(wall, (210, 170, 120), 0.5, dur=0.3)
    roof = np.array([(x - w / 2 - 26 * s, y - h + 6 * s), (x - w * 0.1, y - h - 90 * s), (x + w * 0.1, y - h - 90 * s),
                     (x + w / 2 + 26 * s, y - h + 6 * s)])
    sk.occ(roof)
    sk.add(np.vstack([roof, roof[:1]]), w=2.4, dur=0.15)
    for k in range(9):
        xx = x - w / 2 - 10 * s + k * (w + 20 * s) / 8
        sk.add(seg((xx, y - h - 6 * s - 60 * s * (1 - abs(xx - x) / (w / 2 + 26 * s))), (xx + 3, y - h + 4 * s)), w=1.0,
               a=0.5, dur=0.01, adv=0.3)
    sk.wash(roof, (200, 170, 100), 0.55, dur=0.3)
    D = rect(x + w * 0.1 - 18 * s, y - 70 * s, x + w * 0.1 + 18 * s, y)
    sk.add(D[[0, 1, 2, 3]], w=1.8, dur=0.05)
    sk.wash(D, (90, 70, 60), 0.5, dur=0.1)


def b_valley(timing=None, speed=40000, worksite=False):
    """the whole valley, fully drawn (timing None) or group by group: timing {group: start time}; groups not listed
    are drawn before the shot. Groups: ground, road, far, tree, rock, village, hills, work."""
    tm = timing or {}

    def at(sk, g):
        sk.at(tm.get(g, -50.0))
        return g in tm

    def build(sk, S):
        sk.speed = speed
        sk.on(1)
        at(sk, 'ground')
        sk.add(smooth((-1400, GY + 2), (1200, GY - 2), (5200, GY + 3)), w=2.4, dur=0.5 if 'ground' in tm else None)
        sk.wash(rect(-1400, GY, 5200, 2000), STRAW, 0.5, dur=0.6)
        rng = np.random.default_rng(9)
        for k in range(60):
            x = -1200 + k * 105 + rng.uniform(-30, 30)
            y = RY + 70 + rng.uniform(0, 220)
            for d in (-6, 0, 7):
                sk.add(np.array([(x + d, y), (x + d * 1.6 + 2, y - 12 - abs(d))]), w=1.3, a=0.5, dur=0.01, adv=0.3)
        sk.on(1)
        at(sk, 'road')
        sk.add(smooth((-1400, RY - 18), (2000, RY - 22), (5200, RY - 16)), w=1.5, a=0.7, dur=0.35 if 'road' in tm else None)
        sk.add(smooth((-1400, RY + 20), (2000, RY + 16), (5200, RY + 22)), w=1.5, a=0.7, dur=0.35 if 'road' in tm else None)
        sk.wash(rect(-1400, RY - 20, 5200, RY + 20), (230, 214, 176), 0.35, dur=0.4)
        sk.on(3)
        at(sk, 'far')
        far_trees(sk)
        sk.on(2)
        at(sk, 'hills')
        for P in (_HR, _HL):
            sk.add(P, w=2.6, dur=0.6 if 'hills' in tm else None)
        for h in (RH, LH):
            for j in range(3):
                x0 = h[0] + (h[1] - h[0]) * (0.25 + 0.2 * j)
                y0 = hill_top(h, x0) + 40 + 30 * j
                sk.add(smooth((x0 - 70, y0 + 20), (x0, y0), (x0 + 80, y0 + 16)), w=1.3, a=0.5, dur=0.06, adv=0.4)
        sk.on(5)
        at(sk, 'village')
        for x in HUTS:
            hut_small(sk, x, GY + 4, s=0.5)
        well(sk, WELL_X, GY + 6)
        sk.on(6)
        at(sk, 'tree')
        shade_tree(sk, TREE_X, RY - 6)
        sk.on(8)
        at(sk, 'rock')
        flat_rock(sk, ROCK_X, RY)
        if worksite:
            sk.on(7)
            at(sk, 'work')
            # the work site seen small at the foot of the left hill: the small tree, the stone, the bow leaning
            x = WORK - 150
            sk.add(smooth((x, GY + 6), (x + 2, GY - 70), (x - 4, GY - 110)), w=2.0)
            c = cloud_outline([(x - 30, GY - 130, 34), (x + 10, GY - 146, 38), (x + 40, GY - 124, 30)], (x, GY - 130))
            sk.occ(c)
            sk.add(c, w=1.8)
            sk.wash(c, (118, 150, 96), 0.55)
            S_ = rect(WORK - 40, GY - 22, WORK + 40, GY + 8)
            sk.occ(S_)
            sk.add(np.vstack([S_, S_[:1]]), w=1.8)
            sk.wash(S_, (170, 160, 140), 0.6)
            sk.add(smooth((x + 8, GY + 6), (x + 2, GY - 50), (x + 10, GY - 96)), w=1.8)
            # one small scoop out of the gold at the hill's foot
            sk.add(smooth((WORK + 60, GY + 2), (WORK + 80, GY - 18), (WORK + 110, GY - 10)), w=1.4, a=0.7)
    return build


def man(u, who, x, y=RY, f=1, arm='side', s=S_V, walk=False, period=1.1, t_rev=None, layer=40, seed=None, tilt=0.0,
        bow=0.0, speed=2600, light=None, **kw):
    st, lift, bob = gait(u, period, 0.55) if walk else (0.0, (0.0, 0.0), 0.0)
    sc = s * K.SCALE[who]
    F = hero(who, arm=arm, stride=st, lift=lift, **kw)
    out = []
    if light:
        out += shadow(x, y, 330 * sc, light)
    return out + dynfig(u, t_rev, F, x, y + bob * sc, layer=layer, seed=seed or (50 + len(who)), s=sc, f=f, tilt=tilt,
                        bow=bow, speed=speed)


def vman(u, kind, x, y=RY, f=1, arm='side', s=S_V, walk=False, period=1.0, t_rev=None, layer=40, light=None, tilt=0.0,
         **kw):
    st, lift, bob = gait(u, period, 0.55) if walk else (0.0, (0.0, 0.0), 0.0)
    sc = s * K.VSCALE[kind]
    F = villager(kind, arm=arm, stride=st, lift=lift, **kw)
    out = []
    if light:
        out += shadow(x, y, 300 * sc, light)
    return out + dynfig(u, t_rev, F, x, y + bob * sc, layer=layer, seed=80 + len(kind), s=sc, f=f, tilt=tilt)


def seated_arjuna(u, x=ROCK_X, y=ROCK_TOP, f=1, arm='knees', s=S_V, layer=44, bow_lap=False, wrap=False,
                  brow='soft', t_rev=None, tilt=0.0, bow=0.0):
    out = dynfig(u, t_rev, hero_seated('arjuna', arm=arm, wrap=wrap, brow=brow), x, y, layer=layer, seed=61, s=s, f=f,
                 waist=-90, pivot=(8, -90), neck=(10, -205), tilt=tilt, bow=bow)
    if bow_lap:
        # his long bow laid across his knees
        P = smooth((x - f * 90 * s, y - 50 * s), (x + f * 40 * s, y - 70 * s), (x + f * 170 * s, y - 54 * s))
        out += [('s', P, 2.6, 1.0, layer + 8), ('s', np.array([P[0], P[-1]]), 1.0, 0.7, layer + 8)]
    return out


def walk_x(u, t0, x0, x1, speed=170):
    """x along a straight walk from x0 to x1 at speed px/s from t0; and whether still walking"""
    d = abs(x1 - x0)
    k = min(1.0, max(0.0, (u - t0) * speed / max(1, d)))
    return x0 + (x1 - x0) * k, (t0 <= u and k < 1.0)


def valley_scene(name, start, dyn, light='sunset', gold=1.0, build=None, seed=7, speed=99999, sun=True, cam=None,
                 worksite=None):
    ws = worksite if worksite is not None else light in ('sunset', 'dusk') and name not in ('hook',)

    def d(u, S):
        out = sky_items(light)
        if u >= getattr(S, 'hills_t', -99):
            out += hills_items(gold(u) if callable(gold) else (1.0 if gold is True else gold), light,
                               rise=S.rise(u) if hasattr(S, 'rise') else None)
        if sun and light == 'sunset':
            out += sun_disc(*SUN_SET)
        if sun and light == 'morning':
            out += sun_disc(*SUN_MORN, col=(246, 200, 120))
        return out + dyn(u, S)
    sc = scene(name, start_v=start, build=build or b_valley(worksite=ws), dyn=d, seed=seed, speed=speed,
               cam=cam or cam_ground(0.6, 1700))
    sc.post = light_post({'morning': 'day', 'sunset': 'sunset', 'dusk': 'dusk'}.get(light, 'day'))
    return sc


def light_post(mode):
    cols = {'day': ((240, 236, 222), 0.04), 'noon': ((250, 246, 230), 0.02), 'sunset': ((240, 196, 150), 0.08),
            'dusk': ((176, 168, 196), 0.06), 'paper': ((255, 255, 255), 0.0)}
    col, s = cols[mode]

    def p(out, u, cam):
        return tint(out, s, col)
    return p


# ================================================================== S1 hook: the gold valley at sunset, drawn fast
def d_hook(u, S):
    out = []
    ts, tb = S.L(T('saidto')), S.L(T('bysunset'))
    # the two small figures ink in on "said to Arjuna", at the left third, facing the gold
    out += man(u, 'krishna', 1250, f=1, arm='open', t_rev=ts, speed=9000, light='sunset' if u > tb + 0.4 else None)
    out += man(u, 'arjuna', 1130, f=1, arm='bow', t_rev=ts + 0.25, speed=9000, tilt=-0.12,
               light='sunset' if u > tb + 0.4 else None)
    out += sun_disc(*SUN_SET, k=(u - tb) / 0.6)
    return out


S1 = valley_scene('hook', V('hook') - 0.9, d_hook, light='sunset', sun=False,
                  build=b_valley(timing=dict(ground=0.0, road=0.15, far=0.3, hills=0.2, village=0.55, tree=0.9, rock=1.0),
                                 speed=30000))
S1.hills_t = 0.45
S1.rise = lambda u: (min(1.0, max(0.0, (u - 0.6) / 1.2)), min(1.0, max(0.0, (u - 0.8) / 1.2)))
S1._cam = camk([(0.0, cam_ground(0.62, 1790)), (S1.L(T('bysunset_e')) + 2.4, cam_ground(0.66, 1640))])
_tt = S1.L(GAPS[0][0]) - 0.05
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=110, t0=_tt + 0.1, dur=0.7, knock=True),
            dict(txt="Karna's Gold", size=124, bold=True, x=960, y=222, t0=_tt + 0.35, dur=1.1, knock=True)]


# ================================================================== S2 morning under the tree; two travellers pass
def d_began(u, S):
    tk = S.L(T('kepthearing'))
    out = []
    out += man(u, 'krishna', KR_X, f=-1, arm='clasp', t_rev=1.7, speed=6000, light='morning')
    out += seated_arjuna(u, bow_lap=True, t_rev=2.0, tilt=snap(u, [(0, 0.0)]))
    # two travellers walk along the road from right to left, one telling it with an open hand
    if u > tk - 1.6:
        x, w = walk_x(u, tk - 1.6, 2100, 1180, speed=170)
        out += man(u, 'trav1', x, f=-1, arm='openout', walk=w, period=1.0, light='morning', layer=50)
        out += man(u, 'trav2', x + 130, f=-1, arm='side', walk=w, period=1.05, light='morning', layer=52)
    return out


S2 = valley_scene('began', V('began') - 0.3, d_began, light='morning', gold=0.0,
                  build=b_valley(timing=dict(ground=0.0, road=0.25, tree=0.45, rock=0.8, village=0.9), speed=20000))
_t2 = lambda k: S2.L(T(k))


def _cam2(u):
    tk = _t2('kepthearing')
    c0 = cam_ground(1.0, 1150)
    k = ss((u - tk + 1.2) / 4.5)
    return (1.0, 1450 - 470 * k, c0[2])


S2._cam = _cam2


# ================================================================== S3 paper insert: a rumour of a man (grey line)
def d_karnaman(u, S):
    k = 0.2
    sk = Sketch(5, speed=7000)
    sk.on(40)
    sk.at(k)
    place(sk, hero('karna', arm='lowopen', far_arm='lowopen'), 960, 860, s=1.5, f=1)
    its = line_only(at_time(sk.items, u), a=0.55)
    # earrings last: two small gold dots
    te = 0.2 + 1.3
    if u > te:
        q = min(1.0, (u - te) / 0.4)
        for dx in (0,):
            out = ('w', ellpoly(960 + 7 * 1.5, 860 - 280 * 1.5, 7, 7, 12), K.GOLD, 0.95 * q, 60)
            its.append(out)
    return its


S3 = scene('karnaman', start_v=V('karnaman') - 0.3, dyn=d_karnaman, seed=9, cam=camk([(0.0, (1.0, 960, 560)), (6.0, (1.08, 960, 580))]))
S3.post = light_post('paper')


# ================================================================== S4 the two-shot under the tree: "Why him?"
def d_igive(u, S):
    tg, tw = S.L(T('igive')), S.L(T('whyhim'))
    arm = snap(u, [(0, 'bow'), (tg + 0.1, 'chest'), (tw, 'openout')])
    far = 'bow' if arm != 'bow' else None
    out = man(u, 'krishna', KR_X, f=-1, arm='clasp', light='morning')
    out += man(u, 'arjuna', ROCK_X + 20, f=1, arm=arm, prop=arm == 'bow', light='morning')
    if arm != 'bow':
        # the bow stays in his far hand at his side
        hx, hy = ROCK_X + 20 + 40 * S_V, RY - 150 * S_V
        x = hx + 6
        C = smooth((x - 4, RY - 330 * S_V), (x + 26 * S_V, RY - 260 * S_V), (x + 34 * S_V, hy), (x + 26 * S_V, RY - 88 * S_V),
                   (x - 4, RY - 18 * S_V))
        out += [('s', C, 2.4, 1.0, 38), ('s', np.array([C[0], C[-1]]), 1.0, 0.75, 38)]
    return out


S4 = valley_scene('igive', V('igive') - 0.3, d_igive, light='morning', gold=0.0, cam=CAM_HOME)


# ================================================================== S5 he pointed, and the hills turned to gold
def d_notanswer(u, S):
    tn, tp, tt = S.L(T('notanswer')), S.L(T('pointed')), S.L(T('turned'))
    arm = snap(u, [(0, 'clasp'), (tp + 0.15, 'point')])
    out = man(u, 'krishna', KR_X, f=snap(u, [(0, -1), (tn + 0.6, 1)]), arm=arm, light='morning',
              tilt=-0.08 if arm == 'point' else 0.0)
    ax = ROCK_X + 20 + snap(u, [(0, 0), (tt + 0.3, 50)])
    out += man(u, 'arjuna', ax, f=1, arm=snap(u, [(0, 'bow'), (tt + 0.3, 'side')]),
               prop=u < tt + 0.3, light='morning', tilt=-0.1 if u > tt + 0.3 else 0.0)
    if u > tt + 0.3:
        out += K_bow_lowered(ax)
    return out


def K_bow_lowered(ax):
    """Arjuna's bow, its hand dropped: hanging low at his side, the lower tip near the ground"""
    x = ax + 34 * S_V
    C = smooth((x + 10, RY - 300 * S_V), (x + 30 * S_V, RY - 230 * S_V), (x + 34 * S_V, RY - 120 * S_V), (x + 20 * S_V, RY - 20 * S_V))
    return [('s', C, 2.4, 1.0, 38), ('s', np.array([C[0], C[-1]]), 1.0, 0.75, 38)]


S5 = valley_scene('notanswer', V('notanswer') - 0.3, d_notanswer, light='morning')
_t5 = lambda k: S5.L(T(k))
S5.rise = lambda u: (min(1.0, max(0.0, (u - _t5('turned') - 0.1) / 2.4)), min(1.0, max(0.0, (u - _t5('turned') - 0.6) / 2.4)))
S5._cam = camk([(0.0, cam_ground(0.95, 1000)), (_t5('notanswer') + 1.0, cam_ground(0.95, 1000)),
                (_t5('turned') - 0.2, cam_ground(0.62, 1900))])


# ================================================================== S6 "Give these to that village." the villagers come out
def d_givethese(u, S):
    tv, ta, tb = S.L(T('village')), S.L(T('allofit')), S.L(T('beforesun'))
    arm = snap(u, [(0, 'point'), (tv, 'pointdn'), (ta + 0.2, 'side')])
    out = man(u, 'krishna', KR_X, f=1, arm=arm, light='morning', tilt=snap(u, [(0, 0.0), (tb, -0.22)]))
    out += man(u, 'arjuna', ROCK_X + 70, f=1, arm='side', prop=False, light='morning',
               tilt=snap(u, [(0, -0.1), (tb + 0.2, -0.25)]))
    out += K_bow_lowered(ROCK_X + 70)
    # three villagers come out between the huts to stare at the hills, one shading her eyes
    for i, (kind, x, arm_) in enumerate((('man1', 1290, 'side'), ('man2', 1440, 'shade'), ('old', 1610, 'stick'))):
        t0 = 0.4 + 0.3 * i
        if u > t0:
            xx, w = walk_x(u, t0, x - 80, x, speed=90)
            out += vman(u, kind, xx, y=GY + 22, f=1, arm=arm_ if not w else 'side', walk=w, s=0.6, light='morning', layer=30)
    return out


S6 = valley_scene('givethese', V('givethese') - 0.3, d_givethese, light='morning')
_t6 = lambda k: S6.L(T(k))
S6._cam = camk([(0.0, cam_ground(0.55, 1800)), (_t6('beforesun') - 0.1, cam_ground(0.55, 1800)),
                (_t6('beforesun') + 1.0, cam_ground(0.6, 2300, frac=0.78)), (_t6('beforesun_e') + 0.8, cam_ground(0.6, 2300, frac=0.78))])


# ================================================================== location B: the foot of the mountain (noon)
GB = 770
STONE_X = 960
STONE_TOP = GB - 66
STREE_X = 300
ARJ_B = 1112              # Arjuna's place behind the stone (facing left)
RECV = 800                # the receiver's place in front of the stone (facing right)
S_B = 0.95
SLOPE = smooth((1240, GB + 4), (1500, GB - 120), (1760, GB - 420), (1980, -120), (2240, -700), (2400, -860),
               (2620, -760), (2900, -380), (3300, 200), (3700, GB))


def b_foot(timing=None, speed=40000):
    tm = timing or {}

    def at(sk, g):
        sk.at(tm.get(g, -50.0))
        return g in tm

    def build(sk, S):
        sk.speed = speed
        sk.on(1)
        at(sk, 'ground')
        sk.add(smooth((-900, GB), (900, GB - 3), (3800, GB + 2)), w=2.4, dur=0.4 if 'ground' in tm else None)
        sk.wash(rect(-900, GB, 3800, 2200), STRAW, 0.5, dur=0.5)
        sk.add(smooth((-900, GB + 40), (600, GB + 36), (1300, GB + 42)), w=1.3, a=0.6, dur=0.2 if 'ground' in tm else None)
        sk.add(smooth((-900, GB + 90), (600, GB + 86), (1300, GB + 92)), w=1.3, a=0.6, dur=0.2 if 'ground' in tm else None)
        rng = np.random.default_rng(5)
        for k in range(36):
            x = -800 + k * 120 + rng.uniform(-30, 30)
            y = GB + 130 + rng.uniform(0, 160)
            for d in (-6, 0, 7):
                sk.add(np.array([(x + d, y), (x + d * 1.6 + 2, y - 12 - abs(d))]), w=1.3, a=0.5, dur=0.01, adv=0.3)
        sk.on(2)
        at(sk, 'slope')
        sk.add(SLOPE, w=3.0, dur=0.5 if 'slope' in tm else None)
        G = np.vstack([SLOPE, [(3700, GB + 4)]])
        sk.occ(G, dur=0.01)
        sk.wash(G, GOLDC, 0.85, dur=0.5)
        sk.wash(np.vstack([SLOPE[2:-2], (SLOPE[2:-2] + np.array([28, 10]))[::-1]]), GOLDHI, 0.8, dur=0.5)
        for j in range(6):
            x0 = 1500 + 260 * j
            y0 = float(np.interp(x0, SLOPE[:, 0], SLOPE[:, 1])) + 60 + 50 * (j % 2)
            if y0 < GB - 20:
                sk.add(smooth((x0 - 50, y0 + 14), (x0, y0), (x0 + 60, y0 + 12)), w=1.3, a=0.5, dur=0.05, adv=0.3)
        # one small scooped notch at the very foot (where he digs)
        sk.add(smooth((1290, GB + 2), (1320, GB - 30), (1380, GB - 44), (1420, GB - 20)), w=1.6, a=0.8, dur=0.1)
        sk.wash(np.array([(1290, GB), (1320, GB - 30), (1380, GB - 44), (1420, GB - 20), (1430, GB)]), (196, 150, 70), 0.6,
                dur=0.2)
        sk.on(4)
        at(sk, 'tree')
        x = STREE_X
        tr = np.array([(x - 16, GB), (x - 10, GB - 300), (x + 12, GB - 300), (x + 18, GB)])
        sk.occ(tr)
        sk.add(seg((x - 16, GB), (x - 10, GB - 300)), w=2.6, dur=0.2)
        sk.add(seg((x + 18, GB), (x + 12, GB - 300)), w=2.6, dur=0.2)
        sk.wash(tr, TRUNKC, 0.5, dur=0.3)
        # the branch stub the quiver hangs from
        sk.add(smooth((x + 14, GB - 230), (x + 44, GB - 250), (x + 62, GB - 262)), w=2.4, dur=0.1)
        c = cloud_outline([(x - 100, GB - 330, 90), (x + 10, GB - 380, 110), (x + 110, GB - 330, 86)], (x, GB - 340))
        sk.occ(c)
        sk.add(c, w=2.2, dur=0.4)
        sk.wash(c, (118, 150, 96), 0.6, dur=0.5)
        sk.on(6)
        at(sk, 'stone')
        St = np.array([(STONE_X - 110, GB + 4), (STONE_X - 104, STONE_TOP + 8), (STONE_X - 80, STONE_TOP),
                       (STONE_X + 84, STONE_TOP + 2), (STONE_X + 108, STONE_TOP + 12), (STONE_X + 112, GB + 4)])
        sk.occ(St)
        sk.add(np.vstack([St, St[:1]]), w=2.6, dur=0.25)
        sk.wash(St, (170, 160, 140), 0.6, dur=0.3)
        sk.add(smooth((STONE_X - 80, STONE_TOP + 16), (STONE_X, STONE_TOP + 20), (STONE_X + 80, STONE_TOP + 18)), w=1.2,
               a=0.45, dur=0.05)
    return build


def sun_b(u, pos, L=1):
    x, y = pos
    return sun_disc(x, y, r=52, col=(248, 214, 130), L=L)


def bman(u, who, x, f=1, arm='side', y=GB + 60, walk=False, period=1.0, layer=40, s=S_B, **kw):
    return man(u, who, x, y=y, f=f, arm=arm, s=s, walk=walk, period=period, layer=layer, light='noon', **kw)


def bvill(u, kind, x, f=1, arm='side', y=GB + 64, walk=False, period=1.0, layer=40, s=S_B, **kw):
    return vman(u, kind, x, y=y, f=f, arm=arm, s=s, walk=walk, period=period, layer=layer, light='noon', **kw)


BY = GB + 60       # where people stand in B (on the path in front of the stone)


def bow_and_quiver(u, k=1.0):
    if k <= 0:
        return []
    return (K.bow_leaning(STREE_X + 30, GB + 2, s=S_B, L=12) + K.quiver_items(STREE_X + 60, GB - 262, s=0.9, L=12))


def lazy_sleeping(u, x=130, y=GB + 24, layer=20):
    """the lazy man lying asleep under the small tree, arms behind his head"""
    F = villager('lazy', arm='sleep', eyes='closed')
    sc = S_B * K.VSCALE['lazy']
    it = dynfig(u, None, F, x, y - 30 * sc, layer=layer, seed=90, s=sc, f=-1)
    return rot_items(it, np.array([x, y - 30 * sc]), -math.pi / 2 + 0.05)


def balance_on_stone(L=50):
    return balance_lying(STONE_X - 10, STONE_TOP + 2, s=1.0, L=L, gold=0)


def spade_upright(x=STONE_X + 150, L=50):
    return spade_items((x, GB - 150), (x + 4, GB + 6), s=1.0, L=L)


def noon_scene(name, start, dyn, sun_pos, build=None, cam=(1.0, 960, 540), seed=11, speed=99999):
    def d(u, S):
        sp = sun_pos(u) if callable(sun_pos) else sun_pos
        return sky_items('noon', yb=GB + 2) + (sun_b(u, sp) if sp else []) + dyn(u, S)
    sc = scene(name, start_v=start, build=build or b_foot(), dyn=d, seed=seed, speed=speed, cam=cam)
    sc.post = light_post('noon')
    return sc


# ================================================================== S7 the foot of the mountain: he calls the villagers
LINE_X = [RECV, RECV - 125, RECV - 240, RECV - 330, RECV - 450, RECV - 570]


def d_called(u, S):
    tc, tf = S.L(T('called')), S.L(T('fair'))
    out = []
    # Arjuna walks in from the left to the small tree, leans his bow and hangs his quiver, then goes to the stone
    t_lean = 1.0
    if u < t_lean:
        x, w = walk_x(u, 0.0, -150, STREE_X - 60, speed=420)
        out += bman(u, 'arjuna', x, f=1, arm='bow', walk=w, period=0.8)
    elif u < t_lean + 0.5:
        out += bman(u, 'arjuna', STREE_X - 60, f=1, arm=snap(u, [(t_lean, 'lean'), (t_lean + 0.25, 'hang')]), prop=False)
    else:
        t_call = max(tc + 0.4, t_lean + 0.5)
        if u < t_call + 0.9:
            out += bman(u, 'arjuna', STREE_X - 60, f=-1, arm='call', prop=False)
        else:
            x, w = walk_x(u, t_call + 0.9, STREE_X - 60, ARJ_B, speed=640)
            arm = 'side' if w else snap(u, [(0, 'side'), (tf, 'balance')])
            out += bman(u, 'arjuna', x, f=1 if w else -1, arm=arm, walk=w, period=0.8, prop=False)
            if arm == 'balance':
                hx, hy = hand_world(ARJ_B, BY, S_B, -1, 'balance')
                out += balance_items(hx, hy, s=0.9, L=70)
    out += bow_and_quiver(u, 1.0 if u > t_lean + 0.25 else 0.0)
    if u > 0.9:
        if not (u > tf):
            out += balance_on_stone()
        out += spade_upright()
        out += lazy_sleeping(u)
    # four villagers walk in from the left and form a line: the widow, the family of three
    who = [('widow', 0), ('father', 1), ('mother', 2), ('boy', 3)]
    for kind, i in who:
        t0 = max(tc + 0.4, 1.4) + 0.9 + 0.22 * i
        if u > t0:
            x, w = walk_x(u, t0, -200 - 90 * i, LINE_X[i] + (14 if kind == 'boy' else 0), speed=470)
            arm = 'bowl' if kind == 'boy' else ('cloth' if kind == 'widow' and not w else 'side')
            out += bvill(u, kind, x, f=1, arm=arm, walk=w, period=0.85, far_arm='cloth' if arm == 'cloth' else None,
                         layer=46 - i)
            if kind == 'boy':
                hx, hy = hand_world(x, BY + 4, S_B * K.VSCALE['boy'] * 0.62, 1, 'bowl')
                out += K.bowl_items(hx - 2, hy + 2, s=0.8, L=60)
            if kind == 'widow' and arm == 'cloth':
                hx, hy = hand_world(x, BY + 4, S_B * K.VSCALE['widow'], 1, 'cloth')
                out += K.cloth_items(hx - 6, hy, s=0.9, L=60)
    return out


S7 = noon_scene('called', V('called') - 0.3, d_called, sun_pos=lambda u: (1660, 150) if u > 0.5 else None,
                build=b_foot(timing=dict(ground=0.0, slope=0.1, tree=0.3, stone=0.55), speed=30000))
_t7 = lambda k: S7.L(T(k))
S7._cam = camk([(0.0, (1.0, 1240, 560)), (1.2, (1.0, 1240, 560)), (2.6, (1.0, 760, 560))])


# ================================================================== S8 paper insert: dug out, and weighed
def d_dug(u, S):
    td, tw = S.L(T('dug')), S.L(T('weighed1'))
    out = []
    # the gold bank at the left, a spade blade pushing in and lifting out a few lumps
    bank = smooth((260, 700), (360, 560), (520, 470), (700, 520), (760, 700))
    Bp = np.vstack([bank, [(760, 720), (260, 720)]])
    k = min(1.0, max(0.0, u / 0.5))
    out += [('f', Bp, 1.0, 10), ('w', Bp, GOLDC, 0.85 * k, 10), ('s', cut(bank, k), 2.6, 1.0, 11)]
    for j in range(5):
        out += gold_lump(330 + 80 * j, 650 - 30 * (j % 2), r=16, L=12, a=k, seed=j)
    if u > td:
        q = ss((u - td) / 0.7)
        lift = ss((u - td - 0.8) / 0.6)
        tip = (540 + 40 * q - 10 * lift, 600 + 40 * q - 140 * lift)
        out += spade_items((tip[0] + 200, tip[1] - 330), tip, s=1.5, L=30)
        if lift > 0:
            for j in range(3):
                out += gold_lump(tip[0] - 30 + 22 * j, tip[1] - 30 - 6 * (j % 2), r=12, L=36, seed=20 + j)
    if u > tw - 0.2:
        q = min(1.0, (u - tw + 0.2) / 0.5)
        t1 = tw + 0.4
        drop = ss((u - t1) / 0.4)
        wt = ss((u - t1 - 0.5) / 0.3)
        tilt = 0.18 * drop * (1 - wt) - 0.0 * wt
        tilt = tilt * math.cos(max(0.0, u - t1 - 0.8) * 7) * math.exp(-max(0.0, u - t1 - 0.8) * 2.2) if u > t1 + 0.8 else tilt
        left = ['g', 'g', 'g'][: int(round(3 * drop))]
        right = ['w'] if wt > 0.5 else []
        bal = balance_items(1300, 330, s=2.4, tilt=tilt, left=left, right=right, L=50, held=True)
        bal.append(('s', np.array([(1300, 200), (1300, 340)]), 1.6, 1.0, 50))
        if q < 1:
            bal = [it if it[0] != 's' else ('s', cut(it[1], q), it[2], it[3], it[4]) for it in bal if it[0] != 'w']
        out += bal
    return out


S8 = scene('dug', start_v=V('dug') - 0.3, dyn=d_dug, seed=13, cam=(1.0, 960, 540))
S8.post = light_post('paper')


# ================================================================== S9 a widow, a large family, a lazy man
def d_widow(u, S):
    tw, tf, tl = S.L(T('widow')), S.L(T('family')), S.L(T('lazy'))
    out = []
    beat = 0 if u < tf - 0.15 else (1 if u < tl - 0.15 else 2)
    tb = (tw, tf, tl)[beat]
    k = u - tb
    # Arjuna behind the stone, balance in hand; tips the pan into the receiver's hands
    tip = 0.3 if 0.9 < k < 1.6 else 0.0
    arm = 'balance'
    out += bman(u, 'arjuna', ARJ_B, f=-1, arm=arm, prop=False, brow='stern' if beat == 2 and k > 0.4 else 'soft')
    hx, hy = hand_world(ARJ_B, BY, S_B, -1, 'balance')
    n_in = (3, 5, 2)[beat] if k < 1.0 else 0
    left = ['g'] * min(3, n_in)
    right = ['w'] * (1 + (1 if beat == 1 and k > 0.4 else 0) - (1 if beat == 2 and k > 0.6 else 0))
    out += balance_items(hx, hy, s=0.9, tilt=-tip if k < 1.6 else 0.0, left=left, right=[r for r in right if r], L=70)
    # the receiver(s) in front
    if beat == 0:
        if k < 2.0:
            out += bvill(u, 'widow', RECV, f=1, arm='cloth', far_arm='cloth', tilt=0.15 if 1.5 < k < 2.0 else 0)
            hx2, hy2 = hand_world(RECV, BY + 4, S_B * K.VSCALE['widow'], 1, 'cloth')
            out += K.cloth_items(hx2 - 6, hy2, s=0.9, L=60)
            if k > 1.2:
                for j in range(3):
                    out += gold_lump(hx2 - 16 + 12 * j, hy2 + 4, r=6, L=62, seed=j)
        else:
            xw, ww = walk_x(u, tb + 2.0, RECV, -400, speed=260)
            out += bvill(u, 'widow', xw, y=BY + 46, f=-1, arm='side', walk=ww, period=0.9, layer=60)
        out += bvill(u, 'father', LINE_X[1], f=1, layer=36) + bvill(u, 'mother', LINE_X[2], f=1, layer=35)
        out += bvill(u, 'boy', LINE_X[3] + 14, f=1, arm='bowl', layer=34)
        out += lazy_sleeping(u)
    elif beat == 1:
        out += lazy_sleeping(u)
        out += bvill(u, 'father', RECV - 40, f=1, layer=40) + bvill(u, 'mother', RECV - 150, f=1, layer=39)
        out += bvill(u, 'boy', RECV + 60, f=1, arm='bowl', layer=44)
        hx2, hy2 = hand_world(RECV + 60, BY + 4, S_B * K.VSCALE['boy'] * 0.62, 1, 'bowl')
        out += K.bowl_items(hx2 - 2, hy2 + 2, s=0.8, L=60, lumps=5 if k > 1.2 else 0)
    else:
        out += bvill(u, 'lazy', RECV, f=1, arm='scratch' if k < 1.0 else ('side' if k < 1.9 else 'side'),
                     eyes='closed' if k < 0.5 else 'open', tilt=0.12 if 1.6 < k < 2.0 else 0.0)
        if k > 1.2:
            hx2, hy2 = hand_world(RECV, BY + 4, S_B, 1, 'cloth')
            for j in range(2):
                out += gold_lump(hx2 - 30 + 12 * j, hy2 + 6, r=6, L=62, seed=4 + j)
    out += spade_upright()
    out += bow_and_quiver(u)
    return out


S9 = noon_scene('widow', V('widow') - 0.3, d_widow,
                sun_pos=lambda u: (1500 - 120 * (0 if u < S9.L(T('family')) - 0.15 else (1 if u < S9.L(T('lazy')) - 0.15 else 2)),
                                   215 - 14 * (0 if u < S9.L(T('family')) - 0.15 else (1 if u < S9.L(T('lazy')) - 0.15 else 2))),
                cam=(1.25, 930, 560))


# ================================================================== S10 the line grew long: dug, weighed, judged
def d_line(u, S):
    td, tw, tj = S.L(T('dug2')), S.L(T('weighed2')), S.L(T('judged'))
    out = []
    pose = snap(u, [(0, 'judge'), (td, 'dig'), (tw, 'weigh'), (tj, 'judge')])
    if pose == 'dig':
        x = 1350
        out += bman(u, 'arjuna', x, f=1, arm='spade', far_arm='spadeup', prop=False, bow=0.25, brow='stern')
        out += spade_items(hand_world(x, BY, S_B, 1, 'spade'), (x + 160, GB + 10), s=1.0, L=60)
        out += balance_on_stone()
    elif pose == 'weigh':
        out += bman(u, 'arjuna', ARJ_B, f=-1, arm='balance', prop=False, brow='stern')
        hx, hy = hand_world(ARJ_B, BY, S_B, -1, 'balance')
        out += balance_items(hx, hy, s=0.9, tilt=0.05 * math.sin(u * 6), left=['g', 'g'], right=['w'], L=70)
        out += spade_upright()
    else:
        out += bman(u, 'arjuna', ARJ_B, f=-1, arm='judge', prop=False, brow='stern', tilt=0.12 if u > tj else 0.0)
        hx, hy = hand_world(ARJ_B, BY, S_B, -1, 'judge')
        P = np.vstack([arc(hx, hy + 4, 26, 9, 0, 180, 16), [(hx - 26, hy + 4)]])
        out += gold_lump(hx - 8, hy, r=6, L=70, seed=1) + gold_lump(hx + 6, hy - 2, r=6, L=70, seed=2)
        out += [('f', P, 1.0, 72), ('w', P, (170, 150, 110), 0.6, 72), ('s', np.vstack([P, P[:1]]), 2.0, 1.0, 72)]
        if u < td:
            out += spade_upright()
        else:
            out += spade_upright()
        if pose == 'judge' and u < td:
            pass
        out += balance_on_stone()
    # the line: six villagers from the stone to the left edge and off it
    kinds = ['old', 'man2', 'man1', 'widow', 'father', 'mother']
    for i, kind in enumerate(kinds):
        out += bvill(u, kind, RECV - 130 * i, f=1, layer=46 - i, arm='stick' if kind == 'old' else 'side')
    for j in range(3):
        out += bvill(u, ['man1', 'man2', 'father'][j], RECV - 130 * (6 + j), f=1, layer=36 - j)
    out += bow_and_quiver(u)
    return out


S10 = noon_scene('line', V('line') - 0.3, d_line, sun_pos=(960, -60),
                 cam=camk([(0.0, (1.15, 940, 560)), (2.0, (0.86, 900, 500))]))


# ================================================================== S11 noon passed; his hands; the mountain no smaller
def d_noon(u, S):
    tn, tb, th = S.L(T('noon')), S.L(T('blistered')), S.L(T('however'))
    out = []
    k = ss((u - tn) / 2.0)
    x = 1350
    lt = 'noon'
    if u < tb + 0.2 or u > tb + 2.2:
        out += bman(u, 'arjuna', x, f=1, arm='spade', far_arm='spadeup', prop=False, bow=0.25, brow='stern',
                    wrap=u > tb)
        out += spade_items(hand_world(x, BY, S_B, 1, 'spade'), (x + 160, GB + 10), s=1.0, L=60)
    else:
        out += bman(u, 'arjuna', x, f=1, arm='palms', far_arm='palms', prop=False, brow='stern', wrap=True, tilt=0.25)
        out += spade_items((x + 225, GB - 140), (x + 235, GB + 10), s=1.0, L=30)   # planted clear of his open hands
    # shadows swing from under the figures to stretch to the right as the sun comes down the left side
    out = [it for it in out if not (it[0] == 'w' and it[2] == SHADOWC)]
    L_ = 30 + 300 * k
    out.append(('w', np.array([(x - 20, BY), (x + 20, BY), (x + 20 + L_, BY + 18), (x - 10 + L_, BY + 24)]), SHADOWC, 0.22, 3))
    out += balance_on_stone()
    for i, kind in enumerate(['old', 'man2', 'man1']):
        out += bvill(u, kind, RECV - 150 * i, f=1, layer=46 - i, arm='stick' if kind == 'old' else 'side')
    out += bow_and_quiver(u)
    return out


S11 = noon_scene('noon', V('noon') - 0.3, d_noon,
                 sun_pos=lambda u: (960 - 760 * ss((u - S11.L(T('noon'))) / 2.0), -40 + 320 * ss((u - S11.L(T('noon'))) / 2.0)))
_t11 = lambda k: S11.L(T(k))
S11._cam = camk([(0.0, (0.86, 900, 500)), (_t11('blistered') - 0.02, (0.86, 900, 500)),
                 (_t11('blistered'), (2.2, 1380, 600)), (_t11('blistered') + 2.18, (2.2, 1380, 600)),
                 (_t11('blistered') + 2.2, (1.0, 1300, 520)), (_t11('however') + 0.3, (1.0, 1300, 520)),
                 (_t11('however_e') + 1.2, (0.8, 2350, -480))])
S11.post = light_post('noon')


# ================================================================== S12 sunset: "I cannot finish."
def d_touched(u, S):
    tp, tc = S.L(T('putdown')), S.L(T('cannot'))
    out = man(u, 'krishna', KR_X, f=1, arm='clasp', light='sunset')
    ax = WORK + 50
    if u < tp + 0.5:
        out += man(u, 'arjuna', ax, y=GY + 30, f=1, arm='spade', far_arm='spadeup', prop=False, bow=0.2 * (1 - ss((u - tp) / 0.5)),
                   brow='stern', wrap=True, light='sunset', s=0.6)
        out += spade_items(hand_world(ax, GY + 30, 0.6, 1, 'spade'), (ax + 100, GY + 36), s=0.6, L=50)
    else:
        out += man(u, 'arjuna', ax, y=GY + 30, f=-1 if u > tc else 1, arm='open', far_arm='open', prop=False,
                   brow='stern', wrap=True, light='sunset', s=0.6)
        out += spade_items((ax + 70, GY + 30), (ax + 160, GY + 33), s=0.6, L=34)
    for i, kind in enumerate(['old', 'man2', 'man1']):
        out += vman(u, kind, WORK - 90 - 80 * i, y=GY + 34, f=1, s=0.55, light='sunset', layer=36 - i,
                    arm='stick' if kind == 'old' else 'side')
    return out


S12 = valley_scene('touched', V('touched') - 0.3, d_touched, light='sunset')
_t12 = lambda k: S12.L(T(k))
S12._cam = camk([(0.0, cam_ground(0.58, 1500)), (_t12('cannot_e') + 2.2, cam_ground(0.61, 1560))])
S12.texts = [card('I cannot finish.', _t12('cannot') - 0.05, size=96, x=820, y=180, dur=0.5)]


# ================================================================== S13 "Then rest." He sent for Karna.
def d_rest(u, S):
    tr, ts = S.L(T('rest')), S.L(T('sentfor'))
    out = man(u, 'krishna', KR_X, f=snap(u, [(0, -1), (ts + 0.1, 1), (ts + 1.6, -1)]),
              arm=snap(u, [(0, 'clasp'), (tr + 0.1, 'open'), (tr + 1.6, 'clasp')]), light='sunset',
              tilt=snap(u, [(0, 0.0), (ts + 0.4, 0.18), (ts + 0.75, 0.0)]))
    if u < tr + 0.5:
        out += man(u, 'arjuna', ROCK_X + 20, f=1, arm='side', prop=False, wrap=True, brow='stern', light='sunset')
    else:
        out += seated_arjuna(u, arm='knees', wrap=True, brow='stern', bow=0.1)
    # the village boy by the trunk; one small nod and he runs off along the road to the right
    if u < ts + 0.8:
        out += vman(u, 'boy', KR_X + 130, f=-1, light='sunset', layer=36)
    else:
        x, w = walk_x(u, ts + 0.8, KR_X + 130, 2400, speed=420)
        out += vman(u, 'boy', x, f=1, walk=True, period=0.5, light='sunset', layer=50)
    return out


S13 = valley_scene('rest', V('rest') - 0.3, d_rest, light='sunset')
_t13 = lambda k: S13.L(T(k))
S13._cam = camk([(0.0, CAM_HOME), (_t13('sentfor') + 0.8, CAM_HOME), (_t13('sentfor_e') + 1.5, (1.45, 920, 619))])


# ================================================================== S14 Karna came, and bowed
KA_X = 1190               # where Karna stops, two steps from Krishna


def d_came(u, S):
    tc, tb, t2, tg = S.L(T('came')), S.L(T('bowed1')), S.L(T('these2')), S.L(T('gone'))
    out = seated_arjuna(u, arm='knees', wrap=True, brow='stern', bow=0.1, tilt=-0.05)
    out += man(u, 'krishna', KR_X, f=1, arm=snap(u, [(0, 'clasp'), (t2, 'offer'), (tg - 0.1, 'clasp')]), light='sunset',
               tilt=snap(u, [(0, 0.0), (tg, -0.2)]))
    x, w = walk_x(u, 0.0, 2000, KA_X, speed=max(160.0, (2000 - KA_X) / max(0.5, tb - 0.2)))
    arm = 'namaste' if (not w and tb <= u < tb + 1.4) else 'side'
    out += man(u, 'karna', x, f=-1, arm=arm, far_arm='namaste' if arm == 'namaste' else None, walk=w, period=1.15,
               light='sunset', bow=0.18 if arm == 'namaste' else 0.0, tilt=snap(u, [(0, 0.0), (tg, -0.25)]))
    return out


S14 = valley_scene('came', V('came') - 0.3, d_came, light='sunset')
_t14 = lambda k: S14.L(T(k))
S14._cam = camk([(0.0, cam_ground(0.92, 1500)), (_t14('bowed1'), cam_ground(0.92, 1220))])


# ================================================================== S15 one breath; two farmers walking home; he called
F1_X, F2_X = 1480, 1610


def d_looked(u, S):
    tl, tf, tc = S.L(T('looked')), S.L(T('farmers')), S.L(T('calledto'))
    out = seated_arjuna(u, arm='knees', wrap=True, brow='stern', bow=0.1, tilt=-0.05)
    out += man(u, 'krishna', KR_X, f=1, arm='clasp', light='sunset')
    look = tl + 0.2 <= u < tf
    face = -1 if u < tl + 0.2 else 1
    arm = 'greet' if u > tc + 0.2 else 'side'
    out += man(u, 'karna', KA_X, f=face if u < tf else 1, arm=arm, light='sunset', tilt=-0.35 if look else 0.0)
    if u > tf - 0.4:
        x1, w1 = walk_x(u, tf - 0.4, 2250, F1_X, speed=210)
        stop = u > tc + 0.5
        x1 = x1 if not stop else max(x1, F1_X)
        w = w1 and not stop
        out += man(u, 'farmer1', x1 if w else max(x1, F1_X), f=-1, arm='hoe', hoe='shoulder', walk=w, period=1.2,
                   light='sunset', layer=46)
        out += man(u, 'farmer2', x1 + 130, f=-1, arm='basket', basket=True, walk=w, period=1.25, light='sunset', layer=48)
    return out


S15 = valley_scene('looked', V('looked') - 0.3, d_looked, light='sunset')
_t15 = lambda k: S15.L(T(k))
S15._cam = camk([(0.0, cam_ground(0.92, 1220)), (_t15('farmers'), cam_ground(0.92, 1220)),
                 (_t15('calledto') + 0.4, cam_ground(0.92, 1420))])


# ================================================================== S16 "They are yours."
def d_those(u, S):
    tt, ty, ts = S.L(T('those')), S.L(T('yours')), S.L(T('share'))
    arm = snap(u, [(0, 'side'), (tt + 0.1, 'up'), (ty, 'giftlow'), (ts + 0.6, 'side')])
    out = man(u, 'karna', KA_X, f=1, arm=arm, far_arm='giftlow' if arm == 'giftlow' else None, light='sunset',
              tilt=-0.2 if arm == 'up' else 0.0)
    up = tt + 0.3 < u
    out += man(u, 'farmer1', F1_X, f=-1, arm='hoe', hoe='shoulder', light='sunset', layer=46, tilt=-0.3 if up else 0.0)
    out += man(u, 'farmer2', F1_X + 130, f=-1, arm='basket', basket=True, light='sunset', layer=48,
               tilt=-0.3 if up else 0.0)
    return out


S16 = valley_scene('those', V('those') - 0.3, d_those, light='sunset', cam=cam_ground(1.22, 1400, frac=0.72))
_t16 = lambda k: S16.L(T(k))
S16.texts = [card('They are yours.', _t16('yours') - 0.05, size=100, x=1060, y=170, dur=0.5)]


# ================================================================== S17 the farmers stood quite still
def d_still(u, S):
    k = ss((u - 0.6) / 0.8)
    out = man(u, 'farmer1', F1_X, f=-1, arm='hoedown' if k > 0.5 else 'hoe', hoe='down' if k > 0.5 else 'shoulder',
              light='sunset', layer=46, tilt=-0.3)
    out += man(u, 'farmer2', F1_X + 130, f=-1, arm='basket', basket=True, light='sunset', layer=48, tilt=-0.3)
    out += man(u, 'karna', KA_X, f=1, arm='side', light='sunset')
    return out


S17 = valley_scene('still', V('still') - 0.3, d_still, light='sunset',
                   cam=camk([(0.0, cam_ground(1.75, 1560, frac=0.72)), (4.0, cam_ground(1.85, 1570, frac=0.72))]))


# ================================================================== S18 Karna bowed again, and walked away
def d_bowed2(u, S):
    tb, tw, tl = S.L(T('bowed2')), S.L(T('walked')), S.L(T('lookback'))
    out = seated_arjuna(u, arm='knees', wrap=True, brow='stern', bow=0.1, tilt=-0.05)
    out += man(u, 'krishna', KR_X, f=1, arm='clasp', light='sunset')
    if u < tw + 0.2:
        arm = 'namaste' if u > tb + 0.2 else 'side'
        out += man(u, 'karna', KA_X, f=-1, arm=arm, far_arm='namaste' if arm == 'namaste' else None, light='sunset',
                   bow=0.18 if arm == 'namaste' else 0.0)
        xk = KA_X
    else:
        xk, w = walk_x(u, tw + 0.2, KA_X, 3400, speed=230)
        out += man(u, 'karna', xk, y=RY + 16, f=1, arm='lowopen', far_arm='lowopen', walk=True, period=1.15, light='sunset', layer=52)
    look = -1 if xk > F1_X + 60 else 1
    out += man(u, 'farmer1', F1_X, f=-1 if xk < F1_X else 1, arm='hoedown', hoe='down', light='sunset', layer=46)
    out += man(u, 'farmer2', F1_X + 130, f=-1 if xk < F1_X + 130 else 1, arm='basket', basket=True, light='sunset', layer=48)
    return out


S18 = valley_scene('bowed2', V('bowed2') - 0.3, d_bowed2, light='sunset')
_t18 = lambda k: S18.L(T(k))


def _cam18(u):
    xk, _ = walk_x(u, _t18('walked') + 0.2, KA_X, 3400, speed=230)
    cx = 1300 if u < _t18('walked') + 0.2 else min(2000.0, max(1300.0, xk - 300))
    return cam_ground(0.7, cx)


S18._cam = _cam18


# ================================================================== S19 Arjuna stared after him
def d_stared(u, S):
    out = man(u, 'arjuna', ROCK_X + 20, f=1, arm='lowopen', far_arm='lowopen', prop=False, wrap=True, brow='stern', light='sunset',
              tilt=-0.05)
    out += man(u, 'krishna', KR_X, f=-1, arm='clasp', light='sunset')
    out += balance_lying(ROCK_X + 130, RY + 6, s=0.7, L=40, gold=2)
    return out


S19 = valley_scene('stared', V('stared') - 0.3, d_stared, light='sunset', cam=(1.2, 690, 560))


# ================================================================== S20 dusk: "You gave well."
def d_gavewell(u, S):
    tg, td, th = S.L(T('gavewell')), S.L(T('deserved')), S.L(T('holding'))
    out = man(u, 'krishna', KR_X, f=-1, arm=snap(u, [(0, 'clasp'), (td, 'open'), (th - 0.2, 'clasp')]),
              tilt=0.22 if tg + 0.1 < u < tg + 0.9 else 0.0)
    lift = u > th + 0.2
    ax = ROCK_X + 20
    if not lift:
        out += man(u, 'arjuna', ax, f=1, arm='side', prop=False, wrap=True, brow='stern', tilt=0.25 if u > td + 0.3 else 0.0)
        out += balance_lying(ROCK_X + 130, RY + 6, s=0.7, L=40, gold=2)
    else:
        out += man(u, 'arjuna', ax, f=1, arm='balance', prop=False, wrap=True, brow='stern', tilt=0.2)
        hx, hy = hand_world(ax, RY, S_V, 1, 'balance')
        out += balance_items(hx, hy, s=0.66, tilt=0.12, left=['g', 'g'], right=[], L=70)
    return out


S20 = valley_scene('gavewell', V('gavewell') - 0.3, d_gavewell, light='dusk', sun=False)
_t20 = lambda k: S20.L(T(k))
S20._cam = camk([(0.0, CAM_HOME), (_t20('holding'), CAM_HOME), (_t20('holding_e') + 1.2, (1.75, 680, 640))])


# ================================================================== S21 "And Karna?" ... nothing to decide
def d_andkarna(u, S):
    out = man(u, 'arjuna', ROCK_X + 20, f=1, arm='balance', prop=False, wrap=True, brow='stern', light=None)
    hx, hy = hand_world(ROCK_X + 20, RY, S_V, 1, 'balance')
    out += balance_items(hx, hy, s=0.66, tilt=0.12, left=['g', 'g'], right=[], L=70)
    out += man(u, 'krishna', KR_X, f=-1, arm='clasp')
    # the farmers at the foot of the hills with three villagers come out; the indigo one pointing up at the gold
    out += man(u, 'farmer1', 1840, y=GY + 30, f=1, arm='point', s=0.6, layer=40)
    out += man(u, 'farmer2', 1760, y=GY + 30, f=1, arm='basket', basket=True, s=0.6, layer=40)
    for i, kind in enumerate(('man1', 'man2', 'old')):
        out += vman(u, kind, 1560 - 80 * i, y=GY + 28, f=1, s=0.55, layer=36 - i, arm='stick' if kind == 'old' else 'side')
    # Karna, a small white figure on the road far to the right, still walking away, hands open and empty
    xk = 3250 + 28 * u
    out += man(u, 'karna', xk, f=1, arm='side', walk=True, period=1.15, s=0.6, layer=50)
    return out


S21 = valley_scene('andkarna', V('andkarna') - 0.3, d_andkarna, light='dusk', sun=False)
_t21 = lambda k: S21.L(T(k))
S21._cam = camk([(0.0, cam_ground(0.8, 900)), (_t21('firsttwo'), cam_ground(0.8, 900)),
                 (_t21('nothing') - 0.3, cam_ground(0.8, 3300))])
S21.texts = [card('Nothing to decide.', _t21('nothing') - 0.05, size=96, x=960, y=200, dur=0.5)]


# ================================================================== S22 Arjuna looked at his blistered hands
def d_hands(u, S):
    th, ta = S.L(T('hands')), S.L(T('askagain'))
    lvl = u > ta + 0.3
    if u < th + 0.6:
        out = man(u, 'arjuna', ROCK_X + 20, f=1, arm='balance', prop=False, wrap=True, brow='stern')
        hx, hy = hand_world(ROCK_X + 20, RY, S_V, 1, 'balance')
        out += balance_items(hx, hy, s=0.66, tilt=0.12, left=['g', 'g'], right=[], L=70)
    elif not lvl:
        out = man(u, 'arjuna', ROCK_X + 20, f=1, arm='palms', far_arm='palms', prop=False, wrap=True, brow='stern', tilt=0.3)
    else:
        out = man(u, 'arjuna', ROCK_X + 20, f=1, arm='side', prop=False, wrap=True, brow='soft', tilt=-0.08)
    if u > th + 0.6:
        out += balance_lying(ROCK_X - 20, ROCK_TOP + 4, s=0.66, L=50, gold=2)
    out += man(u, 'krishna', KR_X, f=-1, arm='clasp')
    return out


S22 = valley_scene('hands', V('hands') - 0.3, d_hands, light='dusk', sun=False)
_t22 = lambda k: S22.L(T(k))
S22._cam = camk([(0.0, (1.75, 690, 640)), (_t22('askagain'), (1.75, 690, 640)), (_t22('askagain_e') + 1.0, (2.1, 640, 600))])


# ================================================================== S23 the whole valley at dusk; the village on the gold
def d_oneman(u, S):
    to = S.L(T('other'))
    out = man(u, 'arjuna', ROCK_X + 20, f=1, arm='side', prop=False, wrap=True, s=S_V)
    out += man(u, 'krishna', KR_X, f=-1, arm='clasp')
    out += balance_lying(ROCK_X - 20, ROCK_TOP + 4, s=0.66, L=50, gold=2)
    # the villagers on the lower slopes of both hills, sharing it out, two tiny lamps among them
    spots = [(1930, -40, 'father', 1), (2010, -40, 'mother', -1), (2090, -60, 'boy', -1), (2230, -110, 'widow', 1),
             (2330, -110, 'old', -1), (2470, -70, 'lazy', -1), (2800, -50, 'man1', 1), (2900, -50, 'man2', -1),
             (3080, -90, 'father', 1), (3190, -90, 'mother', -1)]
    for i, (x, dy, kind, f) in enumerate(spots):
        y = GY + dy
        out.append(('w', ellpoly(x, y + 2, 34, 6, 16), (170, 120, 50), 0.35, 28))
        out += vman(u, kind, x, y=y, f=f, s=0.42, layer=30 + i, arm='bowl' if kind == 'boy' else 'side')
    for (x, y) in ((2010, GY - 40), (2860, GY - 30)):
        out += [('w', ellpoly(x, y, 10, 10, 12), (255, 220, 140), 0.9, 60), ('s', ell(x, y, 3, 3), 1.6, 1.0, 61)]
    out += man(u, 'farmer1', 1720, y=GY + 22, f=1, arm='hoedown', hoe='down', s=0.5, layer=34)
    out += man(u, 'farmer2', 1640, y=GY + 22, f=1, arm='basket', basket=True, s=0.5, layer=34)
    # the first star
    if u > to:
        k = min(1.0, (u - to) / 0.6)
        out.append(('s', ell(2500, 120, 5 * k + 0.1, 5 * k + 0.1), 2.2, 1.0, 9))
    return out


S23 = valley_scene('oneman', V('oneman') - 0.3, d_oneman, light='dusk', sun=False)
_t23 = lambda k: S23.L(T(k))
S23._cam = camk([(0.0, cam_ground(0.6, 1500)), (_t23('other') - 0.2, cam_ground(0.5, 1750)),
                 (_t23('other_e') + 3.0, cam_ground(0.55, 2300))])


# ================================================================== S24 end card
S24 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=29)
S24.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S24.L(T('subscribe')) + 0.55, dur=1.0)]

SCENES.sort(key=lambda s: s.start)
