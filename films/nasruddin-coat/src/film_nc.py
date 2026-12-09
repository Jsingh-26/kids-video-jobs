"""Wisdom Tales: "Eat, My Coat!" (a tale of Nasreddin Hodja). 16:9, 24 fps, pen line + soft wash. Machinery from the
earlier Wisdom Tales; Nasruddin, the host, the servant and the guests in figs_nc.py."""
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
    """a figure built fresh at scene time u, fully drawn; with t_rev it appears at t_rev in a quick 0.35 s fade
    (an ink-in stroke by stroke showed blank white heads and bodies for a second: Gemini round 1, Short 2 0:09)"""
    if t_rev is not None:
        if u < t_rev:
            return []
        alpha *= min(1.0, (u - t_rev) / 0.35)
    sk = Sketch(seed, speed=speed)
    sk.on(layer)
    sk.at(-100)
    place(sk, fig, x, y, **kw)
    items = at_time(sk.items, 1e9)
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
# "Eat, My Coat!" (Wisdom Tales). Everything above this line is the shared machinery of the earlier Wisdom Tales films.
# Shot numbers follow /mnt/project-files/wisdom-tales/nasruddin-coat/story-plan.md section 5.
# ##################################################################################################################
import figs_nc as M
from figs_nc import (standing, seated, bowl_items, spoon_items, coat_on_cushion, hoe_items, arm, round_beard, INDIGO,
                     FUR, SAFFG, LANT, SAGE, SOUP, DIMG, DUSTB, DUSTP, SHIRT)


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


def sky_band(sk, x0, x1, y0, y1, col, a, n=5, dur=0.6):
    """a soft horizontal band of wash, strongest at y1 (layered strips so its top edge melts)"""
    for k in range(n):
        ya = y0 + (y1 - y0) * k / n
        sk.wash(rect(x0, ya, x1, y1), col, a / n, dur=dur)


def hp(u, keys):
    """a hand path: keys [(t, (x, y))] eased"""
    return env(u, keys)


def fig(u, F, x, y, f=1, s=1.0, layer=30, seed=7, bow=0.0, tilt=0.0, sit=False, t_rev=None, speed=2600):
    kw = dict(s=s, f=f, bow=bow, tilt=tilt)
    if sit:
        kw.update(waist=-80, pivot=(8, -80), neck=(14, -206))
    return dynfig(u, t_rev, F, x, y, layer=layer, seed=seed, speed=speed, **kw)


def walker(u, who, x, y, f=1, period=1.05, amp=0.7, layer=30, seed=7, s=1.0, **kw):
    st, lift, bob = gait(u, period, amp)
    return fig(u, standing(who, stride=st, lift=lift, **kw), x, y + bob * s, f=f, s=s, layer=layer, seed=seed)


def sc_at(name):
    for s_ in SCENES:
        if s_.name == name:
            return s_


# ================================================================== location A: the feast hall (one wide side view)
FY = 760                  # the floor line
SEAT = 744                # where people behind the table sit
TB0, TB1, CLB = 628, 642, 756   # table top back edge, front edge, the cloth's lower edge
TX0, TX1 = 720, 3660      # the table's two ends
DOOR = (130, 330)         # the doorway
DTOP = 330
STOOL = 600               # the low stool by the door
STOOL_TOP = FY - 48
SERV_X = 380              # the servant's place inside the door
G_X = [980, 1320, 2300, 3120]     # the four guests
G_F = [1, -1, 1, 1]
N_SEAT = 3380             # the empty cushion at the host's right hand
H_X = 3800                # the host's cushion
LANTS = [(700, 0.35), (1500, 0.6), (2400, 0.85), (3300, 1.0)]
BOWL_N = (3520, 612)      # the best soup, in front of Nasruddin's cushion
BOWL_H = (3630, 612)      # the host's own bowl
BOWL_G = {1: (1200, 612), 2: (2440, 612), 3: (3250, 612)}


def hall_rope_y(x):
    return 140 + 30 * abs(math.sin((x - 300) / 800 * math.pi))


