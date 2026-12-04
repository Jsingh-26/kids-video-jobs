"""Wisdom Tales: This Too Shall Pass (a Sufi tale from Persia). 16:9, 24 fps, pen line + soft wash. Machinery from
You Are My World and the earlier Wisdom Tales; the king, the dervish and the ring in figs_ag.py."""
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


# ================================================================== S1 hook: the ring between the worst day and the best
HR = (960, 420)


def d_hook(u, S):
    out = []
    k = ss(u / 1.3)
    if k > 0:
        out += K.ring_items(HR[0], HR[1], 5.0, k=k, ticks=0.0 if u < S.L(T('four1')) else (u - S.L(T('four1'))) / 0.8, L=60)
    out += posed(u, [(-100, dict(eyes='open', mouth='flat', arm='side'))], K.king, 960, 960, 0.95, 1, layer=40, seed=21,
                 t_rev=S.L(T('hook')) - 0.1, tilt=-0.18)
    kw = (u - S.L(T('worst'))) / 0.9
    if kw > 0:
        out += smoke_cloud(330, 430, 1.4, k=min(1, kw), L=20)
    kb = (u - S.L(T('best'))) / 0.9
    if kb > 0:
        out += sun_items(1590, 430, 76, k=min(1, kb), L=20)
    return out


def b_paper(sk, S):
    sk.on(0)
    sk.at(-50)
    ground(sk, 960, col=(214, 200, 170), a=0.14)


S1 = scene('hook', start_v=V('hook') - 0.5, build=b_paper, dyn=d_hook, seed=2, speed=2600)
_tt = S1.L(T('best_e')) + 0.5
S1.dim = lambda u, t=_tt: 1 - 0.72 * ss((u - t) / 0.8)
S1._cam = camk([(0.0, (1.0, 960, 540)), (_tt, (1.08, 960, 500))])
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=110, t0=_tt + 0.1, dur=0.7, knock=True),
            dict(txt='This Too Shall Pass', size=118, bold=True, x=960, y=215, t0=_tt + 0.4, dur=1.3, knock=True)]


# ================================================================== the palace hall (shots 2, 3, 5, 14, 15)
FLOOR = 820
ARCH = [(470, 300), (870, 300)]      # (centre x, width)
THRONE_X = 1360
LAMP = (670, 330)


def arch_pts(cx, w, top=170, foot=FLOOR):
    hw = w / 2
    spring = top + w * 0.62
    L = smooth((cx - hw, foot), (cx - hw, spring + 80), (cx - hw, spring), (cx - hw * 0.8, spring - w * 0.3),
               (cx - hw * 0.4, top + w * 0.08), (cx, top))
    R = smooth((cx, top), (cx + hw * 0.4, top + w * 0.08), (cx + hw * 0.8, spring - w * 0.3), (cx + hw, spring),
               (cx + hw, spring + 80), (cx + hw, foot))
    return np.vstack([L, R[1:]])


def build_hall(evening=False, pre=False):
    def b(sk, S):
        i0 = len(sk.items)
        _hall(sk, S, evening)
        if pre:      # a shot back in a room we have already seen: the room is there at once, nothing redraws
            sk.items[i0:] = [it[:-2] + (-50.0, it[-1]) for it in sk.items[i0:]]
    return b


def _throne(sk):
    """the throne: a low wide seat, one big cushion, a short back (drawn first, so the seated king never floats)"""
    tx = THRONE_X
    seat = np.array([(tx - 210, FLOOR - 60), (tx + 210, FLOOR - 60), (tx + 210, FLOOR), (tx - 210, FLOOR)], float)
    back = smooth((tx + 150, FLOOR - 60), (tx + 160, FLOOR - 200), (tx + 200, FLOOR - 240), (tx + 240, FLOOR - 200),
                  (tx + 236, FLOOR - 60))
    sk.on(4)
    sk.occ(np.vstack([back, [(tx + 150, FLOOR - 60)]]))
    sk.add(back, w=2.8, dur=0.5)
    sk.wash(np.vstack([back, [(tx + 150, FLOOR - 60)]]), (176, 120, 80), 0.45)
    sk.occ(seat)
    sk.add(np.vstack([seat, seat[:1]]), w=2.8, dur=0.6)
    sk.wash(seat, (176, 120, 80), 0.5)
    for j in range(5):
        x = tx - 170 + j * 85
        sk.add(ell(x, FLOOR - 30, 10, 10), w=1.4, a=0.7, dur=0.05, adv=0.4)
    cush = smooth((tx - 200, FLOOR - 60), (tx - 190, FLOOR - 96), (tx, FLOOR - 108), (tx + 180, FLOOR - 96),
                  (tx + 196, FLOOR - 60))
    sk.add(cush, w=2.4, dur=0.4)
    sk.wash(np.vstack([cush, [(tx - 200, FLOOR - 60)]]), TILE, 0.55)


def _hall(sk, S, evening):
    if True:
        sk.on(0)
        sk.at(-50)
        wall = np.array([(-300, -200), (2200, -200), (2200, FLOOR), (-300, FLOOR)], float)
        sk.wash(wall, SANDW, 0.18 if not evening else 0.22)
        sk.at(0.0)
        _throne(sk)
        sk.at(0.4)
        for (cx, w) in ARCH:
            P = arch_pts(cx, w)
            sk.on(2)
            sk.occ(P)
            sk.add(P, w=3.0, dur=0.9)
            Q = arch_pts(cx, w + 34, top=150)
            sk.add(Q, w=2.0, a=0.7, dur=0.7)
            sk.on(1)
            if evening:
                sk.wash(P, EVE, 0.62, delay=0.2)
                for j in range(4):
                    sk.add(seg((cx - w * 0.3 + j * w * 0.2, 260 + 40 * (j % 2)), (cx - w * 0.3 + j * w * 0.2 + 6, 266 + 40 * (j % 2))),
                           w=2.0, a=0.7, dur=0.03, adv=0.4)
            else:
                sk.wash(P, (180, 210, 232), 0.35, delay=0.2)
                # far hills seen through the arch
                sk.add(smooth((cx - w / 2, 600), (cx - w / 6, 560), (cx + w / 4, 590), (cx + w / 2, 570)), w=1.4, a=0.5)
        sk.on(3)
        # floor and one row of tiles
        sk.add(smooth((-100, FLOOR), (960, FLOOR - 2), (2020, FLOOR)), w=3.0, dur=0.8)
        for j in range(26):
            x = -40 + j * 80
            P = np.array([(x, FLOOR + 14), (x + 62, FLOOR + 14), (x + 62, FLOOR + 62), (x, FLOOR + 62)], float)
            sk.add(np.vstack([P, P[:1]]), w=1.5, a=0.8, dur=0.05, adv=0.35)
            sk.wash(P, TILE, 0.5 if j % 2 == 0 else 0.3, dur=0.4)
        sk.wash(np.array([(-300, FLOOR), (2200, FLOOR), (2200, 1300), (-300, 1300)], float), SANDW, 0.22)
        # the hanging lamp on its chain
        lx, ly = LAMP
        sk.add(seg((lx, -40), (lx, ly - 54)), w=1.6, dur=0.3)
        lampP = smooth((lx - 34, ly - 40), (lx - 46, ly - 6), (lx - 22, ly + 30), (lx, ly + 40), (lx + 22, ly + 30), (lx + 46, ly - 6),
                       (lx + 34, ly - 40), (lx, ly - 54), (lx - 34, ly - 40))
        sk.occ(lampP)
        sk.add(lampP, w=2.4, dur=0.4)
        for j in range(3):
            sk.add(smooth((lx - 30 + 30 * j, ly - 36), (lx - 34 + 34 * j, ly), (lx - 16 + 16 * j, ly + 34)), w=1.2, a=0.6, dur=0.06)
        sk.wash(lampP, (226, 170, 90) if not evening else SAFF, 0.4 if not evening else 0.9)
        if evening:
            sk.wash(ellpoly(lx, FLOOR + 30, 620, 90), SAFF, 0.1, delay=0.5)


