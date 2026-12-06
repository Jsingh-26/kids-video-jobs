"""Wisdom Tales: Honi and the Carob Tree (Babylonian Talmud, Taanit 23a). 16:9, 24 fps, pen line + soft wash. Machinery
from the earlier Wisdom Tales; the people kit (Honi, the old planter, the grandson) in figs_hn.py."""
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
# Honi and the Carob Tree (Wisdom Tales). Everything above this line is the shared machinery of the earlier films.
# Shot numbers follow /mnt/project-files/wisdom-tales/honi/story-plan.md section 5.
# One side-view world: location A (the road at the planting spot, THEN and NOW) and, further right along the same
# road, location B (the leaning rock). The paper insert (shot 1) borrows the rock on bare paper.
# ##################################################################################################################
import figs_hn as M
from figs import place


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


GY = 700                  # the road: figures stand on y = GY
ROAD_FAR = 662            # the road's far edge (the foot of the field wall)
ROAD_NEAR = 800           # the road's near edge, with its loose stones
WALL_TOP = 616
PX = 905                  # the planting spot (the sapling; later the great tree's trunk)
MX = 1060                 # the marker stone (waist high, a notch in its top)
PLX = 800                 # the old planter, kneeling at the patch, facing right
HX = 1230                 # Honi at the sapling, facing left
RX = 2300                 # Honi's seat in the rock's hollow (facing left, his back to the stone)
SEED_X = 1550             # the bare patch where Honi plants his seed (shot 22)
HKX = 1450                # Honi kneeling there, facing right (shot 3's place in the frame, shifted)
GSX = 760                 # the grandson under the low bough
SEAT = RX - 60            # Honi seated in the hollow, his back against the stone
FAR_THEN = [(330, 0.42), (560, 0.36)]                       # the fathers' trees beyond the wall (x, scale)
FAR_NOW = [(150, 0.3), (330, 0.42), (560, 0.36), (760, 0.28)]
SKYC = (214, 228, 238)
GOLDW = (240, 214, 150)
SHADE = (150, 166, 186)
LICHEN = (160, 172, 120)
MOSS = (120, 140, 80)


def sky_band(sk, x0, x1, y0, y1, col, a, n=5, dur=0.6):
    """a soft horizontal band of wash, strongest at y1 (layered strips so its top edge melts)"""
    for k in range(n):
        ya = y0 + (y1 - y0) * k / n
        sk.wash(rect(x0, ya, x1, y1), col, a / n, dur=dur)


def P_(*pts, n=None):
    return smooth(*pts, n=n)


# ------------------------------------------------------------------ carob trees
def carob_tree(sk, x, y, s=1.0, t0=None, dur=4.0, a=1.0, pods=True, wash=True, shade=True, seed=3, grand=True):
    """a carob tree: a thick twisted trunk from (x, y), low boughs, a broad dark crown hung with long pods.
    t0: draw it stroke by stroke from t0 over dur seconds (trunk, boughs, crown, pods, then the washes);
    t0 None: fully drawn. s scales it (the far trees beyond the wall are the same tree, small)."""
    rng = np.random.default_rng(seed)
    T0 = -50.0 if t0 is None else t0
    tt = [T0 + dur * k for k in (0.0, 0.22, 0.38, 0.66, 0.82)]
    q = lambda px, py: (x + px * s, y + py * s)
    w = max(1.4, 2.8 * s ** 0.5)
    # trunk: two twisting sides and a fork
    sk.at(tt[0])
    L = smooth(q(-46, 0), q(-36, -70), q(-44, -150), q(-30, -230), q(-58, -300), q(-110, -350))
    R = smooth(q(44, 0), q(32, -80), q(40, -160), q(30, -240), q(64, -300), q(130, -360))
    for Pp in (L, R):
        sk.add(Pp, w=w * 1.15, a=a, dur=dur * 0.1, adv=0.5)
    sk.add(smooth(q(-6, -250), q(0, -320), q(-14, -400)), w=w, a=a, dur=dur * 0.05)
    sk.add(smooth(q(-56, -2), q(-74, 4)), w=w, a=a, dur=0.05)
    sk.add(smooth(q(56, -2), q(76, 5)), w=w, a=a, dur=0.05)
    sk.add(smooth(q(-12, -40), q(-2, -110), q(-16, -180)), w=w * 0.5, a=0.5 * a, dur=0.1)
    sk.add(smooth(q(12, -120), q(18, -170), q(8, -210)), w=w * 0.5, a=0.5 * a, dur=0.1)
    trunk = np.vstack([L, R[::-1]])
    sk.occ(trunk, dur=0.05)
    # boughs (two low ones reach out within a hand of a man's head)
    sk.at(tt[1])
    boughs = [smooth(q(-50, -300), q(-150, -320), q(-250, -300), q(-330, -290)),
              smooth(q(60, -300), q(160, -330), q(260, -320), q(340, -300)),
              smooth(q(-20, -360), q(-90, -430), q(-160, -470)), smooth(q(30, -370), q(110, -440), q(190, -470))]
    for Pp in boughs:
        sk.add(Pp, w=w * 0.8, a=a, dur=dur * 0.05, adv=0.6)
    # the crown: a broad cloud of leaves
    sk.at(tt[2])
    circ = [(-280, -340, 90), (-200, -430, 120), (-70, -500, 140), (80, -500, 140), (210, -430, 120), (290, -340, 90),
            (0, -400, 150), (-140, -360, 110), (140, -360, 110)]
    circ = [(x + cx * s, y + cy * s, r * s) for cx, cy, r in circ]
    C = cloud_outline(circ, (x, y - 420 * s), n=160)
    sk.add(C, w=w, a=a, dur=dur * 0.22)
    sk.occ(C, dur=0.05, t=tt[4] if t0 is not None else None)
    sk.at(tt[2] + dur * 0.12)
    for k in range(int(26 * min(1.0, s + 0.3))):        # leaf ticks inside the crown
        cx, cy = x + rng.uniform(-260, 260) * s, y + rng.uniform(-560, -330) * s
        sk.add(arc(cx, cy, 16 * s, 9 * s, 200, 340, 8), w=w * 0.45, a=0.45 * a, dur=0.02, adv=0.5)
    if pods:
        sk.at(tt[3])
        for k in range(int(30 * min(1.0, s + 0.25))):
            px = rng.uniform(-300, 300)
            py = -300 + rng.uniform(-30, 40) - 60 * (1 - (abs(px) / 300) ** 2)
            p0 = q(px, py)
            p1 = q(px + rng.uniform(-6, 10), py + 40 + rng.uniform(0, 14))
            p2 = q(px + rng.uniform(4, 14), py + 64 + rng.uniform(0, 16))
            pp = smooth(p0, p1, p2)
            sk.add(pp, w=max(1.2, 2.0 * s ** 0.5), a=0.6 * a, dur=0.03, adv=0.5)
            sk.wash(np.vstack([pp + [4 * s, 0], (pp - [4 * s, 0])[::-1]]), M.POD, 0.95 * a, dur=0.3)
    if wash:
        sk.at(tt[4])
        sk.wash(C, M.LEAF, 0.6 * a, dur=dur * 0.15)
        sk.wash(np.vstack([L, R[::-1]]), (150, 120, 92), 0.55 * a, dur=dur * 0.12)
        for Pp in boughs:
            sk.wash(np.vstack([Pp - [0, 6 * s], (Pp + [0, 6 * s])[::-1]]), (150, 120, 92), 0.5 * a, dur=0.3)
        if shade:
            sk.wash(ellpoly(x, y + 14, 380 * s, 34 * s, 40), M.LEAF, 0.32 * a, dur=dur * 0.15)
    return C


def sapling(sk, x, y, h=46, a=1.0, t0=None, dur=1.4, wash=True):
    """one thin stem with two pairs of small oval leaves, about a hand high"""
    T0 = -50.0 if t0 is None else t0
    sk.at(T0)
    sk.add(smooth((x, y), (x + 2, y - h * 0.5), (x - 1, y - h)), w=2.0, a=a, dur=dur * 0.35)
    for k, (fy, ln) in enumerate(((0.55, 15), (0.92, 12))):
        for sgn in (-1, 1):
            cx, cy = x + sgn * ln * 0.75, y - h * fy - 4
            Lf = ellpoly(cx, cy, ln * 0.75, ln * 0.36, 16)
            Lf = rot(Lf, (cx, cy), sgn * -0.45)
            sk.add(np.vstack([Lf, Lf[:1]]), w=1.5, a=a, dur=dur * 0.12, adv=0.9)
            if wash:
                sk.wash(Lf, M.LEAF, 0.85 * a, dur=0.4)


