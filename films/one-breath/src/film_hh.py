"""Wisdom Tales: One Breath Apart (Heaven and Hell, a Zen story). 16:9, 24 fps, pen line + soft wash.
Machinery from The Last Journey to Maghar and You Get How You See."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ink2
from ink2 import (W, H, Sketch, at_time, render_items, compose, seg, poly, arc, ell, ellpoly, bez, quad, smooth,
                  wave, rot, clip_below, clip_poly_below, plen, cut)
from figs_mg import *
from figs_tp import *
from figs_mg import _hand
from figs_hh import *
import figs_hh as FH

import json, os

FPS = 24
XF = 0.7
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


# ------------------------------------------------------------------ text
_TXT = {}


def text_img(txt, size, bold):
    k = (txt, size, bold)
    if k not in _TXT:
        f = font(size, bold)
        l, t, r, b = f.getbbox(txt)
        im = Image.new('L', (r - l + 20, b - t + 20), 0)
        ImageDraw.Draw(im).text((10 - l, 10 - t), txt, font=f, fill=255)
        _TXT[k] = np.asarray(im, np.float32) / 255.0
    return _TXT[k]


def draw_text(D, spec, u):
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
    sub = A[ya - y0:yb - y0, xa - x0:xb - x0] * m[None, xa - x0:xb - x0] * alpha
    D[ya:yb, xa:xb] = np.maximum(D[ya:yb, xa:xb], sub)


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


SKY = (165, 195, 222)
# ================================================================== props
ROOF = (196, 110, 80)
WALL = (232, 205, 160)
FROG = (130, 168, 96)
LEAF = (110, 160, 100)
REED = (150, 160, 90)
HILL = (150, 165, 190)
PEACH = (246, 196, 160)
def sky_wash(sk, y1, a=0.2, col=SKY):
    for k in range(5):
        yb = -300 + (y1 + 300) * (k + 1) / 5
        sk.wash(np.array([(-600, -300), (2500, -300), (2500, yb), (-600, yb)]), col, a * 0.32, dur=1.2)


def house(sk, x, y, w=170, h=110, roof=60, a=1.0, door=True, wash=True):
    """village hut: (x, y) bottom-left"""
    wall = poly((x, y), (x, y - h), (x + w, y - h), (x + w, y))
    sk.occ(np.array([(x - 18, y), (x - 18, y - h), (x + w / 2, y - h - roof), (x + w + 18, y - h), (x + w + 18, y)]))
    sk.add(wall, w=2.4, a=a)
    R = np.array([(x - 18, y - h + 4), (x + w / 2, y - h - roof), (x + w + 18, y - h + 4)])
    sk.add(smooth(*R), w=2.8, a=a)
    for k in range(1, 5):
        t = k / 5
        p0 = (x - 18 + (w / 2 + 18) * t, y - h + 4 - roof * t)
        p1 = (x + w + 18 - (w / 2 + 18) * t, y - h + 4 - roof * t)
        sk.add(seg((p0[0] + 6, p0[1] + 3), (p1[0] - 6, p1[1] + 3)), w=1.2, a=0.5 * a, dur=0.06, adv=0.4)
    if door:
        dx = x + w * 0.38
        sk.add(poly((dx, y), (dx, y - h * 0.62), (dx + w * 0.24, y - h * 0.62), (dx + w * 0.24, y)), w=2.0, a=a)
    if wash:
        sk.wash(np.array([(x, y), (x, y - h), (x + w, y - h), (x + w, y)]), WALL, 0.45 * a)
        sk.wash(R, ROOF, 0.6 * a)


def fields(sk, x0, y0, cols, rows, cw=110, ch=46, skew=40, a=1.0, seed=5):
    rng = np.random.default_rng(seed)
    greens = [(140, 175, 110), (170, 190, 120), (120, 160, 105), (190, 200, 130)]
    for r in range(rows):
        for c in range(cols):
            x = x0 + c * cw + r * skew
            y = y0 + r * ch
            P = np.array([(x, y), (x + cw - 8, y), (x + cw - 8 + skew * 0.3, y + ch - 8), (x + skew * 0.3, y + ch - 8)])
            sk.add(np.vstack([P, P[:1]]), w=1.6, a=a, dur=0.16, adv=0.6)
            sk.wash(P, greens[rng.integers(0, 4)], 0.55 * a, dur=0.5)
            for k in range(2):
                yy = y + ch * (0.3 + 0.3 * k)
                sk.add(seg((x + 10, yy), (x + cw - 20, yy)), w=1.0, a=0.35 * a, dur=0.04, adv=0.3)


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
SKY = (165, 195, 222)
WALL = (232, 205, 160)
ROOF = (196, 110, 80)
DUSK = (225, 150, 120)
NIGHT = (70, 80, 120)
DUST = (214, 184, 134)
MUDW = (196, 160, 116)
KGOLD = (236, 196, 90)
from ink2 import HIC
from figs_mg import (person, kabir, villager, neem, hut, donkey, marigold, rose, jasmine, flower_heap, cot, spire,
                     dome_tomb, CREAM, SHEET, SKINS, SKIN_K, MARI, ROSEF, WATER, EARTH, NEEM, OCHRE, SAFF)
import figs_mg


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


def kashi(sk, x0, w, gy, s=1.0, a=1.0, gold=0.42, river=True, boats=2, people=7, seed=3, spires=5):
    """Kashi: houses and temple spires on top of stepped ghats running down to the Ganga"""



# ================================================================== text with a clear halo (from What Do You See?)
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




# ================================================================== The Same Kind of People: helpers

# ================================================================== helpers (from You Get How You See)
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



# ================================================================== One Breath Apart: palette
INDIGO_G = (96, 110, 146)       # the samurai at first: cold indigo-grey
VERM = (228, 92, 58)            # the heat: a warm vermilion, never blood red
CALM = (150, 170, 196)          # the samurai after: a clear blue-grey
HGOLD = (242, 198, 112)         # heaven's light
RUST = (196, 92, 56)            # maple leaves
PINEG = (120, 150, 110)
EARTHW = (222, 206, 172)        # raked earth
NIGHTW = (44, 52, 92)
MOONW = (246, 226, 160)


def mix(a, b, k):
    k = min(1.0, max(0.0, k))
    return tuple(x + (y - x) * k for x, y in zip(a, b))


# ================================================================== the garden (location B)
GY = 820                         # where the two men stand
SX, MX = 800, 1180               # the samurai's feet never leave SX; the master's spot
SS, MS = 1.0, 0.8                # their scales: the samurai a head and a half taller
HALL_X = 250
LANT = (585, 842)
MAPLE = (1660, 815)


def leaf(x, y, ang=0.0, s=1.0):
    """a small three-lobed maple leaf: (outline, stem)"""
    pts = []
    for k in range(26):
        t = 2 * math.pi * k / 26 - math.pi / 2
        lob = abs(math.cos(2.5 * (t + math.pi / 2)))
        r = (5 + 7 * lob ** 3) * s * (0.75 if math.sin(t) > 0.55 else 1.0)
        pts.append((r * math.cos(t), r * math.sin(t)))
    P = np.array(pts + [pts[0]])
    P = rot(P, (0, 0), ang) + np.array([x, y])
    st = rot(np.array([(0, 0), (0, 10 * s)]), (0, 0), ang) + np.array([x, y])
    return P, st


def leaf_items(x, y, ang, s, a, L, col=RUST):
    P, st = leaf(x, y, ang, s)
    return [('w', P, col, 0.75 * a, L), ('s', P, 1.3, 0.85 * a, L), ('s', st, 1.2, 0.7 * a, L)]


def drift_pts(seed=4, n=34):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        x = MAPLE[0] + rng.normal(-40, 150)
        y = MAPLE[1] + rng.uniform(-6, 70)
        out.append((x, y, rng.uniform(0, 6.28), rng.uniform(0.7, 1.05)))
    for _ in range(9):            # a few strays across the garden
        out.append((rng.uniform(900, 1500), rng.uniform(840, 960), rng.uniform(0, 6.28), rng.uniform(0.7, 0.95)))
    return out


DRIFT = drift_pts()


def maple(sk, x, y, h=520, leaves=True):
    """an old maple: a dark twisted trunk, bare branches, a scatter of rust leaves still on them"""
    s = h / 520.0
    trunk_l = smooth((x - 34 * s, y), (x - 22 * s, y - 120 * s), (x - 40 * s, y - 230 * s), (x - 20 * s, y - 330 * s))
    trunk_r = smooth((x + 30 * s, y), (x + 20 * s, y - 110 * s), (x + 8 * s, y - 220 * s), (x + 14 * s, y - 320 * s))
    sk.occ(np.vstack([trunk_l, trunk_r[::-1]]))
    sk.add(trunk_l, w=3.4)
    sk.add(trunk_r, w=3.4)
    sk.wash(np.vstack([trunk_l, trunk_r[::-1]]), (110, 92, 80), 0.55)
    for k in range(6):
        yy = y - 30 * s - k * 48 * s
        sk.add(smooth((x - 20 * s, yy), (x - 4 * s, yy - 6 * s), (x + 10 * s, yy + 2 * s)), w=1.3, a=0.5, dur=0.05, adv=0.4)
    tips = []
    branches = [((x - 30 * s, y - 230 * s), [(-140, -300), (-260, -330), (-330, -300)]),
                ((x - 16 * s, y - 300 * s), [(-90, -420), (-160, -500), (-150, -540)]),
                ((x + 10 * s, y - 300 * s), [(60, -420), (150, -470), (230, -460)]),
                ((x + 14 * s, y - 210 * s), [(120, -260), (230, -270), (290, -240)]),
                ((x - 4 * s, y - 320 * s), [(0, -440), (20, -520), (-10, -560)])]
    for (bx, by), pts in branches:
        P = smooth((bx, by), *[(x + px * s, y + py * s) for (px, py) in pts])
        sk.add(P, w=2.6)
        sk.add(P + (0, 4), w=1.4, a=0.6)
        tips.append(P[-1])
        for j in (0.45, 0.75):
            i = int(len(P) * j)
            q = P[i]
            tw = smooth(tuple(q), tuple(q + np.array([30 * s, -44 * s])), tuple(q + np.array([44 * s, -80 * s])))
            sk.add(tw, w=1.6, a=0.85, dur=0.1, adv=0.5)
            tips.append(tw[-1])
    if leaves:
        rng = np.random.default_rng(11)
        for t in tips:
            for _ in range(2):
                lx, ly = t[0] + rng.normal(0, 20), t[1] + rng.normal(0, 14)
                P, st = leaf(lx, ly, rng.uniform(0, 6.28), 0.8)
                sk.add(P, w=1.2, a=0.85, dur=0.05, adv=0.3)
                sk.wash(P, RUST, 0.75)


def hall(sk, x, y, s=1.0):
    """the small temple hall seen from the front-side: raised veranda, shoji panels, deep sweeping roof"""
    vx0, vx1 = x - 260 * s, x + 300 * s
    vy = y - 120 * s                  # veranda floor
    # veranda: floor edge, the boards' front, short posts under it, two stone steps
    sk.add(seg((vx0, vy), (vx1, vy)), w=3.0)
    sk.add(seg((vx0, vy + 16 * s), (vx1, vy + 16 * s)), w=2.4)
    sk.wash(np.array([(vx0, vy), (vx1, vy), (vx1, vy + 16 * s), (vx0, vy + 16 * s)]), (150, 110, 80), 0.5)
    for k in range(7):
        px = vx0 + 20 * s + k * (vx1 - vx0 - 40 * s) / 6
        sk.add(seg((px, vy + 16 * s), (px, y)), w=2.2)
    sk.wash(np.array([(vx0, vy + 16 * s), (vx1, vy + 16 * s), (vx1, y), (vx0, y)]), (120, 110, 110), 0.3)
    for k in range(2):
        sx0, sx1 = vx1 - 150 * s + k * 10 * s, vx1 - 30 * s - k * 10 * s
        yy = y - 40 * s * (k + 1) + 40 * s
        sk.add(np.array([(sx0, yy), (sx0, yy - 34 * s), (sx1, yy - 34 * s), (sx1, yy)]), w=2.2)
        sk.wash(np.array([(sx0, yy), (sx0, yy - 34 * s), (sx1, yy - 34 * s), (sx1, yy)]), (170, 170, 170), 0.3)
    # the hall body: posts and shoji
    by = vy
    top = vy - 230 * s
    for k in range(5):
        px = vx0 + 40 * s + k * 120 * s
        sk.add(seg((px, by), (px, top)), w=2.8)
        sk.wash(np.array([(px - 6 * s, by), (px + 6 * s, by), (px + 6 * s, top), (px - 6 * s, top)]), (150, 90, 60), 0.5)
        if k < 4:
            for c in range(1, 4):
                xx = px + c * 30 * s
                sk.add(seg((xx, by - 8 * s), (xx, top + 30 * s)), w=1.1, a=0.55, dur=0.05, adv=0.4)
            for r in range(1, 6):
                yy = by - r * 34 * s
                sk.add(seg((px + 8 * s, yy), (px + 112 * s, yy)), w=1.1, a=0.55, dur=0.05, adv=0.4)
            sk.wash(np.array([(px + 6 * s, by), (px + 114 * s, by), (px + 114 * s, top + 30 * s), (px + 6 * s, top + 30 * s)]),
                    (246, 236, 206), 0.55)
    sk.add(seg((vx0 + 30 * s, top + 30 * s), (vx0 + 530 * s, top + 30 * s)), w=2.6)
    # roof
    roof = np.vstack([smooth((vx0 - 120 * s, top + 8 * s), (vx0 - 20 * s, top - 4 * s), (vx0 + 90 * s, top - 40 * s),
                             (vx0 + 170 * s, top - 112 * s)),
                      smooth((vx0 + 170 * s, top - 112 * s), (vx1 - 170 * s, top - 112 * s)),
                      smooth((vx1 - 170 * s, top - 112 * s), (vx1 - 90 * s, top - 40 * s), (vx1 + 20 * s, top - 4 * s),
                             (vx1 + 120 * s, top + 8 * s))])
    sk.add(smooth((vx0 + 160 * s, top - 126 * s), (vx1 - 160 * s, top - 126 * s)), w=3.0)
    sk.add(seg((vx0 + 160 * s, top - 126 * s), (vx0 + 170 * s, top - 112 * s)), w=2.4)
    sk.add(seg((vx1 - 160 * s, top - 126 * s), (vx1 - 170 * s, top - 112 * s)), w=2.4)
    eave = smooth((vx0 - 120 * s, top + 8 * s), (vx0 + 20 * s, top + 22 * s), (vx1 - 20 * s, top + 22 * s), (vx1 + 120 * s, top + 8 * s))
    rp = np.vstack([roof, eave[::-1]])
    sk.occ(rp)
    sk.add(roof, w=3.4)
    sk.add(eave, w=3.0)
    for k in range(18):
        xx = vx0 - 80 * s + k * 42 * s
        ya = np.interp(xx, roof[:, 0], roof[:, 1]); yb = np.interp(xx, eave[:, 0], eave[:, 1])
        if yb - ya > 10:
            sk.add(seg((xx, ya + 5), (xx + 2, yb - 4)), w=1.3, a=0.55, dur=0.04, adv=0.35)
    sk.wash(rp, (96, 98, 118), 0.5)
    return vx1, vy


def rake_lines(sk, y0, y1, x0=-200, x1=2200, n=9, a=0.32):
    for k in range(n):
        yy = y0 + (y1 - y0) * k / (n - 1)
        P = wave(x0, x1, yy, 2.2, 260, phase=k * 0.7)
        sk.add(P, w=1.1, a=a, dur=0.18, adv=0.25)


def garden(sk, t0=-50, leaves=True, wall=True):
    """the temple garden: sky, far ridge and pine, an earthen wall, the hall at the left, the lantern, the maple"""
    sk.at(t0)
    sk.on(0)
    sky_wash(sk, 560, a=0.2)
    ridge(sk, [(-300, 470), (200, 430), (600, 455), (1000, 400), (1400, 440), (1800, 410), (2300, 450)],
          col=(150, 168, 196), wa=0.2, a=0.55, fade=(470, 650))
    pine(sk, 1080, 600, h=150, flip=-1, a=0.6)
    if wall:      # earthen wall with a tiled cap behind the garden
        sk.add(seg((-200, 640), (2200, 640)), w=2.2, a=0.8)
        sk.add(seg((-200, 610), (2200, 610)), w=2.0, a=0.8)
        sk.add(seg((-200, 598), (2200, 598)), w=2.2, a=0.8)
        for k in range(48):
            xx = -200 + k * 50
            sk.add(arc(xx + 25, 604, 22, 7, 180, 360, 10), w=1.2, a=0.55, dur=0.03, adv=0.25)
        sk.wash(np.array([(-200, 598), (2200, 598), (2200, 610), (-200, 610)]), (100, 100, 118), 0.5)
        sk.wash(np.array([(-200, 610), (2200, 610), (2200, 640), (-200, 640)]), (226, 206, 170), 0.45)
    sk.on(1)
    sk.wash(np.array([(-300, 640), (2300, 640), (2300, 1500), (-300, 1500)]), EARTHW, 0.42)
    rake_lines(sk, 880, 1060)
    rake_lines(sk, 670, 780, n=4, a=0.22)
    sk.on(2)
    hall(sk, HALL_X, 800, s=1.0)
    lantern(sk, LANT[0], LANT[1], s=1.15)
    sk.on(3)
    maple(sk, MAPLE[0], MAPLE[1], leaves=leaves)
    if leaves:
        for (x, y, a_, s_) in DRIFT:
            P, st = leaf(x, y, a_, s_ * 0.85)
            sk.add(P, w=1.1, a=0.8, dur=0.04, adv=0.25)
            sk.wash(P, RUST, 0.7)
    # stepping stones toward the hall
    for (x, y, rx) in ((560, 930, 46), (700, 990, 40), (430, 880, 40)):
        sk.add(ell(x, y, rx, rx * 0.32), w=1.8, a=0.75, dur=0.08, adv=0.4)
        sk.wash(ellpoly(x, y, rx, rx * 0.32), (170, 170, 172), 0.35)


def build_garden(**kw):
    def b(sk, S):
        garden(sk, -50, **kw)
    return b


# ================================================================== the mountain path (location A)
def path_world(sk, t0=-50, a=1.0):
    """a steep path climbing from the bottom left to a small temple gate at the top right, pines leaning over it"""
    sk.at(t0)
    sk.on(0)
    sky_wash(sk, 600, a=0.22 * a)
    ridge(sk, [(-300, 520), (300, 440), (800, 470), (1300, 360), (1700, 300), (2300, 330)], col=(150, 168, 196),
          wa=0.22 * a, a=0.55 * a, fade=(360, 700))
    ridge(sk, [(-300, 760), (400, 700), (900, 610), (1400, 470), (1800, 400), (2300, 380)], col=(170, 186, 150),
          wa=0.3 * a, a=0.8 * a)
    sk.on(1)
    L = smooth((-100, 1180), (300, 1010), (700, 820), (1100, 610), (1420, 440))
    R = smooth((300, 1180), (620, 1040), (920, 860), (1220, 650), (1480, 450))
    sk.add(L, w=2.4, a=a)
    sk.add(R, w=2.4, a=a)
    sk.wash(np.vstack([L, R[::-1]]), (214, 196, 160), 0.4 * a)
    for k in range(16):                    # stone steps
        t = k / 15.0
        p = L[int(t * (len(L) - 1))]
        q = R[int(t * (len(R) - 1))]
        sk.add(seg((p[0] + 6, p[1]), (q[0] - 6, q[1] - 6)), w=1.6, a=0.6 * a, dur=0.05, adv=0.4)
    sk.on(2)
    gate(sk, 1450, 440, s=0.26)
    temple(sk, 1600, 400, s=0.8)
    sk.on(3)
    pine(sk, 220, 1000, h=420, flip=1, a=a)
    pine(sk, 1080, 640, h=300, flip=-1, a=a)
    pine(sk, 1700, 520, h=220, flip=-1, a=0.8 * a)
    tufts(sk, 700, 1000, 930, 7, a=0.6 * a)


def path_pos(k):
    """position and scale along the path, k 0 (bottom) .. 1 (the gate)"""
    P = np.array([(380, 1100, 1.0), (640, 960, 0.85), (900, 790, 0.7), (1140, 620, 0.52), (1400, 455, 0.34)])
    d = np.r_[0, np.cumsum(np.hypot(*(P[1:, :2] - P[:-1, :2]).T))]
    L = min(1.0, max(0.0, k)) * d[-1]
    i = min(len(P) - 2, int(np.searchsorted(d, L, side='right') - 1))
    f = (L - d[i]) / max(1e-6, d[i + 1] - d[i])
    return P[i] + (P[i + 1] - P[i]) * f


# ================================================================== the samurai's colour and the flood (story in wash)
def redness(t):
    """robe redness 0..1 by global film time"""
    return env(t, [(V('ah'), 0.0), (V('dull_e'), 0.45), (V('burned_e'), 0.7), (V('flew') + 0.2, 0.85),
                   (V('understood'), 0.85), (V('risked_e'), 0.6), (V('lowered_e'), 0.35), (V('slid_e'), 0.0)])


def arm_red(t):
    return env(t, [(V('laughed') + 0.3, 0.0), (V('beggar_e'), 0.55), (V('dull_e'), 0.7), (V('flew') + 0.2, 0.9),
                   (V('understood'), 0.9), (V('risked_e'), 0.6), (V('lowered_e'), 0.35), (V('slid_e'), 0.0)])


def calmness(t):
    return env(t, [(V('slid'), 0.0), (V('bowdeep_e'), 1.0)])


def flushed(t):
    return env(t, [(V('dull'), 0.0), (V('burned_e'), 1.0), (V('understood'), 1.0), (V('lowered_e'), 0.0)])


def flood(t):
    """the red on the paper: (spread 0..1, strength 0..1)"""
    spread = env(t, [(V('flew'), 0.0), (V('rose_e') + 0.3, 1.0)])
    stren = env(t, [(V('flew'), 0.0), (V('flew') + 0.4, 1.0), (V('understood'), 1.0), (V('risked_e'), 0.7),
                    (V('lowered_e'), 0.35), (V('slid_e'), 0.0)])
    return spread, stren


def heaven(t):
    return env(t, [(V('slid_e'), 0.0), (V('bowdeep_e'), 0.35), (V('gateheaven'), 0.35), (V('gateheaven_e') + 1.0, 1.0),
                   (V('climbedmt'), 0.6)])


def p_wash(S):
    """the red flood around the samurai (an island of clear paper round the master) and heaven's gold"""
    def p(out, u, cam, S=S):
        t = S.start + u
        sp, st = flood(t)
        g = heaven(t)
        if st > 0.01 and sp > 0.01:
            yy, xx = grid()
            cx, cy = to_screen((SX + 10, GY - 230), cam)
            mx, my = to_screen((MX, GY - 120), cam)
            z = cam[0]
            R = 60 + 1900 * ss(sp)
            d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
            m = np.clip((R - d) / (260 * z + 1), 0, 1)
            dm = np.sqrt(((xx - mx) / 1.0) ** 2 + ((yy - my) / 1.25) ** 2)
            hole = np.clip((dm - 150 * z) / (90 * z), 0, 1)
            m = m * hole * st
            c = 1 - np.array(VERM, np.float32) / 255.0
            out = out * (1 - 0.5 * m[..., None] * c[None, None, :])
        if g > 0.01:
            out = tint(out, 0.2 * g, HGOLD, glows=[(MX - 150, GY - 60, 520)], cam=cam)
        return out
    return p


