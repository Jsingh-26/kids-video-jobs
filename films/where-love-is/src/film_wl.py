"""Wisdom Tales: Where Love Is (Leo Tolstoy, 'Where Love Is, God Is', 1885). 16:9, 24 fps, pen line + soft wash. Machinery
from the earlier Wisdom Tales; Martin, the three visitors and the boots in figs_wl.py."""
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
# Where Love Is (Wisdom Tales). Everything above this line is the shared machinery of the earlier Wisdom Tales films.
# Shot numbers follow /mnt/project-files/wisdom-tales/where-love-is/story-plan.md section 5.
# ##################################################################################################################
import figs_wl as M
from figs_wl import ARM_HANDS as AH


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


def fig(u, f, x, y, s, fl=1, layer=40, seed=7, tilt=0.0, bow=0.0, seated=False):
    kw = dict(M.SEAT_KW) if seated else {}
    if seated:
        kw['tilt'] = tilt
        kw['bow'] = bow
        return dynfig(u, None, f, x, y, layer=layer, seed=seed, s=s, f=fl, **kw)
    return dynfig(u, None, f, x, y, layer=layer, seed=seed, s=s, f=fl, tilt=tilt, bow=bow)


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


# ================================================================== location A: the basement room, cut open
FL = 760            # floor (about 70 percent down)
CEIL = 150
RX0, RX1 = 100, 1820
WIN_A = (250, 236, 560, 372)     # the one small window, high in the wall (sill about 35 percent down)
GA = 318                         # the street's snow line seen through it
STOOL = (660, 640)
TABLE = (820, 1060, 640)
LAMP = (880, 640)
CHAIR = (1130, 650)
STOVE = (1230, 1340)
SHELF = (1360, 1470, 440)
BENCH = (1440, 1600, 664)
PEG = (1660, 452)
DOOR = (1700, 330, 1810, 600)
PLASTER = (200, 186, 166)
LAMPPOS = (LAMP[0], LAMP[1] - 70)


