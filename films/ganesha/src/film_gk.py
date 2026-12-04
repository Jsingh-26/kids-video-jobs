"""Wisdom Tales: You Are My World (Ganesha and Kartikeya). 16:9, 24 fps, pen line + soft wash. Machinery from You Get How You See; Kailash and Shiva and Parvati from What Do You See?"""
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
from figs_gk import *
import figs_gk as G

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




# ================================================================== Kailash (from What Do You See?)
# ================================================================== colour: drain to bare ink, bloom back
SKYC = (170, 198, 226)
SNOWC = (206, 220, 238)
ROCK = (160, 150, 140)
SLOPE = (180, 194, 212)
PINK = (232, 140, 160)
LEAFG = (130, 168, 110)
CLAY = (190, 110, 70)
FLAME = (250, 190, 70)
DUSK = (236, 170, 130)
PAPER_C = np.array([247, 244, 236], np.float32)


def drain(out, k, keep=None):
    """k 0 = full colour, 1 = bare ink on paper. keep: HxW mask (1 = colour kept)"""
    if keep is None and k <= 0.001:
        return out
    lum = (out[..., 0] * 0.3 + out[..., 1] * 0.59 + out[..., 2] * 0.11) / 244.0
    grey = lum[..., None] * PAPER_C[None, None, :]
    if keep is None:
        return out * (1 - k) + grey * k
    kk = (k * (1 - keep))[..., None]
    return out * (1 - kk) + grey * kk


def front(cx, cy, r, soft=90.0, rough=0.22, seed=0):
    """radial colour front centred at screen (cx, cy), radius r, with an uneven edge -> HxW mask in [0, 1]"""
    yy, xx = grid()
    d = np.hypot(xx - cx, yy - cy)
    th = np.arctan2(yy - cy, xx - cx)
    rr = r * (1 + rough * (0.5 * np.sin(3 * th + seed) + 0.3 * np.sin(5 * th + 2 * seed + 1) + 0.2 * np.sin(9 * th + seed * 3)))
    return np.clip((rr - d) / soft, 0, 1)


def blob(cx, cy, r):
    yy, xx = grid()
    return np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r))


def multiply(out, mask, col, a=1.0):
    c = np.array(col, np.float32) / 255.0
    T = 1 - (mask * a)[..., None] * (1 - c)[None, None, :]
    return out * T


def warm(out, s, col=DUSK):
    return tint(out, s, col)


# ================================================================== Kailash
PEAK = (1180, 150)
LEDGE_Y = 800


def cap_poly(melt=0.0):
    """snow cap on the great peak; melt 0..1 pulls its lower edge up"""
    px, py = PEAK
    lo = 330 - 120 * melt
    l_edge = (px - (lo - py) * 0.75, lo)
    r_edge = (px + (lo - py) * 0.92, lo)
    n = 9
    bottom = []
    for i in range(n + 1):
        t = i / n
        x = r_edge[0] + (l_edge[0] - r_edge[0]) * t
        y = lo + (14 if i % 2 else -10) * (1 - melt * 0.6) * (0 < i < n)
        bottom.append((x, y))
    top = [l_edge, (px - 30, py + 20), (px, py), (px + 30, py + 22), r_edge]
    return np.vstack([smooth(*top), smooth(*bottom)[1:]])


