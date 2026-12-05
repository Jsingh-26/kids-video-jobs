"""Wisdom Tales: Which Brother Would You Save? (the Yaksha's questions, Mahabharata). 16:9, 24 fps, pen line + soft wash.
Machinery from the earlier Wisdom Tales; the five brothers, the crane, the mothers and Dharma in figs_yk.py."""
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
# Which Brother Would You Save? (Wisdom Tales). Everything above this line is the shared machinery of the earlier
# Wisdom Tales films. Shot numbers follow /mnt/project-files/wisdom-tales/yaksha/story-plan.md section 5.
# ##################################################################################################################
import figs_yk as Y
from figs_yk import (OCHRE, RUST, REDBROWN, GREEN, LAKE, SKY_NOON, APRICOT, PEACH, DUSKBLUE, STRAW, OLIVE, PALEGOLD,
                     SCALE)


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


def line_only(items, a=0.5):
    """a figure drawn without colour: grey line only, no fills, no washes"""
    return [(it[0], it[1], it[2] * 0.8, a, it[-1]) for it in items if it[0] == 's']


def pre_items(sk, i0):
    sk.items[i0:] = [it[:-2] + (-50.0, it[-1]) for it in sk.items[i0:]]


def shift_items(items, dx, dy):
    return [(it[0], np.asarray(it[1], float) + np.array([dx, dy])) + tuple(it[2:]) for it in items]


# ================================================================== location B: the lake (one wide drawing)
S_BASE = 0.75                     # brother scale on the lake
FAR_Y = 470                       # the far bank
BANK_Y = 560                      # the back edge of the near bank, under the forest
PATH_X = 300                      # the path comes out between two trunks here


def shore(s):
    """the water's edge: a long diagonal from the back of the lake (s=0) to the front (s=1); water to its right"""
    return (700 + 1000 * s, 560 + 230 * s)


def shore_x(y):
    return 700 + 1000 * (y - 560) / 230


SPOT = {'nakula': 0.14, 'sahadeva': 0.32, 'arjuna': 0.5, 'bhima': 0.68, 'yud': 0.86}
ORDER = ('nakula', 'sahadeva', 'arjuna', 'bhima')
STONE = (1960, 792)               # the crane's stone, two steps out in the water
CRANE_S = 0.52
LAKE_MID = (1760, 610)            # the voice's rings start here


def head_spot(who):
    x, y = shore(SPOT[who])
    return x - 40, y


def yud_spot():
    x, y = shore(SPOT['yud'])
    return x - 26, y


def bank_items_static():
    pass


def b_lake(pre=True, t0=0.0, fast=1.0, wash_t=None):
    """the lake: forest edge and the path at the left, the near bank sweeping across the foreground, the long
    diagonal shore, the water to the right, reeds, the crane's flat stone, the low far bank and one leaning tree.
    Ground and water lines first, then the trees, then the stone (figures and the crane come later)."""
    def b(sk, S):
        i0 = len(sk.items)
        sk.speed = 1700.0 * fast
        sk.on(4)
        sk.at(t0)
        # ground line of the near bank (the back edge, under the forest) and the shore
        sk.add(smooth((-700, BANK_Y + 6), (300, BANK_Y), (700, 560)), w=2.6, dur=0.5 / fast)
        sk.add(np.array([shore(0), shore(1.0), (2960, 1080), (4800, 1500)]), w=2.8, dur=0.6 / fast)
        # the back of the lake curving round to the far bank, then the far bank
        sk.add(smooth((700, 560), (800, 520), (920, 486), (1080, FAR_Y)), w=2.2, dur=0.3 / fast)
        sk.add(smooth((1080, FAR_Y), (2200, FAR_Y - 4), (3800, FAR_Y + 2)), w=2.0, a=0.8, dur=0.5 / fast)
        # washes: bank straw, water lake blue-green
        sk.on(0)
        bank = np.array([(-900, BANK_Y + 6), (700, 560)] + [shore(1.0)] + [(4800, 1500), (-900, 1500)])
        sk.wash(bank, STRAW, 0.55, dur=0.8 / fast)
        water = np.array([(1080, FAR_Y), (4800, FAR_Y), (4800, 1500), shore(1.0), shore(0), (800, 520), (920, 486)])
        if wash_t is not None:
            sk.at(wash_t)
        sk.wash(water, LAKE, 0.6, dur=1.2 / fast)
        sk.wash(np.array([(1080, FAR_Y), (4800, FAR_Y), (4800, 560), (900, 560)]), (110, 160, 160), 0.18, dur=1.0 / fast)
        sk.on(4)
        # ripple strokes under the water line
        rng = np.random.default_rng(4)
        for k in range(18):
            y = FAR_Y + 30 + k * 22
            x0 = max(shore_x(y) + 40, 1000) + rng.uniform(0, 600)
            x1 = x0 + rng.uniform(50, 110)
            if y < 900:
                sk.add(smooth((x0, y), ((x0 + x1) / 2, y - 3), (x1, y)), w=1.4, a=0.55, dur=0.05 / fast, adv=0.5)
        # grass ticks along the bank
        for k in range(46):
            x = -500 + k * 62 + rng.uniform(-20, 20)
            y = BANK_Y + 30 + rng.uniform(0, 380)
            if x > shore_x(y) - 30:
                continue
            for d in (-6, 0, 7):
                sk.add(np.array([(x + d, y), (x + d * 1.6 + 2, y - 12 - abs(d))]), w=1.3, a=0.55, dur=0.02 / fast, adv=0.3)
        # the forest edge behind the bank: the two path trunks, and more trunks into the left
        for (x, h, wd) in ((PATH_X - 80, 420, 22), (PATH_X + 80, 440, 24), (-120, 400, 20), (40, 380, 18), (560, 360, 18),
                           (720, 330, 16)):
            yb = BANK_Y + 4
            P = np.array([(x - wd / 2, yb), (x - wd / 2 + 3, yb - h), (x + wd / 2 - 3, yb - h), (x + wd / 2, yb)])
            sk.occ(P)
            sk.add(seg((x - wd / 2, yb), (x - wd / 2 + 3, yb - h)), w=2.4, dur=0.12 / fast, adv=0.6)
            sk.add(seg((x + wd / 2, yb), (x + wd / 2 - 3, yb - h)), w=2.4, dur=0.12 / fast, adv=0.6)
            sk.wash(P, (150, 120, 84), 0.5, dur=0.4 / fast)
            crown = cloud_outline([(x - 70, yb - h + 10, 70), (x, yb - h - 30, 86), (x + 72, yb - h + 6, 68)], (x, yb - h))
            sk.occ(crown)
            sk.add(crown, w=2.2, dur=0.3 / fast, adv=0.6)
            sk.wash(crown, OLIVE, 0.62, dur=0.6 / fast)
        # the path: two soft lines between the trunks, running down onto the bank
        sk.add(smooth((PATH_X - 40, BANK_Y + 4), (PATH_X - 60, BANK_Y + 40), (PATH_X - 20, BANK_Y + 90)), w=1.4, a=0.5,
               dur=0.1 / fast)
        sk.add(smooth((PATH_X + 40, BANK_Y + 4), (PATH_X + 50, BANK_Y + 40), (PATH_X + 110, BANK_Y + 90)), w=1.4, a=0.5,
               dur=0.1 / fast)
        # reeds where the bank meets the water, at the back
        for j in range(5):
            x, y = shore(0.0 + 0.008 * j)
            sk.add(smooth((x, y), (x + 4 + 3 * j, y - 60 - 12 * (j % 3)), (x + 10 + 2 * j, y - 110 - 14 * (j % 2))),
                   w=1.8, dur=0.05 / fast, adv=0.6)
        # far bank trees (ticks) and the leaning tree at the far right
        for k in range(16):
            x = 1120 + k * 150 + rng.uniform(-30, 30)
            h = rng.uniform(30, 60)
            sk.add(np.array([(x, FAR_Y), (x, FAR_Y - h)]), w=1.4, a=0.6, dur=0.03 / fast, adv=0.4)
            sk.add(ell(x, FAR_Y - h - 12, 16, 14), w=1.3, a=0.6, dur=0.04 / fast, adv=0.4)
        lean = smooth((2800, FAR_Y + 4), (2740, FAR_Y - 120), (2630, FAR_Y - 220), (2500, FAR_Y - 270))
        sk.add(lean, w=3.0, dur=0.3 / fast)
        cr = cloud_outline([(2460, FAR_Y - 290, 70), (2540, FAR_Y - 320, 80), (2380, FAR_Y - 260, 56)], (2460, FAR_Y - 290))
        sk.occ(cr)
        sk.add(cr, w=2.2, dur=0.3 / fast)
        sk.wash(cr, OLIVE, 0.6, dur=0.5 / fast)
        # the crane's flat stone (always before the crane)
        sk.on(6)
        St = ellpoly(STONE[0], STONE[1], 64, 14, 30)
        sk.occ(St)
        sk.add(np.vstack([St, St[:1]]), w=2.4, dur=0.2 / fast)
        sk.wash(St, (150, 150, 140), 0.55, dur=0.4 / fast)
        sk.add(smooth((STONE[0] - 80, STONE[1] + 18), (STONE[0], STONE[1] + 22), (STONE[0] + 84, STONE[1] + 16)), w=1.3,
               a=0.5, dur=0.1 / fast)
        if pre:
            pre_items(sk, i0)
    return b


