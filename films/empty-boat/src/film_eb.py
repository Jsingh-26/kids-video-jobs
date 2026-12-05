"""Wisdom Tales: The Empty Boat (a Taoist story from the Zhuangzi). 16:9, 24 fps, pen line + soft wash. Machinery from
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
# The Empty Boat (Wisdom Tales). Everything above this line is the shared machinery of the earlier Wisdom Tales films.
# Shot numbers follow /mnt/project-files/wisdom-tales/empty-boat/story-plan.md section 5.
# ##################################################################################################################
import figs_eb as E
from figs_eb import INDIGO, MISTC, WOOD, GREYB, AMBER, APRICOT, STRAW
from figs import place

WY = 600                       # the water line in every river shot
BANK_Y = 482                   # the far bank
GUN = 12                       # a figure in a boat is clipped this far above the water line (the near side hides the rest)
SUNX = 1500
DUSKV = (206, 196, 214)


def V(k):
    return v(T(k))


def snap(u, keys):
    """step function: value of the last key whose time has passed"""
    val = keys[0][1]
    for t, x in keys:
        if u >= t:
            val = x
    return val


# ------------------------------------------------------------------ the river (location A) and the landing (B)
TREES = (-500, 260, 620, 1340, 1720, 2380)


def river(light='clear', bank=True, x0=-1200, x1=3200, pre=True, t0=0.0, sun=True, trees=TREES):
    def b(sk, S):
        i0 = len(sk.items)
        sk.on(0)
        sk.at(t0)
        if light == 'evening':
            sk.wash(np.array([(x0, -400), (x1, -400), (x1, WY), (x0, WY)]), APRICOT, 0.22)
            sk.wash(np.array([(x0, 200), (x1, 200), (x1, WY), (x0, WY)]), APRICOT, 0.18)
        elif light == 'morning':
            sk.wash(np.array([(x0, -400), (x1, -400), (x1, WY), (x0, WY)]), MISTC, 0.22)
        else:
            sk.wash(np.array([(x0, -400), (x1, -400), (x1, WY), (x0, WY)]), (214, 226, 232), 0.18)
        sk.on(10)
        sk.add(smooth((x0, WY), ((x0 + x1) / 2, WY + 1), (x1, WY)), w=2.4, a=0.9, dur=0.9)
        rng = np.random.default_rng(5)
        for k in range(26):
            xx = x0 + (x1 - x0) * (k + rng.uniform(0, 0.6)) / 26
            yy = WY + 34 + rng.uniform(0, 150)
            ln = rng.uniform(40, 110)
            sk.add(smooth((xx, yy), (xx + ln / 2, yy - 2), (xx + ln, yy)), w=1.4, a=0.45, dur=0.05, adv=0.2)
        if bank:
            sk.on(3)
            pts = [(x0, BANK_Y + 4)]
            for k in range(1, 18):
                xx = x0 + (x1 - x0) * k / 18
                pts.append((xx, BANK_Y + 6 * math.sin(k * 1.7) - (10 if k % 5 == 2 else 0)))
            sk.add(smooth(*pts), w=1.8, a=0.6, dur=0.6)
            for xx in trees:
                sk.add(seg((xx, BANK_Y), (xx, BANK_Y - 34)), w=1.4, a=0.5, dur=0.04)
                sk.add(ell(xx, BANK_Y - 44, 13, 15), w=1.3, a=0.5, dur=0.05)
        if light == 'evening' and sun:
            sk.on(2)
            sk.add(ell(SUNX, BANK_Y - 70, 54, 54), w=2.2, a=0.8, dur=0.3)
            sk.wash(ellpoly(SUNX, BANK_Y - 70, 52, 52), (246, 160, 92), 0.6)
            for k in range(5):
                xx = SUNX - 160 + 70 * k
                sk.on(71)
                sk.wash(np.array([(xx, WY + 16 + 12 * k), (xx + 120, WY + 16 + 12 * k), (xx + 110, WY + 24 + 12 * k), (xx + 10, WY + 24 + 12 * k)]), (246, 170, 100), 0.35)
        # the water itself, over the bottoms of the hulls
        sk.on(70)
        sk.wash(np.array([(x0, WY), (x1, WY), (x1, 1600), (x0, 1600)]), (246, 190, 140) if light == 'evening' else MISTC, 0.42)
        if pre:
            sk.items[i0:] = [it[:-2] + (-50.0, it[-1]) for it in sk.items[i0:]]
    return b


def landing(light='morning', pre=True):
    def b(sk, S):
        i0 = len(sk.items)
        river('evening' if light != 'morning' else 'clear', bank=True, x0=-600, x1=2600, pre=False, sun=False)(sk, S)
        sk.on(20)
        sk.at(0.0)
        bank = smooth((-600, 470), (300, 474), (520, 500), (600, 560), (680, WY + 4))
        P = np.vstack([bank, [(680, WY + 30), (-600, WY + 30)]])
        sk.occ(P)
        sk.add(bank, w=2.6, dur=0.4)
        sk.wash(P, (184, 168, 128), 0.45)
        # willow
        sk.add(smooth((180, 476), (170, 380), (196, 300), (186, 240)), w=3.4, dur=0.3)
        for k in range(9):
            xx = 120 + 22 * k
            sk.add(smooth((186, 250), (xx, 270 + 8 * (k % 3)), (xx - 6, 420 + 18 * (k % 4))), w=1.3, a=0.6, dur=0.05, adv=0.3)
        # hut
        hx, hy = 420, 476
        H = np.array([(hx - 90, hy), (hx + 90, hy), (hx + 90, hy - 90), (hx - 90, hy - 90)])
        R = np.array([(hx - 116, hy - 86), (hx + 116, hy - 86), (hx + 60, hy - 150), (hx - 60, hy - 150)])
        sk.occ(H)
        sk.occ(R)
        sk.add(np.vstack([H, H[:1]]), w=2.2, dur=0.3)
        sk.add(np.vstack([R, R[:1]]), w=2.2, dur=0.3)
        sk.wash(H, (214, 196, 160), 0.5)
        sk.wash(R, (196, 170, 110), 0.6)
        win = np.array([(hx + 20, hy - 60), (hx + 52, hy - 60), (hx + 52, hy - 30), (hx + 20, hy - 30)])
        sk.add(np.vstack([win, win[:1]]), w=1.8, dur=0.1)
        if light == 'dusk':
            sk.wash(win, APRICOT, 0.95, delay=S.L(T('strikes')) - sk.t if S else 0)
        # jetty and post
        sk.add(seg((560, WY - 14), (860, WY - 14)), w=3.0, dur=0.2)
        sk.add(seg((560, WY - 4), (860, WY - 4)), w=2.0, a=0.7, dur=0.2)
        for xx in (640, 780):
            sk.add(seg((xx, WY - 14), (xx, WY + 40)), w=2.4, dur=0.08)
        post = np.array([(880, WY - 92), (902, WY - 92), (904, WY + 50), (878, WY + 50)])
        sk.occ(post)
        sk.add(np.vstack([post, post[:1]]), w=2.8, dur=0.2)
        sk.wash(post, WOOD, 0.8)
        if light == 'dusk':
            sk.on(0)
            for k in range(5):
                sk.wash(np.array([(-600, -400), (2600, -400), (2600, 120 + 70 * k), (-600, 120 + 70 * k)]), DUSKV, 0.08)
        if pre:
            sk.items[i0:] = [it[:-2] + (-50.0, it[-1]) for it in sk.items[i0:]]
    return b


def mist(cx, cy, w, h, a, layer=80, n=7):
    """a soft patch of mist that hides the ink beneath it: nested ellipses, densest in the middle"""
    out = []
    if a <= 0.01:
        return out
    for k in range(n):
        e = 1.0 - 0.11 * k
        P = ellpoly(cx, cy, w / 2 * e, h / 2 * e, 48)
        out.append(('f', P, min(1.0, 0.42 * a), layer + k))      # one layer each, so they stack
        out.append(('w', P, (190, 204, 212), 0.1 * a, layer + k))
    return out


def mist_bottom_up(cx, cy, w, h, k, layer=80):
    """the mist thinning from the bottom up: k = 0 full, 1 gone"""
    if k >= 0.999:
        return []
    top = cy - h / 2
    hh = h * (1 - k)
    return mist(cx, top + hh / 2, w, hh, 1.0 - 0.3 * k, layer)


# ------------------------------------------------------------------ boats with people in them
BOAT_L = 460


def man_items(u, x, y, s, f=1, pose='stand', arm='oar', mouth='flat', brow='soft', eyes='open', tilt=0.0, bow=0.0,
              layer=52, t_rev=None, hat=True):
    dy = {'stand': 0, 'crouch': 58, 'seat': 96}[pose] * s
    bw = bow + (0.5 if pose == 'crouch' else 0.0)
    fig = E.boatman(arm=arm, mouth=mouth, brow=brow, eyes=eyes, hat=hat)
    return dynfig(u, t_rev, fig, x, y + dy, layer=layer, seed=31, s=s, f=f, bow=bw, tilt=tilt, water=WY - GUN)


def boat_man(u, x, d=1, s=1.0, pose='stand', arm='oar', mouth='flat', brow='soft', eyes='open', tilt=0.0, bow=0.0,
             oar_ang=0.0, rock_a=0.0, jar_state='three', jar_lean=0.0, layer=50, t_rev=None, oil=0.0, k=1.0,
             man_dx=None, hull_col=WOOD):
    """his boat on the water at centre x heading d, the jars amidships, the old man at the stern"""
    out = []
    out += E.hull(x, WY, BOAT_L, d, s, hull_col, layer=layer + 10, k=k)
    if jar_state != 'none':
        out += E.jars(x + d * 40 * s, WY + 2 * s, 0.9 * s, layer=layer, tipped_mid=jar_state in ('tipped', 'two'),
                      lean=jar_lean, caps=(True, jar_state not in ('tipped', 'two'), True))
    mx = x - d * (BOAT_L / 2 - 50 if man_dx is None else man_dx) * s
    my = WY + 6 * s
    out += man_items(u, mx, my, 0.62 * s, d, pose, arm, mouth, brow, eyes, tilt, bow, layer=layer + 2, t_rev=t_rev)
    if arm == 'oar' and pose == 'stand':
        hx, hy = mx + d * (-22) * 0.62 * s, my - 150 * 0.62 * s
        out += E.oar(hx, hy, 0.8 * s, d, oar_ang, layer=layer + 8)
    out = rock(out, np.array([x, WY]), rock_a)
    if oil > 0:
        # on the water just below the hull's near side (the hull sits about 36 px deep at s=1)
        P = ellpoly(x + d * 60 * s, WY + 38 * s + 4 * oil * s, 110 * oil * s, 9 * oil * s, 30)
        out.append(('w', P, AMBER, 0.55, 72))
    return out


def rock(items, c, a):
    return E.rock(items, c, a)


def other_boat(u, x, d=-1, s=0.9, layer=40, rock_a=0.0, rope=True, rope_sway=0.0, boy_pose=None, boy_f=None,
               boy_tilt=0.0, t_rev=None, k=1.0, boy_mouth='flat', boy_brow='soft', boy_eyes='open', boy_dy=0.0):
    """the grey boat (the empty one in the morning, the boy's in the evening: one drawing, on purpose)"""
    out = E.hull(x, WY, BOAT_L * 0.9, d, s, GREYB, layer=layer + 10, k=k)
    h = BOAT_L * 0.9 / 2 * s
    if rope:
        out += E.rope(x + d * (h + 10 * s), WY - 26 * s, s, d, layer=layer + 12, sway=rope_sway)
    if boy_pose:
        ff = d if boy_f is None else boy_f
        fig = E.boy(arm=boy_pose, mouth=boy_mouth, brow=boy_brow, eyes=boy_eyes)
        out += dynfig(u, t_rev, fig, x + d * 10 * s, WY + (88 + boy_dy) * s, layer=layer + 2, seed=41, s=0.6 * s, f=ff,
                      tilt=boy_tilt, water=WY - GUN * s)
        if boy_pose == 'paddle':
            out.append(('s', np.array([(x - 70 * s, WY - 16 * s), (x + 80 * s, WY - 22 * s)]), 3.0, 1.0, layer + 11))
    return rock(out, np.array([x, WY]), rock_a)


def knock_rock(u, tk, amp=0.035):
    """a bump: a small snap of tilt at tk that eases back"""
    if u < tk:
        return 0.0
    z = u - tk
    return amp * math.exp(-z * 2.4) * math.cos(z * 9.0)


def impact(x, y, u, tk, L=75):
    if u < tk or u > tk + 1.6:
        return []
    z = u - tk
    out = []
    for j in (-1, 1):
        out.append(('s', np.array([(x + 14 * j, y - 18), (x + 30 * j, y - 30)]), 2.2, max(0, 1 - z / 0.6), L))
    for r in range(3):
        rr = 30 + 90 * z + 40 * r
        out.append(('s', arc(x, WY + 14, rr, rr * 0.16, 0, 180, 30), 1.4, max(0, 0.6 - z / 2.8), L))
    return out


def sound_ticks(x, y, d, n, a=1.0, L=78):
    out = []
    for j in range(n):
        xx = x + d * (34 + 22 * j)
        out.append(('s', smooth((xx, y - 16 - 6 * j), (xx + d * 8, y), (xx, y + 16 + 6 * j)), 2.0, a, L))
    return out


def jab(u, t0, n=2, per=0.32):
    """two short jabs of the forearm: alternate the hand between 'shout' and 'reach'"""
    if u < t0 or u > t0 + n * per:
        return 'shout'
    return 'reach' if int((u - t0) / (per / 2)) % 2 else 'shout'


# ================================================================== S1 hook (paper insert of the shout, answer hidden)
def b_hook(sk, S):
    sk.on(10)
    sk.at(0.0)
    sk.add(smooth((260, WY), (960, WY + 1), (1660, WY)), w=2.4, a=0.9, dur=1.4)
    sk.on(70)
    sk.wash(np.array([(-600, WY), (2600, WY), (2600, 1600), (-600, 1600)]), MISTC, 0.3)


def d_hook(u, S):
    out = []
    ts = S.L(T('saw'))
    out += boat_man(u, 760, 1, 0.9, pose='stand', arm='shout', mouth='open', brow='angry', t_rev=0.5, k=min(1, u / 1.2))
    out += other_boat(u, 1300, -1, 0.82, rope=False, k=min(1, max(0, u - 1.0) / 1.0))
    kk = max(0.0, (u - ts) / 3.0)
    out += mist_bottom_up(1340, 530, 560, 380, min(0.6, kk) if u > ts else 0.0)
    return out


S1 = scene('hook', start_v=V('hook') - 0.3, build=b_hook, dyn=d_hook, seed=3, speed=4000)
S1._cam = camk([(0.0, (1.12, 1000, 520)), (S1.L(T('saw_e')) + 1.0, (1.2, 1080, 510))])
# title over the hook's hold (Gemini, Empty Boat round 1: the title card was missing; same layout as Angulimala)
_tt = S1.L(GAPS[0][0]) - 0.05
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=110, t0=_tt + 0.1, dur=0.7, knock=True),
            dict(txt='The Empty Boat', size=124, bold=True, x=960, y=222, t0=_tt + 0.35, dur=1.1, knock=True)]