def steps_y(x):
    """height of the floor or step under x (four steps up to the door landing at y 600)"""
    if x < 1610:
        return FL
    k = min(4, int((x - 1610) // 40) + 1)
    return FL - 40 * k


def b_room(pre=True, t0=0.0, coat_on_peg=True):
    def b(sk, S):
        i0 = len(sk.items)
        sk.at(t0)
        sk.on(0)
        sk.wash(rect(RX0, CEIL, RX1, FL), PLASTER, 0.42, dur=0.8)
        sk.wash(rect(-800, -400, 2800, CEIL - 20), (150, 140, 128), 0.5, dur=0.6)
        sk.wash(rect(-800, CEIL - 20, RX0, FL), (150, 140, 128), 0.5, dur=0.4)
        sk.wash(rect(RX1, CEIL - 20, 2800, FL), (150, 140, 128), 0.5, dur=0.4)
        sk.on(5)
        # floor first, then the walls and the ceiling
        sk.add(seg((RX0 - 40, FL), (RX1 + 40, FL)), w=3.0, dur=0.5)
        sk.wash(rect(-800, FL, 2800, 1400), (150, 124, 96), 0.42, dur=0.6)
        for k in range(7):
            sk.add(seg((RX0 + 80 + 240 * k, FL + 30 + 6 * (k % 2)), (RX0 + 220 + 240 * k, FL + 30 + 6 * (k % 2))), w=1.3, a=0.45, dur=0.05, adv=0.4)
        sk.add(seg((RX0, CEIL), (RX0, FL)), w=2.6, dur=0.3)
        sk.add(seg((RX1, CEIL), (RX1, FL)), w=2.6, dur=0.3)
        sk.add(seg((RX0 - 40, CEIL), (RX1 + 40, CEIL)), w=3.2, dur=0.4)
        sk.add(seg((RX0 - 40, CEIL - 14), (RX1 + 40, CEIL - 14)), w=2.0, dur=0.3)
        # the window, high in the left wall: the street's snow line and the air above it
        x0, y0, x1, y1 = WIN_A
        sk.on(1)
        sk.wash(rect(x0, y0, x1, GA), (206, 218, 226), 0.55, dur=0.4)
        sk.wash(rect(x0, GA, x1, y1), (236, 242, 246), 0.6, dur=0.4)
        sk.add(smooth((x0, GA + 2), ((x0 + x1) / 2, GA - 3), (x1, GA + 1)), w=1.8, dur=0.3)
        sk.on(6)
        frame_lines(sk, x0, y0, x1, y1, w=2.8)
        frame_lines(sk, x0 - 12, y0 - 12, x1 + 12, y1 + 12, w=2.0)
        sk.add(seg((x0 - 24, y1 + 14), (x1 + 24, y1 + 14)), w=2.6, dur=0.2)        # sill
        # the cold square of window light on the floor (day only: the post tint carries the others)
        # workbench under the window: top, legs, an awl, a hammer, a boot on its last
        sk.on(8)
        sk.add(seg((220, 610), (600, 610)), w=3.0, dur=0.3)
        sk.add(seg((220, 628), (600, 628)), w=2.0, dur=0.2)
        top = rect(220, 610, 600, 628)
        sk.occ(top)
        sk.wash(top, (150, 108, 70), 0.6)
        for x in (240, 580):
            sk.add(seg((x, 628), (x, FL)), w=2.6, dur=0.1)
        sk.add(seg((300, 604), (360, 600)), w=2.0, dur=0.05)                          # awl
        sk.add(ell(296, 604, 5, 4), w=1.6, dur=0.03)
        sk.add(seg((390, 606), (440, 590)), w=2.2, dur=0.05)                          # hammer
        sk.add(np.vstack([rect(436, 580, 452, 596), [(436, 580)]]), w=2.0, dur=0.05)
        boot = np.array([(500, 610), (500, 560), (522, 560), (524, 596), (556, 600), (558, 610)], float)
        sk.occ(boot)
        sk.add(np.vstack([boot, boot[:1]]), w=2.2, dur=0.2)
        sk.wash(boot, (70, 60, 54), 0.6)
        # the stool (drawn before anyone sits on it)
        sx, sy = STOOL
        sk.add(seg((sx - 46, sy), (sx + 46, sy)), w=3.0, dur=0.2)
        for dx in (-38, 38):
            sk.add(seg((sx + dx, sy), (sx + dx * 1.2, FL)), w=2.4, dur=0.1)
        sk.wash(rect(sx - 46, sy - 6, sx + 46, sy + 8), (150, 108, 70), 0.6)
        # the table, the lamp, the book; the chair
        tx0, tx1, ty = TABLE
        sk.on(30)
        tt = rect(tx0, ty, tx1, ty + 18)
        sk.occ(tt)
        sk.add(np.vstack([tt, tt[:1]]), w=2.8, dur=0.3)
        sk.wash(tt, (150, 108, 70), 0.6)
        for x in (tx0 + 16, tx1 - 16):
            L_ = rect(x - 6, ty + 18, x + 6, FL)
            sk.occ(L_)
            sk.add(seg((x - 6, ty + 18), (x - 6, FL)), w=2.4, dur=0.1)
            sk.add(seg((x + 6, ty + 18), (x + 6, FL)), w=2.4, dur=0.1)
            sk.wash(L_, (150, 108, 70), 0.5)
        lx, ly = LAMP
        base = np.array([(lx - 24, ly), (lx + 24, ly), (lx + 14, ly - 16), (lx - 14, ly - 16)], float)
        sk.occ(base)
        sk.add(np.vstack([base, base[:1]]), w=2.2, dur=0.1)
        sk.wash(base, (120, 100, 80), 0.6)
        glass = smooth((lx - 10, ly - 16), (lx - 18, ly - 40), (lx - 10, ly - 66), (lx + 10, ly - 66), (lx + 18, ly - 40), (lx + 10, ly - 16))
        sk.add(glass, w=1.8, dur=0.2)
        sk.add(seg((lx - 12, ly - 72), (lx + 12, ly - 72)), w=1.8, dur=0.05)
        bk = rect(950, ty - 26, 1040, ty)
        sk.occ(bk)
        sk.add(np.vstack([bk, bk[:1]]), w=2.4, dur=0.15)
        sk.add(seg((954, ty - 13), (1036, ty - 13)), w=1.2, a=0.5, dur=0.05)
        sk.wash(bk, (110, 70, 56), 0.6)
        sk.on(9)
        cx, cy = CHAIR
        sk.add(seg((cx - 40, cy), (cx + 40, cy)), w=3.0, dur=0.15)
        sk.add(seg((cx + 40, cy), (cx + 44, cy - 150)), w=2.6, dur=0.15)
        sk.add(seg((cx + 52, cy), (cx + 56, cy - 150)), w=2.2, dur=0.1)
        for dx in (-34, 40):
            sk.add(seg((cx + dx, cy), (cx + dx, FL)), w=2.4, dur=0.08)
        sk.wash(rect(cx - 40, cy - 6, cx + 44, cy + 8), (150, 108, 70), 0.6)
        # the stove, its pipe, the kettle; the shelf with two tea glasses
        s0, s1 = STOVE
        sk.on(10)
        body = rect(s0, 560, s1, 728)
        sk.occ(body)
        sk.add(np.vstack([body, body[:1]]), w=3.0, dur=0.3)
        sk.wash(body, (80, 76, 74), 0.6)
        for x in (s0 + 10, s1 - 10):
            sk.add(seg((x, 728), (x, FL)), w=2.6, dur=0.05)
        sk.add(seg((s0 - 8, 560), (s1 + 8, 560)), w=3.0, dur=0.1)
        mouth = rect(s0 + 30, 650, s1 - 30, 690)
        sk.add(np.vstack([mouth, mouth[:1]]), w=2.2, dur=0.1)
        sk.wash(mouth, (224, 138, 60), 0.85)
        px = (s0 + s1) / 2 + 20
        sk.add(seg((px - 14, 560), (px - 14, CEIL)), w=2.6, dur=0.2)
        sk.add(seg((px + 14, 560), (px + 14, CEIL)), w=2.6, dur=0.2)
        sk.wash(rect(px - 14, CEIL, px + 14, 560), (80, 76, 74), 0.5)
        kx = s0 + 36
        kettle = smooth((kx - 26, 560), (kx - 30, 536), (kx - 14, 520), (kx + 14, 520), (kx + 30, 536), (kx + 26, 560))
        sk.occ(np.vstack([kettle, [(kx - 26, 560)]]))
        sk.add(kettle, w=2.4, dur=0.15)
        sk.add(smooth((kx + 26, 540), (kx + 44, 528), (kx + 52, 514)), w=2.2, dur=0.05)
        sk.add(arc(kx, 516, 16, 14, 190, 350), w=2.0, dur=0.05)
        sk.wash(np.vstack([kettle, [(kx - 26, 560)]]), (110, 100, 96), 0.6)
        sx0, sx1, sy = SHELF
        sk.add(seg((sx0, sy), (sx1, sy)), w=2.8, dur=0.1)
        sk.add(seg((sx0 + 10, sy), (sx0 + 30, sy + 24)), w=1.8, dur=0.05)
        sk.add(seg((sx1 - 10, sy), (sx1 - 30, sy + 24)), w=1.8, dur=0.05)
        sk.wash(rect(sx0, sy - 4, sx1, sy + 6), (150, 108, 70), 0.6)
        # the corner bench against the back wall
        b0, b1, by = BENCH
        sk.on(7)
        sk.add(seg((b0, by), (b1, by)), w=3.0, dur=0.2)
        sk.add(seg((b0, by + 14), (b1, by + 14)), w=2.0, dur=0.1)
        for x in (b0 + 12, b1 - 12):
            sk.add(seg((x, by + 14), (x, FL)), w=2.4, dur=0.05)
        sk.wash(rect(b0, by, b1, by + 14), (150, 108, 70), 0.6)
        # four steps up to the plank door; the coat peg (and the coat) beside it
        sk.on(9)
        P = [(1610, FL)]
        for k in range(4):
            x = 1610 + 40 * k
            P += [(x, FL - 40 * (k + 1)), (x + 40, FL - 40 * (k + 1))]
        P += [(RX1, FL - 160)]
        sk.add(np.array(P, float), w=2.6, dur=0.4)
        sk.wash(np.array(P + [(RX1, FL)], float), (150, 108, 70), 0.5)
        d0, d1, d2, d3 = DOOR
        D_ = rect(d0, d1, d2, d3)
        sk.add(np.vstack([D_, D_[:1]]), w=2.8, dur=0.3)
        for k in range(1, 4):
            sk.add(seg((d0 + 27 * k, d1 + 6), (d0 + 27 * k, d3 - 4)), w=1.3, a=0.55, dur=0.04)
        sk.add(ell(d2 - 16, (d1 + d3) / 2, 4, 4), w=2.0, dur=0.03)
        sk.wash(D_, (140, 104, 70), 0.55)
        px_, py_ = PEG
        sk.add(seg((px_ - 4, py_), (px_ + 12, py_ - 6)), w=3.0, dur=0.05)
        if coat_on_peg:          # Martin's old brown coat on its peg (until shot 11)
            sk.on(12)
            for it in coat_on_peg_items(L=12):
                if it[0] == 's':
                    sk.layer = it[-1]
                    sk.add(it[1], w=it[2], a=it[3], dur=0.2)
                elif it[0] == 'f':
                    sk.layer = it[-1]
                    sk.occ(it[1])
                else:
                    sk.layer = it[-1]
                    sk.wash(it[1], it[2], it[3])
        if not pre:          # shot 3 draws the whole room inside its first 2.6 s (it is short, and the Short uses it)
            sk.squeeze(i0, t0, t0 + 2.6)
        if pre:
            pre_items(sk, i0)
    return b


def coat_on_peg_items(L=12, a=1.0):
    px, py = PEG
    P = smooth((px - 6, py), (px - 40, py + 30), (px - 52, py + 120), (px - 46, py + 200), (px + 40, py + 204),
               (px + 48, py + 120), (px + 30, py + 30), (px - 6, py))
    return [('f', P, a, L), ('w', P, M.COATB, 0.66 * a, L), ('s', P, 2.4, a, L + 1),
            ('s', smooth((px + 2, py + 10), (px + 6, py + 100), (px + 2, py + 196)), 1.4, 0.6 * a, L + 1)]


def window_boots_A(u, kind, x, phase, walking=True, f=1, stop=False):
    """boots in the small room window (knee at the window top)"""
    return M.boots_items(x, GA, 0.42, kind, phase, walking=walking, f=f, L=2, knee=GA - WIN_A[1] + 4, stop=stop)


def lamp_items(u, lit=1.0, L=31):
    lx, ly = LAMP
    out = []
    if lit > 0.01:
        fl = smooth((lx, ly - 22), (lx - 6, ly - 34), (lx, ly - 52), (lx + 6, ly - 34), (lx, ly - 22))
        out += [('w', fl, (240, 170, 70), 0.95 * lit, L), ('s', fl, 1.4, lit, L)]
        out.append(('w', ellpoly(lx, ly - 30, 70, 60, 24), LAMPG, 0.35 * lit, 2))
    return out


LAMPG = M.LAMPG


def window_A_dark(col=(40, 52, 92), a=0.62):
    """the high window at night (a dark blue square) or at dawn (grey-blue)"""
    x0, y0, x1, y1 = WIN_A
    return [('w', rect(x0, y0, x1, y1), col, a, 2)]


def corner_shadow(a=0.5):
    """the corner between the stove and the steps: the darkest wash in the night room (shots 16, 20)"""
    return [('w', ellpoly(1520, 610, rx, ry, 30), (60, 50, 44), a * 0.14, 3)
            for rx, ry in ((240, 270), (200, 230), (160, 190), (120, 150), (80, 110))]


def room_glows(lit=1.0, corner=0.0, stove=0.6):
    def g(u):
        out = []
        if lit > 0:
            out.append((LAMP[0], LAMP[1] - 40, 300 * lit))
        if stove > 0:
            out.append(((STOVE[0] + STOVE[1]) / 2, 670, 90 * stove))
        if corner > 0:
            out.append(((BENCH[0] + BENCH[1]) / 2, 560, 330 * corner))
        return out
    return g


def martin_at_table(u, arm='page', eyes='open', tilt=0.0, bow=0.0, layer=20, mouth='flat'):
    cx, cy = CHAIR
    return fig(u, M.martin_seated(arm=arm, eyes=eyes, mouth=mouth, legh=FL - cy), cx, cy, 0.9, -1, layer=layer,
               seed=11, tilt=tilt, bow=bow, seated=True)


def martin_on_stool(u, arm='onknee', eyes='open', tilt=0.0, bow=0.0, layer=20):
    sx, sy = STOOL
    return fig(u, M.martin_seated(arm=arm, eyes=eyes, legh=FL - sy), sx + 30, sy, 0.9, -1, layer=layer, seed=11,
               tilt=tilt, bow=bow, seated=True)


# ================================================================== location B: the window, framed tight from inside
WB = (560, 200, 1360, 640)       # the glass
GB = 450                         # snow line outside
BENCHB = 840                     # the bench top along the lower edge
MB = (1530, 1360)                # Martin's feet (only his head and shoulder show above the bench top)
MS = 2.6
BOOTS_S = 1.34                   # boots in the window (the thumbnail shows them larger and closer)


def b_window(pre=True, paper=False, t0=0.0):
    """paper: the hook's insert, drawn stroke by stroke on plain paper"""
    def b(sk, S):
        i0 = len(sk.items)
        x0, y0, x1, y1 = WB
        sk.at(t0)
        sk.on(1)
        if not paper:
            sk.wash(rect(x0, y0, x1, GB), (206, 218, 226), 0.55, dur=0.4)
        sk.wash(rect(x0, GB, x1, y1), (236, 242, 246), 0.45 if not paper else 0.3, dur=0.4)
        sk.add(smooth((x0, GB + 3), (760, GB - 4), (1000, GB + 2), (1200, GB - 3), (x1, GB + 2)), w=2.2, dur=0.4)
        for (a_, b_) in ((620, 700), (860, 960), (1140, 1220)):
            sk.add(seg((a_, GB + 40 + (a_ % 3) * 6), (b_, GB + 44 + (a_ % 3) * 6)), w=1.2, a=0.4, dur=0.05, adv=0.4)
        wall_frame(sk, (x0, y0, x1, y1), (-400, -300, 2400, 1400), PLASTER, 0.42 if not paper else 0.0, 8)
        sk.on(9)
        frame_lines(sk, x0, y0, x1, y1, w=3.4, d=0.5)
        frame_lines(sk, x0 - 22, y0 - 22, x1 + 22, y1 + 22, w=2.4, d=0.4)
        sk.add(seg((x0 - 40, y1 + 30), (x1 + 40, y1 + 30)), w=3.0, dur=0.3)       # sill
        if not paper:
            sk.wash(rect(x0 - 22, y0 - 22, x1 + 22, y0), (150, 108, 70), 0.45)
            sk.wash(rect(x0 - 22, y1, x1 + 22, y1 + 30), (150, 108, 70), 0.45)
        # the latch on the right side of the frame
        sk.add(np.vstack([rect(x1 - 30, 380, x1 - 6, 410), [(x1 - 30, 380)]]), w=2.0, dur=0.05)
        # the bench top along the lower edge: it hides everything of Martin below the shoulder
        sk.on(60)
        bt = rect(-200, BENCHB, 2200, 1400)
        sk.occ(bt)
        sk.add(seg((-200, BENCHB), (2200, BENCHB)), w=3.0, dur=0.4)
        sk.add(seg((-200, BENCHB + 22), (2200, BENCHB + 22)), w=2.0, dur=0.3)
        sk.wash(bt, (150, 108, 70), 0.55 if not paper else 0.3)
        sk.add(seg((380, BENCHB - 8), (500, BENCHB - 14)), w=2.4, dur=0.05)            # awl
        sk.add(seg((620, BENCHB - 6), (740, BENCHB - 30)), w=2.6, dur=0.05)            # hammer
        sk.add(np.vstack([rect(732, BENCHB - 46, 762, BENCHB - 20), [(732, BENCHB - 46)]]), w=2.2, dur=0.05)
        if paper:        # the hook's insert draws fast: window, snow line and bench top inside the first 2 s
            sk.squeeze(i0, 0.0, 1.7)
        if pre:
            pre_items(sk, i0)
    return b


def martin_B(u, tilt=0.0, arm='loose', stand=0.0, bow=0.0, eyes='open', mouth='flat', layer=50, dx=0.0):
    x, y = MB
    return dynfig(u, None, M.martin(arm=arm, eyes=eyes, mouth=mouth), x + dx, y - stand, layer=layer, seed=13, s=MS, f=-1,
                  tilt=tilt, bow=bow)


def boots_B(u, kind, x, phase, walking=True, f=1, stop=False, L=3):
    return M.boots_items(x, GB, BOOTS_S * (1.0 if kind != 'child' else 1.2), kind, phase, walking=walking, f=f, L=L, stop=stop)


def lamp_dot_B(L=61):
    x, y = 1800, BENCHB - 40
    return [('w', ellpoly(x, y, 26, 26, 20), (240, 170, 70), 0.85, L), ('w', ellpoly(x, y, 120, 90, 24), LAMPG, 0.3, L)]


def glows_B(lamp=True, street=0.0):
    def g(u):
        out = [(1800, BENCHB - 40, 420)] if lamp else []
        if street > 0:
            out.append((1060, GB - 60, 320 * street))
        return out
    return g


# ================================================================== location C: the street in snow
GC = 700
WIN_C = (400, 630, 560, 694)
STEPS_C = (600, 724)


def town_house(sk, x, w, h, roof=90):
    y = GC - 10
    body = rect(x, y - h, x + w, y)
    sk.occ(body)
    sk.add(np.vstack([body, body[:1]]), w=2.4, dur=0.3)
    sk.wash(body, (214, 196, 170), 0.45)
    R = np.array([(x - 24, y - h), (x + w / 2, y - h - roof), (x + w + 24, y - h)], float)
    sk.occ(np.vstack([R, R[:1]]))
    sk.add(R, w=2.6, dur=0.2)
    sk.wash(R, (150, 110, 92), 0.5)
    snow = smooth((x - 26, y - h), (x + w * 0.25, y - h - roof * 0.5), (x + w / 2, y - h - roof - 6),
                  (x + w * 0.75, y - h - roof * 0.5), (x + w + 26, y - h))
    sk.add(snow + (0, -8), w=1.8, dur=0.15)
    sk.wash(np.vstack([snow + (0, -10), (R[::-1] + (0, 2))]), (250, 252, 255), 0.0)
    for k in range(2):
        wx = x + w * (0.22 + 0.4 * k)
        Wn = rect(wx, y - h * 0.7, wx + w * 0.18, y - h * 0.4)
        sk.add(np.vstack([Wn, Wn[:1]]), w=2.0, dur=0.08)
        sk.wash(Wn, (150, 160, 180), 0.5)


def street_lamp(sk, x, y=GC):
    sk.add(seg((x, y), (x, y - 330)), w=3.0, dur=0.2)
    sk.add(seg((x - 16, y), (x + 16, y)), w=2.6, dur=0.05)
    box = np.array([(x - 18, y - 330), (x + 18, y - 330), (x + 24, y - 380), (x - 24, y - 380)], float)
    sk.add(np.vstack([box, box[:1]]), w=2.2, dur=0.1)
    sk.add(np.array([(x - 28, y - 380), (x, y - 400), (x + 28, y - 380)], float), w=2.2, dur=0.05)
    sk.wash(box, (230, 226, 200), 0.5)


def bare_tree(sk, x, y=GC, h=380):
    sk.add(smooth((x, y), (x - 6, y - h * 0.4), (x + 4, y - h * 0.7), (x - 2, y - h)), w=3.2, dur=0.3)
    for (a, l, yy) in ((-0.9, 0.35, 0.45), (0.8, 0.3, 0.55), (-0.6, 0.3, 0.7), (0.7, 0.25, 0.8), (-0.3, 0.2, 0.9)):
        y0 = y - h * yy
        sk.add(smooth((x, y0), (x + math.sin(a) * h * l * 0.5, y0 - h * l * 0.4), (x + math.sin(a) * h * l, y0 - h * l * 0.75)),
               w=2.0, dur=0.08, adv=0.5)


def b_street(pre=True, t0=0.0):
    def b(sk, S):
        i0 = len(sk.items)
        sk.at(t0)
        sk.on(0)
        sk.wash(rect(-800, -400, 2800, GC), (196, 210, 222), 0.4, dur=0.8)
        sk.on(4)
        # the snow ground line first
        sk.add(smooth((-600, GC + 2), (300, GC - 4), (1000, GC + 3), (1800, GC - 3), (2600, GC + 2)), w=2.8, dur=0.6)
        sk.wash(rect(-800, GC, 2800, 1400), (236, 242, 246), 0.5, dur=0.4)
        for k in range(9):
            x = -400 + 330 * k
            sk.add(smooth((x, GC + 40 + 10 * (k % 3)), (x + 60, GC + 36 + 10 * (k % 3)), (x + 130, GC + 42 + 10 * (k % 3))), w=1.3, a=0.4, dur=0.04, adv=0.4)
        # the plain house wall at the left (Martin's house)
        sk.on(6)
        wall = rect(-600, 180, 720, GC)
        sk.occ(wall)
        sk.add(seg((720, 180), (720, GC)), w=2.8, dur=0.3)
        sk.add(smooth((-600, 180), (720, 180)), w=2.8, dur=0.3)
        sk.add(smooth((-600, 168), (200, 160), (740, 168)), w=2.0, dur=0.2)                  # snow on the eave
        sk.wash(wall, (214, 200, 176), 0.5)
        for k in range(5):
            sk.add(seg((-500 + 260 * k, 300 + 40 * (k % 2)), (-440 + 260 * k, 300 + 40 * (k % 2))), w=1.2, a=0.4, dur=0.04)
        # the town behind: three houses, a street lamp, a bare tree
        sk.on(2)
        town_house(sk, 900, 260, 240)
        town_house(sk, 1230, 300, 300, 110)
        town_house(sk, 1620, 240, 220)
        sk.on(3)
        street_lamp(sk, 1150)
        bare_tree(sk, 1950)
        sk.on(7)
        # railing and the steps going down to Martin's door
        a_, b_ = STEPS_C
        sk.add(seg((a_ - 10, GC - 60), (b_ + 10, GC - 60)), w=2.4, dur=0.15)
        for x in np.linspace(a_ - 10, b_ + 10, 5):
            sk.add(seg((x, GC - 60), (x, GC)), w=1.8, dur=0.04)
        pit = rect(a_, GC, b_, GC + 70)
        sk.wash(pit, (110, 110, 120), 0.5)
        for k in range(3):
            sk.add(seg((a_ + 10 + 30 * k, GC + 18 + 18 * k), (b_ - 10, GC + 18 + 18 * k)), w=1.6, a=0.7, dur=0.04)
        if pre:
            pre_items(sk, i0)
        # last, the low window, and the warm wash in it (on "Martin" in shot 2)
        x0, y0, x1, y1 = WIN_C
        sk.on(8)
        if pre:
            i1 = len(sk.items)
        frame_lines(sk, x0, y0, x1, y1, w=2.6, d=0.3)
        sk.add(seg((x0 - 10, y0 - 10), (x1 + 10, y0 - 10)), w=2.0, dur=0.1)
        if pre:
            pre_items(sk, i1)
    return b


def window_C_items(u, k=1.0, L=7):
    x0, y0, x1, y1 = WIN_C
    return [('w', rect(x0, y0, x1, y1), LAMPG, 0.8 * k, L)]


def wall_C_occ(L=9):
    """the house wall round the low window, as occluders (so a face behind the glass shows only in the window)"""
    x0, y0, x1, y1 = WIN_C
    out = []
    for R in (rect(-600, 180, 720, y0), rect(-600, y1, 720, GC + 1), rect(-600, y0, x0, y1), rect(x1, y0, 720, y1)):
        out += [('f', R, 1.0, L), ('w', R, (214, 200, 176), 0.5, L)]
    G_ = rect(-600, GC + 1, 720, 1400)
    out += [('f', G_, 1.0, L), ('w', G_, (236, 242, 246), 0.5, L),
            ('s', smooth((-600, GC + 2), (300, GC - 4), (720, GC + 1)), 2.8, 1.0, L + 1)]
    out.append(('s', np.vstack([rect(x0, y0, x1, y1), [(x0, y0)]]), 2.6, 1.0, L + 1))
    return out


def street_snow(u, L=3):
    return snow_dots(u, -400, 2400, -100, GC, n=60, L=L, seed=7, speed=34)


# ================================================================== S1 the hook: a window and the boots, on paper
def d_hook(u, S):
    tv, tw = S.L(T('visitor')), S.L(T('wrong'))
    out = []
    # the fine boots walk past left to right on "one great visitor"
    if tv - 0.4 < u < tv + 3.4:
        x = 460 + 330 * (u - tv + 0.4)
        out += boots_B(u, 'polished', x, (u - tv) * 1.9, L=3)
    # the patched felt boots come in from the right and stop on "the wrong kind of boots"
    if u > tw - 1.4:
        x = max(1000, 1460 - 330 * (u - tw + 1.4))
        out += boots_B(u, 'felt', x, (u - tw) * 1.9, walking=x > 1000, f=-1, L=3)
    # Martin's head follows the fine boots (the head only)
    look = 0.0
    if u > tv - 0.2:
        look = ease(u, tv - 0.2, tv + 2.6, 0.18, -0.14)
    if u < drawn_by(S, (60,)) + 0.1:
        return out
    out += martin_B(u, tilt=-0.22 + look, layer=50)
    out += lamp_dot_B()
    return out


S1 = scene('hook', start_v=V('hook') - 0.3, build=b_window(pre=False, paper=True), dyn=d_hook, seed=3, speed=11000)
S1._cam = camk([(0.0, (0.86, 960, 400)), (S1.L(T('wrong_e')) + 1.0, (0.92, 960, 410))])
_tt = S1.L(GAPS[0][0]) - 0.05
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=110, t0=_tt + 0.1, dur=0.7, knock=True),
            dict(txt='Where Love Is', size=124, bold=True, x=960, y=222, t0=_tt + 0.35, dur=1.1, knock=True)]


