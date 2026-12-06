"""Wisdom Tales: The Old Man Who Moved Mountains (the Liezi, chapter 5). 16:9, 24 fps, pen line + soft wash. Machinery
from the earlier Wisdom Tales; the family, the Wise Old Man, the spirit and the giants in figs_mm.py."""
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
# The Old Man Who Moved Mountains (Wisdom Tales). Everything above this line is the shared machinery of the earlier
# Wisdom Tales films. Shot numbers follow /mnt/project-files/wisdom-tales/moving-mountains/story-plan.md section 5.
# ##################################################################################################################
import figs_mm as M
from figs_mm import (INDIGO, PLUM, EARTH, OCHRE, RED, JADE, SLATE, MIST, MOSS, GIANT, GOLDH, WSKY, PEACH, SOFTB, STRAW,
                     BLOSSOM, WICKER, STONE)


def V(k):
    return v(T(k))


def snap(u, keys):
    val = keys[0][1]
    for t, x in keys:
        if u >= t:
            val = x
    return val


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


def pre_items(sk, i0):
    sk.items[i0:] = [it[:-2] + (-50.0, it[-1]) for it in sk.items[i0:]]


def drawn_by(S, layers):
    """scene time when every built item on these layers has finished drawing (a figure appears only after its seat)"""
    k = ('_drawn', tuple(layers))
    if not hasattr(S, '_dcache'):
        S._dcache = {}
    if k not in S._dcache:
        S._dcache[k] = max([it[-2] + it[-1] for it in S.items() if it[-3] in layers] + [0.0])
    return S._dcache[k]


def ease(u, t0, t1, a, b):
    return a + (b - a) * ss((u - t0) / max(1e-6, t1 - t0))


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def frame_lines(sk, x0, y0, x1, y1, w=2.6, d=0.3):
    sk.add(np.vstack([rect(x0, y0, x1, y1), [(x0, y0)]]), w=w, dur=d)


def snow_dots(u, x0, x1, y0, y1, n=30, L=3, a=0.9, seed=5, speed=40, r=3.2):
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        x = rng.uniform(x0, x1)
        y = y0 + (rng.uniform(0, y1 - y0) + u * speed * rng.uniform(0.6, 1.2)) % (y1 - y0)
        xx = x + 10 * math.sin(u * 0.8 + i)
        out.append(('w', ellpoly(xx, y, r, r, 10), (250, 252, 255), 0.0, L))
        out.append(('s', ell(xx, y, r * 0.8, r * 0.8), 1.4, 0.45 * a, L))
    return out


def wall_frame(sk, hole, outer, col, a, layer):
    """four occluding wall pieces round a window hole: what is behind the hole shows, nothing else"""
    x0, y0, x1, y1 = hole
    X0, Y0, X1, Y1 = outer
    sk.on(layer)
    for R in (rect(X0, Y0, X1, y0), rect(X0, y1, X1, Y1), rect(X0, y0, x0, y1), rect(x1, y0, X1, y1)):
        sk.occ(R, dur=0.01)
        sk.wash(R, col, a, dur=0.01)


def post_light(mode, glows=()):
    cols = {'day': ((196, 210, 220), 0.10), 'dawn': ((120, 136, 166), 0.42), 'dusk': ((110, 120, 156), 0.42),
            'night': ((92, 76, 64), 0.58), 'paper': ((255, 255, 255), 0.0)}
    col, s = cols[mode]

    def p(out, u, cam, S=None):
        g = glows(u) if callable(glows) else glows
        return tint(out, s, col, glows=g, cam=cam)
    return p


#SCENES
# ================================================================== palette and light
NIGHTB = (52, 66, 118)
GA = 760                    # location A ground line (about 70 percent down in the standard framing)
GB = 760                    # location B ground line
S_A = 0.46                  # figure scale in the wide A views
S_B = 0.8                   # figure scale at the diggings
DOOR = (402, 470, 606)      # door x0, x1, top (bottom on the ground)
ROAD0, ROAD1 = (470, 770), (3400, 652)     # the road (and shot 5's dotted line): from the doorstep into the far distance


def grad_post(top, bot, s_top, s_bot, glows=(), wglow=0.85):
    """multiply the frame toward `top` at the top and `bot` at the bottom (a soft vertical gradient of light)"""
    def p(out, u, cam, S=None):
        yy, xx = grid()
        k = (yy / H)[..., None]
        ct = 1 - np.array(top, np.float32) / 255.0
        cb = 1 - np.array(bot, np.float32) / 255.0
        T_ = 1 - (s_top * (1 - k) * ct[None, None, :] + s_bot * k * cb[None, None, :])
        g_ = glows(u) if callable(glows) else glows
        if g_:
            g = np.zeros((H, W), np.float32)
            for (x, y, r) in g_:
                sx, sy_ = to_screen((x, y), cam)
                rr = r * cam[0]
                g = np.maximum(g, np.exp(-((xx - sx) ** 2 + (yy - sy_) ** 2) / (rr * rr)))
            warm = np.array([1.06, 0.98, 0.84], np.float32)
            T_ = T_ * (1 - g[..., None] * wglow) + warm[None, None, :] * g[..., None] * wglow
        return out * T_
    return p


WINTER = grad_post((170, 190, 214), (232, 228, 220), 0.16, 0.05)
DAWN = grad_post((160, 186, 218), (245, 190, 150), 0.34, 0.34)
CLOUDL = grad_post((240, 228, 200), (230, 232, 238), 0.06, 0.04)


def broken(sk, P, w=3.4, a=1.0, gap=0.08, n=5, adv=0.85):
    """a bold line drawn in a few strokes with small breaks (the mountain's ink)"""
    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    tot = d[-1]
    cuts = np.linspace(0, tot, n + 1)
    for i in range(n):
        a0 = cuts[i] + (gap * tot / n * 0.5 if i else 0)
        a1 = cuts[i + 1] - (gap * tot / n * 0.5 if i < n - 1 else 0)
        m = (d >= a0) & (d <= a1)
        Q = P[m]
        if len(Q) > 1:
            sk.add(Q, w=w * (0.85 + 0.3 * sk.rng.random()), a=a, adv=adv)


# ------------------------------------------------------------------ the two mountains (one drawing, used in A)
M1 = [(640, GA - 2), (690, 670), (740, 600), (790, 560), (850, 520), (890, 450), (930, 360), (975, 300), (1010, 250),
      (1050, 150), (1090, 40), (1120, -40), (1150, -110), (1185, -210), (1215, -300), (1245, -370), (1268, -398),
      (1295, -380), (1320, -330), (1350, -280), (1395, -240), (1440, -160), (1490, -60), (1545, 30), (1600, 110),
      (1650, 170), (1690, 210)]
M2 = [(1600, 250), (1690, 210), (1740, 130), (1790, 60), (1830, 0), (1870, -60), (1920, -130), (1960, -190), (1995, -240),
      (2030, -262), (2070, -236), (2110, -190), (2150, -150), (2200, -100), (2260, -10), (2330, 100), (2400, 200),
      (2470, 300), (2540, 420), (2620, 540), (2700, 660), (2780, GA - 2)]
MIST_Y = (250, 330)


def slope_x(P, y, side):
    """x where the outline P crosses height y, on the left (side -1) or right (side 1) of its peak"""
    i = int(np.argmin(P[:, 1]))
    Q = P[:i + 1][::-1] if side < 0 else P[i:]
    for j in range(len(Q) - 1):
        (x0, y0), (x1, y1) = Q[j], Q[j + 1]
        if (y0 - y) * (y1 - y) <= 0 and y0 != y1:
            return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
    return Q[-1][0]


def mountain_sketch(which, seed=21):
    """one mountain as built items (scene time -100 = drawn): occluder, slate washes, a bold broken outline, a few
    ridge lines and dry strokes, pine ticks, a soft band of mist across its waist"""
    sk = Sketch(seed + which, speed=1e9)
    sk.at(-100)
    pts = M1 if which == 1 else M2
    P = smooth(*pts, n=200)
    base = GA - 2
    flank = smooth((1690, 210), (1730, 330), (1790, 480), (1860, 640), (1910, base)) if which == 1 else None
    if which == 1:
        poly_ = np.vstack([P, flank[1:], [(P[0][0], base + 6)]])
    else:
        poly_ = np.vstack([P, [(P[-1][0], base + 6), (P[0][0], base + 6)]])
    L0 = 6 if which == 1 else 5
    sk.on(L0)
    sk.occ(poly_, dur=0.01)
    sk.wash(poly_, SLATE, 0.42, dur=0.01)
    ip = int(np.argmin(P[:, 1]))
    pk = P[ip]
    rng = sk.rng
    # soft shade on the right-hand faces: washes inset from the right slope, stacked thin
    rs = P[ip:] if which == 2 else np.vstack([P[ip:], flank[1:]])
    for k in range(5):
        dxk = 0.12 + 0.1 * k
        sh = [tuple(pk + (6 * k, 20 * k))] + [tuple(q) for q in rs[::5]]
        sh += [(rs[-1][0], base), (pk[0] + (base - pk[1]) * dxk, base)]
        sk.wash(np.array(sh, float), (92, 102, 118), 0.07, dur=0.01)
    broken(sk, P, w=6.0, n=6)
    if which == 1:
        broken(sk, flank, w=3.4, a=0.8, n=2, gap=0.15)
    # two or three ridge lines running down from the peak and the shoulders
    for (f0, dxr, L_) in ((0.0, 0.32, 0.75), (-0.35, -0.2, 0.5), (0.45, 0.25, 0.45)):
        j = int(np.clip(ip + f0 * ip * (1 if f0 > 0 else 1), 5, len(P) - 6))
        x, y = P[j]
        depth = min((base - y) * L_, base - 40 - y)
        q = smooth((x, y + 6), (x + dxr * depth * 0.4 + rng.uniform(-10, 10), y + depth * 0.45),
                   (x + dxr * depth * 0.8, y + depth * 0.8), (x + dxr * depth, y + depth))
        broken(sk, q, w=2.4, a=0.7, n=3, gap=0.2)
    # sparse dry strokes (cun) in small clumps
    for c in range(6):
        y = rng.uniform(pk[1] + 140, base - 120)
        xl, xr = slope_x(P, y, -1), slope_x(P, y, 1)
        if xr - xl < 120:
            continue
        x = rng.uniform(xl + 40, xr - 60)
        for k in range(3):
            q = smooth((x + 14 * k, y + 8 * k), (x + 14 * k + 18, y + 8 * k + 26), (x + 14 * k + 30, y + 8 * k + 60))
            sk.add(q, w=1.8, a=0.5, dur=0.04, adv=0.3)
    # pine ticks: a few small pines on the ridge and the shoulders
    for f in (0.18, 0.33, 0.62, 0.8):
        j = int(len(P) * f)
        x, y = P[j]
        if y > 560:
            continue
        h = rng.uniform(40, 62)
        y = y + 4
        sk.add(seg((x, y + 4), (x + 2, y - h)), w=2.0, a=0.9, dur=0.03, adv=0.3)
        for jj in range(3):
            yy = y - h * (0.3 + 0.25 * jj)
            ww = (3 - jj) * 7
            sk.add(smooth((x - ww, yy + 8), (x, yy), (x + ww, yy + 8)), w=1.6, a=0.85, dur=0.02, adv=0.3)
        sk.wash(np.array([(x - 22, y), (x + 22, y), (x, y - h - 6)]), (90, 120, 96), 0.55, dur=0.01)
    # mist: soft paper laid over the waist, inside the mountain only, with wavy edges
    sk.on(L0 + 1)
    y0, y1 = MIST_Y
    for k, (a_, d_) in enumerate(((0.32, 0), (0.28, 14), (0.2, 28))):
        top, bot = [], []
        yt, yb = y0 - d_, y1 + d_
        xlt, xrt = slope_x(P, yt, -1) + 4, slope_x(P, yt, 1) - 4
        xlb, xrb = slope_x(P, yb, -1) + 4, slope_x(P, yb, 1) - 4
        if which == 1:
            xrt, xrb = min(xrt, 1700), min(xrb, 1700)
        for x in np.linspace(xlt, xrt, 24):
            top.append((x, yt + 8 * math.sin(x / 90.0 + k)))
        for x in np.linspace(xlb, xrb, 24):
            bot.append((x, yb + 8 * math.sin(x / 70.0 + 2 + k)))
        bb = np.array(top + bot[::-1], float)
        sk.items.append(('f', bb, a_, sk.layer, -100.0, 0.01))
    for k in range(2):
        yy = y0 + 24 + 26 * k
        xl = slope_x(P, yy, -1)
        sk.add(smooth((xl + 50 + 60 * k, yy), (xl + 200 + 40 * k, yy - 5), (xl + 360, yy + 2)), w=1.4, a=0.4, dur=0.05)
    return sk.items