LIFT = [((1000 + 70 * k, 880 + 30 * (k % 3)), (930 + 90 * k + 40 * math.sin(k), 380 + 60 * (k % 4)), k * 0.9) for k in range(9)]


def lifted(t):
    return env(t, [(V('flew'), 0.0), (V('rose_e') + 0.4, 1.0), (V('lowered'), 1.0), (V('bowdeep_e'), 0.0)])


def leaves_dyn(u, S, extra=0.0):
    t = S.start + u
    k = lifted(t)
    out = []
    for i, ((x0, y0), (x1, y1), ph) in enumerate(LIFT):
        x = x0 + (x1 - x0) * k + 14 * k * math.sin(t * 0.9 + ph)
        y = y0 + (y1 - y0) * k + 10 * k * math.sin(t * 1.3 + ph)
        out += leaf_items(x, y, ph + t * 0.8 * k, 0.8, 1.0, 12)
    return out


# ================================================================== the two men
def sam_col(t):
    base = mix(INDIGO_G, CALM, calmness(t))
    return mix(base, VERM, 0.75 * redness(t)), mix(base, VERM, 0.75 * arm_red(t))


def sam(u, S, keys, x=SX, y=GY, s=SS, f=1, layer=40, t_rev=None, talk=(), xf=0.25, tilt=0.0, bow=0.0, rate=5.0):
    t0 = S.start

    def extra(u):
        t = t0 + u
        c, ac = sam_col(t)
        d = dict(col=c, arm_col=ac, flush=flushed(t))
        if talk:
            d['mouth'] = 'open' if talking(u, talk, rate) else None
        return d

    def mk(**kw):
        if kw.get('mouth') is None:
            kw.pop('mouth', None)
            kw['mouth'] = kw.pop('_m', 'flat')
        else:
            kw.pop('_m', None)
        return samurai(**kw)

    keys2 = []
    for tk, kw in keys:
        kw = dict(kw)
        kw['_m'] = kw.pop('mouth', 'flat')
        keys2.append((tk, kw))
    return posed(u, keys2, mk, x, y, s, f, layer=layer, seed=21, xf=xf, t_rev=t_rev, extra=extra, tilt=tilt, bow=bow,
                 waist=-150, pivot=(8, -150), neck=S_NECK)