SEAT_Y = FLOOR - 104
KX_SEAT = THRONE_X - 40


def p_hall(col=None, s=0.0):
    return None


# ------------------------------------------------------------------ S2 the king: proud, then broken
def d_king_moods(u, S):
    tp, tb = S.L(T('proud')), S.L(T('broke'))
    keys = [(-100, dict(eyes='open', mouth='flat', arm='knee')), (tp, dict(eyes='open', mouth='smile', arm='knee', _tilt=-0.16, _bow=-0.06)),
            (tb, dict(eyes='closed', mouth='flat', arm='knee', _tilt=0.3, _bow=0.32))]
    out = posed(u, keys, K.king_seated, KX_SEAT, SEAT_Y, 1.0, -1, layer=40, seed=21, xf=0.0,  # the pose snaps: any blend read as a double king (Gemini r2)
                t_rev=S.L(T('everything')) - 0.6, waist=-90, pivot=(8, -90), neck=(10, -205))
    return out


def p_moods(out, u, cam, S=None):
    tp, tb = S2.L(T('proud')), S2.L(T('broke'))
    s_g = 0.32 * ss((u - tp) / 0.9) * (1 - ss((u - tb) / 0.9))
    s_b = 0.26 * ss((u - tb) / 0.9)
    if s_g > 0.002:
        out = tint(out, s_g, SAFF, cam=cam)
    if s_b > 0.002:
        out = tint(out, s_b, (150, 160, 190), cam=cam)
    return out


S2 = scene('hall', start_v=V('longago') - 0.5, build=build_hall(), dyn=d_king_moods, seed=3, speed=3000)
S2.post = lambda out, u, cam: p_moods(out, u, cam, S2)
S2._cam = camk([(0.0, (1.0, 960, 540)), (S2.L(T('steady')), (1.12, 1060, 540)), (S2.L(T('broke_e')) + 0.6, (1.32, 1200, 560))])


# ------------------------------------------------------------------ S3 the dervish comes; the king asks for a ring
DV_X = 470
DV_Y = FLOOR + 40


def d_ask(u, S):
    out = []
    talk = [(S.L(T('make')), S.L(T('sad_e')))]
    out += posed(u, [(-100, dict(eyes='open', mouth='flat', arm='knee')), (S.L(T('make')) - 0.3, dict(eyes='open', mouth='flat', arm='point'))],
                 K.king_seated, KX_SEAT, SEAT_Y, 1.0, -1, layer=40, seed=21, xf=0.35, waist=-90, pivot=(8, -90),
                 neck=(10, -205), extra=lambda u: dict(mouth=mouth_at(u, 'flat', talk)))
    ta, tb = S.L(T('sent')) - 0.2, S.L(T('holy_e')) + 0.4
    if u < tb:
        (x,), _ = path(u, ta, tb, (-180,), (DV_X,))
        out += walkfig(u, lambda **k: K.dervish(arm='stick', **k), x, DV_Y, 0.86, f=1, period=1.5, layer=60, seed=41, bow=0.1)
    else:
        out += posed(u, [(-100, dict(arm='stick', eyes='open', mouth='flat'))], K.dervish, DV_X, DV_Y, 0.86, 1, layer=60, seed=41,
                     bow=0.1)
    return out


S3 = scene('ask', start_v=V('sent') - 0.4, build=build_hall(pre=True), dyn=d_ask, seed=3, speed=99999)
S3._cam = camk([(0.0, (1.0, 960, 540)), (S3.L(T('sad_e')) + 0.4, (1.04, 940, 540))])


# ------------------------------------------------------------------ S4 the ring on the dervish's palm
def palm_items(cx, cy, s=1.0, L=20, a=1.0, skin=None, sleeve=None):
    """an open palm from the left, sand sleeve at the wrist"""
    P = smooth((cx - 420 * s, cy + 40 * s), (cx - 250 * s, cy + 70 * s), (cx - 100 * s, cy + 110 * s), (cx + 80 * s, cy + 120 * s),
               (cx + 230 * s, cy + 80 * s), (cx + 330 * s, cy + 20 * s), (cx + 350 * s, cy - 10 * s), (cx + 300 * s, cy - 14 * s),
               (cx + 200 * s, cy + 18 * s), (cx + 120 * s, cy + 6 * s), (cx + 20 * s, cy - 30 * s), (cx - 120 * s, cy - 50 * s),
               (cx - 200 * s, cy - 120 * s), (cx - 230 * s, cy - 150 * s), (cx - 270 * s, cy - 130 * s), (cx - 250 * s, cy - 70 * s),
               (cx - 300 * s, cy - 40 * s), (cx - 420 * s, cy - 40 * s))
    out = [('f', P, a, L), ('w', P, skin or K.SKIN_D, 0.42 * a, L), ('s', P, 2.8, a, L + 1)]
    # finger lines across the palm and the palm's crease
    for j in range(3):
        out.append(('s', smooth((cx + (330 - 40 * j) * s, cy + (8 + 22 * j) * s), (cx + (230 - 30 * j) * s, cy + (40 + 18 * j) * s),
                                (cx + (120 - 20 * j) * s, cy + (62 + 14 * j) * s)), 2.0, 0.75 * a, L + 1))
    out.append(('s', smooth((cx - 200 * s, cy - 40 * s), (cx - 80 * s, cy + 40 * s), (cx + 40 * s, cy + 70 * s)), 1.3, 0.5 * a, L + 1))
    sl = np.array([(cx - 640 * s, cy - 100 * s), (cx - 400 * s, cy - 70 * s), (cx - 380 * s, cy + 80 * s), (cx - 640 * s, cy + 120 * s)])
    out += [('f', sl, a, L + 2), ('w', sl, sleeve or K.DUN, 0.6 * a, L + 2), ('s', sl[1:3], 3.0, a, L + 3)]
    return out


def d_palm(u, S):
    out = palm_items(980, 640, 1.2, L=20)
    k = ss((u - S.L(T('came')) - 0.3) / 1.0)
    if k > 0:
        tk = S.L(T('only4'))
        out += K.ring_items(1000, 600, 3.2, k=k, ticks=0 if u < tk else (u - tk) / 0.9, L=40)
    return out


S4 = scene('palm', start_v=V('came') - 0.4, build=b_paper, dyn=d_palm, seed=4)
S4._cam = camk([(0.0, (1.0, 960, 540)), (S4.L(T('nojewel')), (1.0, 960, 540)), (S4.L(T('only4_e')) + 1.0, (1.6, 1000, 590))])


# ------------------------------------------------------------------ S5 "Do not read them..." the hand closed over the ring
K2X, K2Y, K2S = 1180, 930, 1.2
D2X, D2Y, D2S = 860, 930, 1.06


def two_shot(u, S, tturn, keys_k, keys_d, ring_until=None, ktalk=(), dtalk=()):
    out = []
    out += posed(u, keys_k, K.king, K2X, K2Y, K2S, -1, layer=40, seed=21, xf=0.35,
                 extra=lambda u: dict(mouth=mouth_at(u, 'flat', ktalk)))
    if ring_until is None or u < ring_until:
        hx, hy = K2X - ARM_HANDS['reach'][0] * K2S, K2Y + ARM_HANDS['reach'][1] * K2S
        out += K.ring_items(hx + 4, hy - 12, 0.5, L=48, ticks=0)
    if u < tturn:
        out += posed(u, keys_d, K.dervish, D2X, D2Y, D2S, 1, layer=60, seed=41, xf=0.35, bow=0.1,
                     extra=lambda u: dict(mouth=mouth_at(u, 'flat', dtalk)))
    else:
        (x,), _ = path(u, tturn, tturn + 3.2, (D2X,), (D2X - 900,))
        out += walkfig(u, lambda **k: K.dervish(arm='stick', **k), x, D2Y, D2S, f=-1, period=1.5, layer=60, seed=41, bow=0.1)
    return out