_MCACHE = {}


def mountain_items(which, dx=0.0, dy=0.0, sc=1.0, about=None, reveal=None, u=0.0, layer_off=0):
    """the mountain's items at full draw, moved by (dx, dy) and scaled by sc about `about`"""
    if which not in _MCACHE:
        _MCACHE[which] = at_time(mountain_sketch(which), 1e9)
    out = []
    c = np.array(about if about is not None else (0, 0), float)
    for it in _MCACHE[which]:
        P = (np.asarray(it[1], float) - c) * sc + c + (dx, dy)
        out.append((it[0], P) + tuple(it[2:-1]) + (it[-1] + layer_off,))
    return out


def b_mountains(sk, t0, speed, which=(1, 2)):
    """the mountains drawn stroke by stroke into a scene sketch from t0 (lines at `speed`), washes after"""
    sk.at(t0)
    for w_ in which:
        its = mountain_sketch(w_)
        lines = [it for it in its if it[0] == 's']
        rest = [it for it in its if it[0] != 's']
        t = sk.t
        for it in lines:
            d = max(0.02, plen(it[1]) / speed)
            sk.items.append(it[:-2] + (t, d))
            t += d * 0.5
        for it in rest:
            sk.items.append(it[:-2] + (t - 0.4 if it[0] == 'f' and it[2] >= 0.99 else t, 0.6))
        sk.t = t
    return sk.t


# ------------------------------------------------------------------ location A: the house, the wall, the plum tree
def house(sk, x0=100, x1=520, snow=True, lit=False, door_open=0.0):
    """a small house front-on: plastered walls, a tiled roof with lifted eaves, a door at the right, a round window"""
    sk.on(10)
    wt = 560
    wall = rect(x0, wt, x1, GA)
    sk.occ(wall)
    sk.add(seg((x0, GA), (x0, wt)), w=2.6)
    sk.add(seg((x1, GA), (x1, wt)), w=2.6)
    sk.wash(wall, (226, 214, 190), 0.5)
    # door
    d0, d1, dt = DOOR
    D_ = rect(d0, dt, d1, GA)
    sk.add(np.vstack([D_, D_[:1]]), w=2.4)
    sk.wash(D_, (150, 112, 72), 0.55)
    sk.add(seg(((d0 + d1) / 2, dt + 4), ((d0 + d1) / 2, GA - 2)), w=1.4, a=0.6)
    sk.add(seg((d0 - 6, dt - 4), (d1 + 6, dt - 4)), w=2.2)
    # round window
    sk.add(ell(230, 650, 36, 36), w=2.4)
    for k in (-1, 0, 1):
        sk.add(seg((230 + 18 * k, 616), (230 + 18 * k, 684)), w=1.3, a=0.7, dur=0.03, adv=0.4)
    sk.add(seg((196, 650), (264, 650)), w=1.3, a=0.7, dur=0.03)
    win = ellpoly(230, 650, 35, 35, 30)
    sk.wash(win, (232, 220, 190) if not lit else GOLDH, 0.5 if not lit else 0.95)
    # roof: lifted eaves, ridge, tiles
    ridge_y = 470
    roof = smooth((x0 - 70, wt - 24), (x0 - 24, wt - 6), (x0 + 45, wt - 32), (x0 + 110, ridge_y + 8), ((x0 + x1) / 2, ridge_y + 6),
                  (x1 - 110, ridge_y + 8), (x1 - 45, wt - 32), (x1 + 24, wt - 6), (x1 + 70, wt - 24))
    eave = smooth((x0 - 70, wt - 24), (x0 - 10, wt + 6), (x1 + 10, wt + 6), (x1 + 70, wt - 24))
    rp = np.vstack([roof, eave[::-1]])
    sk.occ(rp)
    sk.add(roof, w=3.0)
    sk.add(eave, w=2.6)
    sk.add(roof[(roof[:, 0] > x0 + 60) & (roof[:, 0] < x1 - 60)] - (0, 4), w=3.4)
    for k in range(1, 12):
        xx = x0 + (x1 - x0) * k / 12
        top = np.interp(xx, roof[:, 0], roof[:, 1])
        sk.add(seg((xx, top + 6), (xx + (xx - (x0 + x1) / 2) * 0.05, wt - 2)), w=1.3, a=0.55, dur=0.03, adv=0.3)
    sk.wash(rp, (104, 108, 122), 0.5)
    if snow:
        sb = np.vstack([smooth((x0 + 20, ridge_y + 4), ((x0 + x1) / 2, ridge_y), (x1 - 20, ridge_y + 4)),
                        smooth((x1 - 40, ridge_y + 34), ((x0 + x1) / 2, ridge_y + 26), (x0 + 40, ridge_y + 34))])
        sk.occ(sb)
        sk.items[-1] = ('f', sb, 0.85, sk.layer, sk.t, 0.3)
        sk.wash(sb, (210, 222, 236), 0.3)


def plum(sk, x=10, y=GA, blossom=False):
    sk.on(9)
    tr = smooth((x, y), (x + 8, y - 80), (x - 10, y - 160), (x + 6, y - 230))
    sk.add(tr, w=4.0)
    sk.add(tr + (12, 0), w=3.0)
    br = [smooth((x + 2, y - 150), (x + 50, y - 190), (x + 80, y - 250)), smooth((x - 6, y - 120), (x - 60, y - 160), (x - 80, y - 210)),
          smooth((x + 4, y - 220), (x + 30, y - 270), (x + 20, y - 310)), smooth((x - 4, y - 200), (x - 40, y - 250), (x - 36, y - 290)),
          smooth((x + 60, y - 210), (x + 100, y - 220), (x + 120, y - 250))]
    for b_ in br:
        sk.add(b_, w=2.2, dur=0.08, adv=0.5)
    if blossom:
        rng = np.random.default_rng(4)
        for b_ in br:
            for k in range(4):
                p = b_[int(rng.uniform(4, len(b_) - 1))]
                q = ellpoly(p[0] + rng.uniform(-6, 6), p[1] + rng.uniform(-6, 6), 6, 6, 10)
                sk.wash(q, BLOSSOM, 0.85, dur=0.3)
                sk.add(ell(p[0], p[1], 4, 4), w=1.2, a=0.6, dur=0.02, adv=0.2)


def stone_wall(sk, x0=-300, x1=96, y=GA, h=56):
    sk.on(9)
    sk.occ(rect(x0, y - h, x1, y))
    sk.add(seg((x0, y - h), (x1, y - h)), w=2.4)
    rng = np.random.default_rng(8)
    for row in range(3):
        yy = y - h + row * h / 3
        xx = x0 + rng.uniform(0, 30)
        while xx < x1 - 20:
            w_ = rng.uniform(40, 70)
            sk.add(seg((xx, yy), (xx, yy + h / 3)), w=1.4, a=0.6, dur=0.02, adv=0.3)
            xx += w_
        sk.add(seg((x0, yy + h / 3), (x1, yy + h / 3)), w=1.2, a=0.5, dur=0.04, adv=0.3)
    sk.add(seg((x1, y - h), (x1, y)), w=2.2)
    sk.wash(rect(x0, y - h, x1, y), (170, 168, 160), 0.4)


HILLS = [(520, 650), (900, 622), (1300, 640), (1700, 606), (2100, 630), (2500, 610), (3100, 634), (4200, 620), (5600, 640)]


def far_hills(sk, a=0.8):
    sk.on(3)
    P = smooth(*HILLS)
    # the far plain between the hills and the ground line: pale straw, so nothing floats
    sk.wash(np.vstack([P, [(5600, GA), (520, GA)]]), (234, 224, 196), 0.45)
    sk.add(P, w=2.0, a=a)
    for k in range(3):
        sk.wash(np.vstack([P, (P + (0, 10 + 10 * k))[::-1]]), (150, 170, 196), 0.12)
    sk.wash(np.vstack([P + (0, -2), (P + (0, -12))[::-1]]), GOLDH, 0.35)


def sky_wide(sk, y1=640, a=0.3, col=WSKY):
    for k in range(5):
        yb = -1800 + (y1 + 1800) * (k + 1) / 5
        sk.wash(np.array([(-3000, -1800), (5600, -1800), (5600, yb), (-3000, yb)]), col, a * 0.32, dur=1.2)


def ground_A(sk, x0=-3000, x1=5600, col=(230, 216, 176), a=0.35):
    sk.on(2)
    sk.add(smooth((x0, GA), ((x0 + x1) / 2, GA - 3), (x1, GA)), w=2.2, a=0.75)
    sk.wash(np.array([(x0, GA), (x1, GA), (x1, 1800), (x0, 1800)]), col, a)


def road_poly():
    (x0, y0), (x1, y1) = ROAD0, ROAD1
    return np.array([(x0, y0 - 18), (x1, y1 - 2), (x1, y1 + 2), (x0, y0 + 26)], float)


def road(sk, k=1.0):
    sk.on(3)
    R = road_poly()
    sk.add(seg(R[0], R[0] + (R[1] - R[0]) * k), w=1.8, a=0.8)
    sk.add(seg(R[3], R[3] + (R[2] - R[3]) * k), w=1.8, a=0.8)
    sk.wash(R, (236, 222, 184), 0.7)


def b_A(mountains=True, season='winter', pre=True, path=False, roadway=False, t0=0.0, mspeed=9000):
    """location A. pre: everything drawn before the shot starts; otherwise ground first, then house, wall, tree,
    then the mountains stroke by stroke"""
    def b(sk, S):
        sk.at(-50 if pre else t0)
        sky_wide(sk, 600 if season != 'dawn' else 620, a=0.35 if season == 'winter' else 0.3,
                 col=WSKY if season == 'winter' else SOFTB)
        ground_A(sk)
        if not pre:
            sk.at(sk.t + 0.1)
        if roadway:
            far_hills(sk)
            road(sk)
        house(sk, snow=(season == 'winter'), lit=(season == 'night'))
        stone_wall(sk)
        plum(sk, blossom=(season == 'dawn'))
        if mountains:
            if pre:
                sk.items += [it[:-2] + (-50.0, 0.01) for it in mountain_sketch(1) + mountain_sketch(2)]
            else:
                b_mountains(sk, sk.t, mspeed)
    return b