def mas(u, S, keys, f=-1, x=MX, layer=30, t_rev=None, talk=(), tilt=0.0, xf=0.3, sweep_stop=None):
    def extra(u):
        d = {'sweep': sweeping(S.start + u) if (sweep_stop is None or u < sweep_stop) else sweeping(S.start + sweep_stop)}
        if talk and talking(u, talk, 5.0):
            d['mouth'] = 'open'
        return d
    return posed(u, keys, master, x, GY, MS, f, layer=layer, seed=23, xf=xf, t_rev=t_rev, extra=extra, tilt=tilt,
                 waist=-150, pivot=(8, -150), neck=MASTER_NECK)


def sweeping(u, period=1.7):
    return 0.5 + 0.5 * math.sin(2 * math.pi * u / period)


# ================================================================== S0 Glow Films
S0 = scene('glow', start_v=0.0, build=b_glow, cam=camk([(0.0, (1.04, 960, 560)), (4.3, (1.0, 960, 540))]),
           texts=[dict(txt='Glow Films', size=124, bold=True, x=960, y=610, t0=1.0, dur=1.0)])


# ================================================================== S1 hook: a sword, a question, one breath
HB0, HB1 = np.array([520.0, 930.0]), np.array([1330.0, 170.0])      # the blade, from the guard to past the tip