def d_warn(u, S):
    td, tu = S.L(T('donot')), S.L(T('until_e'))
    talk = [(td, tu)]
    kk = [(-100, dict(arm='reach', eyes='open', mouth='flat', _tilt=-0.22)), (tu + 1.0, dict(arm='chest', eyes='open', mouth='flat', _tilt=-0.22))]
    kd = [(-100, dict(arm='reach', eyes='open', mouth='flat', stick=False))]
    return two_shot(u, S, tu + 0.6, kk, kd, ring_until=td + 0.6, dtalk=talk)


S5 = scene('warn', start_v=V('donot') - 0.4, build=build_hall(pre=True), dyn=d_warn, seed=3, speed=99999)
S5._cam = camk([(0.0, (1.5, 1010, 600)), (S5.L(T('until_e')), (1.55, 1030, 600)), (S5.L(T('until_e')) + 1.2, (1.45, 1060, 600))])


# ================================================================== the city (shots 6, 7, 9, 10, 16): one skyline, three states
CITY_X = 960


def city(sk, cx, wy, s=1.0, state='day', t0=0.0, gaps=False, a=1.0):
    """the walled city: a long low wall with notches, one gate arch in the middle, a great onion dome behind it,
    two thin towers, flat-roofed houses. wy = top of the wall. Returns the gap rectangles (for the broken state)."""
    sk.at(t0)
    W_ = 1500 * s
    x0, x1 = cx - W_ / 2, cx + W_ / 2
    wh = 120 * s
    # dome and towers first (they stand behind the wall)
    sk.on(2)
    dx, dy = cx, wy - 40 * s
    dome = smooth((dx - 150 * s, dy), (dx - 170 * s, dy - 90 * s), (dx - 120 * s, dy - 190 * s), (dx - 30 * s, dy - 250 * s),
                  (dx, dy - 300 * s), (dx + 30 * s, dy - 250 * s), (dx + 120 * s, dy - 190 * s), (dx + 170 * s, dy - 90 * s),
                  (dx + 150 * s, dy))
    drum = np.array([(dx - 150 * s, dy), (dx + 150 * s, dy), (dx + 150 * s, dy + 60 * s), (dx - 150 * s, dy + 60 * s)])
    sk.occ(np.vstack([dome, drum[[1, 2, 3, 0]]]))
    sk.add(dome, w=3.0 * s ** 0.5, a=a, dur=0.8)
    sk.add(np.vstack([drum, drum[:1]]), w=2.4 * s ** 0.5, a=a, dur=0.4)
    sk.add(seg((dx, dy - 300 * s), (dx, dy - 340 * s)), w=2.0, a=a)
    sk.wash(dome, DOMEC, 0.55 * a)
    sk.wash(drum, WALLC, 0.4 * a)
    for j in range(5):
        xx = dx - 110 * s + j * 55 * s
        sk.add(arc(xx, dy + 40 * s, 12 * s, 18 * s, 180, 360, 10), w=1.6, a=0.8 * a, dur=0.05, adv=0.4)
    for tx in (cx - 330 * s, cx + 330 * s):
        T_ = np.array([(tx - 18 * s, wy), (tx - 14 * s, wy - 330 * s), (tx + 14 * s, wy - 330 * s), (tx + 18 * s, wy)])
        sk.occ(T_)
        sk.add(T_, w=2.4 * s ** 0.5, a=a, dur=0.4)
        cap = smooth((tx - 24 * s, wy - 330 * s), (tx - 18 * s, wy - 360 * s), (tx, wy - 400 * s), (tx + 18 * s, wy - 360 * s), (tx + 24 * s, wy - 330 * s))
        sk.add(np.vstack([cap, cap[:1]]), w=2.2 * s ** 0.5, a=a, dur=0.2)
        sk.wash(T_, WALLC, 0.45 * a)
        sk.wash(cap, DOMEC, 0.6 * a)
        sk.add(seg((tx - 22 * s, wy - 250 * s), (tx + 22 * s, wy - 250 * s)), w=1.8, a=a, dur=0.1)
    # houses peeking over the wall
    rng = np.random.default_rng(7)
    sk.on(3)
    for j in range(14):
        hx = x0 + 60 * s + j * (W_ - 120 * s) / 13 + rng.uniform(-20, 20) * s
        if abs(hx - cx) < 210 * s:
            continue
        hw_, hh = rng.uniform(70, 120) * s, rng.uniform(40, 110) * s
        P = np.array([(hx - hw_ / 2, wy + 4), (hx - hw_ / 2, wy - hh), (hx + hw_ / 2, wy - hh), (hx + hw_ / 2, wy + 4)])
        sk.occ(P)
        sk.add(P, w=2.0 * s ** 0.5, a=a, dur=0.12, adv=0.5)
        sk.wash(P, WALLC, 0.35 * a)
        sk.add(seg((hx - 8 * s, wy - hh * 0.6), (hx - 8 * s, wy - hh * 0.4)), w=2.4, a=0.8 * a, dur=0.03, adv=0.3)
    # the wall, with notches along the top, and the gate
    sk.on(5)
    top = [(x0, wy)]
    n = int(W_ / (46 * s))
    for j in range(n):
        xa = x0 + j * W_ / n
        xb = xa + W_ / n
        if abs((xa + xb) / 2 - cx) < 120 * s:
            top += [(xa, wy), (xb, wy)]
            continue
        top += [(xa, wy), (xa, wy - 22 * s), (xa + (xb - xa) * 0.55, wy - 22 * s), (xa + (xb - xa) * 0.55, wy), (xb, wy)]
    top = np.array(top)
    body = np.vstack([top, [(x1, wy + wh), (x0, wy + wh)]])
    sk.occ(body)
    sk.add(top, w=2.8 * s ** 0.5, a=a, dur=1.0)
    sk.add(seg((x0, wy + wh), (x1, wy + wh)), w=2.4 * s ** 0.5, a=a, dur=0.6)
    sk.wash(body, WALLC, 0.5 * a)
    for j in range(int(W_ / (90 * s))):
        xx = x0 + j * 90 * s + 30 * s
        if abs(xx - cx) < 140 * s:
            continue
        sk.add(seg((xx, wy + 40 * s), (xx + 50 * s, wy + 40 * s)), w=1.2, a=0.45 * a, dur=0.03, adv=0.3)
        sk.add(seg((xx + 25 * s, wy + 80 * s), (xx + 75 * s, wy + 80 * s)), w=1.2, a=0.45 * a, dur=0.03, adv=0.3)
    G = arch_pts(cx, 150 * s, top=wy - 10 * s, foot=wy + wh)
    sk.on(6)
    sk.add(G, w=2.8 * s ** 0.5, a=a, dur=0.4)
    sk.wash(G, (120, 96, 80), 0.45 * a)
    return [(cx - 520 * s, cx - 430 * s), (cx + 400 * s, cx + 500 * s)]


def gap_items(cx, wy, s, gaps, k=1.0, L=8):
    """cut the wall: paper-coloured breaks with ragged edges"""
    out = []
    for (xa, xb) in gaps:
        w_ = (xb - xa) * k
        m = (xa + xb) / 2
        P = np.array([(m - w_ / 2, wy - 40 * s), (m - w_ / 2 + 8 * s, wy + 30 * s), (m - w_ / 2 - 6 * s, wy + 70 * s),
                      (m - w_ / 2 + 4 * s, wy + 121 * s), (m + w_ / 2 - 4 * s, wy + 121 * s), (m + w_ / 2 + 6 * s, wy + 60 * s),
                      (m + w_ / 2 - 8 * s, wy + 20 * s), (m + w_ / 2, wy - 40 * s)])
        out.append(('f', P, 1.0, L))
        out.append(('s', P[:4], 2.2, 0.9, L + 1))
        out.append(('s', P[4:], 2.2, 0.9, L + 1))
        for j in range(4):
            bx = m - w_ / 2 + j * w_ / 3
            out.append(('s', np.array([(bx, wy + 121 * s), (bx + 14 * s, wy + 108 * s), (bx + 26 * s, wy + 121 * s)]), 1.8, 0.8, L + 1))
    return out


