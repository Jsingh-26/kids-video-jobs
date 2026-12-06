"""Wisdom Tales: The Banyan Deer (Nigrodhamiga Jataka, no. 12). 16:9, 24 fps, pen line + soft wash. Machinery from the
earlier Wisdom Tales; the deer kit, the king, the cook and the townsmen in figs_bd.py."""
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


# ##################################################################################################################
# The Banyan Deer (Wisdom Tales). Everything above this line is the shared machinery of the earlier Wisdom Tales films.
# Shot numbers follow /mnt/project-files/wisdom-tales/banyan-deer/story-plan.md section 5.
# ##################################################################################################################
import figs_bd as M
from figs import place
from figs_bd import deer, deer_kw, leaf_items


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


def hand_at(xy):
    M.ARM_HANDS['_t'] = tuple(xy)
    return '_t'


def mix_hand(a, b, k):
    pa, pb = M.ARM_HANDS[a], M.ARM_HANDS[b]
    k = min(1.0, max(0.0, k))
    return hand_at((pa[0] + (pb[0] - pa[0]) * k, pa[1] + (pb[1] - pa[1]) * k))


# ================================================================== location A: the king's park (one wide side view)
GY = 670                 # the ground line (62 percent down at zoom 1)
WALL_TOP = 470
WALL_X0, WALL_X1 = -1400, 6400
GATE = (210, 390)        # the main gate's opening between its two posts
BAN_X = 1150             # the banyan tree (the Banyan herd's place)
POND = (2350, GY - 30, 220, 14)
BR_X = 3450              # the branch tree (the Branch herd's place); its long bare branch reaches left to about 3030
BLOCK_X = 4400           # the block: a clean pale stone slab on two short stone feet
KDOOR = 4900             # the kitchen doorway, in a small gatehouse in the wall
KH = (KDOOR - 140, KDOOR + 140, GY - 440)   # the gatehouse: left, right, top
KD = (KDOOR - 50, KDOOR + 50, GY - 350)     # the doorway: left, right, top
STREE = 4330             # the small round-crowned tree over the block
STONE = (217, 214, 207)
PARK = (169, 197, 138)
LEAFC = M.LEAF
DAYSKY = (207, 226, 238)
DUSK_LO, DUSK_HI = (245, 198, 160), (175, 195, 218)
DAWN_LO, DAWN_HI = (241, 210, 207), (195, 207, 218)
GOLDL = (244, 227, 176)
GREYL = 0.45             # alpha of a grey (thought or far-away) line
BLOSSOM = (250, 228, 236)

# the deer at the block: where his chin lies (local, scale 1, facing +x), so the block top meets it exactly
_RB = deer(pose='rest', neck='block')
_hp = [p['P'] for p in _RB.parts if p['k'] == 'f' and p['g'] == 'head'][0]
_ci = int(np.argmax(_hp[:, 1]))
CHIN = (float(_hp[_ci, 0]), float(_hp[_ci, 1]))
S_K = 1.25                                   # the two deer kings' scale
BLOCK_TOP = GY + CHIN[1] * S_K + 1           # the slab's top surface (y)
DEER_AT_BLOCK = BLOCK_X + 12 + CHIN[0] * S_K  # the Banyan Deer's x when his chin is on the stone (facing left)


def stone_block(sk, a=1.0, grass=False):
    x, t = BLOCK_X, BLOCK_TOP
    slab = rect(x - 66, t, x + 66, t + 15)
    feet = [rect(x - 50, t + 15, x - 30, GY + 2), rect(x + 30, t + 15, x + 50, GY + 2)]
    for P in feet + [slab]:
        sk.add(np.vstack([P, P[:1]]), w=2.4, a=a, dur=0.12)
        sk.occ(P, dur=0.01)
        sk.wash(P, STONE, 0.75, dur=0.3)
    sk.add(seg((x - 62, t + 4), (x + 60, t + 4)), w=1.0, a=0.35 * a, dur=0.05)
    if grass:      # spring: grass grown up round its feet
        for k, gx in enumerate((x - 58, x - 46, x - 36, x - 24, x + 26, x + 36, x + 48, x + 58)):
            sk.add(smooth((gx, GY + 2), (gx + 3, GY - 12 - 6 * (k % 3)), (gx + 7, GY - 22 - 6 * (k % 2))), w=1.6,
                   a=0.8, dur=0.02, adv=0.3)


def sky_band(sk, x0, x1, y0, y1, col, a, n=5, dur=0.6):
    """a soft horizontal band of wash, strongest at y1 (layered strips so its top edge melts)"""
    for k in range(n):
        ya = y0 + (y1 - y0) * k / n
        sk.wash(rect(x0, ya, x1, y1), col, a / n, dur=dur)