def light_items(lt, sun=True):
    """sky and sun for the light: 0 noon (hot pale yellow, sun high right), 1 afternoon (apricot, sun lower at the
    left, long soft shadows), 2 dusk (peach low, soft blue above, the water darker, no sun)"""
    out = []
    sky = np.array([(-900, -600), (4800, -600), (4800, FAR_Y), (1080, FAR_Y), (700, 560), (-900, BANK_Y + 6)])
    if lt <= 1:
        col = tuple(a + (b - a) * lt for a, b in zip(SKY_NOON, APRICOT))
        out.append(('w', sky, col, 0.42 + 0.06 * lt, 1))
    else:
        k = min(1.0, lt - 1)
        out.append(('w', sky, APRICOT, 0.48 * (1 - k), 1)) if k < 0.999 else None
        # dusk: a soft gradient, peach low over the far bank, soft blue above (bands overlap so no edge shows)
        for j in range(6):
            yb = 120 + 70 * j
            out.append(('w', np.array([(-900, yb), (4800, yb), (4800, FAR_Y + 4), (1080, FAR_Y + 4), (700, 562),
                                       (-900, BANK_Y + 8)]), (240, 160, 112), 0.16 * k, 1))
            yt = 380 - 70 * j
            out.append(('w', np.array([(-900, -600), (4800, -600), (4800, yt), (-900, yt)]), (140, 166, 206), 0.15 * k, 1))
        water = np.array([(1080, FAR_Y), (4800, FAR_Y), (4800, 1500), shore(1.0), shore(0), (800, 520)])
        out.append(('w', water, (70, 96, 130), 0.3 * k, 1))
        out.append(('w', np.array([(-900, BANK_Y), (700, 560), shore(1.0), (4800, 1500), (-900, 1500)]), (150, 130, 150),
                    0.16 * k, 1))
    if sun and lt < 1.9:
        k = min(1.0, lt)
        sx, sy = 1900 + (150 - 1900) * k, 130 + (300 - 130) * k
        out += sun_items(sx, sy, r=58, a=max(0.0, 1 - max(0, lt - 1) * 1.1), L=2, rays=lt < 0.5)
    if lt >= 0.6 and lt <= 2.0:
        # long soft afternoon shadows across the bank (to the right, away from the low sun)
        a = min(1, (lt - 0.6) / 0.4) * (1 - max(0, lt - 1.3) / 0.7)
        for (x, h) in ((PATH_X - 80, 420), (PATH_X + 80, 440), (560, 360)):
            P = np.array([(x, BANK_Y + 4), (x + 30, BANK_Y + 4), (x + 30 + h * 1.4, BANK_Y + 90), (x + h * 1.4, BANK_Y + 90)])
            out.append(('w', P, (150, 140, 170), 0.12 * a, 2))
    return out


def rings(u, t0, n=3, dur=2.4, rmax=420, a=0.7, center=LAKE_MID, L=7):
    """the voice: soft ripple rings spreading from the middle of the lake toward the bank"""
    out = []
    for j in range(n):
        tt = u - t0 - j * 0.35
        if tt < 0 or tt > dur:
            continue
        k = tt / dur
        r = 30 + rmax * k
        P = arc(center[0], center[1], r, r * 0.16, 0, 360, 64)
        P = P[P[:, 0] > shore_x(np.clip(P[:, 1], 300, 1300)).min() - 2000]
        P = P[[shore_x(y) + 10 < x for x, y in P]]
        if len(P) > 2:
            out.append(('s', P, 2.0, min(1.0, a * 1.25) * (1 - k) * (1 - 0.25 * j), L))
    return out


def ring_wide(u, t0, dur=3.0, a=0.8):
    """one wide ring from the stone across the whole lake to the bank (shot 19)"""
    tt = u - t0
    if tt < 0 or tt > dur:
        return []
    k = tt / dur
    r = 40 + 1100 * k
    P = arc(STONE[0], STONE[1], r, r * 0.17, 0, 360, 90)
    P = P[[shore_x(y) + 6 < x for x, y in P]]
    return [('s', P, 2.0, a * (1 - 0.6 * k), 7)] if len(P) > 2 else []


# ------------------------------------------------------------------ figures on the lake
def stand(u, who, x, y, f=1, arm=None, walk=False, eyes='open', mouth='flat', brow='soft', tilt=0.0, bow=0.0, layer=40,
          t_rev=None, s=None, period=1.2, prop=True, speed=2600):
    st, lift, bob = gait(u, period, 0.55) if walk else (0.0, (0.0, 0.0), 0.0)
    s = (s or S_BASE) * SCALE[who]
    F = Y.brother(who, arm=arm, stride=st, lift=lift, eyes=eyes, mouth=mouth, brow=brow, prop=prop)
    return dynfig(u, t_rev, F, x, y + bob * s, layer=layer, seed=50 + len(who), s=s, f=f, tilt=tilt, bow=bow, speed=speed)


def kneel_at(u, who, x, y, arm='knees', f=1, eyes='open', mouth='flat', brow='soft', tilt=0.0, bow=0.0, layer=40,
             t_rev=None, s=None):
    s = (s or S_BASE) * SCALE[who]
    F = Y.kneel(who, arm=arm, eyes=eyes, mouth=mouth, brow=brow)
    return dynfig(u, t_rev, F, x, y, layer=layer, seed=60 + len(who), s=s, f=f, tilt=tilt, bow=bow, waist=-90,
                  pivot=(8, -90), neck=(10, -205))


def drink_spot(who):
    """where a brother kneels to drink: just inland of his place on the shore, so his cupped hands reach the water"""
    x, y = shore(SPOT[who])
    return x - 74 * SCALE[who], y + 4


def sleep_at(u, who, layer=None, s=None, eyes='closed', sit=0.0):
    """the sleeping pose: laid on the bank, head toward the water, an arm folded up under the head, eyes closed"""
    s = (s or S_BASE) * SCALE[who]
    hx, hy = head_spot(who)
    F = Y.sleeper(who, eyes=eyes)
    L = layer if layer is not None else 30 + 2 * ORDER.index(who) if who in ORDER else 30
    c = np.array([hx - 330 * s, hy - 30 * s])
    it = dynfig(u, None, F, c[0], c[1], layer=L, seed=70 + len(who), s=s, f=-1, bow=-0.12)
    return rot_items(it, c, math.pi / 2 - 0.04)


def walk_path(u, t0, p0, p1, speed=230):
    """position along a straight walk from p0 to p1 at speed px/s, from time t0; and whether still walking"""
    d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    k = min(1.0, max(0.0, (u - t0) * speed / max(1, d)))
    return (p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k), (t0 <= u and k < 1.0)