# ------------------------------------------------------------------ location B: the diggings at the mountain's foot
FB = [(940, GB + 2), (1000, 742), (1080, 702), (1180, 642), (1280, 562), (1380, 472), (1470, 372), (1560, 252),
      (1650, 122), (1740, -18), (1830, -158), (1920, -300), (2060, -520)]
NOTCH_X = 1450
NOTCH = {0: (0, 0), 1: (70, 80), 2: (150, 230), 3: (190, 300)}
LEDGE = (1268, 1384, 604)
ROCK = (1398, 492)
OLDX = 1180                      # the old man at the diggings (facing left toward visitors)
WISEX = 700                      # the Wise Old Man (facing right)


def fb_y(x):
    P = np.array(FB, float)
    return float(np.interp(x, P[:, 0], P[:, 1]))


def notch_poly(stage):
    w, h = NOTCH[stage]
    x0 = NOTCH_X
    top = GB - h
    arch = arc(x0 + w / 2, top + w * 0.25, w / 2, w * 0.25, 180, 360, 20)
    return np.vstack([[(x0, GB)], arch, [(x0 + w, GB)]])


def stones_at(sk, x0, x1, y, n, seed=3, r=(8, 16), pile=False, a=1.0):
    rng = np.random.default_rng(seed)
    for k in range(n):
        if pile:
            row = int(math.sqrt(k))
            x = (x0 + x1) / 2 + (k - row * row - row) * 22 + rng.uniform(-3, 3)
            yy = y - row * 18
        else:
            x = rng.uniform(x0, x1)
            yy = y - rng.uniform(0, 8)
        rr = rng.uniform(*r)
        Q = ellpoly(x, yy - rr * 0.6, rr, rr * 0.7, 12)
        sk.occ(Q, dur=0.02)
        sk.add(np.vstack([Q, Q[:1]]), w=1.8, a=a, dur=0.03, adv=0.4)
        sk.wash(Q, STONE, 0.5, dur=0.2)


def basket_world(sk, x, y, s=0.8, stones=0, layer=30):
    """a basket standing on the ground at (x, y) (world), drawn into a scene sketch"""
    F = M.Fig()
    M.basket_parts(F, 0, -40, s=1.0, lo=0, stones=stones)
    sk.on(layer)
    from figs import place as _pl
    _pl(sk, F, x, y, s=s)


def tool_world(sk, kind, x, y, ang, layer=30):
    F = M.Fig()
    if kind == 'hammer':
        M.hammer_parts(F, 0, 0, ang, lo=0)
    else:
        M.hoe_parts(F, 0, 0, ang, lo=0)
    sk.on(layer)
    from figs import place as _pl
    _pl(sk, F, x, y, s=0.8)


def mini_house(sk, x, y, s=0.3, a=1.0):
    """the family's house, small and far"""
    w, h = 300 * s, 180 * s
    sk.add(seg((x, y), (x, y - h)), w=1.8, a=a)
    sk.add(seg((x + w, y), (x + w, y - h)), w=1.8, a=a)
    roof = smooth((x - 40 * s, y - h - 10 * s), (x + w / 2, y - h - 70 * s), (x + w + 40 * s, y - h - 10 * s))
    sk.add(roof, w=2.0, a=a)
    sk.add(seg((x - 40 * s, y - h - 10 * s), (x + w + 40 * s, y - h - 10 * s)), w=1.8, a=a)
    sk.wash(np.vstack([roof, [(x + w + 40 * s, y - h - 10 * s)]]), (104, 108, 122), 0.4)
    sk.wash(rect(x, y - h, x + w, y), (226, 214, 190), 0.4)


def b_B(stage=0, pre=True, props=True, pile=False, t0=0.0, speed=12000, river=False):
    def b(sk, S):
        sk.speed = 99999 if pre else speed
        sk.at(-50 if pre else t0)
        sky_wash(sk, 700, a=0.3, col=WSKY)
        sk.on(2)
        sk.add(smooth((-900, GB), (800, GB - 3), (2600, GB)), w=2.2, a=0.75)
        sk.wash(np.array([(-900, GB), (2600, GB), (2600, 1800), (-900, 1800)]), (230, 216, 176), 0.35)
        sk.on(3)
        mini_house(sk, 90, GB - 40, s=0.32)
        sk.add(smooth((40, GB - 40), (400, GB - 44), (800, GB - 40)), w=1.2, a=0.4)
        # the slope
        sk.on(5)
        P = smooth(*FB, n=120)
        poly_ = np.vstack([P, [(2600, -600), (2600, GB + 4), (940, GB + 4)]])
        sk.occ(poly_, dur=0.01)
        sk.wash(poly_, SLATE, 0.42)
        for k in range(4):
            sh = np.array([(1180 + 160 * k, GB), (2000, -700), (2600, -700), (2600, GB)], float)
            sk.wash(sh, (92, 102, 118), 0.06)
        broken(sk, P, w=5.2, n=5)
        rng = np.random.default_rng(12)
        for (x0, y0, L_) in ((1250, 640, 120), (1560, 420, 200), (1760, 200, 160), (1900, 40, 220)):
            q = smooth((x0, y0), (x0 + 30, y0 + L_ * 0.5), (x0 + 50, y0 + L_))
            broken(sk, q, w=2.2, a=0.6, n=2, gap=0.2)
        for c in range(7):
            x = rng.uniform(1300, 2000)
            y = rng.uniform(fb_y(x) + 60, GB - 140)
            for k in range(3):
                sk.add(smooth((x + 12 * k, y + 6 * k), (x + 12 * k + 14, y + 6 * k + 22), (x + 12 * k + 24, y + 6 * k + 50)), w=1.7,
                       a=0.45, dur=0.04, adv=0.3)
        for xp in (1120, 1330, 1610, 1780):          # pine ticks on the outline
            y = fb_y(xp) + 4
            h = 46
            sk.add(seg((xp, y + 4), (xp + 2, y - h)), w=2.0, a=0.9, dur=0.03, adv=0.3)
            for jj in range(3):
                yy = y - h * (0.3 + 0.25 * jj)
                ww = (3 - jj) * 7
                sk.add(smooth((xp - ww, yy + 8), (xp, yy), (xp + ww, yy + 8)), w=1.6, a=0.85, dur=0.02, adv=0.3)
            sk.wash(np.array([(xp - 22, y), (xp + 22, y), (xp, y - h - 6)]), (90, 120, 96), 0.55)
        # the ledge with its grass, and the rock the spirit hides behind
        sk.on(8)
        x0, x1, ly = LEDGE
        sk.add(smooth((x0, ly + 6), ((x0 + x1) / 2, ly), (x1, ly + 4)), w=2.4)
        for k in range(7):
            gx = x0 + 14 + k * (x1 - x0 - 28) / 6
            if k == 3:
                continue          # the trembling tick is drawn live (shot 12)
            sk.add(quad((gx, ly + 2), (gx + 2, ly - 12), (gx - 3, ly - 24)), w=1.6, dur=0.03, adv=0.3)
            sk.add(quad((gx + 5, ly + 2), (gx + 8, ly - 10), (gx + 12, ly - 20)), w=1.4, dur=0.03, adv=0.3)
        sk.on(12)
        rx, ry = ROCK
        R = smooth((rx - 56, fb_y(rx - 56) + 6), (rx - 50, fb_y(rx - 40) - 30), (rx - 16, fb_y(rx) - 56),
                   (rx + 28, fb_y(rx + 28) - 50), (rx + 54, fb_y(rx + 54) - 22), (rx + 58, fb_y(rx + 58) + 6))
        Rp = np.vstack([R, [(rx + 58, fb_y(rx + 58) + 30), (rx - 56, fb_y(rx - 56) + 30)]])
        sk.occ(Rp)
        sk.add(R, w=2.6)
        sk.wash(Rp, (130, 138, 146), 0.55)
        sk.add(smooth((rx - 10, ry - 20), (rx + 8, ry), (rx + 2, ry + 20)), w=1.4, a=0.5)
        # the notch and the stones
        if stage:
            sk.on(9)
            N = notch_poly(stage)
            sk.occ(N)
            sk.add(N[1:-1], w=2.8)
            sk.wash(N, (70, 72, 84), 0.55)
            for k in range(stage * 2):
                xx = NOTCH_X + 16 + k * (NOTCH[stage][0] - 30) / max(1, stage * 2 - 1)
                sk.add(seg((xx, GB - 20 - 30 * (k % 3)), (xx + 10, GB - 40 - 30 * (k % 3))), w=1.4, a=0.6, dur=0.03)
            sk.on(14)
            stones_at(sk, NOTCH_X + NOTCH[stage][0] + 10, NOTCH_X + NOTCH[stage][0] + 30 + 50 * stage, GB + 2, 3 + 3 * stage, seed=stage)
        if pile:
            sk.on(14)
            stones_at(sk, 1640, 1760, GB + 2, 10, seed=9, pile=True)
        if props:
            for (bx, st) in ((1600, 0), (1680, 0)):
                basket_world(sk, bx, GB, stones=st, layer=16)
            tool_world(sk, 'hammer', 1760, GB - 4, math.pi + 0.2, layer=16)
            tool_world(sk, 'hoe', 1830, GB - 4, math.pi + 0.12, layer=16)
        if river:
            b_river(sk)
    return b


def b_river(sk, t0=None):
    """the river bend and the Wise Old Man's neat house with a willow, thin line, far left"""
    if t0 is not None:
        sk.at(t0)
    sk.on(3)
    Rv = smooth((-760, GB - 30), (-560, GB - 6), (-400, GB - 34), (-260, GB - 16), (-120, GB - 40))
    sk.add(Rv, w=1.8, a=0.8)
    sk.add(Rv + (30, 18), w=1.6, a=0.7)
    sk.wash(np.vstack([Rv, (Rv + (30, 18))[::-1]]), (150, 182, 206), 0.5)
    sk.at(sk.t)
    x, y = -40, GB - 6
    w, h = 170, 110
    sk.add(seg((x, y), (x, y - h)), w=1.8)
    sk.add(seg((x + w, y), (x + w, y - h)), w=1.8)
    roof = smooth((x - 30, y - h - 4), (x + 20, y - h - 30), (x + w / 2, y - h - 46), (x + w - 20, y - h - 30), (x + w + 30, y - h - 4))
    sk.add(roof, w=2.0)
    sk.add(seg((x - 30, y - h - 4), (x + w + 30, y - h - 4)), w=1.8)
    sk.wash(np.vstack([roof, [(x - 30, y - h - 4)]]), (120, 140, 130), 0.4)
    sk.wash(rect(x, y - h, x + w, y), (236, 230, 214), 0.4)
    sk.add(rect(x + 110, y - 70, x + 150, y)[[0, 1, 2, 3, 0]], w=1.6)
    # willow
    wx = -150
    sk.add(smooth((wx, y), (wx + 6, y - 120), (wx - 4, y - 220)), w=2.6)
    for k in range(7):
        bx = wx - 60 + k * 20
        sk.add(smooth((wx, y - 210), (bx, y - 230), (bx + 6, y - 150), (bx + 2, y - 90)), w=1.2, a=0.7, dur=0.05, adv=0.4)
    sk.wash(ellpoly(wx, y - 170, 80, 70, 24), (150, 180, 120), 0.3)