def b_park(light='day', timing=None, gate='open', spring=False, cloth=False, speed=40000, x_first=None):
    """the whole park, fully drawn (timing None) or drawn group by group: timing {group: start time}; groups not
    listed are drawn before the shot starts (off-frame in that shot). Groups: sky, ground, wall, gate, banyan, pond,
    branch, door, stree, block."""
    tm = timing or {}

    def at(sk, g):
        sk.at(tm.get(g, -50.0))
        return g in tm

    def build(sk, S):
        sk.speed = speed
        # ---- sky (behind everything) and the meadow
        sk.on(0)
        at(sk, 'sky')
        if light in ('day', 'spring'):
            sky_band(sk, WALL_X0, WALL_X1, -900, WALL_TOP + 40, DAYSKY, 0.7)
        elif light == 'dusk':
            sky_band(sk, WALL_X0, WALL_X1, -900, WALL_TOP + 40, DUSK_HI, 0.75)
            sky_band(sk, WALL_X0, WALL_X1, 160, WALL_TOP + 40, DUSK_LO, 0.75)
        elif light == 'dawn':
            sky_band(sk, WALL_X0, WALL_X1, -900, WALL_TOP + 40, DAWN_HI, 0.6)
            sky_band(sk, WALL_X0, WALL_X1, 200, WALL_TOP + 40, DAWN_LO, 0.7)
        grass = {'day': PARK, 'spring': (158, 204, 118), 'dusk': (150, 168, 132), 'dawn': (166, 186, 146)}[light]
        sk.on(1)
        timed = at(sk, 'ground')
        sk.wash(rect(WALL_X0, GY - 46, WALL_X1, 1900), grass, 0.48 if light != 'spring' else 0.55, dur=0.8)
        long_line(sk, WALL_X0, WALL_X1, lambda x: GY + 2 * math.sin(x / 900), 2.4, 0.4 if timed else None, x_first)
        # ---- the park wall: one long line with a few brick ticks, stone wash; open at the main gate
        sk.on(2)
        timed = at(sk, 'wall')
        for (a_, b_) in ((WALL_X0, GATE[0] - 12), (GATE[1] + 12, WALL_X1)):
            t_w = sk.t
            long_line(sk, a_, b_, lambda x: WALL_TOP + 2 * math.sin(x / 700 + 1), 2.6, 0.45 if timed else None, x_first)
            sk.at(t_w)
            sk.wash(rect(a_, WALL_TOP, b_, GY - 40), STONE, 0.42, dur=0.6)
            long_line(sk, a_, b_, lambda x: GY - 41 + 1.5 * math.sin(x / 500), 1.4, 0.3 if timed else None, x_first, a=0.45)
        rng = np.random.default_rng(4)
        for xb in np.arange(WALL_X0 + 60, WALL_X1, 170.0):
            if GATE[0] - 40 < xb < GATE[1] + 40 or KH[0] - 60 < xb < KH[1] + 10:
                continue
            yb = WALL_TOP + 40 + rng.uniform(0, 70)
            sk.add(seg((xb, yb), (xb + 46, yb)), w=1.2, a=0.45, dur=0.01, adv=0.2)
            sk.add(seg((xb + 22, yb), (xb + 22, yb + 26)), w=1.2, a=0.45, dur=0.01, adv=0.2)
        # ---- the main gate: two plain posts (the plank leaves are drawn per shot)
        sk.on(3)
        at(sk, 'gate')
        for gx in GATE:
            P = rect(gx - 13, WALL_TOP - 34, gx + 13, GY - 4)
            sk.add(np.vstack([P, P[:1]]), w=2.4, dur=0.3)
            sk.occ(P, dur=0.01)
            sk.wash(P, (196, 170, 130), 0.55, dur=0.4)
        # ---- the banyan tree: thick trunk, hanging roots, a wide low crown
        sk.on(4)
        timed = at(sk, 'banyan')
        x = BAN_X
        sk.add(smooth((x - 50, GY - 34), (x - 40, 520), (x - 34, 380)), w=3.0)
        sk.add(smooth((x + 52, GY - 34), (x + 44, 520), (x + 36, 380)), w=3.0)
        sk.wash(np.array([(x - 50, GY - 34), (x - 34, 380), (x + 36, 380), (x + 52, GY - 34)]), (150, 120, 90), 0.5)
        for (dx, h) in ((-40, -120), (40, 110), (-5, -10)):
            sk.add(smooth((x + dx * 0.3, 390), (x + dx * 0.8 + h * 0.4, 330), (x + dx + h, 290)), w=2.4)
        circ = [(x - 380, 330, 120), (x - 220, 270, 150), (x, 250, 170), (x + 220, 265, 150), (x + 390, 325, 120),
                (x - 120, 330, 120), (x + 130, 330, 120)]
        P = cloud_outline(circ, (x, 300))
        sk.add(P, w=2.6, dur=1.0 if timed else None)
        sk.occ(P, dur=0.01)
        sk.wash(P, (120, 160, 96) if light != 'dusk' else (96, 128, 96), 0.55, dur=0.9)
        for k, rx in enumerate((x - 330, x - 250, x + 240, x + 330, x + 150)):
            sk.add(smooth((rx, 400), (rx + 6 * (-1) ** k, 500), (rx - 4 * (-1) ** k, GY - 70)), w=1.5, a=0.75,
                   dur=0.25 if timed else None)
        if spring:
            for k in range(40):
                bx, by = x - 420 + rng.uniform(0, 840), 200 + rng.uniform(0, 160)
                sk.wash(ellpoly(bx, by, 7, 6, 10), BLOSSOM, 0.95, dur=0.2)
                sk.add(ell(bx, by, 6, 5), w=1.0, a=0.5, dur=0.01, adv=0.1)
        # ---- the pond: one oval line, two ripples, three reeds
        sk.on(5)
        timed = at(sk, 'pond')
        px, py, prx, pry = POND
        sk.wash(ellpoly(px, py, prx, pry, 60), (150, 190, 210), 0.55, dur=0.5)
        sk.add(ell(px, py, prx, pry), w=2.2, dur=0.5 if timed else None)
        for dx in (-70, 40):
            sk.add(arc(px + dx, py, 46, 6, 200, 340, 16), w=1.2, a=0.6, dur=0.1)
        for k in range(3):
            rxx = px + prx - 30 + 14 * k
            sk.add(smooth((rxx, py + 4), (rxx + 4, py - 50 - 10 * k), (rxx + 10, py - 92 - 8 * k)), w=1.8, dur=0.1)
        # ---- the branch tree: tall and slim, one long bare branch reaching left
        sk.on(4)
        timed = at(sk, 'branch')
        x = BR_X
        sk.add(smooth((x - 20, GY - 34), (x - 12, 420), (x - 4, 150)), w=2.8)
        sk.add(smooth((x + 22, GY - 34), (x + 16, 420), (x + 8, 150)), w=2.8)
        sk.wash(np.array([(x - 20, GY - 34), (x - 4, 150), (x + 8, 150), (x + 22, GY - 34)]), (150, 120, 90), 0.5)
        br = smooth((x - 12, 300), (x - 160, 262), (x - 300, 252), (x - 420, 236))
        sk.add(br, w=2.6, dur=0.5 if timed else None)
        sk.add(smooth((x - 14, 316), (x - 160, 278), (x - 300, 262), (x - 420, 240)), w=1.6, a=0.7)
        for (bx, ang) in ((x - 160, -1), (x - 290, 1), (x - 360, -1)):
            sk.add(smooth((bx, 262 - 8 * (bx < x - 200)), (bx - 26, 236 + 30 * ang), (bx - 44, 222 + 40 * ang)), w=1.6)
        cr = cloud_outline([(x, 150, 90), (x - 40, 210, 70), (x + 40, 205, 70), (x, 100, 70)], (x, 160))
        sk.add(cr, w=2.4, dur=0.6 if timed else None)
        sk.occ(cr, dur=0.01)
        sk.wash(cr, (120, 160, 96) if light != 'dusk' else (96, 128, 96), 0.55, dur=0.7)
        if spring:
            for k in range(26):
                bx, by = x - 420 + rng.uniform(0, 330), 236 + rng.uniform(-18, 14)
                if k > 16:
                    bx, by = x - 90 + rng.uniform(0, 180), 90 + rng.uniform(0, 160)
                sk.wash(ellpoly(bx, by, 7, 6, 10), BLOSSOM, 0.95, dur=0.2)
                sk.add(ell(bx, by, 6, 5), w=1.0, a=0.5, dur=0.01, adv=0.1)
        # ---- the kitchen gatehouse: a small raised piece of the wall with a doorway and one step
        sk.on(3)
        timed = at(sk, 'door')
        g0, g1, gt = KH
        d0, d1, dt = KD
        H_ = rect(g0, gt, g1, GY - 12)
        sk.add(np.array([(g0, GY - 40), (g0, gt), (g1, gt), (g1, GY - 40)]), w=2.6, dur=0.3)
        sk.occ(H_, dur=0.01)
        sk.wash(H_, STONE, 0.5, dur=0.4)
        sk.add(seg((g0 - 12, gt - 4), (g1 + 12, gt - 4)), w=2.6, dur=0.1)
        sk.add(seg((g0 - 12, gt + 10), (g1 + 12, gt + 10)), w=1.4, a=0.6, dur=0.1)
        door = np.vstack([[(d0, GY - 10)], [(d0, dt + 50)], arc((d0 + d1) / 2, dt + 50, (d1 - d0) / 2, 50, 180, 360, 20),
                          [(d1, dt + 50)], [(d1, GY - 10)]])
        sk.add(door, w=2.6, dur=0.3)
        sk.occ(door, dur=0.01)
        sk.wash(door, (96, 80, 70), 0.6, dur=0.4)
        st = rect(d0 - 22, GY - 12, d1 + 22, GY + 2)
        sk.add(np.vstack([st, st[:1]]), w=2.2, dur=0.15)
        sk.occ(st, dur=0.01)
        sk.wash(st, STONE, 0.7, dur=0.3)
        for (xb, yb) in ((g0 + 30, gt + 70), (g1 - 76, gt + 120), (g0 + 24, gt + 240), (g1 - 70, gt + 300)):
            sk.add(seg((xb, yb), (xb + 46, yb)), w=1.2, a=0.45, dur=0.01, adv=0.2)
            sk.add(seg((xb + 22, yb), (xb + 22, yb + 26)), w=1.2, a=0.45, dur=0.01, adv=0.2)
        # ---- the small round-crowned tree over the block
        sk.on(4)
        timed = at(sk, 'stree')
        x = STREE
        sk.add(smooth((x - 10, GY - 34), (x - 6, 500), (x - 2, 430)), w=2.4)
        sk.add(smooth((x + 12, GY - 34), (x + 8, 500), (x + 4, 430)), w=2.4)
        cr = cloud_outline([(x, 360, 90), (x - 70, 390, 60), (x + 70, 390, 60)], (x, 370))
        sk.add(cr, w=2.4, dur=0.5 if timed else None)
        sk.occ(cr, dur=0.01)
        sk.wash(cr, (126, 166, 104) if light != 'dusk' else (100, 130, 100), 0.55, dur=0.6)
        if spring:
            for k in range(12):
                bx, by = x - 80 + rng.uniform(0, 160), 300 + rng.uniform(0, 110)
                sk.wash(ellpoly(bx, by, 7, 6, 10), BLOSSOM, 0.95, dur=0.2)
                sk.add(ell(bx, by, 6, 5), w=1.0, a=0.5, dur=0.01, adv=0.1)
        # ---- the block (clean pale stone, the same in every shot)
        sk.on(8)
        at(sk, 'block')
        stone_block(sk, grass=spring)
        # ---- grass ticks along the ground line
        sk.on(12)
        at(sk, 'ground')
        if 'ground' in tm:
            sk.at(tm['ground'] + 0.4)
        r2 = np.random.default_rng(9)
        for gx in np.arange(WALL_X0, WALL_X1, 52.0):
            gx = gx + r2.uniform(-14, 14)
            if BLOCK_X - 70 < gx < BLOCK_X + 70:
                continue
            h = r2.uniform(8, 16)
            sk.add(smooth((gx, GY + 3), (gx + 2, GY - h * 0.6), (gx + 5, GY - h)), w=1.4, a=0.75, dur=0.01, adv=0.15)
    return build