PATH_OUT = (PATH_X, BANK_Y + 16)


def crane(u, f=-1, look=0.0, tilt=0.0, leg_up=False, head_up=0.0, t_rev=None, step=0.0, dur=0.8):
    k = 1.0 if t_rev is None else min(1.0, max(0.0, (u - t_rev) / dur))
    if k <= 0:
        return []
    return Y.crane_items(STONE[0] - 10 + step, STONE[1] - 4, CRANE_S, f=f, look=look, tilt=tilt, leg_up=leg_up,
                         head_up=head_up, L=46, k=k)


def card(txt, t0, size=100, x=960, y=200, dur=1.6, t_out=None):
    return dict(txt=txt, size=size, x=x, y=y, t0=t0, dur=dur, t_out=t_out, bold=True, knock=True)


# home framings on the lake
CAM_WIDE = (1.0, 1100, 560)
_yx, _yy = yud_spot()
CAM_TWO = (1.55, 1742, 616)            # Yudhishthira at the left third, the crane at the right third


def light_of(sc, u):
    return sc.light(u) if callable(sc.light) else sc.light


def lake_scene(name, start, dyn, light=1.0, cam=CAM_WIDE, build=None, seed=17, speed=99999, sun=True):
    def d(u, S):
        return light_items(light_of(S, u), sun=sun) + dyn(u, S)
    sc = scene(name, start_v=start, build=build or b_lake(), dyn=d, seed=seed, speed=speed, cam=cam)
    sc.light = light
    return sc


def sleepers(u, which=ORDER, eyes='closed'):
    out = []
    for w in which:
        out += sleep_at(u, w, eyes=eyes)
    return out


def props_down(u, which):
    """the bow and the mace laid on the grass beside Arjuna and Bhima"""
    out = []
    if 'arjuna' in which:
        hx, hy = head_spot('arjuna')
        P = smooth((hx - 250, hy + 22), (hx - 160, hy + 8), (hx - 60, hy + 22))
        out += [('s', P, 2.6, 1.0, 37), ('s', np.array([(hx - 250, hy + 22), (hx - 60, hy + 22)]), 1.1, 0.7, 37)]
    if 'bhima' in which:
        hx, hy = head_spot('bhima')
        a, b = np.array([hx - 200, hy + 30]), np.array([hx - 70, hy + 22])
        d = (b - a) / np.linalg.norm(b - a)
        n = np.array([-d[1], d[0]])
        P = np.array([a + n * 5, b + n * 6, b - n * 6, a - n * 5])
        H_ = ellpoly(b[0] + 14, b[1] - 2, 19, 19, 24)
        out += [('f', P, 1.0, 39), ('w', P, Y.WOOD, 0.7, 39), ('s', np.vstack([P, P[:1]]), 2.0, 1.0, 39),
                ('f', H_, 1.0, 39), ('w', H_, (120, 100, 80), 0.75, 39), ('s', ell(b[0] + 14, b[1] - 2, 19, 19), 2.4, 1.0, 39)]
    return out


# ================================================================== S1 hook: the lake in afternoon light, drawn fast
def d_hook(u, S):
    tf, tc = S.L(T('fifth')), S.L(T('choose'))
    out = []
    for i, w in enumerate(ORDER):
        if u > 0.9 + 0.25 * i:
            out += sleep_at(u, w)
    out += props_down(u, ('arjuna', 'bhima') if u > 1.9 else ())
    out += crane(u, t_rev=tf, dur=0.9)
    if u > tf + 0.3:
        x, y = yud_spot()
        k = min(1.0, (u - tf - 0.3) / 0.9)
        out += stand(u, 'yud', x, y, f=-1 if u > tc + 0.2 else 1, t_rev=tf + 0.3)
    return out


S1 = lake_scene('hook', V('hook') - 0.3, d_hook, light=1.0, build=b_lake(pre=False, t0=0.0, fast=3.2), seed=3)
_t1 = lambda k: S1.L(T(k))
S1._cam = camk([(0.0, (0.98, 1180, 580)), (_t1('choose_e') + 2.0, (1.1, 1330, 610))])
# title over the hook's hold (Gemini, Empty Boat round 1: the title card was missing; Angulimala's layout)
_tt = S1.L(GAPS[0][0]) - 0.05
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=110, t0=_tt + 0.1, dur=0.7, knock=True),
            dict(txt='Which Brother Would You Save?', size=104, bold=True, x=960, y=222, t0=_tt + 0.35, dur=1.3,
                 knock=True)]


# ================================================================== location A: the forest camp
GA = 770
ROW_A = {'yud': 560, 'bhima': 720, 'arjuna': 900, 'nakula': 1060, 'sahadeva': 1210}
SEAT_A = {'yud': (560, GA), 'bhima': (750, GA), 'arjuna': (960, GA - 40), 'nakula': (1120, GA), 'sahadeva': (1260, GA)}
ROCK = (960, GA)


def b_camp(sk, S):
    sk.on(4)
    sk.at(0.0)
    sk.add(smooth((-400, GA + 4), (960, GA - 2), (2300, GA + 4)), w=2.8, dur=0.6)
    sk.on(0)
    sk.wash(np.array([(-400, GA), (2300, GA), (2300, 1400), (-400, 1400)]), STRAW, 0.55, dur=0.8)
    sk.on(4)
    for (x, h, wd) in ((180, 560, 26), (380, 600, 28), (1560, 590, 28), (1760, 540, 24)):
        P = np.array([(x - wd / 2, GA), (x - wd / 2 + 4, GA - h), (x + wd / 2 - 4, GA - h), (x + wd / 2, GA)])
        sk.occ(P)
        sk.add(seg((x - wd / 2, GA), (x - wd / 2 + 4, GA - h)), w=2.6, dur=0.3)
        sk.add(seg((x + wd / 2, GA), (x + wd / 2 - 4, GA - h)), w=2.6, dur=0.3)
        sk.wash(P, (150, 120, 84), 0.5, dur=0.4)
        crown = cloud_outline([(x - 90, GA - h + 10, 86), (x, GA - h - 40, 104), (x + 92, GA - h + 4, 84)], (x, GA - h))
        sk.occ(crown)
        sk.add(crown, w=2.4, dur=0.5)
        sk.wash(crown, OLIVE, 0.6, dur=0.6)
    # the low flat rock, then the dead fire as a ring of stones
    sk.on(6)
    R = smooth((ROCK[0] - 110, GA), (ROCK[0] - 100, GA - 44), (ROCK[0] - 30, GA - 58), (ROCK[0] + 70, GA - 52),
               (ROCK[0] + 116, GA - 30), (ROCK[0] + 120, GA))
    sk.occ(np.vstack([R, R[:1]]))
    sk.add(R, w=2.6, dur=0.4)
    sk.wash(np.vstack([R, R[:1]]), (170, 160, 140), 0.55, dur=0.5)
    for j in range(7):
        x = 1330 + j * 26
        sk.add(ell(x, GA - 6 - 4 * math.sin(j), 12, 8), w=2.0, dur=0.05)
    sk.add(np.array([(1360, GA - 14), (1420, GA - 26)]), w=2.0, a=0.7, dur=0.05)
    sk.add(np.array([(1380, GA - 26), (1430, GA - 12)]), w=2.0, a=0.7, dur=0.05)
    # grass ticks
    rng = np.random.default_rng(9)
    sk.on(4)
    for k in range(40):
        x = -300 + k * 62 + rng.uniform(-20, 20)
        y = GA + 30 + rng.uniform(0, 160)
        for d in (-6, 0, 7):
            sk.add(np.array([(x + d, y), (x + d * 1.6 + 2, y - 12 - abs(d))]), w=1.3, a=0.5, dur=0.02, adv=0.3)


def camp_sky(u, S, hot=0.0, bright=0.0):
    sky = np.array([(-900, -600), (3000, -600), (3000, GA), (-900, GA)])
    out = [('w', sky, SKY_NOON, 0.4 + 0.12 * hot, 1)]
    out += sun_items(1240, 150, r=62, a=1.0, L=2, k=min(1.0, max(0.0, (u - 1.2) / 0.8)) if S.name == 'camp' else 1.0)
    if bright > 0:
        out.append(('w', ellpoly(1240, 150, 150, 150, 30), (250, 230, 150), 0.5 * bright, 2))
    return out