def kailash(sk, t0=-50, cap=True, trident=True, speed_adv=0.5):
    sk.at(t0)
    sk.on(0)
    sk.wash(np.array([(-700, -500), (2600, -500), (2600, 560), (-700, 560)]), SKYC, 0.2)
    # far ranges
    sk.on(1)
    ridge(sk, [(-700, 560), (-360, 400), (-80, 470), (220, 350), (480, 440), (700, 380), (900, 470), (1240, 560)], a=0.55, w=1.8,
          col=SLOPE, wa=0.28, base=900, occ=True)
    ridge(sk, [(1160, 560), (1460, 470), (1640, 360), (1840, 420), (2060, 330), (2300, 430), (2600, 380)], a=0.55, w=1.8,
          col=SLOPE, wa=0.28, base=900, occ=True)
    # the great peak
    sk.on(2)
    px, py = PEAK
    pk = smooth((880, 650), (980, 450), (1080, 262), (px, py), (1310, 260), (1460, 440), (1620, 620))
    sk.occ(np.vstack([pk, [(1620, 900), (880, 900)]]))
    sk.add(pk, w=2.8)
    sk.wash(np.vstack([pk, [(1620, 900), (880, 900)]]), (176, 186, 204), 0.34)
    for (a, b) in [((px, py + 10), (px - 40, 460)), ((px + 6, py + 30), (px + 70, 420)), ((1080, 270), (1040, 420)),
                   ((1310, 262), (1350, 420))]:
        sk.add(smooth(a, ((a[0] + b[0]) / 2 + 8, (a[1] + b[1]) / 2), b), w=1.4, a=0.5, dur=0.2, adv=0.4)
    if cap:
        sk.on(3)
        cp = cap_poly(0.0)
        sk.add(cp[len(cp) // 2:], w=1.6, a=0.7)
        sk.wash(cp, SNOWC, 0.75)
    # near snow slopes
    sk.on(4)
    ridge(sk, [(-700, 700), (-300, 640), (200, 680), (600, 620), (1000, 690), (1400, 640), (1900, 690), (2600, 650)],
          a=0.6, w=1.8, col=(214, 224, 236), wa=0.35, base=900, occ=True, hatch=False)
    # the ledge they sit on
    sk.on(6)
    top = smooth((-700, 812), (-200, 800), (300, 796), (700, 804), (1100, 798), (1500, 806), (2000, 798), (2600, 808))
    led = np.vstack([top, [(2600, 1600), (-700, 1600)]])
    sk.occ(led)
    sk.add(top, w=2.8)
    sk.wash(led, ROCK, 0.3)
    for (x, y, L) in [(150, 860, 90), (420, 900, 60), (980, 870, 110), (1350, 920, 70), (1700, 860, 90), (-200, 900, 80),
                      (2100, 880, 100)]:
        sk.add(smooth((x, y), (x + L * 0.5, y + 6), (x + L, y + 2)), w=1.4, a=0.5, dur=0.1, adv=0.3)
    for (x, y) in [(260, 960), (760, 1000), (1220, 980), (1600, 1010), (1900, 950)]:
        sk.add(smooth((x, y), (x + 40, y + 10), (x + 90, y + 4)), w=1.4, a=0.45, dur=0.1, adv=0.3)
    if trident:
        trishul(sk, 520, LEDGE_Y + 4)


def trishul(sk, x, y, h=470):
    sk.on(8)
    top = y - h
    sk.add(seg((x - 4, y), (x - 4, top + 70)), w=3.0)
    sk.add(seg((x + 4, y), (x + 4, top + 70)), w=3.0)
    sk.wash(np.array([(x - 4, y), (x + 4, y), (x + 4, top + 70), (x - 4, top + 70)]), (120, 110, 100), 0.6)
    # prongs
    mid = smooth((x - 5, top + 72), (x - 6, top + 20), (x, top - 10), (x + 6, top + 20), (x + 5, top + 72))
    left = smooth((x - 6, top + 74), (x - 30, top + 66), (x - 40, top + 40), (x - 36, top + 4), (x - 44, top + 30),
                  (x - 46, top + 64), (x - 22, top + 84), (x - 4, top + 84))
    right = np.stack([2 * x - left[:, 0], left[:, 1]], 1)
    for P in (mid, left, right):
        sk.add(P, w=2.4)
        sk.wash(P, (170, 170, 176), 0.55)
    sk.add(seg((x - 12, top + 88), (x + 12, top + 88)), w=2.6)
    # damaru tied below the prongs
    dy = top + 128
    dam = np.array([(x - 22, dy - 22), (x + 22, dy - 22), (x + 4, dy), (x + 22, dy + 22), (x - 22, dy + 22), (x - 4, dy),
                    (x - 22, dy - 22)])
    sk.occ(dam[:-1])
    sk.add(dam, w=2.4)
    sk.wash(dam[:-1], (200, 150, 100), 0.6)
    sk.add(seg((x - 22, dy - 22), (x + 22, dy - 22)), w=2.0)
    sk.add(seg((x - 22, dy + 22), (x + 22, dy + 22)), w=2.0)
    sk.add(smooth((x + 4, dy), (x + 20, dy + 8), (x + 30, dy + 30)), w=1.6)
    sk.add(ell(x + 31, dy + 34, 4, 4), w=1.6)
    # cloth tie
    sk.add(smooth((x + 4, top + 100), (x + 24, top + 112), (x + 30, top + 140), (x + 22, top + 168)), w=1.8)
    sk.wash(np.vstack([smooth((x + 4, top + 100), (x + 24, top + 112), (x + 30, top + 140), (x + 22, top + 168)),
                       smooth((x + 16, top + 162), (x + 20, top + 136), (x + 14, top + 114), (x + 2, top + 106))]),
            (220, 90, 70), 0.55)




# ================================================================== You Are My World: shared pieces
SX, SY = 720, LEDGE_Y                  # Shiva, as in What Do You See?
PX, PY, PS = 1190, LEDGE_Y, 0.92       # Parvati
KX, KY, KS = 300, LEDGE_Y, 0.78        # Kartikeya standing
PCX, PCS = 120, 1.05                   # his peacock
GX, GY_, GS = 1560, LEDGE_Y, 0.95      # Ganesha seated, facing left
MX = 1690                              # the mouse
LEAF_C = (985, 792)                    # where the mango rests between the parents
RING_C, RING_RX, RING_RY = (955, 845), 640, 52
FEATHER_AT = (205, 800)
CROWN_AT = (248, 798)
SUNSET = (236, 150, 110)
DUSKV = (150, 130, 170)
DAWN = (246, 206, 170)
_STATIC = {}


def sfig(key, maker, x, y, s=1.0, f=1, layer=20, seed=7, **kw):
    """a fully drawn figure that never changes: built once"""
    k = (key, x, y, s, f, layer, seed)
    if k not in _STATIC:
        _STATIC[k] = dynfig(0, None, maker(), x, y, layer=layer, seed=seed, s=s, f=f, **kw)
    return _STATIC[k]


def shiva_at(u, keys, t_rev=None, xf=0.45, extra=None):
    return posed(u, keys, G.shiva, SX, SY, 1.0, 1, layer=20, seed=7, xf=xf, t_rev=t_rev, speed=2400, extra=extra,
                 neck=G.SHIVA_NECK)


def parv_at(u, keys, t_rev=None, xf=0.45, extra=None):
    return posed(u, keys, G.parvati, PX, PY, PS, -1, layer=40, seed=9, xf=xf, t_rev=t_rev, speed=2400, extra=extra,
                 neck=G.PARV_NECK)


def gan_at(u, keys, x=GX, y=GY_, s=GS, f=-1, layer=60, t_rev=None, extra=None, xf=0.3, tilt=0.0):
    return posed(u, keys, G.ganesha, x, y, s, f, layer=layer, seed=21, xf=xf, t_rev=t_rev, speed=2400, extra=extra,
                 neck=G.G_NECK, tilt=tilt)


def kart_at(u, keys, x=KX, y=KY, s=KS, f=1, layer=50, t_rev=None, extra=None, xf=0.3, bow=0.0):
    return posed(u, keys, G.kartikeya, x, y, s, f, layer=layer, seed=23, xf=xf, t_rev=t_rev, speed=2400, extra=extra,
                 bow=bow)


def pea_at(u, x=PCX, y=LEDGE_Y, s=PCS, f=1, layer=45, t_rev=None, **kw):
    if t_rev is None and not kw:
        return sfig('pea', G.peacock, x, y, s, f, layer, 31)
    return dynfig(u, t_rev, G.peacock(**kw), x, y, layer=layer, seed=31, s=s, f=f)


def mouse_at(u, x=MX, y=LEDGE_Y, s=1.0, f=-1, layer=62, t_rev=None):
    if t_rev is None:
        return sfig('mouse', G.mouse, x, y, s, f, layer, 33)
    return dynfig(u, t_rev, G.mouse(), x, y, layer=layer, seed=33, s=s, f=f)


def rider(u, x, y, s, flap, f=1, layer=50, alpha=1.0):
    """Kartikeya astride his flying peacock: (x, y) is where the peacock's feet would be"""
    out = dynfig(u, None, G.peacock(fly=True, flap=flap), x, y, layer=layer, seed=31, s=s, f=f, alpha=alpha)
    out += dynfig(u, None, G.kartikeya_sit(arm='knee'), x - f * 14 * s, y - 64 * s, layer=layer + 6, seed=23,
                  s=0.42 * s, f=f, alpha=alpha)
    return out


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


def ring_pts(c=RING_C, rx=RING_RX, ry=RING_RY, a0=0.0, a1=360.0, n=200):
    th = np.radians(np.linspace(a0, a1, n))
    return np.stack([c[0] + rx * np.cos(th), c[1] + ry * np.sin(th)], 1)


def ring_items(k=1.0, a=1.0, glow=0.0, L=12):
    """the yellow ring Ganesha walked: starts at his seat (angle 0), goes round behind the parents first"""
    P = ring_pts(a0=0, a1=-360)
    out = dotted(P, k, a=a, L=L, r=5.5, gap=24)
    if glow > 0:
        band = np.vstack([ring_pts(rx=RING_RX + 18, ry=RING_RY + 10), ring_pts(rx=RING_RX - 18, ry=RING_RY - 10)[::-1]])
        out.insert(0, ('w', band, (250, 210, 110), 0.35 * glow, L - 1))
    return out


def leaf_plate(L=8):
    x, y = LEAF_C
    P = smooth((x - 46, y + 4), (x - 20, y - 8), (x + 30, y - 8), (x + 52, y + 2), (x + 20, y + 10), (x - 30, y + 10), (x - 46, y + 4))
    return [('f', P, 1.0, L), ('w', P, LEAFG, 0.6, L), ('s', P, 2.0, 1.0, L), ('s', seg((x - 40, y + 3), (x + 46, y + 2)), 1.2, 0.6, L)]


def speedlines(x, y, f, k, L=55, n=4, length=160):
    out = []
    for i in range(n):
        yy = y - 40 + i * 26
        x0 = x - f * (40 + 30 * (i % 2))
        out.append(('s', seg((x0, yy), (x0 - f * length * k, yy)), 2.2, 0.8 * min(1, k * 2), L))
    return out


def build_ledge(cap=True, trident=False):
    def b(sk, S):
        kailash(sk, -50, cap=cap, trident=trident)
    return b


def fall_feather(u, t0, L=30):
    """the teal feather drifts down from the take-off and rests on the ledge"""
    if u < t0:
        return []
    k = min(1.0, (u - t0) / 2.2)
    x = FEATHER_AT[0] - 50 * (1 - k) + 18 * math.sin(u * 3.2) * (1 - k)
    y = FEATHER_AT[1] - 260 * (1 - ss(k))
    ang = 1.35 * ss(k) + 0.4 * math.sin(u * 2.6) * (1 - k)
    return G.feather_items(x, y - 4, 0.75, ang, L=L)


def feather_rest(L=30):
    return G.feather_items(FEATHER_AT[0], FEATHER_AT[1] - 4, 0.75, 1.35, L=L)


# ================================================================== S1 hook: two brothers, one fruit, two ways round
HM = (960, 400)       # the big mango
HGY = 860             # ground line of the hook


def b_hook(sk, S):
    sk.on(0)
    sk.at(S.L(T('hook')) - 0.4)
    ground(sk, HGY, col=(214, 200, 170), a=0.18)
    sk.squeeze(0, S.L(T('hook')) - 0.4, S.L(T('hook')) + 0.8)


def loop_big(c=(960, 560), rx=1240, ry=430):
    th = np.radians(np.linspace(100, 100 - 360, 260))
    return np.stack([c[0] + rx * np.cos(th), c[1] + ry * np.sin(th)], 1)


def ring_small(c=(960, HGY + 6), rx=230, ry=34):
    th = np.radians(np.linspace(0, -360, 120))
    return np.stack([c[0] + rx * np.cos(th), c[1] + ry * np.sin(th)], 1)


def d_hook(u, S):
    out = []
    k = ss((u - 0.0) / 1.4)
    if k > 0:
        out += G.mango_items(HM[0], HM[1], 3.0 * (0.85 + 0.15 * k), a=k, glow=k, L=60)
    tb = S.L(T('hook'))
    out += kart_at(u, [(-100, dict(eyes='open', mouth='smile', arm='side', spear=True))], x=640, y=HGY, s=0.78, f=1,
                   t_rev=tb + 0.1)
    out += gan_at(u, [(-100, dict(eyes='open', mouth='smile', trunk=0.35))], x=1290, y=HGY, s=0.82, f=-1,
                  t_rev=tb + 0.6)
    tw = S.L(T('ways'))
    kl = (u - tw - 0.2) / 2.2
    if kl > 0:
        out += dotted(loop_big(), min(1, kl), col=(40, 150, 150), L=8, r=6.5, gap=34)
        out += dotted(ring_small(), min(1, kl * 1.6), col=(240, 196, 60), L=9, r=5.5, gap=22)
    return out


S1 = scene('hook', start_v=V('hook') - 0.5, build=b_hook, dyn=d_hook, seed=2, speed=2600)
_tt = S1.L(T('ways_e')) + 0.6
S1.dim = lambda u, t=_tt: 1 - 0.72 * ss((u - t) / 0.8)
S1._cam = camk([(0.0, (1.0, 960, 540)), (_tt, (1.12, 960, 520))])
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=640, t0=_tt + 0.1, dur=0.7),
            dict(txt='You Are My World', size=124, bold=True, x=960, y=760, t0=_tt + 0.4, dur=1.3)]


