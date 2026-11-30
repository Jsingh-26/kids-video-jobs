"""Wisdom Tales: What Do You See? (Shiva and Parvati). 16:9, 24 fps, pen line + soft wash."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ink2
from ink2 import (W, H, Sketch, at_time, render_items, compose, seg, poly, arc, ell, ellpoly, bez, quad, smooth,
                  wave, rot, clip_below, clip_poly_below, plen, cut)
from figs_sp import *
import json, os

FPS = 24
XF = 0.7
NOFF = 3.6
# ---- narration timing (filled from mix/narration.timings.jsonl)
TIMES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'times.json')))
NARR_END = TIMES['_end']
GAPS = TIMES['_gaps']          # [(narration time, gap length)]
TAIL = 3.6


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


def cloud(sk, x, y, s=1.0, a=0.8):
    """a curled Japanese cloud"""
    sk.add(smooth((x - 120 * s, y), (x - 60 * s, y - 4 * s), (x, y), (x + 70 * s, y - 2 * s), (x + 130 * s, y)), w=2.0, a=a)
    sk.add(arc(x - 50 * s, y - 22 * s, 30 * s, 22 * s, 150, 390), w=2.0, a=a)
    sk.add(arc(x + 10 * s, y - 34 * s, 40 * s, 32 * s, 170, 400), w=2.0, a=a)
    sk.add(arc(x + 66 * s, y - 18 * s, 26 * s, 18 * s, 190, 420), w=2.0, a=a)
    sk.add(arc(x + 10 * s, y - 30 * s, 14 * s, 12 * s, 180, 470), w=1.4, a=a * 0.7)



def tufts(sk, x0, x1, y, n, a=0.8, seedoff=0):
    rng = np.random.default_rng(100 + seedoff)
    for _ in range(n):
        x = rng.uniform(x0, x1)
        for k in range(3):
            sk.add(quad((x + k * 5, y), (x + k * 5 + (k - 1) * 3, y - 12), (x + k * 7 - 4, y - 18 - 4 * (k == 1))), w=1.4, a=a, dur=0.04, adv=0.3)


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
            draw_text(D, t, u, 'knock')
        for t in self.texts:
            draw_text(D, t, u, 'ink')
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


# ================================================================== props for the tortoise film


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


# ================================================================== figures on the ledge
SX, SY = 720, LEDGE_Y
PX, PY, PS = 1190, LEDGE_Y, 0.92
SHEAD = (SX + SHIVA_HEAD[0], SY + SHIVA_HEAD[1])
PHEAD = (PX - PARV_HEAD[0] * PS, PY + PARV_HEAD[1] * PS)
PBUN = (PX + 26 * PS, PY - 246 * PS)
PPALM = (PX - 72 * PS, PY - 206 * PS)
MID2 = ((SHEAD[0] + PHEAD[0]) / 2, (SHEAD[1] + PHEAD[1]) / 2)


def sh(u, keys, t_rev=None, xf=0.45, speed=2400):
    return figs_blend(u, keys, shiva, SX, SY, layer=20, seed=7, xf=xf, t_rev=t_rev, speed=speed)


def pv(u, keys, t_rev=None, xf=0.45, tilt=0.0, speed=2400):
    return figs_blend(u, keys, parvati, PX, PY, layer=40, seed=9, xf=xf, t_rev=t_rev, speed=speed, s=PS, f=-1,
                      head_rot=tilt, neck=PARV_NECK)


def shade(cx, cy, rx, ry, a=0.16, L=12):
    return [('w', ellpoly(cx, cy, rx, ry, 30), (110, 110, 140), a, L)]


def blend(u, keys, xf=0.0):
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
    bl = blend(u, keys, xf)
    top = max(al for _, al in bl)
    for kw, al in bl:
        if al > 0.01:
            # the stronger pose is drawn whole; the weaker one only lends its lines, so a face change never thins the figure
            items = dynfig(u, t_rev, maker(**kw), x, y, layer=layer, seed=seed, speed=speed, alpha=1.0 if al >= top else al,
                           xf=True, **pl)
            if al < top:
                # only the stronger pose may hide or paint; the weaker one adds faint lines on top
                items = [('s', it[1], it[2], it[3], it[4] + 0.5) for it in items if it[0] == 's']
            out += items
    return out


def camk(keys):
    return lambda u: env(u, keys)


def scr(p, cam):
    return to_screen(p, cam)


# ================================================================== small props
def petal_poly(b, ang, L, w):
    """a pointed petal from base b at angle ang (radians, 0 = up, + = clockwise)"""
    b = np.asarray(b, float)
    d = np.array([math.sin(ang), -math.cos(ang)])
    n = np.array([-d[1], d[0]])
    tip = b + d * L
    return smooth(tuple(b), tuple(b + d * L * 0.45 + n * w), tuple(tip), tuple(b + d * L * 0.45 - n * w), tuple(b))


def lotus(sk, x, y, s=1.0, wash_t=None, col=PINK, L0=10):
    """side-view lotus on a pad; strokes from the current time, washes at wash_t"""
    sk.on(L0)
    pad = ellpoly(x, y + 18 * s, 150 * s, 26 * s, 40)
    sk.occ(pad)
    sk.add(np.vstack([pad, pad[:1]]), w=2.4)
    sk.add(smooth((x - 120 * s, y + 18 * s), (x - 20 * s, y + 30 * s), (x + 110 * s, y + 20 * s)), w=1.2, a=0.5)
    order = [(-1.15, 96, 30, 0), (1.15, 96, 30, 0), (-0.6, 130, 34, 1), (0.6, 130, 34, 1), (0.0, 150, 36, 2),
             (-0.85, 110, 34, 3), (0.85, 110, 34, 3), (-0.3, 136, 34, 4), (0.3, 136, 34, 4)]
    polys = []
    for (a, L, w, lo) in order:
        P = petal_poly((x, y + 6 * s), a, L * s, w * s)
        sk.on(L0 + 1 + lo)
        sk.occ(P)
        sk.add(P, w=2.6)
        sk.add(seg((x, y + 6 * s), (x + math.sin(a) * L * s * 0.7, y + 6 * s - math.cos(a) * L * s * 0.7)), w=1.2, a=0.45)
        polys.append((P, L0 + 1 + lo))
    t_end = sk.t
    sk.at(wash_t if wash_t is not None else t_end)
    sk.on(L0)
    sk.wash(pad, LEAFG, 0.55, dur=1.2)
    for P, Lp in polys:
        sk.on(Lp)
        sk.wash(P, col, 0.6, dur=1.4)
    sk.at(t_end)


def diya(sk, x, y, s=1.0, L0=12):
    """a clay lamp; returns the wick tip"""
    sk.on(L0)
    bowl = smooth((x - 70 * s, y - 20 * s), (x - 50 * s, y + 14 * s), (x, y + 26 * s), (x + 50 * s, y + 14 * s),
                  (x + 86 * s, y - 26 * s), (x + 60 * s, y - 22 * s), (x, y - 18 * s), (x - 70 * s, y - 20 * s))
    sk.occ(bowl)
    sk.add(bowl, w=2.8)
    sk.add(arc(x, y - 19 * s, 66 * s, 7 * s, 180, 360), w=1.6, a=0.7)
    sk.wash(bowl, CLAY, 0.6)
    wick = smooth((x + 62 * s, y - 24 * s), (x + 72 * s, y - 36 * s), (x + 76 * s, y - 44 * s))
    sk.add(wick, w=2.4)
    sk.add(seg((x - 30 * s, y + 26 * s), (x + 30 * s, y + 26 * s)), w=1.6, a=0.6)
    return (x + 76 * s, y - 44 * s)


def flame_poly(x, y, s=1.0, flick=0.0):
    return smooth((x, y + 2 * s), (x - 13 * s, y - 16 * s), (x - 4 * s + 3 * flick, y - 44 * s), (x + 2 * flick, y - 62 * s),
                  (x + 8 * s + 2 * flick, y - 40 * s), (x + 13 * s, y - 16 * s), (x, y + 2 * s))


def flame_items(u, x, y, s=1.0, t0=0.0, L=14):
    if u < t0:
        return []
    g = ss((u - t0) / 0.6)
    fl = math.sin(u * 9) * 2 + math.sin(u * 13.7) * 1.2
    P = flame_poly(x, y, s * (0.3 + 0.7 * g), fl * g)
    return [('w', ellpoly(x, y - 26 * s, 90 * s, 90 * s, 30), (252, 220, 140), 0.35 * g, L - 2),
            ('f', P, 1.0, L), ('s', P, 2.2, g, L), ('w', P, FLAME, 0.9 * g, L),
            ('w', smooth((x, y), (x - 5 * s, y - 14 * s), (x, y - 26 * s), (x + 5 * s, y - 14 * s), (x, y)), (250, 240, 200),
             0.8 * g, L)]


def cloud_outline(circles, c, n=160):
    """one bumpy outline around a group of ellipses, seen from point c"""
    ang = np.linspace(0, 2 * math.pi, n, endpoint=False)
    rs = np.linspace(0, 900, 901)
    X = c[0] + np.cos(ang)[:, None] * rs[None, :]
    Y = c[1] + np.sin(ang)[:, None] * rs[None, :]
    inside = np.zeros_like(X, bool)
    for (ex, ey, rx, ry) in circles:
        inside |= ((X - ex) / rx) ** 2 + ((Y - ey) / ry) ** 2 <= 1
    idx = np.where(inside.any(1), inside.shape[1] - 1 - np.argmax(inside[:, ::-1], 1), 0)
    R = rs[idx]
    return np.stack([c[0] + np.cos(ang) * R, c[1] + np.sin(ang) * R], 1)


def marigold_head(x, y, r, droop=0.0, n=14):
    """ruffled round flower seen from the side-front: outer frill, inner frill, centre.
    droop 0..1 tips it down and closes it."""
    sq = 1 - 0.35 * droop
    tilt = 0.9 * droop

    def frill(rr, amp, ph):
        P = []
        for k in range(n * 6):
            a = 2 * math.pi * k / (n * 6)
            q = rr * (1 + amp * abs(math.sin(n * a / 2 + ph)) ** 0.6 - amp * 0.6)
            px, py = q * math.cos(a), q * math.sin(a) * sq
            ca, sa = math.cos(tilt), math.sin(tilt)
            P.append((x + px * ca - py * sa, y + px * sa + py * ca))
        return np.array(P)
    return frill(r, 0.16, 0.0), frill(r * 0.6, 0.18, 0.7), (x, y, r * 0.24, r * 0.2 * sq)


def tree_stage(sk, x, y, stage):
    """0 seedling, 1 young tree, 2 grand tree, 3 old bare tree, 4 stump with a new seedling"""
    def seedling(xx, yy, sc=1.0):
        sk.add(smooth((xx, yy), (xx + 2 * sc, yy - 30 * sc), (xx, yy - 56 * sc)), w=2.4)
        for sgn in (-1, 1):
            leaf = petal_poly((xx, yy - 46 * sc), sgn * 1.1, 34 * sc, 10 * sc)
            sk.add(leaf, w=2.0)
            sk.wash(leaf, LEAFG, 0.65)
    if stage == 0:
        seedling(x, y)
        return
    if stage == 4:
        stump = np.array([(x - 34, y), (x - 30, y - 50), (x - 10, y - 58), (x + 14, y - 52), (x + 30, y - 56), (x + 34, y)])
        sk.add(stump, w=2.8)
        sk.add(ell(x, y - 54, 30, 6), w=1.6, a=0.7)
        sk.wash(stump, (170, 130, 90), 0.45)
        seedling(x + 120, y, 0.9)
        return
    h = {1: 220, 2: 420, 3: 400}[stage]
    tw = {1: 12, 2: 28, 3: 26}[stage]
    trunk_l = smooth((x - tw, y), (x - tw * 0.7, y - h * 0.4), (x - tw * 0.5, y - h * 0.62))
    trunk_r = smooth((x + tw, y), (x + tw * 0.7, y - h * 0.4), (x + tw * 0.5, y - h * 0.62))
    sk.add(trunk_l, w=2.8)
    sk.add(trunk_r, w=2.8)
    sk.wash(np.vstack([trunk_l, trunk_r[::-1]]), (170, 130, 90), 0.45)
    br = [((0, -0.62), (-0.55, -0.95)), ((0, -0.62), (0.5, -0.98)), ((0, -0.62), (0.05, -1.0)), ((0, -0.5), (-0.35, -0.7)),
          ((0, -0.55), (0.4, -0.72))]
    for (a, b) in br:
        sk.add(smooth((x + a[0] * h, y + a[1] * h), (x + (a[0] + b[0]) * 0.5 * h + 6, y + (a[1] + b[1]) * 0.5 * h),
                      (x + b[0] * h, y + b[1] * h)), w=2.2 if stage == 3 else 2.0)
    if stage == 3:
        for (a, b) in br[:3]:
            ex, ey = x + b[0] * h, y + b[1] * h
            sk.add(smooth((ex, ey), (ex - 18, ey - 20), (ex - 30, ey - 26)), w=1.4)
            sk.add(smooth((ex, ey), (ex + 14, ey - 22), (ex + 26, ey - 30)), w=1.4)
        return
    circ = [(-0.4, -0.86, 0.26), (0.35, -0.9, 0.28), (0, -1.02, 0.3), (-0.12, -0.7, 0.24), (0.22, -0.68, 0.22)]
    P = cloud_outline([(x + cx * h, y + cy * h, r * h, r * h * 0.85) for (cx, cy, r) in circ], (x, y - 0.86 * h))
    sk.on(sk.layer + 1)
    sk.occ(P)
    sk.add(np.vstack([P, P[:1]]), w=2.4)
    sk.wash(P, LEAFG, 0.5)
    for (cx, cy, r) in circ[3:]:
        sk.add(arc(x + cx * h, y + cy * h, r * h * 0.8, r * h * 0.7, 200, 330, 16), w=1.4, a=0.5)


def V(k):
    return v(T(k))


def build_kailash(cap=True):
    def b(sk, S):
        kailash(sk, -50, cap=cap)
    return b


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


# ================================================================== S1 hook: one lotus, ink then colour; title
def b_hook(sk, S):
    sk.at(S.L(T('hook')))
    lotus(sk, 960, 600, s=1.25, wash_t=S.L(T('twoans')) + 0.1)


S1 = scene('hook', start_v=V('hook') - 0.5, build=b_hook, seed=2, speed=1500)
_tt = S1.L(T('both0_e')) + 0.2
S1.dim = lambda u, t=_tt: 1 - 0.75 * ss((u - t) / 0.8)
S1._cam = camk([(0.0, (1.0, 960, 540)), (_tt, (1.3, 960, 520))])
S1.texts = [dict(txt='Wisdom Tales', size=50, x=960, y=400, t0=_tt + 0.1, dur=0.7),
            dict(txt='What Do You See?', size=124, bold=True, x=960, y=520, t0=_tt + 0.4, dur=1.1)]


# ================================================================== S2 Kailash, Shiva in meditation
def b_s2(sk, S):
    kailash(sk, 0.2)
    # draw-in: occluders sit there from the start (invisible on bare paper), and the sky/ridge washes wait for the
    # ridge lines, so no paper-coloured rectangles show over a half-washed sky
    rl = max([it[-2] + it[-1] for it in sk.items if it[0] == 's' and it[4] == 1] or [0.0])
    for i, it in enumerate(sk.items):
        if it[0] == 'f' and it[3] <= 2:
            sk.items[i] = it[:-2] + (0.0, 0.01)
        elif it[0] == 'w' and it[4] <= 1:
            sk.items[i] = it[:-2] + (max(it[-2], rl), it[-1])


def d_s2(u, S):
    return sh(u, [(-100, dict(eyes='closed'))], t_rev=S.L(T('high')) + 1.4)


S2 = scene('kailash', start_v=V('high') - 0.4, build=b_s2, dyn=d_s2, seed=3, speed=4200)
S2._cam = camk([(0.0, (1.0, 960, 540)), (S2.L(T('closed')), (1.05, 900, 560)), (S2.L(T('still_e')) + 0.5, (1.35, 800, 600))])


# ================================================================== S3 Parvati comes and waits
def d_s3(u, S):
    tb = S.L(T('waited')) + 0.7
    keys = [(-100, dict(eyes='open', mouth='smile', flowers=False)),
            (S.L(T('fresh')) + 0.3, dict(eyes='open', mouth='smile', flowers=True)),
            (tb, dict(eyes='closed', mouth='smile', flowers=True)),
            (tb + 0.16, dict(eyes='open', mouth='smile', flowers=True))]
    return (sh(u, [(-100, dict(eyes='closed'))]) +
            pv(u, keys, t_rev=S.L(T('parv')) + 0.2, xf=0.12 if u > tb - 0.1 else 0.7))


S3 = scene('parvati', start_v=V('parv') - 0.4, build=build_kailash(), dyn=d_s3, seed=3)
S3._cam = camk([(0.0, (1.35, 800, 600)), (S3.L(T('silk')), (1.3, 980, 620)), (S3.L(T('waited_e')) + 0.5, (1.25, 1000, 620))])


# ================================================================== S4 time passes; Shiva opens his eyes
def d_s4(u, S):
    k = ss(u / max(1.0, S.L(T('atlast'))))
    x = 380 + 1100 * k
    y = 150 - 60 * math.sin(math.pi * k)
    out = [('s', ell(x, y, 46, 46), 2.6, 1.0, 1), ('w', ellpoly(x, y, 44, 44), GOLD, 0.6, 1),
           ('w', ellpoly(x, y, 110, 110), (252, 226, 160), 0.22, 1)]
    sx = 60 - 160 * k
    out += shade(SX + 40 + sx, SY + 4, 150, 16, L=7) + shade(PX - 10 + sx, SY + 4, 130, 14, L=7)
    out += sh(u, [(-100, dict(eyes='closed'))]) + pv(u, [(-100, dict(eyes='open', mouth='smile'))])
    return out


S4 = scene('time', start_v=V('sun') - 0.4, build=build_kailash(), dyn=d_s4, seed=3)
S4._cam = camk([(0.0, (1.0, 960, 540)), (S4.L(T('atlast')), (1.0, 960, 540))])


def d_s4b(u, S):
    keys = [(-100, dict(eyes='closed')), (S.L(T('opened')) + 0.2, dict(eyes='half')), (S.L(T('opened_e')) + 0.1, dict(eyes='open'))]
    return sh(u, keys, xf=0.45) + pv(u, [(-100, dict(eyes='open', mouth='smile'))])


S4b = scene('eyes', start_v=V('atlast') - 0.3, build=build_kailash(), dyn=d_s4b, seed=3)
S4b._cam = camk([(0.0, (2.7, SHEAD[0] - 40, SHEAD[1] + 90)), (6.0, (2.85, SHEAD[0] - 36, SHEAD[1] + 80))])


# ================================================================== S5 "What do you see?"
def d_s5(u, S):
    tilt = -0.07 * ss((u - S.L(T('whatsee'))) / 0.8)
    return (sh(u, [(-100, dict(eyes='open'))]) +
            pv(u, [(-100, dict(eyes='open', mouth='smile'))], tilt=tilt))


S5 = scene('question', start_v=V('smiled') - 0.3, build=build_kailash(), dyn=d_s5, seed=3)
S5._cam = camk([(0.0, (1.5, MID2[0] + 10, 640)), (S5.L(T('whatsee_e')) + 1.4, (1.7, MID2[0] - 40, 620))])


# ================================================================== S6 "I see mortal flesh."
def d_s6(u, S):
    return sh(u, [(-100, dict(eyes='open'))]) + pv(u, [(-100, dict(eyes='open', mouth='smile'))], tilt=-0.07)


S6 = scene('looked', start_v=V('looked') - 0.3, build=build_kailash(), dyn=d_s6, seed=3)
S6._cam = camk([(0.0, (2.7, SHEAD[0] - 40, SHEAD[1] + 90)), (6.0, (2.85, SHEAD[0] - 36, SHEAD[1] + 80))])


def d_s6b(u, S):
    keys = [(-100, dict(eyes='open', mouth='smile')), (S.L(T('mortal_e')) + 0.6, dict(eyes='open', mouth='faint'))]
    return sh(u, [(-100, dict(eyes='open'))]) + pv(u, keys, tilt=-0.07 + 0.07 * ss((u - S.L(T('mortal_e'))) / 1.5), xf=0.8)


S6b = scene('mortal', start_v=V('mortal') - 0.25, build=build_kailash(), dyn=d_s6b, seed=3)
S6b._cam = camk([(0.0, (1.8, PHEAD[0] - 10, 640)), (6.0, (1.86, PHEAD[0] - 10, 636))])
_td = S6b.L(T('mortal'))
S6b.post = lambda out, u, cam, t=_td: drain(out, ss((u - t) / 2.0))
S6b.texts = [dict(knock=True, txt='I see mortal flesh.', size=88, x=1390, y=170, t0=_td, dur=max(0.8, T('mortal_e') - T('mortal')))]

INK = lambda out, u, cam: drain(out, 1.0)


# ================================================================== S7 why Shiva is right (all bare ink)
def d_s7a(u, S):
    return sh(u, [(-100, dict(eyes='open'))]) + pv(u, [(-100, dict(eyes='open', mouth='faint'))])


S7a = scene('inkwide', start_v=V('fleshis') - 0.4, build=build_kailash(), dyn=d_s7a, seed=3, post=INK)
S7a._cam = camk([(0.0, (1.8, PHEAD[0] - 10, 636)), (S7a.L(T('right_e')), (1.25, 960, 610))])


FLW = (960, 470)


def d_s7b(u, S):
    """the flower: fresh, drooping, wilted, one smooth change"""
    t1, t2 = S.L(T('flowers')) + 0.8, S.L(T('flowers_e')) + 0.8
    droop = 0.55 * ss((u - t1) / 1.4) + 0.45 * ss((u - t2) / 1.4)
    sk = Sketch(31, speed=3000)
    sk.at(-100)
    sk.on(10)
    x, y = FLW
    hx, hy = x + 120 * droop, y + 170 * droop
    sk.add(smooth((x - 20, 900), (x - 10, 720), (x + 16 * droop, y + 110 + 30 * droop), (hx, hy + 60 - 20 * droop)), w=3.0)
    for sgn, ly in ((-1, 770), (1, 700)):
        leaf = petal_poly((x - 12, ly), sgn * (1.0 + 0.6 * droop), 110 - 20 * droop, 28 - 6 * droop)
        sk.add(leaf, w=2.4)
        sk.wash(leaf, LEAFG, 0.6)
    outer, inner, (cx, cy, rx, ry) = marigold_head(hx, hy, 118 * (1 - 0.22 * droop), droop)
    sk.on(11)
    sk.occ(outer)
    sk.add(np.vstack([outer, outer[:1]]), w=2.4)
    sk.wash(outer, MARIGOLD, 0.6)
    sk.on(12)
    sk.occ(inner)
    sk.add(np.vstack([inner, inner[:1]]), w=2.0)
    sk.wash(inner, (236, 150, 60), 0.6)
    sk.on(13)
    c = ellpoly(cx, cy, rx, ry, 24)
    sk.occ(c)
    sk.add(np.vstack([c, c[:1]]), w=2.2)
    sk.wash(c, (190, 110, 50), 0.6)
    out = at_time(sk.items, 1e9)
    # petals drop in the last stage
    tp = t2 + 0.6
    for k, (px, a0, dl) in enumerate([(-140, 0.4, 0.0), (110, -0.3, 0.35), (-30, 1.2, 0.7)]):
        p = ss((u - tp - dl) / 1.3)
        if p > 0:
            yy = hy + 40 + (890 - hy - 40) * p
            for P in petal(hx + px * p, yy, a0 + 2 * p, 2.2):
                out.append(('s', P, 2.0, 1.0, 14))
    out += [('s', smooth((300, 900), (960, 905), (1620, 898)), 2.0, 0.6, 2)]
    return out


S7b = scene('wilt', start_v=V('flowers') - 0.3, dyn=d_s7b, seed=4, post=INK, cam=(1.0, 960, 560))


def d_s7c(u, S):
    m = ss((u - S.L(T('snow')) - 0.4) / 2.6)
    cp = cap_poly(m * 0.9)
    out = [('w', cp, SNOWC, 0.75, 3), ('s', cp[len(cp) // 2:], 1.6, 0.7, 3)]
    if m > 0.05:
        for k, dx in enumerate((-30, 20, 60)):
            P = smooth((PEAK[0] + dx, 330 - 110 * m + 20), (PEAK[0] + dx * 1.6 + 12, 430), (PEAK[0] + dx * 2.2 - 8, 540),
                       (PEAK[0] + dx * 2.6 + 6, 640))
            n = max(2, int(len(P) * min(1, m * 1.4)))
            out.append(('s', P[:n], 1.8, 0.8, 5))
    return out


S7c = scene('melt', start_v=V('snow') - 0.3, build=build_kailash(cap=False), dyn=d_s7c, seed=3, post=INK)
S7c._cam = camk([(0.0, (1.3, 1100, 420)), (4.0, (1.36, 1140, 410))])


def d_s7d(u, S):
    """each stage draws itself in; the one before fades quickly away"""
    keys = [(-100, 0), (S.L(T('born')) + 0.2, 1), (S.L(T('growsold')) - 0.3, 2), (S.L(T('growsold_e')) + 0.1, 3),
            (S.L(T('gone')) + 0.3, 4)]
    out = []
    for i, (t, st) in enumerate(keys):
        nxt = keys[i + 1][0] if i + 1 < len(keys) else 1e9
        if u < t or u > nxt + 0.45:
            continue
        sk = Sketch(40, speed=2600)
        sk.at(0)
        sk.on(10 + 2 * i)
        tree_stage(sk, 900, 820, st)
        items = at_time(sk.items, (u - t) * 1.6 if t > -50 else 1e9)
        if u > nxt:
            items = fade(items, 1 - ss((u - nxt) / 0.45))
        out += items
    return out


def b_s7d(sk, S):
    sk.at(-50)
    sk.on(0)
    sk.wash(np.array([(-200, -200), (2200, -200), (2200, 840), (-200, 840)]), SKYC, 0.15)
    sk.on(2)
    g = smooth((-200, 822), (500, 818), (960, 822), (1500, 816), (2200, 822))
    sk.add(g, w=2.4)
    sk.wash(np.vstack([g, [(2200, 1300), (-200, 1300)]]), (190, 180, 150), 0.25)
    tufts(sk, 100, 1800, 830, 16, seedoff=4)


S7d = scene('tree', start_v=V('every') - 0.3, build=b_s7d, dyn=d_s7d, seed=5, post=INK, cam=(1.0, 960, 560))
S7d._cam = camk([(0.0, (1.15, 940, 620)), (8.0, (1.0, 960, 560))])


def d_s7e(u, S):
    return sh(u, [(-100, dict(eyes='open'))]) + pv(u, [(-100, dict(eyes='open', mouth='faint'))])


S7e = scene('seeing', start_v=V('sawthings') - 0.3, build=build_kailash(), dyn=d_s7e, seed=3, post=INK)
S7e._cam = camk([(0.0, (2.7, SHEAD[0] - 40, SHEAD[1] + 90)), (6.0, (2.85, SHEAD[0] - 36, SHEAD[1] + 80))])


# ================================================================== S8 beauty? imagination.
def d_s8(u, S):
    return sh(u, [(-100, dict(eyes='open'))]) + pv(u, [(-100, dict(eyes='open', mouth='faint'))], tilt=-0.05)


def p_s8(out, u, cam, S=None):
    g = ss((u - S.L(T('beauty_e')) + 0.6) / 1.2)
    bx, by = scr(PBUN, cam)
    return drain(out, 1.0, keep=g * front(bx, by, 95 * cam[0], soft=40))


S8 = scene('beauty', start_v=V('beauty') - 0.3, build=build_kailash(), dyn=d_s8, seed=3)
S8.post = lambda out, u, cam, S=S8: p_s8(out, u, cam, S)
S8._cam = camk([(0.0, (1.8, PHEAD[0] - 10, 640)), (4.0, (1.86, PHEAD[0], 632))])


S8b = scene('imagination', start_v=V('imag') - 0.25, build=build_kailash(), dyn=d_s8, seed=3)
S8b.post = lambda out, u, cam: drain(out, 1.0, keep=front(*scr(PBUN, cam), 95 * cam[0], soft=40))
S8b._cam = camk([(0.0, (2.7, SHEAD[0] - 40, SHEAD[1] + 90)), (6.0, (2.85, SHEAD[0] - 36, SHEAD[1] + 80))])


# ================================================================== S9 "What is creation without imagination?"
def d_s9(u, S):
    ta, tb = S.L(T('argue')) + 0.3, S.L(T('onemore')) - 0.2
    keys = [(-100, dict(eyes='open', mouth='faint')), (ta, dict(eyes='closed', mouth='smile')), (tb, dict(eyes='open', mouth='smile'))]
    return sh(u, [(-100, dict(eyes='open'))]) + pv(u, keys, xf=0.6)


def p_s9(out, u, cam, S=None):
    # after her question the colour around her flower widens a little: a hint of what is coming
    g = ss((u - S.L(T('creation_e')) - 0.1) / 2.2)
    return drain(out, 1.0, keep=front(*scr(PBUN, cam), (95 + 150 * g) * cam[0], soft=40 + 80 * g, seed=6))


S9 = scene('creation', start_v=V('argue') - 0.3, build=build_kailash(), dyn=d_s9, seed=3)
S9.post = lambda out, u, cam, S=S9: p_s9(out, u, cam, S)
S9._cam = camk([(0.0, (1.6, PHEAD[0] + 10, 600)), (S9.L(T('creation_e')) + 3.0, (1.5, PHEAD[0] - 70, 590))])
_tc = S9.L(T('creation'))
_dc = T('creation_e') - T('creation')
S9.texts = [dict(knock=True, txt='What is creation', size=84, x=960, y=150, t0=_tc, dur=_dc * 0.45),
            dict(knock=True, txt='without imagination?', size=84, x=960, y=242, t0=_tc + _dc * 0.45, dur=_dc * 0.55)]


# ================================================================== S10 a grey world, S11 colour comes back
GW_FLOWER = (640, 720)
GW_HOR = 560
GW_SUN = (1310, 560)
GW_LAMP = (960, 800)


def b_world(sk, S, lit=False):
    sk.at(-50)
    sk.on(0)
    sk.wash(np.array([(-400, -300), (2400, -300), (2400, GW_HOR), (-400, GW_HOR)]), (236, 176, 150), 0.3)
    for j in range(5):
        top = GW_HOR - 40 - 36 * j
        sk.wash(np.array([(-400, top), (2400, top), (2400, GW_HOR), (-400, GW_HOR)]), (246, 200, 120), 0.07)
    sk.on(2)
    hz = smooth((-400, GW_HOR), (500, GW_HOR - 4), (1200, GW_HOR + 2), (2400, GW_HOR - 2))
    sk.add(hz, w=2.4)
    sk.wash(np.vstack([hz, [(2400, 1400), (-400, 1400)]]), (170, 176, 140), 0.32)
    for (x, y, L) in [(200, 640, 140), (900, 620, 120), (1600, 650, 160), (450, 900, 110), (1500, 920, 120)]:
        sk.add(smooth((x, y), (x + L * 0.5, y + 4), (x + L, y)), w=1.4, a=0.5, dur=0.1, adv=0.3)
    # the flower: stem and leaves, petals mostly fallen
    x, y = GW_FLOWER
    sk.on(6)
    sk.add(smooth((x, y + 160), (x + 6, y + 80), (x - 4, y)), w=2.8)
    for sgn, ly in ((-1, y + 110), (1, y + 70)):
        leaf = petal_poly((x, ly), sgn * 1.1, 70, 18)
        sk.add(leaf, w=2.2)
        sk.wash(leaf, LEAFG, 0.6)
    sk.add(ell(x - 4, y - 6, 16, 12), w=2.4)
    sk.wash(ellpoly(x - 4, y - 6, 16, 12), (230, 170, 60), 0.7)
    for k, a in enumerate((-0.4, 0.5)):
        P = petal_poly((x - 4, y - 8), a, 60, 16)
        sk.occ(P)
        sk.add(P, w=2.2)
        sk.wash(P, PINK, 0.6)
    for (px, py, a) in [(x - 90, y + 168, 0.3), (x + 70, y + 172, -0.5), (x + 140, y + 166, 1.1), (x - 160, y + 174, 2.0)]:
        for P in petal(px, py, a, 2.0):
            sk.add(P, w=1.8)
        sk.wash(ellpoly(px, py, 18, 9), PINK, 0.6)
    # the lamp
    diya(sk, *GW_LAMP, s=1.3, L0=12)


def d_world(u, S, fall=True):
    out = []
    x, y = GW_FLOWER
    if fall:
        tf = S.L(T('aflower')) + 0.8
        for k, (a0, dx) in enumerate([(-1.2, -70), (1.0, 90), (2.2, 30)]):
            t0 = tf + k * 0.7
            p = min(1.0, max(0.0, (u - t0) / 2.4))
            px = x - 4 + math.sin(a0) * 50 + dx * p + 18 * math.sin(p * 6 + k)
            py = y - 8 - math.cos(a0) * 50 + (180 - (-math.cos(a0) * 50)) * p * p
            ang = a0 + p * 3
            if p >= 1.0:
                py = y + 168
            for P in petal(px, py, ang, 2.0):
                out.append(('s', P, 1.8, 1.0, 8))
            out.append(('w', ellpoly(px, py, 18, 9), PINK, 0.6, 8))
    # the sun: half sinking below the horizon
    ts = S.L(T('asunset'))
    k = ss((u - ts) / 4.0) if fall else 1.0
    cx, cy, r = GW_SUN[0], GW_HOR - 40 + 60 * k, 80
    C = ellpoly(cx, cy, r, r, 60)
    C = np.stack([C[:, 0], np.minimum(C[:, 1], GW_HOR)], 1)
    out += [('f', C, 1.0, 1), ('s', np.vstack([C, C[:1]]), 2.6, 1.0, 1), ('w', C, (246, 160, 80), 0.75, 1),
           ] + [('w', ellpoly(cx, GW_HOR, 120 + 50 * j, 50 + 22 * j, 40), (246, 190, 120), 0.07, 1) for j in range(4)]
    return out


def p_grey(out, u, cam):
    return tint(drain(out, 1.0), 0.14, (150, 152, 160))


S10 = scene('grey', start_v=V('think') - 0.3, build=b_world, dyn=d_world, seed=10, post=p_grey)
S10._cam = camk([(0.0, (1.35, 720, 640)), (S10.L(T('aflower')), (1.5, 680, 680)), (S10.L(T('asunset')) - 0.4, (1.5, 680, 680)),
                 (S10.L(T('asunset')) + 0.6, (1.5, 1260, 520)), (S10.L(T('alltrue')) - 0.3, (1.5, 1280, 520)),
                 (S10.L(T('alltrue')) + 0.8, (1.0, 960, 560)), (S10.L(T('ifend')), (1.0, 960, 560)),
                 (S10.L(T('loveany_e')) + 0.4, (1.8, GW_LAMP[0] + 40, 720))])

WICK = (GW_LAMP[0] + 76 * 1.3, GW_LAMP[1] - 44 * 1.3)


def d_bloom(u, S):
    return d_world(u, S) + flame_items(u, *WICK, s=1.2, t0=S.L(T('weadd')) + 0.2, L=15)


def p_bloom(out, u, cam, S=None):
    t0 = S.L(T('weadd')) + 0.7
    r = 1900 * ss((u - t0) / 5.5) ** 0.9
    m = front(*scr(WICK, cam), max(1.0, r), soft=140, seed=2)
    return drain(out, 1.0, keep=m)


S11 = scene('bloom', start_v=V('weadd') - 0.3, build=b_world, dyn=d_bloom, seed=10)
S11.post = lambda out, u, cam, S=S11: p_bloom(out, u, cam, S)
S11._cam = camk([(0.0, (1.8, GW_LAMP[0] + 40, 720)), (S11.L(T('weadd')) + 1.0, (1.8, GW_LAMP[0] + 40, 720)),
                 (S11.L(T('paints_e')) + 0.6, (1.0, 960, 560))])


def d_s11b(u, S):
    return sh(u, [(-100, dict(eyes='open'))]) + pv(u, [(-100, dict(eyes='open', mouth='smile', hand='flower'))])


def p_s11b(out, u, cam, S=None):
    t0 = S.L(T('weknow')) + 0.4
    r = 2000 * ss((u - t0) / 6.0)
    return drain(out, 1.0, keep=np.maximum(front(*scr(PPALM, cam), max(1.0, r), soft=150, seed=5),
                                             front(*scr(PBUN, cam), 95 * cam[0], soft=40)))


S11b = scene('spread', start_v=V('weknow') - 0.3, build=build_kailash(), dyn=d_s11b, seed=3)
S11b.post = lambda out, u, cam, S=S11b: p_s11b(out, u, cam, S)
S11b._cam = camk([(0.0, (1.4, 1020, 640)), (S11b.L(T('still2_e')) + 2.5, (1.0, 960, 540))])


# ================================================================== S12 the rangoli at the door
RC = (960, 600)
R_COLS = [MARIGOLD, PINK, (120, 170, 214), LEAFG, (236, 196, 90), (200, 60, 80)]


def b_rangoli(sk, S):
    sk.at(-50)
    sk.on(0)
    # the doorstep seen from above: a threshold beam at the top, floor below
    beam = np.array([(-300, 40), (2300, 40), (2300, 170), (-300, 170)])
    sk.add(seg((-300, 170), (2300, 170)), w=2.8)
    sk.add(seg((-300, 40), (2300, 40)), w=2.4)
    sk.wash(beam, (170, 120, 80), 0.5)
    for x in range(-200, 2300, 260):
        sk.add(smooth((x, 70), (x + 90, 76), (x + 180, 72)), w=1.3, a=0.5, dur=0.1, adv=0.3)
    sk.add(seg((520, 40), (520, -200)), w=2.6)
    sk.add(seg((1400, 40), (1400, -200)), w=2.6)
    sk.wash(np.array([(-300, 170), (2300, 170), (2300, 1400), (-300, 1400)]), (214, 200, 176), 0.3)
    diya(sk, 1450, 800, s=1.0, L0=8)
    # the pattern, drawn ring by ring from the line "That is why we draw a rangoli"
    t = S.L(T('rangoli')) + 0.2
    cx, cy = RC
    sk.at(t)
    sk.on(4)
    rings = []
    c0 = ellpoly(cx, cy, 34, 34, 30)
    sk.add(np.vstack([c0, c0[:1]]), w=2.4, dur=0.3)
    rings.append([(c0, R_COLS[4])])
    p1 = []
    for k in range(8):
        a = k * math.pi / 4
        P = petal_poly((cx + 38 * math.sin(a), cy - 38 * math.cos(a)), a, 120, 36)
        sk.add(P, w=2.4, dur=0.16, adv=0.7)
        p1.append((P, R_COLS[1] if k % 2 else R_COLS[0]))
    rings.append(p1)
    p2 = []
    for k in range(16):
        a = (k + 0.5) * math.pi / 8
        P = petal_poly((cx + 150 * math.sin(a), cy - 150 * math.cos(a)), a, 70, 22)
        sk.add(P, w=2.2, dur=0.08, adv=0.6)
        p2.append((P, R_COLS[3] if k % 2 else R_COLS[2]))
    rings.append(p2)
    o = ellpoly(cx, cy, 250, 250, 90)
    sk.add(np.vstack([o, o[:1]]), w=2.4, dur=0.8)
    for k in range(32):
        a = k * math.pi / 16
        sk.add(ell(cx + 278 * math.sin(a), cy - 278 * math.cos(a), 7, 7), w=2.0, dur=0.03, adv=0.5)
    halves = []
    for a0, a1 in ((-5, 185), (175, 365)):
        halves.append((np.vstack([arc(cx, cy, 250, 250, a0, a1, 60), arc(cx, cy, 228, 228, a1, a0, 60)]), R_COLS[5]))
    rings.append(halves)
    t_end = sk.t
    sk.on(3)
    for i, ring in enumerate(rings):
        sk.at(t + 0.5 + i * (t_end - t) / len(rings))
        for P, col in ring:
            sk.wash(P, col, 0.7, dur=0.9)


def d_rangoli(u, S):
    out = flame_items(u, 1450 + 76, 800 - 44, s=1.0, t0=-10, L=12)
    ts = S.L(T('swept'))
    if u > ts:
        rng = np.random.default_rng(9)
        for k in range(16):
            a = rng.uniform(-0.5, 0.5)
            st = ts + rng.uniform(0, 0.8)
            p = max(0.0, u - st)
            r0 = 270 + rng.uniform(-10, 10)
            x = RC[0] + r0 * math.cos(a) + 70 * p + rng.uniform(-6, 6) * p
            y = RC[1] + r0 * math.sin(a) - 8 * p
            al = max(0.0, 1 - p / 2.2)
            if al > 0:
                out.append(('s', ell(x, y, 3, 3), 2.0, al, 9))
    return out


S12 = scene('rangoli', start_v=V('rangoli') - 0.3, build=b_rangoli, dyn=d_rangoli, seed=12, speed=2600)
S12._cam = camk([(0.0, (1.3, 960, 580)), (S12.L(T('swept_e')) + 0.8, (1.12, 1000, 560))])


# ================================================================== S13 Shiva said nothing (eyes stay open)
def d_s13(u, S):
    keys = [(-100, dict(eyes='open')), (S.L(T('saidnothing_e')) + 0.6, dict(eyes='open', mouth='faint'))]
    out = sh(u, keys, xf=0.8) + pv(u, [(-100, dict(eyes='open', mouth='smile'))])
    # one petal falls, still pink
    tp = S.L(T('saidnothing')) + 0.5
    p = max(0.0, (u - tp) / 6.0)
    if 0 < p < 1:
        px = MID2[0] + 40 * math.sin(p * 7)
        py = 300 + 520 * p
        for P in petal(px, py, p * 5, 1.4):
            out.append(('s', P, 1.8, 1.0, 60))
        out.append(('w', ellpoly(px, py, 13, 7), PINK, 0.7, 60))
    return out


S13 = scene('open', start_v=V('saidnothing') - 0.3, build=build_kailash(), dyn=d_s13, seed=3)
S13._cam = camk([(0.0, (1.6, MID2[0], 620)), (8.0, (1.7, MID2[0], 606))])


# ================================================================== S14 both are true
def d_s14(u, S):
    out = sh(u, [(-100, dict(eyes='open', mouth='faint'))]) + pv(u, [(-100, dict(eyes='open', mouth='smile'))])
    tp = S.L(T('ends')) - 0.2
    p = max(0.0, (u - tp) / 7.0)
    if 0 < p < 1:
        px = 900 + 500 * p + 30 * math.sin(p * 9)
        py = 420 + 360 * p
        for P in petal(px, py, p * 6, 1.3):
            out.append(('s', P, 1.6, 1.0 - 0.6 * max(0, p - 0.8) / 0.2, 60))
        out.append(('w', ellpoly(px, py, 12, 6), PINK, 0.7, 60))
    return out


def p_s14(out, u, cam, S=None):
    g = ss((u - S.L(T('beautiful'))) / 2.5)
    return tint(out, 0.16 * g, (240, 180, 140))


S14 = scene('both', start_v=V('ends') - 0.3, build=build_kailash(), dyn=d_s14, seed=3)
S14.post = lambda out, u, cam, S=S14: p_s14(out, u, cam, S)
_c13 = S13._cam(S14.start - S13.start)   # pick up exactly where the S13 push-in is, so the dissolve is seamless
S14._cam = camk([(0.0, _c13), (S14.L(T('true2_e')), (1.0, 960, 540))])
S14.texts = [dict(knock=True, txt='Both are true.', size=92, x=520, y=200, t0=S14.L(T('true2')) + 0.2, dur=0.9)]


# ================================================================== S15 end card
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


S15 = scene('end', start_v=V('subscribe') - 0.6, build=b_end, seed=24)
S15.texts = [dict(txt='Wisdom Tales', size=94, bold=True, x=960, y=432, t0=1.4, dur=1.1),
             dict(txt='Subscribe for more', size=60, x=960, y=918, t0=S15.L(T('subscribe')) + 0.55, dur=1.0)]