def growing_tree(sk, x, y, step, t0, dur=1.6, a=1.0):
    """shot 14's far tree, drawn larger in fresh ink over the last step: 1 knee high, 2 man high, 3 the full crown"""
    if step == 1:
        sk.at(t0)
        sk.add(smooth((x, y), (x + 3, y - 60), (x - 2, y - 120)), w=2.4, a=a, dur=dur * 0.4)
        for k, (yy, r) in enumerate(((y - 80, 26), (y - 112, 22))):
            for sg in (-1, 1):
                Lf = rot(ellpoly(x + sg * r, yy, r, r * 0.4, 14), (x + sg * r, yy), sg * -0.4)
                sk.add(np.vstack([Lf, Lf[:1]]), w=1.8, a=a, dur=dur * 0.12)
                sk.wash(Lf, M.LEAF, 0.85 * a, dur=0.4)
    elif step == 2:
        sk.at(t0)
        sk.add(smooth((x - 14, y), (x - 8, y - 120), (x - 12, y - 220)), w=2.6, a=a, dur=dur * 0.25, adv=0.5)
        sk.add(smooth((x + 14, y), (x + 8, y - 120), (x + 12, y - 220)), w=2.6, a=a, dur=dur * 0.25)
        circ = [(x - 70, y - 270, 70), (x + 70, y - 270, 70), (x, y - 320, 90)]
        C = cloud_outline(circ, (x, y - 290), n=100)
        sk.add(C, w=2.6, a=a, dur=dur * 0.4)
        sk.occ(C, dur=0.05)
        sk.wash(C, M.LEAF, 0.6 * a, dur=0.5)
    else:
        carob_tree(sk, x, y, 1.0, t0=t0, dur=dur, a=a, shade=False, seed=11)


# ------------------------------------------------------------------ small things on the road
def marker_stone(sk, now=False, a=1.0, t0=None):
    sk.at(-50.0 if t0 is None else t0)
    x, y = MX, GY + 4
    Pp = np.array([(x - 30, y), (x - 34, y - 70), (x - 28, y - 124), (x - 10, y - 134), (x - 4, y - 118), (x + 6, y - 118),
                   (x + 12, y - 136), (x + 28, y - 128), (x + 34, y - 64), (x + 30, y)], float)
    Pp = smooth(*[tuple(p) for p in Pp], n=60)
    if now:
        Pp = rot(Pp, (x, y), 0.12)
    sk.add(Pp, w=2.8, a=a, dur=0.35)
    sk.occ(Pp, dur=0.05)
    sk.wash(Pp, M.WALLG, 0.75 * a, dur=0.5)
    sk.add(smooth((x - 18, y - 30), (x - 14, y - 80)), w=1.2, a=0.45 * a, dur=0.05)
    if now:
        Lc = rot(ellpoly(x + 4, y - 70, 18, 22, 20), (x, y), 0.12)
        sk.wash(Lc, LICHEN, 0.75 * a, dur=0.4)
        for k in range(5):
            cx, cy = rot(np.array([(x - 6 + 6 * k, y - 76 + (k % 2) * 14)]), (x, y), 0.12)[0]
            sk.add(ell(cx, cy, 4, 3), w=1.0, a=0.55 * a, dur=0.02)


def patch(sk, x=PX, a=1.0, t0=None, wet=False):
    sk.at(-50.0 if t0 is None else t0)
    Pp = ellpoly(x, GY + 6, 66, 11, 30)
    sk.add(arc(x, GY + 6, 66, 11, 160, 380, 30), w=1.6, a=0.8 * a, dur=0.25)
    sk.wash(Pp, (176, 148, 112), 0.55 * a, dur=0.4)
    for k in range(5):
        sk.add(seg((x - 44 + 22 * k, GY + 2), (x - 38 + 22 * k, GY + 6)), w=1.2, a=0.5 * a, dur=0.02)


def mattock(sk, x, a=1.0, t0=None):
    sk.at(-50.0 if t0 is None else t0)
    sk.add(seg((x - 70, GY + 4), (x + 20, GY - 10)), w=4.0, a=a, dur=0.15)
    sk.wash(np.array([(x - 70, GY + 1), (x + 20, GY - 13), (x + 20, GY - 7), (x - 70, GY + 7)]), M.POD, 0.7 * a, dur=0.3)
    blade = np.array([(x + 14, GY - 26), (x + 30, GY - 22), (x + 36, GY + 4), (x + 24, GY + 6)])
    sk.add(np.vstack([blade, blade[:1]]), w=2.2, a=a, dur=0.12)
    sk.wash(blade, (120, 120, 126), 0.6 * a, dur=0.3)


def ground_jar(sk, x, a=1.0, t0=None, mossy=False):
    sk.at(-50.0 if t0 is None else t0)
    F = M.Fig()
    if mossy:          # half sunk in the earth and mossy, tipped a little
        M.jar_parts(F, 0, -40, lo=0, tip=0.35)
    else:
        M.jar_parts(F, 0, -62, lo=0)
    t1 = place(sk, F, x, GY + (26 if mossy else 2), s=1.0, water=(GY + 6) if mossy else None)
    if mossy:
        sk.wash(ellpoly(x - 4, GY - 10, 26, 12, 20), MOSS, 0.7 * a, dur=0.3)
        sk.add(smooth((x - 46, GY + 7), (x, GY + 4), (x + 46, GY + 7)), w=1.6, a=0.8 * a, dur=0.1)
    return t1


def loose_stones(sk, x0, x1, y, xrev=None, a=1.0, seed=4):
    rng = np.random.default_rng(seed)
    x = x0
    while x < x1:
        x += rng.uniform(110, 260)
        if xrev:
            sk.at(xrev(x, 'stones'))
        r = rng.uniform(8, 16)
        Pp = ellpoly(x, y - r * 0.4, r, r * 0.55, 14)
        sk.add(np.vstack([Pp, Pp[:1]]), w=1.6, a=0.8 * a, dur=0.05)
        sk.wash(Pp, M.WALLG, 0.6 * a, dur=0.2)


# ------------------------------------------------------------------ the rock (location B), in its own local frame
def rock_pts(ox, oy, s=1.0):
    """the leaning boulder: its hollow of shade opens to the LEFT (toward the planting spot); local x 0 is where a
    seated man's back rests; y 0 is the ground"""
    q = lambda px, py: (ox + px * s, oy + py * s)
    body = smooth(q(-10, 0), q(10, -120), q(-6, -240), q(-60, -310), q(-170, -360), q(-150, -420), q(-60, -500),
                  q(90, -540), q(240, -500), q(350, -400), q(400, -250), q(410, -110), q(420, 0), n=90)
    hollow = np.vstack([smooth(q(-10, 0), q(10, -120), q(-6, -240), q(-60, -310), q(-170, -360)),
                        smooth(q(-170, -360), q(-150, -250), q(-120, -120), q(-140, 0))])
    lip = smooth(q(-170, -360), q(-110, -330), q(-40, -296))
    return body, hollow, lip


def rock(sk, ox, oy=GY, s=1.0, a=1.0, t0=None, dur=1.6, bush=True, grass=False, paper=False):
    T0 = -50.0 if t0 is None else t0
    body, hollow, lip = rock_pts(ox, oy, s)
    q = lambda px, py: (ox + px * s, oy + py * s)
    sk.at(T0)
    sk.add(body, w=3.0, a=a, dur=dur * 0.45)
    sk.occ(np.vstack([body, [q(420, 4), q(-10, 4)]]), dur=0.05)
    sk.at(T0 + dur * 0.4)
    for Pp in (smooth(q(80, -470), q(150, -380), q(170, -260)), smooth(q(250, -420), q(300, -300), q(310, -160)),
               smooth(q(120, -200), q(200, -120), q(230, -40)), smooth(q(-120, -390), q(-40, -440), q(60, -470))):
        sk.add(Pp, w=1.5, a=0.55 * a, dur=dur * 0.08, adv=0.7)
    sk.wash(np.vstack([body, [q(420, 0), q(-10, 0)]]), M.WALLG, 0.75 * a, dur=dur * 0.3)
    sk.wash(rect(ox + 60 * s, oy - 520 * s, ox + 260 * s, oy - 380 * s), (236, 232, 222), 0.25 * a, dur=0.4)
    for bx in (-85, -55, -28):          # the shade under the overhang, deepest against the stone
        Hh = np.vstack([smooth(q(-10, 0), q(10, -120), q(-6, -240), q(-60, -310), q(-170, -360)),
                        smooth(q(-170, -360), q(bx - 50, -220), q(bx, 0))])
        sk.wash(Hh, SHADE, 0.13 * a, dur=dur * 0.3)
    sk.wash(rect(ox - 210 * s, oy - 10 * s, ox + 10 * s, oy + 2 * s), SHADE, 0.25 * a, dur=0.3)
    if bush:           # a low dry bush on the rock's far side
        sk.at(T0 + dur * 0.7)
        bx = ox + 470 * s
        for k in range(7):
            ang = -1.4 + 0.45 * k
            tip = (bx + 70 * s * math.cos(ang) * 1.3, oy + 70 * s * math.sin(ang) * 0.9 - 30 * s)
            sk.add(smooth((bx, oy), (bx + (tip[0] - bx) * 0.5, oy - 30 * s), tip), w=1.6, a=0.8 * a, dur=0.04)
    if grass:
        grass_on_top(sk, ox, oy, s, a, T0 + dur)