# ================================================================== S2 Kailash: the family (shots 2 and 3)
def d_est(u, S):
    out = shiva_at(u, [(-100, dict(eyes='closed', mouth='flat'))], t_rev=S.L(T('lived')) - 0.2)
    out += parv_at(u, [(-100, dict(eyes='open', mouth='smile'))], t_rev=S.L(T('lived')) + 0.6)
    tk = S.L(T('kart1')) - 0.3
    out += kart_at(u, [(-100, dict(eyes='open', mouth='smile', arm='side'))], t_rev=tk)
    out += pea_at(u, t_rev=S.L(T('peacock1')) - 0.3)
    tg = S.L(T('gan1')) - 0.3
    out += gan_at(u, [(-100, dict(eyes='open', mouth='smile', hands='belly'))], t_rev=tg)
    out += mouse_at(u, t_rev=S.L(T('mouse1')) - 0.4)
    return out


S2 = scene('family', start_v=V('high') - 0.5, build=build_ledge(), dyn=d_est, seed=3, speed=3200)
S2._cam = camk([(0.0, (1.05, 955, 500)), (S2.L(T('sons_e')), (1.0, 955, 540)),
                (S2.L(T('kart1')) + 0.2, (1.4, 380, 600)), (S2.L(T('peacock1_e')), (1.4, 330, 600)),
                (S2.L(T('gan1')) + 0.2, (1.4, 1540, 600)), (S2.L(T('mouse1')) - 0.1, (1.45, 1560, 620)),
                (S2.L(T('mouse1_e')) + 0.4, (2.3, 1660, 690))])


# ================================================================== S3 the sage brings the mango (shot 4)
SAGE_X, SAGE_Y = 520, 900


def all_seated(u, S, skeys=None, gkeys=None, sextra=None, gextra=None, gtilt=0.0):
    out = shiva_at(u, skeys or [(-100, dict(eyes='closed', mouth='flat'))], extra=sextra)
    out += parv_at(u, [(-100, dict(eyes='open', mouth='smile'))])
    out += gan_at(u, gkeys or [(-100, dict(eyes='open', mouth='smile', hands='belly'))], extra=gextra, tilt=gtilt)
    out += mouse_at(u)
    return out


def d_sage(u, S):
    out = all_seated(u, S, gkeys=[(-100, dict(eyes='open', mouth='smile', hands='belly')),
                                  (S.L(T('mango')), dict(eyes='open', mouth='open', hands='belly', trunk=0.5)),
                                  (S.L(T('wisdom')), dict(eyes='open', mouth='smile', hands='belly', trunk=0.3))])
    out += kart_at(u, [(-100, dict(eyes='open', mouth='smile', arm='side')),
                       (S.L(T('mango')) + 0.2, dict(eyes='open', mouth='open', arm='side'))],
                   bow=lambda u: 0.12 * ss((u - S.L(T('mango'))) / 0.8))
    out += pea_at(u)
    ta, tb = S.L(T('sage')) - 0.4, S.L(T('gift_e')) + 0.2
    if u < tb:
        (x,), _ = path(u, ta, tb, (-160,), (SAGE_X,))
        out += walkfig(u, lambda **k: G.sage(arm='side', mango=False, **k), x, SAGE_Y, 0.92, f=1, layer=70, seed=41)
    else:
        talk = [(S.L(T('wisdom')), S.L(T('only_e')))]
        out += posed(u, [(-100, dict(arm='side', mango=False)), (S.L(T('mango')) - 0.2, dict(arm='offer', mango=True))],
                     G.sage, SAGE_X, SAGE_Y, 0.92, 1, layer=70, seed=41, extra=lambda u: dict(mouth=mouth_at(u, 'smile', talk)))
    return out


S3 = scene('sage', start_v=V('morning') - 0.5, build=build_ledge(), dyn=d_sage, seed=3)
S3._cam = camk([(0.0, (1.0, 960, 540)), (S3.L(T('mango')), (1.0, 960, 540)), (S3.L(T('mango')) + 1.4, (1.45, 720, 600)),
                (S3.L(T('only_e')), (1.5, 700, 590))])