def gate_items(k, L=10):
    """the two plank leaves of the main gate: k=0 folded open against the posts, 1 shut across the opening"""
    out = []
    g0, g1 = GATE
    mid = (g0 + g1) / 2
    w = 18 + (mid - g0 - 13 - 18) * k
    for side in (0, 1):
        if side == 0:
            P = rect(g0 + 13, WALL_TOP - 10, g0 + 13 + w, GY - 8)
        else:
            P = rect(g1 - 13 - w, WALL_TOP - 10, g1 - 13, GY - 8)
        out += [('f', P, 1.0, L), ('w', P, (186, 150, 104), 0.6, L), ('s', np.vstack([P, P[:1]]), 2.2, 1.0, L + 1)]
        x0, x1 = P[0][0], P[1][0]
        for j in range(1, 3):
            xx = x0 + (x1 - x0) * j / 3
            if abs(x1 - x0) > 30:
                out.append(('s', seg((xx, WALL_TOP - 6), (xx, GY - 12)), 1.1, 0.6, L + 1))
        out.append(('s', seg((x0, WALL_TOP + 40), (x1, WALL_TOP + 40)), 1.4, 0.8, L + 1))
        out.append(('s', seg((x0, GY - 50), (x1, GY - 50)), 1.4, 0.8, L + 1))
    return out


def door_occluder(L=70):
    """the gatehouse and wall right of the kitchen doorway, drawn over a figure that walks in or out through it"""
    g0, g1, gt = KH
    d0, d1, dt = KD
    out = []
    for P in (rect(d1, gt, g1, GY - 12), rect(g1, WALL_TOP, 5800, GY - 12)):
        out += [('f', P, 1.0, L), ('w', P, STONE, 0.45, L)]
    out += [('s', np.array([(d1, GY - 10), (d1, dt + 50)]), 2.6, 1.0, L + 1),
            ('s', np.array([(d1, gt), (g1, gt), (g1, GY - 40)]), 2.6, 1.0, L + 1),
            ('s', seg((d1, gt - 4), (g1 + 12, gt - 4)), 2.6, 1.0, L + 1),
            ('s', smooth((g1, WALL_TOP + 1), (5400, WALL_TOP - 1), (5800, WALL_TOP + 1)), 2.6, 1.0, L + 1),
            ('s', smooth((g1, GY - 41), (5800, GY - 41)), 1.4, 0.45, L + 1)]
    for (xb, yb) in ((g1 - 76, gt + 120), (g1 - 70, gt + 300), (5200, WALL_TOP + 60), (5380, WALL_TOP + 90)):
        out += [('s', seg((xb, yb), (xb + 46, yb)), 1.2, 0.45, L + 1), ('s', seg((xb + 22, yb), (xb + 22, yb + 26)), 1.2, 0.45, L + 1)]
    return out


def long_line(sk, x0, x1, fy, w, dur, x_first, a=1.0):
    """a long gently wavy horizontal line; timed lines start at x_first (in view) and run both ways"""
    def P(a_, b_):
        xs = np.linspace(a_, b_, max(8, int(abs(b_ - a_) / 60)))
        return np.stack([xs, [fy(x) for x in xs]], 1)
    if dur is None or x_first is None or not (x0 < x_first < x1):
        sk.add(P(x0, x1), w=w, a=a, dur=dur)
        return
    t = sk.t
    sk.add(P(x_first, x1), w=w, a=a, dur=dur)
    sk.at(t)
    sk.add(P(x_first, x0), w=w, a=a, dur=dur)


# ------------------------------------------------------------------ figures in the park
def dfig(u, who, x, y=GY, f=1, layer=30, seed=7, t_rev=None, speed=2600, sc=1.0, **kw):
    k = deer_kw(who)
    s = k.pop('s') * sc
    k.update(kw)
    return dynfig(u, t_rev, deer(**k), x, y, layer=layer, seed=seed, speed=speed, s=s, f=f)


def walkdeer(u, who, x, f=1, y=GY, period=0.9, layer=30, seed=7, sc=1.0, **kw):
    st = math.sin(2 * math.pi * u / period)
    return dfig(u, who, x, y=y, f=f, layer=layer, seed=seed, sc=sc, stride=st, **kw)


def king_at(u, x, arm='side', f=1, stride=0.0, lift=(0.0, 0.0), bow_=False, layer=40, bow=0.0, s=1.0, tilt=0.0,
            eyes='open', mouth='flat'):
    return dynfig(u, None, M.king(arm=arm, stride=stride, lift=lift, bow_=bow_, eyes=eyes, mouth=mouth), x, GY,
                  layer=layer, seed=21, s=s, f=f, bow=bow, tilt=tilt)


def king_kneel_at(u, x, arm='kneeoffer', f=1, layer=40, bow=0.0, tilt=0.0):
    return dynfig(u, None, M.king_kneel(arm=arm), x, GY, layer=layer, seed=21, s=1.0, f=f, bow=bow, tilt=tilt,
                  waist=-40, pivot=(8, -40), neck=(14, -206))


def cook_at(u, x, arm='hang', f=-1, stride=0.0, lift=(0.0, 0.0), far_arm=None, cloth=True, layer=40, bow=0.0, s=1.0):
    return dynfig(u, None, M.cook(arm=arm, far_arm=far_arm, stride=stride, lift=lift, cloth=cloth), x, GY, layer=layer,
                  seed=25, s=s, f=f, bow=bow)


def walking_person(u, maker, x, f, period=1.1, amp=0.7, **kw):
    st, lift, bob = gait(u, period, amp)
    return maker(stride=st, lift=lift, **kw), bob


def leaf_fall(u, t0, x1, y1, dur=2.2, x_amp=46, top=None):
    """the leaf drifting down in a slow zigzag from above the frame to rest at (x1, y1); None before t0"""
    if u < t0:
        return []
    k = min(1.0, (u - t0) / dur)
    y0 = top if top is not None else y1 - 520
    y = y0 + (y1 - y0) * k
    x = x1 + x_amp * math.sin(k * 3 * math.pi) * (1 - k)
    ang = 0.5 * math.sin(k * 3 * math.pi + 0.6) * (1 - k)
    return leaf_items(x, y - 6, ang, s=1.1, L=58)


def leaf_ground(x, y=GY, L=58):
    return leaf_items(x, y - 6, 0.05, s=1.1, L=L)


def arrow_items(x, y, L=6, a=1.0):
    """one thin arrow line flying left to right (shaft, a small head, two fletching ticks)"""
    out = [('s', seg((x - 120, y), (x, y)), 1.8, a, L), ('s', np.array([(x - 12, y - 6), (x, y), (x - 12, y + 6)]), 1.8, a, L)]
    for k in (0, 10):
        out.append(('s', seg((x - 118 + k, y), (x - 128 + k, y - 8)), 1.2, a, L))
        out.append(('s', seg((x - 118 + k, y), (x - 128 + k, y + 8)), 1.2, a, L))
    return out


def birds_items(u, pts, L=6, a=0.9, s=1.0, rise=0.0):
    out = []
    for i, (x, y) in enumerate(pts):
        flap = math.sin(u * 7 + i * 1.7)
        for P in bird_lines(x + rise * 60 * u, y - rise * 30 * u, s, flap):
            out.append(('s', P, 1.8, a, L))
    return out


def light_post(mode, warm=None):
    """a gentle light over the whole frame: dusk deepens toward blue, dawn toward rose; warm(u) 0..1 turns it gold"""
    cols = {'day': ((236, 236, 226), 0.04), 'spring': ((240, 240, 220), 0.03), 'dusk': ((190, 160, 170), 0.10),
            'dusk2': ((140, 140, 180), 0.2), 'dawn': ((226, 196, 196), 0.10), 'paper': ((255, 255, 255), 0.0)}
    col, s = cols[mode]

    def p(out, u, cam, S=None):
        if warm is not None:
            k = warm(u)
            c = tuple(a + (b - a) * k for a, b in zip(col, (244, 214, 150)))
            return tint(out, s + 0.02 * k, c)
        return tint(out, s, col)
    return p


# herd places (x offset from the herd's centre, facing, scale factor, depth: y offset (back = up), seed)
HERD_B = [('hind', -330, 1, 0.92, -16, 31), ('stag', -170, -1, 1.0, 0, 32), ('hind', 150, 1, 0.94, -12, 33),
          ('stag', 300, -1, 1.0, 0, 34), ('hind', -30, 1, 1.0, 4, 35)]
HERD_R = [('stag', -300, 1, 0.95, -14, 41), ('hind', -140, -1, 1.0, 0, 42), ('hind', 170, 1, 0.92, -12, 43),
          ('stag', 320, -1, 1.0, 2, 44), ('doe', 20, 1, 1.0, 4, 45)]
HB_X, HR_X = 1100, 3420


