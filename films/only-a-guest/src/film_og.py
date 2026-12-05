"""Wisdom Tales: Only a Guest (a Sufi story of Ibrahim ibn Adham). 16:9, 24 fps, pen line + soft wash. Machinery from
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


# ##################################################################################################################
# Only a Guest (Wisdom Tales). Everything above this line is the shared machinery of the earlier Wisdom Tales films.
# Shot numbers follow /mnt/project-files/wisdom-tales/only-a-guest/story-plan.md section 5.
# ##################################################################################################################
import figs_og as G
import figs_tp as TP
from figs_og import TEAL, TEAL_PALE, GOLDC, WOOL, NIGHT, SANDC, POM, LEAF, PLUM, LAMPW, NIGHTSHIRT


def V(k):
    return v(T(k))


def arch_pts(cx, w, top=170, foot=820):
    """a pointed arch (from This Too Shall Pass)"""
    hw = w / 2
    spring = top + w * 0.62
    L = smooth((cx - hw, foot), (cx - hw, spring + 80), (cx - hw, spring), (cx - hw * 0.8, spring - w * 0.3),
               (cx - hw * 0.4, top + w * 0.08), (cx, top))
    R = smooth((cx, top), (cx + hw * 0.4, top + w * 0.08), (cx + hw * 0.8, spring - w * 0.3), (cx + hw, spring),
               (cx + hw, spring + 80), (cx + hw, foot))
    return np.vstack([L, R[1:]])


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
    """a figure drawn without colour: grey line only, no fills, no washes (things that were)"""
    return [(it[0], it[1], it[2] * 0.8, a, it[-1]) for it in items if it[0] == 's']


def pre_items(sk, i0):
    sk.items[i0:] = [it[:-2] + (-50.0, it[-1]) for it in sk.items[i0:]]


def fig(u, f, x, y, s, fl=1, layer=40, seed=7, t_rev=None, **kw):
    return dynfig(u, t_rev, f, x, y, layer=layer, seed=seed, s=s, f=fl, **kw)


# ================================================================== location A: the palace at night, cut open
FL = 760          # bedroom floor
RY = 300          # ceiling = flat roof
BED_X = 1180
BED_TOP = 676


def b_night(pre=True, t0=0.0):
    def b(sk, S):
        i0 = len(sk.items)
        sk.on(0)
        sk.at(t0)
        sk.wash(np.array([(-600, -600), (2600, -600), (2600, RY), (-600, RY)]), NIGHT, 0.62)
        sk.wash(np.array([(300, RY), (1640, RY), (1640, FL), (300, FL)]), (92, 100, 130), 0.42)
        sk.on(5)
        # walls, floor, ceiling-roof as one thick double line, the parapet
        sk.add(seg((300, FL), (1640, FL)), w=3.0, dur=0.6)
        sk.add(seg((300, RY), (300, FL)), w=2.6, dur=0.3)
        sk.add(seg((1640, RY), (1640, FL)), w=2.6, dur=0.3)
        sk.add(seg((260, RY), (1680, RY)), w=3.2, dur=0.5)
        sk.add(seg((260, RY + 12), (1680, RY + 12)), w=2.0, dur=0.4)
        for k in range(24):
            x = 270 + k * 59
            P = np.array([(x, RY), (x, RY - 22), (x + 28, RY - 22), (x + 28, RY)])
            sk.add(P, w=1.8, dur=0.04, adv=0.4)
        sk.wash(np.array([(-600, FL), (2600, FL), (2600, 1300), (-600, 1300)]), (70, 72, 96), 0.4)
        sk.add(seg((-600, FL), (2600, FL)), w=1.6, a=0.5, dur=0.4)
        sk.wash(np.array([(-600, RY), (300, RY), (300, FL), (-600, FL)]), NIGHT, 0.5)
        sk.wash(np.array([(1640, RY), (2600, RY), (2600, FL), (1640, FL)]), NIGHT, 0.5)
        # pointed-arch window at the left with night sky in it
        W_ = arch_pts(480, 150, top=420, foot=640)
        sk.occ(W_)
        sk.add(W_, w=2.4, dur=0.4)
        sk.wash(W_, NIGHT, 0.8)
        for (x, y) in ((450, 520), (500, 480), (470, 590)):
            sk.add(ell(x, y, 2, 2), w=1.6, dur=0.02)
        # the bed: a low wide bed with a curved headboard and a bolster
        bx = BED_X
        body = np.array([(bx - 260, BED_TOP), (bx + 200, BED_TOP), (bx + 200, FL - 20), (bx - 260, FL - 20)])
        head = smooth((bx + 190, FL - 20), (bx + 196, BED_TOP - 90), (bx + 240, BED_TOP - 130), (bx + 290, BED_TOP - 80), (bx + 280, FL - 20))
        sk.occ(np.vstack([head, [(bx + 190, FL - 20)]]))
        sk.add(head, w=2.6, dur=0.4)
        sk.wash(np.vstack([head, [(bx + 190, FL - 20)]]), GOLDC, 0.75)
        sk.on(30)
        sk.occ(body)
        sk.add(np.vstack([body, body[:1]]), w=2.6, dur=0.4)
        sk.wash(body, GOLDC, 0.78)
        for x in (bx - 240, bx + 180):
            sk.add(seg((x, FL - 20), (x, FL)), w=3.0, dur=0.05)
        sk.on(5)
        # the hanging lamp and its gold pool
        lx, ly = 900, 380
        sk.add(seg((lx, RY + 12), (lx, ly - 30)), w=1.6, dur=0.2)
        P = ellpoly(lx, ly, 22, 28, 24)
        sk.occ(P)
        sk.add(ell(lx, ly, 22, 28), w=2.0, dur=0.2)
        sk.wash(P, LAMPW, 0.85)
        sk.on(2)
        sk.wash(ellpoly(bx - 20, FL - 60, 420, 160), LAMPW, 0.22)
        # moon and stars
        sk.on(1)
        # a thin crescent: the outer edge from tip to tip round the left, the inner edge back along a circle set
        # to the right that passes through both tips (round 0: two loose arcs read as a C over a bracket)
        moon = np.vstack([arc(420, 130, 46, 46, 60, 300, 30), arc(440, 130, 40.1, 40.1, 85.7, 274.3, 30)[::-1]])
        sk.occ(moon)
        sk.add(moon, w=2.2, dur=0.2)
        sk.wash(moon, (240, 226, 170), 0.8)
        for (x, y) in ((700, 90), (980, 160), (1260, 70), (1500, 140), (1760, 90), (200, 220), (1900, 200)):
            sk.add(ell(x, y, 3, 3), w=1.8, dur=0.02, adv=0.3)
        if pre:
            pre_items(sk, i0)
    return b


def king_bed(u, mode='lying', eyes='closed', mouth='flat', tilt=0.0, arm='lap', layer=20):
    """lying: the king rotated onto his back under the cover, head on the bolster; sitting: sitting up in bed;
    edge: sitting on the bed's edge, feet on the floor"""
    if mode == 'lying':
        f = G.king(night=True, eyes=eyes, mouth=mouth, arm='side')
        it = dynfig(u, None, f, BED_X - 160, BED_TOP - 10, layer=layer, seed=21, s=0.78, f=1, tilt=tilt)
        it = rot_items(it, np.array([BED_X - 160, BED_TOP - 10]), math.pi / 2)
        it = [(i[0], i[1] + np.array([0, -40])) + tuple(i[2:]) for i in it]
        cover = np.array([(BED_X - 240, BED_TOP - 30), (BED_X + 60, BED_TOP - 40), (BED_X + 90, BED_TOP + 6), (BED_X - 250, BED_TOP + 6)])
        it += [('f', cover, 1.0, layer + 12), ('w', cover, NIGHTSHIRT, 0.6, layer + 12),
               ('s', smooth((BED_X - 250, BED_TOP + 4), (BED_X - 240, BED_TOP - 30), (BED_X + 60, BED_TOP - 40), (BED_X + 90, BED_TOP + 4)), 2.2, 1.0, layer + 13)]
        bol = ellpoly(BED_X + 150, BED_TOP - 22, 50, 22, 24)
        it = [('f', bol, 1.0, layer - 2), ('w', bol, (236, 228, 210), 0.6, layer - 2), ('s', ell(BED_X + 150, BED_TOP - 22, 50, 22), 2.0, 1.0, layer - 1)] + it
        return it
    if mode == 'sitting':
        f = G.king_seated(night=True, eyes=eyes, mouth=mouth, arm=arm if arm != 'lap' else 'knee')
        it = dynfig(u, None, f, BED_X + 40, BED_TOP + 18, layer=layer, seed=21, s=0.78, f=-1, tilt=tilt,
                    waist=-90, pivot=(8, -90), neck=(10, -205))
        cover = np.array([(BED_X - 240, BED_TOP - 30), (BED_X - 10, BED_TOP - 40), (BED_X + 20, BED_TOP + 6), (BED_X - 250, BED_TOP + 6)])
        it += [('f', cover, 1.0, layer + 12), ('w', cover, NIGHTSHIRT, 0.6, layer + 12),
               ('s', smooth((BED_X - 250, BED_TOP + 4), (BED_X - 240, BED_TOP - 30), (BED_X - 10, BED_TOP - 40), (BED_X + 20, BED_TOP + 4)), 2.2, 1.0, layer + 13)]
        return it
    # edge: sitting on the bed's edge, feet on the floor (the seated figure at bed height, facing left)
    f = G.king_seated(night=True, eyes=eyes, mouth=mouth, arm=arm)
    return dynfig(u, None, f, BED_X - 180, BED_TOP + 20, layer=layer + 14, seed=21, s=0.82, f=-1, tilt=tilt,
                  waist=-90, pivot=(8, -90), neck=(10, -205))