# ================================================================== S4 the test; Kartikeya is off before the words end (shot 5)
def d_test(u, S):
    tt, tw, tk = S.L(T('test')), S.L(T('whoever')), S.L(T('kpea'))
    talk = [(tw, S.L(T('first_e')))]
    out = all_seated(u, S, skeys=[(-100, dict(eyes='closed', mouth='flat')), (tt - 0.3, dict(eyes='open', mouth='flat'))],
                     gkeys=[(-100, dict(eyes='open', mouth='smile', hands='belly', trunk=0.6))],
                     sextra=lambda u: dict(mouth=mouth_at(u, 'flat', talk)))
    out += leaf_plate() + G.mango_items(LEAF_C[0], LEAF_C[1] - 30, 1.0, L=9, glow=0.5)
    # the dotted "once around" above Shiva's head
    kc = (u - tw - 0.2) / 2.0
    if kc > 0:
        th = np.radians(np.linspace(-90, 270, 60))
        P = np.stack([SX + 22 + 70 * np.cos(th), 330 + 70 * np.sin(th)], 1)
        out += dotted(P, min(1, kc), col=(110, 130, 170), L=70, r=4.0, gap=16)
    # Kartikeya: standing, leaning in; then astride the peacock and gone
    if u < tk:
        out += kart_at(u, [(-100, dict(eyes='open', mouth='open', arm='side'))], bow=0.12)
        out += pea_at(u)
    else:
        q = u - tk
        x = PCX + 40 - 1300 * ss(min(1, q / 1.4)) ** 1.6
        y = LEDGE_Y - 60 - 260 * ss(min(1, q / 1.1))
        if x > -500:
            out += rider(u, x, y, PCS, math.sin(q * 14), f=-1, layer=55)
            out += speedlines(x + 120, y - 80, -1, min(1, q * 2), L=54)
        out += fall_feather(u, tk + 0.25)
        if q < 0.5:   # a puff of dust where they stood
            a = 1 - q / 0.5
            out.append(('w', ellpoly(PCX + 60, LEDGE_Y - 20, 120 + 160 * q, 30 + 30 * q), (214, 200, 170), 0.5 * a, 52))
    return out


S4 = scene('test', start_v=V('wanted') - 0.5, build=build_ledge(), dyn=d_test, seed=3)
S4._cam = camk([(0.0, (1.0, 960, 540)), (S4.L(T('test')), (1.15, 820, 520)), (S4.L(T('kpea')) - 0.2, (1.15, 700, 520)),
                (S4.L(T('kpea')) + 0.6, (1.05, 560, 520))])


# ================================================================== the world strip (flown in shot 6, walked in shot 13)
STRIP_GY = 860
FOREST = (60, 1900)
DESERT = (1900, 3700)
OCEAN = (3700, 6200)


def round_tree(sk, x, y, h, a=1.0):
    sk.add(smooth((x, y), (x + 2, y - h * 0.45)), w=2.6, a=a)
    r = h * 0.32
    top = arc(x, y - h * 0.62, r, r * 0.86, 160, 380 + 20, 30)
    sk.occ(ellpoly(x, y - h * 0.62, r, r * 0.86))
    sk.add(top, w=2.4, a=a)
    sk.wash(ellpoly(x, y - h * 0.62, r, r * 0.86), (110, 160, 90), 0.5)


def dune(sk, x0, x1, y, h, a=1.0):
    P = smooth((x0, y), ((x0 * 2 + x1) / 3, y - h), ((x0 + x1 * 2) / 3, y - h * 0.8), (x1, y))
    sk.add(P, w=2.2, a=a)
    sk.wash(np.vstack([P, [(x1, y), (x0, y)]]), (226, 190, 120), 0.22)


def band(sk, x0, x1, y0, y1, col, a, ramp=240, n=5):
    """a wash band whose left and right ends fade out instead of stopping hard"""
    for k in range(n):
        d = ramp * k / n
        sk.wash(np.array([(x0 - ramp / 2 + d, y0), (x1 + ramp / 2 - d, y0), (x1 + ramp / 2 - d, y1), (x0 - ramp / 2 + d, y1)]), col, a / n)


def build_strip(t0=0.0, t1=10.0, cam0=960, cam1=5000, ocean=True, hill_end=False, ghost=False):
    """draws itself just ahead of a camera panning from cam0 to cam1 over scene time t0..t1"""
    def b(sk, S):
        sk.on(0)
        sk.at(-50)
        sk.wash(np.array([(-900, -600), (7200, -600), (7200, STRIP_GY), (-900, STRIP_GY)]), (176, 204, 228), 0.18)

        def when(x):
            k = (x - cam0 - 560) / max(1, cam1 - cam0)
            return t0 + max(-0.3, k) * (t1 - t0) - 0.2

        def at(x):
            sk.at(max(-50, when(x)) if not ghost else max(-50, when(x)))
        # the horizon line, in pieces so it draws along with the pan
        xs = np.arange(-900, (OCEAN[1] if ocean else DESERT[1] + 1400) + 400, 300)
        sk.on(2)
        for xa, xb in zip(xs, xs[1:]):
            at(xa)
            sk.add(smooth((xa, STRIP_GY + 3 * math.sin(xa / 700)), ((xa + xb) / 2, STRIP_GY + 3 * math.sin((xa + xb) / 1400)),
                          (xb, STRIP_GY + 3 * math.sin(xb / 700))), w=2.2, a=0.75, dur=0.12)
        # forest
        rng = np.random.default_rng(5)
        sk.on(4)
        for x in np.arange(FOREST[0], FOREST[1], 95):
            xx = x + rng.uniform(-20, 20)
            at(xx)
            round_tree(sk, xx, STRIP_GY + rng.uniform(-6, 30), rng.uniform(150, 260))
        sk.on(3)
        at(FOREST[0])
        band(sk, FOREST[0] - 600, FOREST[1], STRIP_GY, 1400, (120, 160, 100), 0.2)
        # desert
        for i, x in enumerate(np.arange(DESERT[0], DESERT[1] + (0 if ocean else 300), 300)):
            at(x)
            dune(sk, x, x + 270, STRIP_GY + (18 if i % 2 else 52), 60 + 30 * (i % 3))
        at(DESERT[0])
        band(sk, DESERT[0], DESERT[1] + (0 if ocean else 1600), STRIP_GY, 1400, (226, 196, 130), 0.22)
        if ocean:
            for x in np.arange(OCEAN[0], OCEAN[1], 140):
                at(x)
                for row in range(4):
                    yy = STRIP_GY + 30 + row * 60
                    sk.add(wave(x, x + 120, yy, 6, 60, phase=row), w=1.8, a=0.6, dur=0.1)
            at(OCEAN[0])
            band(sk, OCEAN[0], OCEAN[1] + 900, STRIP_GY, 1400, (90, 140, 190), 0.3)
        if hill_end:
            hx = DESERT[1] + 1000
            at(hx - 400)
            sk.on(6)
            hill(sk, hx, STRIP_GY, s=0.8)
    return b