def herd(u, members, cx, graze=True, phase=0.0, skip=(), layer=24, neck=None, heads=None, sc=1.0):
    """a herd standing or grazing in place; members as HERD_B/HERD_R; neck: fixed neck value for all (None = grazing)"""
    out = []
    for i, (who, dx, f, s_, dy, seed) in enumerate(members):
        if i in skip:
            continue
        if neck is None:
            nk = (0.92 + 0.08 * math.sin(u * 0.6 + i * 1.9 + phase)) if graze else 0.0
        else:
            nk = neck
        hd = heads[i] if heads else 0.0
        out += dfig(u, who, cx + dx * sc, GY + dy, f=f, layer=layer - (2 if dy < -5 else 0), seed=seed, sc=s_ * sc,
                    neck=nk, head=hd)
    return out


# ================================================================== S1 the hook: the deer at the block, drawn fast (dawn)
def d_hook(u, S):
    out = []
    t_ink = 0.75
    tn = S.L(T('notturn'))
    ear = 0.0
    if tn + 0.6 < u < tn + 1.1:
        ear = 0.35 * math.sin(math.pi * (u - tn - 0.6) / 0.5)
    k = M.deer_kw('banyan')
    s = k.pop('s')
    k['wa'] = k['wa'] * ss((u - S.L(T('golden')) - 0.1) / 0.8)       # the gold settles on "golden deer"
    out += dynfig(u, t_ink, deer(pose='rest', neck='block', ear=ear, **k), DEER_AT_BLOCK, GY, layer=30, seed=9,
                  speed=9000, s=s, f=-1)
    return out


S1 = scene('hook', start_v=V('hook') - 0.9,
           build=b_park('dawn', timing=dict(sky=0.0, ground=0.0, wall=0.1, door=0.3, stree=0.42, block=0.55),
                        speed=26000, x_first=3800),
           dyn=d_hook, seed=3, speed=26000)
S1._cam = camk([(0.0, (1.45, 4520, 500)), (S1.L(T('notturn_e')) + 2.4, (1.52, 4505, 505))])
S1.post = light_post('dawn')
_tt = S1.L(GAPS[0][0]) - 0.05
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=110, t0=_tt + 0.1, dur=0.7, knock=True),
            dict(txt='The Banyan Deer', size=124, bold=True, x=960, y=222, t0=_tt + 0.35, dur=1.1, knock=True)]


# ================================================================== S2 paper insert: the city, the king, one arrow
def b_city(sk, S):
    sk.speed = 4000
    sk.on(2)
    sk.at(0.0)
    y = 640
    a = GREYL + 0.1
    sk.add(smooth((260, y), (960, y - 2), (1660, y)), w=1.8, a=a)
    for (x, w_, h) in ((520, 120, 120), (1350, 150, 150), (1560, 100, 96)):
        sk.add(np.array([(x - w_ / 2, y), (x - w_ / 2, y - h * 0.6)]), w=1.6, a=a, dur=0.08)
        sk.add(arc(x, y - h * 0.6, w_ / 2, h * 0.55, 180, 360, 30), w=1.6, a=a, dur=0.2)
        sk.add(np.array([(x + w_ / 2, y - h * 0.6), (x + w_ / 2, y)]), w=1.6, a=a, dur=0.08)
        sk.add(seg((x, y - h * 1.15), (x, y - h * 1.32)), w=1.4, a=a, dur=0.05)
    gx = 980
    sk.add(np.array([(gx - 90, y), (gx - 90, y - 150), (gx + 90, y - 150), (gx + 90, y)]), w=1.6, a=a, dur=0.3)
    sk.add(arc(gx, y, 52, 100, 180, 360, 30), w=1.6, a=a, dur=0.2)
    for xx in (380, 700, 1180, 1460, 1720):
        sk.add(np.array([(xx - 50, y), (xx - 50, y - 70), (xx + 50, y - 70), (xx + 50, y)]), w=1.4, a=a * 0.8, dur=0.1)


def d_city(u, S):
    th = S.L(T('hunt'))
    out = []
    k = ss((u - th) / 0.6)
    arm = mix_hand('side', 'shade', k) if u > th else 'side'
    out += dynfig(u, 0.5, M.king(arm=arm, bow_=True), 760, 860, layer=30, seed=21, speed=5000, s=1.3, f=1)
    ta = th + 0.5
    if ta < u < ta + 1.1:
        x = -200 + (2300 + 200) * (u - ta) / 1.1
        out += arrow_items(x, 230, L=8)
    return out


S2 = scene('city', start_v=V('longago') - 0.3, build=b_city, dyn=d_city, seed=5)
S2._cam = camk([(0.0, (1.0, 960, 540)), (S2.L(T('people')) - 0.3, (1.07, 900, 560))])


# ================================================================== S3 the park drawn from the left; the herds come in
def d_people(u, S):
    """the herds walk in through the open gate, inked in quickly once the ground under them is drawn; the townsmen
    follow the last deer and push the two gate leaves shut on "shut the gate"; the deer stop and look back"""
    out = []
    ts = S.L(T('shut'))
    stop = ts + 0.3
    uu = min(u, stop)
    # four herd deer, the two gold ones, four more
    col = [('hind', 46), ('stag', 47), ('hind', 48), ('stag', 49), ('banyan', 50), ('branch', 51), ('hind', 52),
           ('stag', 53), ('hind', 54), ('hind', 55)]
    sp, gap = 200.0, 205.0
    last0 = GATE[1] + 90 - sp * (ts - 0.4)            # the last deer is clear of the gate as it starts to close
    n = len(col)
    for i, (who, seed) in enumerate(col):
        x = last0 + gap * (n - 1 - i) + gap * 0.35 * (i >= 6) - gap * 0.35 * (i < 4) + sp * uu
        dy = -10 if i % 2 else 0
        t_rev = 0.35 + 0.06 * i
        L = 30 - (2 if dy else 0)
        if u < stop:
            st = math.sin(2 * math.pi * (u + i * 0.23) / 0.9)
            k = deer_kw(who); s = k.pop('s')
            out += dynfig(u, t_rev, deer(stride=st, **k), x, GY + dy, layer=L, seed=seed, speed=9000, s=s, f=1)
        else:
            look = 1.0 if (u > stop + 0.2 + 0.07 * i and i % 3 != 1) else 0.0     # heads snap round to the gate
            out += dfig(u, who, x, y=GY + dy, f=1, layer=L, seed=seed, look=look)
    # the two townsmen: one stays outside and pushes the left leaf, one comes in behind the herd and pushes the right
    k = ss((u - (ts - 0.2)) / 1.0)
    out += gate_items(k, L=10)
    g0, g1 = GATE
    push = u > ts - 0.6
    arm = mix_hand('side', 'push', (u - ts + 0.6) / 0.4) if push else 'side'
    lean = ease(u, ts - 0.6, ts - 0.2, 0.0, 0.12) if push else 0.0
    lastx = lambda t: last0 + sp * min(t, stop)
    for j, (which, back, dyv, L) in enumerate(((1, 0, 0, 15), (2, 120, -14, 13))):
        spot = g0 - 150 - back + 80 * k
        xw = min(spot, lastx(u) - 300 - back)
        if xw < spot - 1:
            F_, bob = walking_person(u + j * 0.3, M.townsman, xw, 1, which=which, arm='side', far_arm='side')
            out += dynfig(u, None, F_, xw, GY + dyv + bob, layer=L, seed=61 + j, s=0.95 - 0.04 * j, f=1)
        else:
            out += dynfig(u, None, M.townsman(which, arm=arm, far_arm=arm), spot, GY + dyv, layer=L, seed=61 + j,
                          s=0.95 - 0.04 * j, f=1, bow=lean)
    return out


S3 = scene('people', start_v=V('people') - 0.3,
           build=b_park('day', timing=dict(sky=0.0, ground=0.0, wall=0.15, gate=0.4, banyan=1.0, pond=2.4, branch=2.9),
                        speed=9000, x_first=-500),
           dyn=d_people, seed=7, speed=9000)
S3._cam = camk([(0.0, (0.95, 560, 520)), (S3.L(T('shut_e')) + 0.3, (0.82, 980, 500))])
S3.post = light_post('day')


# ================================================================== S4 the two kings named, left then right
def d_each(u, S):
    tb, tr = S.L(T('banyan1')), S.L(T('branch1'))
    out = herd(u, HERD_B, HB_X) + herd(u, HERD_R, HR_X)
    nb = ease(u, tb - 0.3, tb + 0.5, 0.95, 0.0) if u > tb - 0.3 else 0.95
    nr = ease(u, tr - 0.3, tr + 0.5, 0.95, 0.0) if u > tr - 0.3 else 0.95
    out += dfig(u, 'banyan', 1380, f=1, layer=32, seed=71, neck=nb)
    out += dfig(u, 'branch', 3300, f=-1, layer=32, seed=72, neck=nr)
    return out