def b_hall(timing=None, speed=40000, stool=True):
    """the whole hall, fully drawn (timing None) or drawn group by group: timing {group: start}; groups not listed are
    drawn before the shot starts. Left groups: floorL wallL door stool tableL lantL. Right: floorR tableR lantR dishes
    hang hostseat cushions."""
    tm = timing or {}

    def at(sk, g):
        sk.at(tm.get(g, -50.0))
        return g in tm

    def build(sk, S):
        sk.speed = speed
        # ---- the back wall's light: plain warm grey at the door end, lantern gold at the host's end
        sk.on(0)
        at(sk, 'wallL')
        for k_ in range(4):
            sk.wash(rect(-400, 60, 1100 + 260 * k_, FY), DIMG, 0.14, dur=0.6)
        at(sk, 'hang')
        soft_wash(sk, 1900, 4500, 60, FY, (246, 222, 160), 0.45, n=4, ramp=900)
        # ---- floor
        sk.on(1)
        for g, (a_, b_) in (('floorL', (-400, 1300)), ('floorR', (1300, 4500))):
            timed = at(sk, g)
            sk.add(smooth((a_, FY), ((a_ + b_) / 2, FY + 2), (b_, FY)), w=2.4, dur=0.5 if timed else None)
            sk.wash(rect(a_, FY, b_, 1400), (196, 170, 136), 0.32, dur=0.6)
            for xb in np.arange(a_ + 40, b_, 260.0):
                sk.add(seg((xb, FY + 30), (xb + 110, FY + 30)), w=1.2, a=0.35, dur=0.02, adv=0.2)
        # ceiling beam
        at(sk, 'wallL')
        sk.add(seg((-400, 70), (1300, 70)), w=2.2, a=0.8)
        at(sk, 'lantR')
        sk.add(seg((1300, 70), (4500, 70)), w=2.2, a=0.8)
        # ---- the doorway: an arch, the door standing open against the wall, evening street through it
        sk.on(3)
        at(sk, 'door')
        d0, d1 = DOOR
        P = np.vstack([[(d0, FY)], [(d0, DTOP + 100)], arc((d0 + d1) / 2, DTOP + 100, (d1 - d0) / 2, 100, 180, 360, 24),
                       [(d1, DTOP + 100)], [(d1, FY)]])
        sk.wash(P, (150, 170, 200), 0.6, dur=0.5)
        sk.wash(rect(d0, FY - 60, d1, FY), (200, 170, 130), 0.5, dur=0.3)
        sk.add(P, w=2.8, dur=0.5)
        sk.add(np.vstack([[(d0 - 16, FY)], [(d0 - 16, DTOP + 100)], arc((d0 + d1) / 2, DTOP + 100, (d1 - d0) / 2 + 16, 116, 180, 360, 24),
                          [(d1 + 16, DTOP + 100)], [(d1 + 16, FY)]]), w=1.6, a=0.7, dur=0.3)
        leaf = np.array([(d0 - 30, FY - 6), (d0 - 30, DTOP + 70), (d0 - 96, DTOP + 96), (d0 - 96, FY + 6)])
        sk.add(np.vstack([leaf, leaf[:1]]), w=2.2, dur=0.3)
        sk.occ(leaf, dur=0.01)
        sk.wash(leaf, (150, 112, 80), 0.55, dur=0.3)
        for k in range(3):
            sk.add(seg((d0 - 40 - 18 * k, DTOP + 80 + 7 * k), (d0 - 40 - 18 * k, FY - 2)), w=1.1, a=0.5, dur=0.02, adv=0.3)
        # through the door: a strip of the evening street (ground line, one far house)
        sk.add(seg((d0 + 2, FY - 70), (d1 - 2, FY - 74)), w=1.4, a=0.6, dur=0.1)
        sk.add(np.array([(d0 + 30, FY - 72), (d0 + 30, FY - 190), (d0 + 130, FY - 190), (d0 + 130, FY - 74)]), w=1.3, a=0.5, dur=0.1)
        # ---- the stool by the door (the seat is drawn before anyone sits on it)
        if stool:
            sk.on(8)
            at(sk, 'stool')
            x = STOOL
            top = rect(x - 48, STOOL_TOP - 8, x + 48, STOOL_TOP + 6)
            sk.add(np.vstack([top, top[:1]]), w=2.4, dur=0.2)
            sk.occ(top, dur=0.01)
            sk.wash(top, (176, 140, 100), 0.6, dur=0.3)
            for dx in (-38, 38):
                L_ = rect(x + dx - 6, STOOL_TOP + 6, x + dx + 6, FY)
                sk.add(np.vstack([L_, L_[:1]]), w=2.0, dur=0.1)
                sk.occ(L_, dur=0.01)
                sk.wash(L_, (176, 140, 100), 0.6, dur=0.2)
        # ---- the long low table: one long top line, the cloth, short legs (layer 40: in front of the seated guests)
        sk.on(40)
        for g, (a_, b_) in (('tableL', (TX0, 1300)), ('tableR', (1300, TX1))):
            timed = at(sk, g)
            top = rect(a_, TB0, b_, CLB)
            sk.occ(top, dur=0.01)
            sk.wash(rect(a_, TB0, b_, TB1), (238, 232, 220), 0.5, dur=0.4)
            sk.wash(rect(a_, TB1, b_, CLB), (250, 248, 240), 0.35, dur=0.4)
            sk.add(seg((a_, TB0), (b_, TB0)), w=2.0, a=0.8, dur=0.5 if timed else None)
            sk.add(seg((a_, TB1), (b_, TB1)), w=2.8, dur=0.5 if timed else None)
            wv = np.array([(x, CLB - 4 + 5 * math.sin((x - a_) / 40)) for x in np.arange(a_, b_ + 1, 10.0)])
            sk.add(wv, w=2.2, dur=0.5 if timed else None)
            for xb in np.arange(a_ + 90, b_ - 40, 180.0):
                sk.add(smooth((xb, TB1 + 6), (xb + 5, (TB1 + CLB) / 2), (xb + 2, CLB - 8)), w=1.1, a=0.4, dur=0.02, adv=0.2)
            for xl in ():
                L_ = rect(xl - 10, CLB, xl + 10, FY - 2)
                sk.add(np.vstack([L_, L_[:1]]), w=2.0, dur=0.1)
                sk.occ(L_, dur=0.01)
                sk.wash(L_, (150, 112, 80), 0.55, dur=0.2)
        sk.add(seg((TX0, TB0), (TX0, CLB)), w=2.4, dur=0.1)
        sk.add(seg((TX1, TB0), (TX1, CLB)), w=2.4, dur=0.1)
        # ---- the cushions along the far side (seen under the low table) and the host's wide cushion with a bolster
        sk.on(12)
        at(sk, 'cushions')
        for x in G_X + [N_SEAT]:
            C = ellpoly(x + 30, SEAT + 6, 104, 14, 30)
            sk.add(np.vstack([C, C[:1]]), w=1.8, dur=0.1)
            sk.wash(C, (196, 120, 96) if x > 2000 else (170, 150, 130), 0.5, dur=0.2)
        at(sk, 'hostseat')
        C = smooth((H_X - 140, FY - 4), (H_X - 150, FY - 28), (H_X - 100, FY - 36), (H_X + 100, FY - 38), (H_X + 150, FY - 26),
                   (H_X + 140, FY - 2))
        sk.add(C, w=2.4, dur=0.3)
        sk.wash(C, (200, 70, 70), 0.5, dur=0.3)
        for k in range(4):
            sk.add(seg((H_X - 110 + 70 * k, FY - 30), (H_X - 100 + 70 * k, FY - 6)), w=1.0, a=0.5, dur=0.02)
        B = smooth((H_X + 110, FY - 30), (H_X + 104, FY - 100), (H_X + 130, FY - 126), (H_X + 196, FY - 122), (H_X + 214, FY - 90),
                   (H_X + 212, FY - 30))
        sk.add(B, w=2.4, dur=0.3)
        sk.wash(B, (200, 90, 70), 0.55, dur=0.3)
        for k in range(3):
            sk.add(seg((H_X + 126 + 28 * k, FY - 110), (H_X + 130 + 28 * k, FY - 36)), w=1.1, a=0.5, dur=0.02)
        # ---- the patterned wall hanging behind the host's end
        sk.on(2)
        at(sk, 'hang')
        hx0, hx1, hy0, hy1 = 3060, 4200, 230, 560
        P = rect(hx0, hy0, hx1, hy1)
        sk.add(np.vstack([P, P[:1]]), w=2.4, dur=0.5)
        sk.wash(P, (200, 90, 70), 0.35, dur=0.6)
        sk.wash(rect(hx0, hy0, hx1, hy0 + 40), (224, 169, 58), 0.6, dur=0.4)
        sk.wash(rect(hx0, hy1 - 40, hx1, hy1), (224, 169, 58), 0.6, dur=0.4)
        for x in np.arange(hx0 + 70, hx1, 140.0):
            D_ = np.array([(x, 330), (x + 40, 395), (x, 460), (x - 40, 395), (x, 330)])
            sk.add(D_, w=1.6, a=0.8, dur=0.05, adv=0.3)
            sk.wash(D_, (60, 90, 140), 0.35, dur=0.2)
        for x in np.arange(hx0 + 10, hx1, 24.0):
            sk.add(seg((x, hy1), (x + 2, hy1 + 16)), w=1.0, a=0.6, dur=0.01, adv=0.1)
        # ---- lanterns on a rope (each lights gold as it is drawn)
        sk.on(5)
        for g, (a_, b_) in (('lantL', (300, 1300)), ('lantR', (1300, 3900))):
            timed = at(sk, g)
            xs = np.arange(a_, b_ + 1, 20.0)
            sk.add(np.array([(x, hall_rope_y(x)) for x in xs]), w=1.6, a=0.8, dur=0.5 if timed else None)
            for (lx, lv) in LANTS:
                if a_ <= lx < b_:
                    ly = hall_rope_y(lx)
                    sk.add(seg((lx, ly), (lx, ly + 40)), w=1.4, dur=0.05)
                    body = smooth((lx - 22, ly + 52), (lx - 28, ly + 90), (lx - 20, ly + 126), (lx + 20, ly + 126),
                                  (lx + 28, ly + 90), (lx + 22, ly + 52), (lx - 22, ly + 52))
                    sk.add(body, w=2.2, dur=0.2)
                    sk.add(poly((lx - 26, ly + 52), (lx, ly + 38), (lx + 26, ly + 52)), w=2.0, dur=0.08)
                    sk.add(seg((lx - 16, ly + 130), (lx + 16, ly + 130)), w=2.0, dur=0.05)
                    for dx in (-10, 0, 10):
                        sk.add(seg((lx + dx, ly + 56), (lx + dx * 1.2, ly + 122)), w=1.0, a=0.5, dur=0.02)
                    sk.wash(body, LANT, 0.5 + 0.45 * lv, dur=0.5)
                    sk.wash(ellpoly(lx, ly + 90, 70 + 60 * lv, 60 + 50 * lv), LANT, 0.18 * lv, dur=0.8)
        # ---- dishes on the table, from the right end (plenty) to the left end (bare cloth)
        sk.on(44)
        at(sk, 'dishes')
        # covered tureen
        x, y = 2900, TB0 + 6
        P = np.vstack([smooth((x - 60, y), (x - 66, y - 40), (x - 40, y - 64), (x + 40, y - 64), (x + 66, y - 40), (x + 60, y)),
                       [(x - 60, y)]])
        sk.occ(P, dur=0.01)
        sk.add(P, w=2.4, dur=0.2)
        sk.wash(P, (236, 220, 190), 0.6, dur=0.3)
        L_ = np.vstack([smooth((x - 50, y - 62), (x - 30, y - 96), (x + 30, y - 96), (x + 50, y - 62)), [(x - 50, y - 62)]])
        sk.occ(L_, dur=0.01)
        sk.add(L_, w=2.2, dur=0.15)
        sk.wash(L_, (226, 169, 58), 0.5, dur=0.3)
        sk.add(ell(x, y - 104, 9, 8), w=2.0, dur=0.05)
        # a tall stack of flat bread
        x = 2730
        for k in range(6):
            E = ellpoly(x, TB0 + 2 - 12 * k, 52, 9, 24)
            sk.occ(E, dur=0.01)
            sk.add(np.vstack([E, E[:1]]), w=1.8, dur=0.05)
            sk.wash(E, (214, 168, 100), 0.7, dur=0.2)
        # a bowl of fruit
        x = 2140
        F_ = np.vstack([arc(x, TB0 - 10, 60, 30, 0, 180, 20)])
        for (fx, fy, fc) in ((x - 30, TB0 - 26, (226, 120, 60)), (x + 2, TB0 - 36, (150, 170, 80)), (x + 30, TB0 - 24, (210, 70, 70)),
                             (x - 10, TB0 - 50, (230, 190, 70))):
            sk.occ(ellpoly(fx, fy, 22, 20), dur=0.01)
            sk.add(ell(fx, fy, 22, 20), w=1.8, dur=0.05)
            sk.wash(ellpoly(fx, fy, 21, 19), fc, 0.7, dur=0.2)
        sk.occ(np.vstack([F_, [(x - 60, TB0 - 10)]]), dur=0.01)
        sk.add(np.vstack([[(x - 60, TB0 - 10), (x + 60, TB0 - 10)], F_[::-1]]), w=2.2, dur=0.1)
        sk.wash(np.vstack([F_, [(x - 60, TB0 - 10)]]), (196, 160, 110), 0.6, dur=0.2)
        # a dish of rice
        x = 2590
        R_ = np.vstack([arc(x, TB0 - 8, 64, 26, 180, 360, 24)])
        sk.add(R_, w=2.0, dur=0.1)
        sk.wash(R_, (250, 246, 234), 0.8, dur=0.2)
        sk.add(np.array([(x - 72, TB0 - 6), (x + 72, TB0 - 6), (x + 60, TB0 + 6), (x - 60, TB0 + 6), (x - 72, TB0 - 6)]), w=2.0, dur=0.1)
        sk.wash(rect(x - 70, TB0 - 6, x + 70, TB0 + 6), (90, 120, 150), 0.6, dur=0.2)
        # a few dishes in the middle
        for (x, r) in ((1960, 34), (1820, 26), (1680, 30)):
            sk.add(np.array([(x - r, TB0 - 2), (x + r, TB0 - 2), (x + r * 0.7, TB0 + 6), (x - r * 0.7, TB0 + 6), (x - r, TB0 - 2)]),
                   w=1.8, dur=0.05)
            sk.wash(ellpoly(x, TB0 - 4, r * 0.8, 6), (200, 150, 90), 0.6, dur=0.2)
    return build


def hall_post(warm=1.0):
    def p(out, u, cam, S=None):
        g = [(lx, hall_rope_y(lx) + 90, (150 + 180 * lv) * (0.5 + 0.5 * warm)) for lx, lv in LANTS if lv > 0.5]
        out = tint(out, 0.05, (210, 200, 190), glows=g, cam=cam)
        return out
    return p


def hall_scene(name, start, timing=None, dyn=None, cam=None, seed=7, speed=99999, warm=1.0):
    S_ = scene(name, start_v=start, build=b_hall(timing, speed=speed if timing else 40000), dyn=dyn, seed=seed,
               speed=speed)
    if cam is not None:
        S_._cam = cam
    S_.post = hall_post(warm)
    return S_


# ------------------------------------------------------------------ people in the hall
def guest(u, i, near=None, far=None, eyes='open', mouth='flat', brow='soft', tilt=0.0, bow=0.0, hflip=False, t_rev=None):
    return fig(u, seated('guest', guest=i, near=near, far=far, eyes=eyes, mouth=mouth, brow=brow, hflip=hflip), G_X[i],
               SEAT, f=G_F[i], layer=24 + i, seed=40 + i, bow=bow, tilt=tilt, sit=True, t_rev=t_rev, speed=6000)


def guests(u, skip=(), heads=None, eyes=None, frozen=False, laugh=None, t_rev=None, nod=None):
    """the four guests at the table; heads[i]: tilt; frozen: spoons stopped on the way up, eyes wide;
    laugh[i]: 0..1 unfreeze into a laugh; nod[i]: nod time"""
    out = []
    for i in range(4):
        if i in skip:
            continue
        tl = heads[i] if heads else 0.0
        if nod and nod[i] is not None and nod[i] < u < nod[i] + 0.8:
            tl += 0.18 * math.sin(math.pi * (u - nod[i]) / 0.8)
        kw = {}
        if frozen:
            hy = [-170, -200, -150, -186][i]
            kw = dict(near=(70, hy), eyes='wide', brow='up', mouth='O' if i in (2, 3) else 'flat')
            if laugh and laugh[i] > 0:
                kw = [dict(near=(40, -196), eyes='happy', mouth='smile'), dict(near=(44, -214), eyes='down', mouth='small'),
                      dict(near=(60, -130), eyes='happy', mouth='laugh'), dict(near=(30, -140), eyes='down', mouth='smile')][i]
        elif eyes:
            kw = dict(eyes=eyes[i])
        out += guest(u, i, tilt=tl, t_rev=t_rev[i] if t_rev else None, **kw)
        if frozen:
            hx, hy = kw.get('near', (64, -112))
            sx = G_X[i] + G_F[i] * (hx + 16)
            if not (laugh and laugh[i] > 0):
                out += spoon_items(sx, SEAT + hy - 6, ang=0.4 if G_F[i] > 0 else math.pi - 0.4, L=34)
    if frozen and not (laugh and laugh[2] > 0):
        pass
    return out