# ================================================================== S2 the street establishing; a warm window on "Martin"
def d_street2(u, S):
    tm = S.L(T('martin1'))
    out = street_snow(u)
    if u > tm - 0.2:
        out += window_C_items(u, min(1, (u - tm + 0.2) / 0.8))
    return out


S2 = scene('street', start_v=V('longago') - 0.3, build=b_street(pre=False), dyn=d_street2, seed=5, speed=9000)
S2._cam = camk([(0.0, (1.0, 1280, 470)), (S2.L(T('martin1_e')) + 0.4, (1.5, 520, 560))])
S2.post = post_light('day')


# ================================================================== S3 the room: drawn stroke by stroke, Martin stitching
def d_room3(u, S):
    out = []
    if u > drawn_by(S, (8,)) + 0.1:          # the stool is drawn before he sits on it
        tap = [0.6, 1.2, 1.8]
        k = sum(1 for t_ in tap if 0 <= u - (S.L(T('room')) + t_) < 0.18)
        out += martin_on_stool(u, arm=M.hand_at((92, -128 - 14 * k)), eyes='down')
    return out


S3 = scene('room', start_v=V('room') - 0.3, build=b_room(pre=False), dyn=d_room3, seed=7, speed=12000)
S3._cam = camk([(0.0, (0.95, 960, 500)), (S3.L(T('room_e')) + 0.6, (1.35, 620, 500))])
S3.post = post_light('day', glows=room_glows(lit=0.0, stove=0.6))