# ------------------------------------------------------------------ location C: the road to the sea (paper insert)
GC = 640


def b_C(t0=0.0):
    def b(sk, S):
        sk.speed = 5000
        sk.at(t0)
        sk.on(2)
        sk.add(smooth((-60, GC), (800, GC - 3), (1560, GC)), w=2.4)
        # the sea at the far right
        sk.add(smooth((1560, GC), (1760, GC - 2), (2000, GC)), w=2.0)
        for k in range(3):
            xx = 1640 + 90 * k
            sk.add(arc(xx, GC + 20, 22, 8, 200, 340), w=1.8, dur=0.06)
        for k in range(4):
            sk.wash(np.array([(1560 + 20 * k, GC), (2200, GC), (2200, 940 - 40 * k), (1560 + 20 * k, 900 - 50 * k)]), (130, 170, 200), 0.18)
    return b


def soft_band(x0, x1, y0, y1, col, a, L, ramp=60, n=4):
    out = []
    for k in range(n):
        d = ramp * k / n
        out.append(('w', np.array([(x0 + d, y0), (x1 - d, y0), (x1 - d, y1 - d), (x0 + d, y1 - d)], float), col, a / n * 1.6, L))
    return out


def season_items(u, t1, t2):
    """the wash under the walkers turns from winter blue to summer yellow, left to right, during the second sentence"""
    out = []
    k = min(1.0, max(0.0, (u - t1) / max(0.1, t2 - t1)))
    out += soft_band(-200, 560, GC, 860, (172, 196, 226), 0.5, 1)
    if k > 0:
        x_ = 520 + (1040 * k)
        out += soft_band(480, min(x_, 1040), GC, 860, (180, 210, 150), 0.45, 1)
        if x_ > 1000:
            out += soft_band(960, min(x_, 1600), GC, 860, (240, 214, 130), 0.55, 1)
    rng = np.random.default_rng(3)
    for i in range(14):
        x, y = rng.uniform(20, 480), rng.uniform(GC + 30, 800)
        out.append(('s', ell(x, y, 3, 3), 1.4, 0.6, 2))
    if k > 0.35:
        for j in range(4):
            gx = 640 + j * 80
            out.append(('s', quad((gx, GC), (gx + 3, GC - 14), (gx - 2, GC - 26)), 1.6, 1.0, 3))
            out.append(('w', ellpoly(gx, GC - 12, 10, 14, 10), (110, 160, 90), 0.5, 3))
    if k > 0.7:
        q = min(1.0, (k - 0.7) / 0.3)
        out += sun_items(1720, 380, 56, a=1.0, L=3, k=q)
    return out


# ------------------------------------------------------------------ location D: above the peaks
def b_D():
    def b(sk, S):
        sk.speed = 99999
        sk.at(-50)
        sk.on(2)
        for (px, py, h) in ((760, 1000, 230), (1260, 1010, 190)):
            P = smooth((px - 260, 1200), (px - 60, py - h + 60), (px, py - h), (px + 60, py - h + 70), (px + 300, 1200))
            sk.occ(np.vstack([P, [(px - 260, 1200)]]))
            sk.add(P, w=4.4)
            sk.wash(np.vstack([P, [(px - 260, 1200)]]), SLATE, 0.45)
        sk.on(4)
        rng = np.random.default_rng(5)
        for (cx, cy, s_) in ((300, 820, 1.4), (980, 860, 1.6), (1600, 840, 1.3), (620, 700, 1.0), (1420, 690, 1.1),
                             (200, 560, 0.9), (1760, 560, 0.9), (980, 600, 0.8)):
            c = cloud_outline([(cx - 90 * s_, cy, 60 * s_), (cx, cy - 30 * s_, 80 * s_), (cx + 100 * s_, cy, 60 * s_)], (cx, cy))
            sk.occ(c)
            sk.items[-1] = ('f', c, 0.9, sk.layer, -50.0, 0.01)
            sk.add(c[: int(len(c) * 0.62)], w=2.0, a=0.8)
            for k in range(2):
                sk.add(arc(cx - 40 * s_ + 60 * k * s_, cy - 14 * s_, 26 * s_, 18 * s_, 160, 420), w=1.4, a=0.6, dur=0.05)
    return b


def heaven_light(u, t_b, L=1, base=0.35):
    """a wide warm light in the upper right: no figure, no rays; it brightens once from t_b"""
    k = base + (0.35 * ss((u - t_b) / 1.4) if t_b is not None and u > t_b else 0.0)
    out = []
    for j, r in enumerate((520, 400, 290, 190)):
        out.append(('w', ellpoly(1560, 170, r * 1.3, r, 40), GOLDH, k * (0.25 + 0.12 * j), L))
    return out


# ================================================================== helpers for the scenes
def hold_v(key):
    """video time where the silent hold after the sentence ending at key starts"""
    te = T(key + '_e')
    g = min([x for x in GAPS if x[0] >= te - 0.05], key=lambda x: x[0])
    return v(g[0])


def P_(u, maker, x, y, s, f=1, layer=40, seed=7, bow=0.0, tilt=0.0, t_rev=None, speed=2600, **kw):
    return dynfig(u, t_rev, maker(**kw), x, y, layer=layer, seed=seed, s=s, f=f, bow=bow, tilt=tilt, speed=speed)


def walk(u, maker, x, y, s, f=1, period=1.2, amp=0.6, layer=40, seed=7, bow=0.0, tilt=0.0, moving=True, **kw):
    st, lift, bob = gait(u, period, amp) if moving else (0.0, (0.0, 0.0), 0.0)
    return dynfig(u, None, maker(stride=st, lift=lift, **kw), x, y + bob * s, layer=layer, seed=seed, s=s, f=f, bow=bow,
                  tilt=tilt)


def mix_h(a, b, k):
    a, b = M.hp(a), M.hp(b)
    k = min(1.0, max(0.0, k))
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


def ground_basket(x, y, s, stones=0, L=38, f=1):
    F = M.Fig()
    M.basket_parts(F, 0, -40, s=1.0, lo=0, stones=stones)
    return dynfig(0, None, F, x, y, layer=L, s=s, f=f)


def stone_item(x, y, r=12, L=44):
    Q = ellpoly(x, y - r * 0.6, r, r * 0.7, 12)
    return [('f', Q, 1.0, L), ('w', Q, STONE, 0.55, L), ('s', np.vstack([Q, Q[:1]]), 1.8, 1.0, L)]


def road_y(x):
    (x0, y0), (x1, y1) = ROAD0, ROAD1
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0) + 4


CARD_A = dict(size=100, bold=True, knock=True)


# ================================================================== S1 the hook: one old man, one basket, a wall of stone
def d_hook(u, S):
    tb, tc = S.L(T('basket1')), S.L(T('carry'))
    out = []
    t_in = 1.9
    if u < t_in:
        return out
    x0, s = 700, S_A * 1.3
    bend0, bend1 = tb - 0.05, tb + 0.55
    if u < bend1:                                    # the basket waits on the ground; on "picked up" he bends to it
        k = ss((u - bend0) / 0.6) if u > bend0 else 0.0
        out += ground_basket(x0 + 66, GA, s * 0.95, stones=0)
        out += P_(u, M.oldman, x0, GA, s, f=1, bow=0.12 + 0.55 * k, arm=mix_h('side', 'basket_low', k),
                  far_arm=mix_h('side', 'basket_low', k), t_rev=t_in, speed=6000)
    elif u < tc + 0.1:                               # and straightens with it in both hands, a stone over the rim
        k = ss((u - bend1) / 0.7)
        out += P_(u, M.oldman, x0, GA, s, f=1, bow=0.67 - 0.55 * k, arm=mix_h('basket_low', 'carry', k),
                  far_arm=mix_h('basket_low', 'carry', k), basket=1)
    else:                                            # on "carry away a mountain" he turns and takes two slow steps left
        k = min(1.0, (u - tc - 0.1) / 2.4)
        x = x0 - 70 * ss(k)
        out += walk(u, M.oldman, x, GA, s, f=-1, period=1.2, amp=0.45, bow=0.12, moving=k < 1.0, arm='carry',
                    far_arm='carry', basket=1)
    return out


def b_hook(sk, S):
    """drawn fast: the ground line, then the two mountains, then the small house"""
    sk.speed = 14000
    sk.at(0.0)
    sky_wash(sk, 600, a=0.35, col=WSKY)
    ground_A(sk)
    sk.at(0.15)
    b_mountains(sk, 0.15, 16000)
    sk.at(min(sk.t, 1.0))
    house(sk, snow=True)
    stone_wall(sk)
    plum(sk)


S1 = scene('hook', start_v=V('hook') - 0.9, build=b_hook, dyn=d_hook, seed=3, speed=14000)
S1._cam = camk([(0.0, (0.62, 1180, 420)), (S1.L(T('carry_e')) + 2.5, (0.74, 1040, 470))])
S1.post = WINTER
_tt = S1.L(T('carry_e')) + 0.25
S1.texts = [dict(txt='Wisdom Tales', size=50, x=420, y=110, t0=_tt + 0.1, dur=0.7, knock=True),
            dict(txt='The Old Man', size=100, bold=True, x=420, y=212, t0=_tt + 0.3, dur=0.8, knock=True),
            dict(txt='Who Moved Mountains', size=84, bold=True, x=420, y=310, t0=_tt + 0.6, dur=1.0, knock=True)]


# ================================================================== S2 location A, established stroke by stroke
def d_long(u, S):
    out = []
    if u > drawn_by(S, (9, 10)) + 0.05:              # he is in his doorway once the house is drawn
        tm = S.L(T('mountains'))
        tl = ease(u, tm - 0.4, tm + 1.0, -0.05, -0.42)
        out += P_(u, M.oldman, 436, GA, S_A, f=1, bow=0.1, tilt=tl, arm='hat', far_arm='side', hat=False, hat_hand=True)
    return out


def b_long(sk, S):
    sk.speed = 9000
    sk.at(0.0)
    sky_wash(sk, 600, a=0.35, col=WSKY)
    ground_A(sk)
    sk.at(0.2)
    house(sk, snow=True)
    stone_wall(sk)
    plum(sk)
    b_mountains(sk, sk.t + 0.1, 7000)


S2 = scene('longago', start_v=V('longago') - 0.3, build=b_long, dyn=d_long, seed=5, speed=9000)
S2._cam = camk([(0.0, (1.15, 470, 560)), (S2.L(T('longago')) + 1.4, (1.15, 470, 560)),
                (S2.L(T('mountains')) + 0.9, (0.72, 1120, 80)), (S2.L(T('mountains_e')) + 1.6, (0.72, 1000, 330))])
S2.post = WINTER


# ================================================================== S3 the long way around
PATH = smooth((470, GA + 10), (590, GA + 14), (690, GA + 8), (742, GA - 10), (700, GA - 26), (560, GA - 30), (300, GA - 32),
              (0, GA - 33), (-500, GA - 34), n=160)