def hill(sk, x, y, s=1.0, tree=True, a=1.0):
    """the bare hill in the south: one rounded arc, a few grass strokes, one bare tree"""
    P = smooth((x - 760 * s, y), (x - 560 * s, y - 50 * s), (x - 360 * s, y - 180 * s), (x - 120 * s, y - 330 * s), (x + 60 * s, y - 352 * s),
               (x + 260 * s, y - 280 * s), (x + 480 * s, y - 140 * s), (x + 680 * s, y - 40 * s), (x + 880 * s, y))
    body = np.vstack([P, [(x + 880 * s, y + 4), (x - 760 * s, y + 4)]])
    sk.occ(body)
    sk.add(P, w=2.8, a=a)
    sk.wash(body, (214, 176, 120), 0.35)
    rng = np.random.default_rng(9)
    for k in range(14):
        i = int(rng.uniform(4, len(P) - 4))
        gx, gy = P[i]
        sk.add(seg((gx, gy + 6), (gx + rng.uniform(-6, 6), gy + 6 - rng.uniform(10, 20) * s)), w=1.3, a=0.55 * a, dur=0.03, adv=0.3)
    if tree:
        tx, ty = x + 300 * s, y - 250 * s
        sk.add(smooth((tx, ty + 6), (tx + 4, ty - 60 * s), (tx - 6, ty - 120 * s)), w=2.6, a=a)
        sk.add(smooth((tx + 2, ty - 60 * s), (tx + 30 * s, ty - 96 * s), (tx + 44 * s, ty - 110 * s)), w=1.8, a=a)
        sk.add(smooth((tx - 2, ty - 90 * s), (tx - 30 * s, ty - 116 * s)), w=1.6, a=a)
    return P


def hill_top(x, y, s=1.0):
    return (x + 60 * s, y - 352 * s)


# ================================================================== S5 the flight round the world (shot 6)
def d_fly(u, S):
    cx = S.cam(u)[1]
    q = u
    x = cx - 260 + 60 * math.sin(u * 0.5)
    y = 300 + 30 * math.sin(u * 1.3)
    return rider(u, x, y, 1.0, math.sin(q * 9), f=1, layer=60)


_t5a = V('forests') - 0.4
_t5b = V('glook') - 0.5
S5 = scene('flight', start_v=_t5a, build=build_strip(0.0, _t5b - _t5a, 960, 5000), dyn=d_fly, seed=5, speed=4200)
S5._cam = lambda u, d=_t5b - _t5a: (1.0, 960 + (5000 - 960) * min(1, max(0, u / d)), 540)


# ================================================================== S6 Ganesha goes round his parents (shot 7)
def ring_pos(k):
    """position on the ring after fraction k of the walk (k=0 his seat, going round behind first)"""
    th = math.radians(-360 * k)
    x = RING_C[0] + RING_RX * math.cos(th)
    y = RING_C[1] + RING_RY * math.sin(th)
    behind = math.sin(th) < 0
    dirx = math.sin(th) * RING_RX    # d x / d k sign: moving left on the back half, right on the front
    return x, y, behind, (1 if math.sin(th) > 0 else -1)


def d_round(u, S):
    tg, tm, ts, tw, to, tsd = (S.L(T(k)) for k in ('glook', 'mlook', 'stood', 'walked', 'once_e', 'satdown'))
    out = shiva_at(u, [(-100, dict(eyes='open', mouth='flat'))])
    out += parv_at(u, [(-100, dict(eyes='open', mouth='smile'))])
    out += mouse_at(u, f=-1 if u < tg - 0.2 else -1)
    out += feather_rest()
    # the ring he leaves behind him
    walk0, walk1 = tw - 0.2, to + 0.2
    kk = min(1.0, max(0.0, (u - walk0) / (walk1 - walk0)))
    if kk > 0:
        out += ring_items(kk)
    if u < ts:
        # Ganesha and his mouse look at each other: he turns to it, both blink
        f = 1 if u > tg - 0.1 else -1
        blink = (tm + 0.6 < u < tm + 0.75)
        out += gan_at(u, [(-100, dict(eyes='closed' if blink else 'open', mouth='flat', hands='belly'))], f=f, xf=0.0)
    elif u < walk0:
        out += gan_at(u, [(-100, dict(pose='stand', eyes='open', mouth='smile', hands='namaste'))], y=GY_ + 46, f=-1)
    elif u < walk1:
        x, y, behind, f = ring_pos(kk)
        st, lift, bob = gait(u, 0.9, 0.55)
        sc = 0.86 + 0.14 * (y - (RING_C[1] - RING_RY)) / (2 * RING_RY)
        out += dynfig(u, None, G.ganesha(pose='stand', stride=st, lift=lift, eyes='open', mouth='smile', hands='namaste'),
                      x, y + bob, layer=12 if behind else 70, seed=21, s=GS * sc, f=f)
    elif u < tsd + 0.3:
        out += gan_at(u, [(-100, dict(pose='stand', eyes='open', mouth='smile', hands='namaste'))], y=GY_ + 46, f=-1)
    else:
        out += gan_at(u, [(-100, dict(eyes='open', mouth='smile', hands='namaste'))])
    return out


S6 = scene('round', start_v=V('glook') - 0.5, build=build_ledge(), dyn=d_round, seed=3)
S6._cam = camk([(0.0, (1.6, 1600, 660)), (S6.L(T('stood')), (1.4, 1500, 640)), (S6.L(T('walked')), (1.0, 960, 560)),
                (S6.L(T('satdown_e')) + 1.0, (1.04, 960, 560))])


# ================================================================== S7 "You are my world." (shot 8, card 1)
def d_world(u, S):
    t1 = [(S.L(T('notleft')), S.L(T('notleft_e')))]
    t2 = [(S.L(T('asked')), S.L(T('myworld_e')))]
    out = all_seated(u, S, skeys=[(-100, dict(eyes='open', mouth='flat'))],
                     sextra=lambda u: dict(mouth=mouth_at(u, 'flat', t1)),
                     gkeys=[(-100, dict(eyes='open', mouth='smile', hands='namaste'))],
                     gextra=lambda u: dict(mouth=mouth_at(u, 'smile', t2)),
                     gtilt=lambda u: -0.08)
    out += feather_rest()
    g = ss((u - S.L(T('myworld')) - 0.2) / 1.4)
    out += ring_items(1.0, glow=0.4 + 0.6 * g)
    return out


S7 = scene('myworld', start_v=V('notleft') - 0.4, build=build_ledge(), dyn=d_world, seed=3)
S7._cam = camk([(0.0, (1.04, 960, 560)), (S7.L(T('notleft_e')), (1.12, 1150, 560)), (S7.L(T('myworld')), (1.3, 1330, 600)), (S7.L(T('myworld_e')) + 2.2, (1.36, 1360, 600))])
S7.texts = [dict(knock=True, txt='You are my world.', size=86, x=1500, y=250, t0=S7.L(T('myworld')),
                 dur=max(1.0, T('myworld_e') - T('myworld')), t_out=None)]


# ================================================================== S8 Parvati places the mango in his hands (shot 9)
def parvati_offer(**kw):
    F = G.parvati(hand='flower', **kw)
    F.parts = [p for p in F.parts if p['g'] != 'flower']
    return F