def smoke_items(u, t0, base, s=1.0, n=7, L=4, a=1.0, gone=None, seed=5):
    """long wavering smoke strokes rising from behind the wall; gone(i) -> 0..1 un-draws stroke i"""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        x = base[0] + rng.uniform(-700, 700) * s
        h = rng.uniform(260, 460) * s
        ph = rng.uniform(0, 6.28)
        k = min(1, max(0, (u - t0 - i * 0.18) / 1.6))
        if gone is not None:
            k *= 1 - gone(i)
        if k <= 0.01:
            continue
        yy = np.linspace(0, -h * k, 30)
        xx = x + 26 * s * np.sin(yy / (60 * s) + ph + u * 1.2) + yy * 0.25
        P = np.stack([xx, base[1] + yy], 1)
        band = np.vstack([P + (-30 * s, 0), (P + (30 * s, 0))[::-1]])
        out.append(('w', band, SMOKEC, 0.35 * a, L))
        out.append(('s', P, 2.0, 0.65 * a, L + 1))
        out.append(('s', P + (16 * s, 6 * s), 1.4, 0.4 * a, L + 1))
    return out


def battle_debris(sk, gy):
    """broken spears and one fallen banner in the foreground (objects only)"""
    for (x, ang, l) in ((260, -0.6, 190), (420, -1.1, 140), (1640, -2.3, 170), (1500, -0.4, 120)):
        p0 = np.array([x, gy])
        d = np.array([math.cos(ang), math.sin(ang)])
        sk.add(np.array([p0, p0 + d * l]), w=3.0, dur=0.2)
        sk.add(np.array([p0 + d * (l + 14), p0 + d * (l + 50)]), w=3.0, dur=0.1)
    pole = smooth((700, gy + 10), (820, gy - 30), (980, gy - 60))
    sk.add(pole, w=3.0, dur=0.3)
    flag = smooth((980, gy - 60), (1040, gy - 20), (1010, gy + 30), (1090, gy + 40), (1060, gy - 4), (980, gy - 60))
    sk.occ(flag)
    sk.add(flag, w=2.4, dur=0.3)
    sk.wash(flag, (150, 70, 80), 0.55)


CITY_WY = 640          # the full-size city (shot 6)


def b_burn(sk, S):
    sk.on(0)
    sk.at(-50)
    ground(sk, CITY_WY + 120, col=(200, 184, 150), a=0.25)
    city(sk, CITY_X, CITY_WY, 1.0, t0=0.0)
    sk.squeeze(0, 0.0, S.L(T('years_e')) + 0.6)
    sk.on(30)
    sk.at(S.L(T('war')))
    battle_debris(sk, 1000)


def d_burn(u, S):
    out = []
    ta = S.L(T('army'))
    if u > ta:
        out += gap_items(CITY_X, CITY_WY, 1.0, [(CITY_X - 520, CITY_X - 430), (CITY_X + 400, CITY_X + 500)], k=ss((u - ta) / 0.5))
    tb = S.L(T('burned'))
    if u > tb - 0.2:
        out += smoke_items(u, tb - 0.2, (CITY_X, CITY_WY + 30), 1.0, n=8)
    return out


def p_burn(out, u, cam, S=None):
    tb = S6.L(T('burned'))
    k = ss((u - tb) / 1.4)
    if k > 0.002:
        out = tint(out, 0.5 * k, NIGHTC, cam=cam)
        out = ember(out, 0.55 * k, cam, CITY_WY + 60)
    return out


def ember(out, s, cam, y_world):
    """an orange glow along the horizon line"""
    yy, xx = grid()
    sy = to_screen((0, y_world), cam)[1]
    g = np.exp(-((yy - sy) / (180 * cam[0])) ** 2) * s
    col = np.array(EMBER, np.float32) / 255.0
    return out * (1 - g[..., None]) + (out * col[None, None, :] * 1.25) * g[..., None]


S6 = scene('burn', start_v=V('years') - 0.4, build=b_burn, dyn=d_burn, seed=6, speed=3200)
S6.post = p_burn
S6._cam = camk([(0.0, (1.12, 820, 540)), (S6.L(T('burned_e')) + 0.6, (1.12, 1110, 540))])


# ------------------------------------------------------------------ the hill above the city (shots 7 and 9), the balcony (16)
FAR_S = 0.62
FAR_WY = 520
HILL_KX, HILL_KY = 760, 880


def hill_line():
    return smooth((-120, 1100), (300, 930), (700, 872), (1000, 880), (1400, 960), (2050, 1100))


def b_hill_night(sk, S, smoke=True):
    sk.on(0)
    sk.at(-50)
    ground(sk, FAR_WY + 120 * FAR_S, col=(170, 160, 150), a=0.2)
    city(sk, CITY_X, FAR_WY, FAR_S, t0=-50)
    sk.on(40)
    sk.at(0.0)
    P = hill_line()
    sk.occ(np.vstack([P, [(2050, 1300), (-120, 1300)]]))
    sk.add(P, w=3.0, dur=0.9)
    sk.wash(np.vstack([P, [(2050, 1300), (-120, 1300)]]), (120, 116, 110), 0.4)
    tufts(sk, 100, 1800, 960, 9, a=0.6)


FAR_GAPS = [(CITY_X - 520 * FAR_S, CITY_X - 430 * FAR_S), (CITY_X + 400 * FAR_S, CITY_X + 500 * FAR_S)]


def p_night(s=0.55, ember_s=0.4, dawn=None):
    def p(out, u, cam, S=None):
        sn = s
        if dawn is not None:
            sn = s * (1 - 0.65 * dawn(u))
        out = tint(out, sn, NIGHTC, cam=cam)
        if ember_s > 0:
            e = ember_s if dawn is None else ember_s * (1 - dawn(u))
            if e > 0.002:
                out = ember(out, e, cam, FAR_WY + 60)
        return out
    return p


def d_alone(u, S):
    out = gap_items(CITY_X, FAR_WY, FAR_S, FAR_GAPS, L=8)
    out += smoke_items(u, -10, (CITY_X, FAR_WY + 20), FAR_S, n=8)
    out += posed(u, [(-100, dict(eyes='half', mouth='flat', arm='knee', crown=False))], K.king_seated, HILL_KX, HILL_KY, 0.62, 1,
                 layer=50, seed=21, bow=0.28, tilt=0.25, waist=-90, pivot=(8, -90), neck=(10, -205), t_rev=0.4)
    return out


S7 = scene('hill', start_v=V('night') - 0.4, build=b_hill_night, dyn=d_alone, seed=7, speed=3000, post=p_night())
S7._cam = camk([(0.0, (1.3, 860, 640)), (S7.L(T('nothing_e')) + 0.8, (1.0, 960, 560))])


# ------------------------------------------------------------------ S8 his hands, the ring, the firelight: card 1
def pinch(x, y, f=1, s=1.0, L=50, a=1.0, col=None):
    """a thumb and a forefinger from one side, holding something at (x, y)"""
    col = col or K.SKIN_K
    th = smooth((x - f * 300 * s, y + 140 * s), (x - f * 140 * s, y + 80 * s), (x - f * 40 * s, y + 30 * s), (x - f * 6 * s, y + 10 * s),
                (x - f * 10 * s, y - 14 * s), (x - f * 60 * s, y - 20 * s), (x - f * 140 * s, y - 10 * s), (x - f * 320 * s, y + 20 * s))
    fi = smooth((x - f * 320 * s, y - 40 * s), (x - f * 160 * s, y - 70 * s), (x - f * 40 * s, y - 60 * s), (x - f * 4 * s, y - 40 * s),
                (x - f * 14 * s, y - 20 * s), (x - f * 90 * s, y - 26 * s), (x - f * 330 * s, y - 6 * s))
    out = []
    for P in (fi, th):
        out += [('f', P, a, L), ('w', P, col, 0.45 * a, L), ('s', P, 2.6, a, L + 1)]
    sl = np.array([(x - f * 560 * s, y - 120 * s), (x - f * 330 * s, y - 60 * s), (x - f * 320 * s, y + 160 * s), (x - f * 560 * s, y + 220 * s)])
    out += [('f', sl, a, L + 2), ('w', sl, K.LAPIS, 0.6 * a, L + 2), ('s', sl[1:3], 3.0, a, L + 3)]
    return out