def grass_on_top(sk, ox, oy, s, a, t0, dur=1.2):
    sk.at(t0)
    for k in range(16):
        gx = ox + (-40 + 16 * k) * s
        top = -500 - 40 * (1 - ((k - 8) / 8) ** 2)
        gy = oy + top * s + 6
        sk.add(smooth((gx, gy), (gx + 3, gy - 12 * s), (gx + 6 + 2 * (k % 3), gy - 22 * s)), w=1.5, a=0.85 * a,
               dur=dur / 20, adv=0.8)
    sk.wash(np.array([(ox - 50 * s, oy - 520 * s), (ox + 230 * s, oy - 520 * s), (ox + 230 * s, oy - 500 * s),
                      (ox - 50 * s, oy - 470 * s)]), (170, 186, 120), 0.5 * a, dur=0.5)


def thorns(sk, ox, oy=GY, s=1.0, t0=None, t1=None, a=1.0, seed=8):
    """soft arching thorn stems with small leaves and a few short thorn ticks, growing up from both sides of the
    hollow until they meet across it (a cover, never a cage). The leafy clusters are solid once drawn, filling the
    hollow from the ground up, so a figure behind is covered piece by piece and never seen through."""
    rng = np.random.default_rng(seed)
    T0 = -50.0 if t0 is None else t0
    T1 = (T0 + 0.01) if t1 is None else t1
    q = lambda px, py: np.array((ox + px * s, oy + py * s))
    stems = []
    for k in range(5):        # from the left side, arching up and over to the right
        b = q(-270 + 14 * k, 0)
        m = q(-300 + 20 * k, -170 - 30 * k)
        e = q(-120 + 30 * k + rng.uniform(-16, 16), -260 - 20 * k)
        stems.append(smooth(tuple(b), tuple(m), tuple(e), n=30))
    for k in range(4):        # from the rock side, arching up and over to the left
        b = q(-10 - 14 * k, 0)
        m = q(10 - 10 * k, -170 - 30 * k)
        e = q(-150 - 30 * k + rng.uniform(-16, 16), -250 - 24 * k)
        stems.append(smooth(tuple(b), tuple(m), tuple(e), n=30))
    D = T1 - T0
    for j, st in enumerate(stems):
        ts = T0 + D * 0.6 * (j % 5) / 5 + D * 0.06 * (j // 5)
        sk.at(ts)
        sk.add(st, w=1.4 * s ** 0.5, a=0.5 * a, dur=max(0.2, D * 0.3))
        for f in (0.45, 0.75):
            p = st[int(f * (len(st) - 1))]
            sk.at(ts + D * 0.3 * f)
            sk.add(seg(tuple(p), tuple(p + np.array([8 * s, -7 * s]))), w=1.1, a=0.6 * a, dur=0.02)
    # the leafy mass: clusters on a grid over the hollow, filling from the ground up and from both sides inward
    cells = []
    for row in range(6):
        for col in range(5):
            px = -236 + col * 52 + (row % 2) * 22 + rng.uniform(-14, 14)
            py = -26 - row * 58 + rng.uniform(-14, 14)
            if row >= 5 and col in (0, 4):
                continue
            cells.append((row + abs(col - 2) * 0.3 * (1 if row < 3 else -1) * 0, row, px, py))
    cells.sort(key=lambda c: (c[1], abs(c[2] + 120)))
    for i, (_, row, px, py) in enumerate(cells):
        p = q(px, py)
        r = (34 + rng.uniform(0, 8)) * s
        cl = cloud_outline([(p[0] - r * 0.7, p[1] + rng.uniform(-6, 6) * s, r * rng.uniform(0.6, 0.9)),
                            (p[0] + r * 0.7, p[1] + rng.uniform(-6, 6) * s, r * rng.uniform(0.6, 0.9)),
                            (p[0] + rng.uniform(-8, 8) * s, p[1] - r * 0.55, r * rng.uniform(0.75, 0.95))], tuple(p), n=44)
        ts = T0 + D * (0.15 + 0.85 * i / len(cells))
        sk.at(ts)
        sk.occ(cl, dur=0.01)
        sk.wash(cl, M.THORN, 0.8 * a, dur=0.25)
        o0 = int(rng.uniform(0, 0.5) * len(cl))
        sk.add(cl[o0: o0 + int(len(cl) * 0.3)], w=1.2, a=0.55 * a, dur=0.08)
        for kk in range(3):
            lp = p + rng.uniform(-r, r, 2) * 0.6
            Lf = rot(ellpoly(lp[0], lp[1], 9 * s, 4 * s, 10), tuple(lp), rng.uniform(-1, 1))
            sk.add(np.vstack([Lf, Lf[:1]]), w=1.1, a=0.7 * a, dur=0.02, adv=0.2)
        sk.add(seg(tuple(p + np.array([r * 0.3, 0])), tuple(p + np.array([r * 0.3 + 7 * s, -8 * s]))), w=1.2,
               a=0.75 * a, dur=0.02)


# ------------------------------------------------------------------ the world
def xrev_maker(cam, base, lead=0.7):
    """reveal time of a thing at world x: groups in base are timed (their turn base[g], or when the camera's right
    edge reaches x, whichever is later); every other group is fully drawn before the shot"""
    tt = np.linspace(0, 30, 601)
    edge = np.array([cam(t)[1] + 960 / cam(t)[0] for t in tt])

    def f(x, g):
        if g not in base:
            return -50.0
        k = np.searchsorted(np.maximum.accumulate(edge), x)
        tin = tt[k] if k < len(tt) else 99.0
        return max(base[g], tin - lead)
    return f


def b_world(now=False, sapling_on=True, jar='ground', tree=None, rock_state='before', xrev=None, far=True,
            patch_on=True, tools=True, rock_on=True, seedpatch=False):
    """the whole road. now: A-NOW (the great tree, the leaning stone, the tumbled wall, four far trees, the mossy jar).
    tree: None (no great tree; THEN or before shot 17), 'full', or a start time (drawn stroke by stroke, shot 17).
    xrev(x, group) -> reveal time (shot 2's pan); None: everything fully drawn."""
    R = xrev or (lambda x, g: -50.0)

    def build(sk, S):
        sk.speed = 99999 if xrev is None else 2400
        # ---- sky
        sk.on(0)
        sk.at(-50)
        sky_band(sk, -1800, 4200, -900, WALL_TOP - 60, SKYC, 0.32)
        # ---- hills: one soft line, sand wash
        sk.on(1)
        xs = np.linspace(-1800, 4200, 80)
        hy = lambda x: 470 + 34 * math.sin(x / 520) + 18 * math.sin(x / 190 + 1.3)
        for x0 in np.arange(-1800, 4200, 300):
            sk.at(R(x0, 'hills'))
            xx = np.linspace(x0, x0 + 300, 8)
            sk.add(np.stack([xx, [hy(x) for x in xx]], 1), w=1.8, a=0.7, dur=0.25)
        sk.at(R(-1800, 'hills') if xrev is None else R(400, 'hills'))
        hp = np.vstack([np.stack([xs, [hy(x) for x in xs]], 1), [(4200, ROAD_FAR + 2), (-1800, ROAD_FAR + 2)]])
        sk.wash(hp, M.SAND, 0.45, dur=1.0)
        # ---- the fathers' trees beyond the wall
        sk.on(2)
        if far:
            for x, sc in (FAR_NOW if now else FAR_THEN):
                carob_tree(sk, x, WALL_TOP + 6, sc, t0=None if xrev is None else R(x, 'trees'), dur=1.3,
                           shade=False, seed=int(x))
        # ---- the field wall
        sk.on(3)
        gap = (1480, 1620) if now else None
        for x0 in np.arange(-1800, 4200, 200):
            sk.at(R(x0, 'wall'))
            xa, xb = x0, x0 + 200
            if gap and xb > gap[0] and xa < gap[1]:
                segs = [(xa, gap[0]), (gap[1], xb)]
            else:
                segs = [(xa, xb)]
            for a_, b_ in segs:
                if b_ - a_ < 5:
                    continue
                sk.add(smooth((a_, WALL_TOP + 3 * math.sin(a_ / 70)), ((a_ + b_) / 2, WALL_TOP - 2), (b_, WALL_TOP + 3 * math.sin(b_ / 70))),
                       w=2.0, a=0.85, dur=0.12)
                for k in range(int((b_ - a_) / 50)):
                    xx = a_ + 25 + 50 * k
                    yy = WALL_TOP + 12 + 14 * (k % 3)
                    sk.add(seg((xx - 16, yy), (xx + 16, yy)), w=1.1, a=0.5, dur=0.01)
                sk.wash(rect(a_, WALL_TOP, b_, ROAD_FAR), M.WALLG, 0.45, dur=0.4)
        if gap:
            for k, (xx, yy) in enumerate(((1500, ROAD_FAR - 12), (1540, ROAD_FAR - 8), (1590, ROAD_FAR - 14))):
                Pp = ellpoly(xx, yy, 18, 10, 12)
                sk.add(np.vstack([Pp, Pp[:1]]), w=1.6, a=0.8, dur=0.03)
                sk.wash(Pp, M.WALLG, 0.6, dur=0.2)
        # ---- the road (first of all in shot 2: its ground line)
        sk.on(4)
        for x0 in np.arange(-1800, 4200, 200):
            sk.at(R(x0, 'ground'))
            xx = np.linspace(x0, x0 + 200, 6)
            sk.add(np.stack([xx, ROAD_FAR + 2 * np.sin(xx / 400)], 1), w=1.6, a=0.6, dur=0.1)
            sk.wash(rect(x0, ROAD_FAR, x0 + 200, 1900), M.STRAW, 0.6, dur=0.5)
        loose_stones(sk, -1800, 4200, ROAD_NEAR, xrev=(None if xrev is None else R))
        for x0 in np.arange(-1800, 4200, 400):
            sk.at(R(x0, 'ground') + 0.1)
            xx = np.linspace(x0, x0 + 400, 8)
            sk.add(np.stack([xx, ROAD_NEAR + 4 + 3 * np.sin(xx / 300)], 1), w=1.2, a=0.45, dur=0.12)
        # ---- the planting spot, the marker stone, the tools
        sk.on(6)
        if patch_on and not now:
            patch(sk, t0=None if xrev is None else R(PX, 'patch'))
        if seedpatch:
            patch(sk, x=SEED_X)
        marker_stone(sk, now=now, t0=None if xrev is None else R(MX, 'stone'))
        if tools and not now:
            mattock(sk, 680, t0=None if xrev is None else R(680, 'patch'))
        if jar == 'ground' and not now:
            ground_jar(sk, 990, t0=None if xrev is None else R(990, 'patch'))
        if sapling_on and not now:
            sapling(sk, PX, GY + 4)
        if now:
            ground_jar(sk, 960, mossy=True)
        # ---- the great tree (NOW)
        sk.on(8)
        if now and tree is not None:
            carob_tree(sk, PX, GY + 4, 1.0, t0=None if tree == 'full' else tree, dur=4.2, seed=5)
        # ---- the rock
        sk.on(9)
        if rock_on:
            rt = None if xrev is None else R(RX - 200, 'rock')
            rock(sk, RX, GY, 1.0, t0=rt, dur=1.8, grass=(rock_state == 'after'))
        if rock_state == 'after':
            sk.on(52)
            thorns(sk, RX, GY, 1.0)
    return build


def lightp(mode='day', extra=None):
    """the dry afternoon light; extra(out, u, cam) adds a scene's own change of sky"""
    col, s = {'day': ((246, 236, 214), 0.05), 'now': ((240, 238, 214), 0.05), 'paper': ((255, 255, 255), 0.0),
              'gold': ((246, 222, 170), 0.09)}[mode]

    def p(out, u, cam, S=None):
        out = tint(out, s, col)
        return extra(out, u, cam) if extra else out
    return p


# ------------------------------------------------------------------ figures
def hfig(u, who, x, f=1, y=GY, s=1.0, layer=30, seed=7, t_rev=None, speed=2600, **kw):
    return dynfig(u, t_rev, M.man(who, **kw), x, y, layer=layer, seed=seed, speed=speed, s=s, f=f)


def hwalk(u, who, x, f=1, y=GY, s=1.0, period=1.0, amp=0.6, layer=30, seed=7, **kw):
    st, lift, bob = gait(u, period, amp)
    return dynfig(None if False else u, None, M.man(who, stride=st, lift=lift, **kw), x, y + bob * s, layer=layer,
                  seed=seed, s=s, f=f)


def talk(u, windows, rate=6.0, base='flat'):
    return 'open' if talking(u, windows, rate) else base


# ================================================================== S1 hook (paper insert): the rock, Honi and his bread
PR = (1060, 830, 0.8)        # the rock on paper: origin x, ground y, scale


def b_paper(after=False, timed=True):
    def build(sk, S):
        sk.speed = 3000
        ox, oy, s = PR
        sk.on(2)
        sk.at(0.0 if timed else -50)
        sk.add(smooth((380, oy + 2), (1060, oy - 2), (1740, oy + 2)), w=2.0, a=0.8, dur=0.35 if timed else 0.01)
        sk.wash(rect(380, oy, 1740, oy + 40), M.STRAW, 0.35, dur=0.4)
        sk.on(4)
        rock(sk, ox, oy, s, t0=0.3 if timed else None, dur=1.0, bush=False, grass=after)
        if after:
            sk.on(52)
            thorns(sk, ox, oy, s)
    return build


def d_hook(u, S):
    ox, oy, s = PR
    return hfig(u, 'honi', ox - 60 * s, f=-1, y=oy, s=s, layer=30, seed=9, t_rev=1.15, speed=3600, pose='sit',
                near=(64, -118), loaf='near', far=(-30, -40), tilt=0.05, brow='soft')


S1 = scene('hook', start_v=V('hook') - 0.9, build=b_paper(False), dyn=d_hook, seed=3)
S1._cam = camk([(0.0, (2.0, 960, 640)), (8.0, (2.04, 958, 642))])
S1.post = lightp('paper')


def d_hook2(u, S):
    ox, oy, s = PR
    hold = M.H['beard_hold']
    return hfig(u, 'honi', ox - 300 * s, f=-1, y=oy, s=s, layer=60, seed=9, old=True, near=hold, beard_tip=hold,
                far=(-6, -124), tilt=0.16, brow='up')


S1b = scene('hook2', start_v=V('stood') - 0.08, build=b_paper(True, timed=False), dyn=d_hook2, seed=3)
S1b._cam = camk([(0.0, (2.04, 958, 642)), (6.0, (2.08, 956, 644))])
S1b.post = lightp('paper')
_tt = S1b.L(GAPS[0][0]) - 0.05
S1b.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=82, t0=_tt + 0.1, dur=0.7, knock=True),
             dict(txt='Honi and the Carob Tree', size=112, bold=True, x=960, y=176, t0=_tt + 0.35, dur=1.2, knock=True)]