def d_camp(u, S):
    tk = S.L(T('kingdom'))
    out = camp_sky(u, S)
    for i, w in enumerate(('yud', 'bhima', 'arjuna', 'nakula', 'sahadeva')):
        out += stand(u, w, ROW_A[w], GA, f=1, t_rev=1.5 + 0.22 * i, s=0.86, speed=6000)
    # the crown above Yudhishthira: drawn in thin grey line, then undrawn stroke by stroke
    if tk < u < tk + 2.6:
        k = min(1.0, (u - tk) / 0.8) if u < tk + 1.6 else max(0.0, 1 - (u - tk - 1.6) / 0.8)
        pts = [(-40, 0), (-44, -26), (-24, -12), (-12, -44), (0, -14), (14, -50), (26, -14), (40, -44), (48, -12), (50, 0)]
        P = np.array([(ROW_A['yud'] + 12 + px * 0.9, GA - 395 + py * 0.9) for px, py in pts])
        Q = cut(np.vstack([P, P[:1]]), k)
        if len(Q) > 1:
            out.append(('s', Q, 2.2, 0.5, 60))
    return out


# ================================================================== S2 the forest camp: five princes in exile
def _b2(sk, S):
    b_camp(sk, S)
    sk.squeeze(0, 0.0, 1.8)      # the place draws in under two seconds, so the five are there for "lost their kingdom"


S2 = scene('camp', start_v=V('longago') - 0.4, build=_b2, dyn=d_camp, seed=19, speed=4200)
_t2 = lambda k: S2.L(T(k))
S2._cam = camk([(0.0, (1.0, 960, 520)), (_t2('kingdom'), (1.25, 700, 560)), (_t2('exile_e') + 0.3, (1.25, 1100, 560))])


# ================================================================== S3 no water; one of them goes ahead
def d_nowater(u, S):
    tb, ta = S.L(T('burning')), S.L(T('ahead'))
    out = camp_sky(u, S, hot=1.0, bright=max(0.0, 1 - abs(u - tb - 0.6) / 0.6))
    # seated, heads low
    for w in ('bhima', 'arjuna', 'sahadeva'):
        x, y = SEAT_A[w]
        look = u > ta + 0.6
        out += kneel_at(u, w, x, y, f=1, s=0.86, tilt=(-0.05 if look else 0.25), eyes='open' if look else 'down')
    # Yudhishthira tips the empty gourd: nothing comes out
    x, y = SEAT_A['yud']
    tip = ss(min(1, max(0, (u - tb - 1.0) / 0.6))) * (1 - ss(min(1, max(0, (u - tb - 2.6) / 0.6))))
    arm = 'gourd' if tb + 0.8 < u < tb + 3.2 else 'knees'
    out += dynfig(u, None, Y.kneel('yud', arm=arm, eyes='down' if u < ta + 0.6 else 'open'), x, y, layer=40, seed=61,
                  s=0.86, f=1, tilt=0.2 if u < ta + 0.6 else -0.05, waist=-90, pivot=(8, -90), neck=(10, -205))
    if arm == 'gourd':
        hx, hy = Y.ARM_HANDS['gourd']
        out += Y.gourd_items(x + (hx + 30) * 0.86, y + (hy + 58 + 10) * 0.86, 0.86, L=48, tip=tip)
        if tip > 0.9:
            gx_, gy_ = x + (hx + 30) * 0.86 + 20, y + (hy + 58 + 50) * 0.86
            out.append(('s', np.array([(gx_, gy_), (gx_ + 2, gy_ + 10)]), 1.6, 0.8, 49))
    # Nakula: sitting, then stands (snap) and walks out to the right between the trees
    if u < ta + 0.3:
        x, y = SEAT_A['nakula']
        out += kneel_at(u, 'nakula', x, y, f=1, s=0.86, tilt=0.25, eyes='down')
    else:
        p, walking = walk_path(u, ta + 0.6, (SEAT_A['nakula'][0], GA), (2200, GA), speed=260)
        out += stand(u, 'nakula', p[0], p[1], f=1, walk=walking, s=0.86, layer=44)
    return out


S3 = scene('nowater', start_v=V('burning') - 0.3, build=b_camp, dyn=d_nowater, seed=19, speed=99999)
S3._build = (lambda sk, S: (b_camp(sk, S), pre_items(sk, 0)))
_t3 = lambda k: S3.L(T(k))
S3._cam = camk([(0.0, (1.0, 960, 520)), (_t3('ahead'), (1.0, 960, 520)), (_t3('ahead_e') + 1.0, (1.08, 1160, 520))])


# ================================================================== S4 Nakula finds the lake: noon, drawn stroke by stroke
def d_lake4(u, S):
    tn, tb, tv, tm, ta = S.L(T('nakula')), S.L(T('bent')), S.L(T('voice')), S.L(T('mine')), S.L(T('answer'))
    out = []
    out += crane(u, t_rev=S.crane_t, dur=0.8, look=0.0, tilt=0.0 if u < tv + 0.3 else 0.2, f=-1)
    dx, dy = drink_spot('nakula')
    # out of the path, stops at the sight, then hurries down the bank; kneels on "bent to drink"
    t_out = S.path_t
    stop = (PATH_X + 60, BANK_Y + 30)
    if t_out < u < tb:
        if u < t_out + 0.9:
            p, walking = walk_path(u, t_out, (PATH_X - 40, BANK_Y + 12), stop, speed=150)
            out += stand(u, 'nakula', p[0], p[1], walk=walking)
        else:
            sp = math.hypot(dx - 30 - stop[0], dy - stop[1]) / max(0.5, tb - t_out - 1.2)
            p, walking = walk_path(u, t_out + 1.15, stop, (dx - 30, dy), speed=sp)
            out += stand(u, 'nakula', p[0], p[1], walk=walking, period=0.62, tilt=0.12)
    elif u >= tb:
        arm = 'cup' if u < tv + 0.2 else 'cupup'
        out += kneel_at(u, 'nakula', dx, dy, arm=arm, bow=0.32 if arm == 'cup' else 0.24)
    for t_ in (tv, tm, ta):
        out += rings(u, t_, n=3 if t_ == tv else 2, rmax=420 if t_ == tv else 300)
    return out


def _b4(sk, S):
    b_lake(pre=False, t0=0.0, fast=3.0, wash_t=S.L(T('nakula')) + 0.5)(sk, S)
    ends = [it[-2] + it[-1] for it in sk.items]
    S.crane_t = max(ends) + 0.05
    S.path_t = 1.3


S4 = lake_scene('lake4', V('nakula') - 0.6, d_lake4, light=0.0, build=_b4, seed=23, speed=99999)
_t4 = lambda k: S4.L(T(k))
S4.crane_t, S4.path_t = 2.2, 1.3
S4._cam = camk([(0.0, (1.0, 860, 540)), (_t4('bent') - 0.4, (1.0, 1000, 560)), (_t4('bent') + 0.8, (1.0, 1260, 600))])


# ================================================================== S5 a white crane; he drinks and falls still
def d_crane5(u, S):
    tl, tc, td, tf = S.L(T('lookedup')), S.L(T('crane')), S.L(T('drank')), S.L(T('fell'))
    out = []
    dx, dy = drink_spot('nakula')
    if u < tf:
        tilt = snap(u, [(0, 0.0), (tl, -0.3), (tl + 0.45, -0.12), (tl + 0.9, -0.22), (tc, -0.08)])
        if u < td:
            out += kneel_at(u, 'nakula', dx, dy, arm='cupup', tilt=tilt, bow=0.18)
        else:
            k = ss(min(1, (u - td) / 0.5))
            arm = 'cup' if u < td + 0.5 else 'drink'
            out += kneel_at(u, 'nakula', dx, dy, arm=arm, bow=0.3 - 0.3 * k)
            if u > td + 0.4:
                out.append(('s', smooth((dx + 120, dy - 2), (dx + 140, dy + 2), (dx + 160, dy - 2)), 1.4, 0.6, 9))
    else:
        out += sleep_at(u, 'nakula')
    out += crane(u, leg_up=(tc - 0.3 < u < tf + 0.4), tilt=(0.18 if tl < u < tf else 0.0))
    if u < tf:
        out += rings(u, -1.2, n=2, rmax=260, a=0.4)
    return out