def path_pt(d):
    """point at arc length d along the path, and the figure scale there (smaller as it goes away)"""
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PATH, axis=0), axis=1))]
    d = min(max(0.0, d), L[-1])
    x = np.interp(d, L, PATH[:, 0]); y = np.interp(d, L, PATH[:, 1])
    k = min(1.0, d / 380.0)
    return x, y, (1 - 0.25 * k), L


def d_way(u, S):
    out = []
    tg = S.L(T('togo'))
    L = path_pt(0)[3]
    kp = min(1.0, max(0.0, (u - tg + 0.2) / 2.2))
    m = max(2, int(len(PATH) * kp))
    out.append(('s', PATH[:m], 1.8, 0.75, 3))
    out.append(('w', np.vstack([PATH[:m] + (0, -7), (PATH[:m] + (0, 7))[::-1]]), (236, 222, 184), 0.7, 3))
    d = max(0.0, (u - tg + 0.1) * 135)
    x, y, k, _ = path_pt(d)
    f = 1 if d < 240 else -1
    out += walk(u, M.oldman, x, y, S_A * k, f=f, period=1.15, amp=0.55, bow=0.12, arm='stick', far_arm='side', bundle=True,
                layer=44 if d < 240 else 8)
    # the family at the door, watching him go the wrong way to get anywhere
    look = ease(u, tg + 1.8, tg + 3.0, 0.0, 0.2)
    out += P_(u, M.wife, 250, GA, S_A, f=1, tilt=look, arm='ladle', far_arm='side', layer=40, seed=8)
    out += P_(u, M.son, 316, GA, S_A, f=1, tilt=look, arm='side', far_arm='side', layer=41, seed=9)
    out += P_(u, M.grandson, 372, GA, S_A * 0.82, f=1, tilt=look, arm='side', far_arm='side', layer=42, seed=10)
    return out


S3 = scene('way', start_v=V('togo') - 0.3, build=b_A(), dyn=d_way, seed=5, speed=99999)
S3._cam = camk([(0.0, (0.95, 760, 560)), (S3.L(T('around_e')) + 0.5, (0.95, 420, 560))])
S3.post = WINTER


# ================================================================== S4 the old man in his doorway
def d_door(u, S):
    ts, tf = S.L(T('story')), S.L(T('foolish'))
    out = ground_basket(500, GA, S_A * 0.9, stones=0, L=46)
    tl = ease(u, 0.2, 1.4, 0.0, -0.34)
    k = ss((u - tf + 0.3) / 0.7) if u > tf - 0.3 else 0.0
    out += P_(u, M.oldman, 440, GA, S_A, f=1, bow=0.12, tilt=tl * (1 - 0.6 * k), arm=mix_h('side', 'chin', k),
              far_arm='side', smile=u > tf + 0.6)
    return out


S4 = scene('door', start_v=V('story') - 0.3, build=b_A(), dyn=d_door, seed=5, speed=99999)
S4._cam = camk([(0.0, (2.3, 520, 630)), (S4.L(T('foolish_e')) + 0.5, (2.6, 500, 630))])
S4.post = WINTER


# ================================================================== S5 the family; a straight road to the south
def fam5(u, S, look_gs=0.0, f_gs=1, nod=0.0, om_arm='side', om_f=-1, wife_kw=None, son_arm='side', gs_arm='side',
         wife_tilt=0.0, son_tilt=0.0):
    out = []
    out += P_(u, M.wife, 250, GA, S_A, f=1, tilt=wife_tilt, layer=40, seed=8, **(wife_kw or dict(arm='ladle', far_arm='side')))
    out += P_(u, M.son, 330, GA, S_A, f=1, bow=nod, tilt=son_tilt, arm=son_arm, far_arm='side', layer=41, seed=9)
    out += P_(u, M.grandson, 404, GA, S_A * 0.82, f=f_gs, bow=nod, tilt=look_gs, arm=gs_arm, far_arm='side', layer=42, seed=10)
    out += P_(u, M.oldman, 580, GA, S_A, f=om_f, bow=0.12, arm=om_arm, far_arm='side', layer=44, seed=11)
    return out


def road_dots(k, a=1.0):
    return dotted([ROAD0, ROAD1], k=k, col=GOLDH, a=a, L=4, r=8.0, gap=34.0)


def d_morning(u, S):
    td, tr, tre = S.L(T('dig')), S.L(T('road')), S.L(T('road_e'))
    kp = ss((u - td) / 0.7) if u > td else 0.0
    arm = mix_h('side', 'pointback', kp) if u < tre + 0.6 else mix_h('pointback', 'side', ss((u - tre - 0.6) / 0.6))
    f_gs, look, nod = 1, 0.0, 0.0
    if tre + 0.2 < u < tre + 1.3:
        f_gs = -1                                     # the grandson turns to his father
    if u > tre + 1.4:
        nod = 0.14 * math.sin(math.pi * min(1.0, (u - tre - 1.4) / 0.5))
    out = fam5(u, S, f_gs=f_gs, nod=nod, om_arm=arm)
    if u > tr - 0.1:
        out += road_dots(min(1.0, (u - tr + 0.1) / 1.6))
    return out


S5 = scene('morning', start_v=V('morning') - 0.3, build=b_A(), dyn=d_morning, seed=5, speed=99999)
S5._cam = camk([(0.0, (2.1, 430, 640)), (S5.L(T('road')) - 0.2, (2.1, 430, 640)), (S5.L(T('road_e')) + 0.6, (0.95, 900, 520))])
S5.post = WINTER


# ================================================================== S6 "In the sea," said the others
def d_level(u, S):
    tl, tw, tsea = S.L(T('level')), S.L(T('where')), S.L(T('sea'))
    out = []
    if u < 0.8:
        out += road_dots(1.0 - u / 0.8)
    kt = ss((u - tw - 0.9) / 0.5) if u > tw + 0.9 else 0.0
    wife_kw = dict(arm=mix_h('ladle', 'ladletip', kt), far_arm='hip' if u > tl - 0.2 else 'side', ladle_ang=-0.9 + 0.6 * kt,
                   brow='raised' if u > tsea + 1.2 else 'soft')
    kp = ss((u - tsea + 0.1) / 0.4) if u > tsea - 0.1 else 0.0
    point = mix_h('side', 'pointfwd', kp)
    wt = 0.0
    if u > tsea + 0.3:
        wt = snap(u, [(tsea + 0.3, -0.12), (tsea + 1.0, 0.0)])
    out += fam5(u, S, om_arm=point if u > tsea - 0.1 else 'side', om_f=1 if u > tsea - 0.1 else -1, wife_kw=wife_kw,
                son_arm=point, gs_arm=point, wife_tilt=wt)
    return out


S6 = scene('level', start_v=V('level') - 0.3, build=b_A(), dyn=d_level, seed=5, speed=99999)
S6._cam = camk([(0.0, (2.3, 440, 650))])
S6.post = WINTER


# ================================================================== S7 location B, established (picture only)
S7 = scene('diggings', start_v=hold_v('others') + 0.5, build=b_B(stage=0, pre=False, t0=0.0, speed=16000), seed=7,
           speed=16000)
S7._cam = camk([(0.0, (0.95, 1180, 470)), (2.6, (1.05, 1250, 480))])
S7.post = WINTER


# ================================================================== S8 So they began.
def d_began(u, S):
    tb = S.L(T('began'))
    out = []
    # the son swings once (an arc through the shoulder), the hammer meets the slope, a first chip falls
    a0, a1, a2 = tb - 0.15, tb + 0.45, tb + 0.75
    if u < a0:
        h, ang = M.hp('hammer_lo'), -0.9
    elif u < a1:
        k = ss((u - a0) / (a1 - a0))
        h, ang = mix_h('hammer_lo', 'hammer_up', k), -0.9 - 1.0 * k
    elif u < a2:
        k = ss((u - a1) / (a2 - a1))
        h, ang = mix_h('hammer_up', 'hammer_hit', k), -1.9 + 2.5 * k
    else:
        k = ss((u - a2 - 0.6) / 0.6) if u > a2 + 0.6 else 0.0
        h, ang = mix_h('hammer_hit', 'hammer_lo', k), 0.6 - 1.5 * k
    out += P_(u, M.son, 1300, GB, S_B, f=1, arm=h, far_arm='side', tool='hammer', tool_ang=ang, layer=42, seed=9)
    out += P_(u, M.grandson, 1060, GB, S_B * 0.82, f=1, arm='hoe', far_arm='hoe', tool='hoe', tool_ang=1.0, layer=41, seed=10)
    # the old man puts the stone in his basket
    tp = tb + 1.6
    kb = ss((u - tp) / 0.5) if u > tp else 0.0
    ku = ss((u - tp - 0.9) / 0.5) if u > tp + 0.9 else 0.0
    bow = 0.12 + 0.5 * kb - 0.5 * ku
    hh = mix_h(mix_h('side', 'basket_low', kb), 'side', ku)
    out += P_(u, M.oldman, 1190, GB, S_B, f=1, bow=bow, arm=hh, far_arm='side', layer=44, seed=11)
    out += ground_basket(1262, GB, S_B * 0.85, stones=1 if u > tp + 0.5 else 0, L=45)
    if a2 - 0.05 < u < tp + 0.5:
        y = min(GB, 640 + 0.5 * 1800 * max(0.0, u - a2) ** 2)
        out += stone_item(1408 - 30 * min(1.0, max(0.0, u - a2) * 2), y)
    return out


S8 = scene('began', start_v=V('began') - 0.3, build=b_B(stage=0), dyn=d_began, seed=7, speed=99999)
S8._cam = camk([(0.0, (1.05, 1250, 480))])
S8.post = WINTER
S8.texts = [card('So they began.', S8.L(T('began')) + 0.1, size=96, x=760, y=170, dur=1.0, t_out=S8.L(T('broke')) - 0.6)]


