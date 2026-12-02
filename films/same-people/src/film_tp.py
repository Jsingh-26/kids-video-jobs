"""Wisdom Tales: The Same Kind of People. 16:9, 24 fps, pen line + soft wash. Machinery from The Last Journey to Maghar."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ink2
from ink2 import (W, H, Sketch, at_time, render_items, compose, seg, poly, arc, ell, ellpoly, bez, quad, smooth,
                  wave, rot, clip_below, clip_poly_below, plen, cut)
from figs_mg import *
from figs_tp import *
from figs_mg import _hand
from figs_tp import T2COL, GIRLDRESS, loaf_lines, head_bust, arch_poly, counter, stall, town, shade_pool, big_tree, SKIN_GIRL, BREAD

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


# ================================================================== The Same Kind of People: shared world
GY = 830                 # foreground ground line (the tree, the old man, the travellers)
HZ = 640                 # far ground line (the town wall)
TOWN_X, TOWN_S = 1560, 0.62
TREE_X = 420
OLD_X, OLD_Y, OLD_S = 480, GY + 22, 0.95
GIRL_X, GIRL_Y, GIRL_S = 640, GY + 30, 0.85
ROAD = (214, 186, 140)
SHADEC = (110, 130, 165)
LEAFC = (112, 152, 92)
GATE_C = (TOWN_X, HZ - 110 * TOWN_S)       # the middle of the arch


def road_poly():
    """the road: wide at the bottom of the frame, narrowing to the town gate"""
    gx = TOWN_X
    left = smooth((560, 1180), (820, 900), (1240, 740), (gx - 40, HZ + 4))
    right = smooth((gx + 40, HZ + 4), (1580, 740), (1640, 900), (1760, 1180))
    return left, right


def world(sk, t0=-50, town_col=None, sky=(165, 195, 222), sky_a=0.22, ground_a=0.32):
    """the main location: sky, far fields, the walled town and its gate, the road, the old tree and its shade"""
    sk.at(t0)
    sk.on(0)
    sky_wash(sk, HZ - 40, a=sky_a, col=sky)
    # far ground and the near ground
    sk.add(smooth((-600, HZ), (600, HZ - 4), (1400, HZ + 2), (2600, HZ - 2)), w=1.8, a=0.5)
    soft = [(HZ, GY, 0.14), (GY, 1800, 0.3)]
    for (ya, yb, a) in soft:
        sk.wash(np.array([(-800, ya), (2800, ya), (2800, yb), (-800, yb)]), DUST, a * ground_a / 0.3)
    hills = smooth((-600, HZ - 30), (200, HZ - 70), (700, HZ - 40), (1100, HZ - 60), (1700, HZ - 80), (2600, HZ - 40))
    sk.add(hills, w=1.6, a=0.45)
    sk.wash(np.vstack([hills, [(2600, HZ), (-600, HZ)]]), (176, 190, 160), 0.22)
    sk.on(1)
    town(sk, TOWN_X, HZ, s=TOWN_S, gate_col=town_col or GATEW)
    sk.on(2)
    L, R = road_poly()
    sk.add(L, w=2.2, a=0.75)
    sk.add(R, w=2.2, a=0.75)
    sk.wash(np.vstack([L, R]), ROAD, 0.35)
    rng = np.random.default_rng(9)
    for k in range(26):                 # pebbles and ruts
        tt = rng.uniform(0.05, 0.95)
        y = HZ + 20 + (1080 - HZ) * tt ** 1.4
        xl = np.interp(y, L[::-1, 1], L[::-1, 0]); xr = np.interp(y, R[:, 1], R[:, 0])
        x = rng.uniform(xl + 20, xr - 20)
        L_ = 6 + 14 * tt
        sk.add(seg((x, y), (x + L_, y + 1)), w=1.2, a=0.45, dur=0.03, adv=0.3)
    tufts(sk, -100, 520, GY + 60, 10, a=0.6)
    tufts(sk, 1780, 2100, 900, 6, a=0.6, seedoff=3)
    sk.on(3)
    shade_pool(sk, TREE_X + 10, GY + 22, 330, 46, SHADEC, 0.42)
    big_tree(sk, TREE_X, GY)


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
COLD = (150, 160, 175)
WARMG = (240, 196, 110)
DAWN = (230, 214, 200)
T1Y, T2Y = GY + 40, GY + 40
T1X, T2X = 930, 800          # where each traveller stops: the first in the sun, the second in the shade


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


def old_at(u, keys, layer=30, t_rev=None, extra=None, tilt=0.0, x=None):
    return posed(u, keys, old_man, OLD_X if x is None else x, OLD_Y, OLD_S, 1, layer=layer, seed=11, t_rev=t_rev,
                 extra=extra, tilt=tilt, waist=-90, pivot=(8, -90), neck=OLD_NECK)


def girl_at(u, keys, layer=22, t_rev=None, extra=None, tilt=0.0):
    return posed(u, keys, girl, GIRL_X, GIRL_Y, GIRL_S, 1, layer=layer, seed=13, t_rev=t_rev, extra=extra, tilt=tilt,
                 waist=-80, pivot=(0, -80), neck=GIRL_NECK)


def trav_at(u, which, keys, x, y=None, s=1.0, f=-1, layer=40, t_rev=None, extra=None, bow=0.0):
    return posed(u, keys, lambda **kw: traveller(which, **kw), x, T1Y if y is None else y, s, f, layer=layer,
                 seed=17 + which, t_rev=t_rev, extra=extra, bow=bow)


def walk_trav(u, which, x, y, s, f, layer=40, alpha=1.0, **kw):
    return walkfig(u, lambda **k: traveller(which, **k), x, y, s, f=f, period=1.2, amp=0.6, layer=layer, seed=17 + which,
                   alpha=alpha, **kw)


def to_gate(u, t0, t1, x0, y0=None):
    """walk from (x0, ground) right along the foreground to the road, then up the road into the gate:
    returns (x, y, s, k)"""
    y0 = T1Y if y0 is None else y0
    k = min(1.0, max(0.0, (u - t0) / max(1e-6, t1 - t0)))
    p = [(x0, y0, 1.0), (1290, y0 - 20, 0.92), (1440, 720, 0.52), (TOWN_X - 4, HZ + 2, 0.22)]
    d = [0.0]
    for a, b in zip(p, p[1:]):
        d.append(d[-1] + math.hypot(b[0] - a[0], (b[1] - a[1]) * 2.2))
    L = k * d[-1]
    for i in range(3):
        if L <= d[i + 1] or i == 2:
            f = (L - d[i]) / max(1e-6, d[i + 1] - d[i])
            a, b = p[i], p[i + 1]
            return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, k


def path(u, t0, t1, p0, p1, ease=False):
    k = (ss if ease else (lambda z: min(1.0, max(0.0, z))))((u - t0) / max(1e-6, t1 - t0))
    return tuple(a + (b - a) * k for a, b in zip(p0, p1)), k


def bubble(cx, cy, r, mood, col, a, L=60, lean=1):
    """a thought picture: a soft cloud with three small heads; dots trailing toward the thinker"""
    out = []
    circ = [(cx - r * 0.55, cy + r * 0.1, r * 0.55), (cx, cy - r * 0.25, r * 0.65), (cx + r * 0.6, cy + r * 0.05, r * 0.55),
            (cx + r * 0.05, cy + r * 0.35, r * 0.6)]
    P = cloud_outline(circ, (cx, cy))
    out.append(('f', P, a, L))
    out.append(('w', P, col, 0.5 * a, L))
    out.append(('s', P, 2.0, 0.8 * a, L))
    for k, (dx, dy, rr) in enumerate(((-r * 0.9 * lean, r * 0.95, 9), (-r * 1.15 * lean, r * 1.25, 6))):
        out.append(('s', ell(cx + dx, cy + dy, rr, rr), 1.8, 0.8 * a, L))
    for k, hx in enumerate((-r * 0.5, 0.0, r * 0.5)):
        lines, occp = head_bust(cx + hx, cy - r * 0.05 + (8 if k == 1 else 0), s=1.25, mood=mood, f=(1 if k == 0 else -1))
        out.append(('f', occp, a, L + 1 + k))
        out.append(('w', occp, (226, 196, 160), 0.35 * a, L + 1 + k))
        for ln in lines:
            out.append(('s', ln, 2.0, a, L + 1 + k))
    return out


def cloud_outline(circles, c, n=160):
    pts = []
    for k in range(n):
        th = 2 * math.pi * k / n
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


def flicks(u, t0, x, y, f=-1, L=50):
    """two quick dust flicks off a sleeve"""
    out = []
    for k in range(3):
        tt = u - (t0 + 0.35 * k)
        if 0 <= tt <= 0.6:
            a = 1 - tt / 0.6
            for j in range(3):
                ang = -0.6 + 0.5 * j
                p0 = np.array([x + f * 10, y - 4 * j])
                d = np.array([f * math.cos(ang), math.sin(ang)])
                out.append(('s', np.vstack([p0 + d * (8 + 30 * tt), p0 + d * (18 + 40 * tt)]), 1.6, 0.7 * a, L))
            out.append(('w', ellpoly(x + f * (30 + 40 * tt), y - 10, 16 + 30 * tt, 10 + 16 * tt), (200, 180, 140), 0.4 * a, L))
    return out


def post_tint(col, s0, s1=None, t0=0.0, t1=1.0):
    def p(out, u, cam, S=None):
        s = s0 if s1 is None else s0 + (s1 - s0) * ss((u - t0) / max(1e-6, t1 - t0))
        return tint(out, s, col)
    return p


def build_world(**kw):
    def b(sk, S):
        world(sk, -50, **kw)
    return b


# ================================================================== S0 Glow Films
S0 = scene('glow', start_v=0.0, build=b_glow, cam=camk([(0.0, (1.04, 960, 560)), (4.3, (1.0, 960, 540))]),
           texts=[dict(txt='Glow Films', size=124, bold=True, x=960, y=610, t0=1.0, dur=1.0)])


# ================================================================== S1 hook: two men, one gate, two towns
HG = (960, 900)          # the gate in the hook, big
HS = 1.7


def b_hook(sk, S):
    sk.at(S.L(T('hook')) - 0.3)
    sk.on(0)
    sky_wash(sk, 700, a=0.18)
    ground(sk, HG[1], col=DUST, a=0.28)
    sk.on(1)
    town(sk, HG[0], HG[1], s=HS)
    sk.squeeze(0, S.L(T('hook')) - 0.3, S.L(T('hook')) + 2.6)


def arch_split(u, S):
    """the inside of the arch: grey on the left, gold on the right, from "did not arrive in the same town" """
    k = ss((u - S.L(T('notsame')) - 0.2) / 1.2)
    if k <= 0:
        return []
    A = arch_poly(HG[0], HG[1], HS)
    Lp = np.array([p for p in A if p[0] <= HG[0] + 0.5] + [(HG[0], HG[1])])
    Rp = np.array([(HG[0], HG[1])] + [p for p in A if p[0] >= HG[0] - 0.5])
    return [('w', Lp, COLD, 0.75 * k, 5), ('w', Rp, WARMG, 0.8 * k, 5)]


def d_hook(u, S):
    out = arch_split(u, S)
    # the two men walk in from the left, one after the other, and pass into the arch
    for which, ta, tb in ((1, S.L(T('hook')) + 0.6, S.L(T('afternoon_e')) if 'afternoon_e' in TIMES else S.L(T('hook')) + 4.4),
                          (2, S.L(T('hook')) + 2.2, S.L(T('notsame')) + 0.6)):
        if u < ta:
            continue
        (x,), k = path(u, ta, tb, (-120,), (HG[0] - 20,))
        alpha = 1 - ss((x - (HG[0] - 160)) / 140)
        if alpha > 0.01:
            out += walk_trav(u, which, x, HG[1] + 6, 1.15, 1, layer=10 + which, alpha=alpha,
                             eyes='open', mouth='frown' if which == 1 else 'smile', brow='stern' if which == 1 else 'soft',
                             arm='side' if which == 1 else 'stick')
    return out


S1 = scene('hook', start_v=V('hook') - 0.5, build=b_hook, dyn=d_hook, seed=2, speed=2600)
_tt = S1.L(T('notsame_e')) + 0.5
S1.dim = lambda u, t=_tt: 1 - 0.72 * ss((u - t) / 0.8)
S1._cam = camk([(0.0, (1.0, 960, 560)), (S1.L(T('notsame')), (1.12, 960, 620)), (_tt, (1.3, 960, 600))])
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=420, t0=_tt + 0.1, dur=0.7),
            dict(txt='You Get How You See', size=124, bold=True, x=960, y=540, t0=_tt + 0.4, dur=1.3)]


# ================================================================== S2 the tree, the old man and his granddaughter
def b_est(sk, S):
    world(sk, S.L(T('outside')) - 0.4)
    # draw-in: the sky and ground washes wait for their lines; the tree draws on "wide old tree"
    sk.squeeze(0, S.L(T('outside')) - 0.4, S.L(T('tree')) + 2.2)


def d_est(u, S):
    t_rev = S.L(T('oldman')) - 0.2
    return (girl_at(u, [(-100, dict(eyes='open', mouth='smile'))], t_rev=S.L(T('grand')) - 0.2) +
            old_at(u, [(-100, dict(eyes='open', mouth='flat'))], t_rev=t_rev))


S2 = scene('establish', start_v=V('outside') - 0.6, build=b_est, dyn=d_est, seed=3, speed=3800)
S2._cam = camk([(0.0, (1.3, 1450, 520)), (S2.L(T('tree')), (1.0, 960, 540)), (S2.L(T('watch_e')) + 0.6, (1.05, 900, 560))])


# ================================================================== S3 the first traveller
def d_t1(u, S):
    ta, tb = S.L(T('first')) - 1.6, S.L(T('slap')) + 0.3
    out = []
    if u < tb:
        (x,), _ = path(u, ta, tb, (2000,), (T1X,))
        out += walk_trav(u, 1, x, T1Y, 1.0, -1, eyes='open', mouth='frown', brow='angry', arm='side')
    else:
        q1 = (S.L(T('q1')), S.L(T('q1_e')))
        out += trav_at(u, 1, [(-100, dict(eyes='open', mouth='frown', brow='angry', arm='side'))], T1X,
                       extra=lambda u: dict(mouth=mouth_at(u, 'frown', [q1])))
        out += flicks(u, S.L(T('slap')) + 0.1, T1X - 30, T1Y - 170)
    q2 = (S.L(T('q2')), S.L(T('q2_e')))
    tilt = lambda u: -0.06 * ss((u - S.L(T('studied'))) / 0.8)
    out += old_at(u, [(-100, dict(eyes='open', mouth='flat', brow='soft'))], extra=lambda u: dict(mouth=mouth_at(u, 'flat', [q2])), tilt=tilt)
    gk = [(-100, dict(eyes='open', mouth='smile')), (S.L(T('notgreet')), dict(eyes='open', mouth='flat'))]
    out += girl_at(u, gk, tilt=lambda u: 0.05 * ss((u - S.L(T('notgreet'))) / 0.6))
    return out


S3 = scene('first', start_v=V('first') - 0.5, build=build_world(), dyn=d_t1, seed=3)
S3._cam = camk([(0.0, (1.05, 900, 560)), (S3.L(T('first')) + 1.5, (1.3, 760, 640)), (S3.L(T('q1')), (1.35, 720, 650)), (S3.L(T('q2_e')), (1.4, 700, 650))])


# ================================================================== S4 "Cheats and gossips"
def d_t1b(u, S):
    talk = [(S.L(T('cheats')), S.L(T('glad1_e')))]
    ak = [(-100, dict(eyes='open', mouth='frown', brow='angry', arm='side')),
          (S.L(T('cheats')) + 0.1, dict(eyes='open', mouth='frown', brow='angry', arm='reach')),
          (S.L(T('glad1')), dict(eyes='open', mouth='frown', brow='angry', arm='side'))]
    out = trav_at(u, 1, ak, T1X, extra=lambda u: dict(mouth=mouth_at(u, 'frown', talk)))
    out += old_at(u, [(-100, dict(eyes='open', mouth='flat'))], tilt=-0.06)
    out += girl_at(u, [(-100, dict(eyes='open', mouth='flat'))], tilt=0.05)
    k = ss((u - S.L(T('cheats')) - 0.2) / 0.7)
    if k > 0:
        out += bubble(1120, 330, 120, 'sharp', COLD, k, lean=1)
    return out


S4 = scene('cheats', start_v=V('cheats') - 0.4, build=build_world(), dyn=d_t1b, seed=3)
S4._cam = camk([(0.0, (1.4, 700, 650)), (6.5, (1.62, 760, 620))])


# ================================================================== S5 "the same kind of people here"; he goes in
def d_t1c(u, S):
    out = []
    say = [(S.L(T('sorry')), S.L(T('same1_e')))]
    nod = lambda u: -0.06 + 0.1 * math.sin(math.pi * min(1, max(0, (u - S.L(T('nodded')) - 0.3) / 0.7))) \
        + 0.1 * math.sin(math.pi * min(1, max(0, (u - S.L(T('nodded')) - 1.0) / 0.7)))
    out += old_at(u, [(-100, dict(eyes='open', mouth='flat'))], extra=lambda u: dict(mouth=mouth_at(u, 'flat', say)), tilt=nod)
    out += girl_at(u, [(-100, dict(eyes='open', mouth='flat'))], tilt=0.05)
    tg, tw, te = S.L(T('grunted')), S.L(T('wentin')) - 0.6, S.L(T('wentin_e')) + 1.0
    if u < tg + 0.4:
        out += trav_at(u, 1, [(-100, dict(eyes='open', mouth='frown', brow='angry', arm='side'))], T1X)
    else:
        x, y, s, k = to_gate(u, tg + 0.4, te + 1.2, T1X)
        alpha = 1 - ss((k - 0.86) / 0.14)
        if alpha > 0.01:
            out += walk_trav(u, 1, x, y, s, 1, eyes='open', mouth='frown', brow='angry', arm='side', alpha=alpha)
    k = 1 - ss((u - S.L(T('nodded'))) / 0.8)
    if k > 0:
        out += bubble(1120, 330, 120, 'sharp', COLD, k)
    return out


S5 = scene('goesin', start_v=V('nodded') - 0.4, build=build_world(), dyn=d_t1c, seed=3)
S5._cam = camk([(0.0, (1.62, 760, 620)), (S5.L(T('grunted')), (1.5, 760, 620)),
                (S5.L(T('wentin_e')) + 1.2, (1.15, 1180, 580))])


# ================================================================== S6 the second traveller, an hour later
LATER = lambda out, u, cam, S=None: tint(out, 0.08, (245, 200, 140))


def d_t2(u, S):
    ta, tb = S.L(T('second')) - 1.6, S.L(T('shade')) + 0.4
    out = []
    thank = (S.L(T('thanked')), S.L(T('thanked_e')))
    if u < tb:
        (x,), _ = path(u, ta, tb, (2050,), (T2X,))
        out += walk_trav(u, 2, x, T2Y, 1.0, -1, eyes='open', mouth='smile', brow='soft', arm='stick')
    else:
        bow = lambda u: 0.16 * math.sin(math.pi * min(1, max(0, (u - thank[0]) / 0.9))) \
            + 0.22 * ss((u - S.L(T('bread'))) / 0.6) * (1 - ss((u - S.L(T('child1_e')) + 0.2) / 0.6))
        tb_, tc = S.L(T('broke')), S.L(T('child1')) - 0.3
        keys = [(-100, dict(eyes='open', mouth='smile', brow='soft', arm='stick')),
                (tb_ - 0.1, dict(eyes='open', mouth='smile', brow='soft', arm='chest', bread='whole')),
                (tb_ + 1.2, dict(eyes='open', mouth='smile', brow='soft', arm='down', bread='half')),
                (tc + 0.5, dict(eyes='open', mouth='smile', brow='soft', arm='chest', bread='half'))]
        out += trav_at(u, 2, keys, T2X, extra=lambda u: dict(mouth=mouth_at(u, 'smile', [thank])), bow=bow)
    out += old_at(u, [(-100, dict(eyes='open', mouth='smile'))], tilt=-0.05)
    tc = S.L(T('child1')) - 0.3
    out += girl_at(u, [(-100, dict(eyes='open', mouth='smile')), (tc, dict(eyes='open', mouth='smile', arm='point')),
                       (tc + 0.5, dict(eyes='happy', mouth='smile', arm='bread', bread=True))],
                   tilt=lambda u: -0.08 * ss((u - tc + 0.6) / 0.5))
    return out


S6 = scene('second', start_v=V('hour') - 0.5, build=build_world(), dyn=d_t2, seed=3, post=LATER)
S6._cam = camk([(0.0, (1.15, 1180, 580)), (S6.L(T('second')), (1.3, 760, 640)), (S6.L(T('shade_e')), (1.35, 720, 650)),
                (S6.L(T('broke')), (2.0, 740, 660)), (S6.L(T('child1_e')) + 0.4, (2.05, 730, 660))])


# ================================================================== S7 the same question; "Good people"
def d_t2b(u, S):
    out = []
    q = [(S.L(T('q3')), S.L(T('q3_e')))]
    talk = [(S.L(T('good')), S.L(T('hurt_e')))]
    out += old_at(u, [(-100, dict(eyes='open', mouth='smile'))], extra=lambda u: dict(mouth=mouth_at(u, 'smile', q)), tilt=-0.05)
    ak = [(-100, dict(eyes='open', mouth='smile', brow='soft', arm='chest', bread='half'))]
    out += trav_at(u, 2, ak, T2X, extra=lambda u: dict(mouth=mouth_at(u, 'smile', talk)))
    out += girl_at(u, [(-100, dict(eyes='happy', mouth='smile', arm='bread', bread=True)),
                       (S.L(T('q3')), dict(eyes='open', mouth='smile', arm='bread', bread=True))], tilt=-0.08)
    k = ss((u - S.L(T('good')) - 0.1) / 0.7)
    if k > 0:
        out += bubble(1000, 320, 120, 'kind', WARMG, k)
    return out


S7 = scene('goodpeople', start_v=V('asked') - 0.4, build=build_world(), dyn=d_t2b, seed=3, post=LATER)
S7._cam = camk([(0.0, (2.05, 730, 660)), (S7.L(T('q3_e')), (1.5, 680, 600)), (S7.L(T('hurt_e')) + 1.0, (1.6, 690, 600))])


# ================================================================== S8 "The same kind of people live here." (card 1)
def d_t2c(u, S):
    out = []
    say = [(S.L(T('beglad')), S.L(T('same2_e')))]
    ok = [(-100, dict(eyes='open', mouth='smile', arm='knee')), (S.L(T('beglad')) + 0.2, dict(eyes='open', mouth='smile', arm='reach')),
          (S.L(T('same2_e')) + 0.8, dict(eyes='open', mouth='smile', arm='knee'))]
    out += old_at(u, ok, extra=lambda u: dict(mouth=mouth_at(u, 'smile', say)), tilt=-0.05)
    out += girl_at(u, [(-100, dict(eyes='open', mouth='smile', arm='bread', bread=True))])
    tw = S.L(T('same2_e')) + 0.3
    if u < tw:
        out += trav_at(u, 2, [(-100, dict(eyes='open', mouth='smile', brow='soft', arm='stick'))], T2X)
    else:
        x, y, s, k = to_gate(u, tw, tw + 7.0, T2X)
        out += walk_trav(u, 2, x, y, s, 1, eyes='open', mouth='smile', brow='soft', arm='stick')
    k = 1 - ss((u - S.L(T('beglad'))) / 0.8)
    if k > 0:
        out += bubble(1000, 320, 120, 'kind', WARMG, k)
    return out


S8 = scene('card1', start_v=V('beglad') - 0.4, build=build_world(), dyn=d_t2c, seed=3, post=LATER)
S8._cam = camk([(0.0, (1.6, 690, 600)), (S8.L(T('same2_e')) + 1.5, (1.3, 760, 590))])
S8.texts = [dict(knock=True, txt='The same kind of people live here.', size=84, x=1280, y=150, t0=S8.L(T('same2')),
                 dur=max(0.9, T('same2_e') - T('same2')))]


# ================================================================== S9 the child's question
def d_child(u, S):
    out = []
    tw = S8.L(T('same2_e')) + 0.3 + S8.start - S.start
    x, y, s_, k = to_gate(u, tw, tw + 7.0, T2X)
    if k < 1:
        out += walk_trav(u, 2, x, y, s_, 1, eyes='open', mouth='smile', brow='soft', arm='stick',
                         alpha=1 - ss((k - 0.86) / 0.14))
    ask = [(S.L(T('grandf')), S.L(T('why_e')))]
    gk = [(-100, dict(eyes='open', mouth='smile', arm='bread', bread=True)),
          (S.L(T('frowned')), dict(eyes='open', mouth='flat', brow='stern', arm='bread', bread=True)),
          (S.L(T('grandf')) - 0.3, dict(eyes='open', mouth='flat', brow='stern', arm='bread', bread=True, _f=-1))]
    out += girl_at(u, gk, extra=lambda u: dict(mouth=mouth_at(u, 'flat', ask)), tilt=-0.04)
    out += old_at(u, [(-100, dict(eyes='open', mouth='smile')), (S.L(T('why_e')) + 0.3, dict(eyes='happy', mouth='smile'))],
                  tilt=lambda u: 0.07 * ss((u - S.L(T('grandf'))) / 0.8))
    return out


S9 = scene('child', start_v=V('gone') - 0.4, build=build_world(), dyn=d_child, seed=3, post=post_tint((245, 200, 140), 0.1))
S9._cam = camk([(0.0, (1.3, 760, 590)), (S9.L(T('frowned')), (2.2, 560, 690)), (S9.L(T('why_e')) + 1.0, (2.35, 560, 690))])


# ================================================================== S10 "It is not the place." (card 2)
def d_answer(u, S):
    say = [(S.L(T('gave')), S.L(T('lookat_e')))]
    ok = [(-100, dict(eyes='happy', mouth='smile', arm='knee')),
          (S.L(T('notplace')) - 0.3, dict(eyes='open', mouth='smile', arm='raise'))]
    out = old_at(u, ok, extra=lambda u: dict(mouth=mouth_at(u, 'smile', say)), tilt=0.07)
    out += girl_at(u, [(-100, dict(eyes='open', mouth='flat', arm='bread', bread=True, _f=-1)),
                       (S.L(T('lookat_e')) + 0.5, dict(eyes='open', mouth='smile', arm='bread', bread=True, _f=-1))], tilt=-0.04)
    return out


S10 = scene('answer', start_v=V('gave') - 0.4, build=build_world(), dyn=d_answer, seed=3, post=post_tint((245, 196, 130), 0.14))
S10._cam = camk([(0.0, (2.35, 560, 690)), (S10.L(T('notplace')), (2.7, 520, 680)), (S10.L(T('lookat_e')) + 2.0, (2.8, 520, 680))])
S10.texts = [dict(knock=True, txt='It is not the place.', size=82, x=960, y=110, t0=S10.L(T('notplace')),
                  dur=max(0.8, T('notplace_e') - T('notplace'))),
             dict(knock=True, txt='It is the way you look at it.', size=82, x=960, y=215, t0=S10.L(T('lookat')),
                  dur=max(1.0, T('lookat_e') - T('lookat')))]


# ================================================================== S11 the baker and his queue
SX, SY = 1100, 900       # the counter, middle of its front edge


def bakery(sk, x, y, s=1.0, queue=5):
    stall(sk, x, y, s)


def b_street(sk, S):
    sk.at(-50)
    sk.on(0)
    sky_wash(sk, 560, a=0.16)
    ground(sk, SY, col=DUST, a=0.3)
    # houses across the street
    for k, (hx, hw, hh) in enumerate(((-200, 260, 300), (120, 300, 360), (480, 240, 280), (1500, 320, 340), (1880, 260, 300))):
        house(sk, hx, SY - 170, w=hw, h=hh, roof=0, door=True)
    sk.on(1)
    stall(sk, SX, SY)


def d_street(u, S):
    out = []
    # the baker, head down, handing loaves over his counter
    out += posed(u, [(-100, dict(eyes='down', mouth='flat', arm='lift'))], baker, SX + 40, SY - 4, 1.0, -1, layer=8, seed=21,
                 bow=lambda u: 0.12 + 0.04 * math.sin(u * 2.2))
    # the queue, waiting; heads turning a little
    for i, qx in enumerate((SX - 360, SX - 480, SX - 600, SX - 720, SX - 840)):
        out += standfig(u, villager, qx, SY + 30, 0.95, f=1, layer=30 - i, seed=40 + i, group='h' if i % 2 else 'm', i=i + 1,
                        eyes='open', mouth='flat', arm='side')
    # the counter in front of the baker
    sk = Sketch(9, speed=1e9)
    sk.on(12)
    sk.at(-10)
    counter(sk, SX, SY)
    out += at_time(sk.items, 1e9)
    return out


S11 = scene('queue', start_v=V('soitwas') - 0.5, build=b_street, dyn=d_street, seed=6)
S11._cam = camk([(0.0, (1.25, 500, 640)), (S11.L(T('without_e')) + 0.4, (1.15, 980, 620))])


# ================================================================== S12 the same stall, seen two ways
HALF = 0.95
LC, RC = (500, 960), (1460, 960)      # each half's counter


def half_stall(sk, c, t0):
    """the stall and the street behind it, at half size, centred in one half of the frame"""
    sk.at(t0)
    x, y = c
    sk.on(0)
    sk.wash(np.array([(x - 500, 0), (x + 460, 0), (x + 460, y), (x - 500, y)]), (180, 200, 220), 0.12)
    sk.add(seg((x - 490, y), (x + 450, y)), w=1.6, a=0.6)
    sk.wash(np.array([(x - 500, y), (x + 460, y), (x + 460, 1080), (x - 500, 1080)]), DUST, 0.3)
    for (hx, hw, hh) in ((-470, 250, 330), (-210, 230, 400), (40, 250, 360), (300, 140, 300)):
        house(sk, x + hx, y - 150, w=hw, h=hh, roof=0, door=False)
    sk.on(1)
    stall(sk, x, y, HALF)


def b_split(sk, S):
    half_stall(sk, LC, S.L(T('firstsaw')) - 0.5)
    sk.squeeze(0, S.L(T('firstsaw')) - 0.5, S.L(T('firstsaw')) + 0.9)
    n = len(sk.items)
    half_stall(sk, RC, S.L(T('secondsaw')) - 0.3)
    sk.squeeze(n, S.L(T('secondsaw')) - 0.3, S.L(T('secondsaw')) + 0.9)
    sk.at(S.L(T('secondsaw')) - 0.4)
    sk.on(60)
    sk.add(seg((960, 40), (960, 1040)), w=2.4, a=0.8, dur=0.5)


def half_counter(c, z=1.0):
    sk = Sketch(9, speed=1e9)
    sk.on(12)
    sk.at(-10)
    counter(sk, c[0], c[1], HALF * z)
    return at_time(sk.items, 1e9)


def d_split(u, S):
    out = []
    z = HALF
    t1, t2 = S.L(T('firstsaw')), S.L(T('secondsaw'))
    # left: the first traveller snatches his loaf; by morning he is gone
    out += posed(u, [(-100, dict(eyes='down', mouth='flat', arm='lift'))], baker, LC[0] + 30, LC[1] - 4, z, -1, layer=8, seed=21,
                 bow=0.14)
    out += half_counter(LC)
    if u >= t1 - 0.2:
        tg = S.L(T('gonemorn'))
        if u < tg + 0.2:
            ak = [(-100, dict(eyes='open', mouth='frown', brow='angry', arm='side')),
                  (t1 + 0.5, dict(eyes='open', mouth='frown', brow='angry', arm='reach'))]
            out += trav_at(u, 1, ak, LC[0] - 300 * HALF - 70, y=LC[1] + 30, s=z, f=1, layer=30, bow=-0.04)
        else:
            (x,), k = path(u, tg + 0.2, tg + 2.6, (LC[0] - 300 * HALF - 70,), (LC[0] - 600,))
            out += walk_trav(u, 1, x, LC[1] + 30, z, -1, alpha=1 - ss((k - 0.6) / 0.4), eyes='open', mouth='frown',
                             brow='angry', arm='side')
    # right: the second traveller sees a tired man, thanks him, and is smiled at
    if u >= t2 - 0.3:
        tl = S.L(T('lookedup'))
        bk = [(-100, dict(eyes='down', mouth='flat', arm='lift')), (tl + 0.1, dict(eyes='open', mouth='smile', arm='lift'))]
        out += posed(u, bk, baker, RC[0] + 30, RC[1] - 4, z, -1, layer=8, seed=21,
                     bow=lambda u: 0.14 * (1 - ss((u - tl) / 0.6)))
        out += half_counter(RC)
        th = S.L(T('thanked2'))
        bow = lambda u: 0.16 * math.sin(math.pi * min(1, max(0, (u - th) / 1.0)))
        out += trav_at(u, 2, [(-100, dict(eyes='open', mouth='smile', brow='soft', arm='chest'))], RC[0] - 300 * HALF - 70, y=RC[1] + 30, s=z,
                       f=1, layer=30, bow=bow, extra=lambda u: dict(mouth=mouth_at(u, 'smile', [(th, th + 0.6)])))
    return out


def p_split(out, u, cam, S=None):
    yy, xx = grid()
    t1, t2 = S1x.L(T('firstsaw')), S1x.L(T('secondsaw'))
    kl = ss((u - t1 - 0.6) / 1.2)
    left = (xx < 960).astype(np.float32)
    if kl > 0:
        out = drain(out, 0.85 * kl, keep=1 - left)
        out = multiply(out, left, COLD, 0.22 * kl)
    kd = ss((u - S1x.L(T('gonemorn')) - 0.6) / 2.0)
    if kd > 0:
        out = multiply(out, left, DAWN, 0.25 * kd)
    kr = ss((u - t2 - 0.6) / 1.2) * 0.5 + 0.5 * ss((u - S1x.L(T('lookedup'))) / 1.2)
    if kr > 0:
        out = multiply(out, 1 - left, WARMG, 0.26 * kr)
    return out


def drain(out, k, keep=None):
    """k 0 = full colour, 1 = bare ink on paper. keep: HxW mask (1 = colour kept)"""
    pc = np.array([247, 244, 236], np.float32)
    if keep is None and k <= 0.001:
        return out
    lum = (out[..., 0] * 0.3 + out[..., 1] * 0.59 + out[..., 2] * 0.11) / 244.0
    grey = lum[..., None] * pc[None, None, :]
    if keep is None:
        return out * (1 - k) + grey * k
    kk = (k * (1 - keep))[..., None]
    return out * (1 - kk) + grey * kk


def multiply(out, mask, col, a=1.0):
    c = np.array(col, np.float32) / 255.0
    T_ = 1 - (mask * a)[..., None] * (1 - c)[None, None, :]
    return out * T_


S1x = scene('split', start_v=V('firstsaw') - 0.5, build=b_split, dyn=d_split, seed=7, post=p_split, speed=3000)
S1x._cam = (1.0, 960, 540)


# ================================================================== S14 dusk: "A road can take you to a new town." (card 3)
def d_dusk(u, S):
    out = old_at(u, [(-100, dict(eyes='open', mouth='smile'))], tilt=0.02)
    out += girl_at(u, [(-100, dict(eyes='open', mouth='smile', arm='bread', bread=True))], tilt=-0.03)
    # a lamp lit in one town window; a few birds going home
    k = ss((u - 0.8) / 1.5)
    wx, wy = TOWN_X + 200 * TOWN_S + 30 * TOWN_S, HZ - 330 * TOWN_S + 40 * TOWN_S + 13 * TOWN_S
    out += [('w', ellpoly(wx, wy, 9, 11), (250, 200, 80), 0.95 * k, 9), ('w', ellpoly(wx, wy, 30, 30), (250, 210, 120), 0.3 * k, 9)]
    for j, (bx0, by0) in enumerate(((1300, 260), (1360, 300), (1250, 320))):
        x = bx0 - 60 * u - 20 * j
        out += dyn_lines(bird_lines(x, by0 - 8 * u, 0.9, math.sin(u * 7 + j)), w=1.8, a=0.75, L=9)
    return out


def p_dusk(out, u, cam, S=None):
    k = ss(u / 2.0)
    wx, wy = TOWN_X + 200 * TOWN_S + 30 * TOWN_S, HZ - 330 * TOWN_S + 53 * TOWN_S
    return tint(out, 0.1 + 0.28 * k, DUSK, glows=[(wx, wy, 60 * k + 1)], cam=cam)


S14 = scene('dusk', start_v=V('newtown') - 0.6, build=build_world(), dyn=d_dusk, seed=3, post=p_dusk)
S14._cam = camk([(0.0, (1.18, 880, 560)), (S14.L(T('neweyes_e')) + 2.0, (1.0, 960, 540))])
S14.texts = [dict(knock=True, txt='A road can take you to a new town.', size=74, x=1080, y=130, t0=S14.L(T('newtown')),
                  dur=max(1.0, T('newtown_e') - T('newtown'))),
             dict(knock=True, txt='It cannot give you new eyes.', size=74, x=1080, y=235, t0=S14.L(T('neweyes')),
                  dur=max(1.0, T('neweyes_e') - T('neweyes')))]


# ================================================================== S15 end card
S15 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=24)
S15.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S15.L(T('subscribe')) + 0.55, dur=1.0)]