def guest_bowls(u, which=(2, 3), L=44):
    out = []
    for i in which:
        x, y = BOWL_G[i]
        out += bowl_items(x, y, r=30, L=L, steam=0.6, u=u)
    return out


def host_seated(u, near=None, far=None, eyes='open', mouth='flat', brow='soft', blush=0.0, tilt=0.0, bow=0.0, layer=46,
                t_rev=None):
    return fig(u, seated('host', near=near, far=far, eyes=eyes, mouth=mouth, brow=brow, blush=blush), H_X, FY - 30,
               f=-1, layer=layer, seed=21, bow=bow, tilt=tilt, sit=True, t_rev=t_rev, speed=6000)


def nas_cushion(u, who='nas_coat', near=None, far=None, eyes='open', mouth='flat', brow='soft', tilt=0.0, bow=0.0, wet=0.0):
    return fig(u, seated(who, near=near, far=far, eyes=eyes, mouth=mouth, brow=brow, wet=wet), N_SEAT, SEAT, f=1,
               layer=30, seed=11, bow=bow, tilt=tilt, sit=True)


def nas_stool(u, near=(84, -70), far=(76, -74), eyes='open', mouth='flat', brow='soft', tilt=0.0, bow=0.0):
    return fig(u, seated('nas_work', legs='stool', near=near, far=far, eyes=eyes, mouth=mouth, brow=brow), STOOL - 10,
               STOOL_TOP, f=1, layer=30, seed=11, bow=bow, tilt=tilt, sit=True)


def servant_at(u, x, near=None, far=None, f=-1, eyes='open', mouth='flat', brow='soft', bow=0.0, tilt=0.0, hflip=False,
               stride=None, layer=36, t_rev=None):
    if stride is not None:
        st, lift, bob = gait(stride, 0.9, 0.7)
        F_ = standing('servant', stride=st, lift=lift, near=near, far=far, eyes=eyes, mouth=mouth, brow=brow, hflip=hflip)
        return fig(u, F_, x, FY + bob, f=f, layer=layer, seed=31, bow=bow, tilt=tilt)
    F_ = standing('servant', near=near, far=far, eyes=eyes, mouth=mouth, brow=brow, hflip=hflip)
    return fig(u, F_, x, FY, f=f, layer=layer, seed=31, bow=bow, tilt=tilt, t_rev=t_rev, speed=6000)


def table_dressing(u, host_bowl=True, nbowl=None, wet=0.0):
    out = guest_bowls(u)
    if host_bowl:
        out += bowl_items(*BOWL_H, r=34, L=44, steam=0.7, u=u)
    if nbowl:
        out += bowl_items(*BOWL_N, r=40, L=50, steam=nbowl, u=u)
    return out


# ================================================================== S1 the hook: the paper insert, a sleeve in the soup
BIG = 3.2


def b_insert(sk, S):
    sk.speed = 5000
    sk.on(2)
    sk.at(0.0)
    sk.add(smooth((180, 720), (960, 716), (1740, 720)), w=2.6, dur=0.5)
    sk.add(smooth((180, 744), (960, 742), (1740, 744)), w=1.4, a=0.5, dur=0.3)
    sk.wash(rect(180, 720, 1740, 1100), (238, 232, 220), 0.4, dur=0.6)


INS_BOWL = (1400, 600, 170)


def d_insert(u, S):
    out = []
    bx, by, br = INS_BOWL
    k = ss((u - 0.55) / 0.7)
    if u > 0.55:
        out += bowl_items(bx, by, r=br, L=30, soup=u > 1.2, steam=ss((u - 1.4) / 0.5), u=u, k=k)
    tf, tc, tr = S.L(T('fed')), S.L(T('tocoat')), S.L(T('reason'))
    # the sleeve: in from the right on "fed his dinner", the cuff lowers into the soup; lifts a little on "to his coat"
    # (one drip), goes calmly back in on "a very good reason"
    sh = (1900, 320)
    far_ = (2330, 520)
    inn = (bx + 140, 530)
    lift_ = (bx + 160, 470)
    hand = hp(u, [(tf - 0.6, far_), (tf + 0.8, inn), (tc, inn), (tc + 0.5, lift_), (tr + 0.2, lift_), (tr + 0.9, inn)])
    wet = ss((u - tf - 0.8) / 1.2)
    F_ = Fig()
    loc = ((hand[0] - sh[0]) / BIG, (hand[1] - sh[1]) / BIG)
    M.arm(F_, (0, 0), loc, INDIGO, M.SKIN_N, lo=0, wide=True, wet=wet)
    out += dynfig(u, None, F_, sh[0], sh[1], layer=26, seed=3, s=BIG, f=1)
    # the shoulder's edge and the tip of a white beard at the right
    if u > tf - 0.6:
        k = ss((u - tf + 0.6) / 0.8)
        dx = 120 * (1 - k)
        Sh = smooth((1990 + dx, 520), (1900 + dx, 420), (1872 + dx, 300), (1890 + dx, 140), (1960 + dx, 60))
        P = np.vstack([Sh, [(2100, 60), (2100, 520)]])
        out += [('f', P, 1.0, 28), ('w', P, INDIGO, 0.62, 28), ('s', Sh, 3.0, 1.0, 28)]
        Fu = smooth((1950 + dx, 40), (1900 + dx, 90), (1880 + dx, 150), (1906 + dx, 160), (1930 + dx, 110), (1990 + dx, 60))
        out += [('f', Fu, 1.0, 29), ('w', Fu, FUR, 0.95, 29), ('s', Fu, 2.0, 1.0, 29)]
        Bd = smooth((1990 + dx, -20), (1914 + dx, 0), (1890 + dx, 40), (1912 + dx, 76), (1960 + dx, 70), (2010 + dx, 40))
        out += [('f', Bd, 1.0, 30), ('w', Bd, (222, 226, 232), 0.45, 30), ('s', Bd, 2.2, 1.0, 30)]
        for j in range(3):
            out.append(('s', arc(1916 + dx + 18 * j, 40, 10, 14, 20, 160, 10), 1.2, 0.5, 30))
    if tf + 0.8 < u < tf + 1.8:
        out.append(('s', ell(bx, by, br * (0.3 + 0.6 * (u - tf - 0.8)), br * 0.2 * (0.3 + 0.6 * (u - tf - 0.8))), 1.6,
                    1 - (u - tf - 0.8), 21))
    td = tc + 0.6
    if td < u < td + 0.7:      # one orange drip falls back into the bowl
        y = 560 + 260 * ((u - td) / 0.7) ** 2
        if y < by:
            out.append(('w', ellpoly(bx + 160, y - 50, 7, 10), SOUP, 0.95, 30))
            out.append(('s', ell(bx + 160, y - 50, 7, 10), 1.4, 0.9, 30))
    return out


S1 = scene('hook', start_v=V('hook') - 0.9, build=b_insert, dyn=d_insert, seed=3)
S1._cam = camk([(0.0, (1.0, 960, 540)), (S1.L(T('reason_e')) + 2.4, (1.06, 1080, 560))])
_tt = S1.L(GAPS[0][0]) - 0.05
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=110, t0=_tt + 0.1, dur=0.7, knock=True),
            dict(txt='Eat, My Coat!', size=124, bold=True, x=960, y=222, t0=_tt + 0.35, dur=1.1, knock=True)]


# ================================================================== location C: the street at dusk
GS = 734
HDOOR = (2380, 2560)
POLES = (2310, 2630)
PEACH = (245, 198, 160)
SKYB = (175, 195, 218)


def b_street(timing=None, speed=30000):
    tm = timing or {}

    def at(sk, g):
        sk.at(tm.get(g, -50.0))
        return g in tm

    def build(sk, S):
        sk.speed = speed
        sk.on(0)
        at(sk, 'sky')
        sky_band(sk, -600, 3400, -400, GS, SKYB, 0.6)
        sky_band(sk, -600, 3400, 300, GS, PEACH, 0.7)
        sk.on(1)
        timed = at(sk, 'ground')
        sk.wash(rect(-600, GS, 3400, 1500), (204, 178, 140), 0.45, dur=0.6)
        sk.add(smooth((-600, GS), (1400, GS + 3), (3400, GS)), w=2.4, dur=0.6 if timed else None)
        for xb in np.arange(-500, 3300, 230.0):
            sk.add(seg((xb, GS + 40 + 20 * math.sin(xb)), (xb + 70, GS + 40 + 20 * math.sin(xb))), w=1.1, a=0.35, dur=0.02, adv=0.2)
        # three flat-roofed houses and a cypress
        sk.on(2)
        timed = at(sk, 'houses')
        for (x, w_, h) in ((140, 380, 430), (660, 440, 520), (1180, 360, 400)):
            P = np.array([(x - w_ / 2, GS), (x - w_ / 2, GS - h), (x + w_ / 2, GS - h), (x + w_ / 2, GS)])
            sk.add(P, w=2.4, dur=0.4 if timed else None)
            sk.occ(rect(x - w_ / 2, GS - h, x + w_ / 2, GS), dur=0.01)
            sk.wash(rect(x - w_ / 2, GS - h, x + w_ / 2, GS), (232, 210, 176), 0.55, dur=0.5)
            sk.add(seg((x - w_ / 2 - 10, GS - h), (x + w_ / 2 + 10, GS - h)), w=2.6, dur=0.1)
            sk.add(seg((x - w_ / 2 - 6, GS - h + 12), (x + w_ / 2 + 6, GS - h + 12)), w=1.3, a=0.6, dur=0.05)
            for k, wx in enumerate((x - w_ * 0.25, x + w_ * 0.2)):
                Wn = rect(wx - 22, GS - h * 0.72, wx + 22, GS - h * 0.72 + 50)
                sk.add(np.vstack([Wn, Wn[:1]]), w=1.8, dur=0.05)
                sk.wash(Wn, (230, 170, 80) if k else (90, 80, 90), 0.6, dur=0.2)
            sk.add(np.array([(x - 34, GS), (x - 34, GS - 170), (x + 34, GS - 170), (x + 34, GS)]), w=2.0, dur=0.1)
            sk.wash(rect(x - 34, GS - 170, x + 34, GS), (130, 100, 80), 0.5, dur=0.2)
        timed = at(sk, 'cypress')
        x = 1640
        P = smooth((x - 8, GS), (x - 50, GS - 140), (x - 46, GS - 320), (x - 16, GS - 470), (x, GS - 520), (x + 16, GS - 470),
                   (x + 46, GS - 320), (x + 50, GS - 140), (x + 8, GS))
        sk.add(P, w=2.4, dur=0.6 if timed else None)
        sk.occ(P, dur=0.01)
        sk.wash(P, (80, 120, 90), 0.6, dur=0.5)
        for k in range(6):
            sk.add(smooth((x - 30 + 8 * k, GS - 60 - 70 * k), (x - 10 + 6 * k, GS - 100 - 70 * k)), w=1.1, a=0.5, dur=0.02)
        # the host's house: its outside wall, the glowing arched doorway, two lantern poles
        timed = at(sk, 'house')
        w0, w1, wt = 2080, 3400, GS - 420
        sk.add(np.array([(w0, GS), (w0, wt), (w1, wt)]), w=2.6, dur=0.5 if timed else None)
        sk.occ(rect(w0, wt, w1, GS), dur=0.01)
        sk.wash(rect(w0, wt, w1, GS), (236, 214, 178), 0.6, dur=0.5)
        sk.add(seg((w0 - 12, wt), (w1, wt)), w=2.6, dur=0.1)
        d0, d1 = HDOOR
        D_ = np.vstack([[(d0, GS)], [(d0, GS - 230)], arc((d0 + d1) / 2, GS - 230, (d1 - d0) / 2, 70, 180, 360, 20),
                        [(d1, GS - 230)], [(d1, GS)]])
        sk.occ(D_, dur=0.01)
        sk.wash(D_, LANT, 0.95, dur=0.4)
        sk.wash(D_, (246, 200, 110), 0.5, dur=0.4)
        sk.add(D_, w=2.6, dur=0.3)
        for k in range(5):
            sk.add(seg((w0 + 60 + 150 * k, wt + 90 + 50 * (k % 2)), (w0 + 106 + 150 * k, wt + 90 + 50 * (k % 2))), w=1.2, a=0.4,
                   dur=0.01) if not (d0 - 80 < w0 + 60 + 150 * k < d1 + 20) else None
        for px in POLES:
            sk.add(seg((px, GS), (px, GS - 300)), w=2.4, dur=0.15)
            L_ = smooth((px - 16, GS - 300), (px - 20, GS - 330), (px - 12, GS - 356), (px + 12, GS - 356), (px + 20, GS - 330),
                        (px + 16, GS - 300), (px - 16, GS - 300))
            sk.add(L_, w=2.0, dur=0.1)
            sk.wash(L_, LANT, 0.95, dur=0.3)
            sk.wash(ellpoly(px, GS - 330, 90, 80), LANT, 0.22, dur=0.5)
    return build