def dust_ticks(u, t0, dirn=1, n=4, per=0.55, x0=560, x1=1440, L=60):
    out = []
    for i in range(n):
        tt = t0 + i * per
        if u < tt or u > tt + 0.9:
            continue
        x = x0 + (x1 - x0) * (i / max(1, n - 1)) if dirn > 0 else x1 - (x1 - x0) * (i / max(1, n - 1))
        z = (u - tt) / 0.9
        for j in (-1, 0, 1):
            out.append(('s', np.array([(x + 8 * j, RY + 18 + 40 * z), (x + 8 * j, RY + 26 + 40 * z)]), 1.6, 1 - z, L))
    return out


def roof_walker(u, x, arm='lamp', bow=0.0, f=1, walk=False, layer=50):
    st, lift, bob = gait(u, 1.4, 0.45) if walk else (0.0, (0.0, 0.0), 0.0)
    it = dynfig(u, None, G.traveller(arm=arm, dark=True, stride=st, lift=lift), x, RY - 2 + bob, layer=layer, seed=31,
                s=0.78, f=f, bow=bow)
    if arm == 'lamp':
        hx, hy = G.ARM_HANDS['lamp']
        hx = x + f * hx * 0.78
        hy = RY - 2 + hy * 0.78 + (40 * bow)
        it += G.lantern_items(hx, hy + 16, 0.6, L=layer + 8, chain=20)
    return it


