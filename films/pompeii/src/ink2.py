"""Ink engine for Lost Worlds / Myths in Ink (16:9). Lost Worlds film 1 (Pompeii): accent ink = ember orange #D9642B.
Ink engine for Myths in Ink (16:9): warm brown-black reed-pen line on cream paper, earth washes, one red ink
(pomegranate red) and a night mode (umber over the paper, lifted locally by GLOW washes: torchlight).
Forked from the Wisdom Tales engine (marker-on-white).

Items, each on a layer (higher layers sit in front):
  ('s', P, w, a, L, t0, d)       a line, revealed along its path from t0 over d seconds
  ('k', poly, a, L, t0, d)       an ink-filled shape (hair), fades in
  ('f', poly, a, L, t0, d)       an occluder: hides lower layers' ink and wash inside poly
  ('w', poly, col, a, L, t0, d)  a soft watercolour wash, fades in
Dynamic items (per frame) use the same tuples without t0, d.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1920, 1080
SS = 2
WR = 4                      # washes are painted at 1/4 size, then blown up: soft, bleeding edges
PAPER = np.array([241, 230, 208], np.float32)   # warm cream laid paper
INK = np.array([43, 29, 20], np.float32)        # sepia-black
RED = np.array([217, 100, 43], np.float32)       # LOST WORLDS FILM 1 (Pompeii): the accent ink is EMBER ORANGE (#D9642B), the mountain's fire only; the name RED is kept for the API (sk.red, redfill, red=True)
UMBER = np.array([74, 56, 43], np.float32)      # night: the paper under an umber wash
HIC = (256, 256, 256)       # highlight wash colour (sentinel)
GLOW = (257, 257, 257)      # light wash (sentinel): lifts the night locally (torch, hearth, the Sun)
GLOW_SOFT = 9               # blur of light washes, in quarter-size pixels
NIGHT = 0.0                 # 0 = day; 0.6-0.85 = night scenes (set per frame by the film)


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

    def red(self, P, w=3.0, a=1.0, speed=None, wob=0.5, dur=None, adv=0.85):
        """a line in the accent red"""
        P = np.asarray(P, float)
        if len(P) < 2:
            return self
        P = self.wobble(P, wob)
        d = dur if dur is not None else max(0.04, plen(P) / (speed or self.speed))
        self.items.append(('r', P, w, a, self.layer, self.t, d))
        self.t += d * adv
        return self

    def pale(self, P, w=2.4, a=1.0, speed=None, wob=0.5, dur=None, adv=0.85):
        """a line in PALE ink (lighter than the paper; drawn over the night): marks in the dark, white cast outlines"""
        P = np.asarray(P, float)
        if len(P) < 2:
            return self
        P = self.wobble(P, wob)
        d = dur if dur is not None else max(0.04, plen(P) / (speed or self.speed))
        self.items.append(('p', P, w, a, self.layer, self.t, d))
        self.t += d * adv
        return self

    def redfill(self, poly_, a=1.0, dur=0.35):
        self.items.append(('q', np.asarray(poly_, float), a, self.layer, self.t, dur))
        return self

    def text(self, txt, x, y, size=60, font='serif', anchor='mm', a=1.0, red=False, dur=None, track=0, adv=0.9):
        """lettering, inked left to right (a wipe) over dur seconds. font: serif | serif_i | serif_b | hand"""
        d = dur if dur is not None else max(0.3, 0.045 * len(txt))
        pay = dict(txt=txt, x=x, y=y, size=size, font=font, anchor=anchor, red=red, track=track)
        self.items.append(('t', pay, a, self.layer, self.t, d))
        self.t += d * adv
        return self

    def glow(self, poly_, a=0.8, dur=0.6, delay=0.0):
        """light at night: lifts the umber inside poly (soft edged)"""
        self.items.append(('w', np.asarray(poly_, float), GLOW, a, self.layer, self.t + delay, dur))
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
        if it[0] in ('s', 'r', 'p'):
            P = it[1] if f >= 1 else cut(it[1], f)
            if len(P) > 1:
                out.append((it[0], P, it[2], it[3], it[4]))
        elif it[0] == 'w':
            out.append(('w', it[1], it[2], it[3] * f, it[4]))
        elif it[0] == 't':
            out.append(('t', it[1], it[2], f, it[3]))
        else:
            out.append((it[0], it[1], it[2] * f, it[3]))
    return out


# ------------------------------------------------------------------ lettering
FONT_FILES = {'serif': 'EBGaramond[wght].ttf', 'serif_b': 'EBGaramond[wght].ttf', 'serif_i': 'EBGaramond-Italic[wght].ttf',
              'hand': 'Kalam-Regular.ttf'}
FONT_DIR = None
_FC = {}


def font(name, size):
    from PIL import ImageFont
    import os
    k = (name, int(size))
    if k not in _FC:
        d = FONT_DIR or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts')
        f = ImageFont.truetype(os.path.join(d, FONT_FILES[name]), max(4, int(size)))
        if name == 'serif_b':
            try:
                f.set_variation_by_name('SemiBold')
            except Exception:
                pass
        _FC[k] = f
    return _FC[k]


def text_box(pay, size_scale=1.0):
    """(x0, y0, x1, y1) of lettering at scene scale"""
    f = font(pay['font'], pay['size'] * size_scale)
    w = _track_w(pay['txt'], f, pay.get('track', 0) * size_scale)
    b = f.getbbox(pay['txt'] or ' ')
    h = b[3] - b[1]
    ax, ay = pay['anchor']
    x = pay['x'] - (0 if ax == 'l' else (w if ax == 'r' else w / 2))
    y = pay['y'] - (0 if ay == 't' else (h if ay == 'b' else h / 2))
    return x, y, x + w, y + h


def _track_w(txt, f, track):
    if not track:
        return f.getlength(txt)
    return sum(f.getlength(c) for c in txt) + track * max(0, len(txt) - 1)


def _draw_text(img, pay, z, cx, cy, frac, a, s):
    """letter pay onto img (L, SS scale) with a soft left-to-right wipe"""
    f = font(pay['font'], pay['size'] * z * s)
    track = pay.get('track', 0) * z * s
    x0, y0, x1, y1 = text_box(pay)
    px = ((x0 - cx) * z + W / 2) * s
    py = ((y0 - cy) * z + H / 2) * s
    wpx = (x1 - x0) * z * s
    hpx = (y1 - y0) * z * s
    b = f.getbbox(pay['txt'] or ' ')
    tmp = Image.new('L', (int(wpx) + 8, int(hpx + b[1]) + int(0.4 * pay['size'] * z * s) + 8), 0)
    dt = ImageDraw.Draw(tmp)
    if not track:
        dt.text((4, 4 - b[1] + b[1]), pay['txt'], font=f, fill=int(255 * min(1, a)))
    else:
        xx = 4
        for c in pay['txt']:
            dt.text((xx, 4), c, font=f, fill=int(255 * min(1, a)))
            xx += f.getlength(c) + track
    if frac < 1:
        m = np.clip((frac * (tmp.size[0] + 40) - np.arange(tmp.size[0])) / 40.0, 0, 1).astype(np.float32)
        arr = np.asarray(tmp, np.float32) * m[None, :]
        tmp = Image.fromarray(arr.astype(np.uint8))
    img.paste(255, (int(px) - 4, int(py) - 4 - int(b[1] * 0)), tmp) if False else None
    base = np.asarray(img, np.float32)
    X, Y = int(px) - 4, int(py) - 4 - int(b[1])
    T = np.asarray(tmp, np.float32)
    ys, xs = max(0, Y), max(0, X)
    ye, xe = min(base.shape[0], Y + T.shape[0]), min(base.shape[1], X + T.shape[1])
    if ye <= ys or xe <= xs:
        return img
    base = base.copy()
    base[ys:ye, xs:xe] = np.maximum(base[ys:ye, xs:xe], T[ys - Y:ye - Y, xs - X:xe - X])
    return Image.fromarray(base.astype(np.uint8))


def _draw_text_off(img, pay, z, cx, cy, frac, a, o):
    """_draw_text into a canvas whose origin sits at o (SS pixels)"""
    big = Image.new('L', img.size, 0)
    # shift: draw at full-frame coords minus the canvas origin
    f = font(pay['font'], pay['size'] * z * SS)
    track = pay.get('track', 0) * z * SS
    x0, y0, x1, y1 = text_box(pay)
    px = ((x0 - cx) * z + W / 2) * SS - o[0]
    py = ((y0 - cy) * z + H / 2) * SS - o[1]
    b = f.getbbox(pay['txt'] or ' ')
    d = ImageDraw.Draw(big)
    v = int(255 * max(0, min(1, a)))
    if not track:
        d.text((px, py - b[1]), pay['txt'], font=f, fill=v)
    else:
        xx = px
        for c in pay['txt']:
            d.text((xx, py - b[1]), c, font=f, fill=v)
            xx += f.getlength(c) + track
    T = np.asarray(big, np.float32)
    if frac < 1:
        wpx = (x1 - x0) * z * SS
        soft = max(8.0, 0.08 * wpx)
        edge = px + frac * (wpx + soft)
        m = np.clip((edge - np.arange(T.shape[1])) / soft, 0, 1).astype(np.float32)
        # the whole line shows faintly from the first moment (as wet ink soaking through), so a frame caught mid-way
        # never reads as a cut-off word; the pen then darkens it left to right
        m = np.maximum(m, 0.45 * min(1.0, frac * 5.0))
        T = T * m[None, :]
    return Image.fromarray(np.maximum(np.asarray(img, np.float32), T).astype(np.uint8))


# ------------------------------------------------------------------ render
BOIL = None
BOIL_PX = 0.55


def _box(pts, pad, lim_w, lim_h):
    """integer box [x0, x1) x [y0, y1) around points, padded and clipped to the canvas, or None"""
    if not pts:
        return None
    P = np.vstack(pts)
    x0 = int(math.floor(P[:, 0].min() - pad)); x1 = int(math.ceil(P[:, 0].max() + pad)) + 1
    y0 = int(math.floor(P[:, 1].min() - pad)); y1 = int(math.ceil(P[:, 1].max() + pad)) + 1
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(lim_w, x1), min(lim_h, y1)
    if x1 <= x0 or y1 <= y0:
        return None
    return x0, x1, y0, y1


def render_items(items, cam):
    """items (dynamic form) -> (D, WF, R, LT): ink darkness (H,W), wash factor (H,W,3), red-ink darkness (H,W) and
    light (H,W, 0..1, from GLOW washes). Each layer is drawn only inside the box its items cover."""
    z, cx, cy = cam

    def tf(P, s):
        return ((np.asarray(P, float) - (cx, cy)) * z + (W / 2, H / 2)) * s

    layers = sorted(set(it[-1] for it in items))
    D = np.zeros((H, W), np.float32)
    R = np.zeros((H, W), np.float32)
    LT = np.zeros((H, W), np.float32)
    WF = np.ones((H, W, 3), np.float32)
    WT = wash_tex()
    off = None
    if BOIL is not None:
        off = np.random.default_rng(1000 + BOIL).normal(0, BOIL_PX, (4096, 2, 2))
    PL = None
    pale_its = [it for it in items if it[0] == 'p']
    if pale_its:
        im = Image.new("L", (W * SS, H * SS), 0)
        dp = ImageDraw.Draw(im)
        for it in pale_its:
            _line(dp, tf(it[1], SS), it[2] * z * SS, it[3])
        PL = np.asarray(im.reduce(SS), np.float32) / 255.0
    _LAST['pale'] = PL
    items = [it for it in items if it[0] != 'p']
    for L in layers:
        its = [it for it in items if it[-1] == L]
        strokes, fills, masks, washes = [], [], [], {}
        for k, it in enumerate(its):
            kind = it[0]
            if kind in ('s', 'r'):
                _, P, w, a, _L = it
                Q = tf(P, SS)
                if off is not None:
                    o0, o1 = off[k % len(off)]
                    f = np.linspace(0, 1, len(Q))[:, None]
                    Q = Q + (o0 + (o1 - o0) * f) * SS
                strokes.append((Q, w * z * SS, a))
            elif kind in ('k', 'q'):
                _, P, a, _L = it
                if a > 0.01:
                    fills.append((tf(P, SS), a))
            elif kind == 'f':
                _, P, a, _L = it
                if a > 0.01:
                    masks.append((tf(P, SS), a))
            elif kind == 'w':
                _, P, col, a, _L = it
                if a > 0.01:
                    washes.setdefault(col, []).append((tf(P, 1.0 / WR), a))
        # occluders hide lower layers' ink, red ink and wash
        bx = _box([q for q, _ in masks], 2 * SS, W * SS, H * SS)
        if bx:
            x0, x1, y0, y1 = (bx[0] // SS, -(-bx[1] // SS), bx[2] // SS, -(-bx[3] // SS))
            x1, y1 = min(W, x1), min(H, y1)
            msk = Image.new("L", ((x1 - x0) * SS, (y1 - y0) * SS), 0)
            dm = ImageDraw.Draw(msk)
            o = np.array([x0 * SS, y0 * SS], float)
            for q, a in masks:
                dm.polygon([tuple(p) for p in q - o], fill=int(255 * min(1, a)))
            M = np.asarray(msk.reduce(SS), np.float32) / 255.0
            D[y0:y1, x0:x1] *= (1 - M)
            R[y0:y1, x0:x1] *= (1 - M)
            WF[y0:y1, x0:x1] = WF[y0:y1, x0:x1] * (1 - M[..., None]) + M[..., None]
        # washes, painted at 1/WR size inside their box, then blown up
        for col, polys in washes.items():
            bq = _box([q for q, _ in polys], 4, W // WR, H // WR)
            if not bq:
                continue
            qx0, qx1, qy0, qy1 = bq
            # the quarter-size mask is drawn at twice that size and box-reduced: antialiased edges, so a wash seen
            # big (a camera push-in) keeps a soft round edge instead of a staircase of square steps
            im = Image.new("L", ((qx1 - qx0) * 2, (qy1 - qy0) * 2), 0)
            dw = ImageDraw.Draw(im)
            o = np.array([qx0, qy0], float)
            for q, a in polys:
                dw.polygon([tuple(p) for p in (q - o) * 2.0], fill=int(255 * min(1, a)))
            im = im.reduce(2)
            fx0, fx1, fy0, fy1 = qx0 * WR, qx1 * WR, qy0 * WR, qy1 * WR
            if col == GLOW:     # light: very soft, no paper texture
                pad = 24
                big = Image.new("L", (im.size[0] + 2 * pad, im.size[1] + 2 * pad), 0); big.paste(im, (pad, pad))
                im = big.filter(ImageFilter.GaussianBlur(GLOW_SOFT))
                qx0, qy0, qx1, qy1 = qx0 - pad, qy0 - pad, qx1 + pad, qy1 + pad
                fx0, fx1, fy0, fy1 = qx0 * WR, qx1 * WR, qy0 * WR, qy1 * WR
                cx0, cy0 = max(0, -fx0), max(0, -fy0)
                A = np.asarray(im.resize((fx1 - fx0, fy1 - fy0), Image.BICUBIC), np.float32) / 255.0
                A = A[cy0:cy0 + min(H, fy1) - max(0, fy0), cx0:cx0 + min(W, fx1) - max(0, fx0)]
                fx0, fy0, fx1, fy1 = max(0, fx0), max(0, fy0), min(W, fx1), min(H, fy1)
                LT[fy0:fy1, fx0:fx1] = 1 - (1 - LT[fy0:fy1, fx0:fx1]) * (1 - A)
                continue
            A = np.asarray(im.resize((fx1 - fx0, fy1 - fy0), Image.BICUBIC), np.float32) / 255.0 * WT[fy0:fy1, fx0:fx1]
            if col == HIC:          # highlight: lifts paper toward pure white
                kk = 255.0 / PAPER - 1.0
                WF[fy0:fy1, fx0:fx1] *= (1 + A[..., None] * kk[None, None, :])
                continue
            c = 1 - np.array(col, np.float32) / 255.0
            WF[fy0:fy1, fx0:fx1] *= (1 - A[..., None] * c[None, None, :])
        # ink lines and ink fills (black and red kept apart)
        for red in (False, True):
            sel = [it for it in its if it[0] in (('r', 'q') if red else ('s', 'k'))]
            txts = [it for it in its if it[0] == 't' and bool(it[1]['red']) == red and it[2] * min(1, it[3] * 3) > 0.01]
            if not sel and not txts:
                continue
            sq = [(tf(it[1], SS), it[2] * z * SS, it[3]) if it[0] in ('s', 'r') else (tf(it[1], SS), it[2]) for it in sel]
            pts = [x[0] for x in sq]
            for it in txts:
                x0_, y0_, x1_, y1_ = text_box(it[1])
                pts.append(tf(np.array([(x0_ - 10, y0_ - it[1]['size'] * 0.4), (x1_ + 10, y1_ + it[1]['size'] * 0.4)]), SS))
            pad = max([x[1] for x in sq if len(x) == 3] + [0]) / 2 + 2 * SS
            bi = _box(pts, pad, W * SS, H * SS)
            if not bi:
                continue
            x0, x1, y0, y1 = (bi[0] // SS, -(-bi[1] // SS), bi[2] // SS, -(-bi[3] // SS))
            x1, y1 = min(W, x1), min(H, y1)
            ink = Image.new("L", ((x1 - x0) * SS, (y1 - y0) * SS), 0)
            di = ImageDraw.Draw(ink)
            o = np.array([x0 * SS, y0 * SS], float)
            for it, x in zip(sel, sq):
                if it[0] in ('s', 'r'):
                    q, w, a = x
                    if off is not None:
                        pass
                    _line(di, q - o, w, a)
                elif x[1] > 0.01:
                    di.polygon([tuple(p) for p in x[0] - o], fill=int(255 * min(1, x[1])))
            for it in txts:
                ink = _draw_text(ink, it[1], z, cx - x0 / z, cy - y0 / z, it[3], it[2], SS) if False else \
                    _draw_text_off(ink, it[1], z, cx, cy, it[3], it[2], o)
            T = np.asarray(ink.reduce(SS), np.float32) / 255.0
            if red:
                R[y0:y1, x0:x1] = np.maximum(R[y0:y1, x0:x1], T)
                D[y0:y1, x0:x1] *= (1 - T)
            else:
                D[y0:y1, x0:x1] = np.maximum(D[y0:y1, x0:x1], T)
                R[y0:y1, x0:x1] *= (1 - T)
    return D, WF, R, LT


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


_LAST = {'pale': None}
PALE = np.array([246, 240, 226], np.float32)    # pale ink (lighter than the paper): marks in the dark, cast outlines


def compose(D, WF, R=None, LT=None, night=None, pale=None):
    """paper x washes, under the umber night (lifted by light), then ink and red ink on top; then PALE ink (the 'p'
    items of the last render_items call, or pale= an array) over everything"""
    P, G = paper()
    base = P * WF
    n = NIGHT if night is None else night
    if n > 0.001:
        nf = n * (1 - 0.92 * LT) if LT is not None else n + np.zeros(D.shape, np.float32)
        tint = (UMBER / PAPER)[None, None, :]
        base = base * (1 - nf[..., None]) + base * tint * nf[..., None]
        if LT is not None:          # warm light over the lifted area
            base = base * (1 + 0.10 * LT[..., None] * np.array([1.0, 0.7, 0.3], np.float32)[None, None, :])
    d = np.clip(D * G, 0, 1)[..., None]
    out = base * (1 - d) + INK[None, None, :] * d
    if R is not None:
        r = np.clip(R * (0.75 + 0.25 * G), 0, 1)[..., None]
        out = out * (1 - r) + RED[None, None, :] * r
    PLA = pale if pale is not None else _LAST.get('pale')
    _LAST['pale'] = None
    if PLA is not None and PLA.shape == D.shape:
        p = np.clip(PLA * (0.8 + 0.2 * G), 0, 1)[..., None]
        out = out * (1 - p) + PALE[None, None, :] * p
    return out


def to_image(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