def b_hook(sk, S):
    th = S.L(T('hook'))
    F = Fig()
    d = HB1 - HB0
    FH._blade(F, HB0, d, np.linalg.norm(d) - 14, lo=0, glint=0.4)
    FH._hilt(F, HB0, d, 1)
    sk.at(th - 0.05)
    sk.on(10)
    place(sk, F, 0, 0, s=1.0, f=1, wash_delay=-0.2)
    sk.squeeze(0, th - 0.05, th + 0.8)
    # the small master with his broom, looking up at it
    sk.at(S.L(T('question')))
    sk.on(20)
    place(sk, master('still', eyes='open', mouth='flat', brow='raised'), 1500, 930, s=0.62, f=-1, tilt=-0.12,
          waist=-150, pivot=(8, -150), neck=MASTER_NECK)
    # hell's red to the left of the blade, heaven's gold to the right
    tb = S.L(T('breath')) + 0.3
    n = np.array([-(d[1]), d[0]]) / np.linalg.norm(d)
    big = 3000
    A0, A1 = HB0 - d * 2, HB1 + d * 2
    left = np.array([A0, A1, A1 - n * big, A0 - n * big])
    right = np.array([A0, A1, A1 + n * big, A0 + n * big])
    sk.on(0)
    sk.at(tb)
    for k in range(3):
        sk.wash(left + n * (k * 40), VERM, 0.3, dur=1.4)
    sk.at(tb + 0.7)
    for k in range(3):
        sk.wash(right - n * (k * 40), HGOLD, 0.34, dur=1.4)