def d_hands(u, S):
    tp = S.L(T('placed'))
    out = shiva_at(u, [(-100, dict(eyes='open', mouth='smile'))])
    out += mouse_at(u)
    out += feather_rest()
    out += ring_items(1.0, glow=0.5)
    # Parvati turns to Ganesha and lifts her palm; the mango goes from her hand into his
    turn = u > tp - 0.1
    if not turn:
        out += parv_at(u, [(-100, dict(eyes='open', mouth='smile'))])
    else:
        out += posed(u, [(-100, dict(eyes='open', mouth='smile'))], parvati_offer, PX, PY, PS, 1, layer=40, seed=9,
                     neck=G.PARV_NECK)
    have = u > tp + 1.6
    out += gan_at(u, [(-100, dict(eyes='open', mouth='smile', hands='cup', mango=have, trunk=0.3))])
    if not have:
        p0 = (PX + 72 * PS, PY - 206 * PS)               # her raised palm
        p1 = (GX - 88 * GS, GY_ - 118 * GS)               # his cupped hands
        k = ss((u - (tp + 0.1)) / 1.5)
        x = p0[0] + (p1[0] - p0[0]) * k
        y = p0[1] + (p1[1] - p0[1]) * k - 120 * math.sin(math.pi * k)
        if u > tp - 0.5:
            out += G.mango_items(x, y, 0.9, L=70, glow=0.6)
    return out


S8 = scene('hands', start_v=V('placed') - 0.9, build=build_ledge(), dyn=d_hands, seed=3)
S8._cam = camk([(0.0, (1.36, 1360, 600)), (S8.L(T('placed')), (1.5, 1380, 600)), (S8.L(T('placed_e')) + 1.2, (1.62, 1420, 610))])


# ================================================================== S9 sunset: Kartikeya comes back (shot 10)
def d_back(u, S):
    tl, ts = S.L(T('landed')), S.L(T('saw'))
    out = all_seated(u, S, skeys=[(-100, dict(eyes='open', mouth='flat'))],
                     gkeys=[(-100, dict(eyes='open', mouth='flat', hands='cup', mango=True))])
    out += ring_items(1.0, a=0.85)
    out += feather_rest()
    t_land = tl + 0.8
    if u < t_land:
        k = ss(min(1, max(0, (u - (tl - 2.2)) / 3.0)))
        x = -300 + (PCX + 40 + 300) * k
        y = 260 + (LEDGE_Y - 260) * k
        out += rider(u, x, y, PCS, math.sin(u * 10) * (1 - 0.7 * k), f=1, layer=55)
    else:
        out += pea_at(u)
        out += kart_at(u, [(-100, dict(eyes='open', mouth='flat', arm='side'))])
        out += flicks(u, t_land + 0.1, KX + 30, KY - 170, f=1)
    return out


def p_sunset(out, u, cam, S=None):
    return tint(out, 0.3, SUNSET, cam=cam)


S9 = scene('sunset', start_v=V('sunset') - 0.6, build=build_ledge(), dyn=d_back, seed=3, post=p_sunset)
S9._cam = camk([(0.0, (1.0, 960, 540)), (S9.L(T('saw')), (1.0, 960, 540)), (S9.L(T('heard_e')) + 1.2, (1.6, 520, 600))])


# ================================================================== S10 "Every mile of it was real." He takes off his crown (shot 11a, card 2)
def d_crown(u, S):
    tc, tw = S.L(T('crown')), S.L(T('walkaway'))
    out = all_seated(u, S, skeys=[(-100, dict(eyes='open', mouth='flat'))],
                     gkeys=[(-100, dict(eyes='open', mouth='flat', hands='cup', mango=True))])
    out += ring_items(1.0, a=0.85)
    out += feather_rest()
    out += pea_at(u)
    crown_on = u < tc + 0.2
    if u < tw:
        out += kart_at(u, [(-100, dict(eyes='open', mouth='flat', arm='side', crown=crown_on)),
                           (tc + 0.2, dict(eyes='down', mouth='flat', arm='side', crown=False, spear=False))], xf=0.2)
    else:
        q = u - tw
        x = KX - 220 * q
        if x > -200:
            out += walkfig(u, lambda **k: G.kartikeya(crown=False, spear=False, staff=True, arm='stick', **k), x, KY, KS,
                           f=-1, layer=50, seed=23, mouth='flat', eyes='down')
    if u >= tc + 0.2:
        k = ss((u - tc - 0.2) / 1.0)
        hx, hy = KX + 10 * KS, KY - 350 * KS
        x, y = hx + (CROWN_AT[0] - hx) * k, hy + (CROWN_AT[1] - hy) * k
        out += G.crown_items(x, y, 0.9, L=58)
    return out


S10 = scene('crown', start_v=V('shout') - 0.5, build=build_ledge(), dyn=d_crown, seed=3, post=p_sunset)
S10._cam = camk([(0.0, (1.6, 520, 600)), (S10.L(T('shout_e')), (1.7, 440, 560)), (S10.L(T('crown')), (1.7, 400, 560)), (S10.L(T('walkaway')) + 0.4, (1.3, 400, 600))])
S10.texts = [dict(knock=True, txt='Every mile of it was real.', size=80, x=760, y=240, t0=S10.L(T('real')),
                  dur=max(1.0, T('real_e') - T('real')), t_out=S10.L(T('crown')) - 0.2)]


# ================================================================== S11 far to the south (shot 11b)
def south_path():
    return smooth((960, 250), (1060, 330), (900, 440), (760, 560), (900, 690), (1120, 800), (1000, 930), (880, 1100))


def b_south(sk, S):
    sk.on(0)
    sk.at(-50)
    sk.wash(np.array([(-200, -200), (2200, -200), (2200, 1300), (-200, 1300)]), (246, 222, 200), 0.12)
    # the far peaks, small, at the top
    sk.on(2)
    sk.at(-50)
    for (x, h, w_) in ((760, 120, 150), (960, 190, 190), (1160, 110, 140)):
        P = smooth((x - w_, 260), (x - w_ * 0.3, 260 - h * 0.7), (x, 260 - h), (x + w_ * 0.4, 260 - h * 0.6), (x + w_, 260))
        sk.add(P, w=2.2, a=0.8)
        sk.wash(np.vstack([P, [(x + w_, 270), (x - w_, 270)]]), (190, 200, 218), 0.3)
    sk.add(smooth((560, 262), (960, 256), (1360, 262)), w=1.8, a=0.6)
    # the long path winding down the page
    sk.on(3)
    sk.at(0.0)
    P = south_path()
    sk.add(P, w=2.0, a=0.7, dur=2.0)
    sk.add(P + (40, 6), w=2.0, a=0.7, dur=2.0)
    sk.at(0.0)
    sk.wash(np.vstack([P, (P + (40, 6))[::-1]]), (214, 180, 130), 0.35, dur=2.4)


def d_south(u, S):
    t0, t1 = 0.4, S.L(T('hill')) + 0.2
    k = min(1.0, max(0.0, (u - t0) / (t1 - t0)))
    P = south_path() + (20, 3)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s_ = k * d[-1]
    j = max(0, min(len(P) - 2, np.searchsorted(d, s_) - 1))
    q = (s_ - d[j]) / max(1e-6, d[j + 1] - d[j])
    x, y = P[j] + (P[j + 1] - P[j]) * q
    f = 1 if P[j + 1][0] >= P[j][0] else -1
    sc = 0.16 + 0.22 * (y - 250) / 850
    return walkfig(u, lambda **kk: G.kartikeya(crown=False, spear=False, staff=True, arm='stick', **kk), x, y, sc, f=f,
                   layer=30, seed=23, period=0.9, mouth='flat', eyes='down')