def street_post(out, u, cam, S=None):
    return tint(out, 0.08, (200, 170, 180), glows=[((HDOOR[0] + HDOOR[1]) / 2, GS - 200, 260), (POLES[0], GS - 330, 120),
                                                    (POLES[1], GS - 330, 120)], cam=cam)


def dust_puffs(u, x0, t_walk, sp, y=GS, period=1.05):
    """two or three dust dots at each step behind the walking feet"""
    out = []
    n = int(t_walk / (period / 2))
    for k in range(max(0, n - 3), n + 1):
        tk = k * period / 2
        age = t_walk - tk
        if 0 <= age < 0.9:
            xk = x0 + sp * tk - 20
            for j in range(3):
                r = 3 + 4 * age
                out.append(('s', ell(xk - 10 * j - 12 * age, y - 6 - 14 * age - 4 * j, r, r * 0.8), 1.2, 0.6 * (1 - age / 0.9), 22))
    return out


# ================================================================== S2 the town at dusk; Nasruddin walks in from his field
def d_town(u, S):
    t0 = 1.2
    sp = 110.0
    x = -120 + sp * max(0.0, u - t0)
    out = []
    if u > t0:
        st, lift, bob = gait(u - t0, 1.05, 0.7)
        F_ = standing('nas_work', stride=st, lift=lift, near=(40, -244), hoe=True, mouth='small')
        out += fig(u, F_, x, GS + bob, f=1, layer=30, seed=11)
        out += dust_puffs(u, -120, u - t0, sp)
    return out


S2 = scene('town', start_v=V('longago') - 0.3,
           build=b_street(dict(sky=0.0, ground=0.1, houses=0.5, cypress=1.4), speed=9000), dyn=d_town, seed=5, speed=9000)
S2._cam = camk([(0.0, (1.0, 860, 470)), (S2.L(T('evening')) + 0.2, (1.0, 1060, 470))])
S2.post = street_post


# ================================================================== S3 the hall, the right two thirds drawn; pan down the table
def d_feast(u, S):
    out = []
    th = 1.7
    out += host_seated(u, near=(110, -112), far=(40, -100), mouth=snap(u, [(0, 'laugh'), (th + 1.6, 'smile')]),
                       eyes='happy', t_rev=th)
    out += guests(u, t_rev=[2.6, 2.4, 2.2, 2.0], eyes=['open', 'open', 'open', 'happy'])
    if u > 1.9:
        out += table_dressing(u)
    return out


S3 = hall_scene('feast', V('evening') - 0.3,
                timing=dict(floorR=0.0, tableR=0.2, lantR=0.4, hang=0.7, cushions=1.0, dishes=1.2, hostseat=1.4),
                dyn=d_feast, speed=12000)
S3._cam = camk([(0.0, (1.0, 3260, 470)), (2.6, (1.0, 3260, 470)), (max(3.4, S3.L(T('came')) - 0.3), (1.0, 2300, 470))])


# ================================================================== S4 at the door: the hoe, the pat, the puff of dust
def d_door(u, S):
    out = []
    t_arr = 1.3
    xs, xe = 1880, 2250
    t_hoe = t_arr + 0.3
    t_pat = t_hoe + 0.9
    t_turb = t_pat + 1.6
    t_go = S.L(T('dusty_e')) + 0.1
    if u < t_arr:
        k = u / t_arr
        x = xs + (xe - xs) * k
        st, lift, bob = gait(u, 1.05, 0.7)
        F_ = standing('nas_work', stride=st, lift=lift, near=(40, -244), hoe=True, mouth='small')
        out += fig(u, F_, x, GS + bob, f=1, layer=30, seed=11)
    elif u < t_go:
        hoe_on = u < t_hoe + 0.3
        if hoe_on:
            near = hp(u, [(t_arr, (40, -244)), (t_hoe + 0.3, (96, -190))])
            F_ = standing('nas_work', near=near, hoe=True, mouth='small')
            out += fig(u, F_, xe, GS, f=1, layer=30, seed=11)
        else:
            # pats one sleeve with the other hand (waist height, elbows down), looks at the puff, waves it away once
            pat = 0.0
            if t_pat < u < t_pat + 0.6:
                pat = abs(math.sin((u - t_pat) / 0.3 * math.pi))
            near = (44, -156 + 10 * pat) if u < t_pat + 0.7 else hp(u, [(t_pat + 0.7, (44, -156)), (t_pat + 1.0, (70, -206)),
                                                                     (t_pat + 1.25, (84, -196)), (t_pat + 1.5, (34, -140))])
            if u > t_turb:
                near = hp(u, [(t_turb, (34, -140)), (t_turb + 0.35, (44, -296)), (t_turb + 0.8, (44, -296)), (t_turb + 1.1, (34, -136))])
            tilt = ease(u, t_pat + 0.5, t_pat + 0.8, 0.0, 0.2) if u < t_pat + 1.4 else ease(u, t_pat + 1.4, t_pat + 1.7, 0.2, 0.0)
            F_ = standing('nas_work', near=near, far=(56, -152), mouth='small', eyes='down' if 0.2 < tilt else 'open')
            out += fig(u, F_, xe, GS, f=1, layer=30, seed=11, tilt=tilt)
            if u > t_pat + 0.25:
                a_ = max(0.0, 1 - (u - t_pat - 0.25) / 2.2)
                r = 26 + 30 * min(1.0, (u - t_pat - 0.25) / 1.0)
                cx, cy = xe + 70 + 30 * min(1, (u - t_pat) / 1.5), GS - 170 - 20 * min(1, (u - t_pat) / 1.5)
                P = cloud_outline([(cx - r * 0.6, cy, r * 0.7), (cx + r * 0.3, cy - r * 0.3, r * 0.8), (cx + r * 0.6, cy + r * 0.2, r * 0.6)], (cx, cy))
                out.append(('w', P, M.DUSTP, 0.8 * a_, 34))
                out.append(('s', P, 1.4, 0.7 * a_, 35))
        out += hoe_items(xe - 150, GS, L=26) if not hoe_on else []
    else:
        k = u - t_go
        st, lift, bob = gait(k, 1.05, 0.7)
        F_ = standing('nas_work', stride=st, lift=lift, mouth='smile')
        out += fig(u, F_, xe + 120 * k, GS + bob, f=1, layer=30, seed=11)
        out += hoe_items(xe - 150, GS, L=26)
    return out


S4 = scene('door', start_v=V('came') - 0.3, build=b_street(), dyn=d_door, seed=5, speed=99999)
S4._cam = camk([(0.0, (1.3, 2280, 500)), (S4.L(T('dusty_e')) + 0.5, (1.36, 2300, 505))])
S4.post = street_post


# ================================================================== S5 the left third: nobody greets him; the stool
LEFT_CAM = (1.45, 660, 560)


def d_nobody(u, S):
    out = []
    tn, ts, tl = S.L(T('nobody')), S.L(T('sleeves')), S.L(T('led'))
    t_in = 1.0
    t_stop = t_in + 1.0
    # Nasruddin steps in from the street, smiling, one hand lifted a little in greeting
    if u < t_stop:
        x = 60 + 160 * max(0.0, (u - t_in) / (t_stop - t_in))
        st, lift, bob = gait(u, 1.05, 0.7) if u > t_in else (0.0, (0.0, 0.0), 0.0)
        out += fig(u, standing('nas_work', stride=st, lift=lift, mouth='smile'), x, FY + bob, f=1, layer=32, seed=11)
    elif u < tl + 0.5:
        greet = hp(u, [(t_stop, (34, -136)), (t_stop + 0.4, (70, -206)), (tn + 1.4, (70, -206)), (tn + 1.9, (34, -136))])
        mouth = 'smile' if u < tn + 1.0 else 'flat'
        out += fig(u, standing('nas_work', near=greet, mouth=mouth, brow='soft' if u < tn + 1.4 else 'arch'), 220, FY,
                   f=1, layer=32, seed=11)
    else:
        # walks to the stool and sits (stool before figure; snap to seated)
        t_sit = tl + 2.0
        if u < t_sit:
            k = (u - tl - 0.5) / 1.5
            x = 220 + (STOOL - 70 - 220) * ss(k)
            st, lift, bob = gait(u, 1.05, 0.6)
            out += fig(u, standing('nas_work', stride=st, lift=lift), x, FY + bob, f=1, layer=32, seed=11)
        else:
            out += nas_stool(u)
    # the servant inside the door with his cloth over his forearm
    tilt = 0.0
    if ts < u < ts + 1.6:
        tilt = ease(u, ts, ts + 0.4, 0.0, 0.42) if u < ts + 0.8 else ease(u, ts + 0.8, ts + 1.2, 0.42, 0.0)
    if u < tl:
        out += servant_at(u, SERV_X + 40, near=(44, -170), f=-1, tilt=tilt, brow='soft' if u < ts + 1.0 else 'flat',
                          eyes='down' if 0.3 < tilt else 'open', t_rev=0.2, layer=28)
    else:
        # one arm out low toward the stool, nearly straight, palm open; no bow
        if u < tl + 2.3:
            out += servant_at(u, SERV_X + 40, near=hp(u, [(tl, (44, -170)), (tl + 0.5, (140, -140))]), f=1, brow='flat', layer=28)
        else:
            out += servant_at(u, SERV_X + 40, near=(44, -170), f=-1, brow='flat', layer=28)
    return out