S4 = scene('each', start_v=V('each') - 0.3, build=b_park('day'), dyn=d_each, seed=7, speed=99999)
_t4 = lambda k: S4.L(T(k))
S4._cam = camk([(0.0, (0.62, 1700, 430)), (_t4('called'), (0.95, 1300, 450)), (_t4('banyan1_e') + 0.3, (0.95, 1300, 450)),
                (_t4('branch1'), (0.95, 3350, 450))])
S4.post = light_post('day')


# ================================================================== S5 "These two are never to be harmed"
KING5 = 4150


def d_these(u, S):
    t2, th = S.L(T('thesetwo')), S.L(T('harmed'))
    out = herd(u, HERD_B, HB_X) + herd(u, HERD_R, HR_X)
    out += dfig(u, 'banyan', 1380, f=1, layer=32, seed=71, neck=0.0)
    out += dfig(u, 'branch', 3300, f=1, layer=32, seed=72, neck=0.0)
    if u < t2:
        arm = 'side'
    elif u < t2 + 0.9:
        arm = mix_hand('side', 'point', (u - t2) / 0.5)
    elif u < th:
        arm = mix_hand('point', 'side', 0.0)
        M.ARM_HANDS['_t'] = (152 + 6 * ss((u - t2 - 0.9) / 0.5), -232 - 16 * ss((u - t2 - 0.9) / 0.5))
    else:
        p0 = (158, -248)
        k = ss((u - th) / 0.7)
        arm = hand_at((p0[0] + (M.ARM_HANDS['settle'][0] - p0[0]) * k, p0[1] + (M.ARM_HANDS['settle'][1] - p0[1]) * k))
    out += king_at(u, KING5, arm=arm, f=-1, bow_=True, layer=44)
    return out


S5 = scene('these', start_v=V('thesetwo') - 0.3, build=b_park('day'), dyn=d_these, seed=7, speed=99999)
S5._cam = camk([(0.0, (0.55, 2760, 420))])
S5.post = light_post('day')


# ================================================================== S6 the hunt: arrows in the sky, the panic, the gap
RUNS = {  # herd index -> (dx where it runs to, direction)
    ('B', 0): (-420, -1), ('B', 1): (380, 1), ('B', 2): (-300, -1), ('B', 3): (520, 1), ('B', 4): (240, 1),
    ('R', 0): (-460, -1), ('R', 1): (420, 1), ('R', 2): (-520, -1), ('R', 3): (300, 1), ('R', 4): (-260, -1)}
HURT = {('B', 2), ('R', 0), ('R', 4)}
GONE = ('R', 1)


def d_arrows(u, S):
    ta, tt = S.L(T('arrows')), S.L(T('taken'))
    out = []
    for i, t0 in enumerate((ta + 0.2, ta + 0.7, ta + 1.2)):
        if t0 < u < t0 + 1.4:
            x = 600 + (4600 - 600) * (u - t0) / 1.4
            out += arrow_items(x, 150 - 40 * i, L=8)
    r0, r1 = ta + 0.5, ta + 2.6
    for tag, members, cx in (('B', HERD_B, HB_X), ('R', HERD_R, HR_X)):
        for i, (who, dx, f, s_, dy, seed) in enumerate(members):
            key = (tag, i)
            tx, d = RUNS[key]
            if key == GONE:
                tx, d = -2600, -1     # it runs off to the left and is not there afterwards
            if u < r0:
                out += dfig(u, who, cx + dx, GY + dy, f=f, layer=24, seed=seed, sc=s_, neck=0.9)
            elif u < r1 + i * 0.15:
                k = (u - r0) / (r1 + i * 0.15 - r0)
                x = cx + dx + tx * k
                out += dfig(u, who, x, GY + dy, f=d, layer=24, seed=seed, sc=s_, pose='run')
            elif key != GONE:
                hurt = key in HURT
                out += dfig(u, who, cx + dx + tx, GY + dy, f=d, layer=24, seed=seed, sc=s_,
                            neck=0.38 if hurt else 0.2, head=0.4 if hurt else 0.0, lift=1.0 if hurt else 0.0)
    out += dfig(u, 'banyan', 1380, f=1, layer=32, seed=71, neck=0.0)
    out += dfig(u, 'branch', 3300, f=1, layer=32, seed=72, neck=0.0)
    # the king walks out through the kitchen doorway, bow in hand
    if u < tt + 2.4:
        x = KING5 + max(0.0, min(1.0, (u - ta) / 4.2)) * (KDOOR + 90 - KING5)
        st, lift, bob = gait(u, 1.1, 0.7)
        out += dynfig(u, None, M.king(arm='side', bow_=True, stride=st, lift=lift), x, GY + bob, layer=44, seed=21,
                      s=1.0, f=1)
        out += door_occluder()
    return out


S6 = scene('arrows', start_v=V('arrows') - 0.3, build=b_park('day'), dyn=d_arrows, seed=7, speed=99999)
S6._cam = camk([(0.0, (0.5, 2850, 400))])
S6.post = light_post('day')


# ================================================================== S7 the bargain at the pond; the leaf; one deer goes
KB7, KR7 = 2120, 2620
WALKER = ('hind', 1720, 81)


def d_bargain(u, S):
    th, tl, tw = S.L(T('hard')), S.L(T('lot1')), S.L(T('walk1'))
    out = []
    nod = 0.35 * math.sin(math.pi * min(1, max(0, (u - th) / 0.9))) if u > th else 0.0
    out += dfig(u, 'banyan', KB7, f=1, layer=34, seed=71, neck=0.0, head=nod)
    out += dfig(u, 'branch', KR7, f=-1, layer=34, seed=72, neck=0.0, head=nod)
    watch = ease(u, tw, tw + 1.0, 0.0, 0.25) if u > tw else 0.0
    for i, (who, x, f, seed, d) in enumerate((('stag', 1380, 1, 91, 0), ('hind', 1540, 1, 92, 1), ('stag', 2860, -1, 93, 1),
                                              ('hind', 3040, -1, 94, 0), ('hind', 3200, -1, 95, 1))):
        out += dfig(u, who, x, GY - 22 * d, f=f, layer=26 - 2 * d, seed=seed, neck=0.0, sc=1.0 - 0.1 * d,
                    head=watch * (1 if f < 0 else 0.3))
    # the leaf falls to the walker's hooves; the walker looks down, then walks out to the right, alone
    who, x0, seed = WALKER
    out += leaf_fall(u, tl - 0.1, x0 + 120, GY + 4, dur=2.0)
    tgo = tw + 0.3
    if u < tgo:
        nk = ease(u, tl + 1.7, tl + 2.3, 0.0, 0.55) if u > tl + 1.7 else 0.0
        out += dfig(u, who, x0, GY + 8, f=1, layer=38, seed=seed, neck=nk)
    else:
        x = x0 + 230 * (u - tgo)
        out += walkdeer(u, who, x, f=1, y=GY + 8, layer=38, seed=seed, period=1.0)
    return out


S7 = scene('bargain', start_v=V('bargain') - 0.3, build=b_park('day'), dyn=d_bargain, seed=7, speed=99999)
S7._cam = camk([(0.0, (1.15, 2330, 450)), (S7.L(T('walk1')) + 0.6, (1.15, 2330, 450)),
                (S7.L(T('walk1')) + 3.4, (1.15, 3000, 450))])
S7.post = light_post('day')


# ================================================================== S8 grim, but fair: the empty block, then the calm park
def d_grim(u, S):
    out = herd(u, HERD_B, HB_X) + herd(u, HERD_R, HR_X, skip=(1,))
    out += dfig(u, 'banyan', 1380, f=1, layer=32, seed=71, neck=0.0)
    out += dfig(u, 'branch', 3300, f=1, layer=32, seed=72, neck=0.0)
    return out


S8 = scene('grim', start_v=V('grim') - 0.3, build=b_park('day'), dyn=d_grim, seed=7, speed=99999)
S8._cam = camk([(0.0, (1.0, 4330, 470)), (S8.L(T('grim_e')) + 0.1, (1.0, 4330, 470)),
                (S8.L(T('fair_e')) + 0.4, (0.42, 2500, 345))])
S8.post = light_post('day')


# ================================================================== S9 the lot falls on the doe
DOE9 = 3120