# ================================================================== S1 hook: paper sketch of the palace, the king, the traveller, the lantern
def b_hook(sk, S):
    sk.on(5)
    sk.at(0.0)
    gy = 760
    sk.add(seg((380, gy), (1540, gy)), w=2.4, dur=0.5)
    wall = np.array([(560, gy), (1360, gy), (1360, 470), (560, 470)])
    sk.occ(wall)
    sk.add(np.vstack([wall, wall[:1]]), w=2.6, dur=0.6)
    sk.wash(wall, SANDC, 0.55)
    dome = np.vstack([arc(960, 470, 150, 130, 180, 360, 40)])
    sk.occ(np.vstack([dome, [(810, 470)]]))
    sk.add(dome, w=2.6, dur=0.4)
    sk.wash(np.vstack([dome, [(810, 470)]]), SANDC, 0.6)
    sk.add(seg((960, 340), (960, 300)), w=2.2, dur=0.1)
    gate = arch_pts(960, 150, top=600, foot=gy)
    sk.occ(gate)
    sk.add(gate, w=2.4, dur=0.3)
    sk.wash(gate, (110, 96, 80), 0.5)
    # the balcony over the gate, at the right
    sk.add(seg((1120, 560), (1300, 560)), w=2.6, dur=0.2)
    sk.add(seg((1120, 560), (1120, 600)), w=2.0, dur=0.05)
    sk.add(seg((1300, 560), (1300, 600)), w=2.0, dur=0.05)


def d_hook(u, S):
    ti, tp = S.L(T('inn1')), S.L(T('prove'))
    out = fig(u, G.king(arm='side'), 1210, 560, 0.5, -1, layer=20, t_rev=0.9, tilt=(0.18 if u > tp + 0.2 else -0.05))
    out += fig(u, G.traveller(arm='stick'), 520, 760, 0.62, 1, layer=20, t_rev=1.2, tilt=-0.12)
    if u > ti:
        out += G.lantern_items(960, 640, 0.9, L=30, lit=min(1, (u - ti) / 0.6), chain=40)
    return out


S1 = scene('hook', start_v=V('hook') - 0.3, build=b_hook, dyn=d_hook, seed=3, speed=4200)
S1._cam = camk([(0.0, (1.12, 960, 560)), (S1.L(T('prove_e')) + 1.0, (1.28, 960, 600))])
# title over the hook's hold (Gemini, Empty Boat round 1: the title card was missing; same layout as Angulimala)
_tt = S1.L(GAPS[0][0]) - 0.05
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=110, t0=_tt + 0.1, dur=0.7, knock=True),
            dict(txt='Only a Guest', size=124, bold=True, x=960, y=222, t0=_tt + 0.35, dur=1.1, knock=True)]


# ================================================================== S2 the cut-open palace at night; he cannot rest
def d_norest(u, S):
    tg, tst, tr = S.L(T('guards')), S.L(T('still')), S.L(T('rest'))
    out = []
    if u > tr + 0.2:
        out += king_bed(u, 'sitting', eyes='open')
    else:
        out += king_bed(u, 'lying', eyes='open' if u > tst else 'closed')
    if u > tg:
        out += fig(u, G.guard(), 380, FL, 0.62, 1, layer=40, t_rev=tg)
        out += fig(u, G.guard(), 600, FL, 0.62, -1, layer=40, t_rev=tg + 0.2)
        for k in range(8):
            out.append(('s', np.array([(430 + 16 * k, 640), (430 + 16 * k, 620)]), 1.6, min(1, (u - tg) * 2), 6))
    return out


S2 = scene('norest', start_v=V('longago') - 0.4, build=b_night(pre=False), dyn=d_norest, seed=5, speed=5200)
S2._cam = camk([(0.0, (0.9, 960, 440)), (S2.L(T('rest_e')) + 0.8, (1.15, 1060, 540))])


# ================================================================== S3 footsteps on the roof
def d_steps(u, S):
    ts, tb, tw = S.L(T('steps')) - 0.6, S.L(T('back')), S.L(T('who'))
    out = []
    if u > tw - 0.4:
        out += king_bed(u, 'sitting', eyes='open', mouth='open' if u > tw else 'flat', tilt=-0.22, arm='palm' if u > tw + 0.3 else 'knee')
    else:
        out += king_bed(u, 'lying', eyes='open' if u > ts + 0.3 else 'closed')
    out += dust_ticks(u, ts, 1, 4, 0.5)
    out += dust_ticks(u, tb, -1, 4, 0.5)
    return out


S3 = scene('steps', start_v=V('night') - 0.4, build=b_night(), dyn=d_steps, seed=5, speed=99999)
S3._cam = camk([(0.0, (1.15, 1060, 540)), (S3.L(T('back_e')), (1.15, 1060, 540)), (S3.L(T('who_e')) + 0.6, (1.15, 1060, 440))])


# ================================================================== S4 the figure on the roof, looking for a camel
def d_roof(u, S):
    tf, tc, tl = S.L(T('friend')), S.L(T('camel')), S.L(T('looking'))
    x = min(1020, 700 + 160 * u) if u < tf else 1020
    bow = 0.0
    if tc < u < tl:
        bow = 0.55 * ss(min(1, (u - tc) / 0.8))
    elif u >= tl:
        bow = 0.55 * (1 - ss(min(1, (u - tl) / 0.6)))
    out = roof_walker(u, x, 'lamp', bow=bow, f=-1 if u > tl + 0.3 else 1, walk=u < tf)
    out += king_bed(u, 'sitting', eyes='open', tilt=-0.22)
    return out