S5 = hall_scene('nobody', V('nobody') - 0.3, timing=dict(floorL=0.0, wallL=0.0, door=0.15, tableL=0.5, stool=0.7,
                                                         lantL=0.9), dyn=d_nobody, speed=12000)
S5._cam = camk([(0.0, LEFT_CAM)])
S5.post = hall_post(0.4)


# ================================================================== S6 he waited; the bowl stops two seats away
def d_waited(u, S):
    out = []
    tb, tst = S.L(T('bowl')), S.L(T('stopped'))
    t_land = S.L(T('stopped_e'))
    hands_down = t_land + 1.0
    # the bowl slides down the table from the right and is taken by the second guest, in front of herself
    bx0, bx1 = 2000, BOWL_G[1][0]
    if u < tb:
        bx = None
    else:
        bx = bx0 + (bx1 - bx0) * ss((u - tb) / max(0.6, t_land - tb))
    if bx is not None:
        out += bowl_items(bx, BOWL_G[1][1], r=30, L=44, steam=0.8, u=u)
    # his eyes follow it, brow up; both hands come up off his knees, open, ready; stay one beat; go slowly back down
    up = (112, -110)
    kn = (84, -70)
    if u < tb + 0.6:
        nh = kn
    elif u < hands_down:
        nh = hp(u, [(tb + 0.6, kn), (tb + 1.3, up)])
    else:
        nh = hp(u, [(hands_down, up), (hands_down + 1.0, kn)])
    farh = (nh[0] - 8, nh[1] - 2)
    tilt = -0.12 if tb < u < hands_down else 0.0
    brow = 'up' if tb + 0.5 < u < t_land + 0.3 else 'soft'
    eyes = 'look' if tb < u < t_land else 'open'
    out += nas_stool(u, near=nh, far=farh, brow=brow, eyes=eyes, tilt=tilt)
    # the second guest takes it and begins to eat
    if u < t_land - 0.4:
        out += guest(u, 1)
    elif u < t_land + 0.3:
        out += guest(u, 1, near=(150, -120))
    else:
        sp = hp(u, [(t_land + 0.3, (120, -118)), (t_land + 0.8, (60, -196)), (t_land + 1.3, (110, -122)),
                    (t_land + 1.8, (60, -196))])
        out += guest(u, 1, near=sp)
    out += guest(u, 0)
    out += guests(u, skip=(0, 1))
    out += table_dressing(u)
    return out


S6 = hall_scene('waited', V('waited') - 0.3, dyn=d_waited)
S6._cam = camk([(0.0, (1.25, 1060, 520))])


# ================================================================== S7 the dishes and the talk go past; the host never looks
def d_dishes(u, S):
    out = []
    td, tt, tn = S.L(T('dishes')), S.L(T('talk')), S.L(T('never'))
    # the servant carries rice and bread BEHIND him toward the head of the table
    if u > td - 0.4:
        x = min(2860, 300 + 330 * (u - td + 0.4))
        out += servant_at(u, x, near=(104, -184), far=(98, -186), f=1, stride=u if x < 2860 else None, layer=18)
        out += [('w', ellpoly(x + 116, FY - 196, 40, 12), (250, 246, 234), 0.9, 19), ('s', ell(x + 116, FY - 196, 40, 12), 2.0, 1.0, 19)]
    # his head follows them out of reach
    look = ease(u, td, td + 1.2, 0.0, -0.18) if u < tt else ease(u, tt, tt + 0.5, -0.18, 0.0)
    out += nas_stool(u, tilt=look, eyes='look' if td < u < tt else 'open')
    # the two guests nearest him lean toward each other and away from him, talking
    lean = ease(u, tt, tt + 0.5, 0.0, 0.12)
    out += guest(u, 0, bow=lean, mouth='talk' if tt < u and int(u * 5) % 2 else 'smile')
    out += guest(u, 1, bow=lean, mouth='talk' if tt < u and int(u * 4 + 1) % 2 else 'smile')
    out += guests(u, skip=(0, 1), eyes=['open', 'open', 'open', 'happy'])
    out += host_seated(u, near=(110, -112), far=(40, -100), mouth='laugh' if int(u * 3) % 2 else 'smile', eyes='happy', bow=0.06)
    out += table_dressing(u)
    out += bowl_items(*BOWL_G[1], r=30, L=44, steam=0.6, u=u)
    return out


S7 = hall_scene('dishes', V('dishes') - 0.3, dyn=d_dishes)
S7._cam = camk([(0.0, (1.15, 1000, 500)), (S7.L(T('never')), (1.15, 1000, 500)), (S7.L(T('never_e')) + 0.4, (1.15, 3420, 500))])


# ================================================================== S8 he got up quietly, and went home
def d_home(u, S):
    out = []
    tw = S.L(T('wenthome'))
    t_look = 0.05
    t_nod = 0.7
    t_up = 1.45
    if u < t_up:
        tilt = ease(u, t_look, t_look + 0.4, 0.0, 0.3) if u < t_nod else 0.3 + 0.12 * math.sin(min(1.0, (u - t_nod) / 0.5) * math.pi)
        out += nas_stool(u, tilt=tilt, eyes='down')
    else:
        k = u - t_up
        x = STOOL - 60 - 150 * k
        if x > 150:
            st, lift, bob = gait(k, 1.05, 0.6)
            out += fig(u, standing('nas_work', stride=st, lift=lift), x, FY + bob, f=-1, layer=32, seed=11)
    # the empty stool; through the doorway his hoe is lifted from the wall and goes off left
    tg = t_up + 3.0
    if u < tg:
        out += [('s', P, w, a, 3) for (_k, P, w, a, _L) in hoe_items(DOOR[0] + 40, FY - 72, L=3, a=0.6) if _k == 's']
    elif u < tg + 1.0:
        k = (u - tg) / 1.0
        out += [('s', P + np.array([-160 * k, -40 * min(1, k * 3)]), w, a * (1 - k), 3) for (_k, P, w, a, _L) in
                hoe_items(DOOR[0] + 40, FY - 72, L=3, a=0.6) if _k == 's']
    out += guests(u, skip=(2, 3))
    out += bowl_items(*BOWL_G[1], r=30, L=44, steam=0.6, u=u)
    return out


S8 = hall_scene('home', V('sohe') - 0.3, dyn=d_home, warm=0.4)
S8._cam = camk([(0.0, LEFT_CAM)])
S8.post = hall_post(0.4)


# ================================================================== location B: his room (washing; the coat)
RF = 760
PEGS = (1120, 1300, 1480)


def b_room(sk, S):
    sk.speed = 20000
    sk.on(0)
    sk.at(0.0)
    sk.wash(rect(-200, 0, 2200, RF), (228, 214, 190), 0.45, dur=0.6)
    sk.on(1)
    sk.add(smooth((-200, RF), (960, RF + 2), (2200, RF)), w=2.4, dur=0.4)
    sk.wash(rect(-200, RF, 2200, 1400), (190, 160, 124), 0.4, dur=0.5)
    sk.add(seg((-200, 120), (2200, 120)), w=2.0, a=0.8, dur=0.3)
    # window with evening sky
    Wn = rect(330, 240, 560, 450)
    sk.add(np.vstack([Wn, Wn[:1]]), w=2.4, dur=0.3)
    sk.wash(Wn, (176, 190, 214), 0.7, dur=0.3)
    sk.wash(rect(330, 380, 560, 450), (245, 196, 160), 0.7, dur=0.3)
    sk.add(seg((445, 240), (445, 450)), w=1.8, dur=0.1)
    sk.add(seg((316, 462), (574, 462)), w=2.6, dur=0.1)
    # shelf with jug and basin, and the lamp
    sk.add(seg((640, 600), (960, 600)), w=3.0, dur=0.2)
    sk.add(seg((640, 612), (960, 612)), w=1.6, dur=0.1)
    for x in (660, 940):
        sk.add(seg((x, 612), (x, RF)), w=2.2, dur=0.1)
    J = smooth((700, 598), (690, 560), (706, 520), (700, 496), (730, 492), (726, 520), (744, 560), (734, 598))
    sk.add(np.vstack([J, J[:1]]), w=2.2, dur=0.2)
    sk.wash(J, (190, 120, 90), 0.6, dur=0.3)
    B = np.vstack([smooth((800, 570), (812, 596), (880, 598), (892, 570)), [(800, 570)]])
    sk.add(B, w=2.4, dur=0.15)
    sk.wash(B, (150, 170, 190), 0.6, dur=0.3)
    sk.add(ell(846, 570, 46, 8), w=1.8, dur=0.1)
    lx, ly = 600, 588
    Lp = smooth((lx - 26, ly + 10), (lx - 20, ly - 4), (lx + 20, ly - 4), (lx + 32, ly + 4), (lx + 26, ly + 12), (lx - 26, ly + 10))
    sk.add(Lp, w=2.0, dur=0.1)
    sk.wash(Lp, (190, 150, 100), 0.6, dur=0.2)
    sk.add(smooth((lx + 26, ly - 6), (lx + 32, ly - 26), (lx + 28, ly - 40)), w=1.6, dur=0.05)
    sk.wash(ellpoly(lx + 30, ly - 26, 12, 18), LANT, 0.95, dur=0.3)
    sk.wash(ellpoly(lx + 30, ly - 40, 200, 170), LANT, 0.25, dur=0.6)
    # three pegs: the coat on the second, a turban cloth on the third
    for x in PEGS:
        sk.add(seg((x - 6, 300), (x + 10, 290)), w=3.0, dur=0.05)
    tc = smooth((PEGS[2], 300), (PEGS[2] - 30, 360), (PEGS[2] - 20, 450), (PEGS[2] + 26, 456), (PEGS[2] + 30, 360), (PEGS[2], 300))
    sk.add(tc, w=2.0, dur=0.2)
    sk.wash(tc, (236, 230, 216), 0.6, dur=0.3)