def d_fell(u, S):
    tf, tc = S.L(T('fell')), S.L(T('carrying'))
    out = []
    step = ease(u, tf + 2.3, tf + 2.9, 0.0, 1.0) if u > tf + 2.3 else 0.0
    for (who, x, f, seed, d) in (('stag', 2900, 1, 101, -1), ('hind', 3330, -1, 102, 1), ('hind', 3520, 1, 103, 0),
                                 ('stag', 2760, -1, 104, 0)):
        out += dfig(u, who, x + 70 * d * step, GY - (10 if d == 0 else 0), f=f, layer=26, seed=seed,
                    neck=0.9 if d == 0 else (0.9 - 0.7 * step))
    land = tf + 2.1
    out += leaf_fall(u, tf - 0.1, DOE9 + 150, GY + 6, dur=2.2)
    nk = 0.95
    look = 0.0
    if u > land:
        nk = ease(u, land, land + 0.6, 0.95, 0.55)
    if tc + 0.1 < u < tc + 2.0:
        look = 1.0          # the head snaps round to her own flank, then back to the leaf
    out += dfig(u, 'doe', DOE9, f=1, layer=32, seed=105, neck=nk, look=look)
    return out


S9 = scene('fell', start_v=V('fell') - 0.3, build=b_park('day'), dyn=d_fell, seed=7, speed=99999)
S9._cam = camk([(0.0, (1.15, 3170, 470)), (S9.L(T('carrying_e')) + 1.0, (1.45, 3180, 520))])
S9.post = light_post('day')


# ================================================================== S10 the doe asks her king; the lot is the lot
DOE10, BR10 = 2920, 3250


def d_went(u, S):
    tm, tl, tc = S.L(T('letmy')), S.L(T('lotis')), S.L(T('cannot'))
    out = []
    lx = 3030
    nd = 0.0
    if tm - 0.2 < u:
        nd = ease(u, tm - 0.2, tm + 0.5, 0.0, 0.92)
        lx = ease(u, tm + 0.6, tm + 1.5, 3030, 3085)
        if u > tm + 1.7:
            nd = ease(u, tm + 1.7, tm + 2.3, 0.92, 0.05)
    nb = 0.0
    hb = 0.0
    if u > tl - 0.2:
        nb = ease(u, tl - 0.2, tl + 0.5, 0.0, 0.62)
        if u > tl + 1.2:
            nb = ease(u, tl + 1.2, tl + 1.8, 0.62, 0.0)
            hb = ease(u, tl + 1.2, tl + 1.8, 0.0, -0.22)
    if u > tc - 0.1:
        nb = ease(u, tc - 0.1, tc + 0.6, 0.0, 0.95)
        hb = ease(u, tc - 0.1, tc + 0.6, -0.22, 0.0)
        lx = ease(u, tc + 0.7, tc + 1.6, 3085, 3000)
        if u > tc + 1.9:
            nb = ease(u, tc + 1.9, tc + 2.5, 0.95, 0.1)
    out += leaf_ground(lx)
    out += dfig(u, 'doe', DOE10, f=1, layer=32, seed=105, neck=nd)
    out += dfig(u, 'branch', BR10, f=-1, layer=34, seed=72, neck=nb, head=hb)
    return out


S10 = scene('went', start_v=V('went') - 0.3, build=b_park('day'), dyn=d_went, seed=7, speed=99999)
S10._cam = camk([(0.0, (1.5, 3110, 500))])
S10.post = light_post('day')


# ================================================================== S11 dusk: the doe goes to the Banyan Deer; card 1
BAN11, DOE11 = 1360, 1690


def d_sowent(u, S):
    tq, tg, tp = S.L(T('quiet')), S.L(T('gohome')), S.L(T('passed'))
    out = []
    t_arr = tq - 0.5
    # the doe walks in from the right with the leaf in her mouth, stops, lays it down
    if u < t_arr:
        x = DOE11 + 260 * (t_arr - u)
        out += walkdeer(u, 'doe', x, f=-1, layer=32, seed=105, period=0.95)
        # the leaf held by its stem in her mouth
        hx = x - 128
        out += leaf_items(hx, GY - 196, -0.4, s=1.1, L=60)
        lx = None
    else:
        nd = ease(u, t_arr, t_arr + 0.5, 0.0, 0.95) if u < t_arr + 0.9 else ease(u, t_arr + 0.9, t_arr + 1.5, 0.95, 0.0)
        tturn = tp + S.L(T('passed_e')) - S.L(T('passed')) + 1.0
        if u < tturn:
            out += dfig(u, 'doe', DOE11, f=-1, layer=32, seed=105, neck=nd)
        else:
            x = DOE11 + 200 * max(0.0, u - tturn - 0.2)
            out += walkdeer(u, 'doe', x, f=1, layer=32, seed=105, period=0.95)
        lx = DOE11 - 170
        if u < t_arr + 0.7:
            out += leaf_items(DOE11 - 128, ease(u, t_arr, t_arr + 0.7, GY - 196, GY - 6), -0.4 + 0.45 * ss((u - t_arr) / 0.7),
                              s=1.1, L=60)
            lx = None
    # the Banyan Deer: the leaf, her flank, far off to the right (three slow eases); then draws the leaf to himself
    nb, hb = 0.0, 0.0
    if u > tq:
        nb = snap(u, [(tq, 0.0)])
        nb = ease(u, tq, tq + 0.6, 0.0, 0.62)
        if u > tq + 0.9:
            nb = ease(u, tq + 0.9, tq + 1.5, 0.62, 0.25)
        if u > tq + 1.8:
            nb = ease(u, tq + 1.8, tq + 2.4, 0.25, 0.0)
            hb = ease(u, tq + 1.8, tq + 2.4, 0.0, -0.18)
    if u > tg - 0.1:
        nb = ease(u, tg - 0.1, tg + 0.6, 0.0, 0.95)
        hb = 0.0
        if u > tg + 1.6:
            nb = ease(u, tg + 1.6, tg + 2.2, 0.95, 0.1)
    if lx is not None:
        if u > tg + 0.6:
            lx = ease(u, tg + 0.6, tg + 1.5, DOE11 - 170, BAN11 + 80)
        out += leaf_ground(lx)
    out += dfig(u, 'banyan', BAN11, f=1, layer=34, seed=71, neck=nb, head=hb)
    return out


S11 = scene('sowent', start_v=V('sowent') - 0.3, build=b_park('dusk'), dyn=d_sowent, seed=7, speed=99999)
_t11 = lambda k: S11.L(T(k))
S11._cam = camk([(0.0, (1.3, 2000, 470)), (_t11('quiet') - 0.4, (1.3, 1560, 470))])
S11.post = light_post('dusk')
S11.texts = [card('Your turn has passed.', S11.L(T('passed')) - 0.05, size=92, x=1300, y=150, dur=1.4)]


# ================================================================== S12 he looks along his sleeping herd and goes alone
def d_didnot(u, S):
    out = []
    for i, (who, dx, f, s_, dy, seed) in enumerate(HERD_B):
        out += dfig(u, who, 1080 + dx * 0.9, GY + dy, f=f, layer=24 - (2 if dy < -5 else 0), seed=seed, sc=s_,
                    pose='rest', neck=0.55, head=0.25)
    out += leaf_ground(BAN11 + 80)
    t0 = 0.4
    tw = t0 + 1.6
    if u < tw:
        # he looks along his sleeping herd: the head lowers toward them and comes back up
        nk = ease(u, t0, t0 + 0.5, 0.0, 0.45) if u < t0 + 0.8 else ease(u, t0 + 0.8, t0 + 1.3, 0.45, 0.0)
        out += dfig(u, 'banyan', BAN11, f=1, layer=34, seed=71, neck=nk if u > t0 else 0.0)
    else:
        k = u - tw
        x = BAN11 + 240 * k
        sc = 1.0 - 0.35 * min(1.0, k / 3.0)
        out += walkdeer(u, 'banyan', x, f=1, y=GY - 60 * (1 - sc) / 0.35, layer=34, seed=71, period=1.1, sc=sc)
    return out


S12 = scene('didnot', start_v=V('didnot') - 0.3, build=b_park('dusk'), dyn=d_didnot, seed=7, speed=99999)
S12._cam = camk([(0.0, (1.35, 1380, 470))])
S12.post = light_post('dusk2')


# ================================================================== S13 the morning: shot 1's framing; the cook stops dead
def banyan_at_block(u, layer=30, ear=0.0, blk=1.0, stand=False, look=0.0):
    if stand:
        return dfig(u, 'banyan', DEER_AT_BLOCK + 10, f=-1, layer=layer, seed=9, neck=0.0)
    return dfig(u, 'banyan', DEER_AT_BLOCK, f=-1, layer=layer, seed=9, pose='rest', neck=0.0, block=blk, ear=ear)