# ================================================================== S2 the river, clear; the boat and its jars
def d_longago(u, S):
    tj = S.L(T('jar'))
    out = boat_man(u, 760, 1, 1.0, pose='seat', arm='knee' if u < tj + 0.4 else 'reach', t_rev=1.8, k=min(1, max(0, u - 1.0)))
    return out


S2 = scene('longago', start_v=V('longago') - 0.4, build=river('clear', pre=False), dyn=d_longago, seed=5, speed=5200)
S2._cam = camk([(0.0, (1.0, 400, 540)), (S2.L(T('longago_e')) + 1.6, (1.0, 860, 540)),
                (S2.L(T('jar')), (1.0, 860, 540)), (S2.L(T('jar_e')) + 0.6, (1.7, 820, 520))])


# ================================================================== S3 the mist; he sculls and listens
def d_mist(u, S):
    tm, tl = S.L(T('morning')), S.L(T('listened'))
    drift = 30 * u
    out = []
    pose_t = 0.0 if u > tl else 8 * math.sin(u * 1.6)
    out += boat_man(u, 820 + drift, 1, 1.0, arm='oar', oar_ang=pose_t, tilt=(-0.12 if u > tl + 0.2 else 0.0))
    k = ss(min(1, u / 2.4))
    out += mist(260, 420, 560, 520, k)
    out += mist(1700, 420, 560, 520, k)
    return out