def coat_hanging(x, L=20, a=1.0):
    P = smooth((x, 296), (x - 60, 320), (x - 74, 480), (x - 80, 680), (x + 80, 690), (x + 74, 480), (x + 60, 320), (x, 296))
    out = [('f', P, 1.0, L), ('w', P, INDIGO, 0.62 * a, L), ('s', P, 2.6, a, L)]
    for side in (-1, 1):
        S_ = smooth((x + side * 56, 330), (x + side * 92, 420), (x + side * 96, 530), (x + side * 66, 540), (x + side * 60, 420))
        out += [('f', S_, 1.0, L + 1), ('w', S_, INDIGO, 0.62 * a, L + 1), ('s', S_, 2.2, a, L + 1)]
        C = np.array([(x + side * 66, 520), (x + side * 98, 512), (x + side * 100, 540), (x + side * 66, 546)])
        out += [('w', C, FUR, 0.95 * a, L + 2), ('s', np.vstack([C, C[:1]]), 1.6, a, L + 2)]
    band = np.array([(x - 10, 300), (x + 10, 300), (x + 14, 686), (x - 14, 686)])
    out += [('w', band, FUR, 0.95 * a, L + 2), ('s', np.vstack([band, band[:1]]), 1.4, 0.7 * a, L + 2)]
    return out


def cloak_hanging(x, L=20):
    P = smooth((x, 296), (x - 50, 320), (x - 64, 450), (x - 60, 560), (x + 60, 566), (x + 64, 450), (x + 50, 320), (x, 296))
    return [('f', P, 1.0, L), ('w', P, DUSTB, 0.55, L), ('s', P, 2.4, 1.0, L)]


def d_room(u, S):
    out = []
    tp, tl, tf = S.L(T('puton')), S.L(T('longone')), S.L(T('trimmed'))
    if u < tp:
        out += coat_hanging(PEGS[1])
        # at the basin, both hands cupped and raised to his face, elbows down and in; two drips
        k = (u % 1.6) / 1.6
        hh = hp(k, [(0.0, (70, -170)), (0.35, (46, -282)), (0.7, (46, -282)), (1.0, (70, -170))])
        if u > 0.7:
            out += fig(u, standing('nas_work', near=hh, far=(hh[0] + 4, hh[1] + 2), eyes='closed' if 0.3 < k < 0.75 else 'open'),
                       735, RF, f=1, layer=30, seed=11)
        if 0.7 < k < 0.95:
            yy = 560 + 200 * (k - 0.7) / 0.25
            out.append(('w', ellpoly(810, yy - 100, 4, 6), (150, 170, 190), 0.9, 33))
    else:
        out += cloak_hanging(PEGS[0])
        tilt = 0.0
        near = (34, -132)
        if tl - 0.2 < u < tf:
            tilt = ease(u, tl - 0.2, tl + 0.4, 0.0, 0.35)
        if u > tf - 0.2:
            tilt = ease(u, tf - 0.2, tf + 0.2, 0.35 if u < tf else 0.35, 0.0)
            near = hp(u, [(tf, (34, -132)), (tf + 0.4, (30, -236)), (tf + 1.1, (30, -224)), (tf + 1.5, (60, -150)),
                          (tf + 1.8, (34, -132))])
        eyes = 'down' if tilt > 0.2 else 'open'
        mouth = 'small' if u > tf else 'flat'
        brow = 'arch' if u > tf + 1.2 else 'soft'
        out += fig(u, standing('nas_coat', near=near, eyes=eyes, mouth=mouth, brow=brow), 1310, RF, f=1, layer=30,
                   seed=11, tilt=tilt)
    return out


S9 = scene('room', start_v=V('athome') - 0.3, build=b_room, dyn=d_room, seed=9)
S9._cam = camk([(0.0, (1.05, 960, 500)), (S9.L(T('trimmed_e')) + 0.6, (1.45, 1150, 470))])
S9.post = lambda out, u, cam, S=None: tint(out, 0.06, (210, 190, 170))


# ================================================================== S10 back up the street in the coat; the double take
def d_back(u, S):
    out = []
    tt, te = S.L(T('thistime')), S.L(T('endof'))
    sp = 105.0
    x = 520 + sp * u
    st, lift, bob = gait(u, 1.15, 0.6)
    out += fig(u, standing('nas_coat', stride=st, lift=lift, mouth='small'), x, GS + bob, f=1, layer=30, seed=11)
    # the servant in the gold doorway: one look, look away, look back (eyes wide, brows jump), then hurries out bowing
    dx = (HDOOR[0] + HDOOR[1]) / 2
    if u < tt:
        out += fig(u, standing('servant', near=(44, -170)), dx + 20, GS, f=1, layer=28, seed=31)
    elif u < te - 0.1:
        k = u - tt
        if k < 0.35:
            kw = dict(hflip=True)
        elif k < 0.8:
            kw = dict()
        else:
            kw = dict(hflip=True, eyes='wide', brow='up', mouth='O')
        out += fig(u, standing('servant', near=(44, -170), **kw), dx + 20, GS, f=1, layer=28, seed=31)
    else:
        k = u - te + 0.1
        xs = max(520 + 105 * u + 650, dx + 20 - 170 * k)
        st2, lift2, bob2 = gait(k, 0.55, 0.8)
        out += fig(u, standing('servant', stride=st2, lift=lift2, near=(120, -150), eyes='wide', brow='up', mouth='smile'),
                   xs, GS + bob2, f=-1, layer=34, seed=31, bow=0.22)
    return out


S10 = scene('back', start_v=V('walked') - 0.3, build=b_street(), dyn=d_back, seed=5, speed=99999)
S10._cam = camk([(0.0, (0.9, 1570, 500))])
S10.post = street_post


# ================================================================== S11 "Welcome, welcome!" the same framing as shot 5
def d_welcome(u, S):
    out = []
    tb = S.L(T('bowed'))
    out += fig(u, standing('nas_coat', brow=snap(u, [(0, 'soft'), (tb + 0.9, 'arch')]),
                           mouth='flat', eyes='look' if tb + 0.2 < u < tb + 0.8 else 'open'), 200, FY, f=1, layer=32, seed=11,
               tilt=0.16 if tb + 0.2 < u < tb + 0.8 else 0.0)
    bow = ease(u, 0.3, 0.9, 0.0, 0.4) if u < tb + 1.4 else ease(u, tb + 1.4, tb + 2.0, 0.4, 0.4)
    out += servant_at(u, SERV_X + 80, near=hp(u, [(0.3, (44, -170)), (0.9, (100, -118))]), far=(30, -140), f=-1, bow=bow,
                      mouth='smile', eyes='down')
    out += guests(u, skip=(2, 3))
    out += bowl_items(*BOWL_G[1], r=30, L=44, steam=0.6, u=u)
    return out


S11 = hall_scene('welcome', V('welcome') - 0.3, dyn=d_welcome, warm=0.4)
S11._cam = camk([(0.0, LEFT_CAM)])
S11.post = hall_post(0.4)


# ================================================================== S12 the host stands up; leads him the whole length of the table
def d_stood(u, S):
    out = []
    t_up = 0.5
    if u < t_up:
        out += host_seated(u, near=(110, -112), far=(40, -100), eyes='wide', brow='up', mouth='smile')
    else:
        k = u - t_up - 0.6
        if k < 0:
            out += fig(u, standing('host', near=(96, -150), far=(90, -156), mouth='smile', brow='up'), H_X, FY, f=-1, layer=46,
                       seed=21)
        else:
            st, lift, bob = gait(k, 0.75, 0.75)
            out += fig(u, standing('host', stride=st, lift=lift, near=(96, -150), mouth='smile'), H_X - 320 * k, FY + bob,
                       f=-1, layer=46, seed=21)
    out += guests(u, heads=[0, 0, 0, 0.0], eyes=['open', 'open', 'open', 'wide'])
    out += table_dressing(u, host_bowl=True)
    out += bowl_items(*BOWL_G[1], r=30, L=44, steam=0.6, u=u)
    return out


S12 = hall_scene('stood', V('stood') - 0.3, dyn=d_stood)
S12._cam = camk([(0.0, (1.3, 3500, 520))])


def walk_k(u, S):
    t0 = S.L(T('tookarm')) + 0.5
    t1 = min(S.L(T('seated_e')) + 0.6, S.L(T('best')) - 1.0)      # seated with time to spare before the cut
    return t0, t1


def d_lead(u, S):
    out = []
    t_arr = S.L(T('tookarm'))
    t0, t1 = walk_k(u, S)
    xa = 330
    if u < t_arr:
        # the host arrives from the right, briskly, hands open low in welcome
        xh = xa + 120 + 300 * (t_arr - u)
        st, lift, bob = gait(u, 0.75, 0.75)
        out += fig(u, standing('host', stride=st, lift=lift, near=(96, -150), mouth='smile'), xh, FY + bob, f=-1, layer=46, seed=21)
        out += fig(u, standing('nas_coat', brow='arch'), xa, FY, f=1, layer=44, seed=11)
    elif u < t0:
        reach = hp(u, [(t_arr, (96, -150)), (t_arr + 0.4, (118, -196))])
        out += fig(u, standing('host', near=reach, mouth='smile'), xa + 120, FY, f=-1, layer=46, seed=21)
        out += fig(u, standing('nas_coat', brow='arch'), xa, FY, f=1, layer=44, seed=11)
    elif u < t1:
        # they walk together left to right, past the stool, the bare cloth, the guests, into the gold
        k = ss((u - t0) / (t1 - t0))
        xn = xa + (N_SEAT - 40 - xa) * k
        per = 0.8
        st, lift, bob = gait(u - t0, per, 0.7)
        out += fig(u, standing('nas_coat', stride=st, lift=lift, mouth='small'), xn, FY + bob, f=1, layer=44, seed=11)
        st2, lift2, bob2 = gait(u - t0 + 0.2, per, 0.7)
        # the host walks a step ahead (clear of him, no overlap), his far hand back on Nasruddin's upper arm
        out += fig(u, standing('host', stride=st2, lift=lift2, near=(36, -138), far=(-98, -193), mouth='smile'), xn + 135,
                   FY + bob2, f=1, layer=46, seed=21)
    else:
        out += nas_cushion(u, mouth='small')
        out += host_seated(u, near=(110, -112), mouth='smile')
    # a wave of nods as the two pass each guest
    nods = []
    for i in range(4):
        tt = None
        if t0 < t1:
            kx = (G_X[i] - 330) / (N_SEAT - 40 - 330)
            kx = min(0.99, max(0.0, kx))
            # invert ss roughly
            lo_, hi_ = 0.0, 1.0
            for _ in range(20):
                mid = (lo_ + hi_) / 2
                if ss(mid) < kx:
                    lo_ = mid
                else:
                    hi_ = mid
            tt = t0 + (t1 - t0) * lo_ - 0.2
        nods.append(tt)
    heads = [0.0, 0.0, 0.0, 0.0]
    out += guests(u, nod=nods, heads=heads)
    out += table_dressing(u)
    out += bowl_items(*BOWL_G[1], r=30, L=44, steam=0.6, u=u)
    return out