# ================================================================== S2 the road, drawn as the camera travels with Honi
C2 = [(0.0, (1.0, -160, 520)), (2.0, (1.0, -160, 520)), (None, (1.0, 640, 520))]


def _s2():
    st = V('longago') - 0.3
    end = V('beside') - 0.3 - st
    keys = [(0.0, C2[0][1]), (2.0, C2[1][1]), (end, C2[2][1])]
    return st, end, keys


_st2, _end2, _k2 = _s2()
_cam2 = lambda u: env(u, _k2) if u < _end2 else (1.0, 640 + 120 * (u - _end2), 520)
_rev2 = xrev_maker(_cam2, dict(ground=0.0, stones=0.25, wall=0.4, hills=0.6, trees=0.9, stone=1.6, patch=99, rock=99))


def honi_x2(u):
    """Honi's walk from the left, across shots 2 and 3: steady, then slowing to his stop"""
    return lin(u, 0.5, _end2, -900, 700)


def d_road(u, S):
    x = honi_x2(u)
    if u < 0.5:
        return []
    return hwalk(u, 'honi', x, f=1, period=1.0, amp=0.62, near=(44 + 6 * math.sin(u * 6.28), -128), staff='near',
                 far=(-8, -124), layer=30, seed=11)


S2 = scene('road', start_v=_st2, build=b_world(now=False, sapling_on=False, xrev=_rev2), dyn=d_road, seed=5)
S2._cam = _cam2
S2.post = lightp('day')