S3 = scene('mist', start_v=V('morning') - 0.4, build=river('morning', bank=False), dyn=d_mist, seed=7, speed=99999)
S3._cam = camk([(0.0, (1.2, 960, 500))])


# ================================================================== S4 out of the mist: the knock, the jars, the oil
HIS_X = 880


def d_knock(u, S):
    out = []
    tk, tj, tt = S.L(T('struck')) + 0.35, S.L(T('jars')), S.L(T('tipped')) + 0.3
    x2 = max(HIS_X + 430, 1700 - 300 * max(0.0, u))
    r = knock_rock(u, tk)
    crouch = u > tk
    lean = 0.09 * math.exp(-max(0, u - tj) * 3) if u > tj else 0.0
    out += boat_man(u, HIS_X, 1, 1.0, pose='crouch' if crouch else 'stand', arm='gunwale' if crouch else 'oar',
                    mouth='open' if crouch else 'flat', brow='raised' if crouch else 'soft', eyes='wide' if crouch else 'open',
                    rock_a=r, jar_state='tipped' if u > tt else 'three', jar_lean=lean,
                    oil=min(1.0, max(0.0, (u - tt) / 1.4)))
    out += other_boat(u, x2, -1, 0.9, rock_a=-r * 0.8, rope=False)
    out += impact(HIS_X + 230, WY - 30, u, tk)
    out += mist(1500, 520, 760, 460, 1.0)
    out += mist(1900, 380, 700, 600, 1.0)
    out += mist(180, 420, 520, 520, 1.0)
    return out