S5 = lake_scene('crane5', V('lookedup') - 0.3, d_crane5, light=0.0, seed=23)
S5._cam = camk([(0.0, (1.0, 1365, 640))])


# ================================================================== S6 one by one, three more brothers came
def arrival(u, who, t0, look_t, drink_t, fall_t, period=1.1, speed=300, setdown=None):
    """a brother comes out of the path, walks down past the ones lying there, stops and looks, (sets down his prop),
    kneels, drinks, and snaps to the sleeping pose"""
    out = []
    if u < t0:
        return out
    dx, dy = drink_spot(who)
    stop = (dx - 60, dy - 4)
    if u < look_t:
        p, walking = walk_path(u, t0, PATH_OUT, stop, speed=speed)
        out += stand(u, who, p[0], p[1], walk=walking, period=period, layer=46)
    elif u < drink_t:
        # stops beside the one before him and looks down at him, then at the water
        lk = -0.0 if u < look_t + 0.15 else (0.38 if u < (look_t + drink_t) / 2 else -0.05)
        arm = None
        prop = True
        if setdown is not None and u > (look_t + drink_t) / 2:
            prop, arm = False, 'side'
        out += stand(u, who, stop[0], stop[1], tilt=lk, layer=46, arm=arm, prop=prop)
    elif u < fall_t:
        arm = 'cup' if u < drink_t + 0.45 else 'drink'
        out += kneel_at(u, who, dx, dy, arm=arm, bow=0.3 if arm == 'cup' else 0.0, layer=46)
    else:
        out += sleep_at(u, who)
    return out


def d_more(u, S):
    to, ts, th, td = S.L(T('onebyone')), S.L(T('eachsaw')), S.L(T('eachheard')), S.L(T('eachdrank'))
    tend = S.L(T('last')) - 0.4            # all three asleep before "Last came the eldest"
    out = sleepers(u, ('nakula',))
    # Sahadeva on the sentences themselves
    out += arrival(u, 'sahadeva', to + 0.6, ts + 0.3, td, td + 1.1)
    # Arjuna and Bhima: the same four beats, quicker, under the tail and the hold
    a0 = td + 0.4
    span = (tend - a0) / 2
    out += arrival(u, 'arjuna', a0, a0 + span * 0.52, a0 + span * 0.72, a0 + span * 0.92, speed=420, period=0.9,
                   setdown=True)
    b0 = a0 + span
    out += arrival(u, 'bhima', b0, b0 + span * 0.52, b0 + span * 0.72, b0 + span * 0.92, speed=440, period=0.9,
                   setdown=True)
    downs = []
    if u > a0 + span * 0.62:
        downs.append('arjuna')
    if u > b0 + span * 0.62:
        downs.append('bhima')
    out += props_down(u, downs)
    for t_ in (th, a0 + span * 0.55, b0 + span * 0.55):
        out += rings(u, t_, n=2, rmax=320, a=0.6)
    crane_tilt = 0.18 if (th < u < th + 1.5) else 0.0
    out += crane(u, tilt=crane_tilt)
    return out


S6 = lake_scene('more', V('onebyone') - 0.4, d_more, seed=23)
_t6 = lambda k: S6.L(T(k))
S6.light = lambda u: min(1.0, max(0.0, (u - 0.5) / max(1.0, _t6('last') - 1.5)))
S6._cam = camk([(0.0, (1.0, 1100, 590))])


# ================================================================== S7 last came the eldest; he does not drink
def d_eldest(u, S):
    tl, tt, tn = S.L(T('last')), S.L(T('throat')), S.L(T('notdrink'))
    out = sleepers(u) + props_down(u, ('arjuna', 'bhima'))
    x1, y1 = yud_spot()
    kx, ky = x1 + 16, y1 + 2
    if u < tt:
        # out of the path, stops dead at the top of the bank, then walks slowly down along the row
        if u < tl + 1.4:
            p, walking = walk_path(u, tl - 0.2, PATH_OUT, (PATH_X + 90, BANK_Y + 34), speed=120)
            out += stand(u, 'yud', p[0], p[1], walk=walking, period=1.5)
        else:
            p, walking = walk_path(u, tl + 1.4, (PATH_X + 90, BANK_Y + 34), (kx - 40, ky), speed=(kx - PATH_X - 130) / max(0.6, tt - tl - 1.5))
            # looks down at each sleeper as he passes
            near = min(abs(p[0] - head_spot(w)[0] + 120) for w in ORDER)
            out += stand(u, 'yud', p[0], p[1], walk=walking, period=1.5, tilt=0.3 if near < 80 else 0.08)
    elif u < tn + 0.9:
        arm = 'cup' if u < tn else 'cupup'
        out += kneel_at(u, 'yud', kx, ky, arm=arm, bow=0.3 if u < tn else 0.22)
    elif u < tn + 1.5:
        out += kneel_at(u, 'yud', kx, ky, arm='knees', bow=0.05)
    else:
        out += stand(u, 'yud', x1, y1, f=1)
    out += rings(u, tt + 0.3, n=3, rmax=380, a=0.6)
    out += crane(u, tilt=0.15 if u > tt + 0.3 else 0.0)
    return out


S7 = lake_scene('eldest', V('last') - 0.5, d_eldest, seed=23)
_t7 = lambda k: S7.L(T(k))
S7._cam = camk([(0.0, (1.15, 640, 600)), (_t7('throat'), (1.2, 1350, 660)), (_t7('notdrink_e') + 0.5, (1.2, 1600, 660))])


# ================================================================== the two-shot (shots 8, 12, 14, 17, 19, 21)
def two_shot_base(u, kneel_by_nakula=False):
    return sleepers(u) + props_down(u, ('arjuna', 'bhima'))


def yud_stand(u, arm=None, tilt=0.0, bow=0.0, f=1, eyes='open', brow='soft', x=None, y=None, layer=48):
    x0, y0 = yud_spot()
    return stand(u, 'yud', x if x is not None else x0, y if y is not None else y0, f=f, arm=arm, tilt=tilt, bow=bow,
                 eyes=eyes, brow=brow, layer=layer)


# S8 "Ask," he said.
def d_ask(u, S):
    ta = S.L(T('ask'))
    out = two_shot_base(u)
    out += yud_stand(u, tilt=0.0, bow=0.0)
    out += crane(u, head_up=-0.6 if ta + 0.3 < u < ta + 1.1 else 0.0, tilt=0.25 if ta + 0.3 < u < ta + 1.1 else 0.0)
    return out


S8 = lake_scene('ask', V('ask') - 0.4, d_ask, cam=CAM_TWO, seed=23)


# ================================================================== S9 paper insert: faster than the wind? The mind.
def b_paper(sk, S):
    pass


def d_wind(u, S):
    tw, tm = S.L(T('wind')), S.L(T('mind'))
    out = []
    for j in range(3):
        k = min(1.0, max(0.0, (u - tw - 0.2 - 0.25 * j) / 0.9))
        y = 380 + 130 * j
        P = smooth((180, y + 40), (600, y - 30), (1000, y + 20), (1400, y - 40), (1760, y))
        if k > 0:
            out.append(('s', cut(P, k), 2.6, 0.9, 10))
    # four small leaves carried on the wind
    for j in range(4):
        tt = u - tw - 0.4 - 0.2 * j
        if tt > 0:
            x = 220 + min(1300, 260 * tt) + 90 * j
            y = 430 + 120 * (j % 3) + 18 * math.sin(tt * 3 + j)
            L_ = np.array([(x - 18, y), (x, y - 9), (x + 18, y), (x, y + 9), (x - 18, y)])
            out += [('w', L_, OLIVE, 0.75, 12), ('s', L_, 1.8, 1.0, 13), ('s', np.array([(x - 18, y), (x + 18, y)]), 1.0, 0.6, 13)]
    # the mind: one thin line, edge to edge in two frames, and a tiny far-off palace at its end
    if u > tm:
        k = min(1.0, (u - tm) / (2 / 24))
        out.append(('s', np.array([(0, 560), (0 + 1920 * k, 556)]), 1.6, 1.0, 14))
        if u > tm + 0.3:
            out += palace_items(1690, 600, 0.9, k=min(1.0, (u - tm - 0.3) / 1.0))
    return out