# ================================================================== S4 the window: boots passing by
def d_through(u, S):
    tt, tp = S.L(T('through')), S.L(T('passing'))
    out = []
    a = tt - 0.2
    if a < u < a + 3.6:
        out += boots_B(u, 'polished', 420 + 340 * (u - a), (u - a) * 2.0)
    b = a + 1.2
    if b < u < b + 2.0:
        out += boots_B(u, 'child', 1460 - 560 * (u - b), (u - b) * 3.4, f=-1)
    c = tp - 1.2
    if c < u:
        out += boots_B(u, 'heavy', 420 + 150 * (u - c), (u - c) * 1.1)
    look = ease(u, a, a + 2.0, 0.1, -0.12) if u < b + 0.4 else ease(u, b + 0.4, b + 1.4, -0.12, 0.08)
    if u > c:
        look = ease(u, c, c + 2.4, 0.08, 0.16)
    nod = 0.12 * math.sin(math.pi * min(1, max(0, (u - tp) / 0.6))) if u > tp else 0.0
    out += martin_B(u, tilt=-0.22 + look + nod)
    out += lamp_dot_B()
    return out


S4 = scene('through', start_v=V('through') - 0.25, build=b_window(), dyn=d_through, seed=3, speed=99999)
S4._cam = camk([(0.0, (1.0, 960, 540))])
S4.post = post_light('day', glows=glows_B())