S4 = scene('knock', start_v=V('outof') - 0.4, build=river('morning', bank=False), dyn=d_knock, seed=9, speed=99999)
S4._cam = camk([(0.0, (1.2, 960, 500)), (S4.L(T('tipped')), (1.0, 960, 520)), (S4.L(T('tipped')) + 0.8, (1.45, 960, 540)),
                (S4.L(T('tipped_e')) + 0.6, (1.45, 960, 540))])


# ================================================================== S5 he jumps up and shouts into the mist
def d_shout(u, S):
    tj, tf = S.L(T('jumped')), S.L(T('fool'))
    up = u > tj + 0.25
    arm = jab(u, tf, 3) if u > tf else ('gunwale' if not up else 'shout')
    out = boat_man(u, HIS_X, 1, 1.0, pose='stand' if up else 'crouch', arm=arm, mouth='open' if u > tf - 0.1 else 'flat',
                   brow='angry' if up else 'raised', jar_state='tipped', oil=1.0)
    out += other_boat(u, HIS_X + 430, -1, 0.9, rope=False)
    out += mist(1500, 520, 760, 460, 1.0)
    out += mist(1900, 380, 700, 600, 1.0)
    return out


S5 = scene('shout', start_v=V('jumped') - 0.3, build=river('morning', bank=False), dyn=d_shout, seed=9, speed=99999)
S5._cam = camk([(0.0, (1.6, 1020, 480))])