S4 = scene('roof', start_v=V('friend') - 0.6, build=b_night(), dyn=d_roof, seed=5, speed=99999)
S4._cam = camk([(0.0, (1.15, 1000, 400))])


# ================================================================== S5 "A camel? On a palace roof? You fool."
def d_fool(u, S):
    ta, tr, tf = S.L(T('acamel')), S.L(T('roof2')), S.L(T('fool'))
    arm = 'palm' if tr < u < tf else 'knee'
    tilt = -0.22 if u < tf else snap(u, [(tf, 0.1), (tf + 0.25, -0.1), (tf + 0.5, 0.0)])
    return king_bed(u, 'edge', eyes='open', mouth='open' if ta < u < tf + 0.6 else 'flat', arm=arm, tilt=tilt)


S5 = scene('fool', start_v=V('acamel') - 0.3, build=b_night(), dyn=d_fool, seed=5, speed=99999)
S5._cam = camk([(0.0, (1.7, BED_X - 140, 560)), (S5.L(T('fool_e')) + 0.6, (1.7, BED_X - 140, 520))])


# ================================================================== S6 "than looking for God on a golden bed?"
def d_god(u, S):
    tg = S.L(T('goldbed'))
    out = roof_walker(u, BED_X - 120, 'lamp', bow=0.3, f=1)
    out += king_bed(u, 'edge', eyes='open', tilt=-0.25)
    if tg < u < tg + 1.6:
        k = math.sin(math.pi * (u - tg) / 1.6)
        out.append(('w', ellpoly(BED_X - 20, BED_TOP + 30, 280, 70, 30), GOLDC, 0.35 * k, 31))
    return out


S6 = scene('god', start_v=V('stranger') - 0.3, build=b_night(), dyn=d_god, seed=5, speed=99999)
S6._cam = camk([(0.0, (1.15, BED_X - 120, 420))])
S6.texts = [card('God, on a golden bed?', S6.L(T('goldbed')) + 0.1, size=84, x=BED_X - 380, y=150, dur=1.4)]


# ================================================================== S7 the steps go away; dawn; he has not moved
def d_dawn(u, S):
    ta, tk = S.L(T('away')), S.L(T('awake'))
    out = king_bed(u, 'edge', eyes='down', arm='knee', tilt=0.12)
    out += dust_ticks(u, ta, 1, 3, 0.45)
    if u < ta + 2.2:
        out += roof_walker(u, BED_X - 120 + 420 * max(0, u - ta), 'lamp', f=1, walk=u > ta)
    if u > tk:
        k = min(1, (u - tk) / 2.5)
        W_ = arch_pts(480, 150, top=420, foot=640)
        out += [('w', W_, (246, 206, 176), 0.85 * k, 9)]
        out += [('w', np.array([(-600, -600), (2600, -600), (2600, RY), (-600, RY)]), (246, 206, 176), 0.35 * k, 1)]
    return out


S7 = scene('dawn', start_v=V('away') - 0.3, build=b_night(), dyn=d_dawn, seed=5, speed=99999)
S7._cam = camk([(0.0, (0.9, 960, 440))])


# ================================================================== location B: the great hall
FLOOR = 820
DOOR = (360, 300)
PILLARS = (760, 1100)
THR_X = 1520
DAIS_TOP = FLOOR - 90
SEAT_Y = DAIS_TOP - 64