# ================================================================== S5 night: alone, the empty places, the book
def d_old(u, S):
    tl = S.L(T('lamplight'))
    out = martin_at_table(u, arm='page', eyes='down') + window_A_dark()
    out += lamp_items(u, 1.0)
    out += M.glass_items(SHELF[0] + 30, SHELF[2], 1.0, tea=False, L=12) + M.glass_items(SHELF[0] + 70, SHELF[2], 1.0, tea=False, L=12)
    # the open book under his hands
    bk = rect(950, TABLE[2] - 8, 1050, TABLE[2])
    out += [('f', bk, 1.0, 32), ('w', bk, (240, 232, 214), 0.6, 32), ('s', np.vstack([bk, bk[:1]]), 2.0, 1.0, 33)]
    return out


S5 = scene('old', start_v=V('old') - 0.3, build=b_room(), dyn=d_old, seed=7, speed=99999)
S5._cam = camk([(0.0, (1.0, 960, 480)), (S5.L(T('wife')), (1.0, 960, 480)), (S5.L(T('gone_e')) + 0.4, (1.2, 1380, 500)),
                (S5.L(T('evenings')), (1.2, 1380, 500)), (S5.L(T('lamplight_e')), (1.35, 990, 520))])
S5.post = post_light('night', glows=room_glows(1.0, stove=0.4))


# ================================================================== S6 the voice: nothing drawn for it
def d_voice(u, S):
    tv, tm, tl = S.L(T('voice')), S.L(T('mvoice')), S.L(T('look'))
    eyes = 'closed' if u < tm else 'open'
    tilt = 0.3 if u < tm else ease(u, tm, tm + 0.5, 0.3, 0.0)
    if u > tl:
        tilt = ease(u, tl, tl + 0.6, 0.0, -0.25)
    th = S.L(T('shall_e')) + 0.6
    if u > th:
        tilt = snap(u, [(th, 0.18), (th + 0.7, -0.08), (th + 1.4, -0.25)])
    out = martin_at_table(u, arm='page', eyes=eyes, tilt=tilt, bow=0.12 if u < tm else 0.0) + window_A_dark()
    w = 1.0 + (0.25 * ss(min(1, (u - tv) / 0.8)) if u > tv else 0.0)
    out += lamp_items(u, 1.0)
    out.append(('w', ellpoly(LAMP[0] + 60, TABLE[2] - 30, 170 * w, 90 * w, 30), LAMPG, 0.22, 3))
    bk = rect(950, TABLE[2] - 8, 1050, TABLE[2])
    out += [('f', bk, 1.0, 32), ('w', bk, (240, 232, 214), 0.6, 32), ('s', np.vstack([bk, bk[:1]]), 2.0, 1.0, 33)]
    return out


S6 = scene('voice', start_v=V('night') - 0.3, build=b_room(), dyn=d_voice, seed=7, speed=99999)
S6._cam = camk([(0.0, (1.9, 1010, 520))])
S6.post = post_light('night', glows=room_glows(1.0, stove=0.3))
S6.texts = [card('Tomorrow, I shall come.', S6.L(T('shall')) - 0.1, size=92, x=960, y=150, dur=1.5)]


# ================================================================== S7 before dawn: he goes to the window and waits
def d_dawn(u, S):
    tw = S.L(T('woke'))
    stand, walk_a, walk_b = tw + 1.0, tw + 1.4, tw + 4.2
    out = window_A_dark((150, 168, 196), 0.45)
    out += M.steam_items(u, STOVE[0] + 36 + 52, 506, L=12, a=0.5, h=50)
    if u < stand:
        out += martin_at_table(u, arm='onknee')
    elif u < walk_b:
        x = CHAIR[0] - 30 if u < walk_a else ease(u, walk_a, walk_b, CHAIR[0] - 30, STOOL[0] + 60)
        st, lift, bob = gait(u, 1.1, 0.5) if walk_a < u < walk_b else (0.0, (0.0, 0.0), 0.0)
        out += dynfig(u, None, M.martin(arm='loose', stride=st, lift=lift), x, FL + bob, layer=40, seed=11, s=0.9, f=-1)
    else:
        out += martin_on_stool(u, arm='onknee', tilt=-0.28, layer=40)
    return out


S7 = scene('dawn', start_v=V('woke') - 0.3, build=b_room(), dyn=d_dawn, seed=7, speed=99999)
S7._cam = camk([(0.0, (1.0, 960, 480)), (S7.L(T('window_e')), (1.25, 700, 480))])
S7.post = post_light('dawn', glows=room_glows(0.0, stove=1.0))


# ================================================================== S8 the soldier's boots and the shovel; Martin taps
def d_soldier(u, S):
    tf, tt, tp = S.L(T('first')), S.L(T('tired')), S.L(T('tapped'))
    out = []
    xs = ease(u, 0.0, tt, 1460, 900)
    stop = u > tt
    ph = u * 1.2
    if stop:
        ph = 0.0
    shift = 0.0
    if tt + 0.3 < u < tt + 1.6:
        shift = 6 * math.sin((u - tt - 0.3) * 6)
    out += boots_B(u, 'felt', xs + shift, ph, walking=not stop, f=-1, stop=stop)
    # the shovel blade scrapes along the snow line, pushing a small heap, then rests upright
    if not stop:
        bx = xs - 170 + 24 * math.sin(u * 3.0)
        out += M.shovel_blade_items(bx, GB, 1.4, L=4)
        out += M.snow_heap_items(bx - 70, GB, 46 + 10 * u, 16 + 3 * u, L=5)
    else:
        out += M.shovel_blade_items(xs - 150, GB, 1.4, L=4, upright=True)
        out += M.snow_heap_items(xs - 230, GB, 46 + 10 * tt, 16 + 3 * tt, L=5)
    # Martin leans in; on "tapped" his arm goes up to the pane and one knuckle taps twice
    bow = ease(u, tt - 0.4, tt + 0.6, 0.0, 0.1)
    arm = 'loose'
    if u > tp - 0.3:
        k = ss((u - tp + 0.3) / 0.6)
        tap = 0.0
        for t_ in (tp + 0.45, tp + 0.8):
            if 0 <= u - t_ < 0.16:
                tap = 1.0
        arm = M.hand_at((30 + (130 - 30) * k + 6 * tap, -128 + (-320 + 128) * k))    # a long, nearly straight reach to the pane
    out += martin_B(u, tilt=-0.24, arm=arm, bow=bow)
    out += lamp_dot_B()
    return out


S8 = scene('soldier', start_v=V('first') - 0.3, build=b_window(), dyn=d_soldier, seed=3, speed=99999)
S8._cam = camk([(0.0, (1.0, 960, 540))])
S8.post = post_light('day', glows=glows_B())


# ================================================================== S9 "Come in. The tea is hot."
SOLX = 1455                      # the soldier on the corner bench, facing right
MARX = 1600                      # Martin at the foot of the steps, facing left


def kettle_items(x, y, tilt=0.6, L=52):
    c = np.array([x, y + 30])
    body = smooth((x - 26, y + 60), (x - 30, y + 36), (x - 14, y + 20), (x + 14, y + 20), (x + 30, y + 36), (x + 26, y + 60))
    body = np.vstack([body, [(x - 26, y + 60)]])
    sp = smooth((x - 26, y + 40), (x - 46, y + 30), (x - 56, y + 16))
    items = [('f', body, 1.0, L), ('w', body, (110, 100, 96), 0.6, L), ('s', body, 2.4, 1.0, L + 1), ('s', sp, 2.2, 1.0, L + 1),
             ('s', arc(x, y + 18, 16, 14, 190, 350), 2.0, 1.0, L + 1)]
    return rot_items(items, np.array([x, y + 8]), -tilt)


