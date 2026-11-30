"""Marker-on-white ink engine for Wisdom Tales (16:9).

Items, each on a layer (higher layers sit in front):
  ('s', P, w, a, L, t0, d)       a line, revealed along its path from t0 over d seconds
  ('k', poly, a, L, t0, d)       an ink-filled shape (hair), fades in
  ('f', poly, a, L, t0, d)       an occluder: hides lower layers' ink and wash inside poly
  ('w', poly, col, a, L, t0, d)  a soft watercolour wash, fades in
Dynamic items (per frame) use the same tuples without t0, d.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

W, H = 1920, 1080
SS = 2
WR = 4                      # washes are painted at 1/4 size, then blown up: soft, bleeding edges
PAPER = np.array([247, 244, 236], np.float32)
INK = np.array([24, 23, 27], np.float32)
HIC = (256, 256, 256)       # highlight wash colour (sentinel)


# ------------------------------------------------------------------ geometry
def plen(P):
    return float(np.sum(np.hypot(*np.diff(P, axis=0).T))) if len(P) > 1 else 0.0


def cut(P, f):
    if f >= 1:
        return P
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    L = d[-1] * f
    k = int(np.searchsorted(d, L))
    if k <= 0:
        return P[:1]
    a = (L - d[k - 1]) / max(1e-9, d[k] - d[k - 1])
    return np.vstack([P[:k], P[k - 1] + (P[k] - P[k - 1]) * a])


def seg(a, b, n=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = n or max(2, int(np.hypot(*(b - a)) / 10) + 2)
    return a + (b - a) * np.linspace(0, 1, n)[:, None]


def poly(*pts):
    out = [seg(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    return np.vstack([o if i == 0 else o[1:] for i, o in enumerate(out)])


def arc(cx, cy, rx, ry, a0, a1, n=None):
    n = n or max(8, int(abs(a1 - a0) * max(rx, ry) / 9) + 4)
    a = np.radians(np.linspace(a0, a1, n))
    return np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a)], 1)


def ell(cx, cy, rx, ry, start=200, over=14):
    return arc(cx, cy, rx, ry, start, start + 360 + over)


def ellpoly(cx, cy, rx, ry, n=40):
    return arc(cx, cy, rx, ry, 0, 360, n)[:-1]


def bez(p0, p1, p2, p3, n=None):
    p0, p1, p2, p3 = (np.asarray(p, float) for p in (p0, p1, p2, p3))
    n = n or max(8, int((np.hypot(*(p3 - p0)) + np.hypot(*(p1 - p0)) + np.hypot(*(p2 - p3))) / 10))
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3


def quad(p0, p1, p2, n=None):
    p0, p1, p2 = (np.asarray(p, float) for p in (p0, p1, p2))
    return bez(p0, p0 + (p1 - p0) * 2 / 3, p2 + (p1 - p2) * 2 / 3, p2, n)


def smooth(*pts, n=None):
    """Catmull-Rom curve through the points"""
    P = np.asarray(pts, float)
    if len(P) < 3:
        return seg(P[0], P[-1])
    P = np.vstack([P[0] * 2 - P[1], P, P[-1] * 2 - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        k = n or max(4, int(np.hypot(*(p2 - p1)) / 8) + 2)
        t = np.linspace(0, 1, k, endpoint=False)[:, None]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2][None])
    return np.vstack(out)


def wave(x0, x1, y, amp, period, phase=0.0, step=8):
    x = np.arange(x0, x1 + step, step, dtype=float)
    return np.stack([x, y + amp * np.sin(x / period * 2 * math.pi + phase)], 1)


def rot(P, c, ang):
    """rotate points about c by ang radians (screen coords, y down: + turns clockwise)"""
    P = np.asarray(P, float)
    cs, sn = math.cos(ang), math.sin(ang)
    d = P - c
    return np.stack([c[0] + d[:, 0] * cs - d[:, 1] * sn, c[1] + d[:, 0] * sn + d[:, 1] * cs], 1)


def clip_below(P, ymax):
    """split a polyline into the pieces with y <= ymax"""
    out, cur = [], []
    for i in range(len(P)):
        p = P[i]
        if p[1] <= ymax:
            if not cur and i > 0 and P[i - 1][1] > ymax:
                q = P[i - 1]
                t = (ymax - q[1]) / (p[1] - q[1])
                cur.append(q + (p - q) * t)
            cur.append(p)
        else:
            if cur:
                q = P[i - 1]
                t = (ymax - q[1]) / (p[1] - q[1])
                cur.append(q + (p - q) * t)
                out.append(np.array(cur))
                cur = []
    if len(cur) > 1:
        out.append(np.array(cur))
    return [c for c in out if len(c) > 1]


def clip_poly_below(P, ymax):
    """Sutherland-Hodgman: keep the part of polygon P with y <= ymax"""
    out = []
    n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        ia, ib = a[1] <= ymax, b[1] <= ymax
        if ia:
            out.append(a)
        if ia != ib:
            t = (ymax - a[1]) / (b[1] - a[1])
            out.append(a + (b - a) * t)
    return np.array(out) if len(out) >= 3 else None


def hatch_lines(P, ang, sp, rng, shrink=0.15):
    P = np.asarray(P, float)
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    M = np.array([[c, -s], [s, c]])
    R = P @ M
    out = []
    n = len(R)
    for y in np.arange(R[:, 1].min() + sp * 0.5, R[:, 1].max(), sp):
        xs = []
        for i in range(n):
            x1, y1 = R[i]
            x2, y2 = R[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[0::2], xs[1::2]):
            L = b - a
            if L < 5:
                continue
            a2 = a + L * shrink * rng.uniform(0, 1)
            b2 = b - L * shrink * rng.uniform(0, 1)
            out.append(np.array([[a2, y], [b2, y]]) @ M.T)
    return out


# ------------------------------------------------------------------ sketch
class Sketch:
    """Items with reveal times (scene seconds). Lines are drawn at `speed` px/s."""

    def __init__(self, seed=1, speed=1700.0):
        self.items = []
        self.t = 0.0
        self.rng = np.random.default_rng(seed)
        self.speed = speed
        self.layer = 0

    def at(self, t):
        self.t = t
        return self

    def on(self, layer):
        self.layer = layer
        return self

    def wobble(self, P, amt):
        if amt <= 0 or len(P) < 2:
            return P
        n = len(P)
        k = max(2, n // 8)
        ctrl = self.rng.normal(0, amt, (k, 2))
        xs = np.linspace(0, 1, k)
        u = np.linspace(0, 1, n)
        return P + np.stack([np.interp(u, xs, ctrl[:, 0]), np.interp(u, xs, ctrl[:, 1])], 1)

    def add(self, P, w=3.2, a=1.0, speed=None, wob=0.6, dur=None, adv=0.85):
        P = np.asarray(P, float)
        if len(P) < 2:
            return self
        P = self.wobble(P, wob)
        d = dur if dur is not None else max(0.04, plen(P) / (speed or self.speed))
        self.items.append(('s', P, w, a, self.layer, self.t, d))
        self.t += d * adv
        return self

    def inkfill(self, poly_, a=1.0, dur=0.35):
        self.items.append(('k', np.asarray(poly_, float), a, self.layer, self.t, dur))
        return self

    def occ(self, poly_, dur=0.3, t=None):
        self.items.append(('f', np.asarray(poly_, float), 1.0, self.layer, self.t if t is None else t, dur))
        return self

    def wash(self, poly_, col, a=0.4, dur=0.9, delay=0.0):
        self.items.append(('w', np.asarray(poly_, float), tuple(col), a, self.layer, self.t + delay, dur))
        return self

    def hatch(self, P, ang=40, sp=10, w=1.6, a=0.6, total=0.5):
        lines = hatch_lines(P, ang, sp, self.rng)
        if not lines:
            return self
        each = total / len(lines)
        t0 = self.t
        for i, q in enumerate(lines):
            self.items.append(('s', q, w, a * self.rng.uniform(0.75, 1.0), self.layer, t0 + i * each, max(0.03, each * 1.5)))
        self.t = t0 + total * 0.9
        return self

    def end(self):
        return max((it[-2] + it[-1] for it in self.items), default=0.0)

    def squeeze(self, i0, t_start, t_end):
        """retime items i0.. to fit between t_start and t_end (only ever speeds up)"""
        S = self.items[i0:]
        if not S:
            return
        end = max(it[-2] + it[-1] for it in S)
        if end <= t_end:
            return
        k = (t_end - t_start) / max(1e-6, end - t_start)
        self.items[i0:] = [it[:-2] + (t_start + (it[-2] - t_start) * k, it[-1] * k) for it in S]
        self.t = t_end


def at_time(items, u):
    """built items -> visible dynamic-style items at scene time u"""
    out = []
    for it in items:
        t0, d = it[-2], it[-1]
        if u < t0:
            continue
        f = 1.0 if d <= 0 else min(1.0, (u - t0) / d)
        if it[0] == 's':
            P = it[1] if f >= 1 else cut(it[1], f)
            if len(P) > 1:
                out.append(('s', P, it[2], it[3], it[4]))
        elif it[0] == 'w':
            out.append(('w', it[1], it[2], it[3] * f, it[4]))
        else:
            out.append((it[0], it[1], it[2] * f, it[3]))
    return out


# ------------------------------------------------------------------ render
BOIL = None
BOIL_PX = 0.55


def render_items(items, cam):
    """items (dynamic form) -> darkness (H,W) and wash factor (H,W,3)"""
    z, cx, cy = cam

    def tf(P, s):
        return ((np.asarray(P, float) - (cx, cy)) * z + (W / 2, H / 2)) * s

    layers = sorted(set(it[-1] for it in items))
    D = np.zeros((H, W), np.float32)
    WF = np.ones((H, W, 3), np.float32)
    off = None
    if BOIL is not None:
        off = np.random.default_rng(1000 + BOIL).normal(0, BOIL_PX, (4096, 2, 2))
    for L in layers:
        its = [it for it in items if it[-1] == L]
        ink = Image.new("L", (W * SS, H * SS), 0)
        di = ImageDraw.Draw(ink)
        has_m = any(it[0] == 'f' for it in its)
        if has_m:
            msk = Image.new("L", (W * SS, H * SS), 0)
            dm = ImageDraw.Draw(msk)
        washes = {}
        for k, it in enumerate(its):
            kind = it[0]
            if kind == 's':
                _, P, w, a, _L = it
                Q = tf(P, SS)
                if off is not None:
                    o0, o1 = off[k % len(off)]
                    f = np.linspace(0, 1, len(Q))[:, None]
                    Q = Q + (o0 + (o1 - o0) * f) * SS
                _line(di, Q, w * z * SS, a)
            elif kind == 'k':
                _, P, a, _L = it
                if a > 0.01:
                    di.polygon([tuple(p) for p in tf(P, SS)], fill=int(255 * min(1, a)))
            elif kind == 'f':
                _, P, a, _L = it
                if a > 0.01:
                    dm.polygon([tuple(p) for p in tf(P, SS)], fill=int(255 * min(1, a)))
            elif kind == 'w':
                _, P, col, a, _L = it
                if a <= 0.01:
                    continue
                if col not in washes:
                    washes[col] = Image.new("L", (W // WR, H // WR), 0)
                ImageDraw.Draw(washes[col]).polygon([tuple(p) for p in tf(P, 1.0 / WR)], fill=int(255 * min(1, a)))
        if has_m:
            M = np.asarray(msk.reduce(SS), np.float32) / 255.0
            D *= (1 - M)
            WF = WF * (1 - M[..., None]) + M[..., None]
        for col, im in washes.items():
            A = np.asarray(im.resize((W, H), Image.BICUBIC), np.float32) / 255.0 * wash_tex()
            if col == HIC:          # highlight: lifts paper toward pure white (only the sheet uses it)
                k = 255.0 / PAPER - 1.0
                WF *= (1 + A[..., None] * k[None, None, :])
                continue
            c = 1 - np.array(col, np.float32) / 255.0
            WF *= (1 - A[..., None] * c[None, None, :])
        D = np.maximum(D, np.asarray(ink.reduce(SS), np.float32) / 255.0)
    return D, WF


def _line(d, Q, w, a):
    xy = [tuple(p) for p in Q]
    v = int(255 * max(0.0, min(1.0, a)))
    wi = max(1, int(round(w)))
    d.line(xy, fill=v, width=wi, joint="curve")
    if wi > 2:
        r = w / 2
        for p in (xy[0], xy[-1]):
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=v)


# ------------------------------------------------------------------ paper
_P = {}


def _noise(shape, cell, rng):
    h, w = shape
    c = rng.standard_normal((h // cell + 2, w // cell + 2)).astype(np.float32)
    im = Image.fromarray(((c * 40) + 128).clip(0, 255).astype(np.uint8)).resize((w + 2 * cell, h + 2 * cell), Image.BICUBIC)
    return np.asarray(im, np.float32)[cell:cell + h, cell:cell + w] / 128 - 1


def paper():
    if 'p' not in _P:
        rng = np.random.default_rng(11)
        big = _noise((H, W), 220, rng)
        mid = _noise((H, W), 36, rng)
        fine = rng.standard_normal((H, W)).astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        vig = 1 - 0.07 * np.clip(r - 0.45, 0, None) ** 1.5
        tone = (1 + 0.012 * big + 0.008 * mid + 0.006 * fine) * vig
        _P['p'] = PAPER[None, None, :] * tone[..., None]
        _P['g'] = np.clip(0.86 + 0.14 * (0.6 * _noise((H, W), 2, rng) + 0.4 * rng.standard_normal((H, W)).astype(np.float32)), 0.55, 1.0)
        _P['wt'] = np.clip(0.82 + 0.25 * _noise((H, W), 14, rng) + 0.1 * _noise((H, W), 60, rng), 0.5, 1.1).astype(np.float32)
    return _P['p'], _P['g']


def wash_tex():
    paper()
    return _P['wt']


def compose(D, WF):
    P, G = paper()
    d = np.clip(D * G, 0, 1)[..., None]
    out = (P * WF) * (1 - d) + INK[None, None, :] * d
    return out


def to_image(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