RC = (960, 600)


def d_read(u, S):
    out = []
    out += palm_items(RC[0] - 20, RC[1] + 40, 1.2, L=20, skin=K.SKIN_K, sleeve=K.LAPIS)
    tt = S.L(T('turned'))
    tl = 0.42 + 0.12 * ss((u - tt) / 1.2)
    out += K.ring_items(RC[0], RC[1], 3.4, L=40, ticks=1.0, tilt=tl)
    tt = S.L(T('turned'))
    g = ss((u - tt) / 1.0)
    if g > 0:
        out.insert(0, ('w', ellpoly(RC[0] - 30, RC[1] - 20, 150 * g, 60 * g, 40), EMBER, 0.5 * g, 29))
    return out


def p_read(out, u, cam, S=None):
    return tint(out, 0.5, NIGHTC, glows=[(RC[0], RC[1] - 20, 260)], cam=cam)


S8 = scene('read', start_v=V('remembered') - 0.4, build=b_paper, dyn=d_read, seed=8, post=p_read)
S8._cam = camk([(0.0, (1.0, 960, 540)), (S8.L(T('pass1')) + 1.6, (1.18, 960, 520))])
S8.texts = [card('This too shall pass.', S8.L(T('pass1')) - 0.05, dur=1.7)]


# ------------------------------------------------------------------ S9 the smoke would pass; he stands and walks down
def d_rise(u, S):
    out = gap_items(CITY_X, FAR_WY, FAR_S, FAR_GAPS, L=8)
    t1, t2 = S.L(T('smoke')), S.L(T('shame'))
    out += smoke_items(u, -10, (CITY_X, FAR_WY + 20), FAR_S, n=8,
                       gone=lambda i: ss((u - t1 - 0.35 * i) / 0.6) if i < 4 else ss((u - t2 - 0.35 * (i - 4)) / 0.6))
    ts, tw = S.L(T('stood')), S.L(T('walked'))
    if u < ts:
        out += posed(u, [(-100, dict(eyes='open', mouth='flat', arm='knee', crown=False))], K.king_seated, HILL_KX, HILL_KY, 0.62, 1,
                     layer=50, seed=21, bow=0.1, tilt=0.0, waist=-90, pivot=(8, -90), neck=(10, -205))
    elif u < tw:
        out += posed(u, [(-100, dict(eyes='open', mouth='flat', arm='side', crown=False, ragged=True))], K.king, HILL_KX + 20,
                     HILL_KY + 8, 0.62, 1, layer=50, seed=21)
    else:
        q = u - tw
        x = HILL_KX + 20 + 120 * q
        y = HILL_KY + 8 + 18 * q
        sc = 0.62 * (1 - 0.06 * q)
        out += walkfig(u, lambda **k: K.king(arm='side', crown=False, ragged=True, **k), x, y, sc, f=1, period=1.3, layer=50, seed=21)
    return out


def _dawn9(u):
    return ss((u - S9.L(T('even'))) / 2.5)


def d_dawnline(u, S):
    return []


S9 = scene('rise', start_v=V('smoke') - 0.4, build=b_hill_night, dyn=d_rise, seed=7, speed=99999)
S9.post = p_night(dawn=_dawn9)
S9._cam = camk([(0.0, (1.0, 960, 560)), (S9.L(T('stood')), (1.0, 960, 560)), (S9.L(T('walked_e')) + 1.2, (1.08, 980, 600))])


# ------------------------------------------------------------------ S10 the walls raised again (daylight, state 2)
def b_rebuild(sk, S):
    sk.on(0)
    sk.at(-50)
    sky_wash(sk, FAR_WY + 60, a=0.25, col=(176, 206, 230))
    ground(sk, FAR_WY + 120 * FAR_S, col=(214, 196, 156), a=0.22)
    city(sk, CITY_X, FAR_WY, FAR_S, t0=-50)
    sk.on(40)
    sk.at(-50)
    P = hill_line()
    sk.occ(np.vstack([P, [(2050, 1300), (-120, 1300)]]))
    sk.add(P, w=3.0)
    sk.wash(np.vstack([P, [(2050, 1300), (-120, 1300)]]), (190, 176, 140), 0.35)


def d_rebuild(u, S):
    out = []
    # the two gaps, filling back in: ghost lines first, then the whole wall again
    k = ss((u - 0.3) / 2.6)
    if k < 0.999:
        out += gap_items(CITY_X, FAR_WY, FAR_S, FAR_GAPS, k=1 - k, L=8)
    for (xa, xb) in FAR_GAPS:
        # scaffold poles and small workers passing blocks
        for j in range(3):
            x = xa - 10 + j * (xb - xa + 20) / 2
            out.append(('s', np.array([(x, FAR_WY - 40), (x, FAR_WY + 75)]), 1.6, 0.8, 12))
        out.append(('s', np.array([(xa - 14, FAR_WY + 10), (xb + 14, FAR_WY + 10)]), 1.6, 0.8, 12))
        for j in range(3):
            wx = xa + 8 + j * (xb - xa) / 3 + 6 * math.sin(u * 3 + j)
            wy = FAR_WY + 74
            out.append(('w', ellpoly(wx, wy - 22, 5, 5, 10), (90, 80, 80), 0.9, 13))
            out.append(('s', np.array([(wx, wy - 16), (wx, wy)]), 2.0, 0.9, 13))
            lift = 8 * math.sin(u * 4 + j * 2)
            out.append(('s', np.array([(wx, wy - 12), (wx + 8, wy - 22 - lift)]), 1.6, 0.9, 13))
    # one saffron banner over the gate
    bx, by = CITY_X, FAR_WY - 20
    out.append(('s', np.array([(bx, by), (bx, by - 70)]), 1.8, 1.0, 14))
    fl = np.array([(bx, by - 70), (bx + 46 + 4 * math.sin(u * 3), by - 62), (bx, by - 48)])
    out += [('w', fl, SAFF, 0.85, 14), ('s', np.vstack([fl, fl[:1]]), 1.6, 1.0, 14)]
    return out


S10 = scene('rebuild', start_v=V('rebuild') - 0.4, build=b_rebuild, dyn=d_rebuild, seed=10, speed=3000)
S10._cam = camk([(0.0, (1.25, 1160, 560)), (S10.L(T('rebuild_e')) + 0.8, (1.25, 780, 560))])


# ================================================================== the parade (shots 11, 12, 13)
ROAD_Y = 830
GATE_PX = 300