# ================================================================== S6 no one answered; he shouts again
def d_noone(u, S):
    ta = S.L(T('again'))
    arm = jab(u, ta + 0.4, 2) if u > ta else 'shout'
    out = boat_man(u, HIS_X, 1, 1.0, arm=arm, mouth='open' if ta < u < ta + 1.4 else 'flat', brow='angry',
                   bow=0.18 if u > ta else 0.0, jar_state='tipped', oil=1.0)
    out += other_boat(u, HIS_X + 430, -1, 0.9, rope=False, rock_a=0.01 * math.sin(u * 2))
    if ta + 0.3 < u < ta + 2.4:
        mx = HIS_X - (BOAT_L / 2 - 50) + 20
        out += sound_ticks(mx + 30, WY - 196, 1, 3, a=max(0, 1 - (u - ta - 0.3) / 2.1))
    out += mist(1500, 520, 760, 460, 1.0)
    out += mist(1900, 380, 700, 600, 1.0)
    out += mist(180, 420, 520, 520, 1.0)
    return out


S6 = scene('noone', start_v=V('noone') - 0.3, build=river('morning', bank=False), dyn=d_noone, seed=9, speed=99999)
S6._cam = camk([(0.0, (1.2, 960, 500))])


# ================================================================== S7-8 the mist thins: the boat is empty
def b_thin(sk, S):
    river('morning', bank=False)(sk, S)
    # the far bank comes up faintly as the mist thins
    sk.on(3)
    sk.at(S.L(T('thinned')) + 0.8)
    pts = [(-1200, BANK_Y + 4)] + [(-1200 + 4400 * k / 18, BANK_Y + 6 * math.sin(k * 1.7)) for k in range(1, 18)]
    sk.add(smooth(*pts), w=1.6, a=0.35, dur=1.4)


def d_thin(u, S):
    out = []
    tt, tr = S.L(T('thinned')), S.L(T('turned'))
    k = ss(min(1, max(0, (u - tt) / 2.6)))
    # the grey boat swings round on the current until it lies alongside, a little behind his
    kk = ss(min(1, max(0, (u - tr) / 2.4)))
    x2 = HIS_X + 430 + (40 - 430 * 0.0) * kk
    s2 = 0.9 - 0.08 * kk
    y_off = -28 * kk
    arm = 'shout' if u < tt + 1.0 else 'reach'
    out += boat_man(u, HIS_X, 1, 1.0, arm=arm, mouth='flat', brow='raised' if u > tr else 'angry', jar_state='tipped',
                    oil=1.0, layer=54)
    ob = other_boat(u, x2 + 60 * kk, -1, s2, layer=36, rope=True, rope_sway=6 * math.sin(u * 1.3))
    out += [(it[0], it[1] + np.array([0, y_off])) + tuple(it[2:]) for it in ob]
    out += mist_bottom_up(1500, 520, 760, 460, k)
    out += mist_bottom_up(1900, 380, 700, 600, k)
    out += mist(180, 420, 520, 520, 1.0 - 0.55 * k)
    return out


S7 = scene('thin', start_v=V('thinned') - 0.3, build=b_thin, dyn=d_thin, seed=11, speed=99999)
_t7 = lambda k: S7.L(T(k))
S7._cam = camk([(0.0, (1.0, 960, 520)), (_t7('turned_e') + 0.4, (1.0, 1060, 520)), (_t7('nooars'), (1.5, 1180, 500)),
                (_t7('norower'), (1.6, 1380, 500)), (_t7('rope'), (1.7, 1560, 520)), (_t7('rope_e') + 0.8, (1.7, 1560, 520)),
                (_t7('empty') - 0.9, (1.0, 1100, 520))])