def p_dusk_fall(out, u, cam, S=None):
    return tint(out, 0.22 + 0.12 * ss(u / 4.0), DUSKV, cam=cam)


S11 = scene('south', start_v=V('south') - 0.6, build=b_south, dyn=d_south, seed=11, post=p_dusk_fall)


# ================================================================== the hill (shots 11c, 14, 15)
HX, HYG, HSC = 980, 930, 1.0
KTOP = hill_top(HX, HYG, HSC)


def b_hill(sk, S, sky=(186, 190, 222)):
    sk.on(0)
    sk.at(-50)
    sk.wash(np.array([(-400, -400), (2400, -400), (2400, HYG), (-400, HYG)]), sky, 0.22)
    sk.on(2)
    sk.add(smooth((-400, HYG), (960, HYG - 4), (2400, HYG)), w=2.0, a=0.7)
    sk.wash(np.array([(-400, HYG), (2400, HYG), (2400, 1600), (-400, 1600)]), (220, 196, 150), 0.25)
    sk.on(4)
    hill(sk, HX, HYG, HSC)


def kart_top(u, f=1, layer=40, eyes='down', look=0.0):
    return posed(u, [(-100, dict(eyes=eyes, mouth='flat', crown=False))], G.kartikeya_sit, KTOP[0] - 20, KTOP[1] + 6, 0.62, f,
                 layer=layer, seed=23, neck=(14, -206), tilt=look)


def d_alone(u, S):
    return kart_top(u, f=1)


S12 = scene('alone', start_v=V('hill') - 0.3, build=lambda sk, S: b_hill(sk, S), dyn=d_alone, seed=12,
            post=lambda out, u, cam, S=None: tint(out, 0.34, DUSKV, cam=cam))
S12._cam = camk([(0.0, (1.35, 1020, 560)), (4.0, (1.2, 1000, 600))])


# ================================================================== S13 both were true: the ring and the loop, side by side (shot 12)
def mini_strip(sk, x0, x1, y):
    for x in np.arange(x0, x0 + (x1 - x0) * 0.36, 52):
        round_tree(sk, x, y, 110)
    for x in np.arange(x0 + (x1 - x0) * 0.36, x0 + (x1 - x0) * 0.68, 120):
        dune(sk, x - 30, x + 150, y + 20, 40)
    for x in np.arange(x0 + (x1 - x0) * 0.68, x1, 70):
        for row in range(3):
            sk.add(wave(x, x + 60, y + 16 + row * 26, 4, 30, phase=row), w=1.6, a=0.6, dur=0.05)
    sk.add(smooth((x0, y), (x1, y)), w=1.8, a=0.7)


def b_split(sk, S):
    sk.on(0)
    sk.at(-50)
    sk.add(seg((960, 120), (960, 960)), w=1.8, a=0.6)
    sk.on(2)
    sk.add(smooth((100, 700), (860, 700)), w=1.8, a=0.7)
    sk.on(3)
    mini_strip(sk, 1060, 1860, 700)


def d_split(u, S):
    out = []
    # left: the parents and the yellow ring
    out += sfig('sh_small', lambda: G.shiva(eyes='open'), 370, 690, 0.5, 1, 20, 7)
    out += sfig('pv_small', lambda: G.parvati(), 600, 690, 0.46, -1, 22, 9)
    th = np.radians(np.linspace(0, -360, 120))
    P = np.stack([485 + 320 * np.cos(th), 700 + 40 * np.sin(th)], 1)
    out += dotted(P, 1.0, col=(240, 196, 60), L=24, r=5, gap=22)
    # right: the great teal loop over the world
    th2 = np.radians(np.linspace(100, -260, 200))
    P2 = np.stack([1460 + 420 * np.cos(th2), 560 + 260 * np.sin(th2)], 1)
    kr = 1 - ss((u - S.L(T('tell')) - 0.6) / 1.4)
    out += dotted(P2, 1.0, col=(40, 150, 150), L=24, r=6, gap=26, a=kr)
    out += rider(u, 1460 + 420 * math.cos(u * 0.9), 560 + 260 * math.sin(u * 0.9) * 0.9, 0.35, math.sin(u * 9), f=1 if math.sin(u * 0.9) < 0 else -1,
                 layer=40, alpha=kr)
    # the right half becomes the lone figure on his hill
    kh = 1 - kr
    if kh > 0.01:
        out.append(('f', np.array([(966, 100), (1960, 100), (1960, 1000), (966, 1000)]), kh, 50))
        hp = smooth((1040, 720), (1160, 700), (1300, 620), (1420, 548), (1480, 540), (1580, 570), (1720, 650), (1880, 720))
        out += [('s', hp, 2.4, kh, 51), ('w', np.vstack([hp, [(1880, 722), (1040, 722)]]), (214, 176, 120), 0.35 * kh, 51),
                ('s', smooth((1000, 722), (1920, 722)), 1.8, 0.7 * kh, 51)]
        fig = dynfig(u, None, G.kartikeya_sit(eyes='down', crown=False), 1470, 544, layer=52, seed=23, s=0.42, f=1, alpha=kh)
        out += fig
    return out


S13 = scene('split', start_v=V('true') - 0.4, build=b_split, dyn=d_split, seed=13)


# ================================================================== S14 the parents walk the same world (shot 13)
_t14a = V('left') - 0.4
_t14b = V('nobring') - 0.4
_D14 = _t14b - _t14a


def d_walk(u, S):
    cx = S.cam(u)[1]
    out = []
    for j, (who, dx) in enumerate((('shiva', -40), ('parvati', 40))):
        out += walkfig(u, lambda **k: G.walker(who, **k), cx + dx, STRIP_GY + 6, 0.42, f=1, layer=60 + j, seed=51 + j,
                       period=1.0 + 0.07 * j, amp=0.5)
    return out


S14 = scene('walk', start_v=_t14a, build=build_strip(0.0, _D14, 960, DESERT[1] + 900 - 300, ocean=False, hill_end=True),
            dyn=d_walk, seed=5, speed=4200, post=lambda out, u, cam, S=None: tint(out, 0.12, DAWN, cam=cam))
S14._cam = lambda u, d=_D14: (1.0, 960 + (DESERT[1] + 600 - 960) * ss(min(1, max(0, u / d))), 540)


# ================================================================== S15 "You are the fruit." (shot 14, card 3)
def d_fruit(u, S):
    tf = S.L(T('fruitis'))
    out = []
    talk = [(tf, S.L(T('fruitis_e')))]
    for j, (who, x) in enumerate((('shiva', 490), ('parvati', 615))):
        out += posed(u, [(-100, dict(arm='side')), (S.L(T('saidonly')), dict(arm='offer'))],
                     lambda **k: G.walker(who, **k), x, HYG + 10, 0.62, 1, layer=60 + j, seed=51 + j,
                     extra=lambda u: dict(mouth=mouth_at(u, 'flat', talk)))
    turn = u > S.L(T('saidonly')) + 0.3
    out += kart_top(u, f=-1 if turn else 1, eyes='open' if turn else 'down')
    k = ss((u - tf - 0.1) / 1.6)
    if k > 0:
        out.insert(0, ('w', ellpoly(KTOP[0] - 20, KTOP[1] - 70, 150 * (0.6 + 0.4 * k), 130 * (0.6 + 0.4 * k)), G.MANGO, 0.42 * k, 38))
        out.insert(0, ('w', ellpoly(KTOP[0] - 20, KTOP[1] - 70, 260, 220), (250, 222, 140), 0.25 * k, 37))
    return out