def horse_items(x, y, s=1.0, f=1, L=60, a=1.0, nod=0.0):
    """head, neck and back of a pale sand horse in profile, facing f; (x, y) = the middle of its back"""
    def X(px):
        return x + f * px * s

    back = smooth((X(-200), y + 6 * s), (X(-120), y), (X(-20), y + 4 * s), (X(60), y - 6 * s))
    neck = smooth((X(60), y - 6 * s), (X(120), y - 70 * s), (X(150), y - 120 * s + nod * s))
    head = smooth((X(150), y - 120 * s + nod * s), (X(190), y - 112 * s + nod * s), (X(232), y - 70 * s + nod * s),
                  (X(240), y - 54 * s + nod * s), (X(220), y - 48 * s + nod * s), (X(176), y - 70 * s + nod * s),
                  (X(140), y - 50 * s + nod * s), (X(110), y + 10 * s))
    chest = smooth((X(110), y + 10 * s), (X(132), y + 70 * s), (X(120), y + 150 * s), (X(96), y + 180 * s))
    rump = smooth((X(-200), y + 6 * s), (X(-228), y + 50 * s), (X(-226), y + 120 * s), (X(-206), y + 180 * s))
    body = np.vstack([back, neck[1:], head[1:], chest, [(X(-206), y + 180 * s)], rump[::-1]])
    out = [('f', body, a, L), ('w', body, SANDW, 0.6 * a, L)]
    for P in (back, neck, head):
        out.append(('s', P, 2.8 * s ** 0.5, a, L + 1))
    out.append(('s', chest, 2.8 * s ** 0.5, a, L + 1))
    out.append(('s', rump, 2.8 * s ** 0.5, a, L + 1))
    out.append(('s', smooth((X(-214), y + 30 * s), (X(-250), y + 90 * s), (X(-244), y + 170 * s)), 2.0 * s ** 0.5, 0.8 * a, L + 1))
    # ear, eye, mane, bridle
    out.append(('s', np.array([(X(160), y - 118 * s + nod * s), (X(150), y - 150 * s + nod * s), (X(172), y - 124 * s + nod * s)]), 2.2, a, L + 1))
    out.append(('s', ell(X(184), y - 98 * s + nod * s, 4 * s, 4 * s), 2.0, a, L + 1))
    for j in range(5):
        px = 70 + j * 16
        out.append(('s', smooth((X(px), y - 14 * s - j * 22 * s), (X(px - 20), y - 4 * s - j * 22 * s), (X(px - 34), y + 8 * s - j * 20 * s)),
                    1.8, 0.8 * a, L + 1))
    out.append(('s', smooth((X(214), y - 60 * s + nod * s), (X(180), y - 84 * s + nod * s), (X(150), y - 100 * s + nod * s)), 2.4, a, L + 2))
    out.append(('w', np.vstack([smooth((X(214), y - 56 * s + nod * s), (X(180), y - 80 * s + nod * s), (X(150), y - 96 * s + nod * s)),
                                smooth((X(150), y - 104 * s + nod * s), (X(180), y - 88 * s + nod * s), (X(214), y - 64 * s + nod * s))]),
                SAFF, 0.9 * a, L + 2))
    # saddle cloth
    sc = np.array([(X(-90), y - 2 * s), (X(20), y - 2 * s), (X(30), y + 56 * s), (X(-100), y + 56 * s)])
    out += [('f', sc, a, L + 2), ('w', sc, TURQ, 0.6 * a, L + 2), ('s', np.vstack([sc, sc[:1]]), 2.2, a, L + 3)]
    return out


def crowd_row(u, x0, x1, y, r, n, t0, seed=1, L=70, a=1.0, cheer=1.0, stamp=0.05, cols=None):
    """a row of plain head circles with raised-arm strokes, stamped in quickly from t0"""
    rng = np.random.default_rng(seed)
    cols = cols or [(226, 190, 150), (210, 170, 130), (232, 200, 160), (200, 160, 120)]
    out = []
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n + rng.uniform(-r * 0.4, r * 0.4)
        yy = y + rng.uniform(-r * 0.25, r * 0.25)
        ph = rng.uniform(0, 6.3)
        cc = cols[rng.integers(0, len(cols))]
        hat = rng.uniform() < 0.5
        hc = [(240, 236, 222), (230, 190, 110), (90, 150, 150), (170, 80, 90)][rng.integers(0, 4)]
        ti = t0 + i * stamp
        if u < ti:
            continue
        k = min(1, (u - ti) / 0.15)
        bob = 3 * math.sin(u * 7 + ph) * cheer
        out.append(('f', ellpoly(x, yy + bob, r, r, 20), a * k, L))
        out.append(('w', ellpoly(x, yy + bob, r, r, 20), cc, 0.5 * a * k, L))
        out.append(('s', ell(x, yy + bob, r, r), 2.0, a * k, L + 1))
        if hat:
            out.append(('w', np.vstack([arc(x, yy + bob - r * 0.2, r * 1.02, r * 0.9, 180, 360, 12)]), hc, 0.7 * a * k, L + 1))
            out.append(('s', arc(x, yy + bob - r * 0.2, r * 1.02, r * 0.9, 180, 360, 12), 1.6, a * k, L + 1))
        if cheer > 0 and rng.uniform() < 0.7:
            side = 1 if rng.uniform() < 0.5 else -1
            sw = math.sin(u * 6 + ph) * 0.25 * cheer
            p0 = np.array([x + side * r * 0.9, yy + r * 0.6 + bob])
            d = np.array([side * math.sin(0.35 + sw), -math.cos(0.35 + sw)])
            out.append(('s', np.array([p0, p0 + d * r * 2.0]), 2.2, a * k, L + 1))
            out.append(('s', ell(*(p0 + d * r * 2.1), r * 0.22, r * 0.22), 1.6, a * k, L + 1))
    return out


def b_street(sk, S):
    sk.on(0)
    sk.at(-50)
    sky_wash(sk, 600, a=0.3, col=(176, 206, 230))
    soft_wash(sk, -300, 2700, -300, 1400, SAFF, 0.3, n=4, ramp=600)
    # the far side: the city wall continuing, house tops
    sk.add(smooth((-200, 600), (900, 596), (2600, 600)), w=2.4)
    sk.wash(np.array([(-200, 600), (2600, 600), (2600, 700), (-200, 700)], float), WALLC, 0.35)
    for j in range(16):
        x = 520 + j * 140
        sk.add(np.array([(x, 600), (x, 540 - 30 * (j % 3)), (x + 90, 540 - 30 * (j % 3)), (x + 90, 600)]), w=2.0, a=0.8, dur=0.05)
        sk.wash(np.array([(x, 600), (x, 540 - 30 * (j % 3)), (x + 90, 540 - 30 * (j % 3)), (x + 90, 600)]), WALLC, 0.3)
    # the road
    sk.add(smooth((-200, ROAD_Y + 60), (1200, ROAD_Y + 56), (2600, ROAD_Y + 60)), w=2.0, a=0.6)
    sk.wash(np.array([(-200, 700), (2600, 700), (2600, 1300), (-200, 1300)], float), SANDW, 0.3)
    # the gate, large, at frame left
    gx = GATE_PX
    Wl = np.array([(-300, 200), (gx + 200, 200), (gx + 200, ROAD_Y + 40), (-300, ROAD_Y + 40)], float)
    G = arch_pts(gx, 260, top=300, foot=ROAD_Y + 40)
    sk.on(4)
    sk.occ(Wl)
    sk.add(seg((gx + 200, 200), (gx + 200, ROAD_Y + 40)), w=3.0)
    sk.add(seg((-300, 200), (gx + 200, 200)), w=3.0)
    for j in range(6):
        x = -260 + j * 80
        sk.add(np.array([(x, 200), (x, 170), (x + 44, 170), (x + 44, 200)]), w=2.4, dur=0.05)
    sk.wash(Wl, WALLC, 0.55)
    sk.add(G, w=3.2)
    sk.wash(G, (196, 176, 140), 0.55)
    sk.add(arch_pts(gx, 300, top=270, foot=ROAD_Y + 40), w=2.2, a=0.8)
    for j in range(9):
        a_ = math.radians(200 + j * 17)
        sk.add(seg((gx + 150 * math.cos(a_), 420 + 150 * math.sin(a_)), (gx + 170 * math.cos(a_), 420 + 170 * math.sin(a_))), w=1.6,
               a=0.7, dur=0.03, adv=0.3)
    # banners on the wall
    for bx in (gx - 160, gx + 140):
        fl = np.array([(bx, 200), (bx + 50, 200), (bx + 50, 330), (bx + 25, 300), (bx, 330)], float)
        sk.add(np.vstack([fl, fl[:1]]), w=2.0)
        sk.wash(fl, SAFF, 0.8)