def d_morning(u, S):
    th = S.L(T('himself'))
    out = banyan_at_block(u)
    stop = 1.4
    if u < stop:
        x = KDOOR + 70 - 95 * u
        st, lift, bob = gait(u, 0.7, 0.7)
        out += cook_at(u, x, stride=st, lift=lift, f=-1, layer=40)
    else:
        arm = 'hang' if u > th + 0.2 else 'side'
        bw = ease(u, th + 0.3, th + 1.0, 0.0, 0.1) if u > th + 0.3 else 0.0
        out += cook_at(u, KDOOR + 70 - 95 * stop, arm=arm, f=-1, layer=40, bow=bw)
    out += door_occluder()
    return out


S13 = scene('morning', start_v=V('morning') - 0.3, build=b_park('dawn'), dyn=d_morning, seed=7, speed=99999)
S13._cam = camk([(0.0, (1.52, 4505, 505))])
S13.post = light_post('dawn')


# ================================================================== S14 the cook runs for the king; his cloth falls
CLOTH_X = KDOOR - 40


def cloth_items(x, y=GY, L=36):
    P = smooth((x - 34, y - 2), (x - 10, y - 12), (x + 20, y - 8), (x + 36, y - 2), (x, y + 2), (x - 34, y - 2), n=30)
    return [('f', P, 1.0, L), ('w', P, M.CLOTH, 0.7, L), ('s', P, 1.8, 1.0, L + 1)]


def d_ran(u, S):
    out = banyan_at_block(u)
    x0 = KDOOR + 70 - 95 * 1.4
    if u < 0.25:
        out += cook_at(u, x0, arm='hang', f=-1, layer=40, bow=0.1)
    else:
        x = x0 + 260 * (u - 0.25)
        st, lift, bob = gait(u, 0.55, 0.9)
        out += dynfig(u, None, M.cook(arm='apron', far_arm='swing', stride=st, lift=lift, cloth=u < 0.7), x, GY + bob,
                      layer=40, seed=25, s=1.0, f=1)
    if u > 0.7:
        y = ease(u, 0.7, 1.1, GY - 230, GY)
        out += cloth_items(CLOTH_X, y)
    out += door_occluder()
    return out


S14 = scene('ran', start_v=V('ran') - 0.3, build=b_park('dawn'), dyn=d_ran, seed=7, speed=99999)
S14._cam = camk([(0.0, (1.52, 4505, 505))])
S14.post = light_post('dawn')


# ================================================================== S15 the home two-shot: the king's question
KING15 = 4150


def home_extras(u, cook=True, cloth=True):
    out = []
    if cloth:
        out += cloth_items(CLOTH_X)
    if cook:
        out += cook_at(u, KDOOR + 30, arm='hang', f=-1, layer=20, s=0.86)
        out += door_occluder(L=22)
    return out


def d_kingof(u, S):
    tk, tg, tw = S.L(T('kingof')), S.L(T('gave')), S.L(T('why'))
    out = banyan_at_block(u) + home_extras(u)
    x = KING15 - 70
    if u > tk:
        x = ease(u, tk, tk + 0.8, KING15 - 70, KING15)
    st = 0.0
    if tk < u < tk + 0.8:
        st, lift, bob = gait(u - tk, 1.6, 0.6)
    arm = 'side'
    if u > tg:
        arm = mix_hand('side', 'offer', (u - tg) / 0.6)
    if u > tw:
        arm = mix_hand('offer', 'open', (u - tw) / 0.5)
    out += king_at(u, x, arm=arm, f=1, stride=st, layer=44)
    return out


HOME_CAM = (1.25, 4430, 470)
S15 = scene('kingof', start_v=V('kingof') - 0.3, build=b_park('dawn'), dyn=d_kingof, seed=7, speed=99999)
S15._cam = camk([(0.0, HOME_CAM)])
S15.post = light_post('dawn')


# ================================================================== S16 closer: a mother's turn; card 2
def d_mother(u, S):
    tm, tc = S.L(T('mother')), S.L(T('came'))
    out = banyan_at_block(u) + home_extras(u, cook=False)
    out += king_at(u, KING15, arm='open', f=1, layer=44)
    # the thought: a small doe in grey line only in the sky above the wall, drawn and later un-drawn stroke by stroke
    t_end = tc + 2.6
    if u > tm:
        k = deer_kw('doe')
        k.pop('s')
        k['wa'] = 0.0
        F = deer(**k)
        sk = Sketch(117, speed=900)
        sk.on(6)
        sk.at(tm)
        place(sk, F, 4640, 400, s=0.56, f=-1, wash=False)
        dur = sk.t - tm
        uu = u if u < t_end else t_end - (u - t_end) * 1.6
        if uu > tm:
            its = at_time(sk.items, uu)
            out += [('s', it[1], it[2], it[3] * GREYL, it[4]) if it[0] == 's' else it for it in its]
    return out


S16 = scene('mother', start_v=V('mother') - 0.3, build=b_park('dawn'), dyn=d_mother, seed=7, speed=99999)
S16._cam = camk([(0.0, (1.6, 4430, 440)), (S16.L(T('came')) - 0.2, (1.72, 4440, 440))])
S16.post = light_post('dawn')
S16.texts = [card('So I came myself.', S16.L(T('came')) - 0.05, size=96, x=600, y=140, dur=1.3)]


# ================================================================== S17 he cannot speak; then kneels: "Rise. I spare you, and her."
def warm_k(u_global):
    """dawn warming to gold across shots 19 to 21 (and a little from 17)"""
    a, b = V('speak') - 0.3, V('onlythen')
    return min(1.0, max(0.0, (u_global - a) / max(1e-6, b - a)))


def d_speak(u, S):
    ts, tr, ta = S.L(T('speak')), S.L(T('rise')), S.L(T('andher'))
    out = banyan_at_block(u) + home_extras(u)
    if u < tr - 0.4:
        arm = mix_hand('open', 'heart', (u - ts - 0.2) / 0.7) if u > ts + 0.2 else 'open'
        bw = ease(u, ts + 0.5, ts + 1.3, 0.0, 0.14) if u > ts + 0.5 else 0.0
        out += king_at(u, KING15, arm=arm, f=1, layer=44, bow=bw)
    else:
        arm = 'knee'
        if u > tr - 0.1:
            arm = mix_hand('knee', 'kneeoffer', (u - tr + 0.1) / 0.5)
        if u > ta:
            arm = mix_hand('kneeoffer', 'knee', (u - ta - 0.3) / 0.6)
        tl = ease(u, ta, ta + 0.4, 0.0, -0.25) if ta < u < ta + 1.2 else (ease(u, ta + 1.2, ta + 1.6, -0.25, 0.0) if u > ta + 1.2 else 0.0)
        out += king_kneel_at(u, KING15 - 20, arm=arm, f=1, layer=44, tilt=tl)
    return out


S17 = scene('speak', start_v=V('speak') - 0.3, build=b_park('dawn'), dyn=d_speak, seed=7, speed=99999)
S17._cam = camk([(0.0, HOME_CAM)])
S17.post = light_post('dawn', warm=lambda u: 0.2 * warm_k(S17.start + u))


# ================================================================== S19 "And my herd?" "And the Branch herd?"
def d_didrise(u, S):
    tm, tsp, tb, tt = S.L(T('myherd')), S.L(T('sparethem')), S.L(T('branchherd')), S.L(T('themtoo'))
    ear = 0.35 * math.sin(math.pi * min(1, max(0, (u - 0.5) / 0.6))) if u > 0.5 else 0.0
    out = banyan_at_block(u, ear=ear) + home_extras(u, cook=False)
    # the Banyan herd, standing, all heads turned this way; the Branch herd with the Branch Deer and the doe
    out += herd(u, [(w, dx, 1, s_, dy, sd) for (w, dx, f, s_, dy, sd) in HERD_B], 1750, neck=0.0)
    out += herd(u, [(w, dx, 1, s_, dy, sd) for (w, dx, f, s_, dy, sd) in HERD_R], 3260, neck=0.0, sc=0.92)
    out += dfig(u, 'branch', 3640, f=1, layer=32, seed=72, neck=0.0)
    arm = 'knee'
    bw = 0.0
    if tsp < u < tsp + 0.9:
        bw = 0.12 * math.sin(math.pi * (u - tsp) / 0.9)
    if u > tt - 0.1:
        arm = mix_hand('knee', 'open', (u - tt + 0.1) / 0.6)
    out += king_kneel_at(u, KING15 - 20, arm=arm, f=1, layer=44, bow=bw)
    return out


S19 = scene('didrise', start_v=V('didrise') - 0.3, build=b_park('dawn'), dyn=d_didrise, seed=7, speed=99999)
_t19 = lambda k: S19.L(T(k))
S19._cam = camk([(0.0, (1.0, 4250, 470)), (_t19('myherd') - 0.3, (1.0, 4250, 470)), (_t19('myherd') + 0.6, (0.58, 3200, 440)),
                 (_t19('branchherd') - 0.3, (0.58, 3200, 440)), (_t19('branchherd') + 0.6, (0.46, 2950, 370))])