S1 = scene('hook', start_v=V('hook') - 0.4, build=b_hook, seed=2, speed=2600)
_tt = S1.L(T('breath_e')) + 0.7
S1.dim = lambda u, t=_tt: 1 - 0.72 * ss((u - t) / 0.8)
S1._cam = camk([(0.0, (1.0, 960, 560)), (_tt, (1.12, 960, 560)), (_tt + 3.0, (1.16, 960, 560))])
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=420, t0=_tt + 0.1, dur=0.7),
            dict(txt='One Breath Apart', size=124, bold=True, x=960, y=540, t0=_tt + 0.4, dur=1.3)]


# ================================================================== S2 the mountain path
def b_path(sk, S):
    path_world(sk, S.L(T('longago')) - 0.4)
    sk.squeeze(0, S.L(T('longago')) - 0.4, S.L(T('climbed')) + 1.5)


def d_path(u, S):
    ta, tb = S.L(T('climbed')), S.L(T('afraid_e')) + 0.6
    out = []
    k = (u - ta) / (tb - ta) * 0.86
    x, y, s_ = path_pos(k)
    c, ac = sam_col(S.start + u)
    if u < tb:
        out += walkfig(u, samurai, x, y, s_ * 0.92, f=1, period=1.25, amp=0.5, layer=40, seed=21, col=c, arm_col=ac,
                       arms='rest', brow='stern', t_rev=ta - 0.3)
    else:
        lb = S.L(T('seen')) + 0.4
        keys = [(-100, dict(arms='rest', brow='stern', _f=1)), (lb, dict(arms='rest', brow='soft', eyes='down', _f=-1))]
        out += posed(u, keys, samurai, x, y, s_ * 0.92, 1, layer=40, seed=21, xf=0.4, waist=-150, pivot=(8, -150),
                     neck=S_NECK, extra=lambda u: dict(col=c, arm_col=ac))
    return out


S2 = scene('path', start_v=V('longago') - 0.6, build=b_path, dyn=d_path, seed=4, speed=3200)
S2._cam = camk([(0.0, (1.25, 600, 820)), (S2.L(T('climbed')) + 1.0, (1.25, 620, 820)),
                (S2.L(T('afraid_e')), (1.15, 1060, 600)), (S2.L(T('seen_e')) + 0.5, (1.3, 1080, 560))])


# ================================================================== S3 night: one question keeps him awake
MAT = (760, 760)


def b_night(sk, S):
    t0 = S.L(T('night')) - 0.3
    sk.at(t0)
    sk.on(0)
    for k in range(4):
        sk.wash(np.array([(-400, -300), (2400, -300), (2400, 1500), (-400, 1500)]), NIGHTW, 0.14, dur=0.8)
    # crescent moon
    mx, my = 1360, 300
    outer = ellpoly(mx, my, 54, 54, 50)
    sk.add(arc(mx, my, 54, 54, 60, 300, 40), w=2.4)
    sk.add(arc(mx + 22, my - 6, 46, 48, 80, 284, 40), w=2.0)
    sk.wash(np.vstack([arc(mx, my, 54, 54, 60, 300, 40), arc(mx + 22, my - 6, 46, 48, 80, 284, 40)[::-1]]), MOONW, 0.8)
    sk.on(1)
    # the mat and the floorboards
    sk.add(seg((-300, 800), (2300, 800)), w=2.0, a=0.6)
    for k in range(9):
        sk.add(seg((-300 + k * 300, 800), (-260 + k * 300, 1100)), w=1.2, a=0.35, dur=0.05, adv=0.3)
    mat = np.array([(MAT[0] - 420, MAT[1] - 8), (MAT[0] + 140, MAT[1] - 8), (MAT[0] + 160, MAT[1] + 34), (MAT[0] - 400, MAT[1] + 34)])
    sk.add(np.vstack([mat, mat[:1]]), w=2.2)
    sk.wash(mat, (206, 196, 150), 0.45)
    # the sword in its scabbard on the floor beside him
    F = Fig()
    d = np.array([1.0, 0.0])
    sw0 = np.array([MAT[0] - 330, MAT[1] + 70])
    P = np.array([sw0 + (0, -5), sw0 + (300, -5), sw0 + (306, 0), sw0 + (300, 5), sw0 + (0, 5)])
    F.occ(P)
    F.s(P, w=2.2)
    F.ink(P, a=0.6)
    FH._hilt(F, sw0, d, 1)
    sk.at(t0 + 0.6)
    place(sk, F, 0, 0)
    sk.at(t0 + 0.2)
    sk.on(20)
    place(sk, samurai_lying(eyes='open', mouth='flat', brow='raised'), MAT[0] + 100, MAT[1] + 52, s=0.95, f=1,
          waist=999, pivot=(0, 0))
    sk.squeeze(0, t0, t0 + 1.4)