def palace_items(x, y, s=1.0, k=1.0, a=0.5, L=20):
    """a tiny far-off palace in grey line: a dome and a gate (the kingdom he has not stopped thinking of)"""
    lines = [smooth((x - 90 * s, y), (x + 90 * s, y)), np.array([(x - 70 * s, y), (x - 70 * s, y - 60 * s),
                                                                (x + 70 * s, y - 60 * s), (x + 70 * s, y)]),
             arc(x, y - 60 * s, 48 * s, 46 * s, 180, 360, 24), np.array([(x, y - 106 * s), (x, y - 126 * s)]),
             arc(x, y - 22 * s, 16 * s, 22 * s, 180, 360, 12), np.array([(x - 16 * s, y - 22 * s), (x - 16 * s, y)]),
             np.array([(x + 16 * s, y - 22 * s), (x + 16 * s, y)])]
    n = len(lines)
    out = []
    for i, P in enumerate(lines):
        kk = min(1.0, max(0.0, k * n - i))
        if kk > 0:
            Q = cut(P, kk)
            if len(Q) > 1:
                out.append(('s', Q, 2.0, a, L))
    return out


S9 = scene('wind', start_v=V('wind') - 0.3, build=b_paper, dyn=d_wind, seed=29, cam=(1.0, 960, 540))


# ================================================================== S10 more numerous than grass? Our worries.
def d_grass(u, S):
    tg, tw = S.L(T('grass')), S.L(T('worries'))
    out = sleepers(u) + props_down(u, ('arjuna', 'bhima'))
    x0, y0 = yud_spot()
    rng = np.random.default_rng(31)
    n = int(max(0, min(60, (u - tg - 0.1) * 40)))
    for j in range(n):
        x = x0 - 260 + j * 9 + rng.uniform(-3, 3)
        y = y0 + 8 + rng.uniform(-6, 10)
        if x < shore_x(y) - 4:
            out.append(('s', np.array([(x, y), (x + rng.uniform(-3, 4), y - rng.uniform(14, 26))]), 1.4, 0.75, 49))
    out += yud_stand(u, brow='stern' if u > tw + 0.2 else 'soft', tilt=0.05) + crane(u)
    return out


S10 = lake_scene('grass', V('grass') - 0.3, d_grass, seed=23)
_t10 = lambda k: S10.L(T(k))
_yx10, _yy10 = yud_spot()
S10._cam = camk([(0.0, (2.3, _yx10 + 20, _yy10 - 60)), (_t10('worries') - 0.4, (2.3, _yx10 + 20, _yy10 - 60)),
                 (_t10('worries') + 0.8, (2.3, _yx10 + 20, _yy10 - 170))])


# ================================================================== S11 heavier than the earth? A mother.
def woman_items(u, x, y, s=1.0, k=1.0, a=0.5, L=20, child=False):
    """the woman in thin grey line only, drawn stroke by stroke (k: how much)"""
    it = dynfig(u, None, Y.woman(arm='down' if child else 'side'), x, y, layer=L, seed=33, s=s, f=1)
    lines = line_only(it, a)
    n = max(1, int(len(lines) * min(1.0, k)))
    out = lines[:n] if k < 1 else lines
    if child and k >= 1:
        cit = dynfig(u, None, Y.child(), x + 92 * s, y, layer=L + 1, seed=34, s=s * 0.5, f=-1)
        out += [(c[0], c[1], c[2] * 0.85, 0.85, c[-1]) for c in cit if c[0] == 's']
        out += [c for c in cit if c[0] == 'w' and tuple(c[2]) == tuple(OCHRE)]
    return out


def d_earth(u, S):
    te, tm = S.L(T('earth')), S.L(T('mother'))
    out = []
    k = min(1.0, max(0.0, (u - te - 0.1) / 1.0))
    P = arc(960, 1700, 1100, 900, 232, 308, 80)
    if k > 0:
        out.append(('s', cut(P, k), 2.6, 1.0, 10))
    if k >= 1:
        out.append(('s', np.array([(760, 840), (762, 790)]), 2.0, 1.0, 10))
        out.append(('s', ell(762, 770, 22, 24), 1.8, 1.0, 10))
        out.append(('s', smooth((1120, 830), (1170, 790), (1230, 826)), 2.0, 1.0, 10))
    if u > tm:
        kk = min(1.0, (u - tm) / 1.2)
        out += woman_items(u, 930, 820, s=1.5, k=kk, a=0.55, child=kk >= 1)
    return out


S11 = scene('earth', start_v=V('earth') - 0.3, build=b_paper, dyn=d_earth, seed=29)
S11._cam = camk([(0.0, (1.0, 960, 540)), (S11.L(T('mother_e')) + 0.8, (1.12, 960, 560))])


# ================================================================== S12-13 the wonder; he looks along the row
def footprints(u, t0, k_all=1.0):
    """four separate lines of small paired ticks, each from the path down to a brother's place at the water, each
    passing close beside the one who lay there before"""
    out = []
    for i, w in enumerate(ORDER):
        dx, dy = drink_spot(w)
        p0, p1 = np.array(PATH_OUT, float) + np.array([40, 16 + 4 * i]), np.array([dx - 70, dy - 2])
        d = np.linalg.norm(p1 - p0)
        n = int(d / 46)
        kk = min(1.0, max(0.0, (u - t0 - 0.5 * i) / 1.2)) * k_all
        for j in range(int(n * kk)):
            q = p0 + (p1 - p0) * (j + 0.5) / n
            side = 7 if j % 2 else -7
            out.append(('s', np.array([(q[0] - 5, q[1] + side), (q[0] + 5, q[1] + side - 1)]), 1.6, 0.6, 8))
    return out


def d_wonder(u, S):
    tw, te = S.L(T('wonder')), S.L(T('everyday'))
    out = two_shot_base(u)
    out += yud_stand(u, f=-1 if u > tw + 1.6 else 1, tilt=0.12 if u > tw + 1.6 else 0.0)
    step = 34 * ss(min(1, max(0, (u - tw - 0.2) / 0.8)))
    out += crane(u, step=-step, tilt=0.22 if u > tw + 0.6 else 0.0)
    out += rings(u, tw + 0.3, n=3, rmax=520, dur=3.4, a=0.55)
    if u > te - 0.4:
        out += footprints(u, te, 1.0)
    return out


S12 = lake_scene('wonder', V('wonder') - 0.3, d_wonder, seed=23)
_t12 = lambda k: S12.L(T(k))
_ROWC = (1060, 650)
S12._cam = camk([(0.0, CAM_TWO), (_t12('wonder') + 1.6, CAM_TWO), (_t12('everyday'), (1.45, 1340, 680)),
                 (_t12('asif') - 0.3, (1.45, 900, 630)), (_t12('asif') + 0.6, (1.0, 1150, 590))])
S12.texts = [card('As if we never will.', _t12('asif') + 0.4, size=92, x=960, y=200, dur=1.6)]
S12.dim = None


# ================================================================== S14 "You have answered well." "Choose one brother."
def d_answered(u, S):
    ta, tc = S.L(T('answered')), S.L(T('chooseone'))
    out = two_shot_base(u)
    arm = 'staffdown' if u > tc + 0.3 else None
    out += yud_stand(u, arm=arm, bow=0.06 if u > tc + 0.3 else 0.0)
    out += crane(u, head_up=0.8 * ss(min(1, max(0, (u - 0.2) / 0.6))))
    out += rings(u, ta, n=2, rmax=340, a=0.6) + rings(u, tc, n=2, rmax=340, a=0.6)
    return out