S19.post = light_post('dawn', warm=lambda u: 0.2 + 0.4 * warm_k(S19.start + u))


# ================================================================== S20 the widest: the deer beyond the walls, the birds, the fish
def d_beyond(u, S):
    tb, tbi, tf = S.L(T('beyond')), S.L(T('birds')), S.L(T('fish'))
    out = banyan_at_block(u) + home_extras(u, cook=False)
    out += herd(u, [(w, dx, 1, s_, dy, sd) for (w, dx, f, s_, dy, sd) in HERD_B], 2150, neck=0.0)
    out += herd(u, [(w, dx, 1, s_, dy, sd) for (w, dx, f, s_, dy, sd) in HERD_R], 3260, neck=0.0, sc=0.92)
    out += dfig(u, 'branch', 3640, f=1, layer=32, seed=72, neck=0.0)
    # the far hill in grey line above the wall at the left, five tiny deer on its ridge
    if u > tb:
        sk = Sketch(121, speed=2600)
        sk.on(1)
        sk.at(tb + 0.1)
        sk.add(smooth((0, WALL_TOP - 6), (300, 330), (700, 270), (1100, 310), (1500, WALL_TOP - 6)), w=2.0)
        for i, x in enumerate((420, 560, 700, 840, 980)):
            yr = float(np.interp(x, [0, 300, 700, 1100, 1500], [WALL_TOP - 6, 330, 270, 310, WALL_TOP - 6]))
            place(sk, deer(pose='stand', col=(200, 200, 200)), x, yr + 26, s=0.16, f=1 if i % 2 else -1, wash=False)
        its = at_time(sk.items, u)
        out += [('s', it[1], it[2], it[3] * GREYL, it[4]) if it[0] == 's' else it for it in its]
    if u > tbi:
        k = min(1.0, (u - tbi) / 0.6)
        pts = [(400 + 380 * i, 120 + 50 * (i % 3)) for i in range(8)][:max(1, int(8 * k))]
        out += birds_items(u - tbi, pts, L=6, s=1.6, rise=1.0)
    if u > tf:
        px, py = POND[0], POND[1]
        for j, dx in enumerate((-60, 60)):
            t0 = tf + 0.25 * j
            if u > t0:
                r = 14 + 90 * min(1.0, (u - t0) / 1.6)
                a = max(0.0, 1 - (u - t0) / 2.0)
                out.append(('s', ell(px + dx, py, r, r * 0.16), 1.4, a, 7))
                if u < t0 + 0.5:
                    out.append(('s', arc(px + dx, py - 4, 16, 9, 200, 340, 12), 2.0, 1.0, 7))
    tl = 0.0
    for t_, v_ in ((tb, -0.12), (tbi, -0.32), (tf, 0.12)):
        if u > t_:
            tl = ease(u, t_, t_ + 0.5, tl, v_)
    out += king_kneel_at(u, KING15 - 20, arm='open', f=1, layer=44, tilt=tl)
    return out


S20 = scene('beyond', start_v=V('beyond') - 0.3, build=b_park('dawn'), dyn=d_beyond, seed=7, speed=99999)
S20._cam = camk([(0.0, (0.4, 2500, 335))])
S20.post = light_post('dawn', warm=lambda u: 0.6 + 0.3 * warm_k(S20.start + u))


# ================================================================== S21 "All of them." card 3; he lifts his head and rises
def d_allof(u, S):
    t1, t2, to = S.L(T('allof1')), S.L(T('allof2')), S.L(T('onlythen'))
    out = home_extras(u)
    lift_t = to + 0.4
    up_t = S.L(T('onlythen_e')) + 0.3
    if u < lift_t:
        out += banyan_at_block(u)
    elif u < up_t:
        out += banyan_at_block(u, blk=1.0 - ss((u - lift_t) / max(0.3, up_t - lift_t - 0.2)))
    else:
        out += banyan_at_block(u, stand=True)
    if u < up_t:
        arm = 'kneeoffer'
        if u > t1:
            arm = mix_hand('kneeoffer', 'open', (u - t1) / 0.6)
        out += king_kneel_at(u, KING15 - 20, arm=arm, f=1, layer=44, bow=ease(u, t1, t1 + 0.6, 0.0, 0.06) if u > t1 else 0.0)
    else:
        out += king_at(u, KING15 - 30, arm='side', f=1, layer=44)
    return out


S21 = scene('allof', start_v=V('allof1') - 0.3, build=b_park('dawn'), dyn=d_allof, seed=7, speed=99999)
S21._cam = camk([(0.0, HOME_CAM)])
S21.post = light_post('dawn', warm=lambda u: 0.9 + 0.1 * warm_k(S21.start + u))
S21.texts = [card('All of them.', S21.L(T('allof2')) - 0.05, size=96, x=900, y=165, dur=1.0)]


# ================================================================== S22 spring: the fawn
def d_spring(u, S):
    out = []
    t0 = 0.6
    x = 3226 + ease(u, t0, t0 + 1.2, 0, 52)
    st = math.sin(2 * math.pi * (u - t0) / 0.6) if t0 < u < t0 + 1.2 else 0.0
    out += dfig(u, 'doe', 3120, f=1, layer=32, seed=105, neck=0.1)
    out += dfig(u, 'fawn', x, f=1, layer=34, seed=131, stride=st)
    out += dfig(u, 'branch', 3560, f=-1, layer=30, seed=72, neck=0.15, head=0.1)
    return out


S22 = scene('spring', start_v=V('spring') - 0.3, build=b_park('spring', spring=True), dyn=d_spring, seed=7, speed=99999)
S22._cam = camk([(0.0, (1.4, 3280, 480)), (S22.L(T('spring_e')) + 1.0, (1.6, 3260, 510))])
S22.post = light_post('spring')


# ================================================================== S23 the whole park in spring: one herd, the open gate
MIXED = [('hind', 260, 1, 0.9, -12, 141), ('stag', 520, -1, 1.0, 0, 142), ('hind', 2700, 1, 0.94, -10, 143),
         ('stag', 2880, -1, 1.0, 2, 144), ('hind', 4180, 1, 1.0, 0, 145), ('stag', 3000, 1, 0.92, -12, 146),
         ('hind', 3800, -1, 1.0, 0, 147), ('hind', 4050, 1, 0.95, -10, 148), ('stag', 520 + 2200, 1, 0.9, -14, 149)]


def d_safe(u, S):
    tc = S.L(T('count'))
    out = []
    for i, (who, x, f, s_, dy, seed) in enumerate(MIXED):
        out += dfig(u, who, x, GY + dy, f=f, layer=24, seed=seed, sc=s_, neck=0.92 + 0.08 * math.sin(u * 0.6 + i))
    out += dfig(u, 'branch', 3300, f=1, layer=30, seed=72, neck=0.9)
    out += dfig(u, 'doe', 3520, f=1, layer=32, seed=105, neck=0.9)
    out += dfig(u, 'fawn', 3600, f=1, layer=34, seed=131)
    out += dfig(u, 'banyan', 1380, f=1, layer=34, seed=71, neck=0.0)
    out += gate_items(0.0, L=10)
    if u > tc:
        out += birds_items(u, [(800, 160), (1500, 120), (2600, 180), (3300, 110), (3900, 150)], L=6, s=1.6, rise=0.6)
        r = 14 + 90 * ((u - tc) % 2.4) / 2.4
        out.append(('s', ell(POND[0] + 30, POND[1], r, r * 0.16), 1.4, max(0, 1 - ((u - tc) % 2.4) / 2.4), 7))
    # one small bird sitting on the clean block
    out += [('s', P, 1.8, 1.0, 40) for P in bird_lines(BLOCK_X + 10, BLOCK_TOP - 14, 0.7, -0.6)]
    out.append(('w', ellpoly(BLOCK_X + 10, BLOCK_TOP - 8, 9, 6, 10), (150, 120, 100), 0.6, 40))
    out.append(('s', ell(BLOCK_X + 10, BLOCK_TOP - 8, 9, 6), 1.6, 1.0, 40))
    return out


S23 = scene('safe', start_v=V('safe') - 0.3, build=b_park('spring', spring=True), dyn=d_safe, seed=7, speed=99999)
S23._cam = camk([(0.0, (1.25, 1420, 470)), (S23.L(T('count')) - 0.2, (1.25, 1420, 470)),
                 (S23.L(T('count_e')) + 1.4, (0.4, 2480, 335))])
S23.post = light_post('spring')


# ================================================================== S24 end card
S24 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=29)
S24.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S24.L(T('subscribe')) + 0.55, dur=1.0)]

SCENES.sort(key=lambda s: s.start)