def b_hall(pre=True, early=False):
    def b(sk, S):
        i0 = len(sk.items)
        sk.on(0)
        sk.at(0.0)
        sk.wash(np.array([(-400, -400), (2400, -400), (2400, FLOOR), (-400, FLOOR)]), SANDC, 0.4)
        sk.on(3)
        sk.add(smooth((-200, FLOOR), (960, FLOOR - 2), (2200, FLOOR)), w=3.0, dur=0.6)
        sk.wash(np.array([(-400, FLOOR), (2400, FLOOR), (2400, 1400), (-400, 1400)]), (200, 180, 140), 0.35)
        # the doorway at the left: bright daylight and a pale road
        cx, w = DOOR
        P = arch_pts(cx, w, top=260, foot=FLOOR)
        sk.on(2)
        sk.occ(P)
        sk.add(P, w=3.0, dur=0.6)
        sk.add(arch_pts(cx, w + 36, top=240, foot=FLOOR), w=2.0, a=0.7, dur=0.5)
        sk.on(1)
        sk.wash(P, (252, 244, 222) if not early else (250, 226, 200), 0.6)
        sk.add(seg((cx - w / 2, 700), (cx + w / 2, 700)), w=1.4, a=0.5, dur=0.2)
        sk.wash(np.array([(cx - w / 2, 700), (cx + w / 2, 700), (cx + w / 2, FLOOR), (cx - w / 2, FLOOR)]), (236, 222, 190), 0.5)
        # two tall pillars with cool shadow behind them
        sk.on(4)
        for x in PILLARS:
            Pp = np.array([(x - 34, FLOOR), (x + 34, FLOOR), (x + 34, 120), (x - 34, 120)])
            sk.occ(Pp)
            sk.add(np.vstack([Pp, Pp[:1]]), w=2.6, dur=0.4)
            sk.wash(Pp, (214, 196, 160), 0.55)
            sk.add(seg((x - 50, 120), (x + 50, 120)), w=3.0, dur=0.1)
            sk.add(seg((x - 46, FLOOR - 16), (x + 46, FLOOR - 16)), w=2.4, dur=0.1)
            sk.on(1)
            sk.wash(np.array([(x + 34, FLOOR), (x + 120, FLOOR), (x + 120, 120), (x + 34, 120)]), (160, 170, 186), 0.18)
            sk.on(4)
        # the three-step dais and the golden throne
        sk.on(6)
        for k in range(3):
            y0 = FLOOR - 30 * (k + 1)
            P = np.array([(THR_X - 260 + 40 * k, y0), (THR_X + 300, y0), (THR_X + 300, y0 + 30), (THR_X - 260 + 40 * k, y0 + 30)])
            sk.occ(P)
            sk.add(np.vstack([P, P[:1]]), w=2.4, dur=0.15)
            sk.wash(P, (204, 186, 150), 0.5)
        back = smooth((THR_X + 60, DAIS_TOP), (THR_X + 70, DAIS_TOP - 260), (THR_X + 130, DAIS_TOP - 310), (THR_X + 190, DAIS_TOP - 260), (THR_X + 200, DAIS_TOP))
        sk.occ(np.vstack([back, [(THR_X + 60, DAIS_TOP)]]))
        sk.add(back, w=2.8, dur=0.4)
        sk.wash(np.vstack([back, [(THR_X + 60, DAIS_TOP)]]), GOLDC, 0.75)
        seat = np.array([(THR_X - 140, SEAT_Y), (THR_X + 70, SEAT_Y), (THR_X + 70, DAIS_TOP), (THR_X - 140, DAIS_TOP)])
        sk.on(26)
        sk.occ(seat)
        sk.add(np.vstack([seat, seat[:1]]), w=2.6, dur=0.3)
        sk.wash(seat, GOLDC, 0.75)
        for x in (THR_X - 150, THR_X + 76):
            sk.add(smooth((x, SEAT_Y), (x, SEAT_Y - 50), (x + 10, SEAT_Y - 60)), w=2.4, dur=0.1)
        if pre:
            pre_items(sk, i0)
    return b


def king_throne(u, eyes='open', mouth='flat', arm='knee', crown=True, tilt=0.0, t_rev=None, layer=20):
    return dynfig(u, t_rev, G.king_seated(arm=arm, eyes=eyes, mouth=mouth, crown=crown), THR_X - 40, SEAT_Y + 6, layer=layer,
                  seed=21, s=0.9, f=-1, tilt=tilt, waist=-90, pivot=(8, -90), neck=(10, -205))


def king_dais(u, arm='side', mouth='flat', eyes='open', tilt=0.0):
    return dynfig(u, None, G.king(arm=arm, mouth=mouth, eyes=eyes), THR_X - 80, DAIS_TOP, layer=30, seed=21, s=0.9, f=-1, tilt=tilt)


def guards(u, t_rev=None, turn=(False, False)):
    out = fig(u, G.guard(), 150, FLOOR, 0.82, -1 if turn[0] else 1, layer=40, t_rev=t_rev)
    out += fig(u, G.guard(), 570, FLOOR, 0.82, 1 if turn[1] else -1, layer=40, t_rev=t_rev)
    return out


def trav(u, x, arm='stick', f=1, walk=False, bundle=False, tilt=0.0, layer=44, t_rev=None, y=FLOOR):
    st, lift, bob = gait(u, 1.4, 0.45) if walk else (0.0, (0.0, 0.0), 0.0)
    return dynfig(u, t_rev, G.traveller(arm=arm, stride=st, lift=lift, bundle=bundle), x, y + bob, layer=layer, seed=31,
                  s=0.86, f=f, tilt=tilt, bow=0.12)


TRAV_X = 780


# ================================================================== S8 the great hall; the traveller walks in past the guards
def d_walkin(u, S):
    tt = S.L(T('traveller'))
    out = king_throne(u, t_rev=0.8)
    out += guards(u, t_rev=1.4, turn=(u > tt + 1.0, u > tt + 1.4))
    if u > tt - 0.2:
        x = min(TRAV_X, 200 + 170 * (u - tt + 0.2))
        out += trav(u, x, walk=x < TRAV_X)
    return out


S8 = scene('walkin', start_v=V('nextday') - 0.4, build=b_hall(pre=False), dyn=d_walkin, seed=7, speed=5200)
S8._cam = camk([(0.0, (1.0, 960, 520))])