def d_tea(u, S):
    tc, th = S.L(T('comein')), S.L(T('teahot'))
    out = []
    # the shovel leaning by the door
    out += [('s', seg((1700, 600), (1730, 380)), 3.0, 1.0, 12),
            ('f', rect(1680, 560, 1730, 604), 1.0, 12), ('s', np.vstack([rect(1680, 560, 1730, 604), [(1680, 560)]]), 2.2, 1.0, 13),
            ('w', rect(1680, 560, 1730, 604), M.WOOD, 0.6, 12)]
    drink = 0.0
    if u > th + 0.2:
        drink = math.sin(math.pi * min(1, (u - th - 0.2) / 1.4))
    AH['lapcup'] = (62, -150)          # the glass held low in both hands while it is filled
    arm = M.mix_hand('lapcup', 'cup', min(1, max(0, (u - th + 0.4) / 0.6))) if drink == 0 else M.mix_hand('cup', 'drink', drink)
    out += fig(u, M.soldier_seated(arm=arm, smile=u > th + 1.0, legh=FL - BENCH[2]), SOLX, BENCH[2], 0.9, 1, layer=40,
               seed=21, seated=True)
    gx, gy = AH[arm]
    gx, gy = SOLX + 0.9 * gx + 6, BENCH[2] + 0.9 * (gy + 58) - 6
    out += M.glass_items(gx, gy, 1.1, L=60)
    out += M.steam_items(u, gx, gy - 30, n=3, L=61, a=0.55, h=46)
    # Martin pours (the kettle tilted, its spout just over the glass) until "The tea is hot", then holds it low
    pour = u < th
    if pour:
        tilt = 0.7
        ca, sa = math.cos(-tilt), math.sin(-tilt)
        R = lambda q: np.array([ca * q[0] - sa * q[1], sa * q[0] + ca * q[1]])
        tip = np.array([gx + 6, gy - 34])
        kx, ky = tip - np.array([0, 8]) - R((-56, 8))
        hx, hy = np.array([kx, ky + 8]) + R((0, 10))
    else:
        tilt = 0.0
        hx, hy = MARX - 0.9 * 80, FL - 0.9 * 0.94 * 150
        kx, ky = hx, hy - 18
    harm = M.hand_at(((MARX - hx) / 0.9 - 2, (hy - FL) / (0.9 * 0.94)))
    out += fig(u, M.martin(arm=harm), MARX, FL, 0.9, -1, layer=50, seed=11)
    out += kettle_items(kx, ky, tilt=tilt, L=56)
    if pour:
        out.append(('s', smooth(tuple(tip), (gx + 3, gy - 26), (gx, gy - 18)), 1.6, 0.7, 57))
    return out


S9 = scene('tea', start_v=V('comein') - 0.3, build=b_room(), dyn=d_tea, seed=7, speed=99999)
S9._cam = camk([(0.0, (1.75, 1520, 540)), (S9.L(T('teahot_e')) + 1.0, (1.85, 1530, 545))])
S9.post = post_light('day', glows=room_glows(0.0, stove=1.0))


# ================================================================== S10 the street: thin summer shoes, the mother by the wall
MOTX = 300


def d_mother(u, S):
    tc = S.L(T('crying'))
    out = street_snow(u)
    rock = 0.12 * math.sin((u - tc) * 4.0) if u > tc else 0.0
    out += fig(u, M.mother(rock=rock), MOTX, GC, 1.0, 1, layer=40, seed=31, bow=0.08 if u > tc else 0.0,
               tilt=0.25 if u > tc else 0.05)
    out += window_C_items(u)
    # Martin's face low in the glowing window, looking up (the wall round the window hides the rest of him)
    out += dynfig(u, None, M.martin(arm='loose'), 470, 845, layer=7, seed=11, s=0.62, f=-1, tilt=-0.3)
    out += wall_C_occ(L=20)
    return out


S10 = scene('mother', start_v=V('next') - 0.3, build=b_street(), dyn=d_mother, seed=5, speed=99999)
S10._cam = camk([(0.0, (3.2, 330, 690)), (S10.L(T('next_e')), (3.2, 330, 690)), (S10.L(T('mother')) + 1.2, (1.5, 400, 520))])
S10.post = post_light('day')


# ================================================================== S11 soup and the coat
def d_coat(u, S):
    ts, tw = S.L(T('soup')), S.L(T('wrapped'))
    out = []
    wrapped = u > tw + 0.5
    if u < tw - 0.4:
        out += coat_on_peg_items()
    # the bowl on the bench beside her, a thread of steam
    bx = BENCH[0] + 40
    bowl = np.vstack([arc(bx, BENCH[2] - 10, 22, 12, 0, 180, 14), [(bx - 22, BENCH[2] - 10)]])
    out += [('f', bowl, 1.0, 45), ('w', bowl, (200, 190, 170), 0.6, 45), ('s', bowl, 2.0, 1.0, 46)]
    out += M.steam_items(u, bx, BENCH[2] - 24, n=2, L=46, a=0.5, h=36)
    out += fig(u, M.mother_seated(coat=wrapped, legh=FL - BENCH[2], eyes='open'), SOLX + 20, BENCH[2], 0.9, 1, layer=40,
               seed=31, seated=True, tilt=-0.15 if wrapped else 0.1)
    # Martin: takes the coat off its peg, then lays it round her shoulders from behind
    if u < tw - 0.4:
        arm = 'peg' if u > tw - 1.6 else 'loose'
        out += fig(u, M.martin(arm=arm), 1590, FL, 0.9, 1, layer=30, seed=11)
        if u > tw - 1.0:
            out += [(i[0], i[1] + np.array([0, 20])) + tuple(i[2:]) for i in coat_on_peg_items(L=32)]
    elif not wrapped:
        out += fig(u, M.martin(arm='coat'), SOLX - 60, FL, 0.9, 1, layer=30, seed=11)
        P = smooth((SOLX - 20, BENCH[2] - 190), (SOLX + 70, BENCH[2] - 200), (SOLX + 90, BENCH[2] - 100), (SOLX - 10, BENCH[2] - 90))
        Q = np.vstack([P, P[:1]])
        out += [('f', Q, 1.0, 36), ('w', Q, M.COATB, 0.66, 36), ('s', Q, 2.4, 1.0, 37)]
    else:
        out += fig(u, M.martin(arm='loose'), SOLX - 90, FL, 0.9, 1, layer=30, seed=11)
    return out


S11 = scene('coat', start_v=V('soup') - 0.3, build=b_room(coat_on_peg=False), dyn=d_coat, seed=7, speed=99999)
S11._cam = camk([(0.0, (1.75, 1520, 540)), (S11.L(T('wrapped_e')) + 1.5, (1.95, 1560, 530))])
S11.post = post_light('day', glows=room_glows(0.0, stove=1.0))


# ================================================================== S12 the apple: the old woman holds the boy's sleeve
OWX, BOYX = 1090, 1205


def old_woman_at(u, arm='sleeve', x=OWX, f=1, bow=0.35, stride=0.0, lift=(0.0, 0.0), far_arm=None, layer=44, tilt=0.0, y=GC):
    return dynfig(u, None, M.old_woman(arm=arm, far_arm=far_arm, stride=stride, lift=lift), x, y, layer=layer, seed=41,
                  s=0.92, f=f, bow=bow, tilt=tilt)


def boy_at(u, x=BOYX, f=-1, arm='loose', far_arm='behind', apple='far', bow=-0.1, sack=False, cap=True, stride=0.0,
           lift=(0.0, 0.0), layer=46, tilt=0.0):
    return dynfig(u, None, M.boy(arm=arm, far_arm=far_arm, apple=apple, sack=sack, cap=cap, stride=stride, lift=lift),
                  x, GC, layer=layer, seed=43, s=0.68, f=f, bow=bow, tilt=tilt)


def d_apple(u, S):
    th = S.L(T('hurried'))
    out = street_snow(u)
    out += window_C_items(u)
    out += M.sack_items(OWX - 80, GC, 0.9, L=40)
    shake = 0.0
    ts = S.L(T('sleeve'))
    if ts < u < ts + 1.0:
        shake = 8 * math.sin((u - ts) * 2 * math.pi * 2)
    out += old_woman_at(u, arm=M.hand_at((84 + shake / 2, -150)))
    out += boy_at(u, bow=-0.12)
    # Martin comes up the steps (rising out of the stairwell), then hurries across the snow
    if u > th - 0.2:
        k = min(1, (u - th + 0.2) / 0.8)
        y = GC + 90 * (1 - k)
        x = 660 if k < 1 else min(940, 660 + 260 * (u - th - 0.6))
        st, lift, bob = gait(u, 0.8, 0.7) if k < 1 or x < 940 else (0.0, (0.0, 0.0), 0.0)
        it = dynfig(u, None, M.martin(arm='loose', stride=st, lift=lift), x, y + bob, layer=30, seed=11, s=0.9, f=1)
        out += it
        # the near edge of the stairwell hides him while he is still on the steps
        if k < 1:
            pit = rect(STEPS_C[0] - 40, GC, STEPS_C[1] + 40, GC + 200)
            out += [('f', pit, 1.0, 31), ('w', pit, (236, 242, 246), 0.5, 31)]
    return out