S15 = scene('fruit', start_v=V('nobring') - 0.4, build=lambda sk, S: b_hill(sk, S, sky=(230, 206, 190)), dyn=d_fruit,
            seed=12, post=lambda out, u, cam, S=None: tint(out, 0.14, DAWN, cam=cam))
S15._cam = camk([(0.0, (1.0, 900, 560)), (S15.L(T('fruitis')), (1.12, 860, 520)), (S15.L(T('fruitis_e')) + 3.0, (1.2, 900, 500))])
S15.texts = [dict(knock=True, txt='You are the fruit.', size=92, x=1420, y=200, t0=S15.L(T('fruitis')),
                  dur=max(1.0, T('fruitis_e') - T('fruitis')))]


# ================================================================== S16 Palani (shot 15)
def b_palani(sk, S):
    b_hill(sk, S, sky=(196, 216, 236))
    sk.on(6)
    sk.at(S.L(T('name')) - 0.2)
    # steps up the slope
    for k in range(12):
        f = k / 11
        x = HX - 520 + f * 560
        y = HYG - 60 - f * 270 + 30 * math.sin(f * 3)
        sk.add(seg((x - 18, y), (x + 18, y - 4)), w=1.8, a=0.75, dur=0.05, adv=0.6)
    # a small shrine roof and a flag on the summit
    tx, ty = KTOP
    sk.at(S.L(T('palani')) - 0.6)
    roof = np.array([(tx - 50, ty + 2), (tx - 34, ty - 46), (tx + 34, ty - 46), (tx + 50, ty + 2)])
    sk.add(np.vstack([roof, roof[:1]]), w=2.4)
    sk.wash(roof, (230, 200, 150), 0.6)
    sk.add(seg((tx, ty - 46), (tx, ty - 110)), w=2.0)
    flag = np.array([(tx, ty - 110), (tx + 40, ty - 98), (tx, ty - 84)])
    sk.add(np.vstack([flag, flag[:1]]), w=1.8)
    sk.wash(flag, (226, 120, 60), 0.8)


def d_palani(u, S):
    k = 1 - ss((u - 0.2) / 1.6)
    out = []
    if k > 0.01:
        for j, (who, x) in enumerate((('shiva', 490), ('parvati', 615))):
            out += dynfig(u, None, G.walker(who, arm='offer'), x, HYG + 10, layer=60 + j, seed=51 + j, s=0.62, f=1, alpha=k)
        out += dynfig(u, None, G.kartikeya_sit(eyes='open', crown=False), KTOP[0] - 20, KTOP[1] + 6, layer=40, seed=23,
                      s=0.62, f=-1, alpha=k)
    out.insert(0, ('w', ellpoly(KTOP[0], KTOP[1] - 40, 240, 180), (250, 222, 140), 0.28, 3))
    return out


S16 = scene('palani', start_v=V('tamil') - 0.4, build=b_palani, dyn=d_palani, seed=12)
S16._cam = camk([(0.0, (1.2, 900, 500)), (1.2, (1.2, 900, 500)), (S16.L(T('name')), (1.15, 900, 520)), (S16.L(T('palani_e')) + 1.0, (1.0, 960, 540))])


# ================================================================== S17 two ways to measure a world (shot 16)
def b_world(sk, S):
    sk.on(0)
    sk.at(-50)
    sk.wash(np.array([(-200, -200), (2200, -200), (2200, 1300), (-200, 1300)]), (236, 232, 220), 0.1)
    sk.on(2)
    sk.at(0.0)
    E = arc(960, 1900, 1100, 1080, 236, 304, 120)
    sk.add(E, w=2.6, dur=1.2)
    sk.wash(np.vstack([E, [(2200, 1300), (-200, 1300)]]), (140, 180, 150), 0.3, delay=0.6)


def d_world_end(u, S):
    th, tw = S.L(T('howfar')), S.L(T('who'))
    out = []
    lit1 = ss((u - th) / 0.6)
    lit2 = ss((u - tw) / 0.6)
    th_ = np.radians(np.linspace(100, -260, 240))
    P = np.stack([960 + 840 * np.cos(th_), 560 + 360 * np.sin(th_)], 1)
    out += dotted(P, min(1, u / 2.0), col=(40, 150, 150), L=20, r=6 + 2 * lit1, gap=30, a=0.7 + 0.3 * lit1)
    if lit1 > 0:
        out.insert(0, ('w', np.vstack([np.stack([960 + 860 * np.cos(th_), 560 + 380 * np.sin(th_)], 1),
                                       np.stack([960 + 820 * np.cos(th_), 560 + 340 * np.sin(th_)], 1)[::-1]]),
                       (120, 200, 190), 0.3 * lit1 * (1 - 0.6 * lit2), 19))
    th2 = np.radians(np.linspace(0, -360, 100))
    R = np.stack([960 + 230 * np.cos(th2), 806 + 30 * np.sin(th2)], 1)
    out += dotted(R, min(1, max(0, (u - 0.6) / 1.6)), col=(240, 196, 60), L=30, r=5 + 2 * lit2, gap=20)
    if lit2 > 0:
        out.insert(0, ('w', ellpoly(960, 760, 300, 120), (250, 210, 110), 0.3 * lit2, 19))
    # the family, together in the ring
    a = ss((u - 0.8) / 1.0)
    if a > 0:
        fam = [(G.walker('shiva'), 860, 1, 0.34), (G.walker('parvati'), 920, 1, 0.34),
               (G.ganesha(pose='stand', hands='namaste'), 1010, -1, 0.42), (G.kartikeya(crown=False, spear=False), 1068, -1, 0.34)]
        for j, (fig, x, f, s_) in enumerate(fam):
            out += dynfig(u, None, fig, x, 806, layer=40 + j, seed=60 + j, s=s_, f=f, alpha=a)
        out += dynfig(u, None, G.peacock(), 1180, 806, layer=36, seed=31, s=0.4, f=-1, alpha=a)
        out += dynfig(u, None, G.mouse(), 760, 806, layer=46, seed=33, s=0.5, f=1, alpha=a)
    return out


S17 = scene('measure', start_v=V('twoways') - 0.4, build=b_world, dyn=d_world_end, seed=17)
S17._cam = camk([(0.0, (1.18, 960, 640)), (S17.L(T('who_e')) + 2.4, (1.0, 960, 560))])


# ================================================================== S18 end card
S18 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=24)
S18.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S18.L(T('subscribe')) + 0.55, dur=1.0)]


# same set, new framing: a straight cut reads cleanly where a dissolve would double every figure (Gemini round 1)
for _sc in (S3, S4, S8, S9, S10):
    _sc.xf_in = 0.0

# captions fade before a hard cut
S7.texts[0]['t_out'] = (S8.start - S7.start) - 0.9