S7.texts = [card('The boat was empty.', _t7('empty') + 0.1, size=92, x=1260, y=250, dur=1.4)]


# ================================================================== S9 his anger has nowhere to go; he laughs
def d_laugh(u, S):
    ta, tl = S.L(T('anger')), S.L(T('laughed'))
    t_laugh = S.L(T('laughed_e'))
    seated = u > t_laugh + 0.2
    bob = 6 * abs(math.sin((u - t_laugh + 0.9) * 9)) if t_laugh - 0.9 < u < t_laugh + 0.4 else 0
    arm = 'reach' if u < ta + 0.3 else ('side' if not seated else 'knee')
    tilt = snap(u, [(0, 0.0), (ta + 1.0, 0.12), (ta + 1.4, -0.12), (ta + 1.8, 0.0)])
    if u > tl + 0.6:
        tilt = -0.06
    out = boat_man(u, HIS_X, 1, 1.0, pose='seat' if seated else 'stand', arm=arm,
                   mouth='open' if u < ta else ('smile' if u > tl + 0.4 else 'flat'),
                   brow='raised' if u < ta else 'soft', eyes='happy' if u > tl + 0.4 else 'open', tilt=tilt,
                   jar_state='tipped', oil=1.0, layer=54)
    out = [(it[0], it[1] + np.array([0, -bob])) + tuple(it[2:]) if it[-1] in range(54, 60) else it for it in out]
    ob = other_boat(u, HIS_X + 530, -1, 0.82, layer=36, rope=True)
    out += [(it[0], it[1] + np.array([0, -28])) + tuple(it[2:]) for it in ob]
    return out


S9 = scene('laugh', start_v=V('mouth') - 0.3, build=river('clear'), dyn=d_laugh, seed=13, speed=99999)
_t9 = lambda k: S9.L(T(k))
S9._cam = camk([(0.0, (1.9, 720, 450)), (_t9('laughed_e') - 0.02, (1.9, 720, 450)), (_t9('laughed_e'), (0.62, 960, 540))])


# ================================================================== S10 he tows the empty boat to the landing
def d_tow(u, S):
    te = S.L(T('tied_e'))
    x = max(1120, 2300 - 260 * u)
    out = boat_man(u, x, -1, 0.8, arm='oar', oar_ang=8 * math.sin(u * 1.7), jar_state='tipped', layer=54)
    xb = x + 470
    out += other_boat(u, xb, -1, 0.72, layer=40, rope=False)
    out.append(('s', np.array([(x + 0.8 * BOAT_L / 2, WY - 30), (xb - 0.72 * BOAT_L * 0.45, WY - 34)]), 2.0, 1.0, 62))
    if u > te - 0.3:
        out.append(('s', ell(891, WY - 70, 20, 7), 2.2, 1.0, 64))
    return out


S10 = scene('tow', start_v=V('tied') - 0.4, build=landing('morning', pre=False), dyn=d_tow, seed=15, speed=6000)
S10._cam = camk([(0.0, (1.0, 1400, 500)), (S10.L(T('tied_e')), (1.0, 960, 500))])


# ================================================================== S11 paper insert: the post, morning turning to evening
def b_post(sk, S):
    sk.on(10)
    sk.at(-50)
    post = np.array([(940, 380), (980, 380), (984, 760), (936, 760)])
    sk.occ(post)
    sk.add(np.vstack([post, post[:1]]), w=3.0, dur=0.01)
    sk.wash(post, WOOD, 0.8, dur=0.01)
    sk.add(ell(960, 440, 36, 12), w=2.4, dur=0.01)
    sk.add(smooth((990, 444), (1010, 500), (1004, 560)), w=2.0, dur=0.01)
    for j in (-1, 0, 1):
        sk.add(seg((1004, 560), (1004 + 6 * j, 572)), w=1.4, dur=0.01)
    sk.on(0)
    sk.wash(np.array([(0, 0), (1920, 0), (1920, 1080), (0, 1080)]), (214, 226, 232), 0.25, dur=0.01)
    th = S.L(T('hisday'))
    for k in range(6):
        y0 = 1080 - 180 * (k + 1)
        sk.at(th + 0.3 * k)
        sk.wash(np.array([(0, y0), (1920, y0), (1920, 1080), (0, 1080)]), APRICOT, 0.07, dur=0.6)
    sk.on(5)
    sk.at(th + 0.6)
    sk.wash(np.array([(984, 740), (1500, 750), (1500, 770), (984, 762)]), (120, 110, 120), 0.3, dur=1.6)


S11 = scene('post', start_v=V('most') - 0.4, build=b_post, seed=17, speed=99999)
S11._cam = camk([(0.0, (1.0, 960, 540)), (S11.L(T('hisday_e')) + 1.5, (1.15, 960, 520))])