# ================================================================== S3 the pan arrives at the planting spot
def d_beside(u, S):
    out = []
    t_pl = 2.2            # once Honi has walked past the patch: ground and tools first, then the old man
    out += hfig(u, 'planter', PLX, f=1, layer=30, seed=21, t_rev=t_pl, speed=3200, pose='kneel', near=(100, -12),
                far=(86, -16), bow=0.5)
    # Honi: walking on from shot 2, slowing to a stop right of the marker stone; he turns to face the old man
    t_stop = S.L(T('planting_e')) - 0.2
    x0 = 700
    if u < t_stop:
        k = min(1.0, u / t_stop)
        x = x0 + (HX - x0) * (1 - (1 - k) ** 2)
        period = 1.0 + 0.6 * k
        return out + hwalk(u, 'honi', x, f=1, period=period, amp=0.62 * (1 - 0.5 * k), near=(44, -128), staff='near',
                           far=(-8, -124), layer=34, seed=11)
    return out + hfig(u, 'honi', HX, f=-1, layer=34, seed=11, near=M.H['staff_lean'], staff='near', far=(-6, -124))


S3 = scene('beside', start_v=V('beside') - 0.3,
           build=b_world(now=False, sapling_on=False, xrev=xrev_maker(lambda u: (1.0, 640, 520), dict(patch=0.1))),
           dyn=d_beside, seed=5)
S3._cam = lambda u: (1.0, ease(u, 0.0, 2.6, 640 + 0.0, 1000), ease(u, 0.0, 2.6, 520, 540))
S3.post = lightp('day')


# ================================================================== S4 close: the sapling between the old man's hands
def b_close(sap_t=None, wet=0.0):
    base = b_world(now=False, sapling_on=False, jar='ground')

    def build(sk, S):
        base(sk, S)
        sk.on(7)
        sk.speed = 99999
        sapling(sk, PX, GY + 4, t0=sap_t, dur=1.6)
    return build


def d_sapling(u, S):
    out = []
    ts = S.L(T('sapling')) + 0.2
    # the old man's hands low in the earth either side of it; one rests open beside it for a moment
    rest = S.L(T('sapling_e')) - 0.3
    near = (100, -12) if not (rest < u < rest + 1.3) else (120, -26)
    out += hfig(u, 'planter', PLX, f=1, layer=30, seed=21, pose='kneel', near=near, far=(84, -14), bow=0.5)
    tst = S.L(T('stopped'))
    if u > tst - 0.5:
        x = ease(u, tst - 0.5, tst + 0.2, HX + 130, HX)
        out += hfig(u, 'honi', x, f=-1, layer=34, seed=11, near=M.H['staff_lean'], staff='near', far=(-6, -124))
    return out


S4 = scene('sapling', start_v=V('sapling') - 0.3, dyn=d_sapling, seed=5)
S4._build = b_close(sap_t=S4.L(T('sapling')) + 0.2)
S4._cam = camk([(0.0, (2.6, 960, 612)), (8.0, (2.75, 950, 616))])
S4.post = lightp('day')


# ================================================================== S5-S7 the two-shot at the sapling
CAM2S = (2.0, 1015, 525)


def planter_kneel(u, extra=None, **kw):
    d = dict(pose='kneel', near=(100, -12), far=(86, -16), bow=0.5)
    d.update(kw)
    return hfig(u, 'planter', PLX, f=1, layer=30, seed=21, **d)


def d_tell(u, S):
    out = planter_kneel(u)
    tp = S.L(T('tellme'))
    k = ss((u - tp + 0.2) / 0.6)
    hand = (M.H['staff_lean'][0] + (M.H['point_down'][0] - M.H['staff_lean'][0]) * k, -150)
    mouth = talk(u, [(tp, S.L(T('tellme_e')))])
    out += hfig(u, 'honi', HX, f=-1, layer=34, seed=11, near=hand, far=(-4, -124), staff='far', bow=0.1 * k,
                mouth=mouth, brow='up')
    return out


S5 = scene('tell', start_v=V('tellme') - 0.3, build=b_world(now=False), dyn=d_tell, seed=5)
S5._cam = camk([(0.0, CAM2S), (6.0, (2.02, 1015, 525))])
S5.post = lightp('day')


def d_seventy(u, S):
    t7 = S.L(T('seventy1'))
    up = ss((u - t7 + 0.5) / 0.4) * (1 - ss((u - S.L(T('seventy1_e')) - 0.2) / 0.5))
    mouth = talk(u, [(t7, t7 + 0.9)])
    out = planter_kneel(u, bow=0.5 - 0.2 * up, tilt=-0.38 * up, mouth=mouth)
    out += hfig(u, 'honi', HX, f=-1, layer=34, seed=11, near=M.H['side'], far=(-4, -124), staff='far')
    return out


S6 = scene('seventy', start_v=V('seventy1') - 0.3, build=b_world(now=False), dyn=d_seventy, seed=5)
S6._cam = camk([(0.0, (2.0, 930, 540)), (6.0, (2.04, 925, 542))])
S6.post = lightp('day')
S6.texts = [card('Seventy years.', S6.L(T('seventy1')) + 0.3, size=96, x=820, y=170, dur=1.0)]


def d_laugh(u, S):
    tl, t2, te = S.L(T('laughed')), S.L(T('seventy2')), S.L(T('eat'))
    back = ss((u - tl) / 0.35) * (1 - ss((u - tl - 1.4) / 0.6))
    shake = 0.05 * math.sin((u - tl) * 2 * math.pi * 3.0) * (tl < u < tl + 1.0)
    palm = ss((u - t2 + 0.1) / 0.4)
    tip = ss((u - te) / 0.5)
    hx = M.H['side'][0] + (M.H['palm_waist'][0] - M.H['side'][0]) * palm + (M.H['palm_tip'][0] - M.H['palm_waist'][0]) * tip
    hy = M.H['side'][1] + (M.H['palm_waist'][1] - M.H['side'][1]) * palm + (M.H['palm_tip'][1] - M.H['palm_waist'][1]) * tip
    mouth = 'open' if back > 0.5 else talk(u, [(t2, S.L(T('eat_e')))], base='smile')
    out = planter_kneel(u, mouth='smile' if u > tl + 0.6 else 'flat')
    out += hfig(u, 'honi', HX, f=-1, layer=34, seed=11, near=(hx, hy), far=(-4, -124), staff='far', tilt=-0.28 * back,
                bow=-0.04 * back + shake, mouth=mouth, brow='up')
    return out


S7 = scene('laugh', start_v=V('laughed') - 0.3, build=b_world(now=False), dyn=d_laugh, seed=5)
S7._cam = camk([(0.0, CAM2S), (7.0, (2.02, 1015, 525))])
S7.post = lightp('day')


# ================================================================== S8 close: two presses of the earth
def d_press(u, S):
    tp = S.L(T('pressed'))
    pr = 0.0
    for k in range(2):
        a = tp + 0.5 + 0.9 * k
        pr = max(pr, math.sin(math.pi * min(1, max(0, (u - a) / 0.6))))
    out = planter_kneel(u, near=(96, -12 + 10 * pr), far=(118, -12 + 10 * pr), bow=0.5 + 0.06 * pr)
    out += hfig(u, 'honi', HX, f=-1, layer=34, seed=11, near=M.H['side'], far=(-4, -124), staff='far')
    return out


S8 = scene('press', start_v=V('pressed') - 0.3, build=b_world(now=False), dyn=d_press, seed=5)
S8._cam = camk([(0.0, (2.75, 950, 620)), (5.0, (2.8, 948, 622))])
S8.post = lightp('day')


# ================================================================== S9 "I found carob trees waiting for me"
def d_found(u, S):
    tw = S.L(T('whenI'))
    sitback = u > tw + 0.3
    pt = ss((u - tw - 0.4) / 0.7)
    mouth = talk(u, [(tw, S.L(T('fathers_e')))])
    if not sitback:
        out = planter_kneel(u, mouth=mouth)
    else:
        hand = (40 + 120 * pt, -90 - 150 * pt)
        out = hfig(u, 'planter', PLX - 20, f=-1, layer=30, seed=21, pose='heels', near=hand, far=(40, -70),
                   tilt=-0.15 * pt, mouth=mouth)
    look = ss((u - tw - 0.9) / 0.6)
    out += hfig(u, 'honi', HX, f=-1, layer=34, seed=11, near=M.H['side'], far=(-4, -124), staff='far', tilt=-0.22 * look)
    return out


S9 = scene('found', start_v=V('whenI') - 0.3, build=b_world(now=False), dyn=d_found, seed=5)
S9._cam = camk([(0.0, (1.05, 1000, 520)), (S9.L(T('found')), (1.05, 1000, 520)),
                (S9.L(T('fathers')) + 0.2, (1.6, 470, 420)), (S9.L(T('fathers_e')) + 2.0, (1.62, 465, 418))])