HS = 1.45      # horse scale
RS = 1.08      # rider scale


def rider(u, x, y, s=1.0, arm='side', eyes='open', mouth='smile', bow=-0.04, tilt=-0.08, L=80):
    """the king in the saddle: his figure stands behind the horse's body so only the torso shows above its back;
    (x, y) = the middle of the horse's back"""
    out = horse_items(x, y, HS * s, 1, L=L, nod=4 * math.sin(u * 5))
    kx, ky = x - 50 * HS * s, y + 150 * RS * s
    out += dynfig(u, None, K.king(arm=arm, eyes=eyes, mouth=mouth, ring=True), kx, ky, layer=L - 20, seed=21,
                  s=RS * s, f=1, bow=bow, tilt=tilt)
    # his robe's skirt and leg draped over the horse's side, in front of the horse
    sk_ = smooth((kx - 40 * s, y - 6 * s), (kx + 36 * s, y - 8 * s), (kx + 52 * s, y + 70 * s), (kx + 30 * s, y + 120 * s),
                 (kx - 10 * s, y + 124 * s), (kx - 46 * s, y + 60 * s), (kx - 40 * s, y - 6 * s))
    out += [('f', sk_, 1.0, L + 12), ('w', sk_, K.LAPIS, 0.5, L + 12), ('s', sk_, 2.6, 1.0, L + 13)]
    boot = ellpoly(kx + 26 * s, y + 132 * s, 22 * s, 11 * s, 16)
    out += [('f', boot, 1.0, L + 13), ('w', boot, (120, 80, 60), 0.6, L + 13), ('s', boot, 2.2, 1.0, L + 14)]
    return out


def street_crowd(u, S, t0, cheer=1.0, far=True):
    out = []
    if far:
        out += crowd_row(u, 480, 2400, 690, 20, 36, t0, seed=3, L=30, cheer=cheer, stamp=0.025)
    out += crowd_row(u, 300, 2600, 990, 52, 22, t0 + 0.3, seed=5, L=120, cheer=cheer, stamp=0.03)
    return out


def d_parade(u, S):
    tr = S.L(T('rode'))
    out = street_crowd(u, S, S.L(T('morning')) - 0.2)
    x = GATE_PX - 120 + 160 * max(0, u - tr + 0.6)
    out += rider(u, x, 700, 1.0)
    td = S.L(T('drums'))
    if u > td - 0.1:
        for j, dx in enumerate((900, 1080)):
            dxx = dx
            P = ellpoly(dxx, 950, 46, 30, 30)
            out += [('f', P, 1.0, 130), ('w', P, (196, 120, 80), 0.6, 130), ('s', ell(dxx, 950, 46, 30), 2.4, 1.0, 131),
                    ('s', arc(dxx, 962, 46, 26, 0, 180, 20), 2.0, 0.8, 131)]
            hit = abs(math.sin(u * 7 + j * 1.6))
            out.append(('s', np.array([(dxx - 10, 930 - 20 * hit), (dxx - 40, 870 - 50 * hit)]), 2.6, 1.0, 132))
    out += petals_items(u, 0, 2400, 0, 1080, n=60, t0=S.L(T('flowers')), seed=11)
    return out


def p_warm(s=0.22):
    def p(out, u, cam, S=None):
        return tint(out, s, SAFF, cam=cam)
    return p


S11 = scene('parade', start_v=V('morning') - 0.4, build=b_street, dyn=d_parade, seed=11, speed=4000, post=p_warm(0.12))
_x0 = GATE_PX - 120
S11._cam = lambda u, S=None: (1.0, 960 + max(0, 160 * (u - S11.L(T('rode')) + 0.6) - 500) * 0.9, 540)


# ------------------------------------------------------------------ S12 the hand, the glint: card 2
CK = (820, 1300)        # where the close-up king's feet would be (off screen)
CKS = 2.5


def d_glint(u, S):
    out = []
    # the cheering crowd, big and soft, along the bottom
    out += fade(crowd_row(u, -200, 2200, 1090, 70, 14, -10, seed=7, L=120, cheer=1.0 - ss((u - S.L(T('sun'))) / 1.0) * 0.9), 0.55)
    tl = S.L(T('lifted'))
    keys = [(-100, dict(arm='side', eyes='open', mouth='smile', ring=True)), (tl + 0.2, dict(arm='raise', eyes='open', mouth='smile', ring=True)),
            (S.L(T('sun')) + 0.4, dict(arm='raise', eyes='open', mouth='flat', ring=True, _tilt=0.12))]
    out += posed(u, keys, K.king, CK[0], CK[1], CKS, 1, layer=60, seed=21, xf=0.4)
    ts = S.L(T('sun'))
    g = ss((u - ts) / 0.5) * (1 - 0.6 * ss((u - ts - 1.4) / 1.0))
    if g > 0:
        hx, hy = CK[0] + (70 + 4) * CKS, CK[1] + (-290 + 2) * CKS
        r = 34 * g
        out.append(('w', ellpoly(hx, hy, r * 2.2, r * 2.2, 24), (252, 240, 200), 0.6 * g, 90))
        out += [('s', np.array([(hx - r, hy), (hx + r, hy)]), 2.2, g, 91), ('s', np.array([(hx, hy - r), (hx, hy + r)]), 2.2, g, 91)]
    out += petals_items(u, 0, 2000, 0, 1080, n=36, t0=-20, seed=12, speed=40)
    return out


def b_glintbg(sk, S):
    sk.on(0)
    sk.at(-50)
    soft_wash(sk, -300, 2300, -300, 1400, SAFF, 0.5, n=5, ramp=900)


S12 = scene('glint', start_v=V('lifted') - 0.4, build=b_glintbg, dyn=d_glint, seed=12, post=p_warm(0.08))
S12._cam = camk([(0.0, (1.0, 960, 540)), (S12.L(T('pass2')) + 1.6, (1.12, 1000, 500))])
S12.texts = [card('This too shall pass.', S12.L(T('pass2')) - 0.05, dur=1.7)]


# ------------------------------------------------------------------ S13 he lowers his hand and rides on; the day goes on
def d_quiet(u, S):
    out = street_crowd(u, S, -20, cheer=1.0)
    x = 1000 + 70 * u
    out += rider(u, x, 700, 1.0, arm='side', mouth='flat', eyes='open', bow=0.06, tilt=0.1)
    out += petals_items(u, 0, 2400, 0, 1080, n=60, t0=-20, seed=11)
    return out


S13 = scene('quiet', start_v=V('lowered') - 0.4, build=b_street, dyn=d_quiet, seed=11, speed=99999, post=p_warm(0.12))
S13._cam = (1.0, 1240, 540)


# ================================================================== S14 evening: "Your ring is cruel"
KE_X, KE_Y = 1280, FLOOR + 40


def d_cruel(u, S):
    out = []
    talk = [(S.L(T('cruel')), S.L(T('today_e')))]
    out += posed(u, [(-100, dict(arm='reach', eyes='open', mouth='flat'))], K.king, KE_X, KE_Y, 1.0, -1, layer=40, seed=21,
                 extra=lambda u: dict(mouth=mouth_at(u, 'flat', talk)))
    hx, hy = KE_X - ARM_HANDS['reach'][0], KE_Y + ARM_HANDS['reach'][1]
    out += K.ring_items(hx - 6, hy - 10, 0.55, L=48, ticks=0)
    ta, tb = S.L(T('evening')) + 0.1, S.L(T('evening_e')) + 0.6
    if u < tb:
        (x,), _ = path(u, ta, tb, (-180,), (DV_X,))
        out += walkfig(u, lambda **k: K.dervish(arm='stick', **k), x, DV_Y, 0.86, f=1, period=1.5, layer=60, seed=41, bow=0.1)
    else:
        out += posed(u, [(-100, dict(arm='stick', eyes='open', mouth='flat'))], K.dervish, DV_X, DV_Y, 0.86, 1, layer=60, seed=41,
                     bow=0.1)
    return out