S3 = scene('night', start_v=V('night') - 0.4, build=b_night, seed=5, speed=3400, post=lambda o, u, c, S=None: tint(o, 0.25, NIGHTW))
S3._cam = camk([(0.0, (1.05, 860, 560)), (S3.L(T('waiting_e')) + 1.5, (1.4, 640, 640))])


# ================================================================== S4 the temple garden; Hakuin sweeping; the samurai arrives
def b_garden_in(sk, S):
    garden(sk, S.L(T('garden')) - 0.4)
    sk.squeeze(0, S.L(T('garden')) - 0.4, S.L(T('sweeping')) + 1.2)


def d_garden_in(u, S):
    out = mas(u, S, [(-100, dict(pose='sweep', eyes='down', mouth='flat', brow='soft'))], f=1,
              t_rev=S.L(T('sweeping')) - 0.2)
    out += leaves_dyn(u, S)
    ta, tb = S.L(T('people')) - 0.6, S.L(T('bowed')) - 0.3
    if ta <= u < tb:
        (x,), _ = path(u, ta, tb, (-160,), (SX,))
        c, ac = sam_col(S.start + u)
        out += walkfig(u, samurai, x, GY, SS, f=1, period=1.2, amp=0.5, layer=40, seed=21, col=c, arm_col=ac,
                       arms='rest', brow='stern')
    elif u >= tb:
        bk = S.L(T('bowed')) + 0.1
        bow = lambda u: 0.32 * math.sin(math.pi * min(1, max(0, (u - bk) / 1.4)))
        out += sam(u, S, [(-100, dict(arms='rest', brow='soft'))], talk=[(S.L(T('master')), S.L(T('hell1_e')))], bow=bow)
    return out


S4 = scene('garden', start_v=V('garden') - 0.6, build=b_garden_in, dyn=d_garden_in, seed=6, speed=3600,
           post=None)
# the camera waits on the hall until it has finished drawing itself, then finds the monk (Gemini round 2: the hall's
# half-drawn lines popped in at the frame edge during the pan)
S4._cam = camk([(0.0, (1.3, 520, 560)), (3.0, (1.3, 540, 560)), (S4.L(T('name')), (1.15, 1050, 600)),
                (S4.L(T('people_e')), (1.0, 960, 560)),
                (S4.L(T('hell1_e')), (1.08, 980, 580))])


# ================================================================== S5 "Who is asking?" / "I am a samurai."
def d_who(u, S):
    tw = S.L(T('who'))
    out = mas(u, S, [(-100, dict(pose='sweep', eyes='down', brow='soft', _f=1)),
                     (tw - 0.1, dict(pose='still', eyes='open', brow='soft', _f=-1))],
              talk=[(tw, S.L(T('who_e')))], xf=0.35)
    out += sam(u, S, [(-100, dict(arms='rest', brow='soft')), (S.L(T('iam')) - 0.2, dict(arms='chest', brow='stern'))],
               talk=[(S.L(T('iam')), S.L(T('guard_e')))], tilt=lambda u: -0.05 * ss((u - S.L(T('iam'))) / 0.6))
    out += leaves_dyn(u, S)
    return out


S5 = scene('who', start_v=V('went') - 0.4, build=build_garden(), dyn=d_who, seed=6)
S5._cam = camk([(0.0, (1.15, 980, 600)), (S5.L(T('guard_e')), (1.45, 990, 640))])


# ================================================================== S6 the laugh
def d_laugh(u, S):
    tl = S.L(T('looked'))
    updown = lambda u: -0.14 * math.sin(math.pi * min(1, max(0, (u - tl) / 1.6))) + 0.08 * math.sin(math.pi * min(1, max(0, (u - tl - 1.0) / 1.0)))
    out = mas(u, S, [(-100, dict(pose='still', eyes='open', brow='soft')),
                     (S.L(T('laughed')), dict(pose='hold', eyes='happy', mouth='smile', brow='raised'))],
              talk=[(S.L(T('laughed')) + 0.2, S.L(T('laughed_e'))), (S.L(T('you')), S.L(T('beggar_e')))], tilt=updown)
    out += sam(u, S, [(-100, dict(arms='chest', brow='stern')), (S.L(T('laughed')) + 0.3, dict(arms='rest', brow='angry', mouth='frown'))])
    out += leaves_dyn(u, S)
    return out


S6 = scene('laugh', start_v=V('looked') - 0.4, build=build_garden(), dyn=d_laugh, seed=6)
S6._cam = camk([(0.0, (1.45, 990, 640)), (S6.L(T('beggar')), (1.5, 990, 640)), (S6.L(T('beggar_e')) + 0.3, (2.0, 880, 560))])


# ================================================================== S7 the hand on the hilt; "too dull to take off my head"
def d_hilt(u, S):
    out = sam(u, S, [(-100, dict(arms='rest', brow='angry', mouth='frown')),
                     (S.L(T('closed')) + 0.5, dict(arms='grip', brow='angry', mouth='frown'))])
    out += mas(u, S, [(-100, dict(pose='hold', eyes='open', brow='raised', mouth='smile')),
                      (S.L(T('ah')) - 0.1, dict(pose='point', eyes='happy', brow='raised', mouth='smile'))],
               talk=[(S.L(T('ah')), S.L(T('dull_e')))], tilt=-0.08)
    out += leaves_dyn(u, S)
    return out


S7 = scene('hilt', start_v=V('closed') - 0.4, build=build_garden(), dyn=d_hilt, seed=6)
S7.xf = 0.2
S7._cam = camk([(0.0, (4.6, SX + 62, GY - 175)), (S7.L(T('closed_e')) + 0.6, (4.9, SX + 62, GY - 172))])
S7b = scene('hilt2', start_v=V('ah') - 0.5, build=build_garden(), dyn=d_hilt, seed=6)
S7b.xf = 0.15
S7b._cam = camk([(0.0, (1.5, 990, 640)), (S7b.L(T('dull_e')) + 1.0, (1.56, 990, 630))])