S14 = lake_scene('answered', V('answered') - 0.3, d_answered, cam=CAM_TWO, seed=23)


# ================================================================== S15 Bhima, strong as an army. Arjuna, the finest archer.
def spears(u, t0, t1, x0, x1, y, a=0.45):
    out = []
    k = min(1.0, max(0.0, (u - t0) / 0.8)) if u < t1 else max(0.0, 1 - (u - t1) / 0.8)
    n = int(10 * k)
    for j in range(n):
        x = x0 + (x1 - x0) * j / 9
        out.append(('s', np.array([(x, y), (x, y - 40)]), 1.8, a, 12))
        out.append(('s', np.array([(x - 7, y - 36), (x, y - 56), (x + 7, y - 36)]), 1.8, a, 12))
    return out


def d_needed(u, S):
    tl, tb, ta, tn = S.L(T('lookedat')), S.L(T('bhima')), S.L(T('arjuna')), S.L(T('needed'))
    out = two_shot_base(u) + crane(u)
    out += yud_stand(u, f=-1, tilt=0.35)
    if tb < u < ta + 0.2:
        out += spears(u, tb + 0.2, ta - 0.6, 380, 900, FAR_Y + 20)
    if ta < u < ta + 1.2:
        k = (u - ta - 0.2) / 0.8
        if 0 < k < 1:
            x = 300 + 1500 * k
            out.append(('s', np.array([(x, 300), (x + 120, 296)]), 1.6, 0.8, 12))
            out.append(('s', np.array([(x + 110, 290), (x + 124, 296), (x + 110, 302)]), 1.4, 0.8, 12))
    if u > tn:
        out += palace_items(1500, FAR_Y + 2, 0.8, k=min(1.0, (u - tn) / 1.2), a=0.42, L=3)
    return out


S15 = lake_scene('needed', V('lookedat') - 0.3, d_needed, seed=23)
_t15 = lambda k: S15.L(T(k))
_bx, _by = head_spot('bhima')
_ax, _ay = head_spot('arjuna')
S15._cam = camk([(0.0, (1.5, _bx - 60, _by - 60)), (_t15('bhima') + 0.4, (1.7, _bx - 120, _by - 50)),
                 (_t15('arjuna'), (1.7, _ax - 120, _ay - 60)), (_t15('needed'), (1.15, 1100, 600))])


# ================================================================== S16 "Let Nakula live," he said.
def d_letnak(u, S):
    tl = S.L(T('letnak'))
    out = two_shot_base(u) + crane(u)
    kx, ky = KNEEL_NAK                       # kneeling in front of Nakula, a hand on his shoulder
    x0, y0 = yud_spot()
    t_turn, t_walk = tl - 1.9, tl - 1.7
    if u < t_turn:
        out += yud_stand(u, f=-1, tilt=0.35)
    elif u < tl + 0.15:
        # three slow steps along the front of the row to the far end (never across a sleeper)
        way = [(x0, y0), (1000, 724), (kx + 10, ky)]
        d1 = math.hypot(way[1][0] - way[0][0], way[1][1] - way[0][1])
        d2 = math.hypot(way[2][0] - way[1][0], way[2][1] - way[1][1])
        sp = (d1 + d2) / max(0.6, tl + 0.05 - t_walk)
        dd = max(0.0, (u - t_walk) * sp)
        if dd < d1:
            p = (way[0][0] + (way[1][0] - way[0][0]) * dd / d1, way[0][1] + (way[1][1] - way[0][1]) * dd / d1)
        else:
            k = min(1.0, (dd - d1) / d2)
            p = (way[1][0] + (way[2][0] - way[1][0]) * k, way[1][1] + (way[2][1] - way[1][1]) * k)
        walking = dd < d1 + d2
        out += stand(u, 'yud', p[0], p[1], f=-1, walk=walking, period=1.4, layer=41)
    else:
        out += kneel_at(u, 'yud', kx, ky, arm='shoulder', f=1, bow=0.2, layer=41)
    k = max(0.0, 1 - max(0.0, u - tl) / 1.2)
    out += palace_items(1500, FAR_Y + 2, 0.8, k=k, a=0.42, L=3)
    return out


S16 = lake_scene('letnak', V('letnak') - 1.8, d_letnak, seed=23)
_t16 = lambda k: S16.L(T(k))
_nx, _ny = head_spot('nakula')
S16._cam = camk([(0.0, (1.15, 1100, 600)), (_t16('letnak') + 0.2, (1.35, _nx - 120, _ny - 40))])
S16.texts = [card('Let Nakula live.', _t16('letnak') + 0.5, size=92, x=960, y=200, dur=1.4)]


# ================================================================== S17 "Nakula? Not the strong one? Not the archer?"
KNEEL_NAK = (640, 662)


def yud_kneel_nak(u, look_up=False):
    return kneel_at(u, 'yud', KNEEL_NAK[0], KNEEL_NAK[1], arm='shoulder' if not look_up else 'knees', f=1,
                    bow=0.2 if not look_up else 0.0, tilt=-0.15 if look_up else 0.0, layer=41)


def d_nakq(u, S):
    tq, ts, ta = S.L(T('nakq')), S.L(T('strong')), S.L(T('archer'))
    out = two_shot_base(u) + yud_kneel_nak(u, look_up=True)
    tilt = snap(u, [(0, 0.0), (tq, 0.45)])
    look = 0.0
    if u > ts:
        tilt = 0.25
    if u > ta:
        tilt = 0.1
    out += crane(u, tilt=tilt)
    for t_ in (tq, ts, ta):
        out += rings(u, t_, n=1, rmax=200, dur=1.4, a=0.6)
    return out


S17 = lake_scene('nakq', V('nakq') - 0.3, d_nakq, seed=23)
S17._cam = camk([(0.0, (0.95, 1360, 600))])


# ================================================================== S18 two queens; each keeps one
def thread(u, t0, p0, p1, a=0.5):
    k = min(1.0, max(0.0, (u - t0) / 1.0))
    if k <= 0:
        return []
    P = smooth(p0, ((p0[0] + p1[0]) / 2 + 20, (p0[1] + p1[1]) / 2), p1)
    return [('s', cut(P, k), 1.4, a, 20)]


WL = (1000, 420)                 # the two women, in the sky above the far bank
WR = (1380, 420)


def d_queens(u, S):
    tq, ts, to, te = S.L(T('queens')), S.L(T('stillhas')), S.L(T('other')), S.L(T('each'))
    out = two_shot_base(u) + crane(u, tilt=0.15)
    nx, ny = head_spot('nakula')
    sx, sy = KNEEL_NAK
    if u < tq - 0.2:
        out += yud_kneel_nak(u, look_up=True)
    else:
        bright = 0.0 if u < ts + 0.4 else min(1.0, (u - ts - 0.4) / 0.8)
        out += stand(u, 'yud', sx, sy, f=1, layer=41)
        if bright > 0:
            out.append(('w', ellpoly(sx + 4, sy - 120, 46, 70, 20), OCHRE, 0.25 * bright, 29))
    if u > to + 0.4:
        bright = min(1.0, (u - to - 0.4) / 0.8)
        out.append(('w', ellpoly(nx - 140, ny + 4, 120, 30, 20), GREEN, 0.3 * bright, 31))
    if u > tq + 0.4:
        k = min(1.0, (u - tq - 0.4) / 1.2)
        out += woman_items(u, WL[0], WL[1], s=0.9, k=k, a=0.5, L=3)
        k2 = min(1.0, max(0.0, (u - tq - 0.8) / 1.2))
        if k2 > 0:
            out += woman_items(u, WR[0], WR[1], s=0.9, k=k2, a=0.5, L=3)
    out += thread(u, ts + 0.3, (WL[0] + 40, WL[1] - 150), (sx + 10, sy - 230))
    out += thread(u, to + 0.3, (WR[0] + 40, WR[1] - 150), (nx - 60, ny - 30))
    return out