# ================================================================== S9 the work, and the little boy who comes running
def d_broke(u, S):
    tbk, tbs, tn, tr = S.L(T('broke')), S.L(T('baskets')), S.L(T('neighbour')), S.L(T('running'))
    out = []
    # the son: a slow hammer rhythm
    ph = (u % 1.6) / 1.6
    if ph < 0.4:
        h, ang = mix_h('hammer_lo', 'hammer_up', ss(ph / 0.4)), -0.9 - 1.0 * ss(ph / 0.4)
    elif ph < 0.55:
        k = ss((ph - 0.4) / 0.15)
        h, ang = mix_h('hammer_up', 'hammer_hit', k), -1.9 + 2.5 * k
    else:
        k = ss((ph - 0.55) / 0.45)
        h, ang = mix_h('hammer_hit', 'hammer_lo', k), 0.6 - 1.5 * k
    out += P_(u, M.son, 1300, GB, S_B, f=1, arm=h, far_arm='side', tool='hammer', tool_ang=ang, layer=42, seed=9)
    # the grandson with the hoe, then carrying a basket off to the left
    if u < tbs:
        hk = 0.5 + 0.5 * math.sin(u * 3.2)
        out += P_(u, M.grandson, 1520, GB, S_B * 0.82, f=-1, arm=mix_h('hoe', (100, -150), hk), far_arm='hoe', tool='hoe',
                  tool_ang=1.0 + 0.2 * hk, layer=41, seed=10)
    else:
        x = 1520 - 150 * (u - tbs)
        out += walk(u, M.grandson, x, GB, S_B * 0.82, f=-1, arm='carry', far_arm='carry', basket=2, layer=41, seed=10)
    # the wife in the background with a basket of her own, walking away to the left
    xw = 900 - 70 * u
    out += walk(u, M.wife, xw, GB - 34, S_B * 0.72, f=-1, period=1.3, arm='carry', far_arm='carry', basket=2, ladle=False,
                layer=20, seed=8)
    # the old man lifts a basket, then turns to the boy
    tl = tbk + 0.6
    kb = ss((u - tl) / 0.5) if u > tl else 0.0
    ku = ss((u - tl - 0.7) / 0.6) if u > tl + 0.7 else 0.0
    stop = tn + 1.6
    if u < tl + 0.5:
        out += ground_basket(1262, GB, S_B * 0.85, stones=3, L=45)
        out += P_(u, M.oldman, 1190, GB, S_B, f=1, bow=0.12 + 0.5 * kb, arm=mix_h('side', 'basket_low', kb),
                  far_arm=mix_h('side', 'basket_low', kb), layer=44, seed=11)
    elif u < stop + 0.2:
        out += P_(u, M.oldman, 1190, GB, S_B, f=1 if u < tn + 0.8 else -1, bow=0.62 - 0.5 * ku,
                  arm=mix_h('basket_low', 'carry', ku), far_arm=mix_h('basket_low', 'carry', ku), basket=3, layer=44, seed=11)
    # the boy: three quick snaps along the ground, a stop, a grin up at the old man
    if u > tn - 0.1:
        xs = snap(u, [(tn - 0.1, 380), (tn + 0.35, 640), (tn + 0.8, 880), (tn + 1.25, 1050)])
        stride = snap(u, [(tn - 0.1, 0.8), (tn + 0.35, -0.8), (tn + 0.8, 0.8), (tn + 1.25, 0.0)])
        give0 = stop
        if u < give0 + 0.6:
            out += P_(u, M.child, xs, GB, S_B * 0.6, f=1, tilt=-0.25 if u > tn + 1.25 else 0.0, stride=stride,
                      arm='side' if u < give0 + 0.4 else 'carry', far_arm='side' if u < give0 + 0.4 else 'carry',
                      basket=1 if u > give0 + 0.4 else None, layer=46, seed=12)
        else:
            x = 1050 - 110 * (u - give0 - 0.6)
            out += walk(u, M.child, x, GB, S_B * 0.6, f=-1, period=0.7, amp=0.7, arm='carry', far_arm='carry', basket=1,
                        layer=46, seed=12)
    # the old man hands him the smallest basket (both hands low, at the boy's chest height)
    if u >= stop + 0.2:
        kg = ss((u - stop - 0.2) / 0.4)
        out += P_(u, M.oldman, 1190, GB, S_B, f=-1, bow=0.12 + 0.25 * kg, arm=mix_h('carry', 'give', kg),
                  far_arm=mix_h('carry', 'give', kg), basket=1 if u < stop + 0.6 else None, layer=44, seed=11)
        if u >= stop + 0.6:
            out += ground_basket(1262, GB, S_B * 0.85, stones=3, L=45)
    return out


S9 = scene('broke', start_v=V('broke') - 0.3, build=b_B(stage=1), dyn=d_broke, seed=7, speed=99999)
S9._cam = camk([(0.0, (1.0, 1150, 480)), (S9.L(T('running_e')) - 0.2, (1.0, 1150, 480)),
                (S9.L(T('running_e')) + 1.2, (1.0, 1000, 480))])
S9.post = WINTER


# ================================================================== S10 the road to the sea: winter to summer
def d_sea(u, S):
    tf, tj, ts = S.L(T('seafar')), S.L(T('journey')), S.L(T('summer_e'))
    out = season_items(u, tj, ts)
    k = min(1.0, max(0.0, (u - tf + 0.2) / 0.8))
    if k > 0:
        out += [('s', cut(smooth((-60, GC), (800, GC - 3), (1560, GC)), 1.0), 2.4, 1.0, 2)]
    span = ts + 0.6 - (tf - 0.2)
    walkers = [(M.oldman, dict(), 1.0, 11), (M.son, dict(), 1.0, 9), (M.grandson, dict(), 0.82, 10),
               (M.wife, dict(ladle=False), 1.0, 8), (M.child, dict(), 0.6, 12)]
    for i, (mk, kw, sc, sd) in enumerate(walkers):
        x = -120 - 130 * i + (1680 + 130 * 4) * min(1.0, max(0.0, (u - tf + 0.2) / span))
        if x < -80:
            continue
        xs = 1530 - 96 * i
        tip = x > xs
        if tip:
            x = xs
        tipped = tip and (u - tf + 0.2) / span * (1680 + 130 * 4) - 120 - 130 * i - xs > 110
        out += walk(u, mk, x, GC, 0.42 * sc, f=-1 if tipped else 1, period=0.9, amp=0.5, moving=not tip,
                    arm='carry', far_arm='carry', basket=(0 if tip else (2 if mk is not M.child else 1)),
                    layer=30 + i, seed=sd, **kw)
        if tip:
            for j in range(3):
                yy = GC + 10 + 90 * ((u * 1.3 + 0.3 * j + 0.2 * i) % 1.0)
                if yy < GC + 40:
                    out.append(('s', ell(xs + 70 + 14 * j, yy - 20, 3, 3), 1.6, 0.8, 40))
    return out


S10 = scene('sea', start_v=V('seafar') - 0.3, build=b_C(t0=0.0), dyn=d_sea, seed=13, speed=5000)
S10._cam = camk([(0.0, (1.0, 900, 520)), (S10.L(T('summer_e')) + 1.0, (1.0, 1020, 520))])


# ================================================================== S11 the Wise Old Man comes, and laughs
def d_river(u, S):
    tr, tc, tl = S.L(T('river')), S.L(T('came')), S.L(T('laughed'))
    out = []
    t0 = tr + 0.9
    if u > t0:
        x = ease(u, t0, tc, 120, WISEX) if u < tc else WISEX
        moving = t0 < u < tc
        look = 0.0
        if u > tc:
            look = snap(u, [(tc, 0.0), (tc + 0.3, -0.12), (tc + 0.8, -0.36), (tc + 1.3, -0.52)])
        shake = 0.0
        arm = 'fan_waist'
        if u > tl:
            k = ss((u - tl) / 0.4)
            arm = mix_h('fan_waist', 'fan_chest', k)
            shake = 5 * abs(math.sin((u - tl) * 9)) if u < tl + 1.2 else 0.0
            look = ease(u, tl, tl + 0.5, look, 0.0)
        out += walk(u, M.scholar, x, GB - shake, S_B, f=1, period=1.25, amp=0.5, moving=moving, tilt=look, arm=arm,
                    far_arm='side', hem_lift=moving, layer=40, seed=13)
    out += P_(u, M.oldman, OLDX, GB, S_B, f=-1, bow=0.12, arm='carry', far_arm='carry', basket=3, layer=44, seed=11)
    return out


def b_river_scene(sk, S):
    b_B(stage=2, pile=True)(sk, S)
    sk.speed = 3000
    b_river(sk, t0=S.L(T('river')) + 0.1)


S11 = scene('river', start_v=V('river') - 0.3, build=b_river_scene, dyn=d_river, seed=7, speed=3000)
S11._cam = camk([(0.0, (1.0, 300, 480)), (S11.L(T('river')) + 1.2, (1.0, 300, 480)), (S11.L(T('came')) + 0.2, (1.0, 940, 480))])
S11.post = WINTER


# ================================================================== S12 "How foolish you are."
def grass_tick(u, tremble=0.0):
    x0, x1, ly = LEDGE
    gx = x0 + 14 + 3 * (x1 - x0 - 28) / 6
    w = 6 * tremble * math.sin(u * 30)
    return [('s', quad((gx, ly + 2), (gx + 2 + w * 0.5, ly - 12), (gx - 3 + w, ly - 24)), 1.6, 1.0, 8),
            ('s', quad((gx + 5, ly + 2), (gx + 8 + w * 0.5, ly - 10), (gx + 12 + w, ly - 20)), 1.4, 1.0, 8)]


def d_fool(u, S):
    ty, tg = S.L(T('years')), S.L(T('grass'))
    arm, fa = 'fan_waist', -1.3
    if u > ty - 0.1:
        k = ss((u - ty + 0.1) / 0.5)
        arm, fa = mix_h('fan_waist', 'fan_point', k), -1.3 + 0.7 * k
    if u > tg - 0.2:
        k = ss((u - tg + 0.2) / 0.6)
        arm, fa = mix_h('fan_point', 'fan_up', k), -0.6 - 0.6 * k
    tr = 1.0 if tg + 0.2 < u < tg + 1.6 else 0.0
    out = grass_tick(u, tr)
    mouth = mouth_at(u, 'smile', [(0.2, S.L(T('grass_e')))])
    out += P_(u, M.scholar, WISEX, GB, S_B, f=1, arm=arm, far_arm='side', fan_ang=fa, mouth=mouth, layer=40, seed=13)
    out += P_(u, M.oldman, OLDX, GB, S_B, f=-1, bow=0.12, arm='carry', far_arm='carry', basket=3, layer=44, seed=11)
    # behind them the little boy trots past with his basket, in and out of frame
    tb = 0.6
    if u > tb:
        x = 1980 - 300 * (u - tb)
        if x > -100:
            out += walk(u, M.child, x, GB - 30, S_B * 0.5, f=-1, period=0.7, amp=0.7, arm='carry', far_arm='carry', basket=1,
                        layer=20, seed=12)
    return out


TWO = (1.75, 960, 560)
S12 = scene('fool', start_v=V('howfoolish') - 0.3, build=b_B(stage=2, pile=True), dyn=d_fool, seed=7, speed=99999)
S12._cam = camk([(0.0, TWO)])
S12.post = WINTER


# ================================================================== S13 The old man put down his basket.
def d_down(u, S):
    tp = S.L(T('putdown'))
    a, b = tp + 0.4, tp + 1.2
    out = []
    if u < b:
        k = ss((u - a) / (b - a)) if u > a else 0.0
        out += P_(u, M.oldman, OLDX, GB, S_B, f=-1, bow=0.12 + 0.55 * k, arm=mix_h('carry', 'basket_low', k),
                  far_arm=mix_h('carry', 'basket_low', k), basket=3, layer=44, seed=11)
    else:
        k = ss((u - b) / 0.7)
        out += ground_basket(OLDX - 82, GB, S_B * 0.85, stones=3, L=45, f=-1)
        out += P_(u, M.oldman, OLDX, GB, S_B, f=-1, bow=0.67 - 0.55 * k, arm=mix_h('basket_low', 'side', k),
                  far_arm=mix_h('basket_low', 'side', k), layer=44, seed=11)
    out += P_(u, M.child, OLDX - 190, GB, S_B * 0.6, f=1, tilt=-0.3, arm='carry', far_arm='carry', basket=1, mouth='flat',
              layer=46, seed=12)
    return out