S12 = scene('apple', start_v=V('shout') - 0.3, build=b_street(), dyn=d_apple, seed=5, speed=99999)
S12._cam = camk([(0.0, (1.3, 1150, 520)), (S12.L(T('hurried')) - 0.2, (1.3, 1150, 520)),
                 (S12.L(T('hurried')) + 1.0, (1.15, 960, 520))])
S12.post = post_light('day')


# ================================================================== S13 "Let him go, grandmother."
MARS = 1320


def d_letgo(u, S):
    tl, to, tr = S.L(T('letgo')), S.L(T('oneapple')), S.L(T('restofus'))
    out = street_snow(u)
    out += M.sack_items(OWX - 80, GC, 0.9, L=40)
    out += old_woman_at(u, arm='sleeve', tilt=0.12 if u > tr + 0.6 else 0.0)
    apple = 'near' if u > to else 'far'
    out += boy_at(u, arm='apple' if u > to else 'loose', far_arm='behind' if u < to else None, apple=apple, bow=0.0,
                  tilt=0.25 if u > to else 0.0)
    near = 'shoulderh' if u > tl else 'loose'
    far = 'offerp' if tl < u < tr else ('chesth' if u >= tr else None)
    out += dynfig(u, None, M.martin(arm=near, far_arm=far), MARS, GC, layer=48, seed=11, s=0.9, f=-1)
    return out


S13 = scene('letgo', start_v=V('letgo') - 0.3, build=b_street(), dyn=d_letgo, seed=5, speed=99999)
S13._cam = camk([(0.0, (1.75, 1190, 520))])
S13.post = post_light('day')
S13.texts = [card('Let him go, grandmother.', S13.L(T('letgo')) + 0.3, size=86, x=960, y=150, dur=1.6)]


# ================================================================== S14 she lets go; the sack; they walk away together
def d_together(u, S):
    tsg, tso, tli, ttk, tto = (S.L(T(k)) for k in ('sighed', 'sorry', 'lifted', 'tookit', 'together'))
    out = street_snow(u)
    walking = u > tto
    t_w = max(0.0, u - tto)
    # the old woman
    if not walking:
        bow = 0.35 + (0.35 * math.sin(math.pi * min(1, max(0, (u - tli) / 1.2))) if u > tli else 0.0)
        arm = 'sleeve' if u < tsg + 0.3 else ('loose' if u < tso + 0.6 else ('sleeve' if u < tso + 1.6 else 'loose'))
        if tsg + 0.3 < u < tsg + 0.9:
            arm = M.mix_hand('sleeve', 'loose', (u - tsg - 0.3) / 0.6)
        out += old_woman_at(u, arm=arm, bow=bow)
    # the sack: on the snow until the boy takes it
    if u < ttk:
        out += M.sack_items(OWX - 80, GC, 0.9, L=40)
    # the boy
    if not walking:
        if u < tso:
            out += boy_at(u, arm='apple', far_arm=None, apple='near', bow=0.0)
        elif u < ttk:
            out += boy_at(u, arm='apple', far_arm='cap', apple='near', bow=0.0, cap=False)
        else:
            out += boy_at(u, x=OWX + 80, f=1, arm='sack', far_arm=None, apple=None, sack=True, bow=0.0)
    else:
        x0 = OWX + 260 * t_w
        st, lift, bob = gait(u, 1.0, 0.5)
        out += old_woman_at(u, arm='loose', x=x0, f=1, bow=0.35, stride=st, lift=lift, far_arm='shoulderh')
        st2, lift2, bob2 = gait(u + 0.3, 0.8, 0.5)
        out += boy_at(u, x=x0 + 80, f=1, arm='sack', far_arm=None, apple=None, sack=True, bow=0.0, stride=st2, lift=lift2,
                      layer=42)
    out += dynfig(u, None, M.martin(arm='loose'), MARS, GC, layer=36, seed=11, s=0.9,
                  f=-1 if (not walking or OWX + 260 * t_w < MARS - 40) else 1)
    return out


S14 = scene('together', start_v=V('sighed') - 0.3, build=b_street(), dyn=d_together, seed=5, speed=99999)
S14._cam = camk([(0.0, (1.55, 1170, 520)), (S14.L(T('together')), (1.55, 1170, 520)),
                 (S14.L(T('together_e')) + 1.4, (1.4, 1560, 520))])
S14.post = post_light('day')


# ================================================================== S15 evening: the street lamps, no one
def d_evening(u, S):
    te, tl, tn = S.L(T('evening')), S.L(T('lamps')), S.L(T('noone'))
    out = snow_dots(u, 520, 1400, 180, 460, n=26, L=2, seed=9, speed=30)
    if u > tl:
        k = min(1, (u - tl) / 1.0)
        band = np.array([(700, 200), (1100, 200), (1320, 640), (820, 640)], float)
        out.append(('w', band, LAMPG, 0.5 * k, 1))
    out += martin_B(u, tilt=ease(u, tn, tn + 1.4, -0.24, 0.12), arm=M.hand_at((40, -86)))
    out += lamp_dot_B()
    return out


def p_evening(out, u, cam, S=None):
    sc = S15
    te = sc.L(T('evening'))
    s = 0.08 + 0.34 * ss((u - te) / 1.4)
    return tint(out, s, (110, 120, 156), glows=[(1800, BENCHB - 40, 420)], cam=cam)


S15 = scene('evening', start_v=V('evening') - 0.3, build=b_window(), dyn=d_evening, seed=3, speed=99999)
S15._cam = camk([(0.0, (1.0, 960, 540)), (S15.L(T('noone_e')) + 2.0, (1.06, 960, 520))])
S15.post = p_evening


# ================================================================== S16 night: the lamp, the book, the dark corner
def d_lit(u, S):
    tl, to, ts = S.L(T('lit')), S.L(T('opened')), S.L(T('stirred'))
    lit = min(1, max(0, (u - tl - 0.4) / 0.6))
    arm = 'page'
    if to < u < to + 0.8:
        arm = M.hand_at((96 + 30 * math.sin(math.pi * (u - to) / 0.8), -118 - 30 * math.sin(math.pi * (u - to) / 0.8)))
    turned = u > ts + 0.4          # his head and shoulders snap round to the corner
    out = window_A_dark() + corner_shadow()
    cx, cy = CHAIR
    out += dynfig(u, None, M.martin_seated(arm=arm if not turned else 'onknee', eyes='down' if not turned else 'open',
                                           legh=FL - cy), cx, cy, layer=20, seed=11, s=0.9, f=1 if turned else -1,
                  tilt=-0.05 if turned else 0.12, **M.SEAT_KW)
    out += lamp_items(u, lit)
    bk = rect(950, TABLE[2] - 8, 1050, TABLE[2])
    out += [('f', bk, 1.0, 32), ('w', bk, (240, 232, 214), 0.6, 32), ('s', np.vstack([bk, bk[:1]]), 2.0, 1.0, 33)]
    out += M.glass_items(SHELF[0] + 30, SHELF[2], 1.0, tea=False, L=12) + M.glass_items(SHELF[0] + 90, SHELF[2] - 0, 1.0, tea=False, L=12)
    return out


def p_lit(out, u, cam, S=None):
    tl = S16.L(T('lit'))
    lit = min(1, max(0, (u - tl - 0.4) / 0.6))
    gl = [(LAMP[0], LAMP[1] - 40, 300 * lit)] if lit > 0 else []
    return tint(out, 0.58 + 0.1 * (1 - lit), (92, 76, 64), glows=gl, cam=cam)


S16 = scene('lit', start_v=V('lit') - 0.3, build=b_room(coat_on_peg=False), dyn=d_lit, seed=7, speed=99999)
S16._cam = camk([(0.0, (1.0, 960, 480)), (S16.L(T('stirred')), (1.0, 960, 480)), (S16.L(T('stirred_e')) + 1.0, (1.5, 1400, 500))])
S16.post = p_lit