S18 = lake_scene('queens', V('queens') - 0.3, d_queens, seed=23)
S18._cam = camk([(0.0, (1.0, 1150, 520)), (S18.L(T('each_e')) + 1.5, (1.04, 1150, 520))])


# ================================================================== S19 "You chose what was fair. So all four shall live."
def d_fair(u, S):
    tc, tf, ta = S.L(T('could')), S.L(T('fair')), S.L(T('allfour'))
    out = two_shot_base(u)
    out += yud_stand(u)
    tilt = 0.0
    if S.L(T('could')) + 1.2 < u < tf:
        tilt = 0.35
    out += crane(u, head_up=0.5, tilt=tilt)
    out += ring_wide(u, ta + 0.3)
    return out


S19 = lake_scene('fair', V('could') - 0.3, d_fair, cam=CAM_TWO, seed=23)
S19.light = lambda u: 1.0 + 0.25 * min(1.0, u / 10.0)
S19.texts = [card('You chose what was fair.', S19.L(T('fair')) + 0.4, size=84, x=960, y=200, dur=1.5)]


# ================================================================== S20 dusk: the brothers wake
def sitting_up(u, who, t0, rub=False):
    hx, hy = head_spot(who)
    x, y = hx - 140 * SCALE[who], hy - 4
    arm = 'face' if (rub and t0 + 0.4 < u < t0 + 1.6) else 'knees'
    return kneel_at(u, who, x, y, arm=arm, f=1, tilt=-0.05, layer=30 + 2 * ORDER.index(who))


def d_woke(u, S):
    tw = S.L(T('woke'))
    out = props_down(u, ('arjuna', 'bhima'))
    times = {w: tw + 0.3 + 0.55 * i for i, w in enumerate(ORDER)}
    for w in ORDER:
        if u < times[w] - 0.25:
            out += sleep_at(u, w)
        elif u < times[w]:
            out += sleep_at(u, w, eyes='open')
        else:
            out += sitting_up(u, w, times[w], rub=(w == 'bhima'))
    # the gold wash passes along the row once, left to right
    k = (u - tw + 0.4) / 2.4
    if 0 < k < 1:
        x = 600 + 900 * k
        out.append(('w', ellpoly(x, 660, 220, 90, 30), PALEGOLD, 0.45 * math.sin(math.pi * k), 26))
    x1, y1 = yud_spot()
    if u < times['bhima'] + 0.4:
        out += yud_stand(u, f=-1, tilt=0.25)
    else:
        out += dynfig(u, None, Y.kneel('yud', arm='knees', gourd_=True), x1 - 30, y1, layer=48, seed=61, s=S_BASE, f=-1,
                   waist=-90, pivot=(8, -90), neck=(10, -205))
        out.append(('s', smooth((x1 + 40, y1 + 6), (x1 + 120, y1 - 4), (x1 + 200, y1 + 2)), 3.0, 1.0, 47))
    out += crane(u, head_up=0.5)
    return out


S20 = lake_scene('woke', V('woke') - 0.3, d_woke, seed=23)
S20.light = lambda u: 1.25 + 0.75 * ss(min(1.0, u / 2.0))
S20._cam = camk([(0.0, (1.0, 1150, 580))])


# ================================================================== S21 Dharma on the crane's stone
def d_dharma(u, S):
    tw, td = S.L(T('where')), S.L(T('dharma'))
    out = props_down(u, ('arjuna', 'bhima'))
    if u < td:
        for w in ORDER:
            out += sitting_up(u, w, -9)
        x1, y1 = yud_spot()
        out += dynfig(u, None, Y.kneel('yud', arm='knees'), x1 - 30, y1, layer=48, seed=61, s=S_BASE, f=-1, waist=-90,
                      pivot=(8, -90), neck=(10, -205))
    else:
        # the five have stood, small at the left; Yudhishthira bows his head, palms together at his chest
        for w in ORDER:
            hx, hy = head_spot(w)
            out += stand(u, w, hx - 60, hy - 4, f=1, layer=30 + 2 * ORDER.index(w), prop=False, arm='side')
        x1, y1 = yud_spot()
        out += stand(u, 'yud', x1, y1, f=1, arm='namaste', tilt=0.3, bow=0.1, prop=False, layer=48)
    k = min(1.0, max(0.0, (u - tw - 0.2) / 2.2))
    wsh = min(1.0, max(0.0, (u - tw - 2.4) / 0.6))
    out += Y.dharma_items(STONE[0], STONE[1] - 6, 0.62, k=k, wash=wsh, L=50)
    if wsh > 0:
        # its reflection: a broken gold band on the water below the stone
        for j in range(5):
            y = STONE[1] + 26 + 16 * j
            out.append(('w', np.array([(STONE[0] - 50 + 8 * j, y), (STONE[0] + 50 - 6 * j, y), (STONE[0] + 46 - 6 * j, y + 7),
                                       (STONE[0] - 46 + 8 * j, y + 7)]), (226, 190, 96), 0.5 * wsh, 8))
    # far off above the leaning tree, small, a white crane flies away to the right
    if u > td + 0.4:
        tt = u - td - 0.4
        x, y = 2420 + 60 * tt, 160 - 6 * tt
        flap = math.sin(tt * 6) * 6
        out += [('s', smooth((x - 30, y + flap), (x - 12, y - 6), (x, y)), 1.8, 0.8, 9),
                ('s', smooth((x, y), (x + 14, y - 6), (x + 30, y + flap)), 1.8, 0.8, 9),
                ('s', np.array([(x, y), (x + 26, y - 6)]), 1.6, 0.8, 9)]
    return out


S21 = lake_scene('dharma', V('where') - 0.3, d_dharma, seed=23, light=2.0, sun=False)
_t21 = lambda k: S21.L(T(k))
S21._cam = camk([(0.0, (1.15, 1780, 600)), (_t21('where') + 2.6, (1.15, 1780, 520)), (_t21('dharma'), (1.0, 1400, 570))])


# ================================================================== S22 the five drink at the water; one still looks out
def d_end(u, S):
    tr, tl = S.L(T('riddles')), S.L(T('lastq'))
    out = []
    spots = {'nakula': drink_spot('nakula'), 'sahadeva': drink_spot('sahadeva'), 'arjuna': drink_spot('arjuna'),
             'bhima': drink_spot('bhima')}
    x1, y1 = yud_spot()
    spots['yud'] = (x1 - 40, y1 + 2)
    if u < tl:
        for w, (x, y) in spots.items():
            ph = (u * 0.9 + 0.37 * len(w)) % 2.2
            arm = 'cup' if ph < 1.0 else 'drink'
            out += kneel_at(u, w, x, y, arm=arm, bow=0.3 if arm == 'cup' else 0.0, layer=40 + 2 * len(w))
        out += props_down(u, ('arjuna', 'bhima'))
    else:
        for w in ('nakula', 'sahadeva', 'arjuna', 'bhima'):
            x, y = spots[w]
            out += stand(u, w, x - 20, y - 4, f=-1, layer=40 + 2 * len(w))
        out += kneel_at(u, 'yud', spots['yud'][0], spots['yud'][1], arm='knees', f=1, tilt=-0.08, layer=52)
    if u > tl + 0.6:
        k = min(1.0, (u - tl - 0.6) / 0.6)
        out.append(('s', ell(1240, 120, 4 * k + 0.1, 4 * k + 0.1), 2.0, 1.0, 9))
    return out


S22 = lake_scene('end', V('riddles') - 0.3, d_end, seed=23, light=2.0, sun=False)
_t22 = lambda k: S22.L(T(k))
S22._cam = camk([(0.0, (1.1, 1250, 620)), (_t22('lastq') - 0.3, (0.9, 1250, 580)), (_t22('lastq_e') + 3.0, (1.3, 1480, 640))])


# ================================================================== S23 end card
S23 = scene('endcard', start_v=V('subscribe') - 0.6, build=b_end, seed=29)
S23.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S23.L(T('subscribe')) + 0.55, dur=1.0)]

SCENES.sort(key=lambda s: s.start)