S13 = scene('down', start_v=V('putdown') - 0.3, build=b_B(stage=2, pile=True), dyn=d_down, seed=7, speed=99999)
S13._cam = camk([(0.0, (2.0, 1100, 560)), (S13.L(T('putdown_e')) + 1.0, (2.1, 1100, 565))])
S13.post = WINTER


# ================================================================== S14 "We will go on and on."
CARRIERS = [(1060 - 140 * k * (1 - 0.03 * k), 0.62 * (0.92 ** k)) for k in range(16)]


def carriers(u, S, t_list, undraw=None, a=1.0):
    """the grey line of future carriers: outlines drawn stroke by stroke, each smaller than the last"""
    out = []
    for k, (x, s) in enumerate(CARRIERS):
        t0 = t_list[min(k, len(t_list) - 1)] + 0.18 * k
        if u < t0:
            continue
        sk = Sketch(40 + k, speed=2400)
        sk.on(12)
        sk.at(t0)
        from figs import place as _pl
        _pl(sk, M.carrier_line(i=k), x, GB - 56, s=S_B * s, f=-1)
        its = sk.items
        if undraw is not None:
            # un-draw: run the reveal backwards from undraw (last carrier first)
            ud = undraw + 0.12 * (len(CARRIERS) - 1 - k)
            if u > ud:
                tt = max(t0 - 0.01, (its[-1][-2] + its[-1][-1]) - (u - ud) * 1.6)
                out += at_time(its, tt)
                continue
        out += at_time(its, u)
    return out


def d_gone(u, S):
    tm, th, tt, to = S.L(T('mychildren')), S.L(T('theyhave')), S.L(T('theirs')), S.L(T('onandon'))
    out = []
    ko = ss((u - 0.2) / 0.6)
    out += P_(u, M.oldman, OLDX, GB, S_B, f=-1, bow=0.12, arm=mix_h('side', 'open', ko), far_arm='side', layer=44, seed=11,
              mouth=mouth_at(u, 'flat', [(0.1, S.L(T('onandon_e')))]))
    out += ground_basket(OLDX - 82, GB, S_B * 0.85, stones=3, L=45, f=-1)
    if u > tm:
        g = min(1.0, (u - tm) / 0.6)
        out.append(('w', ellpoly(1380, GB - 130, 150, 170, 30), (250, 236, 200), 0.45 * g, 30))
    out += P_(u, M.son, 1330, GB, S_B, f=-1, arm='carry', far_arm='carry', basket=2, layer=42, seed=9)
    out += P_(u, M.grandson, 1430, GB, S_B * 0.82, f=-1, arm='carry', far_arm='carry', basket=2, layer=41, seed=10)
    out += P_(u, M.scholar, WISEX, GB, S_B, f=1, arm='fan_waist', far_arm='side', layer=40, seed=13)
    out += carriers(u, S, [th, th, th + 0.4, tt, tt + 0.3, tt + 0.6, to, to + 0.2])
    return out


S14 = scene('gone', start_v=V('gone') - 0.3, build=b_B(stage=2, pile=True), dyn=d_gone, seed=7, speed=99999)
S14._cam = camk([(0.0, (0.95, 1050, 480)), (S14.L(T('theyhave')), (0.95, 1050, 480)),
                 (S14.L(T('onandon_e')), (0.95, 700, 480)), (S14.L(T('onandon_e')) + 0.9, (0.95, 940, 480))])
S14.post = WINTER


# ================================================================== S15 "But the mountain will not grow."
def spirit_peep(u, a=1.0):
    """the spirit behind its rock: two dot eyes and the pointed cap only"""
    rx, ry = ROCK
    return M.spirit_items(rx - 6, fb_y(rx) - 34, s=0.9, L=6, a=a)


def d_grow(u, S):
    tn, tw = S.L(T('notgrow')), S.L(T('why'))
    k = ss((u - tn + 0.1) / 0.6) if u > tn - 0.1 else 0.0
    hand = mix_h('side', 'palmup', k)
    if u > tw:
        hand = mix_h('palmup', (132, -268), ss((u - tw) / 0.5))
    out = carriers(u, S, [-99])
    out = [(it[0], it[1], it[2], it[3] * 0.6, it[4]) if it[0] == 's' else it for it in out]
    out += P_(u, M.oldman, OLDX, GB, S_B, f=-1, bow=0.12, arm=hand, far_arm='side', layer=44, seed=11)
    out += ground_basket(OLDX - 82, GB, S_B * 0.85, stones=3, L=45, f=-1)
    out += P_(u, M.scholar, WISEX, GB, S_B, f=1, arm='fan_waist', far_arm='side', layer=40, seed=13)
    if u > tn + 0.6:
        out += spirit_peep(u)
    return out


S15 = scene('grow', start_v=V('notgrow') - 0.3, build=b_B(stage=2, pile=True), dyn=d_grow, seed=7, speed=99999)
S15._cam = camk([(0.0, TWO)])
S15.post = WINTER
_tg = S15.L(T('notgrow'))
S15.texts = [card('But the mountain', _tg + 0.2, size=92, x=760, y=150, dur=0.9),
             card('will not grow.', _tg + 0.9, size=92, x=760, y=254, dur=0.8)]


# ================================================================== S16 The Wise Old Man had no answer.
def d_none(u, S):
    tn = S.L(T('noanswer'))
    te = S.L(T('noanswer_e'))
    out = carriers(u, S, [-99], undraw=te + 0.8)
    out = [(it[0], it[1], it[2], it[3] * 0.6, it[4]) if it[0] == 's' else it for it in out]
    mouth = snap(u, [(0.0, 'flat'), (tn + 0.3, 'open'), (tn + 0.8, 'flat')])
    kf = ss((u - tn - 0.4) / 1.2) if u > tn + 0.4 else 0.0
    look = snap(u, [(0.0, 0.0), (te - 0.4, -0.45), (te + 0.3, 0.1), (te + 0.9, 0.22)])
    leave = te + 1.8
    if u < leave:
        out += P_(u, M.scholar, WISEX, GB, S_B, f=1, arm=mix_h('fan_waist', 'side', kf), far_arm='side', fan_ang=-1.3 + 1.0 * kf,
                  mouth=mouth, tilt=look, layer=40, seed=13)
    else:
        x = WISEX - 70 * (u - leave)
        back = leave + 1.6 < u < leave + 2.3
        out += walk(u, M.scholar, x, GB, S_B, f=1 if back else -1, moving=not back, period=1.3, amp=0.45, arm='side',
                    far_arm='side', fan_ang=0.2, layer=40, seed=13)
    # the boy walks past him carrying one stone, and grins up
    tb = te - 0.6
    if u > tb:
        x = 1150 - 160 * (u - tb)
        if x > 200:
            out += walk(u, M.child, x, GB, S_B * 0.6, f=-1, period=0.7, amp=0.6, tilt=-0.25, arm='carry', far_arm='carry', basket=1,
                        layer=46, seed=12)
    return out


S16 = scene('none', start_v=V('noanswer') - 0.3, build=b_B(stage=2, pile=True), dyn=d_none, seed=7, speed=99999)
S16._cam = camk([(0.0, (2.0, 760, 560)), (S16.L(T('noanswer_e')) + 1.8, (2.0, 760, 560)),
                 (S16.L(T('noanswer_e')) + 4.5, (1.8, 600, 560))])
S16.post = WINTER


# ================================================================== S17 the spirit of the mountain hears, and is afraid
def d_spirit(u, S):
    ts, tsp, ta, tn = S.L(T('someone')), S.L(T('spirit')), S.L(T('afraid')), S.L(T('never'))
    rx, ry = ROCK
    out = []
    # it comes out from behind the rock, whole
    if u < ts + 0.4:
        x = rx - 6
        y = fb_y(rx) - 23
    else:
        x = ease(u, ts + 0.4, ts + 1.4, rx - 6, rx - 120)
        y = fb_y(x) + 4
    eyes = 'wide' if u > ta - 0.1 else 'dot'
    look = 0.0 if u < tsp else -0.6
    jump = tn + 0.9
    if u < jump:
        out += M.spirit_items(x, y, s=1.1, eyes=eyes, look=look, L=6 if u < ts + 0.4 else 20)
    else:
        # a jump (snap), a turn, and a scramble up the slope on all fours, out of the top of the frame
        if u < jump + 0.25:
            out += M.spirit_items(x, y - 36, s=1.1, eyes='wide', arms_up=1.0, L=20)
        else:
            d = (u - jump - 0.25) * 260
            sx = x + d * 0.62
            sy = fb_y(sx) + 6
            out += M.spirit_items(sx, sy, s=1.1, f=1, eyes='wide', crawl=1.0, L=20)
    # another stone drops from the slope, and the work goes on below (baskets off to the left)
    if u > tn + 0.5:
        yy = min(GB, 560 + 0.5 * 1800 * (u - tn - 0.5) ** 2)
        out += stone_item(NOTCH_X + 120, yy)
    x = 1120 - 90 * u
    out += walk(u, M.grandson, x, GB, S_B * 0.82, f=-1, arm='carry', far_arm='carry', basket=2, layer=41, seed=10)
    out += walk(u, M.oldman, x + 180, GB, S_B, f=-1, bow=0.12, arm='carry', far_arm='carry', basket=3, layer=44, seed=11)
    return out


S17 = scene('spirit', start_v=V('someone') - 0.3, build=b_B(stage=3, pile=True), dyn=d_spirit, seed=7, speed=99999)
_tj = S17.L(T('never')) + 1.2
S17._cam = camk([(0.0, (1.55, 1380, 520)), (_tj, (1.55, 1420, 500)), (_tj + 1.3, (1.55, 1700, 140))])
S17.post = WINTER


# ================================================================== S18 Heaven; then the giants (a clean cut at the sentence end)
def d_heaven(u, S):
    th = S.L(T('hurried'))
    out = heaven_light(u, None)
    x, y = 1270, 800
    if u > th + 0.2:
        up = min(1.0, (u - th - 0.2) / 0.4)
        arms = 1.0 if u < th + 2.2 else 0.0
        out += M.spirit_items(x, y - 10 * up, s=1.1, eyes='wide', arms_up=arms, L=6, look=0.5)
        if u > th + 2.2:          # it points down at the mountain: the near hand low
            out += []
    return out


S18 = scene('heaven', start_v=V('hurried') - 0.3, build=b_D(), dyn=d_heaven, seed=17, speed=99999)
S18._cam = camk([(0.0, (1.0, 960, 540)), (S18.L(T('hurried_e')), (1.06, 1000, 520))])
S18.post = CLOUDL


def night_post(out, u, cam, S=None):
    return grad_post((60, 74, 128), (96, 110, 160), 0.62, 0.48, glows=[(230, 650, 110)], wglow=0.9)(out, u, cam)


G1 = dict(x=1290, s=1.42, m=1)
G2 = dict(x=2040, s=1.3, m=2)


