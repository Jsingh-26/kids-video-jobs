"""Wisdom Tales: The Last Journey to Maghar. 16:9, 24 fps, scenes in pen line + soft wash."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ink2
from ink2 import (W, H, Sketch, at_time, render_items, compose, seg, poly, arc, ell, ellpoly, bez, quad, smooth,
                  wave, rot, clip_below, clip_poly_below, plen, cut)
from figs_mg import *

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
    rng = np.random.default_rng(seed)
    x1 = x0 + w
    # buildings first (back), then ghats and river (front)
    xs = np.linspace(x0 + 30 * s, x1 - 30 * s, spires + 4)
    order = rng.permutation(len(xs))
    sp_idx = set(order[:spires])
    for i, x in enumerate(xs):
        if i in sp_idx:
            spire(sk, x, gy, h=rng.uniform(190, 280) * s, w=rng.uniform(70, 95) * s, col=KGOLD, a=a, wa=gold,
                  flag=rng.random() < 0.6)
        else:
            bw, bh = rng.uniform(70, 110) * s, rng.uniform(80, 150) * s
            B = np.array([(x - bw / 2, gy), (x + bw / 2, gy), (x + bw / 2, gy - bh), (x - bw / 2, gy - bh)])
            sk.occ(B)
            sk.add(np.vstack([B, B[:1]]), w=2.2, a=a)
            sk.add(seg((x - bw / 2 - 6 * s, gy - bh), (x + bw / 2 + 6 * s, gy - bh)), w=2.4, a=a)
            for r in range(2):
                for c in range(2):
                    wx, wy = x - bw * 0.25 + c * bw * 0.5, gy - bh * (0.35 + 0.35 * r)
                    W_ = np.vstack([arc(wx, wy - 6 * s, 7 * s, 8 * s, 180, 360, 8), [(wx + 7 * s, wy + 8 * s), (wx - 7 * s, wy + 8 * s)]])
                    sk.add(np.vstack([W_, W_[:1]]), w=1.4, a=0.7 * a, dur=0.05, adv=0.4)
            sk.wash(B, (236, 214, 170), gold * 0.8)
    # ghats: long steps
    nst = 6
    for k in range(nst):
        y = gy + k * 20 * s
        sk.add(seg((x0 - 20 * s + k * 6 * s, y), (x1 + 20 * s - k * 6 * s, y)), w=1.8 if k == 0 else 1.4, a=a * (1 if k == 0 else 0.7),
               dur=0.12, adv=0.5)
    sk.wash(np.array([(x0 - 20 * s, gy), (x1 + 20 * s, gy), (x1 + 20 * s - nst * 6 * s, gy + nst * 20 * s),
                      (x0 - 20 * s + nst * 6 * s, gy + nst * 20 * s)]), (214, 190, 150), 0.35)
    # parasols on the steps
    for k in range(3):
        px = x0 + w * (0.2 + 0.3 * k) + rng.uniform(-20, 20) * s
        py = gy + rng.integers(1, 4) * 20 * s
        sk.add(seg((px, py), (px, py - 50 * s)), w=1.6, a=a, dur=0.06, adv=0.4)
        U = np.vstack([arc(px, py - 50 * s, 34 * s, 16 * s, 180, 360, 12), [(px - 34 * s, py - 50 * s)]])
        sk.add(U, w=1.8, a=a, dur=0.08, adv=0.4)
        sk.wash(U, (210, 120, 90), 0.4)
    # pilgrims: tiny head and body
    for k in range(people):
        px = x0 + rng.uniform(0.05, 0.95) * w
        py = gy + rng.integers(1, nst) * 20 * s - 2
        sk.add(ell(px, py - 26 * s, 4 * s, 4.5 * s), w=1.4, a=a, dur=0.04, adv=0.3)
        sk.add(smooth((px - 5 * s, py), (px - 3 * s, py - 18 * s), (px + 3 * s, py - 18 * s), (px + 5 * s, py)), w=1.6, a=a,
               dur=0.04, adv=0.3)
        sk.wash(np.array([(px - 5 * s, py), (px - 3 * s, py - 18 * s), (px + 3 * s, py - 18 * s), (px + 5 * s, py)]),
                [(220, 120, 110), (230, 180, 90), (226, 230, 222), (120, 160, 150)][k % 4], 0.6)
    if river:
        ry = gy + nst * 20 * s
        sk.add(seg((x0 - 60 * s, ry), (x1 + 80 * s, ry)), w=1.8, a=0.7 * a)
        sk.wash(np.array([(x0 - 60 * s, ry), (x1 + 80 * s, ry), (x1 + 80 * s, ry + 160 * s), (x0 - 60 * s, ry + 160 * s)]),
                WATER, 0.45)
        for k in range(5):
            wx = x0 + w * (0.1 + 0.2 * k)
            sk.add(wave(wx - 30 * s, wx + 30 * s, ry + (30 + 26 * (k % 3)) * s, 3 * s, 20 * s), w=1.3, a=0.6 * a, dur=0.08, adv=0.4)
        for k in range(boats):
            bx = x0 + w * (0.3 + 0.4 * k)
            by = ry + 70 * s
            B = smooth((bx - 50 * s, by - 12 * s), (bx - 30 * s, by + 6 * s), (bx + 30 * s, by + 6 * s), (bx + 50 * s, by - 12 * s))
            sk.add(B, w=2.0, a=a)
            sk.add(seg((bx - 50 * s, by - 12 * s), (bx + 50 * s, by - 12 * s)), w=1.6, a=a)
            sk.wash(np.vstack([B, B[:1]]), (150, 110, 80), 0.5)
            sk.add(ell(bx + 10 * s, by - 26 * s, 4 * s, 4.5 * s), w=1.4, a=a, dur=0.04)
            sk.add(seg((bx + 10 * s, by - 20 * s), (bx + 10 * s, by - 12 * s)), w=1.8, a=a, dur=0.04)
            sk.add(seg((bx - 10 * s, by - 24 * s), (bx - 26 * s, by + 10 * s)), w=1.4, a=a, dur=0.04)   # oar


def song_curls(u, x, y, t0, t1, s=1.0, L=60, every=0.8):
    """small curly 'song' strokes that rise from (x, y) and fade, between t0 and t1"""
    out = []
    if u < t0:
        return out
    k0 = int(max(0, (u - t0 - 3.0)) / every)
    k1 = int(min(u, t1) - t0) // 1
    for k in range(k0, int((min(u, t1) - t0) / every) + 1):
        tb = t0 + k * every
        age = u - tb
        if age < 0 or age > 3.0:
            continue
        a = min(1, age / 0.4) * max(0, 1 - age / 3.0)
        cx = x + (12 + 18 * math.sin(k * 1.7)) * s + age * 10 * s
        cy = y - age * 40 * s
        tt = np.linspace(0, 1.6 * math.pi, 22)
        rr = (5 + 3 * tt) * s
        P = np.stack([cx + rr * np.cos(tt + k), cy + rr * np.sin(tt + k) * 0.8], 1)
        n = max(2, int(len(P) * min(1, age / 0.5)))
        out.append(('s', P[:n], 1.6, 0.6 * a, L))
    return out


def dashed(P, on=14, off=10):
    """split a polyline into dashes"""
    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    out, t = [], 0.0
    while t < d[-1]:
        a, b = t, min(d[-1], t + on)
        ts = np.linspace(a, b, 4)
        out.append(np.stack([np.interp(ts, d, P[:, 0]), np.interp(ts, d, P[:, 1])], 1))
        t += on + off
    return out


def ghost(lines, a, L=6, w=1.8):
    return [('s', q, w, a, L) for P in lines for q in dashed(P)]


def sheet_poly(x0, x1, ytop, ybot, sag=10):
    return np.vstack([smooth((x0, ybot), (x0 - 4, (ytop + ybot) / 2), (x0 + 10, ytop), ((x0 + x1) / 2, ytop - sag),
                             (x1 - 10, ytop), (x1 + 4, (ytop + ybot) / 2), (x1, ybot))])


def white_sheet(P, L, a=1.0, folds=()):
    """the white sheet: occluder, line, highlight wash, pale blue-grey fold shadows"""
    out = [('f', P, a, L), ('s', np.vstack([P, P[:1]]), 2.4, a, L), ('w', P, HIC, 1.0 * a, L)]
    for F_ in folds:
        out.append(('s', F_, 1.3, 0.55 * a, L))
        out.append(('w', np.vstack([F_, F_[::-1] + (0, 10)]), (170, 185, 205), 0.3 * a, L))
    return out


def leaf_items(x, y, ang, s=1.0, L=40, a=1.0):
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([-d[1], d[0]])
    p0, p1 = np.array([x, y]) - d * 14 * s, np.array([x, y]) + d * 14 * s
    up = bez(p0, p0 + d * 6 * s + n * 7 * s, p1 - d * 6 * s + n * 5 * s, p1)
    lo = bez(p1, p1 - d * 6 * s - n * 5 * s, p0 + d * 6 * s - n * 7 * s, p0)
    P = np.vstack([up, lo])
    return [('s', P, 1.6, a, L), ('w', P, NEEM, 0.7 * a, L), ('s', seg(p0, p1), 1.0, 0.6 * a, L)]


def heap_sketch(cx, cy, rx, ry, rows, seed, s, t0, dur, layer):
    """flowers drawn in one by one, from the centre outward, over dur seconds from t0"""
    sk = Sketch(seed, speed=2400)
    sk.on(layer)
    sk.at(t0)
    n = flower_heap(sk, cx, cy, rx, ry, rows=rows, seed=seed, s=s)
    # respread item start times: each flower is a group of items with the same layer order; re-time by x distance
    its = sk.items
    out = []
    for it in its:
        P = it[1]
        c = np.asarray(P).mean(axis=0)
        k = min(1.0, abs(c[0] - cx) / max(1, rx) * 0.75 + (cy - c[1]) / max(1, ry) * 0.25)
        tt = t0 + dur * k
        out.append(it[:-2] + (tt + (it[-2] - t0) * 0.04, min(it[-1], 0.25)))
    return out


# ================================================================== S0 Glow Films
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


S0 = scene('glow', start_v=0.0, build=b_glow, cam=camk([(0.0, (1.04, 960, 560)), (4.3, (1.0, 960, 540))]),
           texts=[dict(txt='Glow Films', size=124, bold=True, x=960, y=610, t0=1.0, dur=1.0)])


# ================================================================== S1 hook and title
def b_hook(sk, S):
    sk.at(-5)
    sk.add(ell(470, 380, 44, 44), w=3.0, dur=0.01)
    sk.wash(ellpoly(470, 380, 42, 42), GOLD, 0.7, dur=0.01)
    sk.at(0.3)
    sk.on(2)
    sk.speed = 3400
    i0 = len(sk.items)
    kashi(sk, 60, 640, 700, s=0.75, gold=0.45, boats=1, people=6, spires=5, seed=4)
    sk.squeeze(i0, 0.3, 2.6)
    sk.speed = 1700
    sk.on(1)
    sk.at(S.L(T('weaver1')))
    sk.add(smooth((700, 700), (1200, 698), (2200, 702)), w=1.6, a=0.45, dur=1.2)


def d_hook(u, S):
    t = S.L(T('weaver1'))
    x = 760 + 22 * max(0, u - t - 0.8)
    return walkfig(u, kabir, x, 700, 0.3, period=1.5, amp=0.45, layer=20, seed=7, t_rev=t, bow=0.14, sheet=True,
                   alpha=S.dim(u))


S1 = scene('hook', start_v=v(T('hook')) - 0.5, build=b_hook, dyn=d_hook, seed=2)
_tt1 = S1.L(T('it1_e')) + 0.15
S1.dim = lambda u, t=_tt1: 1 - 0.75 * ss((u - t) / 0.8)
S1._cam = camk([(0.0, (1.0, 960, 540)), (_tt1, (1.3, 1150, 600))])
S1.texts = [dict(txt='Wisdom Tales', size=54, x=960, y=400, t0=_tt1 + 0.1, dur=0.7),
            dict(txt='The Last Journey to Maghar', size=108, bold=True, x=960, y=520, t0=_tt1 + 0.4, dur=1.3)]
S1.post = lambda out, u, cam: out


# ================================================================== S2a Kashi wide
DOOR2 = (1640, 640)


def b_kashi(sk, S):
    sk.at(-0.2)
    sk.on(0)
    sky_wash(sk, 520, 0.2)
    sk.on(2)
    sk.speed = 3000
    i0 = len(sk.items)
    kashi(sk, -60, 1520, 620, s=1.15, gold=0.4, boats=3, people=10, spires=6, seed=7)
    sk.squeeze(i0, -0.2, 3.2)
    # the weaver's house at the right edge of the ghats: a doorway
    sk.on(3)
    x, y = 1560, 640
    B = np.array([(x - 20, y), (x + 260, y), (x + 260, y - 230), (x - 20, y - 230)])
    sk.occ(B)
    sk.add(np.vstack([B, B[:1]]), w=2.4)
    sk.add(seg((x - 34, y - 230), (x + 274, y - 230)), w=2.8)
    D = np.vstack([seg((x + 40, y), (x + 40, y - 120)), arc(x + 80, y - 120, 40, 40, 180, 360, 14), seg((x + 120, y - 120), (x + 120, y))])
    sk.add(D, w=2.2)
    sk.wash(B, (230, 200, 150), 0.45)
    sk.wash(np.vstack([D, D[:1]]), (110, 90, 70), 0.5)
    sk.add(smooth((x - 300, y + 4), (x + 400, y + 2)), w=1.8, a=0.6)
    loom_tiny = [(x + 150, y - 40), (x + 230, y - 40)]
    sk.add(seg(*loom_tiny), w=1.6, a=0.7)
    marigold(sk, x + 200, y - 180, s=0.7)


S2 = scene('kashi', start_v=v(T('longago')) - 0.6, build=b_kashi, seed=3)
S2._cam = camk([(0.0, (1.0, 960, 540)), (S2.L(T('named')) + 0.4, (1.5, 1560, 560))])


# ================================================================== S2b / S4a the loom room
FLOOR = 760          # floor line inside the room (Kabir sits in the pit, cut off here)
STEP = 880           # the step in front, where listeners sit
KX = 740             # Kabir at the loom


def loom_side(sk, x, y, s=1.0, cloth=0.0, marigold_on=True, a=1.0):
    """pit loom seen from the side: the weaver sits in the pit at the cloth beam (x), warp runs right at chest height"""
    X = lambda px: x + px * s
    Y = lambda py: y + py * s
    sk.add(seg((X(-20), Y(-400)), (X(440), Y(-400))), w=3.0, a=a)
    for px in (-10, 420):
        sk.add(seg((X(px), Y(-410)), (X(px), Y(0))), w=3.0, a=a)
    sk.wash(np.array([(X(-14), Y(-410)), (X(-6), Y(-410)), (X(-6), Y(0)), (X(-14), Y(0))]), EARTH, 0.55)
    sk.wash(np.array([(X(416), Y(-410)), (X(424), Y(-410)), (X(424), Y(0)), (X(416), Y(0))]), EARTH, 0.55)
    # beater hanging from the frame
    sk.add(seg((X(110), Y(-400)), (X(110), Y(-120))), w=1.8, a=a)
    sk.add(seg((X(130), Y(-400)), (X(130), Y(-120))), w=1.8, a=a)
    sk.add(np.array([(X(96), Y(-120)), (X(144), Y(-120)), (X(144), Y(-70)), (X(96), Y(-70)), (X(96), Y(-120))]), w=2.2, a=a)
    for k in range(5):
        sk.add(seg((X(20), Y(-96 + 4 * k)), (X(420), Y(-112 + 2 * k))), w=1.0, a=0.5 * a, dur=0.05, adv=0.3)
    sk.add(ell(X(14), Y(-92), 14 * s, 14 * s), w=2.6, a=a)
    sk.add(ell(X(420), Y(-106), 12 * s, 12 * s), w=2.4, a=a)
    sk.add(seg((X(40), Y(0)), (X(70), Y(-24))), w=1.6, a=0.6 * a)
    if marigold_on:
        marigold(sk, X(-10), Y(-340), s=0.9 * s)


def cloth_on_loom(L, frac, s=1.0, a=1.0, x=KX + 60, y=FLOOR):
    """the woven white cloth along the warp from the cloth beam, frac 0..1 of its length"""
    if frac <= 0.01:
        return []
    x0, x1 = x + 18 * s, x + (18 + 260 * frac) * s
    yt0, yt1 = y - 104 * s, y - (104 + 8 * frac) * s
    P = np.array([(x0, yt0), (x1, yt1), (x1, yt1 + 20 * s), (x0, yt0 + 20 * s)])
    return white_sheet(P, L, a)


def room_base(sk, S, listeners=True):
    sk.on(0)
    # back wall and floor
    sk.wash(np.array([(-400, -200), (2400, -200), (2400, FLOOR), (-400, FLOOR)]), MUDW, 0.4, dur=0.01)
    sk.add(seg((-400, FLOOR), (2400, FLOOR)), w=2.2, a=0.7, dur=0.01)
    sk.wash(np.array([(-400, FLOOR), (2400, FLOOR), (2400, STEP), (-400, STEP)]), (150, 120, 90), 0.35, dur=0.01)
    # small high window with light
    W_ = np.array([(260, 180), (380, 180), (380, 290), (260, 290)])
    sk.add(np.vstack([W_, W_[:1]]), w=2.2, dur=0.01)
    sk.wash(W_, (250, 236, 190), 0.6, dur=0.01)
    sk.add(seg((320, 180), (320, 290)), w=1.6, dur=0.01)
    sk.on(4)
    loom_side(sk, KX + 60, FLOOR, s=1.0)
    # door frame at the edges
    sk.on(30)
    for xx in (40, 1880):
        sk.add(seg((xx, -200), (xx, STEP)), w=3.2, dur=0.01)
    # the step in front: a solid block that hides the listeners' legs
    Pst = np.array([(-400, STEP), (2400, STEP), (2400, 1400), (-400, 1400)])
    sk.occ(Pst)
    sk.add(seg((-400, STEP), (2400, STEP)), w=2.8, dur=0.01)
    sk.add(seg((-400, STEP + 22), (2400, STEP + 22)), w=1.6, a=0.6, dur=0.01)
    sk.wash(Pst, (200, 170, 130), 0.5, dur=0.01)


LISTEN = [('h', 0, 330, 1, 'hindus'), ('m', 0, 520, 1, 'muslims'), ('m', 2, 1330, -1, 'muslims'), ('h', 3, 1520, -1, 'hindus')]


def listeners(u, S, sway=True, layer0=40):
    out = []
    t_all = S.L(T('all'))
    for i, (g, k, x, f, key) in enumerate(LISTEN):
        t = S.L(T(key)) + (0.3 if i in (0, 2) else 0.0)
        if u < t:
            continue
        b = 0.06 + (0.05 * math.sin(2 * math.pi * (u - t_all) / 2.6 + i * 1.3) if u > t_all else 0.0)
        out += dynfig(u, t, villager(g, k, arm='namaste' if i % 2 else 'side', eyes='closed', mouth='smile'),
                      x, STEP + 150 * 0.9, layer=layer0 + i * 3, seed=30 + i, s=0.9, f=f, bow=b, speed=3200)
    return out


def b_loom(sk, S):
    sk.at(-0.3)
    room_base(sk, S)


def d_loom(u, S):
    out = []
    tw = S.L(T('wove'))
    period = 0.9
    ph = (u - tw) / period
    arm = 'hold' if (u < tw or int(ph) % 2 == 0) else 'lift'
    sing = u > tw and talking(u, [(tw, S.L(T('all_e')) + 0.6)], rate=3.0)
    kw = dict(arm=arm, stick=False, eyes='happy', mouth='open' if sing else 'smile')
    out += standfig(u, lambda **k: person('wrap', CREAM, None, 'kcap', CREAM, 'grey', SKIN_K, who='ekido', **k),
                    KX, FLOOR + 120, 1.05, layer=10, seed=8, t_rev=0.2, water=FLOOR, bow=0.1, **kw)
    frac = 0.35 + 0.25 * min(1, max(0, (u - tw) / 12))
    out += cloth_on_loom(12, frac)
    out += song_curls(u, KX + 30, FLOOR - 330, tw, S.L(T('all_e')) + 0.6, s=1.2, L=60)
    out += listeners(u, S)
    return out


S2b = scene('loom', start_v=v(T('named')) - 0.5, build=b_loom, dyn=d_loom, seed=5)
S2b._cam = camk([(0.0, (1.0, 960, 540)), (S2b.L(T('all_e')), (1.08, 960, 560))])


# ================================================================== S3 the belief
def b_belief(sk, S):
    sk.at(-0.2)
    sk.on(0)
    sky_wash(sk, 640, 0.16)
    sk.on(2)
    sk.speed = 3000
    i0 = len(sk.items)
    kashi(sk, -40, 760, 640, s=0.95, gold=0.45, boats=1, people=6, spires=5, seed=9)
    sk.squeeze(i0, -0.2, 2.4)
    sk.speed = 1700
    # ladder of light, rung by rung
    sk.on(3)
    t = S.L(T('heaven1'))
    sk.at(t - 0.4)
    lx, ly = 420, 360
    for side in (-1, 1):
        sk.add(smooth((lx + side * 30, ly), (lx + side * 26, ly - 160), (lx + side * 20, ly - 320)), w=1.6, a=0.4, dur=0.8, adv=0)
    sk.at(t)
    for k in range(7):
        yy = ly - 22 - k * 44
        ww = 29 - k * 1.4
        sk.add(seg((lx - ww, yy), (lx + ww, yy)), w=1.4, a=0.4, dur=0.12, adv=0.9)
    sk.wash(np.array([(lx - 34, ly), (lx + 34, ly), (lx + 24, ly - 330), (lx - 24, ly - 330)]), (250, 226, 150), 0.75)
    sk.wash(np.array([(lx - 70, ly + 10), (lx + 70, ly + 10), (lx + 50, ly - 350), (lx - 50, ly - 350)]), (252, 236, 180), 0.45)
    cloud_pts = smooth((lx - 120, 50), (lx - 60, 0), (lx, -10), (lx + 70, 4), (lx + 130, 50), (lx, 70), (lx - 120, 50))
    sk.add(cloud_pts, w=1.8, a=0.6)
    sk.wash(cloud_pts, (250, 226, 150), 0.55)
    # dusty Maghar on the right
    sk.on(2)
    sk.at(S.L(T('died')))
    sk.add(smooth((1100, 700), (1600, 696), (2300, 702)), w=1.8, a=0.55, dur=0.8)
    soft_wash(sk, 700, 2400, 700, 1300, DUST, 0.45, n=10, ramp=900)
    hut(sk, 1640, 700, w=240, h=130, a=0.55)
    sk.at(S.L(T('donkey')))
    donkey(sk, 1360, 760, s=1.1, f=1, head_down=False)


def d_belief(u, S):
    out = []
    td = S.L(T('donkey_e'))
    if u > td:        # ear flick and tail swish: tiny lines redrawn
        k = math.sin(max(0, u - td) * 9) * max(0, 1 - (u - td) / 1.6)
        out.append(('s', smooth((1360 - 70 * 1.1, 760 - 70 * 1.1), (1360 - 86 * 1.1 - 8 * k, 760 - 48 * 1.1), (1360 - 84 * 1.1 - 14 * k, 760 - 24 * 1.1)), 2.0, 0.0, 30))
    return out


S3 = scene('belief', start_v=v(T('believed')) - 0.6, build=b_belief, dyn=d_belief, seed=6)
S3._cam = camk([(0.0, (1.12, 700, 520)), (S3.L(T('diek')), (1.12, 700, 520)), (S3.L(T('died')) + 0.3, (1.12, 1260, 560)),
                (S3.L(T('donkey_e')) + 1.0, (1.18, 1300, 580))])


# ================================================================== S4a he folds the sheet
def b_fold(sk, S):
    sk.at(-0.3)
    room_base(sk, S)


def d_fold(u, S):
    out = []
    tf = S.L(T('folded'))
    tl = S.L(T('lastwoven'))
    old = lambda **k: kabir(**k)
    if u < tf:
        out += standfig(u, old, KX, FLOOR + 120, 1.05, layer=10, seed=8, water=FLOOR, bow=0.18, arm='hold', stick=False,
                        eyes='open', mouth='smile')
        out += cloth_on_loom(12, 0.95)
    else:
        keys = [(tf, dict(arm='lift', stick=False, eyes='open', mouth='smile', _bow=0.16)),
                (tf + 1.4, dict(arm='sheet', sheet=True, stick=False, eyes='open', mouth='smile', _bow=0.16)),
                (tl, dict(arm='sheet', sheet=True, stick=False, eyes='down', mouth='smile', _bow=0.2))]
        out += blendfig(u, keys, old, KX - 140, STEP - 10, 1.05, layer=10, seed=8, xf=0.35)
        # cloth lifting off the loom: a held sheet hanging from his hands, then gone into the fold
        a = 1 - ss((u - tf) / 0.4)
        if a > 0.01:
            out += [it if it[0] == 'f' else (it[:3] + (it[3] * a, it[4]) if it[0] in ('s', 'w') else it) for it in cloth_on_loom(12, 0.95)]
        hold = ss((u - tf) / 0.35) * (1 - ss((u - tf - 1.2) / 0.3))
        if hold > 0.01:
            hx, hy = KX - 140 + 84 * 1.05, STEP - 10 - 160 * 1.05
            P = np.vstack([[(hx - 10, hy), (hx + 70, hy - 4)], smooth((hx + 78, hy + 150), (hx + 50, hy + 160), (hx + 20, hy + 150), (hx - 6, hy + 160))])
            out += white_sheet(P, 14, a=hold, folds=[smooth((hx + 20, hy + 10), (hx + 26, hy + 80), (hx + 22, hy + 150))])
    return out


S4a = scene('fold', start_v=v(T('old')) - 0.6, build=b_fold, dyn=d_fold, seed=5)
S4a._cam = camk([(0.0, (1.2, 860, 560)), (S4a.L(T('folded')), (1.25, 820, 580)), (S4a.L(T('setoff')) + 0.4, (1.3, 760, 600))])
S4a.post = lambda out, u, cam: tint(out, 0.06, DUSK)


# ================================================================== S4b he sets off
def b_setoff(sk, S):
    sk.at(-0.3)
    sk.on(0)
    sky_wash(sk, 700, 0.18)
    ground(sk, 760, col=DUST, a=0.22)
    sk.on(2)
    x, y = 240, 760
    B = np.array([(x - 260, y), (x + 140, y), (x + 140, y - 300), (x - 260, y - 300)])
    sk.occ(B)
    sk.add(np.vstack([B, B[:1]]), w=2.6)
    sk.add(seg((x - 280, y - 300), (x + 160, y - 300)), w=3.0)
    D = np.vstack([seg((x - 40, y), (x - 40, y - 170)), arc(x + 20, y - 170, 60, 60, 180, 360, 16), seg((x + 80, y - 170), (x + 80, y))])
    sk.add(D, w=2.4)
    sk.wash(B, WALL, 0.45)
    sk.wash(np.vstack([D, D[:1]]), (110, 90, 70), 0.55)
    sk.on(1)
    sk.add(smooth((-200, 600), (-100, 520), (-120, 440)), w=0.1, a=0.0)
    # the road runs right
    sk.add(smooth((400, 790), (1200, 800), (2400, 806)), w=1.6, a=0.5)
    sk.add(smooth((400, 820), (1200, 846), (2400, 870)), w=1.4, a=0.35)


def d_setoff(u, S):
    t0 = 0.5
    x = 280 + 70 * max(0, u - t0)
    return walkfig(u, kabir, min(x, 1500), 800, 1.0, period=1.5, amp=0.45, layer=20, seed=7, bow=0.16, sheet=True, arm='stick',
                   mouth='smile', eyes='open')


S4b = scene('setoff', start_v=v(T('setoff')) - 0.4, build=b_setoff, dyn=d_setoff, seed=7)
S4b._cam = camk([(0.0, (1.15, 700, 560)), (S4b.L(T('tomaghar_e')) + 0.4, (1.0, 1000, 540))])


# ================================================================== S5 friends
def b_edge(sk, S, far=False):
    sk.at(-0.3)
    sk.on(0)
    sky_wash(sk, 700, 0.18)
    ground(sk, 800, col=DUST, a=0.2)
    sk.on(2)
    spire(sk, 90, 800, h=330, w=110, col=KGOLD, wa=0.45)
    spire(sk, 260, 800, h=250, w=90, col=KGOLD, wa=0.45)
    B = np.array([(-200, 800), (40, 800), (40, 640), (-200, 640)])
    sk.add(np.vstack([B, B[:1]]), w=2.2)
    sk.wash(B, (236, 214, 170), 0.4)
    sk.add(smooth((340, 806), (1200, 812), (2400, 820)), w=1.6, a=0.5)


FRIENDS = [('h', 0, 'reach'), ('m', 2, 'side'), ('h', 2, 'side'), ('m', 4, 'namaste')]


def d_friends(u, S):
    out = []
    tw = S.L(T('why'))
    tt = S.L(T('throw'))
    # Kabir: stopped, then turns to face them
    f = 1 if u < tw else -1
    al = 1.0
    out += standfig(u, kabir, 1300, 820, 0.95, f=f, layer=20, seed=7, bow=0.16, sheet=True, arm='stick',
                    mouth='smile' if u > tw + 0.6 else 'flat', eyes='open')
    for i, (g, k, arm) in enumerate(FRIENDS):
        xe = 880 - i * 150
        t_in = -0.2 + i * 0.25
        x = xe - max(0, 2.6 - (u - t_in)) * 220
        walking = u - t_in < 2.6
        mouth = 'open' if (i == 0 and talking(u, [(tt - 0.1, tt + 1.2)], rate=4)) else 'flat'
        kw = dict(arm=arm if not walking else 'side', eyes='wide' if i else 'open', mouth=mouth,
                  brow='raised' if i == 0 else 'soft')
        if walking:
            out += walkfig(u, lambda **kk: villager(g, k, **kk), x, 820 + i * 14, 0.9, period=0.8, amp=0.7, layer=30 - i * 3,
                           seed=40 + i, **kw)
        else:
            out += standfig(u, lambda **kk: villager(g, k, **kk), x, 820 + i * 14, 0.9, layer=30 - i * 3, seed=40 + i,
                            bow=0.06 if i == 0 else 0.0, **kw)
    return out


S5 = scene('friends', start_v=v(T('friends')) - 0.5, build=b_edge, dyn=d_friends, seed=8, cam=(1.0, 960, 560))


# ================================================================== S6a Kabir's answer, close
def b_close(sk, S):
    sk.at(-0.3)
    sk.on(0)
    sky_wash(sk, 900, 0.2)
    ground(sk, 1020, col=DUST, a=0.2)


def d_close(u, S):
    out = []
    ts, tl = S.L(T('smiled')), S.L(T('iflives'))
    keys = [(0.0, dict(arm='stick', eyes='open', mouth='flat', sheet=True)),
            (ts + 0.3, dict(arm='stick', eyes='happy', mouth='smile', sheet=True)),
            (tl + 0.2, dict(arm='chest', stick=False, eyes='happy', mouth='smile', sheet=True))]
    out += blendfig(u, keys, kabir, 1340, 1160, 2.6, f=-1, layer=20, seed=7, bow=0.1, xf=0.3)
    return out


def post_close(out, u, cam, S=None):
    tl = S6a.L(T('iflives'))
    g = ss((u - tl - 0.3) / 1.5)
    if g <= 0:
        return out
    yy, xx = grid()
    sx, sy = to_screen((1340 - 34 * 2.6, 1160 - 214 * 2.6), cam)
    r = 150 * cam[0]
    m = np.exp(-((xx - sx) ** 2 + (yy - sy) ** 2) / (r * r)) * 0.22 * g
    warm = np.array([1.0, 0.93, 0.74], np.float32)
    return out * (1 - m[..., None]) + out * warm[None, None, :] * m[..., None]


S6a = scene('close', start_v=v(T('smiled')) - 0.5, build=b_close, dyn=d_close, seed=9)
S6a._cam = camk([(0.0, (1.0, 960, 540)), (S6a.L(T('whatm_e')) + 1.0, (1.08, 1000, 530))])
S6a.post = post_close
S6a.texts = [dict(txt='What is Kashi,', size=80, x=560, y=300, t0=S6a.L(T('whatk')), dur=0.9),
             dict(txt='and what is Maghar?', size=80, x=560, y=400, t0=S6a.L(T('whatm')), dur=1.1)]


# ================================================================== S6b the second question
def d_two(u, S):
    out = []
    tc, tw = S.L(T('ifcity')), S.L(T('whatleft'))
    keys = [(0.0, dict(arm='stick', eyes='happy', mouth='smile', sheet=True)),
            (tc + 0.4, dict(arm='reach', stick=False, eyes='happy', mouth='smile', sheet=True)),
            (tw + 0.2, dict(arm='cup', stick=False, eyes='happy', mouth='smile', sheet=True))]
    out += blendfig(u, keys, kabir, 1350, 900, 1.25, f=-1, layer=20, seed=7, bow=0.12, xf=0.3)
    soft = u > tw + 1.0
    out += standfig(u, lambda **k: villager('h', 0, **k), 620, 900, 1.15, layer=24, seed=40, arm='side',
                    brow='soft' if soft else 'raised', mouth='smile' if soft else 'flat', eyes='open')
    out += standfig(u, lambda **k: villager('m', 2, **k), 450, 910, 1.15, layer=22, seed=41, arm='side',
                    brow='soft', mouth='smile' if u > tw + 1.4 else 'flat', eyes='open')
    return out


def b_two(sk, S):
    sk.at(-0.3)
    sk.on(0)
    sky_wash(sk, 700, 0.18)
    ground(sk, 900, col=DUST, a=0.2)
    sk.on(2)
    spire(sk, 120, 840, h=300, w=100, col=KGOLD, wa=0.4, a=0.7)
    spire(sk, 300, 860, h=230, w=80, col=KGOLD, wa=0.4, a=0.7)


S6b = scene('two', start_v=v(T('ifcity')) - 0.4, build=b_two, dyn=d_two, seed=10)
S6b._cam = camk([(0.0, (1.12, 960, 600)), (S6b.L(T('whatleft_e')) + 1.5, (1.2, 1000, 590))])


# ================================================================== S7 the road to Maghar
RD = 800              # road line


def b_road(sk, S):
    sk.at(-20)
    sk.on(0)
    sk.add(smooth((-400, RD), (1800, RD - 4), (3600, RD + 2), (5200, RD)), w=1.8, a=0.6)
    sk.wash(np.array([(-400, RD), (5200, RD), (5200, 1500), (-400, 1500)]), (196, 186, 140), 0.25)
    sk.on(1)
    fields(sk, 60, RD + 40, 6, 2, cw=150, ch=60, skew=30, a=0.8)
    fields(sk, 1200, RD - 120, 5, 2, cw=130, ch=50, skew=-20, a=0.6)
    # a well
    wx = 1500
    sk.add(ell(wx, RD - 10, 60, 16), w=2.2)
    sk.add(seg((wx - 60, RD - 10), (wx - 60, RD - 70)), w=2.2)
    sk.add(seg((wx + 60, RD - 10), (wx + 60, RD - 70)), w=2.2)
    sk.add(ell(wx, RD - 70, 60, 16), w=2.2)
    sk.add(seg((wx - 50, RD - 70), (wx - 50, RD - 150)), w=2.0)
    sk.add(seg((wx + 50, RD - 70), (wx + 50, RD - 150)), w=2.0)
    sk.add(seg((wx - 64, RD - 150), (wx + 64, RD - 150)), w=2.4)
    sk.wash(np.vstack([arc(wx, RD - 40, 60, 46, 0, 360, 30)]), (180, 160, 130), 0.4)
    # one roadside tree
    neem(sk, 2400, RD, h=300, wash=0.45)
    marigold(sk, 1800, RD + 10, s=0.8)
    sk.on(1)
    soft_wash(sk, 2000, 5200, RD, 1500, DUST, 0.3, n=10, ramp=1500)
    # Maghar appears as the narration names it
    t_s, t_n = S.L(T('stream')), S.L(T('neem'))
    sk.at(t_s)
    sk.add(wave(3300, 4300, RD + 80, 6, 90), w=1.8, dur=0.8)
    sk.add(wave(3280, 4320, RD + 110, 6, 90, phase=1.0), w=1.6, dur=0.8)
    sk.wash(np.array([(3290, RD + 78), (4310, RD + 78), (4310, RD + 112), (3290, RD + 112)]), WATER, 0.45)
    sk.at(t_n)
    sk.on(3)
    neem(sk, 3460, RD, h=420)
    sk.on(2)
    hut(sk, 4000, RD, w=260, h=150)
    donkey(sk, 4300, RD + 30, s=0.7, f=-1)


def d_road(u, S):
    out = []
    x = _kx7(u)
    out += walkfig(u, kabir, x, RD + 6, 0.36, period=1.1, amp=0.5, layer=20, seed=7, bow=0.16, sheet=True)
    # dotted ghosts: a wide river, then tall temples, each fading
    for key, lines in (('noriver', [wave(3150, 4500, RD + 60, 4, 140), wave(3150, 4500, RD + 180, 4, 140, phase=1.4)]),
                       ('notemple', [np.vstack([[(3900 + dx - 40, RD - 40), (3900 + dx - 36, RD - 220), (3900 + dx, RD - 330),
                                                 (3900 + dx + 36, RD - 220), (3900 + dx + 40, RD - 40)]]) for dx in (-220, 0, 220)])):
        t = S.L(T(key))
        a = ss((u - t) / 0.3) * (1 - ss((u - t - 1.0) / 0.6))
        if a > 0.01:
            out += ghost(lines, 0.55 * a, L=6)
    return out


def post_road(out, u, cam):
    k = ss(u / 14.0)
    col = tuple(int(a + (b - a) * k) for a, b in zip((250, 228, 160), (240, 180, 165)))
    return tint(out, 0.16 + 0.06 * k, col)


S7 = scene('road', start_v=v(T('walked')) - 0.5, build=b_road, dyn=d_road, seed=11)
def _kx7(u):
    S = S7
    return env(u, [(0.0, (300.0,)), (S.L(T('noriver')), (3100.0,)), (S.L(T('neem_e')) + 0.5, (3620.0,)),
                   (S.L(T('there')), (3700.0,))])[0]


def _cam7(u):
    return (1.0, min(max(960, _kx7(u) + 300), 3820), 560)


S7._cam = _cam7
S7.post = post_road


# ================================================================== S8a inside the hut
CY = 880               # cot feet line


def lying_kabir(eyes='open'):
    """only the head and beard, turned to face up, resting on a pillow; the sheet is drawn by the scene"""
    F = kabir(arm=None, stick=False, eyes=eyes, mouth='smile')
    G = figs_mg.Fig()
    for p in F.parts:
        if p['g'] == 'head':
            q = dict(p)
            q['P'] = rot(p['P'], np.array([14, -262.0]), -math.pi / 2)
            q['P'] = q['P'] + np.array([0, 262 - 20])
            q['g'] = 'body'
            G.parts.append(q)
    return G


def b_hutin(sk, S):
    sk.at(-0.3)
    sk.on(0)
    sk.wash(np.array([(-400, -200), (2400, -200), (2400, 1400), (-400, 1400)]), MUDW, 0.42, dur=0.01)
    sk.add(seg((-400, CY), (2400, CY)), w=2.0, a=0.6, dur=0.01)
    W_ = np.array([(300, 260), (440, 260), (440, 380), (300, 380)])
    sk.add(np.vstack([W_, W_[:1]]), w=2.2, dur=0.01)
    sk.wash(W_, (250, 236, 190), 0.6, dur=0.01)
    sk.wash(np.array([(300, 380), (440, 380), (760, CY), (420, CY)]), (250, 236, 190), 0.28, dur=0.01)
    # doorway right, evening outside
    D = np.vstack([seg((1500, CY), (1500, 420)), arc(1590, 420, 90, 70, 180, 360, 16), seg((1680, 420), (1680, CY))])
    sk.add(D, w=2.6, dur=0.01)
    sk.wash(np.vstack([D, D[:1]]), (240, 180, 150), 0.5, dur=0.01)
    sk.add(seg((1500, 700), (1680, 700)), w=1.2, a=0.4, dur=0.01)
    sk.on(5)
    cot(sk, 760, CY, w=640)
    # pillow
    sk.on(6)
    Pp = smooth((470, CY - 64), (480, CY - 96), (560, CY - 100), (580, CY - 66), (470, CY - 64))
    sk.occ(Pp)
    sk.add(Pp, w=2.0)
    sk.wash(Pp, (220, 200, 170), 0.4)


def d_hutin(u, S):
    out = []
    tld, tdr, tcl = S.L(T('laydown')), S.L(T('drew')), S.L(T('closed'))
    sit_a = 1 - ss((u - tld) / 0.5)
    if sit_a > 0.01:      # seated on the cot edge, sheet across his lap
        out += dynfig(u, None, kabir(arm='hold', stick=False, eyes='open', mouth='smile'), 900, CY - 60 + 150,
                      layer=10, seed=7, s=1.0, bow=0.12, water=CY - 60, alpha=sit_a, xf=True)
        P = np.array([(860, CY - 90), (990, CY - 96), (1000, CY - 60), (850, CY - 60)])
        out += white_sheet(P, 12, a=sit_a)
    if u > tld:
        a = ss((u - tld) / 0.5)
        out += dynfig(u, None, lying_kabir('closed' if u > tcl + 0.3 else 'open'), 520, CY - 76, layer=8, seed=7, s=0.95,
                      alpha=a, xf=True)
        # the sheet: a long low shape; its top edge rises from chest to chin on "drew the white sheet"
        k = ss((u - tdr) / 1.2)
        xl = 600 - 40 * k
        top = smooth((xl, CY - 64), (xl + 20, CY - 104), (720, CY - 112), (900, CY - 104), (1040, CY - 96), (1060, CY - 64))
        P = np.vstack([top, [(1060, CY - 58), (xl, CY - 58)]])
        out += white_sheet(P, 12, a=a, folds=[smooth((760, CY - 104), (800, CY - 80), (820, CY - 62)),
                                              smooth((940, CY - 100), (960, CY - 80), (990, CY - 62))])
    return out


S8a = scene('hutin', start_v=v(T('there')) - 0.5, build=b_hutin, dyn=d_hutin, seed=12)
S8a._cam = camk([(0.0, (1.3, 860, 680)), (S8a.L(T('closed_e')), (1.12, 1000, 600))])
S8a.post = lambda out, u, cam: tint(out, 0.1 + 0.06 * ss(u / 8), DUSK)


# ================================================================== S8b / S9 outside the hut
HX, HY = 960, 820          # hut centre, ground


def hut_front(sk, door_dark=True):
    sk.at(-30)
    sk.on(0)
    sky_wash(sk, HY, 0.18)
    ground(sk, HY, col=DUST, a=0.25)
    sk.on(2)
    neem(sk, 1300, HY - 10, h=520, wash=0.5)
    sk.on(3)
    w, h = 520, 260
    wall = np.array([(HX - w / 2, HY), (HX + w / 2, HY), (HX + w / 2 - 8, HY - h), (HX - w / 2 + 8, HY - h)])
    sk.occ(wall)
    sk.add(np.vstack([wall, wall[:1]]), w=2.8)
    sk.wash(wall, (210, 170, 120), 0.5)
    roof = smooth((HX - w / 2 - 60, HY - h + 14), (HX - w / 4, HY - h - 90), (HX, HY - h - 140), (HX + w / 4, HY - h - 90),
                  (HX + w / 2 + 60, HY - h + 14))
    rp = np.vstack([roof, [(HX + w / 2 + 60, HY - h + 14), (HX - w / 2 - 60, HY - h + 14)]])
    sk.occ(rp)
    sk.add(roof, w=3.0)
    sk.add(seg((HX - w / 2 - 60, HY - h + 14), (HX + w / 2 + 60, HY - h + 14)), w=2.6)
    for k in range(17):
        xx = HX - w / 2 - 40 + k * (w + 80) / 16
        top = np.interp(xx, roof[:, 0], roof[:, 1])
        sk.add(seg((xx, top + 6), (xx + 8, HY - h + 10)), w=1.2, a=0.55, dur=0.03, adv=0.3)
    sk.wash(rp, (200, 170, 100), 0.55)
    D = np.array([(HX - 90, HY), (HX - 90, HY - 190), (HX + 90, HY - 190), (HX + 90, HY)])
    sk.add(D, w=2.6)
    sk.wash(D, (90, 70, 60), 0.62)
    sk.add(seg((HX - 120, HY + 4), (HX + 120, HY + 4)), w=2.0, a=0.7)


def mound(L, a=1.0):
    """the white sheet seen through the doorway: a smooth low hump, never a body outline"""
    P = np.vstack([smooth((HX - 80, HY - 12), (HX - 60, HY - 40), (HX, HY - 52), (HX + 60, HY - 40), (HX + 80, HY - 12)),
                   [(HX + 80, HY - 8), (HX - 80, HY - 8)]])
    return white_sheet(P, L, a)


def b_dusk(sk, S):
    sk.at(-0.3)
    hut_front(sk)


def d_dusk(u, S):
    out = mound(12, 0.9)
    tl = S.L(T('lasttime'))
    t = u - tl
    if t > 0:
        p = min(1.0, t / 2.6)
        x = 1250 + 60 * math.sin(p * 3 * math.pi) - 200 * p
        y = 380 + p * (HY + 2 - 380)
        ang = 0.6 * math.sin(p * 3 * math.pi) if p < 1 else 0.1
        out += leaf_items(x, y, ang, s=1.2, L=40)
    return out


S8b = scene('dusk', start_v=v(T('lasttime')) - 0.3, build=b_dusk, dyn=d_dusk, seed=13)
S8b._cam = camk([(0.0, (1.1, 1000, 560)), (S8b.L(T('lasttime_e')) + 2.6, (1.0, 960, 540))])
S8b.post = lambda out, u, cam: tint(out, 0.22, DUSK)


GROUP_X = [(-1, 'h', [(560, 0), (430, 1), (300, 2), (180, 3)]), (1, 'm', [(1420, 0), (1550, 1), (1680, 3), (1800, 2)])]


def group_items(u, S, side, mode, t_in=None, lean=0.0, talk=None, pose=None, layer0=30):
    """mode: walk_in | stand. side -1 = Hindus (left, face right), +1 = Muslims (right, face left)"""
    out = []
    f = 1 if side < 0 else -1
    g = 'h' if side < 0 else 'm'
    for i, (x, k) in enumerate(dict((s_, l) for s_, _, l in [(e[0], e[1], e[2]) for e in GROUP_X])[side]):
        y = HY + 10 + (i % 2) * 18
        kw = dict(arm='side', eyes='down', mouth='flat', brow='soft')
        if pose:
            kw.update(pose(i))
        if talk and i == 0 and talking(u, talk, rate=4):
            kw['mouth'] = 'open'
        s = 0.95
        lay = layer0 + (3 - i) * 3 + (0 if side < 0 else 20)
        if mode == 'walk_in' and u < t_in + 3.0:
            xx = x - f * 360 * (1 - ss((u - t_in) / 3.0))
            out += walkfig(u, lambda **kk: villager(g, k, **kk), xx, y, s, f=f, period=1.3, amp=0.5, layer=lay, seed=50 + i + (0 if side < 0 else 10), bow=0.1, **kw)
        else:
            out += standfig(u, lambda **kk: villager(g, k, **kk), x, y, s, f=f, layer=lay, seed=50 + i + (0 if side < 0 else 10), bow=lean if i < 2 else lean * 0.5, **kw)
    return out


def b_gather(sk, S):
    sk.at(-0.3)
    hut_front(sk)


def d_gather(u, S):
    out = mound(12)
    tq = S.L(T('sadly'))
    up = u > tq + 0.2
    pose = lambda i: dict(eyes='open' if up else 'down', brow='raised' if (up and i < 2) else 'soft')
    out += group_items(u, S, -1, 'walk_in', t_in=0.3, pose=pose)
    out += group_items(u, S, 1, 'walk_in', t_in=0.6, pose=pose)
    return out


S9 = scene('gather', start_v=v(T('gathered')) - 0.5, build=b_gather, dyn=d_gather, seed=14, cam=(1.0, 960, 560))


# ================================================================== S10 / S11 "He was ours"
def d_ours(u, S, side):
    out = mound(12)
    key, say = ('ours1', 'fire') if side < 0 else ('ours2', 'earth')
    t0, t1 = S.L(T(key)), S.L(T(say + '_e'))
    pose = lambda i: dict(arm='chest' if i == 0 else 'side', eyes='open' if i == 0 else 'down', brow='soft',
                          mouth='flat')
    out += group_items(u, S, side, 'stand', talk=[(t0, t1)], pose=pose)
    out += group_items(u, S, -side, 'stand', pose=lambda i: dict(eyes='down'))
    return out


def post_ours(out, u, cam, S, side, col):
    t = S.L(T('fire' if side < 0 else 'earth'))
    g = ss((u - t + 0.2) / 1.2)
    if g <= 0:
        return out
    yy, xx = grid()
    cx = 400 if side < 0 else 1580
    sx, sy = to_screen((cx, HY - 300), cam)
    r = 260 * cam[0]
    m = np.exp(-((xx - sx) ** 2 + (yy - sy) ** 2) / (r * r)) * 0.3 * g
    c = 1 - np.array(col, np.float32) / 255.0
    return out * (1 - m[..., None] * c[None, None, :])


S10 = scene('ours1', start_v=v(T('ours1')) - 0.4, build=b_gather, dyn=lambda u, S: d_ours(u, S, -1), seed=14)
S10._cam = camk([(0.0, (1.3, 520, 640)), (S10.L(T('fire_e')) + 1.0, (1.38, 540, 635))])
S10.post = lambda out, u, cam: post_ours(out, u, cam, S10, -1, (240, 160, 80))
S11 = scene('ours2', start_v=v(T('ours2')) - 0.4, build=b_gather, dyn=lambda u, S: d_ours(u, S, 1), seed=14)
S11._cam = camk([(0.0, (1.3, 1460, 640)), (S11.L(T('earth_e')) + 1.0, (1.38, 1440, 635))])
S11.post = lambda out, u, cam: post_ours(out, u, cam, S11, 1, (150, 140, 95))


# ================================================================== S12 the voices rose
_MEM = {}


def memory_items(a):
    if 'm' not in _MEM:
        sk = Sketch(77, speed=4000)
        sk.on(60)
        sk.at(-10)
        cx, cy = 960, 250
        sk.add(np.vstack([ellpoly(cx, cy, 230, 120)]), w=1.6, a=0.7)
        loom_side(sk, cx - 40, cy + 100, s=0.42, marigold_on=False)
        place(sk, person('wrap', CREAM, None, 'kcap', CREAM, 'grey', SKIN_K, who='ekido', arm='hold', eyes='happy', mouth='open'),
              cx - 70, cy + 100 + 140 * 0.42, s=0.42, bow=0.1, water=cy + 100)
        _MEM['m'] = at_time(sk.items, 1e9)
    return fade(_MEM['m'], a)


def d_rose(u, S):
    out = mound(12)
    tr, tal, tram, trah, tq, ts = (S.L(T(k)) for k in ('rose', 'allhis', 'ram', 'rahim', 'quarrel', 'secret'))
    tend = S.L(T('secret_e'))
    lean = 0.2 * ss((u - tr) / 2.0) * (1 - 0.6 * ss((u - tal) / 1.0)) + 0.12 * ss((u - tq) / 1.0)
    lean *= (1 - ss((u - tend - 0.2) / 0.6))
    talk_win = [(tr, tal - 0.2), (tq, tend)]
    for side, tn in ((-1, tram), (1, trah)):
        def pose(i, side=side, tn=tn):
            straight = tn <= u <= tn + 1.6 and i == 0
            if straight:
                return dict(arm='chest', eyes='open', brow='soft', mouth='flat')
            return dict(arm='reach' if (i < 2 and lean > 0.08) else 'side', eyes='open', brow='raised' if lean > 0.08 else 'soft',
                        mouth='flat')
        out += group_items(u, S, side, 'stand', lean=lean, talk=talk_win if u < tend else None, pose=pose)
    a = ss((u - tal) / 0.8) * (1 - ss((u - tend - 0.2) / 0.8)) * 0.45
    if a > 0.01:
        out += memory_items(a)
    return out


S12 = scene('rose', start_v=v(T('rose')) - 0.4, build=b_gather, dyn=d_rose, seed=14)
S12._cam = camk([(0.0, (1.0, 960, 540)), (S12.L(T('secret')), (1.0, 960, 540)), (S12.L(T('secret_e')) + 1.0, (1.5, 960, 680))])


# ================================================================== S13 the sheet is lifted
CX13, CY13 = 960, 840


def b_lift(sk, S):
    sk.at(-0.5)
    sk.on(0)
    sk.wash(np.array([(-400, -200), (2400, -200), (2400, 1400), (-400, 1400)]), (90, 70, 60), 0.35, dur=0.01)
    sk.on(2)
    # cot weave fills the middle
    x0, x1, y0, y1 = 520, 1400, 700, 900
    sk.add(np.vstack([[(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]]), w=3.0, dur=0.01)
    for k in range(18):
        xx = x0 + 20 + k * (x1 - x0 - 40) / 17
        sk.add(seg((xx, y0 + 6), (xx + 30, y1 - 6)), w=1.2, a=0.5, dur=0.01)
        sk.add(seg((xx + 30, y0 + 6), (xx, y1 - 6)), w=1.2, a=0.35, dur=0.01)
    sk.wash(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), (210, 180, 130), 0.5, dur=0.01)


def d_lift(u, S):
    out = []
    tl, tse, tlg, ti2, th, tfl, tn = (S.L(T(k)) for k in ('atlast', 'sheet_e', 'legend', 'it2_e', 'heap', 'flowers_e', 'nobody'))
    # faces at the frame edges: two each side, cropped
    wide = u > tlg
    soft = u > tn
    eyes = 'open' if soft else ('wide' if wide else 'down')
    mouth = 'smile' if soft else ('open' if (wide and u < tfl + 1.0) else 'flat')
    for j, (g, k, x, y, f) in enumerate([('h', 0, 180, 1400, 1), ('h', 1, 40, 1460, 1), ('m', 0, 1740, 1400, -1), ('m', 3, 1880, 1460, -1)]):
        out += standfig(u, lambda **kk: villager(g, k, **kk), x, y, 1.6, f=f, layer=60 + j, seed=70 + j, arm='side', eyes=eyes,
                        mouth=mouth, brow='raised' if wide and not soft else 'soft', bow=0.15)
    # the sheet: lifted at a corner by a plain hand from the bottom, then drawn away up and left
    lift = ss((u - tl - 0.6) / 0.8)
    away = ss((u - tse) / 1.0)
    if away < 0.999:
        base = np.vstack([smooth((560, 880), (548, 800), (600, 720), (960, 700), (1320, 720), (1372, 800), (1360, 880)),
                          [(560, 880)]])
        P = base.copy()
        # bottom-right corner lifts toward the hand
        wgt = np.clip((P[:, 0] - 900) / 460, 0, 1) * np.clip((P[:, 1] - 700) / 180, 0, 1)
        P = P + wgt[:, None] * np.array([-140, -160]) * lift
        P = P + np.array([-900, -700]) * away
        out += white_sheet(P, 30, a=1 - 0.3 * away, folds=[smooth((800, 720) + np.array([-900, -700]) * away, (820, 800), (800, 870)),
                                                            smooth((1100, 720) + np.array([-900, -700]) * away, (1120, 800), (1100, 870))])
        # the hand and sleeve
        ha = ss((u - tl) / 0.4) * (1 - ss((u - tse - 0.4) / 0.5))
        if ha > 0.01:
            hx, hy = 1360 - 140 * lift - 900 * away, 880 - 160 * lift - 700 * away
            out += fade(dynfig(u, None, _hand_fig(), hx, hy + 30, layer=34, seed=5, s=1.6, f=-1), ha)
    # flowers, one by one from the centre outward
    if u > th - 0.1:
        if 'heap' not in S.__dict__:
            S.heap = heap_sketch(CX13, CY13, 330, 150, 6, 21, 1.9, th, 5.0, 40)
        out += at_time(S.heap, u)
    return out


def _hand_fig():
    F = figs_mg.Fig()
    figs_mg._hand(F, 0, -10, SKINS[2])
    sl = np.array([(-90, -24), (-6, -20), (-6, 6), (-90, 12)])
    F.occ(sl)
    F.s(seg((-90, -24), (-6, -20)), w=2.4)
    F.s(seg((-90, 12), (-6, 6)), w=2.4)
    F.s(seg((-6, -20), (-6, 6)), w=1.8)
    F.wash(sl, (232, 226, 210), 0.5)
    return F


S13 = scene('lift', start_v=v(T('atlast')) - 0.8, build=b_lift, dyn=d_lift, seed=15)
S13._cam = camk([(0.0, (1.0, 960, 760)), (S13.L(T('heap')), (1.0, 960, 760)), (S13.L(T('nobody_e')) + 0.5, (0.92, 960, 720))])


# ================================================================== S14a sharing the flowers
SH_CX, SH_CY = 960, 880


def b_share(sk, S):
    sk.at(-0.3)
    sk.on(0)
    sky_wash(sk, 700, 0.15)
    ground(sk, 760, col=DUST, a=0.22)
    sk.on(2)
    for (cx, col) in ((620, (214, 178, 120)), (1300, (150, 170, 190))):
        C = np.vstack([smooth((cx - 120, SH_CY + 30), (cx - 130, SH_CY - 10), (cx + 130, SH_CY - 14), (cx + 120, SH_CY + 30)),
                       [(cx - 120, SH_CY + 30)]])
        sk.add(C, w=2.2)
        sk.wash(C, col, 0.5)


def d_share(u, S):
    out = []
    tq, thf, the = S.L(T('quietly')), S.L(T('halffire')), S.L(T('halfearth'))
    if '_shc' not in S.__dict__:
        S.L_ = at_time(heap_sketch(SH_CX - 70, SH_CY, 120, 70, 4, 31, 1.0, -10, 0.1, 40), 1e9)
        S.R_ = at_time(heap_sketch(SH_CX + 70, SH_CY, 120, 70, 4, 32, 1.0, -10, 0.1, 50), 1e9)
        S.BL = at_time(heap_sketch(620, SH_CY + 10, 90, 40, 3, 33, 0.9, -10, 0.1, 60), 1e9)
        S.BR = at_time(heap_sketch(1300, SH_CY + 10, 90, 40, 3, 34, 0.9, -10, 0.1, 70), 1e9)
        S.__dict__['_shc'] = True
    aL = 1 - ss((u - thf) / 0.8)
    aR = 1 - ss((u - the) / 0.8)
    if aL > 0.01:
        out += fade(S.L_, aL)
    if aR > 0.01:
        out += fade(S.R_, aR)
    if 1 - aL > 0.01:
        out += fade(S.BL, 1 - aL)
    if 1 - aR > 0.01:
        out += fade(S.BR, 1 - aR)
    give = tq + 0.6 <= u <= thf
    bowed = u > the + 0.9
    out += standfig(u, lambda **k: villager('h', 0, **k), 640, 770, 1.0, f=1, layer=20, seed=50,
                    arm='lift' if give else 'side', eyes='closed' if bowed else 'down', mouth='smile',
                    bow=0.25 if bowed else 0.12)
    out += standfig(u, lambda **k: villager('m', 0, **k), 1280, 770, 1.0, f=-1, layer=22, seed=60,
                    arm='cup' if give else 'side', eyes='closed' if bowed else 'down', mouth='smile',
                    bow=0.25 if bowed else 0.12)
    if give:      # a handful passing across
        p = ss((u - tq - 0.6) / 1.6)
        x = 740 + (1180 - 740) * p
        y = 610 - 40 * math.sin(math.pi * p)
        sk = Sketch(9)
        sk.on(50)
        sk.at(-10)
        marigold(sk, x, y, 0.8)
        rose(sk, x + 16, y + 8, 0.7)
        jasmine(sk, x - 14, y + 8, 0.7)
        out += at_time(sk.items, 1e9)
    return out


S14 = scene('share', start_v=v(T('quietly')) - 0.4, build=b_share, dyn=d_share, seed=16)
S14._cam = camk([(0.0, (1.2, 960, 700)), (S14.L(T('halfearth_e')) + 1.0, (1.15, 960, 690))])


# ================================================================== S14b / S15 today: a shrine and a tomb
TY = 820


def b_today(sk, S):
    sk.at(-0.3)
    sk.on(0)
    sky_wash(sk, TY, 0.2)
    ground(sk, TY, col=DUST, a=0.22)
    sk.on(1)
    sk.at(-8)
    neem(sk, 960, TY - 40, h=470, wash=0.45)
    sk.on(2)
    t = S.L(T('shrine')) if S.name == 'today' else -5
    sk.at(t)
    spd = sk.speed
    sk.speed = 900
    t_a = sk.t
    spire(sk, 760, TY, h=300, w=120, col=(226, 214, 190), wa=0.4)
    t_b = sk.t
    sk.at(t)
    dome_tomb(sk, 1170, TY, w=220, h=280)
    sk.speed = spd
    sk.on(3)
    for (x, sd) in ((760, 5), (1170, 6)):
        sk.at(t + 1.2)
        for j, fx in enumerate((-40, -14, 12, 38)):
            (marigold, rose, jasmine, marigold)[j](sk, x + fx * 1.4, TY + 14, 1.4)
    sk.at(-5)
    sk.add(wave(300, 1650, TY + 140, 6, 110), w=1.6, a=0.8)
    sk.add(wave(280, 1660, TY + 170, 6, 110, phase=1.0), w=1.4, a=0.7)
    sk.wash(np.array([(290, TY + 136), (1660, TY + 136), (1660, TY + 172), (290, TY + 172)]), WATER, 0.4)


S14b = scene('today', start_v=v(T('today')) - 0.4, build=b_today, seed=17)
S14b._cam = camk([(0.0, (1.25, 960, 640)), (S14b.L(T('sbs_e')) + 1.2, (1.1, 960, 590))])


def d_close15(u, S):
    out = []
    t = S.L(T('nocity'))
    sk = Sketch(19, speed=2000)
    sk.on(40)
    sk.at(t + 0.3)
    P = np.array([(260, 950), (600, 936), (624, 1050), (270, 1066)])
    sk.occ(P)
    sk.add(np.vstack([P, P[:1]]), w=2.4)
    sk.wash(P, HIC, 1.0)
    sk.add(seg((266, 1000), (612, 988)), w=1.2, a=0.55)
    sk.wash(np.array([(266, 1000), (612, 988), (624, 1050), (270, 1066)]), (170, 185, 205), 0.3)
    sk.on(41)
    marigold(sk, 350, 975, 1.7)
    rose(sk, 440, 992, 1.5)
    jasmine(sk, 530, 966, 1.5)
    marigold(sk, 580, 1010, 1.3)
    out += at_time(sk.items, u)
    te = S.L(T('enough'))
    if u > te:
        a = ss((u - te) / 0.6)
        cx, cy, r = 1660, 160, 20
        Pst = []
        for k in range(11):
            rr = r if k % 2 == 0 else r * 0.45
            an = math.radians(-90 + k * 36)
            Pst.append((cx + rr * math.cos(an), cy + rr * math.sin(an)))
        Pst = np.array(Pst)
        out += [('s', Pst, 2.2, a, 50), ('w', Pst, GOLD, 0.85 * a, 50)]
    return out


S15 = scene('close15', start_v=v(T('nocity')) - 0.4, build=b_today, dyn=d_close15, seed=17)
S15._cam = camk([(0.0, (1.1, 960, 590)), (S15.L(T('everyone_e')) + 2.0, (1.0, 960, 560))])
S15.post = lambda out, u, cam: tint(out, 0.3 * ss(u / 6.0), NIGHT, glows=((760, TY + 10, 110), (1170, TY + 10, 110)), cam=cam)
S15.texts = [dict(txt='He left only flowers.', size=92, x=960, y=110, t0=S15.L(T('leftonly')), dur=1.0)]


# ================================================================== S16 end card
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


S16 = scene('end', start_v=v(T('subscribe')) - 0.6, build=b_end, seed=24)
S16.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S16.L(T('subscribe')) + 0.55, dur=1.0)]