def p_eve(out, u, cam, S=None):
    return tint(out, 0.32, EVE, glows=[(LAMP[0], LAMP[1], 300)], cam=cam)


S14 = scene('cruel', start_v=V('evening') - 0.4, build=build_hall(evening=True), dyn=d_cruel, seed=3, speed=3000, post=p_eve)
S14._cam = camk([(0.0, (1.0, 960, 540)), (S14.L(T('cruel')), (1.0, 960, 540)), (S14.L(T('today_e')) + 0.6, (1.14, 900, 560))])


# ================================================================== S15 "It took nothing": card 3
def d_answer(u, S):
    tn, tg = S.L(T('tooknot')), S.L(T('goback'))
    dt = [(tn, S.L(T('goback_e')))]
    kk = [(-100, dict(arm='reach', eyes='open', mouth='flat', _tilt=0.2)), (S.L(T('twice')), dict(arm='chest', eyes='open', mouth='flat', _tilt=0.2))]
    kd = [(-100, dict(arm='reach', eyes='open', mouth='flat', stick=False)), (tg - 0.1, dict(arm='raise', eyes='open', mouth='flat', stick=True))]
    return two_shot(u, S, 1e9, kk, kd, ring_until=S.L(T('twice')), dtalk=dt)


S15 = scene('answer', start_v=V('tooknot') - 0.4, build=build_hall(evening=True, pre=True), dyn=d_answer, seed=3, speed=99999, post=p_eve)
S15._cam = camk([(0.0, (1.5, 1010, 600)), (S15.L(T('goback')), (1.5, 1000, 600)), (S15.L(T('goback_e')) + 1.6, (1.4, 900, 580))])
S15.texts = [card('This day will not come twice.', S15.L(T('twice')) + 0.8, size=72, x=1180, y=230, dur=1.8)]


# ================================================================== S16 the balcony: the lamps go out one by one
def b_balcony(sk, S):
    sk.on(0)
    sk.at(-50)
    ground(sk, FAR_WY + 120 * FAR_S, col=(170, 160, 150), a=0.2)
    city(sk, CITY_X, FAR_WY, FAR_S, t0=-50)
    sk.on(40)
    sk.at(0.0)
    ry = 880
    sk.occ(np.array([(-200, ry), (2200, ry), (2200, 1300), (-200, 1300)], float))
    sk.add(seg((-200, ry), (2200, ry)), w=3.4, dur=0.6)
    sk.add(seg((-200, ry + 22), (2200, ry + 22)), w=2.4, dur=0.5)
    for j in range(5):
        x = 180 + j * 390
        sk.add(np.array([(x, ry + 22), (x, 1100)]), w=3.0, dur=0.1)
        sk.add(np.array([(x + 30, ry + 22), (x + 30, 1100)]), w=2.0, a=0.7, dur=0.1)
    sk.wash(np.array([(-200, ry), (2200, ry), (2200, 1300), (-200, 1300)], float), (150, 120, 100), 0.4)


def lamps(seed=9, n=70):
    rng = np.random.default_rng(seed)
    pts = []
    for i in range(n):
        x = CITY_X + rng.uniform(-470, 470)
        y = FAR_WY + rng.uniform(-70, 66)
        pts.append((x, y, rng.uniform()))
    for i in range(14):
        a_ = 2 * math.pi * i / 14
        pts.append((CITY_X + 210 * math.cos(a_) * 0.5, FAR_WY + 96 + 14 * math.sin(a_), rng.uniform()))
    return pts


LAMPS = lamps()


def d_balcony(u, S):
    out = []
    tl, te = S.L(T('lastlamp')), S.L(T('lastlamp_e')) + 1.8
    for (x, y, r) in LAMPS:
        # each lamp goes out at its own moment between tl and te; the very last (largest r) at te
        toff = tl + (te - tl) * r ** 0.7
        on = 1.0 - ss((u - toff) / 0.3)
        if on > 0.01:
            out.append(('w', ellpoly(x, y, 9, 9, 12), (255, 214, 110), 0.3 * on, 20))
            out.append(('w', ellpoly(x, y, 3.5, 3.5, 8), HIC, 1.0 * on, 21))
            out.append(('w', ellpoly(x, y, 3.5, 3.5, 8), (255, 236, 150), 0.8 * on, 22))
    # a small ring of dancers in front of the gate
    td = S.L(T('dance'))
    k = ss((u - td) / 1.0) * (1 - ss((u - te + 1.0) / 1.2))
    if k > 0.01:
        for i in range(10):
            a_ = 2 * math.pi * i / 10 + u * 0.8
            x = CITY_X + 70 * math.cos(a_)
            y = FAR_WY + 112 + 10 * math.sin(a_)
            out.append(('w', ellpoly(x, y - 14, 4, 4, 8), (60, 50, 50), 0.9 * k, 22))
            out.append(('s', np.array([(x, y - 10), (x, y + 4)]), 1.6, 0.9 * k, 22))
            out.append(('s', np.array([(x - 6, y - 16 - 3 * math.sin(u * 5 + i)), (x + 6, y - 16 + 3 * math.sin(u * 5 + i))]), 1.4, 0.9 * k, 22))
    out += posed(u, [(-100, dict(arm='side', eyes='open', mouth='flat'))], K.king, 760, 900, 0.7, 1, layer=60, seed=21, t_rev=0.3)
    return out


def p_balcony(out, u, cam, S=None):
    te = S16.L(T('lastlamp_e')) + 1.8
    d = ss((u - te) / 2.0)
    out = tint(out, 0.5 * (1 - 0.4 * d), NIGHTC, cam=cam)
    return out


S16 = scene('balcony', start_v=V('balcony') - 0.4, build=b_balcony, dyn=d_balcony, seed=16, speed=3000, post=p_balcony)
S16._cam = camk([(0.0, (1.0, 960, 560)), (S16.L(T('lastlamp_e')) + 2.0, (1.16, 900, 560))])


# ================================================================== S17 the hook image again: sorrow passes; joy passes too
def d_close(u, S):
    out = K.ring_items(HR[0], HR[1], 5.0, ticks=1.0, L=60)
    tsr, tj, tlk = S.L(T('sorrow')), S.L(T('joy')), S.L(T('look'))
    gs = ss((u - tsr) / 1.4)
    if gs < 0.99:
        out += fade(smoke_cloud(330, 430, 1.4), 1 - gs)
    dy = 300 * ss((u - tj) / 2.4)
    out += sun_items(1590, 430 + dy, 76, clip=760, rays=dy < 150)
    out += posed(u, [(-100, dict(eyes='open', mouth='flat', arm='side', _f=-1, _tilt=-0.1)),
                     (tlk, dict(eyes='open', mouth='smile', arm='side', _f=1, _tilt=0.0))],
                 K.king, 960, 960, 0.95, 1, layer=40, seed=21, xf=0.3)
    w = ss((u - tlk - 0.3) / 1.6)
    if w > 0:
        for j in range(6):
            q = j / 5
            x = 1590 + (980 - 1590) * q * w
            out.insert(0, ('w', ellpoly(x, 790 + 60 * q, 220 - 60 * q, 120, 30), SAFF, 0.12 * w, 10))
    return out


def b_close(sk, S):
    sk.on(0)
    sk.at(-50)
    ground(sk, 960, col=(214, 200, 170), a=0.14)
    sk.add(smooth((1300, 760), (1600, 758), (2000, 760)), w=1.6, a=0.5)


S17 = scene('close', start_v=V('sorrow') - 0.4, build=b_close, dyn=d_close, seed=17)
S17._cam = camk([(0.0, (1.1, 960, 520)), (S17.L(T('look_e')) + 2.4, (1.0, 960, 540))])


# ================================================================== S18 end card
S18 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=24)
S18.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S18.L(T('subscribe')) + 0.55, dur=1.0)]