def giants_items(u, S):
    tg, tl, tc = S.L(T('giants')), S.L(T('lifted')), S.L(T('carried'))
    out = []
    for i, G in enumerate((G1, G2)):
        k_draw = min(1.0, max(0.0, (u - tg - 0.2 - 0.4 * i) / 1.6))
        kl = ss((u - tl - 0.3 * i) / 1.6) if u > tl else 0.0
        kc = (u - tc - 0.2 * i) / 4.0 if u > tc else 0.0
        kc = max(0.0, min(1.2, kc))
        gx, gy, gs = G['x'], GA, G['s']
        base_c = ((M1[0][0] + 1910) / 2, GA) if i == 0 else ((M2[0][0] + M2[-1][0]) / 2, GA)
        # lift: the mountain slides up onto the back, a little smaller, whole
        sc = 1.0 - 0.42 * kl
        dx = (gx - base_c[0]) * kl
        dy = (-520 * gs) * kl
        # carry: one walks out of the right edge, one into the distance
        if i == 1:
            gsc, mx, my = 1.0, 3200 * kc, 0.0
        else:
            q = min(1.0, kc)
            gsc = 1.0 - 0.82 * q
            mx, my = -200 * q, -120 * q
        if k_draw > 0:
            step = (u - tc) * 2.2 if kc > 0 else 0.0
            out += [it[:1] + (it[1],) + it[2:] for it in M.giant_items(gx + mx, gy + my, s=gs * gsc, bend=0.6 * kl,
                                                                         reach=kl, step=step, L=3 + i, a=0.6, k=k_draw)]
        cx, cy = base_c
        its = mountain_items(G['m'], dx=dx, dy=dy, sc=sc, about=(cx, cy))
        if kc > 0:
            # the load moves with its giant: shrink both about the giant's feet, then shift
            feet = np.array([gx, gy], float)
            its = [(it[0], (np.asarray(it[1], float) - feet) * gsc + feet + (mx, my)) + tuple(it[2:]) for it in its]
        out += its
    return out


def d_giants(u, S):
    out = giants_items(u, S)
    tc = S.L(T('carried'))
    if u > tc + 3.0:
        k = min(1.0, (u - tc - 3.0) / 1.0)
        rng = np.random.default_rng(7)
        pts = [(rng.uniform(700, 2700), rng.uniform(-500, 300), rng.uniform(0.8, 1.6)) for _ in range(18)]
        for (x, y, s_) in pts[: int(len(pts) * k)]:
            out.append(('s', seg((x - 7 * s_, y), (x + 7 * s_, y)), 1.8, 0.8, 2))
            out.append(('s', seg((x, y - 7 * s_), (x, y + 7 * s_)), 1.8, 0.8, 2))
    return out


S18b = scene('giants', start_v=V('heaven') - 0.25, build=b_A(mountains=False, season='night'), dyn=d_giants, seed=5,
             speed=99999)
S18b._cam = camk([(0.0, (0.42, 1250, 190)), (S18b.L(T('carried_e')) + 3.0, (0.4, 1250, 200))])
S18b.post = night_post


# ================================================================== S19 dawn: the mountains are gone
def d_dawn(u, S):
    out = []
    k = min(1.0, u / 2.5)
    out += [it for it in M.giant_items(2460 + 60 * k, 616, s=0.1, step=u * 2, L=2, a=0.5, k=1.0)]
    out.append(('f', np.array([(2300, 618), (2700, 618), (2700, 700), (2300, 700)], float), 1.0, 3))
    return out


S19 = scene('dawn', start_v=hold_v('carried') + 1.5, build=b_A(mountains=False, season='dawn', roadway=True), dyn=d_dawn,
            seed=5, speed=99999)
S19._cam = camk([(0.0, (0.62, 1300, 420))])
S19.post = DAWN


# ================================================================== S20 Next morning, the old man opened his door.
def door_open_items(k, L=11):
    d0, d1, dt = DOOR
    out = []
    if k <= 0:
        return out
    hole = rect(d0, dt, d1, GA)
    out += [('f', hole, 1.0, L), ('w', hole, (70, 64, 60), 0.6, L)]
    leaf = np.array([(d0, dt), (d0 - 40 * k, dt + 8), (d0 - 40 * k, GA + 6), (d0, GA)], float)
    out += [('f', leaf, 1.0, L + 1), ('w', leaf, (150, 112, 72), 0.6, L + 1), ('s', np.vstack([leaf, leaf[:1]]), 2.2, 1.0, L + 1)]
    return out


def d_next(u, S):
    tn, to, tr = S.L(T('nextmorning')), S.L(T('opened')), S.L(T('road2'))
    out = door_open_items(ss((u - to + 0.2) / 0.5) if u > to - 0.2 else 0.0)
    out += dawn_family(u, S, to, tr)
    return out


def dawn_family(u, S, to, tr):
    out = []
    if u > to + 0.3:
        x = ease(u, to + 0.3, to + 1.5, 440, 600)
        look = snap(u, [(to + 1.6, -0.5), (to + 2.6, -0.3), (to + 3.2, 0.0)])
        kd = ss((u - tr - 0.3) / 0.8) if u > tr + 0.3 else 0.0
        if kd < 1.0:
            out += walk(u, M.oldman, x, road_y(x), S_A * 1.1, f=1, moving=u < to + 1.5, bow=0.12 + 0.5 * kd, tilt=look,
                        arm=mix_h('carry', 'basket_low', kd), far_arm=mix_h('carry', 'basket_low', kd), basket=0, layer=44, seed=11)
        else:
            k2 = ss((u - tr - 1.1) / 0.6)
            out += ground_basket(x + 74, road_y(x + 74), S_A * 1.0, stones=0, L=45)
            out += P_(u, M.oldman, x, road_y(x), S_A * 1.1, f=1, bow=0.62 - 0.5 * k2, arm=mix_h('basket_low', 'side', k2),
                      far_arm=mix_h('basket_low', 'side', k2), layer=44, seed=11)
    for j, (mk, kw, sc, xx) in enumerate(((M.wife, dict(ladle=False, arm='side'), 1.0, 446), (M.son, dict(arm='side'), 1.0, 400),
                                           (M.grandson, dict(arm='side'), 0.82, 350))):
        t_ = tr + 0.4 + 0.7 * j
        if u > t_:
            out += P_(u, mk, xx, GA, S_A * 1.1 * sc, f=1, far_arm='side', layer=40 - j, seed=8 + j, **kw)
    return out


S20 = scene('next', start_v=V('nextmorning') - 0.3, build=b_A(mountains=False, season='dawn', roadway=True), dyn=d_next,
            seed=5, speed=99999)
S20._cam = camk([(0.0, (1.5, 560, 600)), (S20.L(T('road2')) + 0.2, (1.6, 560, 600)),
                 (S20.L(T('road2_e')) + 1.0, (1.0, 1150, 560))])
S20.post = DAWN


# ================================================================== S21-22 the road; He had begun.
def d_road(u, S):
    out = []
    xo = 780
    out += ground_basket(xo + 60, road_y(xo + 60), S_A * 1.0, stones=0, L=45)
    shake = 0.0
    tns = S.L(T('notstop')) if 'notstop' in TIMES else 1e9
    if tns + 1.6 < u < tns + 2.0:
        shake = 4 * abs(math.sin((u - tns - 1.6) * 16))
    tw = S.L(T('notstop_e')) + 2.2
    if u < tw:
        out += P_(u, M.oldman, xo, road_y(xo) - shake, S_A * 1.1, f=1, bow=0.12, arm='side', far_arm='side', layer=44, seed=11)
    else:
        x = xo + 60 * (u - tw)
        out += walk(u, M.oldman, x, road_y(x), S_A * 1.1, f=1, bow=0.12, arm='side', far_arm='side', layer=44, seed=11)
    return out


def d_right(u, S):
    return d_road(u, S)


S21 = scene('right', start_v=V('right') - 0.3, build=b_A(mountains=False, season='dawn', roadway=True), dyn=d_right, seed=5,
            speed=99999)
S21._cam = camk([(0.0, (0.62, 1300, 420))])
S21.post = DAWN


def d_begun(u, S):
    tnf, tb, tns = S.L(T('neverfeared')), S.L(T('begun')), S.L(T('notstop'))
    out = d_road(u, S)
    tw = S.L(T('notstop_e')) + 2.2
    # the little boy runs out past the old man onto the road
    xb = ease(u, tnf, tnf + 1.6, 470, 960)
    if u > tnf:
        if u < tns:
            out += walk(u, M.child, xb, road_y(xb), S_A * 1.1 * 0.6, f=1, period=0.6, amp=0.7, moving=u < tnf + 1.6,
                        arm='side', far_arm='side', layer=46, seed=12)
            out += ground_basket(xb + 40, road_y(xb + 40), S_A * 0.7, L=45) if u > tnf + 1.6 else []
        elif u < tw:
            # he picks up the small basket, looks about for a stone, finds none, and puts it on his head like a hat
            k1 = ss((u - tns) / 0.4)
            if u < tns + 0.5:
                out += P_(u, M.child, xb, road_y(xb), S_A * 1.1 * 0.6, f=1, bow=0.5 * k1, arm=mix_h('side', 'basket_low', k1),
                          far_arm='side', layer=46, seed=12)
                out += ground_basket(xb + 40, road_y(xb + 40), S_A * 0.7, L=45)
            elif u < tns + 1.4:
                f = snap(u, [(tns + 0.5, 1), (tns + 0.9, -1), (tns + 1.2, 1)])
                out += P_(u, M.child, xb, road_y(xb), S_A * 1.1 * 0.6, f=f, arm='carry', far_arm='carry', basket=0, mouth='flat',
                          layer=46, seed=12)
            else:
                out += P_(u, M.child, xb, road_y(xb), S_A * 1.1 * 0.6, f=1, arm='side', far_arm='side', basket_on_head=True,
                          layer=46, seed=12)
        else:
            x = xb + 80 * (u - tw)
            out += walk(u, M.child, x, road_y(x), S_A * 1.1 * 0.6, f=1, period=0.6, amp=0.6, arm='side', far_arm='side',
                        basket_on_head=True, layer=46, seed=12)
    # the grandson, the son and the wife walk out to stand with him
    for j, (mk, kw, sc, x1) in enumerate(((M.grandson, dict(), 0.82, 850), (M.son, dict(), 1.0, 700),
                                          (M.wife, dict(ladle=False), 1.0, 640))):
        t0 = tnf + 0.6 + 0.5 * j
        if u < t0:
            continue
        if u < tw + 0.3 * j:
            x = ease(u, t0, t0 + 2.0, 470, x1)
            out += walk(u, mk, x, road_y(x), S_A * 1.1 * sc, f=1, moving=u < t0 + 2.0, arm='side', far_arm='side', layer=42 - j,
                        seed=10 - j, **kw)
        else:
            x = x1 + 60 * (u - tw - 0.3 * j)
            out += walk(u, mk, x, road_y(x), S_A * 1.1 * sc, f=1, arm='side', far_arm='side', layer=42 - j, seed=10 - j, **kw)
    return out


S22 = scene('begun', start_v=V('neverfeared') - 0.3, build=b_A(mountains=False, season='dawn', roadway=True), dyn=d_begun,
            seed=5, speed=99999)
S22._cam = camk([(0.0, (0.62, 1300, 420)), (S22.L(T('notstop_e')) + 1.0, (1.15, 880, 560))])
S22.post = DAWN
S22.texts = [card('He had begun.', S22.L(T('begun')) + 0.1, size=100, x=1180, y=190, dur=1.0)]


# ================================================================== S23 end card
S23 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=29)
S23.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S23.L(T('subscribe')) + 0.55, dur=1.0)]

SCENES.sort(key=lambda s: s.start)