# ================================================================== S8 his face burned; the sword rises
def d_rise(u, S):
    tf = S.L(T('flew'))
    hard = lambda u: 0.03 * math.sin(2 * math.pi * (u - S.L(T('hard'))) / 0.9) if S.L(T('hard')) < u < tf else 0.0
    keys = [(-100, dict(arms='grip', brow='angry', mouth='frown')),
            (tf + 0.05, dict(arms='raise', brow='angry', mouth='frown', glint=1.0))]
    out = sam(u, S, keys, xf=0.14, bow=hard)
    out += mas(u, S, [(-100, dict(pose='point', eyes='happy', brow='raised', mouth='smile')),
                      (tf + 0.2, dict(pose='still', eyes='open', brow='soft', mouth='flat'))], tilt=-0.1)
    out += leaves_dyn(u, S)
    return out


S8 = scene('rise', start_v=V('burned') - 0.4, build=build_garden(), dyn=d_rise, seed=6)
S8.xf = 0.2
S8.post = p_wash(S8)
S8._cam = camk([(0.0, (3.0, SX + 30, GY - 300)), (S8.L(T('hard_e')) + 0.3, (3.3, SX + 30, GY - 300))])
S8b = scene('rise2', start_v=V('flew') - 0.25, build=build_garden(), dyn=d_rise, seed=6)
S8b.xf = 0.12
S8b.post = p_wash(S8b)
S8b._cam = camk([(0.0, (1.0, 960, 520)), (S8b.L(T('rose_e')) + 0.5, (1.06, 980, 520))])


# ================================================================== S9 "This is the gate of hell."
CARD_POS = dict(x=1380, y=985, size=66)


def d_hell(u, S):
    out = sam(u, S, [(-100, dict(arms='raise', brow='angry', mouth='frown', glint=0.5))])
    out += mas(u, S, [(-100, dict(pose='still', eyes='open', brow='soft', mouth='flat'))],
               talk=[(S.L(T('gatehell')), S.L(T('gatehell_e')))], tilt=-0.2)
    out += leaves_dyn(u, S)
    return out


S9 = scene('hell', start_v=V('notstep') - 0.4, build=build_garden(), dyn=d_hell, seed=6)
S9.xf = 0.2
S9.post = p_wash(S9)
S9._cam = camk([(0.0, (1.9, 1060, 600)), (S9.L(T('gatehell_e')) + 2.5, (2.15, 1090, 620))])
S9.texts = [dict(knock=True, txt='This is the gate of hell.', t0=S9.L(T('gatehell')),
                 dur=max(1.0, T('gatehell_e') - T('gatehell')), **CARD_POS)]


# ================================================================== S10 the sword stopped; he understood
def d_stop(u, S):
    ts, tu = S.L(T('saw')), S.L(T('understood'))
    look = lambda u: env(u, [(ts, 0.0), (ts + 0.6, -0.32), (S.L(T('felt')), -0.32), (S.L(T('felt')) + 0.5, 0.18),
                             (tu, 0.18), (tu + 0.6, 0.0)])
    trem = lambda u: math.sin(u * 26.0) * (1.0 if ts < u < S.L(T('lowered')) - S.start + S.start else 0.0)
    keys = [(-100, dict(arms='raise', brow='angry', mouth='frown', glint=0.5)),
            (tu, dict(arms='raise', brow='raised', eyes='wide', mouth='flat', glint=0.3))]

    def mk_t(u):
        return dict(tremor=math.sin(u * 26.0) if u > ts else 0.0)
    out = posed(u, [(k, dict(kw, **{})) for k, kw in keys], lambda **kw: samurai(**kw), SX, GY, SS, 1, layer=40, seed=21,
                xf=0.4, waist=-150, pivot=(8, -150), neck=S_NECK, tilt=look,
                extra=lambda u: dict(col=sam_col(S.start + u)[0], arm_col=sam_col(S.start + u)[1],
                                     flush=flushed(S.start + u), **mk_t(u)))
    out += mas(u, S, [(-100, dict(pose='still', eyes='open', brow='soft', mouth='flat'))], tilt=-0.2)
    out += leaves_dyn(u, S)
    # a single leaf comes down in the silence after "The sword stopped."
    tl = S.L(T('stopped_e')) + 0.3
    if u > tl:
        k = min(1.0, (u - tl) / 1.8)
        out += leaf_items(1040 + 30 * math.sin(k * 5), 420 + (870 - 420) * ss(k), k * 4, 0.9, 1.0, 14)
    return out


S10 = scene('stopped', start_v=V('stopped') - 0.4, build=build_garden(), dyn=d_stop, seed=6)
S10.xf = 0.2
S10.post = p_wash(S10)
S10._cam = camk([(0.0, (1.0, 960, 520)), (S10.L(T('stopped_e')) + 2.0, (1.03, 960, 520))])
S10b = scene('stopped2', start_v=V('saw') - 0.45, build=build_garden(), dyn=d_stop, seed=6)
S10b.xf = 0.15
S10b.post = p_wash(S10b)
S10b._cam = camk([(0.0, (2.3, SX + 40, GY - 380)), (S10b.L(T('understood_e')) + 0.3, (2.5, SX + 50, GY - 360))])
S10c = scene('stopped3', start_v=V('notmock') - 0.45, build=build_garden(), dyn=d_stop, seed=6)
S10c.xf = 0.15
S10c.post = p_wash(S10c)
S10c._cam = camk([(0.0, (2.3, MX - 30, GY - 170)), (S10c.L(T('risked_e')) + 0.3, (2.45, MX - 30, GY - 170))])


# ================================================================== S11 lowered, sheathed, bowed
def d_sheath(u, S):
    tl, ts, tb = S.L(T('lowered')), S.L(T('slid')), S.L(T('bowdeep'))
    se = S.L(T('slid_e')) + 0.2
    keys = [(-100, dict(arms='raise', brow='raised', eyes='wide', mouth='flat', glint=0.3)),
            (tl + 0.3, dict(arms='low', brow='soft', eyes='down', mouth='flat')),
            (ts - 0.1, dict(arms='sheathe', brow='soft', eyes='down', mouth='flat')),
            (tb, dict(arms='side', brow='soft', eyes='closed', mouth='flat'))]
    out_k = lambda u: 0.85 * (1 - ss((u - ts) / max(0.3, se - ts)))
    bow = lambda u: 0.95 * ss((u - tb - 0.2) / 1.6)

    def extra(u):
        c, ac = sam_col(S.start + u)
        return dict(col=c, arm_col=ac, flush=flushed(S.start + u), out=out_k(u))
    out = posed(u, keys, samurai, SX, GY, SS, 1, layer=40, seed=21, xf=0.45, waist=-150, pivot=(8, -150), neck=S_NECK,
                extra=extra, bow=bow)
    out += mas(u, S, [(-100, dict(pose='still', eyes='open', brow='soft', mouth='flat'))],
               tilt=lambda u: -0.2 + 0.2 * ss((u - tb) / 1.5))
    out += leaves_dyn(u, S)
    return out