# ================================================================== S12-13 evening: the same knock; this time, a boy
HIS_XE = 760


def d_eknock(u, S):
    out = []
    tk, tb, tsun = S.L(T('knock')) + 0.5, S.L(T('boy')), S.L(T('sunset'))
    x2 = max(HIS_XE + 470, 1900 - 340 * max(0.0, u))
    r = knock_rock(u, tk)
    crouch = u > tk
    tr = S.L(T('rang'))
    lean = 0.09 * math.exp(-max(0, u - tr) * 3) if u > tr else 0.0
    out += boat_man(u, HIS_XE, -1, 1.0, pose='crouch' if crouch else 'stand', arm='gunwale' if crouch else 'oar',
                    mouth='open' if crouch else 'flat', brow='raised' if crouch else 'soft', eyes='wide' if crouch else 'open',
                    rock_a=-r, jar_state='two', jar_lean=lean, oar_ang=0 if crouch else 8 * math.sin(u * 1.6))
    turned = u > S.L(T('sunset_e')) + 0.3
    out += other_boat(u, x2, -1, 0.9, rock_a=r * 0.8, rope=False, boy_pose='paddle', boy_f=-1 if turned else 1,
                      t_rev=tb - 0.1, boy_brow='raised' if turned else 'soft', boy_dy=-8 if turned else 0)
    out += impact(HIS_XE + 230, WY - 30, u, tk)
    if u > tsun:
        out.append(('w', ellpoly(SUNX, BANK_Y - 70, 70, 70), (250, 170, 100), 0.25 * min(1, (u - tsun) / 0.8), 3))
    return out


S12 = scene('eknock', start_v=V('evening') - 0.4, build=river('evening'), dyn=d_eknock, seed=19, speed=99999)
_t12 = lambda k: S12.L(T(k))
S12._cam = camk([(0.0, (1.25, 900, 500)), (_t12('boy') - 0.2, (1.25, 900, 500)), (_t12('boy') + 1.6, (1.25, 1180, 500))])


# ================================================================== S14 the very same shout, stopped after one tick
def d_rose(u, S):
    tr, ts = S.L(T('rose')), S.L(T('same'))
    up = u > tr + 0.3
    out = boat_man(u, HIS_XE, 1, 1.0, pose='stand' if up else 'crouch', arm='shout' if up else 'gunwale',
                   mouth='open' if up else 'flat', brow='angry' if up else 'raised', jar_state='two')
    out += other_boat(u, HIS_XE + 470, -1, 0.9, rope=False, boy_pose='paddle', boy_f=-1, boy_brow='raised', boy_dy=-8)
    if ts < u < ts + 1.2:
        mx = HIS_XE - (BOAT_L / 2 - 50) + 20
        out += sound_ticks(mx + 30, WY - 196, 1, 1, a=max(0, 1 - (u - ts) / 1.2))
    return out


S14 = scene('rose', start_v=V('rose') - 0.3, build=river('evening', sun=False, trees=(-500, 260, 1340, 1720, 2380)), dyn=d_rose, seed=19, speed=99999)
S14._cam = camk([(0.0, (1.6, 900, 480))])


# ================================================================== S15 the same river, the same knock, someone to blame
def d_stopped(u, S):
    out = boat_man(u, HIS_XE, 1, 1.0, arm='shout', mouth='open', brow='angry', jar_state='two',
                   tilt=(-0.08 if u > S.L(T('stopped_e')) else 0.0))
    out += other_boat(u, HIS_XE + 470, -1, 0.9, rope=False, boy_pose='paddle', boy_f=-1, boy_brow='raised', boy_dy=-8)
    ts = S.L(T('sameknock'))
    out += impact(HIS_XE + 230, WY - 30, u, ts - 0.6)
    return out


S15 = scene('stopped', start_v=V('stopped') - 0.3, build=river('evening', trees=(-500, 260, 1340, 1720, 2380)), dyn=d_stopped, seed=19, speed=99999)
_t15 = lambda k: S15.L(T(k))
S15._cam = camk([(0.0, (1.6, 900, 480)), (_t15('river') - 0.02, (1.6, 900, 480)), (_t15('river'), (1.0, -300, 500)),
                 (_t15('sameknock') - 0.02, (1.0, -300, 500)), (_t15('sameknock'), (2.0, HIS_XE + 230, 560)),
                 (_t15('blame') - 0.02, (2.0, HIS_XE + 230, 560)), (_t15('blame'), (1.6, HIS_XE + 470, 500)),
                 (_t15('blame_e') + 1.0, (2.0, HIS_XE + 470, 500))])


