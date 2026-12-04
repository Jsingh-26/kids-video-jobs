"""Wisdom Tales: Angulimala (a Buddhist story from the Pali Canon). 16:9, 24 fps, pen line + soft wash. Machinery from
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
# Angulimala (Wisdom Tales). Everything above this line is the shared machinery of the earlier Wisdom Tales films.
# Shot numbers follow /mnt/project-files/wisdom-tales/angulimala/story-plan.md section 5.
# ##################################################################################################################
import figs_am as A
from figs_am import SAFF_ROBE, SAFF_ROBE2, BANDIT, BANDIT2, BOWL

SAFR = SAFF_ROBE
RUST = (154, 74, 43)
FGREEN = (30, 74, 61)          # deep forest
LGREEN = (141, 181, 128)       # leaf green: first trees, fields, the tree, the grass
OCHRE = (205, 170, 109)        # road, walls
BOWLC = (122, 86, 50)
IRONC = (127, 132, 137)        # the sword and the stones, nothing else
EVEG = (240, 214, 160)         # evening gold
GROUND_Y = 790                 # the road's top edge in every road shot
ROAD_B = 880


def V(k):
    return v(T(k))


# ------------------------------------------------------------------ small figures (shapes, never people)
def shape_person(x, y, s=1.0, f=1, bundle=False, hat=False, point=0.0, palms=False, col=(196, 176, 150), L=30, a=1.0):
    """a villager / traveller / farmer shape: a circle on a soft bell, at most one arm stroke"""
    out = []
    hy = y - 132 * s
    body = smooth((x - 34 * s, y), (x - 30 * s, y - 50 * s), (x - 20 * s, y - 92 * s), (x, y - 108 * s), (x + 20 * s, y - 92 * s),
                  (x + 30 * s, y - 50 * s), (x + 34 * s, y))
    bp = np.vstack([body, [(x - 34 * s, y)]])
    out += [('f', bp, a, L), ('w', bp, col, 0.55 * a, L), ('s', body, 2.4, a, L + 1)]
    head = ellpoly(x, hy, 20 * s, 21 * s, 32)
    out += [('f', head, a, L + 1), ('w', head, (214, 176, 136), 0.45 * a, L + 1), ('s', ell(x, hy, 20 * s, 21 * s), 2.2, a, L + 2)]
    if hat:
        out.append(('s', np.array([(x - 34 * s, hy - 12 * s), (x + 34 * s, hy - 12 * s)]), 3.0, a, L + 3))
        out.append(('s', arc(x, hy - 12 * s, 18 * s, 12 * s, 180, 360, 16), 2.2, a, L + 3))
    if bundle:
        sx = x - 14 * f * s
        out.append(('s', np.array([(x + 6 * f * s, y - 92 * s), (sx - 26 * f * s, y - 130 * s)]), 2.2, a, L + 3))
        bb = ellpoly(sx - 34 * f * s, y - 138 * s, 16 * s, 14 * s, 24)
        out += [('f', bb, a, L + 3), ('w', bb, (178, 140, 100), 0.6 * a, L + 3), ('s', ell(sx - 34 * f * s, y - 138 * s, 16 * s, 14 * s), 2.0, a, L + 4)]
    if point > 0:       # one arm nearly straight, pointing back the way they came
        out.append(('s', smooth((x + 8 * f * s, y - 84 * s), (x + 50 * f * s, y - 92 * s), (x + 92 * f * s, y - 98 * s)), 2.6, a * point, L + 3))
    if palms:          # an arm held low and forward, palm out, elbow down
        out.append(('s', smooth((x + 10 * f * s, y - 84 * s), (x + 34 * f * s, y - 64 * s), (x + 58 * f * s, y - 78 * s)), 2.6, a, L + 3))
        out.append(('s', ell(x + 64 * f * s, y - 80 * s, 7 * s, 8 * s), 1.8, a, L + 3))
    return out


def dust(x, y, s=1.0, k=1.0, L=30, f=1):
    out = []
    for j in range(3):
        a0 = (0.3 + 0.35 * j)
        if k <= 0:
            break
        P = smooth((x - f * (10 + 22 * j) * s, y - 4 * s), (x - f * (24 + 26 * j) * s, y - (10 + 8 * j) * s),
                   (x - f * (36 + 30 * j) * s, y - (6 + 12 * j) * s))
        out.append(('s', P, 1.6, 0.6 * min(1, k), L))
    return out


def bowl_dyn(x, y, s=1.0, L=60, a=1.0, crack=0.0, apart=0.0, mend=False):
    """an alms bowl seen from the side, rim at y. apart > 0: two halves pulled apart by `apart` px"""
    out = []
    halves = [(-1, -apart / 2), (1, apart / 2)] if apart > 0.5 else [(0, 0)]
    for side, dx in halves:
        if side == 0:
            P = np.vstack([arc(x, y, 30 * s, 24 * s, 0, 180, 28), [(x + 30 * s, y)]])
        else:
            a0, a1 = (90, 180) if side < 0 else (0, 90)
            P = np.vstack([arc(x + dx, y, 30 * s, 24 * s, a0, a1, 16), [(x + dx, y)]])
            P = np.vstack([P, [(x + dx + (0 if side < 0 else 30 * s), y)]]) if False else P
        out += [('f', P, a, L), ('w', P, BOWLC, 0.75 * a, L), ('s', P, 2.4, a, L + 1)]
        rim = arc(x + dx, y, 30 * s, 6 * s, 180, 360, 20)
        if side == 0:
            out.append(('s', rim, 1.8, a, L + 1))
    if crack > 0 and apart <= 0.5:
        C = smooth((x + 4 * s, y + 1 * s), (x - 1 * s, y + 8 * s), (x + 5 * s, y + 15 * s), (x + 1 * s, y + 23 * s))
        out.append(('s', cut(C, min(1, crack)), 1.8 if not mend else 1.4, a, L + 2))
        if mend:
            out.append(('w', np.vstack([C - (3, 0), (C + (3, 0))[::-1]]), (214, 176, 96), 0.9 * a, L + 2))
    return out


# ------------------------------------------------------------------ the people, in motion
B_PERIOD = 1.35          # THE walk: one tempo for the Buddha and, later, for Angulimala the monk
B_AMP = 0.5


def buddha_walk(u, x, y, s, f=1, t_rev=None, layer=60, alpha=1.0, monk_a=False, arm='bowl', settle=None):
    """the even walk. settle=(t0, t1): the stride eases to stillness between those scene times"""
    st, lift, bob = gait(u, B_PERIOD, B_AMP)
    if settle:
        k = 1 - ss((u - settle[0]) / max(1e-6, settle[1] - settle[0]))
        st, lift, bob = st * k, (lift[0] * k, lift[1] * k), bob * k
    if monk_a:
        fig = A.bandit(stride=st, lift=lift, arm=arm, monk=True, eyes='down', mouth='flat')
    else:
        fig = A.buddha(stride=st, lift=lift, arm=arm, eyes='down', mouth='flat')
    out = dynfig(u, t_rev, fig, x, y + bob * s, layer=layer, seed=71 if not monk_a else 73, s=s, f=f, alpha=alpha)
    if monk_a and arm == 'bowl':
        hx, hy = ARM_HANDS['bowl']
        out += bowl_dyn(x + f * (hx + 8) * s * 1.0, y + bob * s + (hy - 6) * 1.06 * s, s, L=layer + 8)
    return out


def buddha_stand(u, x, y, s, f=1, layer=60, t_rev=None, tilt=0.0, arm='bowl', eyes='down'):
    return dynfig(u, t_rev, A.buddha(arm=arm, eyes=eyes, mouth='flat'), x, y, layer=layer, seed=71, s=s, f=f, tilt=tilt)


RUN_SWAP = 0.19


def bandit_run(u, x, y, s, f=1, swap=RUN_SWAP, t_rev=None, layer=60, sword=True):
    """the two-pose run: the poses snap on a steady beat, the whole figure bobs a little"""
    ph = int(u / swap) % 2
    if ph == 0:
        fig = A.bandit(stride=1.9, lift=(30, 0), arm='side', sword=sword, mouth='open', brow='stern', sword_ang=150,
                       far_arm='run_f')
        bob = -8
    else:
        fig = A.bandit(stride=-0.35, lift=(6, 22), arm='side', sword=sword, mouth='open', brow='stern', sword_ang=140,
                       far_arm='chest')
        bob = 4
    return dynfig(u, t_rev, fig, x, y + bob * s, layer=layer, seed=81, s=s, f=f, bow=0.3)


def bandit_stand(u, x, y, s, f=1, layer=60, t_rev=None, arm='side', bow=0.0, mouth='flat', eyes='open', sword=True,
                 stride=0.0, lift=(0.0, 0.0), tilt=0.0, brow='stern'):
    fig = A.bandit(arm=arm, sword=sword, mouth=mouth, eyes=eyes, stride=stride, lift=lift, brow=brow)
    return dynfig(u, t_rev, fig, x, y, layer=layer, seed=81, s=s, f=f, bow=bow, tilt=tilt)


def monk_a_stand(u, x, y, s, f=1, layer=60, arm='bowl', bow=0.0, tilt=0.0, eyes='down', mouth='flat', ragged=False,
                 bowl=True, crack=0.0, apart=0.0, mend=False, t_rev=None):
    fig = A.bandit(arm=arm, monk=True, eyes=eyes, mouth=mouth)
    if ragged:
        for k in range(6):
            xx = -40 + k * 15
            fig.s(seg((xx, -72), (xx + 5, -58 - 7 * (k % 2))), w=1.6, a=0.8, lo=1)
        fig.s(smooth((-30, -170), (-44, -120), (-40, -80)), w=1.8, a=0.8, lo=1)
    out = dynfig(u, t_rev, fig, x, y, layer=layer, seed=73, s=s, f=f, bow=bow, tilt=tilt)
    if bowl and arm == 'bowl':
        hx, hy = ARM_HANDS['bowl']
        out += bowl_dyn(x + f * (hx + 8) * s, y + (hy - 6) * 1.06 * s, s, L=layer + 8, crack=crack, apart=apart * s, mend=mend)
    return out


# ------------------------------------------------------------------ the road (location A): edge and deep forest
def road(sk, x0=-900, x1=3200, col=OCHRE, a=0.32):
    sk.add(smooth((x0, GROUND_Y), ((x0 + x1) / 2, GROUND_Y - 4), (x1, GROUND_Y)), w=2.2, a=0.7)
    sk.wash(np.array([(x0, GROUND_Y), (x1, GROUND_Y), (x1, ROAD_B), (x0, ROAD_B)]), col, a)
    sk.add(smooth((x0, ROAD_B), ((x0 + x1) / 2, ROAD_B + 3), (x1, ROAD_B)), w=1.4, a=0.45, dur=0.6)
    sk.wash(np.array([(x0, ROAD_B), (x1, ROAD_B), (x1, 1500), (x0, 1500)]), (172, 160, 118), a * 0.6)


def thin_tree(sk, x, y, h=360, a=1.0):
    """one of the first trees: a thin trunk with a light round crown"""
    s = h / 360
    t1 = smooth((x - 7 * s, y), (x - 5 * s, y - 150 * s), (x - 9 * s, y - 250 * s))
    t2 = smooth((x + 7 * s, y), (x + 6 * s, y - 150 * s), (x + 4 * s, y - 250 * s))
    sk.occ(np.vstack([t1, t2[::-1]]))
    sk.add(t1, w=2.6, a=a)
    sk.add(t2, w=2.6, a=a)
    sk.wash(np.vstack([t1, t2[::-1]]), (150, 120, 90), 0.45)
    rng = np.random.default_rng(int(x))
    for (bx, by, rx, ry) in ((0, -300, 92, 70), (-60, -250, 60, 46), (62, -255, 64, 48)):
        cx, cy = x + bx * s, y + by * s
        P = []
        for k in range(13):
            t = 2 * math.pi * k / 12
            r = 1 + 0.1 * math.sin(3 * t + rng.uniform(0, 6))
            P.append((cx + rx * s * r * math.cos(t), cy + ry * s * r * math.sin(t)))
        P = smooth(*P)
        sk.occ(P)
        sk.add(P, w=2.2, a=a)
        sk.wash(P, LGREEN, 0.55)


def b_edge(sk, S):
    """location A-left: fields, a far hut, the first three trees, and the dark forest closing the right side"""
    sk.on(0)
    sk.at(0.0)
    sky_wash(sk, 600, a=0.12, col=(190, 210, 225))
    road(sk)
    sk.on(2)
    for (x0, x1, y) in ((-700, 700, 700), (-500, 1000, 730), (-800, 1050, 760)):
        sk.add(smooth((x0, y), ((x0 + x1) / 2, y - 6), (x1, y)), w=1.8, a=0.6, dur=0.7)
    for k in range(4):        # the field's wash thins out toward the trees
        xe = 700 + 130 * k
        sk.wash(np.array([(-900, 690), (xe, 690), (xe, GROUND_Y), (-900, GROUND_Y)]), LGREEN, 0.07)
    for k in range(26):
        x = -650 + k * 62
        sk.add(seg((x, 742 + (k % 3) * 8), (x + 4, 726 + (k % 3) * 8)), w=1.3, a=0.6, dur=0.03, adv=0.4)
    # a small hut far back
    hx, hy = 120, 700
    sk.add(poly((hx - 50, hy), (hx - 50, hy - 46), (hx + 50, hy - 46), (hx + 50, hy)), w=2.0, a=0.8)
    sk.add(poly((hx - 62, hy - 44), (hx, hy - 84), (hx + 62, hy - 44)), w=2.0, a=0.8)
    sk.wash(np.array([(hx - 50, hy), (hx - 50, hy - 46), (hx + 50, hy - 46), (hx + 50, hy)]), OCHRE, 0.35)
    sk.add(poly((hx - 10, hy), (hx - 10, hy - 26), (hx + 10, hy - 26), (hx + 10, hy)), w=1.6, a=0.7)
    # the first trees
    sk.on(6)
    for (x, h) in ((1250, 380), (1420, 430), (1560, 400)):
        thin_tree(sk, x, GROUND_Y + 2, h)
    # the forest edge: dark trunks closing the right side
    sk.on(4)
    deep_trunks(sk, 1700, 3400, seed=5, light=False)


def trunk_geom(xx, w, rng, top=-80, base=GROUND_Y + 6):
    """one forest trunk: a slightly leaning, tapering pair of edges, and one or two boughs forking into the canopy"""
    lean = rng.uniform(-18, 18)
    l = smooth((xx - w, base), (xx - w * 0.92 + lean * 0.3, 520), (xx - w * 0.72 + lean * 0.7, 260), (xx - w * 0.6 + lean, top))
    r = smooth((xx + w, base), (xx + w * 0.9 + lean * 0.3, 520), (xx + w * 0.7 + lean * 0.7, 260), (xx + w * 0.58 + lean, top))
    boughs = []
    for k in range(rng.integers(1, 3)):
        side = rng.choice([-1, 1])
        y0 = rng.uniform(170, 250)
        x0 = xx + lean * (1 - (y0 - top) / (base - top)) + side * w * 0.5
        boughs.append(smooth((x0, y0), (x0 + side * rng.uniform(40, 70), y0 - rng.uniform(60, 90)),
                             (x0 + side * rng.uniform(80, 130), y0 - rng.uniform(120, 160))))
    roots = [smooth((xx - w, base), (xx - w - 24, base + 10)), smooth((xx + w, base), (xx + w + 28, base + 8))]
    return l, r, boughs, roots


def canopy_geom(x0, x1, rng, y=170):
    """the leaf mass along the top of the frame: one shape with a scalloped underside, and a few inner leaf lines"""
    pts = []
    x = x0
    inner = []
    while x < x1:
        r = rng.uniform(55, 95)
        yy = y + rng.uniform(-30, 40)
        pts += arc(x + r, yy, r, r * 0.75, 180, 0, 14).tolist()
        if rng.uniform() < 0.6:
            inner.append(arc(x + r * 1.1, yy - r * 0.9, r * 0.6, r * 0.4, 200, 330, 10))
        x += 2 * r * 0.92
    under = np.array(pts)
    P = np.vstack([under, [(under[-1][0], -500), (under[0][0], -500)]])
    return under, P, inner


def deep_trunks(sk, x0, x1, seed=3, light=False, canopy=True):
    rng = np.random.default_rng(seed)
    col = FGREEN if not light else (92, 138, 104)
    L0 = sk.layer
    if canopy:              # the leaf mass first, a layer above the trunks, so the boughs vanish into it
        sk.on(L0 + 2)
        under, P, inner = canopy_geom(x0 - 120, x1 + 120, np.random.default_rng(seed + 100))
        sk.occ(P)
        sk.add(under, w=2.4, a=0.9, dur=1.2)
        sk.wash(P, col if not light else LGREEN, 0.62 if not light else 0.5, dur=0.8)
        for q in inner:
            sk.add(q, w=1.4, a=0.5, dur=0.05, adv=0.3)
        sk.on(L0)
    x = x0
    while x < x1:            # the far row: thin, pale
        bx = x + rng.uniform(-20, 20)
        w = rng.uniform(9, 15)
        l, r, _, _ = trunk_geom(bx, w, rng, base=GROUND_Y - 26)
        sk.add(l[::-1], w=1.4, a=0.4, dur=0.12, adv=0.2)
        sk.wash(np.vstack([l, r[::-1]]), col, 0.2 if not light else 0.12, dur=0.4)
        x += rng.uniform(80, 130)
    x = x0
    while x < x1:            # the near row
        w = rng.uniform(18, 40)
        xx = x + rng.uniform(-30, 30)
        l, r, boughs, roots = trunk_geom(xx, w, rng)
        P = np.vstack([l, r[::-1]])
        sk.occ(P)
        sk.add(l[::-1], w=2.8, dur=0.22, adv=0.3)
        sk.add(r[::-1], w=2.8, dur=0.22, adv=0.3)
        for q in boughs:
            sk.add(q, w=2.2, dur=0.12, adv=0.3)
        for q in roots:
            sk.add(q, w=2.2, dur=0.06, adv=0.3)
        sk.wash(P, col, 0.6 if not light else 0.34, dur=0.5)
        if rng.uniform() < 0.6:
            sk.add(smooth((xx - w * 0.3, 480), (xx - w * 0.2, 620)), w=1.2, a=0.5, dur=0.05, adv=0.2)
        x += rng.uniform(170, 280)


def b_deep(light=False, objects=False, pre=False, sword=False):
    def b(sk, S):
        i0 = len(sk.items)
        sk.on(0)
        sk.at(0.0)
        road(sk, col=OCHRE, a=0.4 if not light else 0.32)
        sk.wash(np.array([(-900, -400), (3200, -400), (3200, GROUND_Y), (-900, GROUND_Y)]), FGREEN if not light else LGREEN,
                0.16 if not light else 0.12)
        sk.on(50)        # the wide trunk he waits behind: already there, filled, in front of him
        j0 = len(sk.items)
        bigtrunk(sk, 470, light=light)
        sk.items[j0:] = [it[:-2] + (-50.0, it[-1]) for it in sk.items[j0:]]
        sk.on(4)
        deep_trunks(sk, -700, 2900, seed=11, light=light)
        if objects:
            sk.at(S.L(T('noone')) if not pre else 0.0)
            road_objects(sk)
        if sword:
            lying_sword(sk, 960, 905, 1.6)
        if pre:
            sk.items[i0:] = [it[:-2] + (-50.0, it[-1]) for it in sk.items[i0:]]
    return b


def bigtrunk(sk, x, w=74, light=False):
    l = smooth((x - w, GROUND_Y + 12), (x - w * 0.9, 420), (x - w * 0.8, -200))
    r = smooth((x + w, GROUND_Y + 12), (x + w * 0.92, 420), (x + w * 0.82, -200))
    P = np.vstack([l, r[::-1]])
    sk.occ(P)
    sk.add(l[::-1], w=3.2, dur=0.4)
    sk.add(r[::-1], w=3.2, dur=0.4)
    sk.wash(P, FGREEN if not light else (92, 138, 104), 0.7 if not light else 0.4)
    for k in range(4):
        sk.add(smooth((x - 30 + 18 * k, 300 + 60 * k), (x - 28 + 18 * k, 420 + 60 * k)), w=1.3, a=0.5, dur=0.05, adv=0.3)
    sk.add(smooth((x - w, GROUND_Y + 12), (x - w - 40, GROUND_Y + 22)), w=2.4)
    sk.add(smooth((x + w, GROUND_Y + 12), (x + w + 46, GROUND_Y + 20)), w=2.4)


def road_objects(sk):
    """what the road keeps: a dropped bundle, one sandal, a cart wheel on its side. No people."""
    bx, by = 860, 846
    P = ellpoly(bx, by - 18, 34, 22, 30)
    sk.occ(P)
    sk.add(ell(bx, by - 18, 34, 22), w=2.4, dur=0.4)
    sk.add(smooth((bx - 12, by - 38), (bx, by - 30), (bx + 14, by - 40)), w=1.8, dur=0.15)
    sk.wash(P, (178, 140, 100), 0.55)
    sk.at(sk.t + 0.5)
    sx, sy = 1150, 852
    sk.add(smooth((sx - 30, sy), (sx + 28, sy - 2), (sx + 34, sy - 8), (sx - 28, sy - 8), (sx - 30, sy)), w=2.2, dur=0.3)
    sk.add(smooth((sx - 10, sy - 8), (sx, sy - 18), (sx + 12, sy - 8)), w=1.6, dur=0.15)
    sk.wash(np.array([(sx - 30, sy), (sx + 34, sy - 2), (sx + 34, sy - 8), (sx - 28, sy - 8)]), (150, 110, 80), 0.6)
    sk.at(sk.t + 0.5)
    wx, wy = 1420, 838
    sk.add(ell(wx, wy, 70, 20), w=2.6, dur=0.5)
    sk.add(ell(wx, wy, 14, 5), w=2.0, dur=0.1)
    for k in range(6):
        an = math.radians(k * 60)
        sk.add(seg((wx + 14 * math.cos(an), wy + 5 * math.sin(an)), (wx + 66 * math.cos(an), wy + 19 * math.sin(an))), w=1.6, dur=0.05, adv=0.5)
    sk.wash(ellpoly(wx, wy, 70, 20), (160, 124, 88), 0.35)


def lying_sword(sk, x, y, s=1.0, grass=True):
    """the sword where it fell, grass grown over it and a small green shoot through the hilt"""
    P = smooth((x - 150 * s, y), (x, y - 8 * s), (x + 120 * s, y - 4 * s), (x + 170 * s, y - 14 * s))
    Q = smooth((x + 170 * s, y - 14 * s), (x + 120 * s, y + 4 * s), (x, y + 6 * s), (x - 150 * s, y + 8 * s))
    B = np.vstack([P, Q])
    sk.occ(B)
    sk.add(B, w=2.2)
    sk.wash(B, IRONC, 0.7)
    sk.add(seg((x - 152 * s, y - 18 * s), (x - 152 * s, y + 24 * s)), w=3.0)
    sk.add(seg((x - 156 * s, y + 4 * s), (x - 196 * s, y + 4 * s)), w=4.0)
    if grass:
        rng = np.random.default_rng(4)
        for k in range(22):
            gx = x - 220 * s + k * 20 * s + rng.uniform(-5, 5)
            hgt = rng.uniform(20, 46) * s
            lean = rng.uniform(-10, 10) * s
            sk.add(smooth((gx, y + 22 * s), (gx + lean * 0.4, y + 22 * s - hgt * 0.6), (gx + lean, y + 22 * s - hgt)), w=1.6, a=0.8,
                   dur=0.05, adv=0.4)
        for k in range(3):
            e = (80 - 30 * k) * s
            sk.wash(np.array([(x - 240 * s - e, y + 26 * s), (x + 240 * s + e, y + 26 * s), (x + 200 * s + e * 0.5, y - 10 * s + 8 * k * s),
                              (x - 200 * s - e * 0.5, y - 10 * s + 8 * k * s)]), LGREEN, 0.12)
        sh = smooth((x - 176 * s, y + 4 * s), (x - 180 * s, y - 30 * s), (x - 170 * s, y - 56 * s))
        sk.add(sh, w=2.0)
        sk.add(arc(x - 160 * s, y - 50 * s, 12 * s, 6 * s, 160, 360), w=1.6)
        sk.wash(ellpoly(x - 160 * s, y - 52 * s, 12 * s, 6 * s), LGREEN, 0.8)


# ------------------------------------------------------------------ the chase: the forest slides, the two stay put
_TD = {}


def trunks_dyn(off_front, off_back, seed=21, L=10, light=False):
    """trunks repeating every 1600 px, shifted left by the offsets (pixels); the canopy slides with the near row"""
    if (seed, light) not in _TD:
        rng = np.random.default_rng(seed)
        backs, fronts = [], []
        x = 0.0
        while x < 1600:
            backs.append(trunk_geom(x, rng.uniform(9, 15), rng, base=GROUND_Y - 24))
            x += rng.uniform(80, 130)
        x = 0.0
        while x < 1600:
            fronts.append(trunk_geom(x, rng.uniform(20, 40), rng))
            x += rng.uniform(190, 290)
        under, P, inner = canopy_geom(0, 1600 + 200, rng)
        can = (under, P, inner)
        _TD[(seed, light)] = (backs, fronts, can)
    backs, fronts, can = _TD[(seed, light)]
    col = FGREEN if not light else (92, 138, 104)
    out = []
    period = 1600.0
    for geoms, off, front in ((backs, off_back, False), (fronts, off_front, True)):
        sh = -(off % period)
        for rep in (-period, 0.0, period, 2 * period):
            dx = sh + rep
            if dx > 2100 or dx < -1800:
                continue
            for (l, r, boughs, roots) in geoms:
                if not (-200 < l[0][0] + dx < 2120):
                    continue
                P = np.vstack([l, r[::-1]]) + (dx, 0)
                if front:
                    out += [('f', P, 1.0, L + 2), ('w', P, col, 0.6, L + 2), ('s', l + (dx, 0), 2.6, 1.0, L + 3),
                            ('s', r + (dx, 0), 2.6, 1.0, L + 3)]
                    out += [('s', q + (dx, 0), 2.0, 1.0, L + 3) for q in boughs + roots]
                else:
                    out += [('w', P, col, 0.2, L), ('s', l + (dx, 0), 1.3, 0.4, L)]
            if front:
                under, P, inner = can
                Q = P + (dx, 0)
                if not (Q[:, 0].max() < -50 or Q[:, 0].min() > 1970):
                    out += [('f', Q, 1.0, L + 4), ('w', Q, col, 0.62, L + 4), ('s', under + (dx, 0), 2.4, 0.9, L + 5)]
                    out += [('s', q + (dx, 0), 1.4, 0.5, L + 5) for q in inner]
    for k in range(14):
        tx = (k * 150 - off_front) % 2100 - 100
        out.append(('s', np.array([(tx, ROAD_B - 30), (tx + 26, ROAD_B - 30)]), 1.4, 0.5, L + 4))
    return out


def b_chasebg(sk, S):
    sk.on(0)
    sk.at(-50)
    sk.wash(np.array([(-900, -400), (3200, -400), (3200, GROUND_Y), (-900, GROUND_Y)]), FGREEN, 0.16, dur=0.01)
    road(sk, col=OCHRE, a=0.4)
    sk.items[:] = [it[:-2] + (-50.0, 0.01) for it in sk.items]


CH_B, CH_A, CH_Y, CH_S = 1300, 600, 880, 1.15       # chase: Buddha x, Angulimala x, feet y, scale


def gapline(k=1.0, fade_k=0.0, L=90):
    """the dotted line across the gap: drawn by k, erased dot by dot by fade_k"""
    x0, x1, y = CH_A + 90, CH_B - 70, 560
    P = np.array([(x0, y), (x1, y)])
    out = dotted(P, k, col=(90, 90, 96), a=0.8, L=L, r=4.0, gap=30.0)
    if fade_k > 0:
        n = len(out) // 2
        keep = int(round(n * (1 - fade_k)))
        out = out[:2 * keep]
    return out


# ================================================================== S1 hook: one road, a walker and a runner
def d_hook(u, S):
    out = []
    kr = ss(u / 1.4)
    P = np.array([(140, 700), (1780, 700)])
    out.append(('s', cut(seg(*P, n=80), max(0.02, kr)), 2.6, 1.0, 20))
    out.append(('w', np.array([(140, 700), (1780, 700), (1780, 740), (140, 740)]), OCHRE, 0.3 * kr, 18))
    off = 360 * max(0.0, u - 0.4)
    for k in range(16):
        tx = 140 + (k * 110 - off) % 1640
        out.append(('s', np.array([(tx, 724), (tx + 20, 724)]), 1.4, 0.55 * kr, 21))
    out += buddha_walk(u, 1300, 698, 0.78, 1, t_rev=0.35, layer=40)
    out += bandit_run(u, 640, 698, 0.78, 1, t_rev=0.5, layer=50)
    if u > 1.0 and int(u / RUN_SWAP) % 2 == 0:
        out += dust(600, 694, 0.8, L=52)
    tn = S.L(T('never'))
    if u > tn:
        x0, x1 = 700, 1250
        out += dotted(np.array([(x0, 470), (x1, 470)]), min(1, (u - tn) / 1.0), col=(90, 90, 96), a=0.8, L=60, r=4.0, gap=30.0)
    return out


def b_paper(sk, S):
    sk.on(0)
    sk.at(-50)


S1 = scene('hook', start_v=V('hook') - 0.5, build=b_paper, dyn=d_hook, seed=2, speed=2600)
_tt = S1.L(T('never_e')) + 0.35
S1.dim = lambda u, t=_tt: 1.0
S1._cam = camk([(0.0, (1.0, 960, 540)), (_tt + 1.6, (1.04, 960, 560))])
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=110, t0=_tt + 0.1, dur=0.7, knock=True),
            dict(txt='Angulimala', size=124, bold=True, x=960, y=222, t0=_tt + 0.35, dur=1.1, knock=True)]


# ================================================================== S2 the edge of the forest: nobody uses the road
def d_travellers(u, S):
    out = []
    ta, tt = S.L(T('travellers')), S.L(T('turned'))
    if u < ta - 0.2:
        return out
    for j, (xs, stop) in enumerate(((560, 1110), (420, 1000))):
        if u < tt:
            (x,), _ = path(u, ta - 0.2, ta + 2.2, (xs,), (stop,), ease=True)
            f = 1
        else:
            (x,), _ = path(u, tt + 0.2, tt + 4.0, (stop,), (stop - 700,))
            f = -1
        bob = -4 * abs(math.sin(u * 5 + j))
        out += shape_person(x, GROUND_Y + 40 + bob - 10 * j, 0.9, f, bundle=True, col=(186, 160, 130) if j else (170, 150, 168),
                            L=40 + 6 * j)
    return out


S2 = scene('edge', start_v=V('longago') - 0.4, build=b_edge, dyn=d_travellers, seed=5, speed=4200)
S2._cam = camk([(0.0, (1.0, 760, 540)), (S2.L(T('nobody')), (1.0, 1180, 540)), (S2.L(T('turned_e')) + 0.5, (1.0, 1220, 540))])


# ================================================================== S3 the deep forest: a bandit, and what the road keeps
AX_TRUNK = 548


def d_lurk(u, S):
    tn = S.L(T('named'))
    if u < tn - 0.2:
        return []
    return bandit_stand(u, AX_TRUNK, GROUND_Y + 50, 0.95, 1, layer=40, t_rev=tn - 0.2, arm='side')


S3 = scene('deep', start_v=V('forest') - 0.4, build=b_deep(objects=True), dyn=d_lurk, seed=7, speed=5200)
S3._cam = camk([(0.0, (1.18, 1120, 560)), (S3.L(T('noone')), (1.1, 1080, 550)), (S3.L(T('noone_e')) + 1.0, (1.0, 960, 540))])


# ================================================================== S4 the monk comes walking toward the trees
def d_comes(u, S):
    t0 = S.L(T('morning1'))
    x = 520 + 62 * max(0.0, u - t0 + 0.3)
    out = buddha_walk(u, x, GROUND_Y + 48, 0.9, 1, layer=60)
    tr = S.L(T('robe_e'))
    if u > tr:      # two small footprints stay behind him
        for j in range(2):
            fx = 520 + 62 * (tr - t0 + 0.3) - 60 - 46 * j
            out.append(('w', ellpoly(fx, GROUND_Y + 50 + 10 * j, 10, 4, 12), (150, 120, 80), 0.6 * min(1, (u - tr) / 0.6), 30))
    return out


S4 = scene('comes', start_v=V('morning1') - 0.4, build=None, dyn=d_comes, seed=5, speed=4200)


def _pre(builder):
    def b(sk, S):
        i0 = len(sk.items)
        builder(sk, S)
        sk.items[i0:] = [it[:-2] + (-50.0, it[-1]) for it in sk.items[i0:]]
    return b


S4._build = _pre(b_edge)
_x4 = lambda n: 520 + 62 * (S4.L(T(n)) - S4.L(T('morning1')) + 0.3)
S4._cam = camk([(0.0, (1.0, 1220, 540)), (S4.L(T('alone')), (1.0, 1100, 540)),
                (S4.L(T('buddha1_e')) + 0.3, (1.55, _x4('buddha1_e') + 40, 610))])


# ================================================================== S5 the farmers: "Not that way, sir. Turn back."
B5X = 1000


def d_farmers(u, S):
    out = []
    tf, tl, tw = S.L(T('farmers')), S.L(T('listened')), S.L(T('walkedon'))
    for j, (sx, ex, kind) in enumerate(((700, 1170, 'point'), (640, 1250, 'palms'), (760, 1330, 'palms'))):
        (x,), k = path(u, tf - 0.1 + 0.2 * j, tf + 1.6 + 0.2 * j, (sx,), (ex,), ease=True)
        y = GROUND_Y + 30 - 60 * (1 - k)
        f = -1 if u < tw + 0.6 + 0.3 * j else 1
        out += shape_person(x, y, 0.85, f, hat=True, point=1.0 if (kind == 'point' and u > tf + 1.8 and f < 0) else 0.0,
                            palms=(kind == 'palms' and f < 0 and u > tf + 1.8), col=(196, 182, 140), L=30 + 4 * j)
    if u < tw:
        tilt = 0.12 * ss((u - tl) / 0.6)
        out += buddha_stand(u, B5X, GROUND_Y + 48, 0.9, 1, layer=60, tilt=tilt)
    else:
        x = B5X + 62 * (u - tw)
        out += buddha_walk(u - tw, x, GROUND_Y + 48, 0.9, 1, layer=60)
    return out


S5 = scene('farmers', start_v=V('farmers') - 0.4, build=_pre(b_edge), dyn=d_farmers, seed=5, speed=4200)
S5._cam = camk([(0.0, (1.0, 1120, 540)), (S5.L(T('walkedon')), (1.0, 1120, 540)), (S5.L(T('walkedon_e')) + 1.0, (1.0, 1180, 540))])


# ================================================================== S6 he sees him from the trees; he takes his sword, and runs
def d_sees(u, S):
    out = []
    ts, to, tk, tr = S.L(T('saw')), S.L(T('oneman')), S.L(T('took')), S.L(T('ran'))
    # the small saffron figure far down the road, walking on left to right
    out += buddha_walk(u, 1450 + 40 * u, GROUND_Y + 30, 0.5, 1, layer=30)
    if u < tk:
        f = -1 if u < to else 1
        out += bandit_stand(u, AX_TRUNK, GROUND_Y + 50, 0.95, f, layer=40)
    elif u < tr:
        (x,), _ = path(u, tk, tk + 1.0, (AX_TRUNK,), (AX_TRUNK + 180,), ease=True)
        st, lift, bob = gait(u, 1.0, 0.7)
        out += dynfig(u, None, A.bandit(stride=st, lift=lift, arm='side'), x, GROUND_Y + 52 + bob, layer=60, seed=81, s=0.95)
    else:
        x = AX_TRUNK + 180 + 300 * (u - tr)
        out += bandit_run(u - tr, x, GROUND_Y + 52, 0.95, 1, layer=60)
        if int((u - tr) / RUN_SWAP) % 2 == 0:
            out += dust(x - 40, GROUND_Y + 50, 1.0, L=62)
    return out


S6 = scene('sees', start_v=V('saw') - 0.4, build=b_deep(objects=True, pre=True), dyn=d_sees, seed=7, speed=5200)
S6._cam = camk([(0.0, (1.0, 960, 540)), (S6.L(T('ran')), (1.0, 960, 540)), (S6.L(T('ran')) + 2.5, (1.0, 1260, 540))])


# ================================================================== S7, S9, S10 the chase
def chase(u, S, speed, swap, stop_at=None, run_from=0.0, gap=None, shout=None):
    out = []
    if stop_at is None or u < stop_at:
        off = speed * u
        running = True
    else:
        off = speed * stop_at + speed * 0.12 * (1 - math.exp(-(u - stop_at) / 0.12))
        running = False
    out += trunks_dyn(off, off * 0.5, L=10)
    if running:
        out += bandit_run(u + run_from, CH_A, CH_Y, CH_S, 1, swap=swap, layer=60)
        if int((u + run_from) / swap) % 2 == 0:
            out += dust(CH_A - 40, CH_Y - 2, 1.2 * speed / 520, L=62)
        out += buddha_walk(u, CH_B, CH_Y, CH_S, 1, layer=60)
    else:
        ds = u - stop_at
        # he bends, hands to his knees, sword tip in the dirt; on the shout he straightens
        bow = 0.55 if (shout is None or u < shout) else 0.55 - 0.6 * ss((u - shout) / 0.45)
        arm = 'down' if (shout is None or u < shout) else 'side'
        mouth = 'open' if (shout is not None and shout <= u < shout + 1.0) else 'flat'
        out += bandit_stand(u, CH_A, CH_Y, CH_S, 1, layer=60, arm=arm, bow=bow, mouth=mouth, sword=True)
        out += buddha_walk(u, CH_B + 70 * ds, CH_Y, CH_S, 1, layer=60)
    if gap is not None and gap > 0:
        out += gapline(gap)
    return out


S7 = scene('chase1', start_v=V('ranas') - 0.4, build=b_chasebg, dyn=lambda u, S: chase(u, S, 520, RUN_SWAP), seed=9)


# ================================================================== S8 the monk's feet: he did not hurry, he did not look back
def d_feet(u, S):
    out = []
    for k in range(5):
        tx = (k * 520 - 60 * u) % 2400 - 300
        P = np.array([(tx - 26, 1080), (tx - 22, -50), (tx + 22, -50), (tx + 26, 1080)])
        out += [('w', P, LGREEN, 0.28, 5), ('s', P[:2], 1.6, 0.4, 5), ('s', P[2:], 1.6, 0.4, 5)]
    out += buddha_walk(u, 900, 1010, 2.6, 1, layer=40)
    # (camera frames the hem and the feet only)
    return out


def b_feetbg(sk, S):
    sk.on(0)
    sk.at(-50)
    sk.wash(np.array([(-900, -400), (3200, -400), (3200, 1500), (-900, 1500)]), LGREEN, 0.14, dur=0.01)
    sk.add(seg((-400, 1014), (2400, 1014)), w=2.4, dur=0.01)
    sk.wash(np.array([(-400, 1014), (2400, 1014), (2400, 1500), (-400, 1500)]), OCHRE, 0.4, dur=0.01)


S8 = scene('feet', start_v=V('hurry') - 0.4, build=b_feetbg, dyn=d_feet, seed=10, cam=(2.0, 960, 800))


# S9: faster, and the dotted gap line returns
def d_chase2(u, S):
    ts = S.L(T('still'))
    g = min(1.0, max(0.0, (u - ts - 0.4) / 1.4)) if u > ts else 0.0
    return chase(u, S, 780, 0.15, run_from=7.0, gap=g)


S9 = scene('chase2', start_v=V('still') - 0.4, build=b_chasebg, dyn=d_chase2, seed=9)


# S10: he stops; the camera stops with him; "Stop, monk!"
def d_stop(u, S):
    tst = S.L(T('atlast')) + 0.5
    return chase(u, S, 780, 0.15, run_from=13.0, stop_at=tst, gap=1.0 if u < tst + 0.6 else 0.0, shout=S.L(T('stop')) - 0.15)


S10 = scene('stop', start_v=V('atlast') - 0.4, build=b_chasebg, dyn=d_stop, seed=9)
S10.texts = [card('Stop, monk!', S10.L(T('stop')), size=104, x=560, y=330, dur=0.8)]


# ================================================================== S11 "I have stopped, Angulimala. Now you stop."
def d_stopped(u, S):
    out = []
    tn, te = S.L(T('nowyou')), S.L(T('nowyou_e'))
    slow = ss((u - (te - 0.6)) / 1.0)
    # the trunks drift slowly, and stop when he stops
    off = 70 * u if slow <= 0 else 70 * (te - 0.6) + 70 * 0.5 * (1 - (1 - slow) ** 2)
    out += [it for it in trunks_dyn(off * 1.6, off * 0.8, seed=31, L=10)]
    out += buddha_walk(u, 1000, 1010, 1.75, 1, layer=60, settle=(te - 0.6, te + 0.4))
    return out


def b_road_close(sk, S):
    sk.on(0)
    sk.at(-50)
    sk.wash(np.array([(-900, -400), (3200, -400), (3200, GROUND_Y), (-900, GROUND_Y)]), FGREEN, 0.16, dur=0.01)
    road(sk, col=OCHRE, a=0.4)
    sk.items[:] = [it[:-2] + (-50.0, 0.01) for it in sk.items]


S11 = scene('istopped', start_v=V('kept') - 0.4, build=b_road_close, dyn=d_stopped, seed=11, cam=(1.0, 960, 540))
S11.texts = [card('I have stopped.', S11.L(T('ihave')) + 0.2, size=88, x=960, y=150, dur=1.0),
             card('Now you stop.', S11.L(T('nowyou')), size=88, x=960, y=258, dur=0.9)]


# ================================================================== S12 face to face; the gap line goes
def d_face(u, S):
    out = []
    ty, tr = S.L(T('youare')), S.L(T('running'))
    out += trunks_dyn(9000.0, 4500.0, L=10)
    talk_a = [(ty, S.L(T('how_e')))]
    talk_b = [(S.L(T('istopped')), S.L(T('running_e')))]
    if u < ty:
        out += bandit_stand(u, CH_A, CH_Y, CH_S, 1, layer=60, arm='side')
    else:
        (x,), k = path(u, ty, ty + 1.4, (CH_A,), (CH_A + 80,), ease=True)
        st = 0.6 * math.sin(math.pi * k)
        out += bandit_stand(u, x, CH_Y, CH_S, 1, layer=60, arm='side', stride=st,
                            mouth=mouth_at(u, 'flat', talk_a))
    out += dynfig(u, None, A.buddha(arm='bowl', eyes='down', mouth=mouth_at(u, 'flat', talk_b)), CH_B, CH_Y, layer=60,
                  seed=71, s=CH_S, f=-1)
    fk = min(1.0, max(0.0, (u - S.L(T('running')) - 0.2) / 1.6))
    out += gapline(1.0, fade_k=fk)
    return out


S12 = scene('face', start_v=V('youare') - 0.4, build=b_chasebg, dyn=d_face, seed=9)


def p_lift(out, u, cam, S=None):
    return out


# ================================================================== S13 the sword falls into the grass
def d_sword(u, S):
    out = []
    tf, tn = S.L(T('fell')), S.L(T('never2'))
    gy = 720
    land = tf + 0.9
    if u > tf:
        k = ss((u - tf) / 0.9)
        y = -120 + (gy - 30 + 120) * k
        ang = -1.3 * (1 - k)
        P = smooth((-220, 0), (0, -10), (180, -6), (250, -20))
        Q = smooth((250, -20), (180, 6), (0, 9), (-220, 12))
        B = np.vstack([P, Q])
        B = rot(B, (0, 0), ang) + (960, y)
        G1 = rot(np.array([(-222, -26), (-222, 34)]), (0, 0), ang) + (960, y)
        G2 = rot(np.array([(-226, 4), (-290, 4)]), (0, 0), ang) + (960, y)
        out += [('f', B, 1.0, 40), ('w', B, IRONC, 0.75, 40), ('s', B, 2.6, 1.0, 41), ('s', G1, 3.4, 1.0, 41), ('s', G2, 5.0, 1.0, 41)]
        if u > land:
            d = min(1, (u - land) / 0.4)
            for sx in (-1, 1):
                out.append(('s', smooth((960 + sx * 200, gy - 6), (960 + sx * 240, gy - 22 * d), (960 + sx * 270, gy - 14 * d)), 1.6, 0.7 * (1.2 - d), 42))
    if u > tn:
        k = ss((u - tn - 0.2) / 1.6)
        bl = smooth((900, gy + 20), (898, gy - 40), (920, gy - 80), (960, gy - 84), (990, gy - 64))
        out.append(('s', cut(bl, max(0.02, k)), 2.2, 1.0, 50))
    return out


def b_grass(sk, S):
    sk.on(0)
    sk.at(0.0)
    sk.add(seg((200, 740), (1720, 740)), w=2.2, dur=0.5)
    rng = np.random.default_rng(13)
    sk.on(60)
    for k in range(60):
        gx = 220 + k * 25 + rng.uniform(-6, 6)
        hgt = rng.uniform(26, 64)
        lean = rng.uniform(-14, 14)
        sk.add(smooth((gx, 744), (gx + lean * 0.4, 744 - hgt * 0.6), (gx + lean, 744 - hgt)), w=1.6, a=0.85, dur=0.02, adv=0.3)
    sk.on(0)
    for k in range(3):
        e = 90 - 35 * k
        sk.wash(np.array([(200 - e, 746), (1720 + e, 746), (1680 + e * 0.5, 700 + 10 * k), (240 - e * 0.5, 700 + 10 * k)]), LGREEN, 0.12)


S13 = scene('sword', start_v=V('fell') - 0.4, build=b_grass, dyn=d_sword, seed=13, speed=6000)
S13._cam = camk([(0.0, (1.0, 960, 560)), (S13.L(T('fell')) + 1.0, (1.0, 960, 560)), (S13.L(T('never2_e')) + 1.6, (1.22, 960, 640))])


# ================================================================== S14 out of the forest; he becomes a monk
def d_follow(u, S):
    out = []
    tb = S.L(T('became'))
    t0 = 0.0
    xb = 1640 - 56 * u
    xa = xb + 270
    out += buddha_walk(u, xb, GROUND_Y + 48, 0.9, -1, layer=60)
    st, lift, bob = gait(u + 0.4, B_PERIOD, 0.55)
    if u < tb:
        out += dynfig(u, None, A.bandit(stride=st, lift=lift, arm='side', sword=False, eyes='down'), xa, GROUND_Y + 52 + bob,
                      layer=64, seed=81, s=0.95, f=-1)
    else:
        out += buddha_walk(u + 0.4, xa, GROUND_Y + 52, 0.95, -1, layer=64, monk_a=True)
    return out


S14 = scene('follow', start_v=V('followed') - 0.4, build=_pre(b_edge), dyn=d_follow, seed=5, speed=4200)
S14._cam = camk([(0.0, (1.0, 1220, 540)), (S14.L(T('became')), (1.0, 1180, 540)), (S14.L(T('became_e')) + 0.8, (1.25, 1300, 620))])


# ================================================================== S15 the bowl: most tellings end here
def d_bowl(u, S):
    k = ss(u / 1.2)
    out = []
    P = np.vstack([arc(960, 520, 230, 180, 0, 180, 60), [(1190, 520)]])
    m = max(2, int(len(P) * k))
    out += [('f', P, 1.0, 30), ('w', P, BOWLC, 0.85 * k, 30), ('s', P[:m], 3.0, 1.0, 31)]
    if k > 0.7:
        out.append(('s', cut(arc(960, 520, 230, 44, 180, 360, 50), (k - 0.7) / 0.3), 2.6, 1.0, 31))
    th = S.L(T('hisdid'))
    if u > th:
        out.insert(0, ('w', ellpoly(960, 716, 260, 30, 30), (120, 110, 100), 0.3 * ss((u - th) / 0.8), 20))
    return out


S15 = scene('bowl', start_v=V('most') - 0.4, build=b_paper, dyn=d_bowl, seed=15)
S15._cam = camk([(0.0, (1.0, 960, 560)), (S15.L(T('hisdid')), (1.0, 960, 560)), (S15.L(T('hisdid_e')) + 1.2, (1.15, 960, 580))])


# ================================================================== the village street (shots 16, 19)
HOUSES = [(380, 'pot'), (760, None), (1160, None), (1540, None)]
STREET_Y = 820
DOOR_W, DOOR_H = 64, 136


def door_poly(hx):
    return np.array([(hx - DOOR_W / 2, STREET_Y), (hx - DOOR_W / 2, STREET_Y - DOOR_H), (hx + DOOR_W / 2, STREET_Y - DOOR_H),
                     (hx + DOOR_W / 2, STREET_Y)])


def b_street_v(pre=False, dark=False):
    def b(sk, S):
        i0 = len(sk.items)
        sk.on(0)
        sk.at(0.0)
        sky_wash(sk, 600, a=0.14, col=(196, 214, 228))
        sk.add(smooth((-600, STREET_Y), (960, STREET_Y - 4), (2500, STREET_Y)), w=2.2, dur=0.6)
        sk.wash(np.array([(-600, STREET_Y), (2500, STREET_Y), (2500, 1500), (-600, 1500)]), OCHRE, 0.3)
        sk.add(smooth((-600, 930), (960, 934), (2500, 930)), w=1.3, a=0.4, dur=0.4)
        sk.on(4)
        for (hx, extra) in HOUSES:
            w, h = 300, 250
            P = np.array([(hx - w / 2, STREET_Y), (hx - w / 2, STREET_Y - h), (hx + w / 2, STREET_Y - h), (hx + w / 2, STREET_Y)])
            sk.occ(P)
            sk.add(np.vstack([P, P[:1]]), w=2.6, dur=0.5)
            sk.add(seg((hx - w / 2 - 12, STREET_Y - h), (hx + w / 2 + 12, STREET_Y - h)), w=3.0, dur=0.2)
            sk.wash(P, (226, 204, 164), 0.55)
            D = door_poly(hx)
            sk.add(np.vstack([D, D[:1]])[:4], w=2.2, dur=0.3)
            sk.wash(D, (250, 238, 206), 0.9)
            wx = hx + 90
            Wn = np.array([(wx - 24, STREET_Y - 190), (wx + 24, STREET_Y - 190), (wx + 24, STREET_Y - 150), (wx - 24, STREET_Y - 150)])
            sk.add(np.vstack([Wn, Wn[:1]]), w=1.8, dur=0.2)
            sk.wash(Wn, (90, 80, 76), 0.5)
            if extra == 'pot':
                px = hx + 108
                Pp = smooth((px - 26, STREET_Y), (px - 34, STREET_Y - 30), (px - 22, STREET_Y - 58), (px - 12, STREET_Y - 62),
                            (px + 12, STREET_Y - 62), (px + 22, STREET_Y - 58), (px + 34, STREET_Y - 30), (px + 26, STREET_Y))
                sk.occ(np.vstack([Pp, Pp[:1]]))
                sk.add(Pp, w=2.2, dur=0.3)
                sk.wash(Pp, (176, 110, 72), 0.6)
        if dark:
            for (hx, _) in HOUSES:
                sk.wash(door_poly(hx), (70, 58, 54), 0.85, dur=0.01)
        if pre:
            sk.items[i0:] = [it[:-2] + (-50.0, it[-1]) for it in sk.items[i0:]]
    return b


STONES = [(-120, 40), (-60, 18), (50, 30), (120, 52), (-160, 70), (170, 24), (-30, 64), (90, 76), (210, 60), (-200, 34),
          (20, 92)]


def stones_items(cx, t, t0, rate=0.16, L=70):
    out = []
    for i, (dx, dy) in enumerate(STONES):
        ti = t0 + i * rate
        if t < ti:
            continue
        k = min(1, (t - ti) / 0.12)
        x, y = cx + dx, STREET_Y + 30 + dy * 0.6
        P = ellpoly(x, y, 8 * k, 6 * k, 12)
        out += [('w', P, IRONC, 0.85, L), ('s', ell(x, y, 8 * k, 6 * k), 1.6, 0.9, L + 1)]
        if t - ti < 0.5:
            d = (t - ti) / 0.5
            out.append(('s', np.array([(x - 10 - 8 * d, y - 2 - 6 * d), (x - 16 - 8 * d, y - 6 - 8 * d)]), 1.2, 0.6 * (1 - d), L + 1))
            out.append(('s', np.array([(x + 10 + 8 * d, y - 2 - 6 * d), (x + 16 + 8 * d, y - 6 - 8 * d)]), 1.2, 0.6 * (1 - d), L + 1))
    return out


M16X = 960


def d_village(u, S):
    out = []
    tk, td, ts = S.L(T('knew')), S.L(T('doors')), S.L(T('stones'))
    # villagers in the doorways, until the doors shut one after another
    for j, (hx, _) in enumerate(HOUSES):
        tj = td + 0.25 * j
        if u < tj:
            f = 1 if u < tk else (1 if hx < M16X else -1)
            out += shape_person(hx, STREET_Y - 4, 0.86, f, col=(186, 172, 160) if j % 2 else (170, 160, 176), L=20)
        else:
            k = ss((u - tj) / 0.25)
            out.append(('w', door_poly(hx), (70, 58, 54), 0.85 * k, 26))
            out.append(('s', door_poly(hx)[:4], 2.2, 1.0, 27))
    tstop = tk - 0.2
    if u < tstop:
        x = -120 + (M16X + 120) * min(1, u / max(0.1, tstop))
        out += buddha_walk(u, x, STREET_Y + 120, 0.9, 1, layer=60, monk_a=True)
    else:
        bow = 0.1 * ss((u - tstop) / 0.6)
        crack = 0.0
        hit = ts + 0.16 * 5 + 0.1
        if u > hit:
            crack = min(1, (u - hit) / 0.4)
        out += monk_a_stand(u, M16X, STREET_Y + 120, 0.9, 1, layer=60, bow=bow, crack=crack)
    if u > ts:
        out += stones_items(M16X, u, ts + 0.2)
    return out


S16 = scene('village', start_v=V('village') - 0.4, build=b_street_v(), dyn=d_village, seed=16, speed=4200, cam=(1.22, 960, 740))


# ================================================================== the tree (shots 17, 18)
SEAT_X, SEAT_Y = 1340, 812


def b_tree(pre=False):
    def b(sk, S):
        i0 = len(sk.items)
        sk.on(0)
        sk.at(0.0)
        for k in range(5):     # the evening light, low on the paper, fading upward
            yt = 380 + 90 * k
            sk.wash(np.array([(-600, yt), (2500, yt), (2500, 1500), (-600, 1500)]), EVEG, 0.07)
        sk.add(smooth((-600, 860), (960, 856), (2500, 860)), w=2.2, dur=0.5)
        sk.wash(np.array([(-600, 860), (2500, 860), (2500, 1500), (-600, 1500)]), (196, 176, 120), 0.25)
        tufts(sk, -200, 2200, 862, 40)
        sk.on(10)
        S_ = np.array([(SEAT_X - 110, 860), (SEAT_X - 100, SEAT_Y), (SEAT_X + 100, SEAT_Y - 6), (SEAT_X + 116, 860)])
        sk.occ(S_)
        sk.add(np.vstack([S_, S_[:1]]), w=2.6, dur=0.5)
        sk.wash(S_, (168, 160, 150), 0.5)
        sk.on(4)
        big_tree(sk, SEAT_X + 260, 862, h=640, col=LGREEN)
        if pre:
            sk.items[i0:] = [it[:-2] + (-50.0, it[-1]) for it in sk.items[i0:]]
    return b


def buddha_seated(u, x, y, s, f=-1, layer=60, t_rev=None):
    fig = seated(col=SAFR, col2=(214, 120, 48), skin=A.SKIN_B, head=None, beard=None, eyes='down', mouth='flat', arm='lap',
                 who='tanzan')
    return dynfig(u, t_rev, fig, x, y, layer=layer, seed=71, s=s, f=f)


def d_return(u, S):
    out = []
    out += buddha_seated(u, SEAT_X - 10, SEAT_Y + 2, 0.92, -1, layer=40, t_rev=0.6)
    out += bowl_dyn(SEAT_X - 150, 862 - 2, 0.9, L=36)
    th, tf = S.L(T('hurt')), S.L(T('forgive'))
    tstop = th + 3.2
    if u < tstop:
        x = 160 + (840 - 160) * (u / tstop)
        st, lift, bob = gait(u, B_PERIOD * 1.2, 0.4)
        fig = A.bandit(stride=st, lift=lift, arm='bowl', monk=True, eyes='down')
        for k in range(6):
            xx = -40 + k * 15
            fig.s(seg((xx, -72), (xx + 5, -58 - 7 * (k % 2))), w=1.6, a=0.8, lo=1)
        out += dynfig(u, None, fig, x, 866 + bob, layer=60, seed=73, s=0.92, f=1, bow=0.1)
        hx, hy = ARM_HANDS['bowl']
        out += bowl_dyn(x + (hx + 8) * 0.92, 866 + bob + (hy - 6) * 1.06 * 0.92, 0.92, L=68, apart=26 * 0.92)
    else:
        out += monk_a_stand(u, 840, 866, 0.92, 1, layer=60, bow=0.12, ragged=True, apart=26.0,
                            mouth=mouth_at(u, 'flat', [(tf, S.L(T('forgive_e')))]))
    return out


S17 = scene('return', start_v=V('hurt') - 0.4, build=b_tree(), dyn=d_return, seed=17, speed=4200)
S17._cam = camk([(0.0, (1.0, 1060, 540)), (S17.L(T('forgive_e')) + 0.6, (1.12, 1060, 580))])


def d_bear(u, S):
    out = []
    tb, ti, tn = S.L(T('bear')), S.L(T('inforest')), S.L(T('nowstop'))
    ax, bx = 880, 1090
    join = ss((u - tb - 0.4) / 1.4)
    if u < tb:
        out += buddha_seated(u, SEAT_X - 10, SEAT_Y + 2, 0.92, -1, layer=40)
    else:
        out += dynfig(u, None, A.buddha(arm='bowl', bowl=False, eyes='down',
                                        mouth=mouth_at(u, 'flat', [(tb, S.L(T('nowstop_e')))])), bx, 866, layer=50, seed=71, s=0.92, f=-1)
    lift = 0.12 - 0.2 * ss((u - ti) / 0.8)
    out += monk_a_stand(u, ax, 866, 0.95, 1, layer=60, bow=0.12 * (1 - ss((u - ti) / 0.8)), tilt=0.0, ragged=True, bowl=False)
    hx, hy = ARM_HANDS['bowl']
    bxp = ax + (hx + 8) * 0.95
    out += bowl_dyn(bxp + 20 * join, 866 + (hy - 6) * 1.06 * 0.95, 0.95, L=68, apart=26 * 0.95 * (1 - join),
                    crack=1.0 if join > 0.99 else 0.0)
    return out


S18 = scene('bear', start_v=V('bear') - 0.4, build=b_tree(pre=True), dyn=d_bear, seed=17, speed=99999)
S18._cam = camk([(0.0, (1.5, 1000, 640)), (S18.L(T('nowstop_e')) + 2.0, (1.56, 1000, 650))])
S18.texts = [card('Now stop running away.', S18.L(T('nowstop')), size=88, x=960, y=258, dur=1.2)]


# ================================================================== S19 back to the same village; a door opens a hand's width
def d_again(u, S):
    out = stones_items(M16X, 99.0, 0.0)
    tn, td = S.L(T('next')), S.L(T('didnot'))
    hx3 = HOUSES[2][0]
    tstop = S.L(T('didnot_e'))
    x_end = hx3 - 70
    if u < tstop:
        x = -120 + (x_end + 120) * min(1, u / tstop)
        out += buddha_walk(u, x, STREET_Y + 120, 0.9, 1, layer=60, monk_a=True)
    else:
        out += monk_a_stand(u, x_end, STREET_Y + 120, 0.9, 1, layer=60, crack=1.0, mend=True)
    to = tstop + 0.7
    if u > to:
        k = ss((u - to) / 1.2)
        w = 16 * k
        D = np.array([(hx3 + DOOR_W / 2 - w, STREET_Y), (hx3 + DOOR_W / 2 - w, STREET_Y - DOOR_H), (hx3 + DOOR_W / 2, STREET_Y - DOOR_H),
                      (hx3 + DOOR_W / 2, STREET_Y)])
        out += [('f', D, 1.0, 30), ('w', D, (250, 200, 110), 0.95, 30)]
        out.append(('w', np.array([(hx3 + DOOR_W / 2 - w, STREET_Y), (hx3 + DOOR_W / 2, STREET_Y), (hx3 + DOOR_W / 2 + 60, STREET_Y + 90),
                                   (hx3 + DOOR_W / 2 - w - 30, STREET_Y + 90)]), (250, 210, 130), 0.35 * k, 29))
    return out


S19 = scene('again', start_v=V('next') - 0.4, build=b_street_v(pre=True, dark=True), dyn=d_again, seed=16, speed=99999)
S19._cam = camk([(0.0, (1.22, 960, 740)), (S19.L(T('didnot_e')) + 0.6, (1.22, 960, 740)), (S19.L(T('didnot_e')) + 2.4, (1.34, 1060, 740))])


# ================================================================== S20 the road alive again; the sword under the grass
def d_alive(u, S):
    out = []
    ts = S.L(T('stay'))
    if u > ts - 0.5:
        for j in range(2):
            x = 300 + 70 * (u - ts + 0.5) - 140 * j
            out += shape_person(x, GROUND_Y + 40 - 6 * j, 0.85, 1, bundle=True, col=(186, 160, 130) if j else (170, 150, 168), L=40 + 4 * j)
    out += buddha_walk(u, 1570 + 22 * u, GROUND_Y + 18, 0.42, 1, layer=30, monk_a=True)
    return out


S20 = scene('alive', start_v=V('moment') - 0.4, build=b_deep(light=True, sword=True, pre=True), dyn=d_alive, seed=20, speed=99999)
S20._cam = camk([(0.0, (1.7, 960, 880)), (S20.L(T('stay')) - 0.3, (1.6, 960, 860)), (S20.L(T('stay_e')) + 1.5, (1.0, 960, 540))])


# ================================================================== S21 end card
S21 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=24)
S21.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S21.L(T('subscribe')) + 0.55, dur=1.0)]

SCENES.sort(key=lambda s: s.start)