S9.post = lightp('day')


# ================================================================== S10 "So I plant for my children." The jar.
def d_so(u, S):
    ts = S.L(T('so'))
    tip = ss((u - ts) / 0.8) * 0.75
    mouth = talk(u, [(ts, S.L(T('so_e')))])
    out = hfig(u, 'planter', PLX, f=1, layer=30, seed=21, pose='kneel', near=(84, -70), far=(70, -66), bow=0.32,
               mouth=mouth)
    F = M.Fig()
    M.jar_parts(F, 0, 0, lo=0, tip=tip)
    jx, jy = PLX + 78, GY - 92
    out += dynfig(u, None, F, jx, jy, layer=36, seed=23)
    if tip > 0.5:          # a thin stroke of water from the mouth to the foot of the sapling, and a dark ring
        mx, my = rot(np.array([(0.0, 0.0)]), (0, 30), tip)[0] + np.array([jx, jy])
        out.append(('s', smooth((mx + 4, my), (mx + 14, my + 30), (PX + 4, GY - 2)), 2.2, 0.9, 37))
        out.append(('w', np.vstack([smooth((mx + 2, my), (mx + 12, my + 30), (PX + 2, GY)),
                                    smooth((PX + 7, GY), (mx + 17, my + 30), (mx + 7, my))]), (120, 160, 200), 0.8, 37))
    wet = ss((u - ts - 0.9) / 1.6)
    if wet > 0:
        out.append(('w', ellpoly(PX, GY + 6, 16 + 30 * wet, 4 + 6 * wet, 24), (140, 112, 84), 0.55 * wet, 7))
    out += hfig(u, 'honi', HX, f=-1, layer=34, seed=11, near=M.H['side'], far=(-4, -124), staff='far', tilt=0.08)
    return out


S10 = scene('so', start_v=V('so') - 0.3, build=b_world(now=False, jar=None), dyn=d_so, seed=5)
S10._cam = camk([(0.0, CAM2S), (8.0, (2.03, 1012, 525))])
S10.post = lightp('day')
S10.texts = [card('I plant for my children.', S10.L(T('so')) + 0.5, size=86, x=900, y=180, dur=1.4)]


# ================================================================== S11 Honi alone: no answer
def d_noanswer(u, S):
    tn = S.L(T('noanswer'))
    k = ss((u - tn) / 0.6)
    hand = (M.H['palm_waist'][0] + (M.H['side'][0] - M.H['palm_waist'][0]) * k,
            M.H['palm_waist'][1] + (M.H['side'][1] - M.H['palm_waist'][1]) * k)
    look = env(u, [(tn + 0.6, 0.12), (tn + 1.3, -0.2), (tn + 2.2, -0.2), (tn + 2.8, 0.12)])
    return hfig(u, 'honi', HX, f=-1, layer=34, seed=11, near=hand, far=(-4, -124), staff='far', tilt=look)


S11 = scene('noanswer', start_v=V('noanswer') - 0.3, build=b_world(now=False), dyn=d_noanswer, seed=5)
S11._cam = camk([(0.0, (2.6, 1170, 500)), (5.0, (2.65, 1168, 500))])
S11.post = lightp('day')


# ================================================================== S12 he walks on to the rock, sits, eats
def _s12():
    st = V('walked') - 0.3
    tsit = V('sat') + 0.6 - st
    return st, tsit


_st12, _sit12 = _s12()
_walk12 = (0.3, _sit12 - 0.4)


def honi_x12(u):
    return lin(u, _walk12[0], _walk12[1], HX + 40, SEAT + 80)


_cam12 = lambda u: (1.0, ease(u, 0.0, _sit12 + 0.3, 1020, RX - 180), ease(u, 0.0, _sit12 + 0.3, 540, 480))
_rev12 = xrev_maker(_cam12, dict(rock=0.0), lead=1.2)


def d_walk12(u, S):
    out = []
    out += hfig(u, 'planter', PLX, f=1, layer=30, seed=21, pose='kneel', near=(100, -12), far=(86, -16), bow=0.5)
    ta = S.L(T('ate'))
    if u < _walk12[1]:
        return out + hwalk(u, 'honi', honi_x12(u), f=1, period=0.9, amp=0.68, near=(44, -128), staff='near',
                           far=(-8, -124), layer=34, seed=11)
    if u < _sit12:            # stopped, turned toward the hollow (facing left), the staff still in hand
        return out + hfig(u, 'honi', SEAT + 80, f=-1, layer=34, seed=11, near=M.H['staff'], staff='near', far=(-6, -124))
    k = ss((u - ta + 0.3) / 0.6) * (1 - ss((u - S.L(T('ate_e')) - 0.4) / 0.6))
    hand = (60 - 14 * k, -120 - 66 * k)
    out += hfig(u, 'honi', SEAT, f=-1, layer=34, seed=11, pose='sit', near=hand, loaf='near' if u > ta - 0.6 else None,
                far=(-30, -40))
    out += staff_on_ground(SEAT - 150)
    return out


def staff_on_ground(x, L=33):
    return [('s', smooth((x - 70, GY + 8), (x + 40, GY + 4), (x + 150, GY - 2)), 3.2, 1.0, L)]


S12 = scene('walk', start_v=_st12, build=b_world(now=False, xrev=_rev12), dyn=d_walk12, seed=5)
S12._cam = _cam12
S12.post = lightp('day')


# ================================================================== S13 the warm afternoon; his eyes close
def d_warm(u, S):
    tw, tc = S.L(T('warm')), S.L(T('closed'))
    back = ss((u - tc + 0.6) / 0.5)
    nod = math.sin(math.pi * min(1, max(0, (u - tc + 0.1) / 0.7))) * 0.25
    out = hfig(u, 'honi', SEAT, f=-1, layer=34, seed=11, pose='sit', near=(70, -110), loaf='near', far=(-30, -40),
               tilt=-0.12 * back + nod + 0.08 * ss((u - tc - 0.6) / 0.5),
               eyes='closed' if u > tc + 0.2 else 'open', brow='soft')
    out += staff_on_ground(SEAT - 150)
    return out


def warm_post(S):
    def p(out, u, cam):
        g = ss((u - S.L(T('warm'))) / 1.2)
        return tint(out, 0.05 + 0.05 * g, (246, 226, 180))
    return p


S13 = scene('warm', start_v=V('warm') - 0.3, build=b_world(now=False), dyn=d_warm, seed=5)
S13._cam = camk([(0.0, (2.0, RX - 90, 520)), (8.0, (2.06, RX - 92, 522))])
S13.post = lightp('day', extra=warm_post(S13))


# ================================================================== S14 the sleep: one locked-off frame
CAM14 = (0.56, 1782, 392)


def b_sleep(sk, S):
    b_world(now=False, sapling_on=True, jar=None, tools=False)(sk, S)
    sk.speed = 2200
    L = S.L
    sk.on(8)
    growing_tree(sk, PX, GY + 4, 1, L(T('slept')) + 0.6, dur=1.4)
    growing_tree(sk, PX, GY + 4, 2, L(T('nobody')) - 0.4, dur=1.6)
    growing_tree(sk, PX, GY + 4, 3, L(T('summers')) - 0.2, dur=3.0)
    sk.on(52)
    thorns(sk, RX, GY, 1.0, t0=L(T('thorns')), t1=L(T('hid_e')) - 0.2)
    sk.on(9)
    grass_on_top(sk, RX, GY, 1.0, 1.0, L(T('summers')) + 0.6, dur=2.2)