# ================================================================== S9-13 the two-shot: the inn
def d_inn(u, S):
    tw, tb, ti = S.L(T('want')), S.L(T('bed')), S.L(T('ininn'))
    tn, tp = S.L(T('notinn')), S.L(T('palace'))
    tbf, tf, tb2, thf, twh = S.L(T('before')), S.L(T('father')), S.L(T('before2')), S.L(T('hisfather')), S.L(T('where'))
    tg = S.L(T('gone'))
    tpe, twt = S.L(T('people')), S.L(T('what'))
    out = []
    standing = tn - 0.2 < u < tg + 0.8
    if standing:
        out += king_dais(u, arm='sweep' if tp < u < tbf else 'side', mouth='open' if tn < u < tp + 1.2 else 'flat',
                         tilt=(0.0 if u < tg else 0.25))
    else:
        out += king_throne(u, arm='palm' if tw < u < tb else 'knee', mouth='open' if tw < u < tw + 1.0 else 'flat',
                           tilt=(0.0 if u < tg else 0.1))
    look = 0.0
    if ti < u < ti + 2.2:
        look = 0.25 * math.sin((u - ti) / 2.2 * math.pi * 2)
    out += trav(u, TRAV_X, arm='palm' if u > twt else 'stick', bundle=False, tilt=look + (0.1 if twh < u < tg else 0.0))
    if u > tb:
        b = ellpoly(TRAV_X + 70, FLOOR - 18, 26, 18, 24)
        out += [('f', b, 1.0, 46), ('w', b, (196, 176, 140), 0.7, 46), ('s', ell(TRAV_X + 70, FLOOR - 18, 26, 18), 2.0, 1.0, 47)]
    # the kings that were: line only, drawn and un-drawn stroke by stroke
    for (t0, x, s, a) in ((tf, THR_X + 120, 0.95, 0.55), (thf, THR_X + 230, 1.0, 0.4)):
        if u > t0:
            sk = Sketch(61, speed=3000)
            sk.on(10)
            sk.at(t0)
            place(sk, G.king(arm='side'), x, DAIS_TOP, s=s, f=-1)
            its = at_time(sk.items, u)
            if u > tg:
                # un-draw, the oldest first
                k = max(0.0, 1 - (u - tg - (0.0 if x > THR_X + 200 else 0.8)) / 1.2)
                its = its[:int(len(its) * k)]
            out += line_only(its, a)
    if tpe < u < tpe + 3.0:
        z = u - tpe
        for j in range(2):
            xx = 230 + 90 * z - 70 * j
            if j == 0 and 1.0 < z < 1.8:
                xx = 230 + 90 * 1.0
            out += [('s', ell(xx, 664, 7, 8), 1.6, 0.7, 3), ('s', smooth((xx - 9, 700), (xx, 672), (xx + 9, 700)), 1.6, 0.7, 3)]
    return out


S9 = scene('inn', start_v=V('want') - 0.3, build=b_hall(), dyn=d_inn, seed=7, speed=99999)
_t9 = lambda k: S9.L(T(k))
S9._cam = camk([(0.0, (1.3, 1160, 560)), (_t9('notinn'), (1.3, 1160, 560)), (_t9('palace_e'), (1.4, 1260, 540)),
                (_t9('before'), (1.15, 1220, 500)), (_t9('gone_e') + 0.5, (1.15, 1220, 500)), (_t9('gone_e') + 2.0, (1.05, 1160, 520)),
                (_t9('people') - 0.3, (1.0, 960, 520))])
S9.texts = [card('And where are they now?', _t9('where') + 0.2, size=80, x=1360, y=150, dur=1.4)]


# ================================================================== S14 he walks out; the king sits very still
def d_out(u, S):
    tt, tv = S.L(T('turned')), S.L(T('verystill'))
    out = king_throne(u)
    out += guards(u)
    x = TRAV_X - 160 * max(0.0, u - tt - 0.2)
    if x > 200:
        out += trav(u, x, f=-1, walk=u > tt + 0.2)
    return out


S14 = scene('out', start_v=V('turned') - 0.3, build=b_hall(), dyn=d_out, seed=7, speed=99999)
S14._cam = camk([(0.0, (1.0, 960, 520)), (S14.L(T('verystill_e')) + 2.0, (1.2, 1300, 560))])


# ================================================================== S15 he leaves the crown on the throne
def d_crown(u, S):
    tc, tw = S.L(T('crown')), S.L(T('walked'))
    out = []
    if u < tc + 1.2:
        out += dynfig(u, None, G.king(arm='crown' if u > tc else 'side', crown=u < tc), THR_X - 160, DAIS_TOP, layer=30,
                      seed=21, s=0.9, f=-1 if u < tc + 0.6 else 1)
        out = [it for it in out]
    else:
        x = THR_X - 160 - 210 * (u - tc - 1.2)
        if x > 300:
            st, lift, bob = gait(u, 1.4, 0.45)
            # he steps down the three treads (top edge THR_X-180, then -220, -260), never walking on air
            # (Gemini, round 3: he walked off the dais level and snapped down to the floor by the pillar)
            yy = DAIS_TOP + sum(30 * float(np.clip((ex + 6 - x) / 14.0, 0, 1))
                                for ex in (THR_X - 180, THR_X - 220, THR_X - 260))
            out += dynfig(u, None, G.king(arm='side', crown=False, stride=st, lift=lift), x, yy + bob, layer=30, seed=21,
                          s=0.9, f=-1)
    if u > tc + 0.8:
        out += G.crown_items(THR_X - 40, SEAT_Y - 4, 0.9, L=40)
    elif u > tc:
        out += G.crown_items(THR_X - 160 - 50, DAIS_TOP - 160, 0.7, L=40)
    return out


S15 = scene('crown', start_v=V('soon') - 0.3, build=b_hall(early=True), dyn=d_crown, seed=7, speed=99999)
S15._cam = camk([(0.0, (1.0, 960, 520)), (S15.L(T('walked_e')) + 0.4, (1.0, 960, 520)), (S15.L(T('walked_e')) + 2.2, (1.9, THR_X - 40, SEAT_Y - 40))])


# ================================================================== S16 paper insert: the crown fades to line; a road
def d_road(u, S):
    tm, tl = S.L(T('most')), S.L(T('life'))
    g = max(0.0, 1 - max(0.0, u - tm) / 1.6)
    out = G.crown_items(960, 560, 1.8, L=40, gold=g)
    if u > tl:
        k = min(1, (u - tl) / 1.6)
        out.append(('s', cut(np.array([(1050, 580), (3400, 600)]), k), 2.4, 1.0, 20))
    return out