def lead_cam(S):
    t0, t1 = walk_k(0, S)
    xa = 330

    def c(u):
        if u < t0:
            return (1.0, 900, 480)
        k = ss((u - t0) / (t1 - t0))
        xn = xa + (N_SEAT - 40 - xa) * k
        return (1.0, max(900, min(3300, xn + 60)), 480)
    return c


S12b = hall_scene('lead', V('tookarm') - 0.7, dyn=d_lead)
S12b._cam = lead_cam(S12b)


# ================================================================== S13 the best soup; everyone waits (three-shot)
THREE = (1.95, 3470, 500)
TWO = (2.25, 3600, 490)


def d_best(u, S):
    out = []
    te = S.L(T('everyone'))
    t_set = 0.4
    # the servant (standing behind the table's end, facing left) lowers a wide steaming bowl in front of him, then a
    # spoon, and withdraws to the right
    bx, by = BOWL_N
    t_set = 0.3
    sxp = 3650
    hand = hp(u, [(t_set, (130, -230)), (t_set + 1.0, (130, -150))])
    if u < t_set + 1.2:
        out += bowl_items(bx, FY + hand[1] - 8 if u < t_set + 1.0 else by, r=40, L=50, steam=0.9, u=u)
        out += servant_at(u, sxp, near=hand, far=(hand[0] - 8, hand[1] - 2), f=-1, layer=18, bow=0.15)
    else:
        out += bowl_items(bx, by, r=40, L=50, steam=0.9, u=u)
        out += spoon_items(bx - 70, by + 14, ang=0.15, L=52)
        k = u - t_set - 1.2
        if k < 2.5:
            out += servant_at(u, sxp + 200 * k, f=1, stride=u, layer=18)
    # Nasruddin looks at the soup, at his cuff, at the soup
    look = 0.0
    eyes = 'open'
    if u > te + 0.3:
        k = u - te - 0.3
        seq = [(0.0, 0.38), (0.9, 0.12), (1.8, 0.38)]
        look = snap(k, [(a_, b_) for a_, b_ in seq])
        eyes = 'down'
    nh = (70, -110)
    if u > te + 1.1 and u < te + 2.1:      # he lifts the cuff a little to look at it
        nh = (66, -170)
    out += nas_cushion(u, near=nh, far=(60, -116), tilt=look, eyes=eyes)
    # the host and the nearest guest turn to him, smiling, spoons held politely still above their bowls
    turn = ease(u, te, te + 0.5, 0.0, 1.0)
    out += host_seated(u, near=(120, -136), mouth='smile', tilt=-0.05 * turn)
    out += guest(u, 3, near=(120, -134), mouth='smile', tilt=-0.05 * turn)
    out += spoon_items(H_X - 150, SEAT - 144, ang=math.pi - 0.3, L=52)
    out += spoon_items(G_X[3] + 140, SEAT - 142, ang=0.3, L=52)
    out += guests(u, skip=(3,))
    out += table_dressing(u)
    return out


S13 = hall_scene('best', V('best') - 0.3, dyn=d_best)
S13._cam = camk([(0.0, THREE), (S13.L(T('everyone_e')) + 1.5, (2.02, 3480, 500))])


# ================================================================== S14 he lifts his sleeve and dips it into the soup
DIP = (126, -130)
HOLD = (84, -120)


def d_dip(u, S):
    out = []
    tl, td = S.L(T('lifted')), S.L(T('dipped'))
    near = hp(u, [(tl, (70, -110)), (tl + 0.6, (96, -160)), (td, (100, -150)), (td + 0.9, DIP)])
    far = hp(u, [(tl + 0.2, (60, -116)), (tl + 0.8, (90, -150)), (td, (94, -142)), (td + 0.9, (104, -132))])
    wet = ss((u - td - 0.9) / 1.5) * 0.6
    out += nas_cushion(u, near=near, far=far, wet=wet, tilt=0.15)
    if td + 0.9 < u < td + 1.9:
        r = 10 + 30 * (u - td - 0.9)
        out.append(('s', ell(BOWL_N[0], BOWL_N[1], r, r * 0.2), 1.4, 1 - (u - td - 0.9), 51))
    out += host_seated(u, near=(120, -136), mouth='smile', tilt=-0.05)
    out += guest(u, 3, near=(120, -134), mouth='smile', tilt=-0.05)
    out += spoon_items(H_X - 150, SEAT - 144, ang=math.pi - 0.3, L=52)
    out += spoon_items(G_X[3] + 140, SEAT - 142, ang=0.3, L=52)
    out += spoon_items(BOWL_N[0] - 70, BOWL_N[1] + 14, ang=0.15, L=52)
    out += guests(u, skip=(3,))
    out += table_dressing(u, nbowl=0.9)
    return out


S14 = hall_scene('dip', V('lifted') - 0.3, dyn=d_dip)
S14._cam = camk([(0.0, (2.02, 3480, 500))])


# ================================================================== S15 "Eat, my coat. Eat!" card 1
CLOSE_N = (2.4, 3440, 475)


def d_eat(u, S):
    out = []
    t1, t2 = S.L(T('eat1')), S.L(T('eat2'))
    # head bent kindly to his own sleeve, nodding it on; on the second "Eat" a gentle swish
    tilt = 0.3 + (0.1 * math.sin(min(1.0, (u - t1) / 0.6) * math.pi) if u > t1 else 0.0)
    sw = 0.0
    if t2 < u < t2 + 0.8:
        sw = 10 * math.sin((u - t2) / 0.8 * 2 * math.pi)
    near = (DIP[0] + sw, DIP[1])
    out += nas_cushion(u, near=near, far=(104, -132), wet=0.6 + 0.4 * ss((u - t1) / 3.0), tilt=tilt, eyes='down',
                       mouth='talk' if (t1 < u < t1 + 0.8 or t2 < u < t2 + 0.4) and int(u * 6) % 2 else 'flat', brow='kind')
    out += spoon_items(BOWL_N[0] - 70, BOWL_N[1] + 14, ang=0.15, L=52)
    out += host_seated(u, near=(120, -136), mouth='smile', tilt=-0.05)
    out += table_dressing(u, nbowl=0.8)
    return out


S15 = hall_scene('eat', V('eat1') - 0.3, dyn=d_eat)
S15._cam = camk([(0.0, CLOSE_N)])
S15.texts = [card('Eat, my coat. Eat!', S15.L(T('eat2')) + 0.15, size=88, x=960, y=150, dur=1.2)]


# ================================================================== S16 the table frozen; then the host stares
def d_silent(u, S):
    out = []
    out += guests(u, frozen=True)
    out += nas_cushion(u, near=DIP, far=(104, -132), wet=1.0, tilt=0.3, eyes='down', brow='kind')
    out += host_seated(u, near=(120, -136), eyes='wide', brow='up', mouth='O')
    out += spoon_items(H_X - 150, SEAT - 144, ang=math.pi - 0.3, L=52)
    # the servant at the left with a dish, stopped in mid-step; one piece of bread stopped halfway to a mouth
    G = standing('servant', stride=0.6, lift=(0.0, 8.0), near=(104, -184), far=(98, -186), eyes='wide', brow='up', mouth='O')
    out += fig(u, G, 2560, FY, f=1, layer=18, seed=31)
    out += [('w', ellpoly(2676, FY - 196, 40, 12), (250, 246, 234), 0.9, 19), ('s', ell(2676, FY - 196, 40, 12), 2.0, 1.0, 19)]
    bx, by = G_X[2] + 92, SEAT - 156
    out += [('w', ellpoly(bx, by, 22, 8), (214, 168, 100), 0.85, 60), ('s', ell(bx, by, 22, 8), 1.8, 1.0, 60)]
    out += table_dressing(u, nbowl=0.7)
    return out


S16 = hall_scene('silent', V('silent') - 0.3, dyn=d_silent)
S16._cam = camk([(0.0, (1.35, 3000, 500))])


def d_stared(u, S):
    out = []
    tw = S.L(T('what'))
    # the host's eyes wide, brows high, mouth a small O; his spoon tilts and one drop falls back into his bowl
    hand = (120, -136) if u < tw else hp(u, [(tw, (120, -136)), (tw + 0.6, (100, -120))])
    out += host_seated(u, near=hand, far=(90, -150) if u > tw else None, eyes='wide', brow='up', mouth='open' if tw < u < tw + 1.6 and int(u * 6) % 2 else 'O')
    sa = ease(u, 0.2, 0.8, math.pi - 0.3, math.pi + 0.3)
    if u < tw:
        out += spoon_items(H_X - 150, SEAT - 144, ang=sa, L=52)
        if 0.8 < u < 1.3:
            y = SEAT - 140 + 120 * ((u - 0.8) / 0.5) ** 2
            if y < BOWL_H[1]:
                out.append(('w', ellpoly(H_X - 156, y, 5, 7), SOUP, 0.95, 54))
    # Nasruddin goes on calmly swishing
    sw = 8 * math.sin(u * 2.4)
    out += nas_cushion(u, near=(DIP[0] + sw, DIP[1]), far=(104, -132), wet=1.0, tilt=0.3, eyes='down', brow='kind')
    out += table_dressing(u, nbowl=0.7)
    return out


S16b = hall_scene('stared', V('stared') - 0.3, dyn=d_stared)
S16b._cam = camk([(0.0, TWO)])


# ================================================================== S17 "I am feeding your guest"; the arm points down the table
def d_feeding(u, S):
    out = []
    ta = S.L(T('anhour'))
    # he lifts the dripping cuff out of the bowl and holds it up politely between them: this is the guest
    near = hp(u, [(0.2, DIP), (0.9, (96, -176))])
    talk = 'talk' if int(u * 5) % 2 else 'flat'
    if u < ta:
        out += nas_cushion(u, near=near, far=(104, -132), wet=1.0, mouth=talk)
    else:
        # he turns and points down the length of the table to the door (arm nearly straight, a little below the shoulder)
        pt = hp(u, [(ta, (80, -150)), (ta + 0.5, (150, -176))])
        out += fig(u, seated('nas_coat', near=pt, far=(70, -120), wet=1.0, mouth=talk), N_SEAT, SEAT, f=-1, layer=30,
                   seed=11, sit=True)
    if 0.9 < u < 3.0:
        k = (u - 0.9) % 0.7 / 0.7
        out.append(('w', ellpoly(N_SEAT + 128, SEAT - 130 + 60 * k * k, 4, 6), SOUP, 0.9, 54))
    out += host_seated(u, near=(100, -120), eyes='wide', brow='up', mouth='O')
    out += guests(u, frozen=True, skip=())
    out += table_dressing(u, nbowl=0.6)
    return out