S11 = scene('sheath', start_v=V('lowered') - 0.4, build=build_garden(), dyn=d_sheath, seed=6)
S11.xf = 0.2
S11.post = p_wash(S11)
S11._cam = camk([(0.0, (1.06, 960, 540)), (S11.L(T('bowdeep_e')) + 1.5, (1.14, 980, 560))])


# ================================================================== S12 "And this is the gate of heaven."
def d_heaven(u, S):
    out = sam(u, S, [(-100, dict(arms='side', brow='soft', eyes='closed', mouth='flat'))], bow=0.95)
    out += mas(u, S, [(-100, dict(pose='still', eyes='open', brow='soft', mouth='flat')),
                      (S.L(T('smiled')) + 0.2, dict(pose='still', eyes='happy', brow='raised', mouth='smile'))],
               talk=[(S.L(T('gateheaven')), S.L(T('gateheaven_e')))], tilt=0.02)
    out += leaves_dyn(u, S)
    return out


S12 = scene('heaven', start_v=V('smiled') - 0.4, build=build_garden(), dyn=d_heaven, seed=6)
S12.xf = 0.2
S12.post = p_wash(S12)
S12._cam = camk([(0.0, (1.9, 1060, 600)), (S12.L(T('gateheaven_e')) + 3.0, (2.15, 1090, 620))])
S12.texts = [dict(knock=True, txt='And this is the gate of heaven.', t0=S12.L(T('gateheaven')),
                  dur=max(1.0, T('gateheaven_e') - T('gateheaven')), **CARD_POS)]


# ================================================================== S13 he had not moved his feet
def b_ghost(sk, S):
    path_world(sk, -50, a=0.45)


def d_ghost(u, S):
    x, y, s_ = path_pos(0.02)
    return dynfig(u, None, samurai(arms='rest', col=CALM, arm_col=CALM), x, y, s=s_ * 0.6, f=1, layer=40, seed=21)


S13 = scene('ghost', start_v=V('climbedmt') - 0.4, build=b_ghost, dyn=d_ghost, seed=4,
            post=lambda o, u, c, S=None: tint(o, 0.12, (200, 200, 210)))
S13._cam = camk([(0.0, (1.6, 700, 900)), (S13.L(T('found')) - 0.2, (1.0, 960, 560))])


def d_split(u, S):
    out = sam(u, S, [(-100, dict(arms='side', brow='soft', eyes='open', mouth='flat'))])
    out += mas(u, S, [(-100, dict(pose='still', eyes='happy', brow='soft', mouth='smile'))])
    return out


def p_split(out, u, cam, S=None):
    yy, xx = grid()
    m = np.clip((960 - xx) / 60 + 0.5, 0, 1)[..., None]
    red = 1 - 0.3 * (1 - np.array(VERM, np.float32) / 255.0)
    gold = 1 - 0.3 * (1 - np.array(HGOLD, np.float32) / 255.0)
    return out * (m * red + (1 - m) * gold)


S13b = scene('split', start_v=V('found') - 0.3, build=build_garden(), dyn=d_split, seed=6, post=p_split)
S13b.xf = 0.2
S13b._cam = (1.0, 960, 540)


def b_prints(sk, S):
    garden(sk, -50)
    sk.on(5)
    for dx in (-12, 24):
        x = SX + dx * SS
        P = smooth((x - 16, GY + 2), (x - 15, GY - 5), (x - 4, GY - 9), (x + 12, GY - 9), (x + 24, GY - 6), (x + 27, GY),
                   (x + 22, GY + 6), (x + 6, GY + 7), (x - 8, GY + 6), (x - 16, GY + 2))
        sk.add(P, w=1.6, a=0.85)
        sk.wash(P, (150, 128, 96), 0.5)
        sk.add(smooth((x - 12, GY + 1), (x + 4, GY - 3), (x + 22, GY - 1)), w=1.0, a=0.45)      # the strap ridge
        sk.wash(ellpoly(x + 18, GY - 1, 7, 4), (120, 100, 76), 0.4)
    P, st = leaf(SX + 70, GY + 4, 0.8, 1.0)
    sk.add(P, w=1.3, a=0.85)
    sk.add(st, w=1.1, a=0.7)
    sk.wash(P, RUST, 0.75)


S13c = scene('prints', start_v=V('feet') - 0.3, build=b_prints, seed=6)
S13c.xf = 0.2
S13c._cam = camk([(0.0, (5.0, SX + 20, GY - 10)), (S13c.L(T('feet_e')) + 1.0, (5.4, SX + 20, GY - 8))])


# ================================================================== S14 one breath apart: late light
VER = (HALL_X + 250, 800 - 120)          # a spot on the veranda edge near its right end


def b_late(sk, S):
    garden(sk, -50)
    # his two swords laid on the boards beside him
    F = Fig()
    for k, L in enumerate((150, 96)):
        sw0 = np.array([VER[0] - 150, VER[1] - 4 - 9 * k])
        d = np.array([1.0, 0.0])
        P = np.array([sw0 + (0, -4), sw0 + (L, -4), sw0 + (L + 5, 0), sw0 + (L, 4), sw0 + (0, 4)])
        F.occ(P, lo=k)
        F.s(P, w=2.0, lo=k)
        F.ink(P, a=0.6, lo=k)
        F.s(seg(sw0 + (-40, 0), sw0), w=4.0, lo=k)
    sk.on(6)
    place(sk, F, 0, 0)


def d_late(u, S):
    out = dynfig(u, None, samurai_kneel(eyes='open', mouth='flat', brow='soft', col=CALM), VER[0], VER[1] + 2, s=0.78, f=1,
                 layer=40, seed=21, bow=0.0)
    out += mas(u, S, [(-100, dict(pose='sweep', eyes='down', brow='soft', mouth='smile'))], f=1)
    k = min(1.0, max(0.0, u / 6.0))
    out += leaf_items(1500 - 160 * k + 30 * math.sin(u * 1.4), 300 + 560 * ss(k), u * 1.2, 0.9, 1.0, 14)
    return out


S14 = scene('late', start_v=V('die') - 0.5, build=b_late, dyn=d_late, seed=6,
            post=lambda o, u, c, S=None: tint(o, 0.16 + 0.06 * ss(u / 6), (246, 190, 120), glows=[(MX, GY - 80, 400)], cam=c))
S14._cam = camk([(0.0, (1.12, 1000, 560)), (S14.L(T('apart_e')) + 3.5, (1.0, 960, 540))])
S14.texts = [dict(knock=True, txt='One breath apart.', size=92, x=960, y=170, t0=S14.L(T('apart')) + 0.6,
                  dur=max(1.0, T('apart_e') - T('apart') - 0.4))]


# ================================================================== S15 end card
S15 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=24)
S15.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S15.L(T('subscribe')) + 0.55, dur=1.0)]