# ================================================================== S17-19 the corner: three clean cuts, solid figures in lamp gold
def corner_pool(L=4):
    c = ((BENCH[0] + BENCH[1]) / 2, 600)
    return [('w', ellpoly(c[0], c[1], 260, 230, 30), LAMPG, 0.5, L), ('w', ellpoly(c[0], c[1] + 120, 220, 70, 30), LAMPG, 0.35, L)]


def d_c1(u, S):
    ti = S.L(T('itwas1'))
    nod = 0.16 * math.sin(math.pi * min(1, max(0, (u - ti) / 0.7))) if u > ti else 0.0
    out = corner_pool()
    out += dynfig(u, None, M.soldier(arm='cap', shovel=False, cap=False, smile=True), 1520, FL, layer=40, seed=21,
                  s=0.9, f=-1, tilt=nod)
    hx, hy = AH['cap']
    cx, cy = 1520 - 0.9 * hx, FL + 0.9 * 1.04 * hy
    P = np.vstack([arc(cx - 6, cy, 24, 12, 180, 360, 16), [(cx - 30, cy)]])
    out += [('f', P, 1.0, 50), ('w', P, (96, 108, 92), 0.6, 50), ('s', np.vstack([P, P[:1]]), 2.2, 1.0, 51)]
    return out


S17 = scene('corner1', start_v=V('stood') - 0.25, build=b_room(coat_on_peg=False), dyn=d_c1, seed=7, speed=99999)
S17._cam = camk([(0.0, (2.0, 1580, 560))])
S17.post = post_light('night', glows=lambda u: [(1520, 560, 360), (LAMP[0], LAMP[1] - 40, 300)])
S17.texts = [card('It was I.', S17.L(T('itwas1')) + 0.05, size=100, x=900, y=150, dur=0.9)]


def d_c2(u, S):
    ti = S.L(T('itwas2'))
    out = corner_pool()
    tilt = 0.3 if u < ti else ease(u, ti, ti + 0.7, 0.3, -0.05)
    out += fig(u, M.mother_seated(coat=True, legh=FL - BENCH[2], eyes='down' if u < ti else 'open',
                                  mouth='smile'), 1540, BENCH[2], 0.9, -1, layer=40, seed=31, seated=True, tilt=tilt)
    return out


S18 = scene('corner2', start_v=V('mother2') - 0.25, build=b_room(coat_on_peg=False), dyn=d_c2, seed=7, speed=99999)
S18._cam = camk([(0.0, (2.6, 1500, 560))])
S18.post = post_light('night', glows=lambda u: [(1520, 560, 360)])


def d_c3(u, S):
    ti = S.L(T('itwas3'))
    out = corner_pool()
    up = ss(min(1, max(0, (u - ti) / 0.6))) if u > ti else 0.0
    out += old_woman_at(u, arm='loose', x=1490, f=-1, bow=0.3, layer=40, y=FL)   # on the room's floor, not the street's (round 1: floating)
    hand = M.mix_hand('loose', 'appleup', up)
    out += dynfig(u, None, M.boy(arm=hand, far_arm=None, apple='near', sack=True, mouth='smile'), 1600, FL, layer=42,
                  seed=43, s=0.68, f=-1)
    return out


S19 = scene('corner3', start_v=V('oldwoman2') - 0.25, build=b_room(coat_on_peg=False), dyn=d_c3, seed=7, speed=99999)
S19._cam = camk([(0.0, (1.7, 1520, 540))])
S19.post = post_light('night', glows=lambda u: [(1520, 560, 380)])


# ================================================================== S20 the corner empty; the page
def d_page(u, S):
    tp, tst = S.L(T('page')), S.L(T('stranger'))
    out = window_A_dark() + corner_shadow()
    cx, cy = CHAIR
    if u < tp:
        out += dynfig(u, None, M.martin_seated(arm='onknee', legh=FL - cy), cx, cy, layer=20, seed=11, s=0.9, f=1,
                      tilt=-0.05, **M.SEAT_KW)
    else:
        out += martin_at_table(u, arm='page', eyes='down', tilt=ease(u, tp, tp + 0.8, 0.0, 0.14))
    out += lamp_items(u, 1.0)
    bk = rect(950, TABLE[2] - 8, 1050, TABLE[2])
    out += [('f', bk, 1.0, 32), ('w', bk, (240, 232, 214), 0.6, 32), ('s', np.vstack([bk, bk[:1]]), 2.0, 1.0, 33)]
    out += page_lines(u, tst)
    return out


S20 = scene('page', start_v=V('empty') - 0.25, build=b_room(coat_on_peg=False), dyn=d_page, seed=7, speed=99999)
S20._cam = camk([(0.0, (1.5, 1400, 500)), (S20.L(T('empty_e')), (1.5, 1400, 500)), (S20.L(T('page')), (1.5, 1040, 520)),
                 (S20.L(T('stranger')), (2.6, 1000, 600))])
S20.post = post_light('night', glows=room_glows(1.0, stove=0.3))


def page_lines(u, t_gold=None):
    """the open page: a few wavy ink lines, not words; on the quoted line one of them takes a thin gold wash, left to
    right, as if a finger of lamplight passed along it"""
    out = []
    for k in range(3):
        y = TABLE[2] - 3 - 0 * k
        for side, (a_, b_) in enumerate(((956, 996), (1004, 1044))):
            P = wave(a_, b_, TABLE[2] - 5 + 0 * k, 0.8, 9, phase=k)
            if k == 0:
                out.append(('s', P, 0.9, 0.7, 34))
    if t_gold is not None and u > t_gold:
        k = min(1.0, (u - t_gold) / 1.6)
        x1 = 1004 + 40 * k
        out.append(('w', rect(1002, TABLE[2] - 8, x1, TABLE[2] - 3), (240, 190, 80), 0.8, 34))
    return out


# ================================================================== S21 the stool, the glass, the peg, the door
def d_three(u, S):
    out = martin_at_table(u, arm='page', eyes='down') + window_A_dark()
    out += lamp_items(u, 1.0)
    # one glass apart from the other, used (tea dregs)
    out += M.glass_items(SHELF[0] + 24, SHELF[2], 1.0, tea=False, L=12) + M.glass_items(SHELF[0] + 92, SHELF[2], 1.0, tea=True, L=12)
    # a little snow blown in on the top step
    out += M.snow_heap_items(1770, FL - 160, 30, 8, L=12)
    return out


S21 = scene('three', start_v=V('waited') - 0.3, build=b_room(coat_on_peg=False), dyn=d_three, seed=7, speed=99999)
_t21 = lambda k: S21.L(T(k))
S21._cam = camk([(0.0, (1.8, 640, 500)), (_t21('waited_e'), (1.8, 640, 500)), (_t21('already') + 0.6, (1.8, 1420, 480)),
                 (_t21('already_e') + 0.4, (1.8, 1640, 480)), (_t21('three'), (1.8, 1740, 470))])
S21.post = post_light('night', glows=room_glows(1.0, stove=0.3))


# ================================================================== S22 the window at night: he is up before they pass
def d_infront(u, S):
    ti = S.L(T('infront'))
    out = snow_dots(u, 520, 1400, 180, 460, n=26, L=2, seed=11, speed=30)
    band = np.array([(700, 200), (1100, 200), (1320, 640), (820, 640)], float)
    out.append(('w', band, LAMPG, 0.5, 1))
    a = ti - 0.4
    xb = ease(u, a, a + 3.0, 480, 980)
    stop = u > a + 3.0
    out += boots_B(u, 'worn', xb, (u - a) * 1.6, walking=not stop, f=1, stop=stop)
    up = u > a + 1.4
    arm = M.hand_at((125, -335)) if u > a + 1.9 else 'loose'     # the arm long and nearly straight to the latch
    out += martin_B(u, tilt=-0.2, arm=arm, stand=150 if up else 0.0, dx=130 if up else 0.0)
    out += lamp_dot_B()
    return out


S22 = scene('infront', start_v=V('infront') - 0.3, build=b_window(), dyn=d_infront, seed=3, speed=99999)
S22._cam = camk([(0.0, (1.0, 960, 540)), (S22.L(T('infront_e')) + 3.0, (1.1, 1000, 500))])
S22.post = lambda out, u, cam, S=None: tint(out, 0.4, (110, 120, 156), glows=[(1800, BENCHB - 40, 520), (1060, 400, 320)], cam=cam)


# ================================================================== S23 end card
S23 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=29)
S23.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S23.L(T('subscribe')) + 0.55, dur=1.0)]

SCENES.sort(key=lambda s: s.start)