S17 = hall_scene('feeding', V('feeding') - 0.3, dyn=d_feeding)
_t17 = S17.L(T('anhour'))
S17._cam = camk([(0.0, TWO), (_t17 + 0.2, TWO), (_t17 + 1.4, (1.3, 3000, 500)), (S17.L(T('noseat')) + 1.2, (1.3, 760, 520)),
                 (S17.L(T('nosoup_e')) + 0.6, (1.3, 700, 520))])


# ================================================================== S18 "Now I have both." card 2
def d_both(u, S):
    out = []
    tb, ti = S.L(T('both')), S.L(T('invited'))
    tm = S.L(T('mustbe'))
    # his open hand takes in the cushion under him and the bowl before him (one small low sweep)
    near = hp(u, [(0.0, (96, -176)), (tb, (96, -150)), (tb + 0.5, (110, -100)), (tb + 1.0, (80, -96))])
    far = hp(u, [(0.0, (-80, -150)), (0.4, (80, -96))])
    if u > tm:
        near = hp(u, [(tm, (110, -150)), (ti - 0.2, DIP)])
        far = hp(u, [(ti - 0.2, (84, -110)), (ti + 0.3, (110, -134)), (ti + 0.55, (114, -124)), (ti + 0.8, (110, -134)),
                     (ti + 1.05, (114, -124)), (ti + 1.3, (94, -112))])
    out += nas_cushion(u, near=near, far=far, wet=1.0, mouth='talk' if u < ti + 0.3 and int(u * 5) % 2 else 'flat')
    out += host_seated(u, near=(100, -120), eyes='wide', brow='up', mouth='O')
    out += table_dressing(u, nbowl=0.6)
    return out


S18 = hall_scene('both', V('both') - 0.3, dyn=d_both)
S18._cam = camk([(0.0, TWO)])
S18.texts = [card('The coat you invited.', S18.L(T('invited_e')) + 0.15, size=84, x=960, y=150, dur=1.3)]


# ================================================================== S19 the host looks at the sleeve, at his own robe
CLOSE_H = (2.45, 3760, 470)


def d_spoke(u, S):
    out = []
    td, to = S.L(T('dripping')), S.L(T('ownrobe'))
    tilt = 0.0
    if u > td:
        tilt = ease(u, td, td + 0.5, 0.0, 0.12)
    if u > to:
        tilt = ease(u, to, to + 0.9, 0.12, 0.5)
    hand = (100, -120)
    brow = 'up'
    if u > to + 0.6:
        hand = hp(u, [(to + 0.6, (100, -120)), (to + 1.3, (36, -186))])
        brow = 'flat' if u < to + 2.2 else 'arch'
    out += host_seated(u, near=hand, eyes='down' if tilt > 0.3 else 'wide', brow=brow, mouth='O' if u < to else 'flat', tilt=tilt)
    out += nas_cushion(u, near=DIP, far=(104, -132), wet=1.0, eyes='down', tilt=0.25)
    if int(u * 10) % 14 == 0:
        pass
    out += table_dressing(u, nbowl=0.6)
    return out


S19 = hall_scene('spoke', V('spoke') - 0.3, dyn=d_spoke)
S19._cam = camk([(0.0, CLOSE_H), (S19.L(T('ownrobe_e')) + 1.0, (2.6, 3770, 460))])


# ================================================================== S20 he laughs, red to the ears; the room unfreezes
def d_laugh(u, S):
    out = []
    tr = S.L(T('red'))
    shake = 0.04 * math.sin(u * 14) if u > 0.3 else 0.0
    blush = ss((u - tr + 0.3) / 1.0)
    out += host_seated(u, near=(40, -110), far=(110, -96), eyes='happy', mouth='laugh', blush=blush, bow=0.05 + shake)
    laugh = [1.0 if u > 1.0 + 0.4 * i else 0.0 for i in (3, 1, 2, 0)]
    out += guests(u, frozen=True, laugh=laugh)
    out += nas_cushion(u, near=DIP, far=(104, -132), wet=1.0, mouth='small' if u > 1.4 else 'flat')
    out += table_dressing(u, nbowl=0.6)
    return out


S20 = hall_scene('laugh', V('laugh') - 0.3, dyn=d_laugh)
S20._cam = camk([(0.0, CLOSE_H), (S20.L(T('red_e')) + 0.8, (1.05, 3000, 470))])


# ================================================================== S21 a second bowl, "for Nasruddin"; the coat sits by itself
COAT_X = 3575
BOWL2 = (3430, 612)


def d_second(u, S):
    out = []
    ts, t1 = S.L(T('second')), S.L(T('thisone'))
    t_off = S.L(T('second_e'))
    # the host lifts one hand to call (above the shoulder, the elbow lower than the hand)
    call = hp(u, [(ts, (60, -130)), (ts + 0.5, (70, -252)), (ts + 1.4, (70, -252)), (ts + 1.9, (100, -130))])
    hand = call if u < t1 else hp(u, [(t1, (100, -130)), (t1 + 0.5, (140, -150))])
    out += host_seated(u, near=hand, far=None, eyes='happy' if u < t1 else 'open',
                       mouth='smile', blush=1.0 - 0.5 * ss((u - ts) / 3.0))
    # the servant comes in from the left with a second steaming bowl
    sx = min(3250, 2850 + 300 * max(0.0, u - ts - 0.6))
    has_bowl = u < t1 + 0.4
    if u > ts + 0.6:
        out += servant_at(u, sx, near=(104, -184) if has_bowl else (40, -140), far=(98, -186) if has_bowl else None, f=1,
                          stride=u if sx < 3249 else None, layer=18,
                          bow=0.0 if has_bowl else ease(u, t1 + 0.4, t1 + 1.0, 0.0, 0.2))
    # the second bowl: carried, then set down by the host with both hands in front of Nasruddin
    b2x, b2y = BOWL2
    if u > ts + 0.6:
        if has_bowl:
            out += bowl_items(sx + 116, FY - 200, r=34, L=19, steam=0.8, u=u)
        else:
            yb = ease(u, t1 + 0.4, t1 + 1.3, FY - 200, b2y)
            xb = ease(u, t1 + 0.4, t1 + 1.3, sx + 116, b2x)
            out += bowl_items(xb, yb, r=34, L=50, steam=0.8, u=u)
    # he slips the coat off (snap at the sentence end) and seats it on the cushion beside him, sleeve in the first bowl
    if u < t_off:
        out += nas_cushion(u, near=DIP, far=(104, -132), wet=1.0, mouth='small')
    else:
        out += coat_on_cushion(COAT_X, SEAT - 10, L=31, sleeve_to=(BOWL_N[0] + 4, BOWL_N[1] - 6))
        near = (90, -150) if u > t1 + 1.3 else (60, -116)
        out += fig(u, seated('nas_shirt', near=near, mouth='small'), N_SEAT, SEAT, f=1, layer=30, seed=11, sit=True)
        if u > t1 + 1.3:
            out += spoon_items(N_SEAT + 106, SEAT - 156, ang=0.6, L=40)
    out += guests(u, frozen=True, laugh=[1, 1, 1, 1])
    out += table_dressing(u, nbowl=0.6)
    return out


S21 = hall_scene('second', V('second') - 0.3, dyn=d_second)
S21._cam = camk([(0.0, (1.7, 3420, 500)), (S21.L(T('fornas_e')) + 1.0, (1.78, 3420, 500))])


# ================================================================== S22 the same pan, the last trip down the table; card 3
def d_same(u, S):
    out = []
    to = S.L(T('onlycoat'))
    out += coat_on_cushion(COAT_X, SEAT - 10, L=31, sleeve_to=(BOWL_N[0] + 4, BOWL_N[1] - 6))
    sp = (90, -150) if int(u / 0.9) % 2 else (100, -128)
    out += fig(u, seated('nas_shirt', near=sp, mouth='small'), N_SEAT, SEAT, f=1, layer=30, seed=11, sit=True)
    out += bowl_items(*BOWL2, r=34, L=50, steam=0.7, u=u)
    hs = (100, -128) if int(u / 1.1) % 2 else (60, -196)
    out += host_seated(u, near=hs, mouth='smile', blush=0.3)
    # guests now pass dishes DOWN the table as well as up
    out += guest(u, 0, near=(150, -128), mouth='smile')
    out += guest(u, 1, near=(150, -128), mouth='smile')
    out += guest(u, 2, near=hp(u, [(0.0, (150, -124)), (1.5, (70, -124)), (3.0, (150, -124))]), mouth='smile')
    out += guest(u, 3, mouth='smile')
    out += bowl_items(1140, 612, r=28, L=44, steam=0.5, u=u)
    out += bowl_items(*BOWL_G[1], r=30, L=44, steam=0.6, u=u)
    out += table_dressing(u, nbowl=0.4)
    # in the hold after "new", the servant, passing behind, stops, looks at the coat, and very seriously sets a piece of
    # bread in front of it too
    tb = S.L(T('onlycoat_e')) + 0.3
    if u > tb - 1.4:
        k = u - (tb - 1.4)
        x = min(3440, 3140 + 240 * k)
        stop = x >= 3439
        put = hp(u, [(tb, (60, -170)), (tb + 0.7, (150, -110))]) if stop else (60, -170)
        out += servant_at(u, x, near=put, f=1, stride=None if stop else u, layer=18, eyes='down' if stop else 'open',
                          tilt=0.25 if stop else 0.0)
        bx = x + put[0] + 16 if u < tb + 0.7 else COAT_X + 10
        by = FY + put[1] - 6 if u < tb + 0.7 else 618
        out += [('w', ellpoly(bx, by, 22, 8), (214, 168, 100), 0.85, 60), ('s', ell(bx, by, 22, 8), 1.8, 1.0, 60)]
    return out


S22 = hall_scene('same', V('same') - 0.3, dyn=d_same)
_t22 = S22.L(T('onlycoat'))
S22._cam = camk([(0.0, (1.15, 900, 500)), (0.9, (1.15, 900, 500)), (_t22 - 0.3, (1.3, 3390, 486)), (S22.L(T('onlycoat_e')) + 2.0, (1.36, 3400, 484))])
S22.texts = [card('Only the coat was new.', S22.L(T('onlycoat')) + 0.4, size=84, x=960, y=150, dur=1.3)]


# ================================================================== S23 end card
S23 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=29)
S23.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S23.L(T('subscribe')) + 0.55, dur=1.0)]

SCENES.sort(key=lambda s: s.start)