S16 = scene('road', start_v=V('most') - 0.4, build=lambda sk, S: None, dyn=d_road, seed=9, speed=99999)
S16._cam = camk([(0.0, (1.0, 960, 540)), (S16.L(T('life')) + 0.4, (1.0, 960, 540)), (S16.L(T('life_e')) + 1.6, (1.0, 1700, 560))])


# ================================================================== location C: the orchard
GY = 800
WALL_TOP = 600
TREES = (700, 1080, 1460)
KEEP_X = 1500


def fruit_pts(cx, cy, n=7, seed=0):
    rng = np.random.default_rng(seed)
    return [(cx + rng.uniform(-110, 110), cy + rng.uniform(-60, 80)) for _ in range(n)]


def b_orchard(pre=True, dusk=False):
    def b(sk, S):
        i0 = len(sk.items)
        sk.on(0)
        sk.at(0.0)
        if dusk:
            sk.wash(np.array([(-400, -400), (2400, -400), (2400, 360), (-400, 360)]), (176, 196, 226), 0.3)
            sk.wash(np.array([(-400, 300), (2400, 300), (2400, GY), (-400, GY)]), (246, 206, 176), 0.35)
        else:
            sk.wash(np.array([(-400, -400), (2400, -400), (2400, GY), (-400, GY)]), (236, 230, 206), 0.25)
        sk.on(3)
        sk.add(smooth((-300, GY), (960, GY + 2), (2300, GY)), w=2.8, dur=0.6)
        sk.wash(np.array([(-400, GY), (2400, GY), (2400, 1400), (-400, 1400)]), SANDC, 0.45)
        sk.add(seg((-300, GY + 80), (2300, GY + 82)), w=1.4, a=0.5, dur=0.3)
        # three round-crowned trees behind the wall, red fruit with tiny crown tips
        for j, x in enumerate(TREES):
            sk.on(4)
            sk.add(smooth((x, WALL_TOP + 20), (x - 6, 520), (x + 4, 420)), w=3.4, dur=0.2)
            cr = ellpoly(x, 380, 160, 120, 48)
            sk.occ(cr)
            sk.add(ell(x, 380, 160, 120), w=2.4, dur=0.4)
            sk.wash(cr, LEAF, 0.6)
            for (fx, fy) in fruit_pts(x, 380, 7, j + 3):
                sk.on(8)
                sk.add(ell(fx, fy, 13, 13), w=1.6, dur=0.04, adv=0.4)
                sk.wash(ellpoly(fx, fy, 13, 13, 18), POM, 0.85, dur=0.3)
                sk.add(np.array([(fx - 4, fy - 12), (fx - 3, fy - 19), (fx, fy - 15), (fx + 3, fy - 19), (fx + 4, fy - 12)]), w=1.2, dur=0.03)
        # the low mud wall with a gap for the gate at the left
        sk.on(12)
        for (a, b2) in ((-300, 200), (330, 2300)):
            P = np.array([(a, GY), (b2, GY), (b2, WALL_TOP), (a, WALL_TOP)])
            sk.occ(P)
            sk.add(np.vstack([P, P[:1]]), w=2.6, dur=0.5)
            sk.wash(P, (214, 186, 140), 0.6)
        # the keeper's place: a reed mat and a water jar
        sk.on(14)
        mat = np.array([(KEEP_X - 120, GY + 10), (KEEP_X + 130, GY + 10), (KEEP_X + 140, GY + 26), (KEEP_X - 130, GY + 26)])
        sk.occ(mat)
        sk.add(np.vstack([mat, mat[:1]]), w=2.0, dur=0.2)
        sk.wash(mat, (206, 186, 120), 0.7)
        J = ellpoly(KEEP_X + 200, GY - 30, 26, 34, 24)
        sk.occ(J)
        sk.add(ell(KEEP_X + 200, GY - 30, 26, 34), w=2.2, dur=0.2)
        sk.wash(J, (176, 120, 86), 0.7)
        if dusk:
            sk.on(1)
            sk.wash(np.array([(-400, -400), (2400, -400), (2400, 1400), (-400, 1400)]), (170, 150, 180), 0.12)
        if pre:
            pre_items(sk, i0)
    return b


def keeper_at(u, x, arm='side', f=1, mouth='flat', eyes='open', tilt=0.0, walk=False, t_rev=None, y=None):
    st, lift, bob = gait(u, 1.5, 0.4) if walk else (0.0, (0.0, 0.0), 0.0)
    return dynfig(u, t_rev, G.keeper(arm=arm, mouth=mouth, eyes=eyes, stride=st, lift=lift), x, (y or GY + 18) + bob,
                  layer=40, seed=41, s=0.86, f=f, tilt=tilt)


def keeper_seated(u, x, t_rev=None, f=-1):
    F = TP.seated(col=WOOL, col2=(150, 126, 94), skin=G.SKIN_I, head='hair', hcol=(160, 158, 154), beard='grey', arm='lap')
    G._brow(F, cy=-238)
    return dynfig(u, t_rev, F, x, GY + 18, layer=40, seed=41, s=0.86, f=f)


def owner_at(u, x, arm='side', f=1, mouth='flat', eyes='open', brow='soft', walk=False, up=0.0):
    st, lift, bob = gait(u, 1.0, 0.6) if walk else (0.0, (0.0, 0.0), 0.0)
    return dynfig(u, None, G.owner(arm=arm, mouth=mouth, eyes=eyes, brow=brow, stride=st, lift=lift), x, GY + 18 + bob - up,
                  layer=42, seed=43, s=0.86, f=f)


OWN_X = 1140