# ================================================================== S16-17 they face each other; he sits; the current
def d_talk(u, S):
    tm, tl, ta = S.L(T('morning2')), S.L(T('laughed2')), S.L(T('aim'))
    tst, tc, tp = S.L(T('steadied')), S.L(T('current')), S.L(T('pulls'))
    seated = u > tm + 0.8
    steady = u > tst + 0.3
    arm = 'shout' if u < tm else ('steady' if steady else 'knee')
    rr = 0.02 * math.sin(u * 2.6) * (1 - ss(min(1, max(0, (u - tst - 0.3) / 1.4))))
    out = boat_man(u, HIS_XE + 120, 1, 1.0, pose='seat' if seated else 'stand', arm=arm,
                   mouth='smile' if tl < u < tl + 2.5 or u > tc else ('open' if u < tm else 'flat'),
                   brow='angry' if u < tm else 'soft', jar_state='two', man_dx=-40 if steady else None,
                   tilt=(-0.1 if tp < u < tp + 0.6 else 0.0))
    out += other_boat(u, HIS_XE + 560, -1, 0.9, rope=False, boy_pose='paddle', boy_f=-1,
                      boy_brow='raised' if u < ta else 'soft', boy_dy=-8 if u < ta else 0,
                      boy_tilt=(0.0 if u > ta + 0.3 else 0.12), rock_a=rr)
    if u > tp:
        k = min(1, (u - tp) / 0.8)
        for j in range(3):
            y = WY + 50 + 26 * j
            x0 = HIS_XE + 700 - 60 * j
            out.append(('s', cut(smooth((x0, y), (x0 - 160, y + 4), (x0 - 300, y + 12)), k), 1.8, 0.7, 72))
    return out


S16 = scene('talk', start_v=V('still') - 0.3, build=river('evening'), dyn=d_talk, seed=21, speed=99999)
_t16 = lambda k: S16.L(T(k))
S16._cam = camk([(0.0, (1.5, 1080, 470)), (_t16('aim_e') + 2.0, (1.6, 1080, 470)), (_t16('steadied'), (1.3, 1080, 500))])
S16.texts = [card('You did not aim at me.', _t16('aim') + 0.1, size=92, x=1080, y=250, dur=1.4)]


# ================================================================== S18 they row home side by side
def d_home(u, S):
    x = 1300 - 70 * u
    out = boat_man(u, x, -1, 0.45, arm='oar', oar_ang=8 * math.sin(u * 1.4), jar_state='two', layer=54)
    out += other_boat(u, x + 300, -1, 0.42, rope=False, boy_pose='paddle', boy_f=-1, layer=40)
    for j, xx in enumerate((x + 120, x + 400)):
        out.append(('s', smooth((xx, WY + 8 + 4 * j), (xx + 120, WY + 14 + 4 * j), (xx + 260, WY + 22 + 4 * j)), 1.4, 0.6, 72))
    return out


S18 = scene('home', start_v=V('home') - 0.3, build=river('evening'), dyn=d_home, seed=23, speed=99999)
S18._cam = camk([(0.0, (1.0, 1100, 500)), (S18.L(T('home_e')) + 1.5, (1.0, 900, 500))])


# ================================================================== S19 the empty boat at the post, last light
def d_dusk(u, S):
    return other_boat(u, 1180, -1, 0.72, layer=40, rope=False, rock_a=0.012 * math.sin(u * 1.4)) + \
        [('s', np.array([(891, WY - 70), (1180 - 0.72 * BOAT_L * 0.45, WY - 34)]), 2.0, 1.0, 62),
         ('s', ell(891, WY - 70, 20, 7), 2.2, 1.0, 64)]


S19 = scene('dusk', start_v=V('strikes') - 0.4, build=landing('dusk'), dyn=d_dusk, seed=25, speed=99999)
S19._cam = camk([(0.0, (1.0, 960, 500)), (S19.L(T('strikes_e')) + 1.5, (1.12, 1060, 520))])


# ================================================================== S20 the empty boat drifts through the mist
def d_drift(u, S):
    th = S.L(T('harm'))
    x = min(960, 300 + 75 * u)
    out = other_boat(u, x, 1, 0.9, layer=40, rope=False, rock_a=0.01 * math.sin(u * 1.2))
    out += mist(260, 420, 560, 520, 0.9)
    out += mist(1700, 420, 560, 520, 0.9)
    return out


S20 = scene('drift', start_v=V('teacher') - 0.4, build=river('morning', bank=False), dyn=d_drift, seed=27, speed=99999)
S20._cam = camk([(0.0, (1.2, 960, 500))])
S20.texts = [card('Who could harm you?', S20.L(T('harm')) + 0.2, size=92, x=960, y=250, dur=1.4)]


# ================================================================== S21 end card
S21 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=29)
S21.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S21.L(T('subscribe')) + 0.55, dur=1.0)]

SCENES.sort(key=lambda s: s.start)