def d_sleep(u, S):
    out = hfig(u, 'honi', SEAT, f=-1, layer=34, seed=11, pose='sit', near=(70, -110), loaf='near', far=(-30, -40),
               tilt=0.14, eyes='closed')
    out += staff_on_ground(SEAT - 150)
    tr0, tr1 = S.L(T('rains')), S.L(T('andwent')) + 0.3
    if tr0 - 0.2 < u < tr1 + 0.4:          # slanting rain strokes drawn across the frame, then gone
        k = min(1.0, (u - tr0 + 0.2) / 0.3) * (1 - min(1.0, max(0.0, (u - tr1) / 0.4)))
        rng = np.random.default_rng(int(u * 24) // 2)
        z, cx, cy = CAM14
        for i in range(70):
            x = rng.uniform(cx - 1800, cx + 1800)
            y = rng.uniform(cy - 950, cy + 900)
            out.append(('s', seg((x, y), (x - 26, y + 70)), 1.4, 0.55 * k, 70))
    tn = S.L(T('nobody'))
    if tn - 0.1 < u < tn + 4.5:            # one small passer-by along the road, left to right, not turning his head
        x = lin(u, tn - 0.1, tn + 4.5, CAM14[1] - 1750, CAM14[1] + 1750)
        out += hwalk(u, 'passer', x, f=1, y=GY + 40, s=0.86, period=0.95, amp=0.6, near=(40, -126), far=(-10, -126),
                     layer=60, seed=41)
    return out


def sleep_post(S):
    def p(out, u, cam):
        L = S.L
        out = tint(out, 0.05, (246, 236, 214))
        r = ss((u - L(T('rains')) + 0.2) / 0.5) * (1 - ss((u - L(T('andwent')) - 0.2) / 0.8))
        if r > 0.01:
            out = tint(out, 0.16 * r, M.RAIN)
        ts = L(T('summers'))
        # three dusks, slower each time
        ph = [(ts, 1.1), (ts + 1.4, 1.5), (ts + 3.2, 2.0)]
        d = 0.0
        for a, w in ph:
            if a < u < a + w:
                d = max(d, math.sin(math.pi * (u - a) / w))
        if d > 0.01:
            out = tint(out, 0.17 * d, M.DUSK)
        return out
    return p


S14 = scene('sleep', start_v=V('slept') - 0.3, build=b_sleep, dyn=d_sleep, seed=5)
S14._cam = CAM14
S14.post = sleep_post(S14)


# ================================================================== S15 he wakes: a hand through the thorns; the beard
def b_rock_after(sk, S):
    b_world(now=False, sapling_on=True, jar=None, tools=False, rock_state='after')(sk, S)


def d_push(u, S):
    out = []
    tw = S.L(T('woke'))
    k = ss((u - tw - 0.1) / 0.8)
    # the hand and a pale indigo sleeve come out between the stems (drawn above the thorns), pushing them aside
    F = M.Fig()
    x0, y0 = RX - 255, GY - 150
    hx, hy = x0 - 30 - 116 * k, y0 + 14 + 8 * k
    M.arm2(F, (0, 0), (x0 - hx, hy - y0), M.INDIGO2, M.SKIN_H, lo=0)
    out += dynfig(u, None, F, x0, y0, layer=45, seed=13, f=-1)
    for j in range(3):           # three stems at the bush's edge, bent aside by the hand
        bx = RX - 300 + 14 * j
        mid = (bx - 10 - (bx - hx + 30) * k * 0.9, hy - 30 + 28 * j)
        out.append(('s', smooth((bx, GY), mid, (bx + 10, GY - 300 + 20 * j)), 1.4, 0.6, 53))
    return out


S15 = scene('push', start_v=V('woke') - 0.3, build=b_rock_after, dyn=d_push, seed=5)
S15._cam = camk([(0.0, (2.3, RX - 120, 540)), (4.0, (2.32, RX - 122, 540))])
S15.post = lightp('day')


def d_beard(u, S):
    tb = S.L(T('beard'))
    k = ss((u - tb - 0.4) / 0.7)
    hand = (70 + (70 - 70) * k, -110 + (-132 + 110) * k)
    tip = (92 + (70 - 92) * k, -104 + (-132 + 104) * k)
    return hfig(u, 'honi', SEAT, f=-1, layer=34, seed=11, pose='sit', old=True, near=hand, beard_tip=tip, far=(-30, -40),
                tilt=0.14 * k, brow='up') + staff_on_ground(SEAT - 150)


def b_hollow(sk, S):
    b_world(now=False, sapling_on=True, jar=None, tools=False)(sk, S)
    sk.on(9)
    grass_on_top(sk, RX, GY, 1.0, 1.0, -50)
    sk.on(52)
    # inside the hollow the thorns stand at the edges of the frame, a green curtain at left
    for k in range(6):
        bx = RX - 330 + 20 * k
        sk.add(smooth((bx, GY), (bx - 50, GY - 160 - 20 * k), (bx + 60, GY - 300 - 30 * k)), w=1.4, a=0.5)
        for f in (0.4, 0.7, 0.95):
            p = (bx - 30 + 40 * f, GY - (300 + 30 * k) * f)
            cl = cloud_outline([(p[0] - 18, p[1], 24), (p[0] + 18, p[1], 24), (p[0], p[1] - 16, 26)], p, n=40)
            sk.occ(cl, dur=0.01)
            sk.wash(cl, M.THORN, 0.85)


S15b = scene('beard', start_v=V('beard') - 0.25, build=b_hollow, dyn=d_beard, seed=5)
S15b._cam = camk([(0.0, (2.1, RX - 100, 530)), (5.0, (2.14, RX - 100, 532))])
S15b.post = lightp('day')


# ================================================================== S16-S17 back to the road; the great tree
def _s16():
    st = V('back') - 0.3
    e = V('where') - 0.3 - st
    return st, e


_st16, _e16 = _s16()
X16E = RX - 300 - 105 * (_e16 - 0.6)       # where Honi is when shot 16 ends


def honi_x16(u):
    return RX - 300 if u < 0.6 else lin(u, 0.6, _e16, RX - 300, X16E)


_cam16 = lambda u: (1.4, min(RX - 150, honi_x16(u) + 60), 520)


def d_back(u, S):
    if u < 0.6:
        return hfig(u, 'honi', RX - 300, f=-1, layer=60, seed=11, old=True, near=M.H['staff'], staff='near',
                    far=(-6, -124), beard_tip=(44, -150))
    return hwalk(u, 'honi', honi_x16(u), f=-1, period=1.15, amp=0.5, near=(44, -128), staff='near', far=(-8, -124),
                 layer=60, seed=11, old=True, beard_tip=(44, -150))


S16 = scene('back', start_v=_st16, build=b_world(now=True, rock_state='after'), dyn=d_back, seed=5)
S16._cam = _cam16
S16.post = lightp('now')


def d_where(u, S):
    tw = S.L(T('where'))
    t_stop = 3.4
    hx = MX + 110
    if u < t_stop:
        x = X16E + (hx - X16E) * (1 - (1 - u / t_stop) ** 2)
        return hwalk(u, 'honi', x, f=-1, period=1.2, amp=0.5 * (1 - 0.6 * u / t_stop), near=(44, -128), staff='near',
                     far=(-8, -124), layer=40, seed=11, old=True, beard_tip=(44, -150))
    up = ss((u - S.L(T('heavy')) + 1.5) / 1.4)
    return hfig(u, 'honi', hx, f=-1, layer=40, seed=11, old=True, near=M.H['staff'], staff='near', far=(-6, -124),
                beard_tip=(44, -150), tilt=-0.3 * up, brow='up')


S17 = scene('where', start_v=V('where') - 0.3, dyn=d_where, seed=5)
S17._build = b_world(now=True, tree=S17.L(T('where')) + 1.6, rock_state='after')
_tl17 = S17.L(T('heavy_e'))
S17._cam = camk([(0.0, (1.4, X16E + 20, 520)), (3.4, (1.15, 870, 540)), (S17.L(T('where')) + 1.8, (1.15, 870, 540)),
                 (_tl17 - 0.6, (1.25, 860, 330)), (_tl17 + 1.6, (0.86, 930, 420))])
S17.post = lightp('now')


# ================================================================== S18-S19 under the tree: the grandson
GS_HX = MX + 110          # Honi under the tree


def grandson_pick(u, t0):
    """reach up, pick, lower into the basket, reach again (a 2.4 s cycle from t0)"""
    ph = ((u - t0) % 2.4) / 2.4
    k = math.sin(math.pi * min(1, ph / 0.5)) if ph < 0.5 else 0.0
    up = M.H['pick_up']
    lo = (56, -150)
    return (lo[0] + (up[0] - lo[0]) * k, lo[1] + (up[1] - lo[1]) * k)


def d_picking(u, S):
    out = []
    hand = grandson_pick(u, 0.2)
    out += hfig(u, 'grandson', GSX, f=-1, layer=34, seed=31, near=hand, far=M.H['basket'], basket='far',
                pod='near' if hand[1] > -200 else None)
    ta = S.L(T('didyou'))
    tin = S.L(T('picking_e')) - 1.4
    if u > tin:
        x = ease(u, tin, tin + 1.4, GS_HX + 360, GS_HX)
        k = ss((u - ta) / 0.5)
        hand = (M.H['side'][0] + (M.H['palm_chest'][0] - M.H['side'][0]) * k,
                M.H['side'][1] + (M.H['palm_chest'][1] - M.H['side'][1]) * k)
        mouth = talk(u, [(ta, S.L(T('didyou_e')))])
        out += hfig(u, 'honi', x, f=-1, layer=40, seed=11, old=True, near=hand, far=(-4, -124), staff='far',
                    beard_tip=(44, -150), mouth=mouth)
    return out


CAM18 = (1.55, 960, 500)
S18 = scene('picking', start_v=V('picking') - 0.3, build=b_world(now=True, tree='full', rock_state='after'),
            dyn=d_picking, seed=5)
S18._cam = camk([(0.0, CAM18), (6.0, (1.57, 960, 500))])
S18.post = lightp('now')


def d_son(u, S):
    out = []
    tn, tg = S.L(T('notI')), S.L(T('grandfather'))
    shake = 0.12 * math.sin((u - tn) * 2 * math.pi / 0.6) * (tn < u < tn + 0.6)
    k = ss((u - tg) / 0.6)
    hand = (40 + (M.H['trunk'][0] - 40) * k, -126 + (M.H['trunk'][1] + 126) * k)
    mouth = talk(u, [(tn, S.L(T('son_e')))], base='smile')
    out += hfig(u, 'grandson', GSX, f=1, layer=30, seed=31, near=hand, far=M.H['basket'], basket='far', mouth=mouth,
                tilt=shake)
    out += hfig(u, 'honi', GS_HX, f=-1, layer=40, seed=11, old=True, near=M.H['side'], far=(-4, -124), staff='far',
                beard_tip=(44, -150))
    return out


S19 = scene('son', start_v=V('smiled') - 0.3, build=b_world(now=True, tree='full', rock_state='after'), dyn=d_son,
            seed=5)
S19._cam = camk([(0.0, CAM18), (8.0, (1.57, 960, 500))])
S19.post = lightp('now')
S19.texts = [card("I am his son's son.", S19.L(T('son')) + 0.3, size=86, x=760, y=180, dur=1.3)]


# ================================================================== S20 up into the branches; the jar; the basket
def d_looked(u, S):
    up = ss((u - S.L(T('looked')) - 0.1) / 0.8)
    return hfig(u, 'honi', GS_HX, f=-1, layer=40, seed=11, old=True, near=M.H['side'], far=(-4, -124), staff='far',
                beard_tip=(44, -150), tilt=-0.34 * up, brow='up')


S20 = scene('looked', start_v=V('looked') - 0.3, build=b_world(now=True, tree='full', rock_state='after'),
            dyn=d_looked, seed=5)
S20._cam = camk([(0.0, (2.2, GS_HX - 60, 520)), (S20.L(T('looked')) + 0.4, (2.2, GS_HX - 60, 520)),
                 (S20.L(T('looked_e')) + 0.3, (1.8, 980, 260))])
S20.post = lightp('now')

S20b = scene('gone', start_v=V('longgone') - 0.12, build=b_world(now=True, tree='full', rock_state='after'), seed=5)
S20b._cam = camk([(0.0, (2.5, 1000, 640)), (3.0, (2.56, 1002, 642))])
S20b.post = lightp('now')


def d_basket(u, S):
    out = hfig(u, 'grandson', GSX, f=1, layer=34, seed=31, near=(40, -126), far=M.H['basket'], basket='far')
    bx, by = GSX + 50, GY - 160
    td = 0.5
    k = min(1.0, max(0.0, (u - td) / 0.7))
    if u > td:            # one pod drops in from above and settles among the others
        y = by - 300 + 300 * k * k - 14
        x = bx + 6
        pp = smooth((x - 10, y - 10), (x, y + 10), (x + 14, y + 26))
        L = 45 if k < 1 else 33
        out.append(('w', np.vstack([pp + [4, 0], (pp - [4, 0])[::-1]]), M.POD, 0.95, L))
        out.append(('s', pp, 1.6, 0.7, L))
    return out


S20c = scene('basket', start_v=V('arriving') - 0.12, build=b_world(now=True, tree='full', rock_state='after'),
             dyn=d_basket, seed=5)
S20c._cam = camk([(0.0, (3.6, GSX + 52, GY - 150)), (4.0, (3.64, GSX + 52, GY - 150))])
S20c.post = lightp('now')


def d_basket_bg(u, S):
    return []


# ================================================================== S21 the pod: Honi eats from the tree
GS21 = 930


def d_pod(u, S):
    out = []
    tp, tw, ta, tsw = S.L(T('pod')), S.L(T('who')), S.L(T('atefrom')), S.L(T('sweet'))
    take = tp + 1.6
    offer = ss((u - tp) / 0.6)
    gh = (40 + (M.H['offer'][0] - 40) * offer, -126 + (M.H['offer'][1] + 126) * offer)
    if u > take + 0.4:
        gh = (M.H['offer'][0] + (40 - M.H['offer'][0]) * ss((u - take - 0.4) / 0.6),
              M.H['offer'][1] + (-126 - M.H['offer'][1]) * ss((u - take - 0.4) / 0.6))
    out += hfig(u, 'grandson', GS21, f=1, layer=34, seed=31, near=gh, far=M.H['basket'], basket='far',
                pod='near' if u < take else None, mouth='smile' if u > tsw else 'flat')
    # Honi reaches, takes it, looks at it, brings it to his mouth on "ate from the tree"
    reach = ss((u - take + 0.6) / 0.6)
    look = ss((u - take - 0.2) / 0.6)
    mouth_k = ss((u - ta) / 0.6)
    hx = M.H['side'][0] + (M.H['offer'][0] - 6 - M.H['side'][0]) * reach
    hy = M.H['side'][1] + (M.H['offer'][1] - M.H['side'][1]) * reach
    hx += (96 - hx) * look * (1 - mouth_k)
    hy += (-190 - hy) * look * (1 - mouth_k)
    if mouth_k > 0:
        hx = 96 + (M.H['mouth'][0] - 96) * mouth_k
        hy = -190 + (M.H['mouth'][1] + 190) * mouth_k
    sweet = u > tsw
    out += hfig(u, 'honi', GS_HX, f=-1, layer=40, seed=11, old=True, near=(hx, hy), far=(-4, -124), staff='far',
                beard_tip=(44, -150), pod='near' if u >= take else None, brow='up' if sweet else 'soft',
                mouth='smile' if sweet else 'flat')
    return out


S21 = scene('pod', start_v=V('pod') - 0.3, build=b_world(now=True, tree='full', rock_state='after'), dyn=d_pod, seed=5)
S21._cam = camk([(0.0, (1.55, 1040, 500)), (9.0, (1.57, 1040, 500))])
S21.post = lightp('now')


# ================================================================== S22 he kneels in the dust and plants one seed
def d_seed(u, S):
    out = []
    ts = S.L(T('seed'))
    pr = 0.0
    for k in range(2):
        a = ts + 0.8 + 0.9 * k
        pr = max(pr, math.sin(math.pi * min(1, max(0, (u - a) / 0.6))))
    put = ss((u - ts) / 0.6)
    near = (100, -12 + 10 * pr) if u > ts + 0.7 else (100 + 6 * put, -22 + 10 * put)
    out += hfig(u, 'honi', HKX, f=1, layer=34, seed=11, pose='kneel', old=True, near=near, far=(118, -12 + 10 * pr),
                bow=0.5 + 0.06 * pr, beard_tip=(80, -70), seed_in='near' if u < ts + 0.6 else None)
    out += staff_on_ground(HKX - 120)
    out += hfig(u, 'grandson', HKX + 310, f=-1, layer=30, seed=31, near=(40, -126), far=M.H['basket'], basket='far')
    return out


S22 = scene('knelt', start_v=V('knelt') - 0.3, build=b_world(now=True, tree='full', rock_state='after',
                                                             seedpatch=True), dyn=d_seed, seed=5)
_ts22 = S22.L(T('seed'))
S22._cam = lambda u: (1.3, 1300, 535) if u < _ts22 + 0.5 else (2.75, SEED_X + 45, 620)
S22.post = lightp('now')


# ================================================================== S23 the great tree alone; then the pull back
def d_most(u, S):
    out = hfig(u, 'honi', HKX, f=1, layer=34, seed=11, pose='kneel', old=True, near=(100, -12), far=(118, -12),
               bow=0.5, beard_tip=(80, -70))
    out += staff_on_ground(HKX - 120)
    out += hfig(u, 'grandson', HKX + 310, f=-1, layer=30, seed=31, near=(40, -126), far=M.H['basket'], basket='far')
    return out


S23 = scene('most', start_v=V('most') - 0.3, build=b_world(now=True, tree='full', rock_state='after', seedpatch=True),
            dyn=d_most, seed=5)
_tm = S23.L(T('most_e'))
S23._cam = camk([(0.0, (1.6, 770, 345)), (_tm + 0.3, (1.62, 770, 347)), (_tm + 3.6, (0.94, 1000, 430))])
S23.post = lightp('now')


# ================================================================== S24 end card
S24 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=29)
S24.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S24.L(T('subscribe')) + 0.55, dur=1.0)]

SCENES.sort(key=lambda s: s.start)