# ================================================================== S17 the orchard, years later; the owner comes by
def d_orchard(u, S):
    to, tb = S.L(T('owner')), S.L(T('bring'))
    out = []
    if u < to + 1.4:
        out += keeper_seated(u, KEEP_X, t_rev=2.6)
    else:
        out += keeper_at(u, KEEP_X - 40, f=-1)
    if u > to:
        x = min(OWN_X, 260 + 340 * (u - to))
        out += owner_at(u, x, arm='palm' if u > tb else 'side', walk=x < OWN_X, mouth='open' if tb < u < tb + 1.4 else 'flat')
    return out


S17 = scene('orchard', start_v=V('years') - 0.4, build=b_orchard(pre=False), dyn=d_orchard, seed=11, speed=5600)
S17._cam = camk([(0.0, (1.1, 1500, 520)), (S17.L(T('owner')), (1.0, 960, 520)), (S17.L(T('bring')), (1.3, 1260, 560))])


# ================================================================== S18-21 the fruit; sour; to guard, not to taste
def d_sour(u, S):
    tb, ts, ta, ts2 = S.L(T('brought')), S.L(T('sour')), S.L(T('another')), S.L(T('sour2'))
    tay, th, tt = S.L(T('allyears')), S.L(T('hired')), S.L(T('taste'))
    tst, tk = S.L(T('stared')), S.L(T('wasking'))
    out = []
    # the keeper: picks, carries, gives back
    karm = 'side'
    if tb < u < tb + 0.8 or ta < u < ta + 0.8:
        karm = 'pick'
    elif tb + 0.8 < u < ts or ta + 0.8 < u < ts2:
        karm = 'offer'
    elif u > tt:
        karm = 'offer'
    elif tay < u:
        karm = 'offer'
    out += keeper_at(u, KEEP_X - 40, arm=karm, f=-1, tilt=(0.18 if th < u < tt else (0.12 if u > tt + 0.4 else 0.0)))
    # the owner: the sour face (big natural eyes, small mouth, shoulders up), then hands on hips
    sour = ts < u < ts + 1.0 or ts2 < u < ts2 + 1.2
    oarm = 'offer' if sour else ('sweep' if tay < u < tay + 1.4 else ('hips' if tay + 1.4 < u < tst else 'side'))
    out += owner_at(u, OWN_X, arm=oarm, eyes='wide' if (sour or u > tst) else 'open', mouth='frown' if sour else 'flat',
                    brow='raised' if sour else 'soft', up=8 if sour else 0)
    # fruit in hands for the first time
    if tb + 0.8 < u < ts or ta + 0.8 < u < ts2:
        out += G.pomegranate(KEEP_X - 40 - 80, GY - 140, 0.9, L=60)
    if ts < u < ta or ts2 < u < tst:
        out += G.pomegranate(OWN_X + 80, GY - 150, 0.9, L=60, half=-1)
        out += G.pomegranate(OWN_X + 100, GY - 150, 0.9, L=60, half=1)
    if u > tay + 1.0 and u < tst + 0.6:
        out += G.pomegranate(KEEP_X - 40 - 80, GY - 140, 0.9, L=60, half=-1)
        out += G.pomegranate(KEEP_X - 40 - 60, GY - 140, 0.9, L=60, half=1)
    if u > tk:
        k = math.sin(math.pi * min(1, (u - tk) / 2.4))
        out += G.crown_items(KEEP_X - 40, GY - 340, 0.55, L=60, gold=0.0, k=k)
    return out


S18 = scene('sour', start_v=V('brought') - 0.3, build=b_orchard(), dyn=d_sour, seed=11, speed=99999)
_t18 = lambda k: S18.L(T(k))
S18._cam = camk([(0.0, (1.3, 1260, 560)), (_t18('allyears'), (1.3, 1260, 560)), (_t18('hired'), (1.4, 1300, 560)),
                 (_t18('stared_e'), (1.4, 1300, 560)), (_t18('wasking') + 1.4, (1.9, KEEP_X - 40, 560))])
S18.texts = [card('To guard. Not to taste.', _t18('taste') + 0.15, size=84, x=1300, y=170, dur=1.4)]


# ================================================================== S22 dusk; a guest's lantern; he sleeps on the mat
def d_sleep(u, S):
    te, tg = S.L(T('easy')), S.L(T('guest'))
    f = G.keeper(arm='side', eyes='closed')
    it = dynfig(u, None, f, KEEP_X - 120, GY + 8, layer=40, seed=41, s=0.86, f=1)
    it = rot_items(it, np.array([KEEP_X - 120, GY + 8]), -math.pi / 2)
    it = [(i[0], i[1] + np.array([175, -12])) + tuple(i[2:]) for i in it]
    out = it
    out += G.lantern_items(TREES[2] - 60, 520, 1.0, L=30, lit=min(1, max(0, (u - te) / 0.8)) if u > te else 0.0, chain=60)
    return out


S22 = scene('sleep', start_v=V('easy') - 0.4, build=b_orchard(dusk=True), dyn=d_sleep, seed=13, speed=99999)
S22._cam = camk([(0.0, (1.2, 1300, 560)), (S22.L(T('easy_e')), (1.0, 960, 520)), (S22.L(T('guest')), (1.0, 960, 520)),
                 (S22.L(T('guest_e')) + 2.0, (1.6, KEEP_X - 80, 620))])


# ================================================================== S23 end card
S23 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=29)
S23.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S23.L(T('subscribe')) + 0.55, dur=1.0)]

SCENES.sort(key=lambda s: s.start)
