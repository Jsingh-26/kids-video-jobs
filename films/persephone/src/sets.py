"""Myths in Ink, film 1 (Persephone and Hades): the 13 drawn locations S1-S13 of the plan (section 5c).
S14, the desk, belongs to the cards builder.

Every set is one function

    set_xxx(sk, variant='...', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False, **kw)

  sk       an ink2.Sketch: the set is inked into it, big forms first, detail after, washes bleeding in after the lines
  variant  see each set
  t0       shot time the first stroke starts (ignored when pre=True)
  pre      True: the set is already fully drawn at the shot's first frame (all items at negative time), for returning places
  x0,width the set's world span in x is x0 .. x0+width (layout scales to any width >= 1920; ask 2600-3400 for long pans)
  layer    the set uses layers layer .. layer+8 (keep figures at layer+10 or above; foreground helpers default to layer+40)
  speed    ink speed in px/s (default 3600); dur: squeeze the whole set into dur seconds (default: at most MAX_DRAW = 20 s;
           most sets ink in 7-16 s)
  book     True: the lighter, rounder picture-book line of Chapter 1 (thinner, less wobble, fewer details)

and returns a dict of anchors:
  'ground'   function x -> y where figures stand        'bounds'  (x0, x1, y0, y1) world area the set covers
  'night'    suggested night value (0 day, 0.6-0.8 night)  'glows'   [(x, y, r)] suggested light sources
  'dyn'      {name: function(u, ...) -> dynamic items} small moving things (wind, smoke, ripples, flames ...)
  named positions (x, y) such as 'throne', 'well', 'hearth', 'chasm_left' ... (listed in each set's docstring)
  't_end'    shot time the set is fully inked;  'items' (i0, i1) the set's slice of sk.items;  'layers' (first, last)

Dynamic items use ink2's per-frame form: ('s', P, w, a, L), ('r', P, w, a, L), ('k', poly, a, L), ('q', poly, a, L),
('f', poly, a, L), ('w', poly, col, a, L). A shot adds them in S.dyn(u).

Parallax (S5, S12 road): the set puts each depth on its own layer and returns 'par' {name: layer} and 'depth' {layer: k};
parallax_items(items, {layer: dx}) shifts the visible items of those layers each frame (k=0 far sky ... 1 foreground).

Sets (world bounds and variants in each docstring):
  S1  set_meadow(variant='spring'|'empty'|'split'|'cutaway')      S8  set_well('day')
  S2  set_chasm('open'|'sealed'|'way_up')                         S9  set_house('day'|'night'|'table')
  S3  set_underworld('hall'|'stair'|'gloom')                       S10 set_temple('bare'|'plan'|'built'|'interior'|'hillside'|'front')
  S4  set_olympus('temple'|'far')                                  S11 set_fields('wheat'|'barren'|'blooming'|'cutaway'|'jars')
  S5  set_night_road('night'|'dawn')                               S12 set_sacred_way('road'|'exterior'|'interior'|'ruin')
  S6  set_cave('night'|'close')                                    S13 set_frieze('band'|'garden') + frieze_figure(kind, x, fr=...)
  S7  set_sun_sky('high'|'low')

Props usable anywhere (each draws at the sketch cursor on the current layer): olive(), cypress(), flower(), flower_clump(),
grass(), wheat_ear(), rock(), rockface(), cloud(), cloud_bank(), ridge(), sea(), stars(), crescent(), column(), steps(),
entablature(), temple_front(), throne(), couch(), klismos(), stool(), loom(), amphora(), altar(), tripod_lamp(),
pomegranate_tree(), doorway(), house_block(), town(), roof_edge(), stele(), basket(), kykeon_bowl(), cradle(), meander().
Dynamic helpers (return per-frame items): fire_items(), smoke_items(), rays_items(), sea_ripples(), blades(), parallax_items().

Engine notes (ink2 behaviour the sets work around): washes of one colour in one layer replace each other instead of
stacking (use wash(..., k=n) / tone() to stack); wash edges are rasterised at 1/4 size (keep free wash edges wavy or under
an ink line); glows stack only across layers (_glow puts three on consecutive layers for a soft falloff).
"""
import math
import numpy as np
from ink2 import (Sketch, seg, poly, arc, ell, ellpoly, bez, quad, smooth, wave, rot, plen, clip_poly_below, GLOW, HIC)
from pal import (OCHRE, GOLDW, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, LINEN, WINE, FIRE)

DEF_SPEED = 3600.0
MAX_DRAW = 20.0        # default ceiling on a set's inking time in seconds (pass dur to choose)
PRE_T = -900.0
FG_LAYER = 40           # default layer for foreground dynamic items (in front of figures)
_WS = 1.0               # width scale (book mode 0.72)
_WOB = 1.0              # wobble scale (book mode 0.4)
_BOOK = False


# =================================================================== run context
class _Run:
    """sets the sketch cursor, layer and speed for one set and restores them afterwards"""

    def __init__(self, sk, t0, pre, layer, speed, dur, book=False, seed=None):
        global _WS, _WOB, _BOOK
        self.sk, self.pre, self.dur, self.L0 = sk, pre, dur, layer
        self.i0 = len(sk.items)
        self.saved = (sk.layer, sk.speed, sk.t, sk.rng)
        self.t_start = PRE_T if pre else t0
        sk.speed = speed or DEF_SPEED
        sk.at(self.t_start)
        sk.on(layer)
        if seed is not None:
            sk.rng = np.random.default_rng(seed)
        _WS, _WOB, _BOOK = (0.72, 0.35, True) if book else (1.0, 1.0, False)

    def L(self, k):
        self.sk.on(self.L0 + k)
        return self.sk

    def finish(self, an):
        global _WS, _WOB, _BOOK
        sk = self.sk
        cursor = sk.t
        if self.pre:
            sk.squeeze(self.i0, PRE_T, -0.05)
        elif self.dur:
            sk.squeeze(self.i0, self.t_start, self.t_start + self.dur)
        else:       # never let a set take longer than MAX_DRAW to ink unless asked (dense wheat or flowers)
            sk.squeeze(self.i0, self.t_start, self.t_start + MAX_DRAW)
        its = sk.items[self.i0:]
        end = max((it[-2] + it[-1] for it in its), default=self.t_start)
        layers = [it[-3] for it in its]
        sk.layer, sk.speed, t_prev, sk.rng = self.saved
        sk.t = t_prev if self.pre else min(cursor, end)
        an['t_end'] = end
        an['items'] = (self.i0, len(sk.items))
        an['layers'] = (min(layers), max(layers)) if layers else (self.L0, self.L0)
        an.setdefault('glows', [])
        an.setdefault('dyn', {})
        an.setdefault('night', 0.0)
        _WS, _WOB, _BOOK = 1.0, 1.0, False
        return an


# =================================================================== strokes
def pen(sk, P, w=4.0, a=1.0, wob=0.8, adv=0.85, speed=None):
    """a reed-pen stroke with a pressure taper: thin at both ends, full width in the middle"""
    P = np.asarray(P, float)
    if len(P) < 2:
        return
    w *= _WS
    P = sk.wobble(P, wob * _WOB)
    d_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    Ltot = d_[-1]
    d = max(0.04, Ltot / (speed or sk.speed))
    t = sk.t
    sk.items.append(('s', P, w * 0.55, a, sk.layer, t, d))
    if Ltot > 24 and len(P) >= 4:
        i0 = int(np.searchsorted(d_, Ltot * 0.14))
        i1 = int(np.searchsorted(d_, Ltot * 0.86))
        if i1 - i0 >= 2:
            sk.items.append(('s', P[i0:i1], w, a, sk.layer, t + d * 0.14, d * 0.72))
    sk.t = t + d * adv


def ln(sk, P, w=2.0, a=1.0, wob=0.6, **kw):
    sk.add(P, w=w * _WS, a=a, wob=wob * _WOB, **kw)


def flick(sk, P, w=1.4, a=0.8, wob=0.3):
    """a tiny detail stroke that hardly advances the clock"""
    sk.add(P, w=w * _WS, a=a, wob=wob * _WOB, dur=0.05, adv=0.22)


def tone(col, k):
    """the same wash colour under another key: ink2 paints all washes of one colour in a layer into one mask, so
    overlapping washes of one colour replace each other; a toned copy stacks on top instead"""
    return (col[0], col[1], min(255, col[2] + k)) if k else tuple(col)


def wash(sk, P, col, a=0.4, dur=1.1, delay=0.15, k=0):
    """a watercolour wash; k > 0 makes it stack over earlier washes of the same colour (see tone)"""
    sk.wash(np.asarray(P, float), tone(col, k), a, dur=dur, delay=delay)


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def strip(P, w):
    """a polygon of width w around the polyline P"""
    P = np.asarray(P, float)
    d = np.gradient(P, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    n /= np.maximum(1e-9, np.hypot(n[:, 0], n[:, 1]))[:, None]
    return np.vstack([P + n * w / 2, (P - n * w / 2)[::-1]])


def band_wash(sk, x0, x1, y0, y1, col, a, n=4, up=True):
    """a graded wash: strongest at y1 (up=True) or at y0, fading across the band"""
    for k in range(n):
        f = (k + 1) / n
        if up:
            wash(sk, rect(x0, y1 - (y1 - y0) * f, x1, y1), col, a / n, delay=0.1 * k, k=k + 1)
        else:
            wash(sk, rect(x0, y0, x1, y0 + (y1 - y0) * f), col, a / n, delay=0.1 * k, k=k + 1)


def hatch_lines(sk, P, ang=40, sp=10, w=1.3, a=0.5, total=0.6):
    sk.hatch(np.asarray(P, float), ang=ang, sp=sp, w=w * _WS, a=a, total=total)


def _f(x):
    return float(x)


# =================================================================== landscape pieces
def ridge(sk, pts, col=OLIVE, wa=0.35, w=4.5, base=1500, shade=0.55, occ=True, crest=0.0, a=1.0, seed=None):
    """a hill or mountain line with its wash and slope hatching on the shaded (right-facing) slopes"""
    P = smooth(*pts)
    body = np.vstack([P, [(P[-1][0], base), (P[0][0], base)]])
    if occ:
        sk.occ(body)
    pen(sk, P, w, a)
    rng = sk.rng
    if shade > 0:
        for i in range(2, len(P) - 2, 2):
            x, y = P[i]
            dx, dy = P[i + 1] - P[i - 1]
            if dx == 0:
                continue
            sl = dy / dx
            if sl > 0.1 and rng.random() < shade:
                L = rng.uniform(16, 40) * (0.6 + min(1.0, sl))
                ang = math.atan2(1.0, -0.55)
                q = np.array([(x + 3, y + 5), (x + 3 + math.cos(ang) * L, y + 5 + math.sin(ang) * L)])
                flick(sk, q, w=1.3, a=0.5 * a)
    wash(sk, body, col, wa)
    if crest > 0:
        # a second, darker wash on the shaded slopes only, its lower edge broken
        for i in range(1, len(P) - 6, 6):
            seg_ = P[i:i + 7]
            if seg_[-1][1] - seg_[0][1] > 12:
                lo = (seg_ + (rng.uniform(-10, 0), rng.uniform(40, 90)))[::-1]
                wash(sk, np.vstack([seg_, lo]), col, wa * crest, delay=0.3, k=1)
    return P


def sky(sk, x0, x1, y_top, y_hor, col=SKYW, a=0.5):
    """warm sky band, strongest just above the horizon, paper above (soft, wavy-edged layers)"""
    soft_band(sk, x0, x1, y_hor - (y_hor - y_top) * 0.42, y_hor + 4, col, a * 0.5, n=3, amp=14, seed=4, delay=0.0)


def cloud(sk, x, y, s=1.0, a=0.8, wa=0.0, flip=1, n=4, curl=True):
    """a calm cloud as on a painted pot: one scalloped upper outline on a flat base, an inner curl or two"""
    rng = sk.rng
    circ = []
    for i in range(n):
        f = (i + 0.5) / n
        r = (38 + 34 * math.sin(math.pi * f) + rng.uniform(-6, 6)) * s
        cx = x + flip * (f - 0.5) * 2 * 120 * s
        circ.append((cx, y - r * 0.45, r))
    xa = min(c[0] - c[2] for c in circ)
    xb = max(c[0] + c[2] for c in circ)
    xs = np.linspace(xa + 2, xb - 2, 90)
    top = []
    for xx in xs:
        ys = [cy - math.sqrt(max(0.0, r * r - (xx - cx) ** 2)) * 0.62 for (cx, cy, r) in circ if abs(xx - cx) < r]
        top.append((xx, min(min(ys) if ys else y, y)))
    T = np.array(top)
    T[:, 1] = np.minimum(T[:, 1], y)
    keep = T[:, 1] < y - 1
    T = T[keep] if keep.sum() > 4 else T
    base = smooth((T[0][0] - 6 * s, y), (x, y + 3 * s), (T[-1][0] + 6 * s, y))
    body = np.vstack([T, base[::-1]])
    sk.occ(body)
    ln(sk, np.vstack([[(T[0][0] - 6 * s, y)], T, [(T[-1][0] + 6 * s, y)]]), w=2.0, a=a)
    ln(sk, base, w=1.5, a=a * 0.65)
    if curl:
        for (cx, cy, r) in circ[1:-1][:2]:
            flick(sk, arc(cx - r * 0.15, cy + r * 0.22, r * 0.32, r * 0.22, 170, 420, 14), w=1.2, a=a * 0.55)
    if wa > 0:
        wash(sk, np.vstack([base, (base + (0, -22 * s))[::-1]]), UMBERW, wa)
    return body


def sea(sk, x0, x1, y_hor, y_bot, a=0.7, wa=0.32, dash=True, seed=None):
    """the sea: a horizon line, horizontal dashes spreading toward the viewer, a grey-olive wash"""
    pen(sk, seg((x0, y_hor), (x1, y_hor)), 2.6, a)
    rng = sk.rng
    if dash:
        y, k = y_hor + 9, 0
        while y < y_bot - 4:
            gap = 6 + k * 3.5
            x = x0 + rng.uniform(0, 80)
            while x < x1 - 20:
                L = rng.uniform(30, 90) * (1 + k * 0.18)
                if rng.random() < 0.62:
                    flick(sk, seg((x, y), (min(x1, x + L), y + rng.uniform(-0.8, 0.8))), w=1.1 + 0.08 * k, a=0.42 * a)
                x += L + rng.uniform(40, 140)
            y += gap
            k += 1
    wash(sk, rect(x0, y_hor, x1, y_bot), SEA, wa)
    wash(sk, rect(x0, y_hor, x1, y_hor + (y_bot - y_hor) * 0.3), SEA, wa * 0.5, delay=0.3, k=1)


def sea_ripples(x0, x1, y_hor, y_bot, u, L, a=0.4, seed=3):
    """dynamic glints sliding on the sea (cheap: a few dozen short dashes)"""
    rng = np.random.default_rng(seed)
    out = []
    n = 40
    for i in range(n):
        f = rng.uniform(0.15, 1.0) ** 1.6
        y = y_hor + 8 + f * (y_bot - y_hor - 12)
        spd = 6 + 14 * f
        x = x0 + (rng.uniform(0, 1) * (x1 - x0) + u * spd) % (x1 - x0)
        Ld = 14 + 40 * f
        ph = (u * 0.5 + rng.uniform(0, 1)) % 1.0
        al = a * math.sin(math.pi * ph)
        if al > 0.05:
            out.append(('s', seg((x, y), (x + Ld, y), 3), 1.0 + f, al, L))
    return out


def stars(sk, x0, x1, y0, y1, n=60, a=0.8, seed=5):
    """sparse ink stars: dots, a few small crosses"""
    rng = np.random.default_rng(seed)
    pts = []
    for _ in range(n):
        x, y = rng.uniform(x0, x1), y0 + (y1 - y0) * rng.uniform(0, 1) ** 1.3
        r = rng.uniform(1.6, 3.0)
        if rng.random() < 0.2:
            r2 = r * 2.4
            flick(sk, seg((x - r2, y), (x + r2, y), 3), w=1.1, a=a * 0.8)
            flick(sk, seg((x, y - r2), (x, y + r2), 3), w=1.1, a=a * 0.8)
        sk.inkfill(ellpoly(x, y, r, r, 8), a=a * rng.uniform(0.55, 1.0), dur=0.2)
        pts.append((x, y))
    return pts


def tufts(sk, x0, x1, gy, n, h=26, a=0.7, w=1.3, seed=None, yjit=0.0):
    """grass tufts along a ground line gy (number or function of x)"""
    rng = sk.rng
    for _ in range(int(n)):
        x = rng.uniform(x0, x1)
        y = (gy(x) if callable(gy) else gy) + rng.uniform(-yjit, yjit)
        hh = h * rng.uniform(0.6, 1.2)
        for k in range(rng.integers(2, 5)):
            lean = rng.uniform(-0.5, 0.5)
            flick(sk, quad((x + k * 3, y), (x + k * 3 + lean * hh * 0.3, y - hh * 0.6), (x + k * 3 + lean * hh, y - hh)),
                  w=w, a=a)


def blades(x, y, h, u, n=5, phase=0.0, amp=0.18, L=FG_LAYER, a=0.75, w=1.6):
    """dynamic swaying grass blades (foreground wind)"""
    out = []
    for k in range(n):
        sway = amp * math.sin(u * 1.4 + phase + k * 0.7) + 0.08 * math.sin(u * 3.1 + k)
        lean = (k - n / 2) * 0.12 + sway
        hh = h * (0.7 + 0.3 * math.sin(k * 2.1 + phase) ** 2)
        P = quad((x + k * 4, y), (x + k * 4 + lean * hh * 0.25, y - hh * 0.55), (x + k * 4 + lean * hh, y - hh), 10)
        out.append(('s', P, w, a, L))
    return out


def rock(sk, x, y, rx, ry, a=0.9, col=STONE, wa=0.35, cracks=2, seed=None, w=2.4):
    """a rock: a lumpy outline flat at the base, a crack or two, shade on the right"""
    rng = sk.rng
    n = 9
    pts = []
    for i in range(n + 1):
        t = math.pi * (1 - i / n)
        rr = 1 + rng.uniform(-0.12, 0.12)
        pts.append((x + math.cos(t) * rx * rr, y - math.sin(t) * ry * rr))
    P = smooth(*pts)
    body = np.vstack([P, [(x + rx, y + 2), (x - rx, y + 2)]])
    sk.occ(body)
    ln(sk, P, w=w, a=a)
    ln(sk, seg((x - rx, y), (x + rx, y)), w=w * 0.7, a=a * 0.6)
    for _ in range(cracks):
        cx = x + rng.uniform(-0.4, 0.4) * rx
        cy = y - rng.uniform(0.3, 0.8) * ry
        flick(sk, poly((cx, cy), (cx + rng.uniform(-8, 8), cy + ry * 0.25), (cx + rng.uniform(-10, 10), cy + ry * 0.45)), w=1.2, a=0.6)
    sh = np.array([p for p in P if p[0] > x + rx * 0.1])
    if len(sh) > 2:
        shp = np.vstack([sh, [(x + rx, y), (x + rx * 0.2, y)]])
        hatch_lines(sk, shp, ang=60, sp=7, w=1.1, a=0.45, total=0.15)
    wash(sk, body, col, wa)
    return body


# =================================================================== trees and plants
def olive(sk, x, y, h=420, f=1, a=1.0, wa=0.42, seed=None):
    """an olive tree: a stout, twisted, split trunk and broad rounded masses of grey-green foliage.
    (x, y) = the foot of the trunk; returns the point in its shade on the far side"""
    s = h / 420.0
    rng = sk.rng
    T1 = smooth((x - 14 * s, y), (x + f * 4 * s, y - 70 * s), (x - f * 20 * s, y - 140 * s), (x + f * 4 * s, y - 205 * s))
    T2 = smooth((x + 40 * s, y), (x + f * 26 * s + 14 * s, y - 60 * s), (x + f * 44 * s, y - 130 * s), (x + f * 34 * s, y - 200 * s))
    trunk = np.vstack([T1, T2[::-1]])
    sk.occ(trunk)
    pen(sk, T1, 3.8, a)
    pen(sk, T2, 3.6, a)
    ln(sk, smooth((x - 30 * s, y + 2), (x + 10 * s, y - 6 * s), (x + 60 * s, y + 2)), w=2.2, a=a * 0.8)
    mid = smooth((x + 12 * s, y - 20 * s), (x + 6 * s, y - 90 * s), (x + 16 * s, y - 160 * s))
    ln(sk, mid, w=1.4, a=a * 0.6)
    for k in range(4):
        yy = y - (34 + k * 40) * s
        xx = x + (10 + rng.uniform(-4, 10)) * s
        flick(sk, arc(xx, yy, 8 * s, 12 * s, 200, 380, 10), w=1.3, a=0.6)
    sh = np.vstack([T2, (T2 + (-f * 14 * s, 0))[::-1]])
    hatch_lines(sk, sh, ang=78, sp=5, w=1.1, a=0.5, total=0.2)
    for b in [((x, y - 196 * s), (x - f * 70 * s, y - 250 * s), (x - f * 140 * s, y - 262 * s)),
              ((x + 30 * s, y - 196 * s), (x + f * 90 * s, y - 246 * s), (x + f * 160 * s, y - 270 * s)),
              ((x + 10 * s, y - 200 * s), (x + 4 * s, y - 280 * s), (x - f * 20 * s, y - 330 * s))]:
        pen(sk, quad(*b), 2.6, a)
    masses = [(-150, -280, 115, 70), (-30, -350, 135, 80), (110, -300, 130, 72), (200, -245, 80, 48),
              (-215, -225, 70, 42), (40, -255, 105, 52)]
    polys = []
    for (mx, my, rx, ry) in masses:
        cx, cy = x + f * mx * s + 15 * s, y + my * s
        polys.append(_foliage(sk, cx, cy, rx * s, ry * s, s, a, leaves=int(8 + rx / 14)))
    for Q in polys:
        sk.occ(Q, t=sk.t - 0.3)
        wash(sk, Q, OLIVE, wa)
        c = Q.mean(axis=0)
        ry_ = (Q[:, 1].max() - Q[:, 1].min()) / 2
        lo = c + (Q - c) * (0.82, 0.55) + (0, ry_ * 0.4)
        wash(sk, lo, OLIVE, wa * 0.5, delay=0.4, k=1)
    wash(sk, trunk, UMBERW, 0.4)
    return (x - f * 70 * s, y)


def cypress(sk, x, y, h=300, a=1.0, wa=0.5):
    """a cypress: a tall dark flame with a lumpy edge, a little trunk at the foot"""
    s = h / 300.0
    rng = sk.rng
    m = 16
    left, right = [], []
    for i in range(m + 1):
        t = i / m
        wd = 30 * s * math.sin(math.pi * min(1.0, t * 1.15) ** 0.8) * (1 - t) ** 0.35 + 3 * s
        bump = (4 * s if i % 2 else -2 * s) * (1 - t)
        yy = y - 18 * s - t * (h - 18 * s)
        left.append((x - wd - bump + rng.uniform(-1.5, 1.5), yy))
        right.append((x + wd + bump * 0.7 + rng.uniform(-1.5, 1.5), yy))
    left[-1] = right[-1] = (x + 2 * s, y - h)
    Lp, Rp = smooth(*left), smooth(*right)
    body = np.vstack([Lp, Rp[::-1]])
    sk.occ(body)
    sk.occ(rect(x - 4 * s, y - 20 * s, x + 4 * s, y))
    ln(sk, seg((x - 3 * s, y), (x - 3 * s, y - 20 * s)), w=1.6, a=a)
    ln(sk, seg((x + 3 * s, y), (x + 3 * s, y - 20 * s)), w=1.6, a=a)
    pen(sk, Lp, 2.4, a)
    pen(sk, Rp, 2.4, a)
    for k in range(int(9 * s) + 3):
        t = rng.uniform(0.1, 0.8)
        yy = y - 18 * s - t * (h - 18 * s)
        xx = x + rng.uniform(-12, 16) * s * (1 - t)
        flick(sk, quad((xx, yy), (xx + 6 * s, yy - 6 * s), (xx + 4 * s, yy - 16 * s)), w=1.2, a=0.55)
    wash(sk, body, OLIVE, wa)
    wash(sk, np.vstack([Rp, [(x + 2, y - 18 * s)]]), OLIVE, wa * 0.6, delay=0.3, k=1)
    return body


def flower(sk, kind, x, y, s=1.0, a=0.9, stem=True, lean=0.0, wa=0.5, h=None):
    """a meadow flower (earth washes only): rose (wild rose), crocus, violet, iris, hyacinth, lily, poppy, daisy.
    (x, y) is where the stem meets the ground; returns the head point"""
    hgt = (h if h is not None else {'rose': 46, 'crocus': 26, 'violet': 18, 'iris': 54, 'hyacinth': 40, 'lily': 58,
                                    'poppy': 44, 'daisy': 30}[kind]) * s
    top = (x + lean * hgt, y - hgt)
    if stem:
        flick(sk, quad((x, y), (x + lean * hgt * 0.2, y - hgt * 0.55), top), w=1.15 * s ** 0.4, a=a * 0.75)
    tx, ty = top
    lw = 1.15 * s ** 0.45
    if kind == 'rose':
        r = 6.5 * s
        pts = []
        for i in range(5):
            t = 2 * math.pi * i / 5 - 1.2
            pts.append(arc(tx + math.cos(t) * r * 0.55, ty + math.sin(t) * r * 0.5, r * 0.55, r * 0.5, math.degrees(t) - 80, math.degrees(t) + 80, 7))
        flick(sk, np.vstack(pts), w=lw, a=a)
        sk.inkfill(ellpoly(tx, ty, 1.6 * s, 1.6 * s, 6), a=0.7, dur=0.2)
        wash(sk, ellpoly(tx, ty, r * 1.2, r * 1.1, 10), TERRA, wa)
    elif kind == 'crocus':
        r = 5.0 * s
        flick(sk, quad((tx - r * 0.2, ty + r * 0.6), (tx - r * 1.1, ty - r * 0.6), (tx - r * 0.5, ty - r * 1.7)), w=lw, a=a)
        flick(sk, quad((tx + r * 0.2, ty + r * 0.6), (tx + r * 1.1, ty - r * 0.6), (tx + r * 0.5, ty - r * 1.7)), w=lw, a=a)
        flick(sk, quad((tx - r * 0.3, ty + r * 0.3), (tx, ty - r * 2.0), (tx + r * 0.3, ty + r * 0.3)), w=lw, a=a)
        wash(sk, np.array([(tx - r, ty - r * 1.6), (tx + r, ty - r * 1.6), (tx + r * 0.4, ty + r * 0.6), (tx - r * 0.4, ty + r * 0.6)]), OCHRE, wa + 0.1)
    elif kind == 'violet':
        r = 3.6 * s
        for t in (-2.2, -0.9, 0.5, 1.6, 2.7):
            flick(sk, arc(tx + math.cos(t) * r * 0.9, ty + math.sin(t) * r * 0.8, r * 0.75, r * 0.65, 0, 330, 8), w=lw * 0.9, a=a)
        wash(sk, ellpoly(tx, ty, r * 2.1, r * 1.9, 10), WINE, wa)
    elif kind == 'iris':
        r = 8 * s
        flick(sk, bez((tx - r * 0.2, ty), (tx - r * 1.3, ty - r * 0.2), (tx - r * 1.2, ty + r * 0.7), (tx - r * 0.7, ty + r * 1.0)), w=lw, a=a)
        flick(sk, bez((tx + r * 0.2, ty), (tx + r * 1.3, ty - r * 0.2), (tx + r * 1.2, ty + r * 0.7), (tx + r * 0.7, ty + r * 1.0)), w=lw, a=a)
        flick(sk, bez((tx - r * 0.35, ty), (tx - r * 0.5, ty - r * 1.4), (tx + r * 0.5, ty - r * 1.4), (tx + r * 0.35, ty)), w=lw, a=a)
        wash(sk, ellpoly(tx, ty - r * 0.05, r * 1.25, r * 1.2, 10), WINE, wa)
    elif kind == 'hyacinth':
        for k in range(7):
            yy = ty + k * 4.0 * s
            xx = tx + (2.2 if k % 2 else -2.2) * s
            flick(sk, arc(xx, yy, 2.7 * s, 2.2 * s, 200, 520, 8), w=lw * 0.85, a=a)
        wash(sk, ellpoly(tx, ty + 12 * s, 6 * s, 16 * s, 10), WINE, wa * 0.8)
    elif kind == 'lily':
        r = 8 * s
        Lc = bez((tx - r * 0.15, ty + r * 0.6), (tx - r * 0.3, ty - r * 0.2), (tx - r * 0.9, ty - r * 0.7), (tx - r * 1.3, ty - r * 0.6))
        Rc = bez((tx + r * 0.15, ty + r * 0.6), (tx + r * 0.3, ty - r * 0.2), (tx + r * 0.9, ty - r * 0.7), (tx + r * 1.3, ty - r * 0.6))
        flick(sk, Lc, w=lw, a=a)
        flick(sk, Rc, w=lw, a=a)
        flick(sk, arc(tx, ty - r * 0.72, r * 0.95, r * 0.28, 160, 380, 12), w=lw * 0.9, a=a)
        flick(sk, seg((tx, ty - r * 0.6), (tx + r * 0.1, ty - r * 1.2), 3), w=lw * 0.8, a=a * 0.8)
        wash(sk, np.vstack([Lc, Rc[::-1]]), CREAMW, 0.75)
    elif kind == 'poppy':
        r = 7 * s
        flick(sk, arc(tx, ty, r, r * 0.8, 170, 370, 12), w=lw, a=a)
        sk.inkfill(ellpoly(tx, ty - 1, 1.8 * s, 1.8 * s, 6), a=0.8, dur=0.2)
        wash(sk, ellpoly(tx, ty, r * 1.2, r, 10), TERRA, wa * 0.8)
    else:   # daisy
        r = 5.5 * s
        for k in range(9):
            t = 2 * math.pi * k / 9
            flick(sk, seg((tx + math.cos(t) * 1.6 * s, ty + math.sin(t) * 1.3 * s), (tx + math.cos(t) * r, ty + math.sin(t) * r * 0.7), 3), w=lw * 0.85, a=a)
        wash(sk, ellpoly(tx, ty, 2.4 * s, 2.2 * s, 8), OCHRE, wa + 0.1)
    return top


def wheat_ear(sk, x, y, h=120, lean=0.1, a=0.9, w=1.3, grains=7, droop=0.0):
    """a stalk of wheat with its ear (chevron grains and a few awns). (x, y) = base of the stalk."""
    tip = (x + lean * h, y - h)
    mid = (x + lean * h * 0.35, y - h * 0.55)
    flick(sk, quad((x, y), mid, tip), w=w, a=a * 0.8)
    if h > 50:
        flick(sk, quad((x, y - h * 0.3), (x + 8, y - h * 0.38), (x + 14, y - h * 0.34)), w=w * 0.8, a=a * 0.5)
    ex, ey = tip
    el = h * 0.28
    ang = math.atan2(-1, lean + droop)
    dx, dy = math.cos(ang), math.sin(ang)
    for g in range(grains):
        f = g / max(1, grains - 1)
        px, py = ex + dx * el * f, ey + dy * el * f
        gl = max(3.0, h * 0.045 * (1 - 0.5 * f))
        for sd in (-1, 1):
            q = np.array([(px, py), (px + sd * dy * gl * 0.9 + dx * gl, py - sd * dx * gl * 0.9 + dy * gl)])
            flick(sk, q, w=w, a=a)
    if h > 60:
        top = (ex + dx * el, ey + dy * el)
        for sd in (-0.3, 0.0, 0.3):
            flick(sk, seg(top, (top[0] + dx * h * 0.14 + sd * 8, top[1] + dy * h * 0.14)), w=0.9, a=a * 0.6)
    return (ex + dx * el * 0.5, ey + dy * el * 0.5)


# =================================================================== architecture
def column(sk, x, yb, h, r=26, order='doric', a=1.0, wa=0.32, flutes=4, broken=None, shade=True, col=STONE, w=2.6):
    """a column standing on yb: shaft with a slight entasis, flutes, capital. broken=fraction of height left (ruin)"""
    top = yb - h
    hb = h if broken is None else h * broken
    ys = np.linspace(yb, yb - hb, 8)
    def rad(y):
        f = (yb - y) / h
        return r * (1.0 - 0.18 * f + 0.06 * math.sin(math.pi * f))
    Lp = np.array([(x - rad(y), y) for y in ys])
    Rp = np.array([(x + rad(y), y) for y in ys])
    shaft = np.vstack([Lp, Rp[::-1]])
    if broken is not None:
        # jagged break line
        rng = sk.rng
        yt = yb - hb
        brk = [(x - rad(yt), yt)] + [(x - rad(yt) + k * 2 * rad(yt) / 5, yt + rng.uniform(-10, 8)) for k in range(1, 5)] + [(x + rad(yt), yt)]
        shaft = np.vstack([Lp, np.array(brk[1:-1])[::-1][::-1] if False else Rp[::-1]])
        shaft = np.vstack([Lp, np.array(brk[1:-1]), Rp[::-1]])
    sk.occ(shaft)
    pen(sk, Lp, w, a)
    pen(sk, Rp, w, a)
    for k in range(1, flutes):
        fx = -1 + 2 * k / flutes
        P = np.array([(x + fx * rad(y) * 0.92, y) for y in ys])
        flick(sk, P, w=1.0, a=0.45 * a)
    if broken is not None:
        ln(sk, np.array(brk), w=w * 0.8, a=a)
        if shade:
            hatch_lines(sk, np.vstack([Rp[:, :] - (rad(yb) * 0.55, 0), Rp[::-1]]), ang=80, sp=6, w=1.0, a=0.45, total=0.12)
        wash(sk, shaft, col, wa)
        return shaft
    if order == 'doric':
        ech = np.array([(x - r * 0.86, top + 2), (x - r * 1.22, top - r * 0.38), (x + r * 1.22, top - r * 0.38), (x + r * 0.86, top + 2)])
        aba = rect(x - r * 1.32, top - r * 0.38 - r * 0.36, x + r * 1.32, top - r * 0.38)
        cap = np.vstack([ech])
        sk.occ(aba)
        sk.occ(ech)
        ln(sk, quad((x - r * 0.86, top + 2), (x - r * 1.18, top - r * 0.1), (x - r * 1.22, top - r * 0.38)), w=w * 0.8, a=a)
        ln(sk, quad((x + r * 0.86, top + 2), (x + r * 1.18, top - r * 0.1), (x + r * 1.22, top - r * 0.38)), w=w * 0.8, a=a)
        ln(sk, np.vstack([aba, aba[:1]]), w=w * 0.8, a=a)
        flick(sk, seg((x - r * 0.9, top + 6), (x + r * 0.9, top + 6)), w=1.1, a=0.6)
        captop = top - r * 0.74
    else:   # ionic: volutes
        aba = rect(x - r * 1.5, top - r * 0.5, x + r * 1.5, top - r * 0.22)
        sk.occ(aba)
        ln(sk, np.vstack([aba, aba[:1]]), w=w * 0.8, a=a)
        for sd in (-1, 1):
            vx = x + sd * r * 1.25
            flick(sk, arc(vx, top - r * 0.05, r * 0.42, r * 0.42, 0, 400, 22) if sd > 0 else arc(vx, top - r * 0.05, r * 0.42, r * 0.42, 180, -220, 22), w=1.5, a=a)
            flick(sk, arc(vx, top - r * 0.05, r * 0.16, r * 0.16, 0, 360, 10), w=1.2, a=a)
        ln(sk, seg((x - r * 1.1, top + r * 0.25), (x + r * 1.1, top + r * 0.25)), w=1.4, a=a)
        if True:
            base = rect(x - r * 1.25, yb - r * 0.35, x + r * 1.25, yb)
            sk.occ(base)
            ln(sk, np.vstack([base, base[:1]]), w=w * 0.8, a=a)
        captop = top - r * 0.5
    if shade:
        hatch_lines(sk, np.vstack([Rp - (rad(yb) * 0.5, 0), Rp[::-1]]), ang=80, sp=6, w=1.0, a=0.42, total=0.12)
    wash(sk, shaft, col, wa)
    wash(sk, np.vstack([Rp - (rad(yb) * 0.6, 0), Rp[::-1]]), UMBERW, wa * 0.55, delay=0.3, k=1)
    return captop


def steps(sk, x0, x1, y, n=3, rise=16, inset=14, a=1.0, wa=0.3, col=STONE, w=2.4):
    """stylobate steps from y (top) downward: returns the bottom y"""
    for k in range(n):
        yy = y + k * rise
        xa, xb = x0 - k * inset, x1 + k * inset
        sk.occ(rect(xa, yy, xb, yy + rise))
        pen(sk, seg((xa, yy), (xb, yy)), w, a)
        ln(sk, seg((xa, yy), (xa, yy + rise)), w=1.4, a=a * 0.8)
        ln(sk, seg((xb, yy), (xb, yy + rise)), w=1.4, a=a * 0.8)
        wash(sk, rect(xa, yy, xb, yy + rise), col, wa * (0.7 + 0.2 * k))
        wash(sk, rect(xa, yy + rise * 0.55, xb, yy + rise), UMBERW, wa * 0.4, delay=0.3, k=1)
    yb = y + n * rise
    pen(sk, seg((x0 - n * inset, yb), (x1 + n * inset, yb)), w, a)
    return yb


def entablature(sk, x0, x1, y, h=70, triglyphs=True, a=1.0, wa=0.3, pediment=0.0, w=2.6):
    """architrave, frieze (with triglyphs), cornice from y (bottom of architrave) upward; pediment = its height"""
    ya, yf, yc = y - h * 0.38, y - h * 0.78, y - h
    body = rect(x0, yc, x1, y)
    sk.occ(body)
    pen(sk, seg((x0, y), (x1, y)), w, a)
    ln(sk, seg((x0, ya), (x1, ya)), w=1.8, a=a)
    ln(sk, seg((x0 - 8, yf), (x1 + 8, yf)), w=1.8, a=a)
    pen(sk, seg((x0 - 14, yc), (x1 + 14, yc)), w, a)
    ln(sk, seg((x0, y), (x0, yc)), w=1.6, a=a)
    ln(sk, seg((x1, y), (x1, yc)), w=1.6, a=a)
    if triglyphs:
        n = max(3, int((x1 - x0) / (h * 0.75)))
        for k in range(n + 1):
            tx = x0 + (x1 - x0) * k / n
            tw = h * 0.16
            tx = min(max(tx, x0 + tw), x1 - tw)
            for d in (-1, 0, 1):
                flick(sk, seg((tx + d * tw * 0.5, ya - 2), (tx + d * tw * 0.5, yf + 2)), w=1.2, a=0.75)
    wash(sk, body, STONE, wa)
    wash(sk, rect(x0, yf, x1, yc), UMBERW, wa * 0.4, delay=0.2, k=1)
    if pediment > 0:
        cx = (x0 + x1) / 2
        tri = np.array([(x0 - 14, yc), (cx, yc - pediment), (x1 + 14, yc)])
        sk.occ(tri)
        pen(sk, poly(tri[0], tri[1], tri[2]), w, a)
        ln(sk, poly((x0 + 20, yc - 4), (cx, yc - pediment + 16), (x1 - 20, yc - 4)), w=1.4, a=a * 0.8)
        wash(sk, tri, STONE, wa)
        return yc - pediment
    return yc


def meander(sk, x0, x1, y, h=24, w=2.0, a=1.0, step=None):
    """a running Greek key (meander) band between y and y+h, drawn as one continuous line"""
    u = h / 4.0
    step = step or 4 * u
    pts = []
    x = x0
    while x + step <= x1 + 1e-6:
        # one unit of key: up, right, down, left, down, right ...
        pts += [(x, y + h), (x, y), (x + 3 * u, y), (x + 3 * u, y + 2 * u), (x + u, y + 2 * u), (x + u, y + u),
                (x + 2 * u, y + u), (x + 2 * u, y + 3 * u) if False else (x + 2 * u, y + u)]
        pts += [(x + 2 * u, y + h), (x + 4 * u, y + h)]
        x += step
    P = np.array(pts, float)
    # drop consecutive duplicates
    keep = np.r_[True, np.any(np.abs(np.diff(P, axis=0)) > 1e-6, axis=1)]
    P = P[keep]
    D = np.vstack([seg(P[i], P[i + 1], 3) for i in range(len(P) - 1)])
    ln(sk, D, w=w, a=a, wob=0.15)
    ln(sk, seg((x0, y - u * 0.8), (x, y - u * 0.8)), w=w * 0.8, a=a, wob=0.2)
    ln(sk, seg((x0, y + h + u * 0.8), (x, y + h + u * 0.8)), w=w * 0.8, a=a, wob=0.2)
    return x


# =================================================================== light, fire, smoke (dynamic)
def flame_poly(x, y, s=1.0, u=0.0, ph=0.0, lean=0.0):
    """one flame tongue standing on (x, y)"""
    fl = 0.12 * math.sin(u * 9 + ph) + 0.08 * math.sin(u * 13.7 + ph * 2)
    h = 40 * s * (1 + 0.15 * math.sin(u * 7.3 + ph))
    tip = (x + (lean + fl) * h, y - h)
    Lf = bez((x - 11 * s, y), (x - 13 * s, y - h * 0.4), (tip[0] - 6 * s, tip[1] + h * 0.35), tip, 10)
    Rf = bez(tip, (tip[0] + 3 * s, tip[1] + h * 0.45), (x + 13 * s, y - h * 0.35), (x + 11 * s, y), 10)
    return np.vstack([Lf, Rf, arc(x, y, 11 * s, 5 * s, 0, 180, 8)])


def fire_items(x, y, u, s=1.0, k=1.0, L=FG_LAYER, tongues=3, glow=True, seed=0, ink=True):
    """flames (the accent red) with a fire wash and a glow that lifts the night. k = 0..1 strength (0.15: embers)"""
    out = []
    if k <= 0.01:
        return out
    rng = np.random.default_rng(seed)
    if glow:
        out.append(('w', ellpoly(x, y - 30 * s, 180 * s * (0.5 + 0.5 * k), 150 * s * (0.5 + 0.5 * k), 24), GLOW,
                    0.85 * min(1, k * 1.3) * (0.92 + 0.08 * math.sin(u * 11)), L))
        out.append(('w', ellpoly(x, y - 14 * s, 34 * s, 26 * s, 16), FIRE, 0.3 * k, L))
    hs = [1.0, 0.72, 0.86, 0.58, 0.66]
    for i in range(tongues):
        off = (i - (tongues - 1) / 2) * 11 * s
        ss_ = s * (0.55 + 0.45 * k) * hs[(i + seed) % len(hs)] * rng.uniform(0.85, 1.05)
        P = flame_poly(x + off, y, ss_, u, ph=i * 1.9 + seed, lean=off / (45 * s) + 0.05 * math.sin(u * 2 + i))
        out.append(('q', P, 0.92, L))
        if ink:
            out.append(('s', np.vstack([P[:20]]), 1.3 * s ** 0.5, 0.8, L))
    return out


def smoke_items(x, y, u, h=320, k=1.0, L=FG_LAYER, n=2, a=0.45, w=1.4, drift=0.25, seed=0):
    """offering smoke: slow wavy ink threads rising from (x, y); k = 0..1 how much smoke (0 = none)"""
    out = []
    if k <= 0.02:
        return out
    for i in range(n):
        ph = i * 2.2 + seed
        hh = h * (0.55 + 0.45 * k) * (1 - 0.15 * i)
        ys = np.linspace(0, 1, 26)
        xs = x + i * 6 + np.sin(ys * 6.5 - u * 1.3 + ph) * (6 + 22 * ys) + ys * drift * hh
        P = np.stack([xs, y - ys * hh], 1)
        # the thread breaks into a few pieces higher up
        cut1 = int(len(P) * (0.62 + 0.1 * math.sin(u * 0.7 + ph)))
        out.append(('s', P[:cut1], w, a * k, L))
        if cut1 + 4 < len(P):
            out.append(('s', P[cut1 + 3:], w * 0.8, a * k * 0.6, L))
    return out


def rays_items(cx, cy, r0, r1, u, n=24, k=1.0, L=FG_LAYER, a=0.5, w=1.2, ang0=0.0, ang1=360.0, glow=False):
    """radiating light lines (a slow shimmer); glow=True also lifts the night"""
    out = []
    for i in range(n):
        t = math.radians(ang0 + (ang1 - ang0) * (i + 0.5) / n)
        sh = 0.5 + 0.5 * math.sin(u * 1.1 + i * 2.3)
        rr0 = r0 * (1 + 0.04 * sh)
        rr1 = r0 + (r1 - r0) * (0.75 + 0.25 * sh)
        P = np.array([(cx + math.cos(t) * rr0, cy + math.sin(t) * rr0), (cx + math.cos(t) * rr1, cy + math.sin(t) * rr1)])
        out.append(('s', P, w, a * k * (0.6 + 0.4 * sh), L))
    if glow and k > 0:
        out.append(('w', ellpoly(cx, cy, r1 * 0.9, r1 * 0.9, 30), GLOW, 0.8 * k, L))
    return out


def parallax_items(items, shifts):
    """shift visible dynamic items by layer: shifts = {layer: dx} (or {layer: (dx, dy)})"""
    out = []
    for it in items:
        L = it[-1]
        if L in shifts and it[0] != 't':
            d = shifts[L]
            d = (d, 0.0) if not isinstance(d, tuple) else d
            out.append((it[0], np.asarray(it[1]) + d) + tuple(it[2:]))
        else:
            out.append(it)
    return out


def _light_shape(shape, x, y, rx, ry):
    if shape == 'oval':
        return ellpoly(x, y, rx, ry, 30)
    if shape == 'room':
        # the light of a hearth or an opening filling a room: a wide, soft-cornered field, not a spotlight
        w, h = rx * 1.45, ry * 0.95
        rr = min(w, h) * 0.55
        return np.vstack([arc(x + w - rr, y - h + rr, rr, rr, 270, 360, 8), arc(x + w - rr, y + h - rr, rr, rr, 0, 90, 8),
                          arc(x - w + rr, y + h - rr, rr, rr, 90, 180, 8), arc(x - w + rr, y - h + rr, rr, rr, 180, 270, 8)])
    if shape == 'band':
        return np.array([(x - rx * 3, y - ry * 0.6), (x + rx * 3, y - ry * 0.6), (x + rx * 3, y + ry * 0.6),
                         (x - rx * 3, y + ry * 0.6)], float)
    raise ValueError('light shape: ' + shape)


def _glow(sk, x, y, r, a=0.8, shape=None):
    """a pool of light with a gentle falloff: three stacked glows (on this layer and the next two; light ignores layers).
    shape: 'oval' (a lamp's small pool) | 'room' (a wide soft field: a hearth or an opening lighting the room) | 'band'.
    Default (fix round 2, no spotlight ovals): 'room' for big lights (r >= 380), 'oval' for small ones."""
    shape = shape or ('room' if r >= 380 else 'oval')
    L = sk.layer
    for k, (f, fa) in enumerate([(1.35, 0.35), (1.0, 0.45), (0.6, 0.55)]):
        sk.on(L + k)
        sk.glow(_light_shape(shape, x, y, r * f, r * f * 0.85), a=1 - (1 - a) ** fa if a < 1 else a * fa, dur=0.8)
    sk.on(L)


def _transform(sk, i0, fn):
    """apply fn(P) -> P to the geometry of items i0.. (to rotate or move a drawn piece)"""
    for i in range(i0, len(sk.items)):
        it = sk.items[i]
        if it[0] == 't':
            continue
        sk.items[i] = (it[0], fn(np.asarray(it[1], float))) + tuple(it[2:])


def _rotated(sk, center, ang, draw):
    i0 = len(sk.items)
    draw()
    _transform(sk, i0, lambda P: rot(P, center, ang))


# =================================================================== small props
def basket(sk, x, y, s=1.0, tipped=False, a=1.0):
    """a wicker flower basket; tipped=True lies on its side, mouth to the right"""
    def draw():
        r = 34 * s
        body = np.vstack([arc(x, y - r * 1.1, r, r * 0.3, 180, 0, 14)[::-1][::-1], [(x + r * 0.8, y), (x - r * 0.8, y)]])
        rim = ellpoly(x, y - r * 1.1, r, r * 0.3, 20)
        sk.occ(np.vstack([[(x - r, y - r * 1.1)], [(x - r * 0.8, y)], [(x + r * 0.8, y)], [(x + r, y - r * 1.1)]]))
        sk.occ(rim)
        ln(sk, ell(x, y - r * 1.1, r, r * 0.3), w=1.9, a=a)
        ln(sk, poly((x - r, y - r * 1.1), (x - r * 0.8, y), (x + r * 0.8, y), (x + r, y - r * 1.1)), w=1.9, a=a)
        for k in range(1, 5):
            yy = y - r * 1.1 + k * r * 0.22
            hw = r - (r * 0.2) * k / 5
            flick(sk, quad((x - hw, yy), (x, yy + 5 * s), (x + hw, yy)), w=1.1, a=0.6)
        for k in range(-3, 4):
            flick(sk, seg((x + k * r * 0.25, y - r * 0.95), (x + k * r * 0.2, y - 2)), w=1.0, a=0.45)
        ln(sk, arc(x, y - r * 1.1, r * 0.95, r * 1.0, 180, 360, 18), w=1.7, a=a)
        wash(sk, np.vstack([[(x - r, y - r * 1.1)], [(x - r * 0.8, y)], [(x + r * 0.8, y)], [(x + r, y - r * 1.1)]]), OCHRE, 0.45)
    if tipped:
        _rotated(sk, (x, y), -1.35, draw)
    else:
        draw()


def kykeon_bowl(sk, x, y, s=1.0, view='side', a=1.0):
    """the plain clay bowl of the house of Celeus. view='side' (y = foot) or 'top' (centre)"""
    r = 70 * s
    if view == 'top':
        sk.occ(ellpoly(x, y, r, r, 36))
        pen(sk, ell(x, y, r, r), 2.8, a)
        ln(sk, ell(x, y, r * 0.82, r * 0.82), w=1.6, a=a * 0.8)
        wash(sk, ellpoly(x, y, r, r, 36), TERRA, 0.4)
        wash(sk, ellpoly(x + r * 0.15, y + r * 0.1, r * 0.8, r * 0.8, 30), UMBERW, 0.25, delay=0.3)
        return (x, y)
    body = np.vstack([arc(x, y - r * 0.62, r, r * 0.62, 180, 0, 20)[::-1][::-1]])
    bowl = np.vstack([[(x - r, y - r * 0.62)], arc(x, y - r * 0.62, r, r * 0.6, 180, 0, 24)[::-1] if False else arc(x, y - r * 0.62, r, r * 0.58, 180, 360, 24)[::-1]])
    outline = np.vstack([arc(x, y - r * 0.62, r, r * 0.55, 180, 0, 24)])
    shape = np.vstack([seg((x - r, y - r * 0.62), (x + r, y - r * 0.62)), arc(x, y - r * 0.62, r, r * 0.55, 0, 180, 24)])
    sk.occ(shape)
    pen(sk, arc(x, y - r * 0.62, r, r * 0.55, 180, 0, 24)[::-1], 2.6, a)
    ln(sk, ell(x, y - r * 0.62, r, r * 0.16), w=2.0, a=a)
    ln(sk, poly((x - r * 0.3, y - r * 0.1), (x - r * 0.34, y), (x + r * 0.34, y), (x + r * 0.3, y - r * 0.1)), w=1.8, a=a)
    flick(sk, arc(x, y - r * 0.5, r * 0.9, r * 0.3, 20, 160, 16), w=1.1, a=0.5)
    wash(sk, shape, TERRA, 0.45)
    return (x, y - r * 0.62)


def cradle(sk, x, y, s=1.0, a=1.0):
    """a wicker winnowing-basket cradle (liknon) on the floor; returns the bed point"""
    r = 90 * s
    body = np.vstack([quad((x - r, y - r * 0.55), (x - r * 0.9, y), (x, y)), quad((x, y), (x + r * 0.95, y), (x + r * 1.05, y - r * 0.2))])
    rim = quad((x - r, y - r * 0.55), (x, y - r * 0.32), (x + r * 1.05, y - r * 0.2))
    shape = np.vstack([body, rim[::-1]])
    sk.occ(shape)
    pen(sk, body, 2.6, a)
    pen(sk, rim, 2.2, a)
    for k in range(1, 6):
        f = k / 6
        flick(sk, quad((x - r + 2 * r * f * 1.0, y - r * (0.5 - 0.3 * f)), (x - r * 0.9 + 1.9 * r * f, y - r * 0.1), (x - r * 0.8 + 1.8 * r * f, y - 2)), w=1.0, a=0.5)
    wash(sk, shape, OCHRE, 0.42)
    return (x + r * 0.05, y - r * 0.34)


# =================================================================== S1 meadow of Nysa
def _meadow(sk, R, x0, W, horizon=430, edge=600, dens=1.0, clear=(), far=True, seaside=True, trees=True,
            kinds=None, seed=11):
    """the meadow body shared by S1 and S2.
    Layers: +0 sky and sea, +1 hills, +2 meadow ground, +3 trees on the far edge, +4 flowers; returns fedge(x)"""
    rng = np.random.default_rng(seed)
    sk.rng = rng
    x1 = x0 + W
    gap0, gap1 = x0 + W * 0.40, x0 + W * 0.76
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, -400, horizon + 20, SKYW, 0.42)
    for (fx, fy, s) in [(0.14, 170, 1.0), (0.5, 110, 0.75), (0.86, 200, 1.1), (1.2, 140, 0.9), (1.5, 190, 0.8)]:
        if fx * 1920 < W + 300:
            cloud(sk, x0 + fx * 1920 * (W / 1920.0) ** 0.5, fy, s, a=0.55, n=4 + int(s > 0.95))
    if far and seaside:
        sea(sk, gap0 - 60, gap1 + 60, horizon, edge + 40, a=0.6, wa=0.26)
    if far:
        ridge(sk, [(x0 - 200, 410), (x0 + W * 0.15, 372), (x0 + W * 0.3, 330), (x0 + W * 0.45, 368), (x0 + W * 0.62, 318),
                   (x0 + W * 0.8, 352), (x1 + 200, 330)], STONE, 0.2, w=2.2, base=horizon, shade=0.15, a=0.7)
    R.L(1)
    if far:
        L1 = [(x0 - 200, 470), (x0 + W * 0.08, 400), (x0 + W * 0.2, 352), (x0 + W * 0.31, 392), (gap0, horizon + 26), (gap0 + 80, horizon + 62)]
        ridge(sk, L1, OLIVE, 0.28, w=3.6, base=edge + 80, shade=0.35)
        L2 = [(gap1 - 60, horizon + 62), (gap1, horizon + 20), (x0 + W * 0.85, 372), (x0 + W * 0.95, 340), (x1 + 200, 420)]
        ridge(sk, L2, OLIVE, 0.28, w=3.6, base=edge + 80, shade=0.35)
        if seaside:
            ridge(sk, [(gap0 - 60, horizon + 74), (gap0 + 140, horizon + 48), (gap0 + (gap1 - gap0) * 0.45, horizon + 64),
                       (gap1 - 120, horizon + 86), (gap1 + 80, horizon + 70)], OLIVE, 0.32, w=3.0, base=edge + 80, shade=0.2)
    R.L(2)
    def fedge(x):
        return edge + 14 * math.sin((x - x0) / 290.0) + 8 * math.sin((x - x0) / 97.0 + 1.3)
    xs = np.linspace(x0 - 200, x1 + 200, 70)
    E = np.array([(x, fedge(x)) for x in xs])
    meadow = np.vstack([E, [(x1 + 200, 1500), (x0 - 200, 1500)]])
    sk.occ(meadow)
    pen(sk, E, 3.8)
    wash(sk, meadow, SAGE, 0.24)
    soft_band(sk, x0 - 200, x1 + 200, edge + 110, 1300, SAGE, 0.22, n=4, amp=22, seed=seed)
    soft_band(sk, x0 - 200, x1 + 200, edge + 5, edge + 60, OLIVE, 0.12, n=1, amp=8, seed=seed + 1)
    if trees:
        R.L(3)
        k = 0
        for tx in np.arange(x0 + 140, x1 - 60, 330):
            tx = tx + rng.uniform(-70, 70)
            if any(abs(tx - c[0]) < 140 + c[2] * 0.5 and c[1] < 900 for c in clear):
                continue
            if k % 3 == 1:
                olive(sk, tx, fedge(tx) + 8, h=150 + rng.uniform(-20, 30), f=1 if rng.random() < 0.5 else -1, wa=0.36)
            else:
                cypress(sk, tx, fedge(tx) + 8, h=180 + rng.uniform(-30, 60), wa=0.48)
                if rng.random() < 0.5:
                    cypress(sk, tx + 34, fedge(tx + 34) + 10, h=120 + rng.uniform(-20, 30), wa=0.48)
            k += 1
    # flowers in clumps by depth rows, bigger toward us
    R.L(4)
    kinds = kinds or ['rose', 'crocus', 'violet', 'iris', 'hyacinth', 'lily', 'daisy', 'crocus', 'violet', 'daisy', 'rose']
    def mask(x, yy):
        return math.sin(x / 230.0 + 0.7) + math.sin(x / 131.0 + yy / 90.0) + 0.6 * math.sin(yy / 50.0 - x / 400.0)
    y = edge + 16
    while y < 1110:
        f = (y - edge) / (1080 - edge)
        s = 0.5 + 1.9 * f ** 1.3
        x = x0 - 60 + rng.uniform(0, 90 * s)
        while x < x1 + 60:
            gy = max(fedge(x) + 10, y + rng.uniform(-8, 8))
            m = mask(x, y)
            ok = m > (0.4 - dens * 1.2)
            for (cx, cy, cr) in clear:
                if (x - cx) ** 2 + ((gy - cy) * 1.7) ** 2 < cr * cr:
                    ok = False
            if ok and rng.random() < 0.75 * min(1.0, dens):
                kd = kinds[int(rng.integers(0, len(kinds)))]
                if rng.random() < 0.45:
                    flower_clump(sk, kd, x, gy, s=s * rng.uniform(0.85, 1.15), n=int(rng.integers(2, 4)))
                else:
                    flower(sk, kd, x, gy, s=s * rng.uniform(0.85, 1.15), lean=rng.uniform(-0.15, 0.15), a=0.85)
            elif rng.random() < 0.55:
                grass(sk, x, gy, h=20 * s, a=0.55, w=1.0 + 0.2 * s)
            x += rng.uniform(75, 150) * s / max(0.45, dens ** 0.5)
        y += 20 * s + 6
    # the near grass, heavier
    for _ in range(int(W / 55)):
        x = rng.uniform(x0 - 40, x1 + 40)
        y = rng.uniform(930, 1090)
        if any((x - cx) ** 2 + ((y - cy) * 1.7) ** 2 < cr * cr for (cx, cy, cr) in clear):
            continue
        grass(sk, x, y, h=rng.uniform(30, 52), a=0.65, w=1.4)
    return fedge


def _ground_fn(stand, x0, amp=14):
    return lambda x: stand + amp * math.sin((x - x0) / 420.0)


def set_meadow(sk, variant='spring', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
               seed=11):
    """S1 the meadow of Nysa. World: x0..x0+width, y -400..1080 (sky to the near grass).
    variants: 'spring' (rich flowers; the narcissus spot left clear for the cast), 'empty' (after the abduction: a dropped
    basket, scattered flowers), 'split' (the ground torn open at the narcissus spot: S2's chasm), 'cutaway' (the surface
    as a strip high in the frame and the earth below it down to y=2100, darkening: tilt down along the root).
    anchors: narcissus (ground point where the flower stands), basket, horizon, sea (x, y), hills (x, y), chasm, chasm_left,
    chasm_right (split), root_top, root_bottom, night_at (cutaway: function of camera y -> night), dyn: wind(u),
    ripples(u, k) (the wonder ripple through sky, hills and sea), sea(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    W = width
    nx = x0 + W * 0.62
    an = {'horizon': 430}
    if variant == 'cutaway':
        return _meadow_cutaway(sk, R, x0, W, nx, an)
    ny = 870
    clear = [(nx, ny, 90)]
    if variant == 'split':
        clear = [(nx, ny - 20, 330)]
    if variant == 'empty':
        clear = [(nx, ny, 60)]
    fedge = _meadow(sk, R, x0, W, clear=clear, dens=1.0 if variant != 'empty' else 0.75, seed=seed)
    an.update(narcissus=(nx, ny), sea=(x0 + W * 0.58, 440), hills=(x0 + W * 0.2, 350))
    if variant == 'empty':
        R.L(5)
        bx, by = nx - 150, ny + 40
        basket(sk, bx, by, 1.1, tipped=True)
        rng = sk.rng
        for k in range(9):
            fx = bx + 60 + k * 32 + rng.uniform(-14, 14)
            fy = by + rng.uniform(-30, 26)
            kd = ['rose', 'crocus', 'iris', 'violet', 'lily', 'hyacinth'][k % 6]
            _rotated(sk, (fx, fy), rng.uniform(-1.75, -1.3) if k % 2 else rng.uniform(1.3, 1.7),
                     lambda kd=kd, fx=fx, fy=fy: flower(sk, kd, fx, fy, s=1.15, a=0.85))
        an['basket'] = (bx, by)
    if variant == 'split':
        ch = _chasm(sk, R, nx, ny - 20, 320, 105, seed=seed + 3)
        an.update(chasm=ch['chasm'], chasm_left=ch['left'], chasm_right=ch['right'], mouth=ch['mouth'])
    ground = _ground_fn(890, x0)
    an['ground'] = ground
    an['bounds'] = (x0, x0 + W, -400, 1080)
    an['dyn'] = {'wind': _wind_fn(x0, W, ground, layer),
                 'ripples': _ripple_fn(nx, ny - 40, layer),
                 'sea': lambda u, L=layer: sea_ripples(x0 + W * 0.40, x0 + W * 0.76, 430, 500, u, L, a=0.35)}
    return R.finish(an)


def _wind_fn(x0, W, ground, layer, n=None, h=46, ys=(1030, 1078)):
    """foreground wind: tufts swaying along the bottom edge (ys: the y range of their roots)"""
    rng = np.random.default_rng(7)
    n = n or int(W / 150)
    spots = [(x0 + rng.uniform(0, W), rng.uniform(*ys), rng.uniform(0, 6), rng.uniform(0.7, 1.3)) for _ in range(n)]
    def wind(u, L=layer + FG_LAYER, strength=1.0):
        out = []
        for (x, y, ph, s) in spots:
            out += blades(x, y, h * s, u, n=4, phase=ph + x / 300.0, amp=0.16 * strength, L=L, a=0.7)
        return out
    return wind


def _ripple_fn(cx, cy, layer):
    """the wonder of the narcissus: thin concentric ripple lines spreading through sky, hills and sea"""
    def ripples(u, k=1.0, L=layer + 5):
        out = []
        for i in range(4):
            r = ((u * 140 + i * 260) % 1040)
            al = 0.45 * k * (1 - r / 1040.0)
            if al > 0.03 and r > 30:
                P = arc(cx, cy, r * 1.6, r * 0.55, 180, 360, 60)
                out.append(('s', P, 1.3, al, L))
        return out
    return ripples


def _meadow_cutaway(sk, R, x0, W, nx, an):
    """surface at y=520 (sky and hills above), earth below darkening to umber at y 2100"""
    rng = sk.rng
    x1 = x0 + W
    gy = 520
    R.L(0)
    sky(sk, x0 - 100, x1 + 100, -200, 360, SKYW, 0.4)
    cloud(sk, x0 + W * 0.25, 120, 0.9, a=0.5)
    cloud(sk, x0 + W * 0.78, 90, 0.7, a=0.5)
    ridge(sk, [(x0 - 100, 380), (x0 + W * 0.25, 300), (x0 + W * 0.5, 350), (x0 + W * 0.75, 290), (x1 + 100, 360)], OLIVE, 0.24, w=3.2, base=gy + 10, shade=0.3)
    R.L(1)
    S = smooth(*[(x, gy + 6 * math.sin((x - x0) / 160.0)) for x in np.linspace(x0 - 100, x1 + 100, 14)])
    earth = np.vstack([S, [(x1 + 100, 2200), (x0 - 100, 2200)]])
    sk.occ(earth)
    pen(sk, S, 4.2)
    wash(sk, earth, UMBERW, 0.36)
    soft_band(sk, x0 - 100, x1 + 100, gy + 260, 2200, UMBERW, 0.3, n=4, amp=26, seed=5)
    soft_band(sk, x0 - 100, x1 + 100, gy + 700, 2200, DARK, 0.6, n=5, amp=30, seed=6)
    # strata: broken wavy lines, pebbles, roots
    for k, yy in enumerate([gy + 110, gy + 260, gy + 450, gy + 680, gy + 940, gy + 1220]):
        P = smooth(*[(x, yy + rng.uniform(-18, 18)) for x in np.linspace(x0 - 100, x1 + 100, 11)])
        for Q in _clip_out(P, lambda x, y: abs(x - nx) < 30 or rng.random() < 0.0):
            ln(sk, Q, w=1.6 + 0.2 * k, a=0.55)
    for _ in range(int(W / 18)):
        sx, sy = rng.uniform(x0, x1), gy + 30 + rng.uniform(0, 1) ** 0.9 * 1550
        if abs(sx - nx) < 50:
            continue
        r = rng.uniform(5, 24)
        P = ellpoly(sx, sy, r, r * rng.uniform(0.5, 0.8), 12)
        P = rot(P, (sx, sy), rng.uniform(-0.6, 0.6))
        sk.occ(P)
        ln(sk, np.vstack([P, P[:1]]), w=1.4, a=0.7)
        wash(sk, P, STONE, 0.35)
    for _ in range(int(W / 30)):
        rx = rng.uniform(x0, x1)
        if abs(rx - nx) < 40:
            continue
        L = rng.uniform(30, 120)
        P = smooth((rx, gy + 4), (rx + rng.uniform(-10, 10), gy + L * 0.4), (rx + rng.uniform(-20, 20), gy + L * 0.75), (rx + rng.uniform(-30, 30), gy + L))
        flick(sk, P, w=1.1, a=0.6)
        if L > 70:
            flick(sk, quad(P[len(P) // 2], P[len(P) // 2] + (rng.uniform(-20, 20), 16), P[len(P) // 2] + (rng.uniform(-30, 30), 34)), w=1.0, a=0.5)
    R.L(2)
    tufts(sk, x0 - 50, x1 + 50, gy + 2, n=W / 30, h=26, a=0.7)
    for x in np.arange(x0 + 40, x1, 100):
        x += rng.uniform(-40, 40)
        if abs(x - nx) < 70:
            continue
        flower(sk, ['crocus', 'violet', 'rose', 'daisy', 'iris', 'hyacinth'][int(rng.integers(0, 6))], x, gy + 2, s=1.3)
    an.update(root_top=(nx, gy), root_bottom=(nx, gy + 1250), narcissus=(nx, gy), ground=lambda x: gy,
              bounds=(x0, x1, -200, 2100), night=0.0,
              night_at=lambda cy: float(min(0.78, max(0.0, (cy - 700) / 900.0 * 0.78))))
    an['dyn'] = {'wind': _wind_fn(x0, W, lambda x: gy, R.L0, h=30, ys=(gy - 2, gy + 2))}
    return R.finish(an)


# =================================================================== S2 the chasm
def _jag(rng, xs, ys, amp):
    return np.array([(x, y + (rng.uniform(-amp, amp) if 0 < i < len(xs) - 1 else 0)) for i, (x, y) in enumerate(zip(xs, ys))])


def _chasm(sk, R, cx, cy, rx, ry, seed=5, roots=True):
    """a torn rift in the turf seen from a little above: cracks run out, the far lip and the rock face under it,
    the umber dark below, the near lip with heaved turf. Layers +5 (+6 near lip)."""
    rng = np.random.default_rng(seed)
    sk.rng = rng
    n = 17
    t = np.linspace(0, 1, n)
    xs = cx - rx + 2 * rx * t + np.r_[0, rng.uniform(-rx * 0.03, rx * 0.03, n - 2), 0]
    s = np.sin(np.pi * t) ** 0.8
    asym = 1 + 0.25 * np.sin(np.pi * t * 2 + 0.6)
    far = _jag(rng, xs, cy - ry * 0.62 * s * asym, ry * 0.07)
    for i in range(2, n - 2, 3):          # rock teeth on the far lip
        far[i][1] += ry * 0.08 * s[i]
    near = _jag(rng, xs, cy + ry * 0.55 * s, ry * 0.07)
    F, N = smooth(*far, n=12), smooth(*near, n=12)
    sF = np.interp(np.linspace(0, 1, len(F)), t, s)
    Dp = F + np.stack([np.zeros(len(F)), ry * 0.5 * sF], 1)          # where the face falls into the dark
    Dp[:, 1] = np.minimum(Dp[:, 1], N[:, 1] - ry * 0.12 * sF)
    R.L(5)
    # 1 cracks run out from both ends and from the lips
    for end, d in ((far[0], -1), (far[-1], 1)):
        P = [tuple(end)]
        for k in range(5):
            P.append((P[-1][0] + d * rng.uniform(35, 75) * (1 - k * 0.12), P[-1][1] + rng.uniform(-12, 12)))
        pen(sk, np.array(P), 3.2)
        for j in (1, 3):
            flick(sk, poly(P[j], (P[j][0] + d * 26, P[j][1] + rng.choice([-1, 1]) * 22), (P[j][0] + d * 40, P[j][1] + rng.choice([-1, 1]) * 30)), w=1.4, a=0.7)
    for k in range(9):
        i = int(rng.integers(2, n - 2))
        src = far[i] if k % 2 else near[i]
        dd = -1 if k % 2 else 1
        P = [tuple(src)]
        for j in range(3):
            P.append((P[-1][0] + rng.uniform(-26, 26), P[-1][1] + dd * rng.uniform(14, 30) * (1.0 if dd > 0 else 0.6)))
        flick(sk, np.array(P), w=1.5, a=0.75)
    # 2 the opening
    hole = np.vstack([F, N[::-1]])
    sk.occ(hole)
    pen(sk, F, 4.8)
    # the far face: strata following the lip, roots, hatching
    face = np.vstack([F, Dp[::-1]])
    for k in (0.22, 0.45, 0.7):
        P = F + (Dp - F) * k
        P = P + np.stack([np.zeros(len(P)), rng.uniform(-2, 2, len(P))], 1)
        lo, hi = int(len(P) * rng.uniform(0.05, 0.2)), int(len(P) * rng.uniform(0.8, 0.95))
        ln(sk, P[lo:hi], w=1.3, a=0.55)
    for i in range(3, len(F) - 3, 5):     # vertical fissures in the face
        x, y = F[i]
        yb = Dp[i][1]
        if yb - y > 20:
            flick(sk, poly((x, y + 4), (x + rng.uniform(-6, 6), (y + yb) / 2), (x + rng.uniform(-8, 8), yb)), w=1.3, a=0.6)
    if roots:
        for i in range(2, len(F) - 2, 3):
            x, y = F[i]
            L = rng.uniform(18, 50) * (0.4 + sF[i])
            flick(sk, quad((x, y + 2), (x + rng.uniform(-8, 8), y + L * 0.6), (x + rng.uniform(-14, 14), y + L)), w=1.1, a=0.75)
    hatch_lines(sk, np.vstack([(F + Dp) / 2, Dp[::-1]]), ang=80, sp=7, w=1.1, a=0.5, total=0.4)
    abyss = np.vstack([Dp, N[::-1]])
    hatch_lines(sk, abyss, ang=15, sp=6, w=1.4, a=0.65, total=0.5)
    R.L(6)
    pen(sk, N, 5.4)
    # grass hanging over the near lip, clods broken off
    for i in range(1, len(N) - 1, 4):
        x, y = N[i]
        for j in range(int(rng.integers(2, 5))):
            lean = rng.uniform(-0.5, 0.5)
            hh = rng.uniform(10, 22)
            flick(sk, quad((x + j * 3, y + 2), (x + j * 3 + lean * 6, y - hh * 0.5), (x + j * 3 + lean * hh * 0.8, y - hh)), w=1.2, a=0.75)
    # turf along the far lip: the meadow continues behind it
    for i in range(1, len(F) - 1, 3):
        x, y = F[i]
        grass(sk, x, y + 1, h=rng.uniform(8, 16), a=0.6, n=3)
    R.L(5)
    wash(sk, face, UMBERW, 0.55)
    wash(sk, np.vstack([F, (F + (0, 14))[::-1]]), DARK, 0.4, delay=0.3, k=1)
    wash(sk, np.vstack([(F + Dp) / 2, Dp[::-1]]), DARK, 0.45, delay=0.4, k=2)
    wash(sk, abyss, DARK, 0.95, delay=0.6, k=3)
    wash(sk, abyss, DARK, 0.7, dur=1.6, delay=1.0, k=4)
    core = np.vstack([Dp[2:-2] + (0, 5), (N[2:-2] - (0, 6))[::-1]])
    core = core + np.stack([rng.uniform(-3, 3, len(core)), rng.uniform(-3, 3, len(core))], 1)
    sk.inkfill(core, a=0.62, dur=1.6)
    return {'chasm': (cx, cy), 'left': (cx - rx, cy), 'right': (cx + rx, cy), 'mouth': (cx, cy + ry * 0.2),
            'far': F, 'near': N}


def _scar(sk, R, cx, cy, rx, seed=5):
    """the sealed ground: a seam of raw earth, turf ridged along it, a few flattened tufts"""
    rng = np.random.default_rng(seed)
    sk.rng = rng
    R.L(5)
    n = 15
    xs = np.linspace(cx - rx, cx + rx, n)
    S = _jag(rng, xs, cy + 10 * np.sin(np.linspace(0, np.pi * 2, n)), 9)
    P = smooth(*S)
    w = 9 * np.sin(np.linspace(0, np.pi, len(P))) + 1
    up = P - np.stack([np.zeros(len(P)), w], 1)
    dn = P + np.stack([np.zeros(len(P)), w * 0.7], 1)
    seam = np.vstack([up, dn[::-1]])
    sk.occ(seam)
    pen(sk, up, 3.0)
    pen(sk, dn, 2.6)
    flick(sk, P[3:-3], w=1.3, a=0.7)
    for i in range(3, len(P) - 3, 4):
        x, y = P[i]
        flick(sk, poly((x, y - w[i]), (x + rng.uniform(-6, 6), y - w[i] - 14), (x + rng.uniform(-10, 10), y - w[i] - 24)), w=1.2, a=0.55)
        flick(sk, poly((x, y + w[i] * 0.7), (x + rng.uniform(-6, 6), y + w[i] + 12)), w=1.2, a=0.55)
    wash(sk, seam, UMBERW, 0.6)
    wash(sk, np.vstack([up - (0, 30), up[::-1]]), UMBERW, 0.15, delay=0.3, k=1)
    return {'scar': (cx, cy), 'left': (cx - rx, cy), 'right': (cx + rx, cy)}


def set_chasm(sk, variant='open', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False, seed=21):
    """S2 the chasm. World x0..x0+width.
    'open'   the meadow torn open: cracks run out, rock lips, the far wall face with roots, the dark cleft (y -400..1080)
    'sealed' the closed ground: a seam of raw earth across the grass, fallen flowers; the sky runs up to y=-900 so the camera
             can tilt UP from the earth to the sky
    'way_up' a rising passage through the rock from umber dark (y 1080) to the light at the surface (y -1000);
             world y -1100..1080; use anchors night_at(cam_y) and path (points bottom to top) for the climbing chariot
    anchors: chasm, chasm_left, chasm_right, mouth (where the horses surge out), flowers (fallen flowers), opening (way_up),
             path (way_up), night_at (way_up), dyn: wind(u), dust(u, k) (grit falling from the lips, open)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    W = width
    cx = x0 + W * 0.5
    an = {}
    if variant == 'way_up':
        return _way_up(sk, R, x0, W, an)
    if variant == 'open':
        _meadow(sk, R, x0, W, clear=[(cx, 760, W * 0.36)], dens=0.75, seed=seed, edge=590, trees=True)
        ch = _chasm(sk, R, cx, 780, min(W * 0.34, 660), 190, seed=seed + 1)
        an.update(chasm=ch['chasm'], chasm_left=ch['left'], chasm_right=ch['right'], mouth=ch['mouth'])
        F = ch['far']
        def dust(u, k=1.0, L=layer + 5):
            out = []
            rng = np.random.default_rng(3)
            for i in range(14):
                j = int(rng.integers(2, len(F) - 2))
                x, y = F[j]
                ph = (u * 0.9 + rng.uniform(0, 1)) % 1.0
                yy = y + ph * 90
                out.append(('s', seg((x, yy), (x + 1, yy + 6), 2), 1.6, 0.6 * k * (1 - ph), L))
            return out
        an['dyn'] = {'dust': dust}
        ground = _ground_fn(940, x0, 8)
    else:   # sealed
        R.L(0)
        band_wash(sk, x0 - 200, x0 + W + 200, -900, -200, SKYW, 0.12, n=2, up=False)
        cloud(sk, x0 + W * 0.3, -420, 1.2, a=0.5)
        cloud(sk, x0 + W * 0.72, -650, 1.0, a=0.5)
        cloud(sk, x0 + W * 0.15, -800, 0.8, a=0.45)
        _meadow(sk, R, x0, W, clear=[(cx, 790, 260)], dens=0.8, seed=seed, edge=590)
        sc = _scar(sk, R, cx, 800, min(W * 0.3, 560), seed=seed + 1)
        rng = sk.rng
        R.L(6)
        fl = []
        for k in range(7):
            fx = cx + rng.uniform(-0.8, 0.8) * min(W * 0.3, 560)
            fy = 800 + rng.uniform(26, 120)
            kd = ['rose', 'crocus', 'iris', 'lily', 'violet', 'hyacinth', 'daisy'][k]
            _rotated(sk, (fx, fy), rng.choice([-1, 1]) * rng.uniform(1.25, 1.7), lambda kd=kd, fx=fx, fy=fy: flower(sk, kd, fx, fy, s=1.1))
            fl.append((fx, fy))
        an.update(chasm=sc['scar'], chasm_left=sc['left'], chasm_right=sc['right'], flowers=fl)
        ground = _ground_fn(940, x0, 8)
    an['ground'] = ground
    an['bounds'] = (x0, x0 + W, -900 if variant == 'sealed' else -400, 1080)
    an['dyn'] = dict(an.get('dyn', {}), wind=_wind_fn(x0, W, ground, layer))
    return R.finish(an)


def _way_up(sk, R, x0, W, an):
    """a rising passage through the rock: rock walls of boulders either side, umber dark below, light at the top"""
    rng = sk.rng
    x1 = x0 + W
    ytop, ybot = -1100, 1080
    cx = x0 + W * 0.5
    path = [(cx - W * 0.12, ybot + 40), (cx + W * 0.05, 600), (cx - W * 0.04, 150), (cx + W * 0.06, -300), (cx, -720)]
    Pc = smooth(*path)
    def mid(y):
        return float(np.interp(y, Pc[::-1, 1], Pc[::-1, 0]))
    def half(y):
        f = (y - ytop) / (ybot - ytop)
        return W * (0.17 + 0.16 * f)
    R.L(0)
    soft_band(sk, x0 - 200, x1 + 200, ytop - 100, -760, SKYW, 0.3, n=3, amp=16, seed=2)
    cloud(sk, cx - W * 0.2, -960, 0.9, a=0.5)
    cloud(sk, cx + W * 0.25, -1010, 0.7, a=0.45)
    # the passage floor: graded dark, wavy edges
    wash(sk, rect(x0 - 200, -760, x1 + 200, ybot + 100), UMBERW, 0.3)
    soft_band(sk, x0 - 200, x1 + 200, -300, ybot + 100, DARK, 0.8, n=5, amp=30, seed=3)
    for yy in np.arange(-640, ybot, 130):
        xx = mid(yy)
        flick(sk, quad((xx - half(yy) * 0.6, yy), (xx, yy + rng.uniform(-20, 20)), (xx + half(yy) * 0.6, yy + rng.uniform(-10, 10))), w=1.3, a=0.45)
    R.L(1)
    ys = np.linspace(-760, ybot + 60, 18)
    Lw = np.array([(mid(y) - half(y) + rng.uniform(-36, 36), y) for y in ys])
    Rw = np.array([(mid(y) + half(y) + rng.uniform(-36, 36), y) for y in ys])
    Ls, Rs = smooth(*Lw), smooth(*Rw)
    for S, sd in ((Ls, -1), (Rs, 1)):
        far = x0 - 200 if sd < 0 else x1 + 200
        body = np.vstack([[(far, -760)], S, [(far, ybot + 100)]])
        sk.occ(body)
        pen(sk, S, 5.2)
        def inside(x, y, S=S, sd=sd):
            xe = float(np.interp(y, S[:, 1], S[:, 0]))
            return (x - xe) * sd > 30
        rockface(sk, inside, x0 - 200, x1 + 200, -740, ybot + 60, cell=170, a=0.75, seed=11 if sd < 0 else 12)
        band = np.vstack([S, (S + (sd * 80, 0))[::-1]])
        hatch_lines(sk, band, ang=70 if sd < 0 else 110, sp=7, w=1.2, a=0.5, total=0.5)
        wash(sk, body, STONE, 0.4)
        for j, yk in enumerate((-200, 150, 450, 750)):
            part = clip_poly_below(body * (1, -1), -yk)
            if part is not None:
                wash(sk, part * (1, -1), DARK, 0.15, k=j + 1)
    R.L(2)
    pen(sk, smooth((x0 - 200, -760), (Ls[0][0], -762)), 3.4)
    pen(sk, smooth((Rs[0][0], -762), (x1 + 200, -760)), 3.4)
    tufts(sk, x0 - 150, Ls[0][0] + 10, -760, n=18, h=26, a=0.7)
    tufts(sk, Rs[0][0] - 10, x1 + 150, -760, n=18, h=26, a=0.7)
    for x in np.linspace(Ls[0][0] - 160, Rs[0][0] + 160, 26):
        if rng.random() < 0.4:
            continue
        L = rng.uniform(30, 110)
        flick(sk, quad((x, -756), (x + rng.uniform(-10, 10), -756 + L * 0.5), (x + rng.uniform(-20, 20), -756 + L)), w=1.1, a=0.6)
    wash(sk, rect(x0 - 200, -800, x1 + 200, -755), SAGE, 0.35)
    an.update(opening=(cx, -760), path=[tuple(p) for p in Pc], bounds=(x0, x1, ytop, ybot),
              ground=lambda x: float(ybot - 60), night=0.45, glows=[(cx, -760, 380)],
              night_at=lambda cy: float(min(0.78, max(0.0, (cy + 600) / 1300.0 * 0.78))))
    _glow(sk, cx, -820, 420, 0.9)
    an['dyn'] = {'light': lambda u, k=1.0, L=R.L0 + 5: [('w', ellpoly(cx, -820, W * 0.42, 420, 30), GLOW, 0.9 * k, L)]}
    return R.finish(an)


def soft_band(sk, x0, x1, ytop, ybot, col, a, n=3, amp=16, seed=0, delay=0.2, down=False):
    """a graded wash with wavy (wet) upper edges, strongest at the bottom (down=True: strongest at the top)"""
    rng = np.random.default_rng(seed)
    if down:
        for k in range(n):
            yb = ybot - (ybot - ytop) * k / n
            xs = np.linspace(x0, x1, max(24, int((x1 - x0) / 28)))
            bot = np.array([(x, yb + amp * math.sin(x / 170.0 + k * 1.7 + seed) + rng.uniform(-7, 7)) for x in xs])
            wash(sk, np.vstack([[(x0, ytop)], [(x1, ytop)], bot[::-1]]), col, a / n, delay=delay + 0.12 * k, k=k + 1)
        return
    for k in range(n):
        yt = ytop + (ybot - ytop) * k / n
        xs = np.linspace(x0, x1, max(24, int((x1 - x0) / 28)))
        top = np.array([(x, yt + amp * math.sin(x / 170.0 + k * 1.7 + seed) + rng.uniform(-7, 7)) for x in xs])
        wash(sk, np.vstack([top, [(x1, ybot), (x0, ybot)]]), col, a / n, delay=delay + 0.12 * k, k=k + 1)


def _foliage(sk, cx, cy, rx, ry, s, a=1.0, leaves=10):
    """one rounded foliage mass with a scalloped, broken outline and leaf flicks"""
    rng = sk.rng
    m = 14
    pts = []
    for i in range(m):
        t = 2 * math.pi * i / m
        rr = 1 + (0.13 if i % 2 else -0.07) + rng.uniform(-0.05, 0.05)     # lobed: no long straight side
        pts.append((cx + math.cos(t) * rx * rr, cy + math.sin(t) * ry * rr))
    Q = smooth(*(pts + pts[:3]), n=5)
    Q = Q[:5 * m + 1]
    k = 0
    while k < len(Q) - 3:
        L = int(rng.integers(5, 10))
        piece = Q[k:k + L]
        if len(piece) > 2 and (rng.random() < 0.85 or piece[:, 1].mean() < cy):
            flick(sk, piece, w=1.8, a=a * 0.9, wob=0.5)
        k += L + int(rng.integers(0, 3))
    for _ in range(leaves):
        px = cx + rng.uniform(-0.7, 0.7) * rx
        py = cy + rng.uniform(-0.6, 0.7) * ry
        ang = rng.uniform(-0.9, -0.2)
        q = np.array([(px, py), (px + 10 * s * math.cos(ang), py + 10 * s * math.sin(ang))])
        flick(sk, q, w=1.2, a=0.5)
    return Q


def flower_clump(sk, kind, x, y, s=1.0, n=3, a=0.9, wa=0.5):
    """a small clump: leaves fanning from one root and n flowers of one kind on stems of different heights"""
    rng = sk.rng
    for k in range(2 + n // 2):
        lean = rng.uniform(-0.6, 0.6)
        L = rng.uniform(12, 22) * s
        flick(sk, quad((x, y), (x + lean * L * 0.4, y - L * 0.6), (x + lean * L, y - L)), w=1.2 * s ** 0.4, a=a * 0.6)
    heads = []
    for i in range(n):
        lean = (i - (n - 1) / 2) * 0.18 + rng.uniform(-0.08, 0.08)
        heads.append(flower(sk, kind, x + (i - (n - 1) / 2) * 3 * s, y, s=s * rng.uniform(0.85, 1.1), lean=lean, a=a, wa=wa,
                            h=None if i == 0 else {'rose': 46, 'crocus': 26, 'violet': 18, 'iris': 54, 'hyacinth': 40,
                                                   'lily': 58, 'poppy': 44, 'daisy': 30}[kind] * rng.uniform(0.7, 1.05)))
    return heads


def grass(sk, x, y, h=26, a=0.6, w=1.2, n=None):
    """one grass tuft"""
    rng = sk.rng
    for k in range(n or int(rng.integers(3, 6))):
        lean = rng.uniform(-0.55, 0.55)
        hh = h * rng.uniform(0.55, 1.1)
        flick(sk, quad((x + k * 2.5, y), (x + k * 2.5 + lean * hh * 0.3, y - hh * 0.6), (x + k * 2.5 + lean * hh, y - hh)), w=w, a=a)


def throne(sk, x, y, s=1.0, view='side', f=1, a=1.0, col=UMBERW, wa=0.42, back=1.0):
    """a high-backed throne standing on y. view='side': profile, the sitter faces +x*f (back post behind them);
    view='front': frontal. Returns {'seat': (x, y), 'feet': (x, y), 'top': (x, y)}"""
    sh = 112 * s          # seat height
    if view == 'front':
        hw = 78 * s
        bt = y - sh - 230 * s * back
        backp = np.array([(x - hw * 0.9, y - sh), (x - hw * 0.95, bt + 20 * s), (x - hw * 0.6, bt), (x + hw * 0.6, bt), (x + hw * 0.95, bt + 20 * s), (x + hw * 0.9, y - sh)])
        sk.occ(backp)
        pen(sk, poly(*backp), 3.0, a)
        ln(sk, poly((x - hw * 0.62, y - sh - 10), (x - hw * 0.66, bt + 30 * s), (x + hw * 0.66, bt + 30 * s), (x + hw * 0.62, y - sh - 10)), w=1.6, a=a * 0.8)
        for d in (-1, 1):
            flick(sk, arc(x + d * hw * 0.78, bt + 2, 12 * s, 12 * s, 0, 360, 12), w=1.8, a=a)
        seat = rect(x - hw * 1.15, y - sh - 14 * s, x + hw * 1.15, y - sh + 8 * s)
        sk.occ(seat)
        pen(sk, poly(seat[0], seat[1], seat[2], seat[3], seat[0]), 2.6, a)
        for d in (-1, 1):
            arm = poly((x + d * hw * 1.15, y - sh - 14 * s), (x + d * hw * 1.2, y - sh - 70 * s), (x + d * hw * 0.92, y - sh - 76 * s))
            pen(sk, arm, 2.4, a)
            leg = smooth((x + d * hw * 1.05, y - sh + 8 * s), (x + d * hw * 1.0, y - sh * 0.5), (x + d * hw * 1.08, y - 16 * s), (x + d * hw * 1.0, y))
            pen(sk, leg, 2.8, a)
            flick(sk, ell(x + d * hw * 1.03, y - sh * 0.5, 8 * s, 6 * s, over=0), w=1.4, a=a)
        wash(sk, backp, col, wa)
        wash(sk, seat, col, wa)
        wash(sk, rect(x - hw * 0.6, bt + 30 * s, x + hw * 0.6, y - sh - 14), WINE, 0.35, delay=0.4)
        return {'seat': (x, y - sh - 10 * s), 'feet': (x, y), 'top': (x, bt)}
    # side view: the back post rises behind the sitter
    bx = x - f * 62 * s
    bt = y - sh - 250 * s * back
    post = smooth((bx, y), (bx - f * 4 * s, y - sh), (bx - f * 12 * s, bt + 40 * s), (bx - f * 24 * s, bt))
    post2 = post + (f * 16 * s, 0)
    body = np.vstack([post, post2[::-1]])
    sk.occ(body)
    pen(sk, post, 3.0, a)
    pen(sk, post2[1:], 2.6, a)
    fin = arc(bx - f * 30 * s, bt - 2 * s, 16 * s, 14 * s, 300 if f > 0 else 240, 600 if f > 0 else -60, 16)
    ln(sk, fin, w=2.2, a=a)
    seat = rect(min(bx, x + f * 72 * s), y - sh - 12 * s, max(bx, x + f * 72 * s), y - sh + 6 * s)
    sk.occ(seat)
    pen(sk, poly(seat[0], seat[1], seat[2], seat[3], seat[0]), 2.6, a)
    fl = x + f * 66 * s
    leg = smooth((fl, y - sh + 6 * s), (fl - f * 4 * s, y - sh * 0.55), (fl + f * 4 * s, y - 18 * s), (fl, y))
    pen(sk, leg, 2.8, a)
    flick(sk, ell(fl - f * 2 * s, y - sh * 0.55, 8 * s, 6 * s, over=0), w=1.4, a=a)
    arm = smooth((bx + f * 8 * s, y - sh - 74 * s), (x + f * 30 * s, y - sh - 78 * s), (x + f * 62 * s, y - sh - 70 * s), (x + f * 66 * s, y - sh - 12 * s))
    pen(sk, arm, 2.4, a)
    stool = rect(x + f * 70 * s - 46 * s, y - 22 * s, x + f * 70 * s + 46 * s, y)
    sk.occ(stool)
    ln(sk, np.vstack([stool, stool[:1]]), w=2.0, a=a)
    wash(sk, body, col, wa)
    wash(sk, seat, col, wa)
    wash(sk, stool, col, wa * 0.8)
    return {'seat': (x, y - sh - 10 * s), 'feet': (x + f * 70 * s, y - 22 * s), 'top': (bx, bt)}


def couch(sk, x, y, s=1.0, f=1, a=1.0, col=UMBERW, wa=0.4):
    """a kline (couch) on y, headrest at the -f end; returns {'seat': (x, y), 'head': (x, y)}"""
    L = 300 * s
    h = 92 * s
    x0, x1 = x - L / 2, x + L / 2
    top = y - h
    frame = rect(x0, top, x1, top + 18 * s)
    sk.occ(frame)
    pen(sk, poly(frame[0], frame[1], frame[2], frame[3], frame[0]), 2.6, a)
    hx = x0 if f > 0 else x1
    head = smooth((hx, top), (hx - f * 4 * s, top - 50 * s), (hx + f * 18 * s, top - 66 * s), (hx + f * 30 * s, top - 52 * s))
    pen(sk, head, 2.6, a)
    mat = smooth((x0 + 6 * s, top), (x0 + 30 * s, top - 22 * s), (x1 - 30 * s, top - 20 * s), (x1 - 6 * s, top))
    sk.occ(np.vstack([mat, [(x1 - 6 * s, top), (x0 + 6 * s, top)]]))
    ln(sk, mat, w=2.0, a=a)
    pil = ell(hx + f * 40 * s, top - 30 * s, 32 * s, 16 * s, over=0)
    ln(sk, pil, w=1.8, a=a)
    for lx in (x0 + 26 * s, x1 - 26 * s):
        leg = smooth((lx, top + 18 * s), (lx - 6 * s, top + 40 * s), (lx + 6 * s, y - 20 * s), (lx, y))
        pen(sk, leg, 2.6, a)
        flick(sk, ell(lx, top + 40 * s, 9 * s, 6 * s, over=0), w=1.4, a=a)
    flick(sk, seg((x0 + 40 * s, top + 9 * s), (x1 - 40 * s, top + 9 * s)), w=1.2, a=a * 0.6)
    wash(sk, frame, col, wa)
    wash(sk, np.vstack([mat, [(x1 - 6 * s, top), (x0 + 6 * s, top)]]), WINE, 0.38)
    wash(sk, ellpoly(hx + f * 40 * s, top - 30 * s, 32 * s, 16 * s, 16), LINEN, 0.5)
    return {'seat': (x, top - 14 * s), 'head': (hx + f * 40 * s, top - 30 * s), 'feet': (x, y)}


def tripod_lamp(sk, x, y, s=1.0, a=1.0):
    """a bronze tripod brazier standing on y; returns the flame point"""
    h = 150 * s
    bowl_y = y - h
    for d in (-1, 0, 1):
        pen(sk, smooth((x + d * 34 * s, y), (x + d * 22 * s, y - h * 0.5), (x + d * 16 * s, bowl_y + 6 * s)), 2.2 if d else 1.6, a)
    flick(sk, seg((x - 26 * s, y - h * 0.42), (x + 26 * s, y - h * 0.42)), w=1.4, a=a)
    bowl = np.vstack([arc(x, bowl_y, 36 * s, 22 * s, 0, 180, 14), seg((x - 36 * s, bowl_y), (x + 36 * s, bowl_y))])
    sk.occ(bowl)
    pen(sk, arc(x, bowl_y, 36 * s, 22 * s, 0, 180, 14), 2.4, a)
    ln(sk, ell(x, bowl_y, 36 * s, 7 * s, over=0), w=1.8, a=a)
    wash(sk, bowl, GOLDW, 0.5)
    return (x, bowl_y - 2 * s)


def altar(sk, x, y, s=1.0, a=1.0, col=STONE, wa=0.38):
    """a stone altar with volute ends standing on y; returns the point the smoke rises from"""
    w2, h = 90 * s, 110 * s
    base = rect(x - w2 - 10 * s, y - 16 * s, x + w2 + 10 * s, y)
    body = rect(x - w2, y - h, x + w2, y - 16 * s)
    for P in (base, body):
        sk.occ(P)
        pen(sk, poly(P[0], P[1], P[2], P[3], P[0]), 2.4, a)
    top = rect(x - w2 - 8 * s, y - h - 14 * s, x + w2 + 8 * s, y - h)
    sk.occ(top)
    pen(sk, poly(top[0], top[1], top[2], top[3], top[0]), 2.4, a)
    for d in (-1, 1):
        vx = x + d * (w2 - 8 * s)
        flick(sk, arc(vx, y - h - 22 * s, 12 * s, 12 * s, 0, 330, 14), w=1.8, a=a)
    flick(sk, seg((x - w2 + 10 * s, y - h * 0.55), (x + w2 - 10 * s, y - h * 0.55)), w=1.3, a=0.7)
    for k in range(5):
        xx = x - w2 * 0.6 + k * w2 * 0.3
        flick(sk, arc(xx, y - h * 0.38, 9 * s, 7 * s, 180, 360, 8), w=1.2, a=0.6)
    hatch_lines(sk, rect(x + w2 * 0.55, y - h, x + w2, y - 16 * s), ang=80, sp=6, w=1.0, a=0.45, total=0.1)
    wash(sk, np.vstack([top[:2], top[2:]]), col, wa)
    wash(sk, body, col, wa)
    wash(sk, base, col, wa * 1.1)
    # embers on top
    fl = np.vstack([arc(x, y - h - 14 * s, 40 * s, 12 * s, 180, 360, 12)])
    ln(sk, fl, w=1.6, a=a)
    wash(sk, np.vstack([fl, [(x + 40 * s, y - h - 14 * s)]]), FIRE, 0.4)
    return (x, y - h - 26 * s)


def pomegranate_tree(sk, x, y, s=1.0, a=1.0, fruit=7, seed=3):
    """a small pomegranate tree: a slim forked trunk, small-leaved crown, round crowned fruits (terracotta wash)"""
    rng = np.random.default_rng(seed)
    T1 = smooth((x - 8 * s, y), (x - 4 * s, y - 80 * s), (x - 20 * s, y - 150 * s))
    T2 = smooth((x + 8 * s, y), (x + 6 * s, y - 70 * s), (x + 26 * s, y - 140 * s))
    sk.occ(np.vstack([T1, T2[::-1]]))
    pen(sk, T1, 2.8, a)
    pen(sk, T2, 2.8, a)
    for b in [((x - 20 * s, y - 150 * s), (x - 70 * s, y - 190 * s), (x - 110 * s, y - 200 * s)),
              ((x + 26 * s, y - 140 * s), (x + 70 * s, y - 180 * s), (x + 110 * s, y - 190 * s)),
              ((x, y - 140 * s), (x + 6 * s, y - 200 * s), (x - 6 * s, y - 250 * s))]:
        ln(sk, quad(*b), w=2.0, a=a)
    crown = [(-60, -205, 90, 58), (40, -215, 95, 60), (-5, -265, 80, 50)]
    polys = [_foliage(sk, x + mx * s, y + my * s, rx * s, ry * s, s, a, leaves=16) for (mx, my, rx, ry) in crown]
    for Q in polys:
        wash(sk, Q, OLIVE, 0.4)
    fr = []
    for k in range(fruit):
        fx = x + rng.uniform(-130, 130) * s
        fy = y + rng.uniform(-290, -170) * s
        r = rng.uniform(10, 14) * s
        P = ellpoly(fx, fy, r, r, 18)
        sk.occ(P)
        ln(sk, ell(fx, fy, r, r, over=0), w=1.8, a=a)
        ln(sk, poly((fx - 4 * s, fy - r + 1), (fx - 3 * s, fy - r - 5 * s), (fx, fy - r - 2 * s), (fx + 3 * s, fy - r - 5 * s), (fx + 4 * s, fy - r + 1)), w=1.4, a=a)
        wash(sk, P, TERRA, 0.6)
        fr.append((fx, fy))
    return fr


def doorway(sk, x, y, w2=80, h=260, a=1.0, dark=0.7, col=DARK):
    """a doorway (posts and lintel) standing on y; the opening is washed dark. Returns the opening polygon"""
    op = rect(x - w2, y - h, x + w2, y)
    sk.occ(op)
    pen(sk, seg((x - w2, y), (x - w2, y - h)), 3.0, a)
    pen(sk, seg((x + w2, y), (x + w2, y - h)), 3.0, a)
    pen(sk, seg((x - w2 - 26, y - h), (x + w2 + 26, y - h)), 3.4, a)
    ln(sk, seg((x - w2 - 26, y - h - 18), (x + w2 + 26, y - h - 18)), w=2.0, a=a)
    ln(sk, seg((x - w2 - 26, y - h), (x - w2 - 26, y - h - 18)), w=1.6, a=a)
    ln(sk, seg((x + w2 + 26, y - h), (x + w2 + 26, y - h - 18)), w=1.6, a=a)
    if dark > 0:
        wash(sk, op, col, dark)
    return op


# =================================================================== S3 underworld hall


def set_underworld(sk, variant='hall', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
                   seed=31, lamps=True):
    """S3 the hall of Hades. Night ~0.75, lit by lamps (set lamps=False to leave the lights to the shot).
    'hall'   back wall with a meander frieze, a row of dark columns, the throne on a dais (right of centre), the couch
             (left of centre), a stair at the left climbing to faint light, a pomegranate tree in a garden corner at the
             right, tripod lamps. World x0..x0+width (2400 recommended for a pan), y 0..1080.
    'stair'  the way down: a long stair falling from the light (top, y -1400) to the hall floor (y 1080), for a tilt down
             with Hermes or Persephone; world y -1500..1080; stair anchors stair_top, stair_bottom, stair (list of tread points)
    'gloom'  the dim plain of shades: low umber swells, asphodel stalks, a small lit group area at the right ('lit')
    anchors: throne (seat), throne_feet, throne_side (seat of a side-view throne), couch (seat), couch_head, stair_top,
             stair_bottom, tree, fruits, lamps [(x, y) flame points], doorway, floor y, lit, night, glows,
             dyn: flames(u, k=1), shades_mist(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    W = width
    x1 = x0 + W
    rng = sk.rng
    an = {'night': 0.75}
    if variant == 'stair':
        return _uw_stair(sk, R, x0, W, an, lamps)
    if variant == 'gloom':
        return _uw_gloom(sk, R, x0, W, an, lamps)
    floor = 760
    R.L(0)
    # back wall and frieze
    pen(sk, seg((x0 - 100, floor), (x1 + 100, floor)), 4.0)
    pen(sk, seg((x0 - 100, 120), (x1 + 100, 120)), 3.0)
    meander(sk, x0 - 60, x1 + 60, 136, h=28, w=1.8, a=0.85)
    wash(sk, rect(x0 - 100, 0, x1 + 100, floor), UMBERW, 0.45)
    wash(sk, rect(x0 - 100, 0, x1 + 100, 120), DARK, 0.4, k=1)
    soft_band(sk, x0 - 100, x1 + 100, 420, floor, DARK, 0.3, n=3, amp=18, seed=seed)
    # stone courses on the back wall
    for yy in np.arange(220, floor - 20, 64):
        ln(sk, seg((x0 - 100, yy), (x1 + 100, yy)), w=1.0, a=0.3)
        for xx in np.arange(x0 - 100 + (yy % 128) * 0.9, x1 + 100, 150):
            flick(sk, seg((xx, yy), (xx, yy + 64)), w=1.0, a=0.28)
    # floor in perspective
    R.L(1)
    vp = (x0 + W * 0.55, 300)
    for k in range(-10, 13):
        xb = vp[0] + k * 210
        P = np.array([vp, (xb, 1100)])
        t = (floor - vp[1]) / (1100 - vp[1])
        a_ = P[0] + (P[1] - P[0]) * t
        flick(sk, np.array([a_, P[1]]), w=1.1, a=0.35)
    for yy in (800, 860, 940, 1040):
        flick(sk, seg((x0 - 100, yy), (x1 + 100, yy)), w=1.1, a=0.35)
    wash(sk, rect(x0 - 100, floor, x1 + 100, 1100), UMBERW, 0.4)
    # the stair at the left: rising to faint light
    sx0, sx1 = x0 + W * 0.02, x0 + W * 0.2
    st = _stair_side(sk, (x0 + W * 0.2, floor), (x0 + W * 0.04, 190), n=12, depth=110)
    # columns
    R.L(2)
    cols = []
    xs = np.linspace(x0 + W * 0.26, x1 - W * 0.04, 6)
    for i, cx in enumerate(xs):
        column(sk, cx, floor, 560, r=30, order='doric', wa=0.4, col=STONE)
        cols.append(cx)
    for cx in cols:
        wash(sk, rect(cx - 34, floor - 560, cx + 34, floor), DARK, 0.25, k=2)
    entablature(sk, x0 + W * 0.22, x1 + 100, floor - 600, h=64, a=0.95, wa=0.35)
    # dais and throne
    R.L(3)
    tx = x0 + W * 0.66
    dtop = steps(sk, tx - 200, tx + 200, floor - 44, n=3, rise=26, inset=22, wa=0.4)
    dais_y = floor - 44
    th = throne(sk, tx, dais_y, s=1.2, view='front', back=0.62, wa=0.5)
    cx_ = x0 + W * 0.4
    co = couch(sk, cx_, 900, s=1.15, f=1)
    lamp_pts = []
    if lamps:
        for lx in (x0 + W * 0.53, x0 + W * 0.8):
            lamp_pts.append(tripod_lamp(sk, lx, 930, 1.1))
    # garden corner with the pomegranate tree
    gx = x0 + W * 0.93
    bed = smooth((gx - 170, 1000), (gx - 120, 960), (gx + 120, 958), (gx + 200, 990))
    pen(sk, bed, 2.4)
    fr = pomegranate_tree(sk, gx, 975, 1.25)
    tufts(sk, gx - 150, gx + 170, 978, 10, h=18, a=0.6)
    an.update(throne=th['seat'], throne_feet=th['feet'], couch=co['seat'], couch_head=co['head'], couch_feet=co['feet'],
              stair_top=st['top'], stair_bottom=st['bottom'], stair=st['treads'], tree=(gx, 975), fruits=fr, lamps=lamp_pts,
              floor=floor, ground=lambda x: 940.0, bounds=(x0, x1, 0, 1080))
    glows = [(p[0], p[1] - 20, 260) for p in lamp_pts] + [(st['top'][0] + 40, st['top'][1] - 40, 220), (tx, 420, 420)]
    an['glows'] = glows
    if lamps:
        for (gx_, gy_, r) in glows[:-1]:
            _glow(sk, gx_, gy_, r, a=0.75)
        _glow(sk, tx, 460, 380, a=0.35)
    an['dyn'] = {'flames': lambda u, k=1.0, L=layer + 4: sum([fire_items(p[0], p[1], u, s=0.9, k=k, L=L, glow=False, seed=i)
                                                              for i, p in enumerate(lamp_pts)], [])}
    return R.finish(an)


def _stair_side(sk, bottom, top, n=12, depth=110, a=1.0, light=True):
    """a straight stair seen from the side climbing from bottom (x, y) to top (x, y), with its side wall; returns treads"""
    bx, by = bottom
    tx, ty = top
    pts = []
    for k in range(n + 1):
        f = k / n
        pts.append((bx + (tx - bx) * f, by + (ty - by) * f))
    prof = []
    for k in range(n):
        (xa, ya), (xb, yb) = pts[k], pts[k + 1]
        prof += [(xa, ya), (xa, yb)]
    prof.append(pts[-1])
    Pp = np.array(prof)
    side = np.vstack([Pp, [(tx, by), (bx, by)]]) if tx < bx else np.vstack([Pp, [(tx, by)]])
    sk.occ(np.vstack([Pp, [(min(bx, tx) - 400, by), (bx, by)]]))
    pen(sk, Pp, 3.0, a)
    # treads in depth (the stair runs back into the wall)
    for k in range(n):
        (xa, ya), (xb, yb) = pts[k], pts[k + 1]
        flick(sk, seg((xa, yb), (xa - depth * 0.35, yb - depth * 0.3)), w=1.3, a=0.6)
    back = np.array([(p[0] - depth * 0.35, p[1] - depth * 0.3) for p in prof])
    ln(sk, back, w=1.6, a=0.7)
    wash(sk, np.vstack([Pp, [(min(bx, tx) - 400, by), (bx, by)]]), STONE, 0.35)
    wash(sk, np.vstack([Pp, back[::-1]]), UMBERW, 0.3, k=1)
    if light:
        op = rect(tx - 140, ty - 230, tx + 60, ty)
        sk.occ(op)
        pen(sk, seg((tx - 140, ty - 230), (tx + 60, ty - 230)), 2.6, a)
        pen(sk, seg((tx + 60, ty - 230), (tx + 60, ty)), 2.6, a)
        wash(sk, op, SKYW, 0.4)
    return {'top': tuple(pts[-1]), 'bottom': tuple(pts[0]), 'treads': [tuple(p) for p in pts]}


def _uw_stair(sk, R, x0, W, an, lamps):
    """a long stair from the light (top) down into the umber dark, cut along a rock wall"""
    rng = sk.rng
    x1 = x0 + W
    ytop, ybot = -1500, 1080
    R.L(0)
    soft_band(sk, x0 - 200, x1 + 200, ytop - 100, -1100, SKYW, 0.3, n=2, amp=14, seed=4, down=True)
    wash(sk, rect(x0 - 200, -1110, x1 + 200, ybot + 100), UMBERW, 0.36)
    soft_band(sk, x0 - 200, x1 + 200, -700, ybot + 100, DARK, 0.75, n=5, amp=30, seed=5)
    rockface(sk, lambda x, y: y > -1090, x0 - 150, x1 + 150, -1080, ybot, cell=190, a=0.6, seed=9)
    op = smooth((x0 - 200, -1100), (x0 + W * 0.3, -1130), (x0 + W * 0.62, -1120), (x1 + 200, -1100))
    pen(sk, op, 4.0)
    tufts(sk, x0 - 150, x1 + 150, lambda x: float(np.interp(x, op[:, 0], op[:, 1])), 26, h=24, a=0.65)
    R.L(1)
    A = np.array([x0 + W * 0.12, -1100.0])
    B = np.array([x0 + W * 0.72, 860.0])
    D = np.array([300.0, 70.0])
    n = 30
    ribbon = np.array([A, A + D, B + D, B])
    sk.occ(np.vstack([ribbon, [B + D + (0, 300), B + (0, 300)]]))
    treads = []
    for k in range(n):
        p = A + (B - A) * k / n
        q = A + (B - A) * (k + 1) / n
        tread_front = np.array([(q[0] - (q[0] - p[0]), p[1] + (q[1] - p[1])), q])
        flick(sk, seg((q[0], q[1]), (q[0] + D[0], q[1] + D[1])), w=1.8, a=0.85)
        flick(sk, seg((p[0], p[1]), (p[0], q[1])), w=1.6, a=0.8)
        flick(sk, seg((p[0], q[1]), (q[0], q[1])), w=1.6, a=0.8)
        treads.append((float(q[0] + D[0] * 0.5), float(q[1] + D[1] * 0.5)))
    pen(sk, seg(A + D, B + D), 2.6)
    side = np.vstack([[A], [B], [B + (0, 120)], [A + (0, 120)]])
    wash(sk, ribbon, STONE, 0.42)
    wash(sk, side, UMBERW, 0.45)
    hatch_lines(sk, side, ang=60, sp=7, w=1.1, a=0.5, total=0.4)
    pen(sk, seg(A + (0, 120), B + (0, 120)), 2.4)
    # the hall floor below
    pen(sk, seg((x0 - 100, 980), (x1 + 100, 980)), 3.6)
    lamp_pts = []
    if lamps:
        lamp_pts.append(tripod_lamp(sk, x0 + W * 0.3, 1050, 1.1))
        _glow(sk, lamp_pts[0][0], lamp_pts[0][1] - 20, 300, 0.75)
    glows = [(x0 + W * 0.3, -1150, 520)] + [(p[0], p[1] - 20, 300) for p in lamp_pts]
    _glow(sk, x0 + W * 0.25, -1150, 560, 0.9)
    an.update(stair_top=treads[0], stair_bottom=treads[-1], stair=treads, lamps=lamp_pts, floor=980,
              ground=lambda x: 1000.0, bounds=(x0, x1, ytop, ybot), glows=glows, night=0.6,
              night_at=lambda cy: float(min(0.78, max(0.15, (cy + 1100) / 1500.0 * 0.78))))
    an['dyn'] = {'flames': lambda u, k=1.0, L=R.L0 + 4: sum([fire_items(p[0], p[1], u, s=0.9, k=k, L=L, glow=False, seed=i)
                                                             for i, p in enumerate(lamp_pts)], [])}
    return R.finish(an)


def _uw_gloom(sk, R, x0, W, an, lamps):
    """the dim plain of the shades: swells of umber ground, asphodel stalks, a lit area at the right"""
    rng = sk.rng
    x1 = x0 + W
    R.L(0)
    wash(sk, rect(x0 - 100, 0, x1 + 100, 1100), UMBERW, 0.4)
    soft_band(sk, x0 - 100, x1 + 100, -50, 520, DARK, 0.4, n=3, amp=20, seed=3, down=True)
    for k, (yb, amp) in enumerate([(520, 40), (640, 50), (780, 60)]):
        R.L(k)
        pts = [(x, yb + amp * math.sin((x - x0) / (300 + 90 * k) + k * 1.3) + rng.uniform(-12, 12)) for x in np.linspace(x0 - 100, x1 + 100, 9)]
        ridge(sk, pts, UMBERW if k < 2 else DARK, 0.22 + 0.06 * k, w=2.6 + 0.6 * k, base=1200, shade=0.25)
    R.L(3)
    # asphodel: tall stalks with star-flower spikes
    for k in range(int(W / 70)):
        x = rng.uniform(x0, x1)
        y = rng.uniform(820, 1080)
        hgt = 60 + (y - 820) * 0.5
        flick(sk, quad((x, y), (x + 4, y - hgt * 0.5), (x + rng.uniform(-8, 8), y - hgt)), w=1.3, a=0.6)
        for j in range(5):
            yy = y - hgt + j * hgt * 0.1
            flick(sk, seg((x - 4, yy), (x + 4, yy + 2), 3), w=1.1, a=0.55)
    lit = (x0 + W * 0.78, 900)
    lamp_pts = []
    if lamps:
        lamp_pts.append(tripod_lamp(sk, lit[0] - 120, 960, 0.9))
        lamp_pts.append(tripod_lamp(sk, lit[0] + 140, 980, 0.9))
        _glow(sk, lit[0], lit[1] - 120, 330, 0.85)
    an.update(lit=lit, lamps=lamp_pts, ground=lambda x: 930.0, bounds=(x0, x1, 0, 1080),
              glows=[(lit[0], lit[1] - 120, 330)], night=0.78)
    def mist(u, k=1.0, L=R.L0 + 5):
        out = []
        for i in range(6):
            y = 700 + i * 50
            ph = u * 0.15 + i
            P = np.array([(x0 + (j / 20.0) * W, y + 8 * math.sin(j * 0.7 + ph)) for j in range(21)])
            out.append(('s', P, 1.2, 0.18 * k, L))
        return out
    an['dyn'] = {'flames': lambda u, k=1.0, L=R.L0 + 4: sum([fire_items(p[0], p[1], u, s=0.8, k=k, L=L, glow=False, seed=i)
                                                             for i, p in enumerate(lamp_pts)], []), 'mist': mist}
    return R.finish(an)


def cloud_bank(sk, x0, x1, y, h=160, a=0.9, seed=0, rows=3, under=0.14, L0=None, scale=1.0):
    """a long bank of piled cloud. Each row is one scalloped outline (the union of its puffs); rows step forward and down,
    each on its own layer (L0, L0+1, ...) so the row in front hides the lower part of the row behind.
    Returns the list of row outlines"""
    rng = np.random.default_rng(seed)
    L0 = sk.layer if L0 is None else L0
    outs = []
    for r in range(rows):
        sk.on(L0 + r)
        yy = y + r * h * 0.38
        s = scale * (1.0 + 0.3 * r)
        circ = []
        x = x0 - 120 + rng.uniform(0, 60)
        while x < x1 + 120:
            rad = rng.uniform(55, 95) * s
            circ.append((x, yy + rng.uniform(-10, 10) * s, rad))
            x += rad * rng.uniform(1.05, 1.45)
        T = _envelope(circ, yy + 60 * s)
        body = np.vstack([T, [(T[-1][0], yy + 2000), (T[0][0], yy + 2000)]])
        sk.occ(body)
        ln(sk, T, w=(2.0 + 0.4 * r) * scale ** 0.5, a=a, wob=0.4)
        for (cx, cy, rad) in circ:
            if rng.random() < 0.45:
                flick(sk, arc(cx - rad * 0.1, cy - rad * 0.12, rad * 0.32, rad * 0.22, 170, 410, 14), w=1.2, a=a * 0.5)
        if under > 0:
            lo = T + (0, 34 * s)
            wash(sk, np.vstack([lo, (lo + (0, 70 * s))[::-1]]), UMBERW, under)
            wash(sk, np.vstack([T + (0, 8 * s), (T + (0, 40 * s))[::-1]]), SKYW, under * 1.2)
        outs.append(T)
    sk.on(L0)
    return outs


def temple_front(sk, x, y, w2=360, h=420, n=6, order='doric', a=1.0, wa=0.34, pediment=0.22, steps_n=3, door=False,
                 inner=0.0, col=STONE, r=None):
    """a temple front standing on y (bottom of the steps): steps, n columns, entablature, pediment.
    Returns {'stylobate': y, 'cols': [x...], 'top': y, 'door': (x, y), 'cella': poly}"""
    rise = max(10, h * 0.04)
    sy = y - steps_n * rise
    r = r or max(10, w2 / (n * 3.2))
    xs = np.linspace(x - w2 + r * 1.4, x + w2 - r * 1.4, n)
    ent_h = h * 0.16
    col_h = h - ent_h
    if inner > 0:     # the shadowed cella wall behind the columns
        cel = rect(x - w2 + r * 2, sy - col_h, x + w2 - r * 2, sy)
        sk.occ(cel)
        wash(sk, cel, UMBERW, inner)
        if door:
            dw = min(w2 * 0.22, 90)
            dh = col_h * 0.62
            op = rect(x - dw, sy - dh, x + dw, sy)
            pen(sk, poly(op[3], op[0], op[1], op[2]), 2.6, a)
            wash(sk, op, DARK, 0.6, k=1)
    for k in range(steps_n):
        yy = sy + k * rise
        xa, xb = x - w2 - k * rise, x + w2 + k * rise
        sk.occ(rect(xa, yy, xb, yy + rise))
        pen(sk, seg((xa, yy), (xb, yy)), 2.4, a)
        ln(sk, seg((xa, yy), (xa, yy + rise)), w=1.3, a=a * 0.8)
        ln(sk, seg((xb, yy), (xb, yy + rise)), w=1.3, a=a * 0.8)
    pen(sk, seg((x - w2 - steps_n * rise, y), (x + w2 + steps_n * rise, y)), 2.6, a)
    wash(sk, rect(x - w2 - steps_n * rise, sy, x + w2 + steps_n * rise, y), col, wa)
    for cx in xs:
        column(sk, cx, sy, col_h, r=r, order=order, wa=wa, flutes=3 if r < 18 else 4, w=2.0 + min(1.0, r / 30))
    top = entablature(sk, x - w2, x + w2, sy - col_h - (r * 0.74 if order == 'doric' else r * 0.5) + 2, h=ent_h,
                      wa=wa, pediment=h * pediment, w=2.2 + min(1.0, r / 30))
    return {'stylobate': sy, 'cols': list(xs), 'top': top, 'door': (x, sy), 'col_h': col_h, 'r': r}


def set_olympus(sk, variant='temple', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
                seed=41):
    """S4 Olympus, Zeus's temple. Day.
    'temple'  a columned porch (Ionic) on a bank of cloud, Zeus's throne inside between the middle columns, an altar
              in front (left) and two smaller altars (right) for offering smoke, mountain peaks behind. World y 0..1080.
    'far'     the temple small on the summit of the cloud mountain, seen from far below; Zeus seated far off inside
              (anchor 'zeus'), an altar beside the temple with smoke
    anchors: throne (seat), throne_feet, zeus (far), altars [(x, y) smoke points], altar (main), left (where Demeter
             stands far left), steps (x, y) foot of the steps, ground, dyn: smoke(u, k=1 or [k per altar]), clouds(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    W = width
    x1 = x0 + W
    cx = x0 + W * 0.55
    an = {}
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, -200, 700, SKYW, 0.35)
    if variant == 'far':
        ridge(sk, [(x0 - 200, 880), (x0 + W * 0.22, 700), (cx - 300, 600), (cx - 200, 470), (cx - 150, 440), (cx - 60, 392),
                   (cx + 130, 392), (cx + 200, 432), (cx + 260, 446), (cx + 330, 540), (x0 + W * 0.86, 640), (x1 + 200, 800)],
              STONE, 0.32, w=3.8, base=1200, shade=0.55)
        for (lx, ly, L_) in [(cx - 220, 520, 90), (cx + 260, 500, 110), (cx - 340, 640, 120), (cx + 380, 620, 100)]:
            pen(sk, quad((lx, ly), (lx + L_ * 0.5, ly - 12), (lx + L_, ly + 6)), 2.2, 0.8)
            hatch_lines(sk, np.array([(lx, ly + 2), (lx + L_, ly + 8), (lx + L_ * 0.9, ly + 40), (lx + 10, ly + 34)]), ang=15, sp=7, w=1.0, a=0.4, total=0.1)
        ridge(sk, [(x0 - 200, 760), (x0 + W * 0.12, 620), (x0 + W * 0.3, 700)], STONE, 0.2, w=2.4, base=1200, shade=0.3, a=0.7)
        R.L(1)
        tf = temple_front(sk, cx, 385, w2=110, h=130, n=6, order='ionic', inner=0.4, wa=0.3, steps_n=2)
        al = altar(sk, cx + 190, 420, 0.32)
        R.L(2)
        cloud(sk, x0 + W * 0.18, 300, 0.9, a=0.55)
        cloud(sk, x0 + W * 0.85, 250, 0.8, a=0.55)
        cloud_bank(sk, x0, x1, 640, h=260, seed=seed, under=0.12, rows=4, L0=layer + 3)
        an.update(zeus=(cx, tf['stylobate']), throne=(cx, tf['stylobate'] - 18), altars=[al], altar=al, left=(x0 + W * 0.12, 960),
                  steps=(cx, 385), ground=lambda x: 960.0, bounds=(x0, x1, 0, 1080))
        an['dyn'] = {'smoke': _smoke_fn([al], layer + 2, h=160, w=1.1)}
        return R.finish(an)
    # peaks behind
    ridge(sk, [(x0 - 200, 640), (x0 + W * 0.1, 420), (x0 + W * 0.2, 300), (x0 + W * 0.3, 380), (x0 + W * 0.42, 470)], STONE, 0.26, w=3.2, base=1200, shade=0.5)
    ridge(sk, [(x0 + W * 0.7, 480), (x0 + W * 0.82, 280), (x0 + W * 0.92, 340), (x1 + 200, 520)], STONE, 0.26, w=3.2, base=1200, shade=0.5)
    for (fx, fy, s) in [(0.08, 150, 0.9), (0.62, 90, 0.7), (0.95, 170, 0.8)]:
        cloud(sk, x0 + W * fx, fy, s, a=0.5)
    R.L(1)
    tf = temple_front(sk, cx, 790, w2=470, h=540, n=6, order='ionic', inner=0.42, wa=0.3, steps_n=3, r=30)
    # the throne between the middle columns, raised on a block
    R.L(2)
    th = throne(sk, cx, tf['stylobate'] - 4, s=1.05, view='front', back=0.75, wa=0.45, col=GOLDW)
    cloud_bank(sk, x0, x1, 790, h=220, seed=seed, under=0.12, rows=3, L0=layer + 3)
    R.L(6)
    alts = [altar(sk, x0 + W * 0.16, 960, 0.9)]
    for ax in (x0 + W * 0.8, x0 + W * 0.93):
        alts.append(altar(sk, ax, 975, 0.55))
    an.update(throne=th['seat'], throne_feet=th['feet'], altars=alts, altar=alts[0], left=(x0 + W * 0.06, 990),
              steps=(cx, 800), cols=tf['cols'], ground=lambda x: 990.0, bounds=(x0, x1, 0, 1080))
    an['dyn'] = {'smoke': _smoke_fn(alts, layer + 7), 'clouds': _drift_fn(x0, W, layer)}
    return R.finish(an)


def _smoke_fn(pts, L, h=360, w=1.4):
    def smoke(u, k=1.0, L=L):
        ks = k if isinstance(k, (list, tuple)) else [k] * len(pts)
        out = []
        for i, (p, kk) in enumerate(zip(pts, ks)):
            out += smoke_items(p[0], p[1], u, h=h * (1.0 if i == 0 else 0.7), k=kk, L=L, seed=i * 1.7, w=w)
        return out
    return smoke


def _drift_fn(x0, W, layer):
    """two thin cloud wisps drifting slowly across the sky"""
    def clouds(u, L=layer + 1, a=0.4):
        out = []
        for i, (y, sp) in enumerate([(210, 9), (120, 6)]):
            x = x0 + ((u * sp + i * W * 0.5) % (W + 400)) - 200
            P = smooth((x - 160, y), (x - 60, y - 6), (x + 60, y - 2), (x + 170, y + 2))
            out.append(('s', P, 1.4, a, L))
            out.append(('s', smooth((x - 90, y - 14), (x + 10, y - 20), (x + 90, y - 15)), 1.2, a * 0.7, L))
        return out
    return clouds


# =================================================================== S5 night road


def set_night_road(sk, variant='night', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
                   seed=51):
    """S5 the night road over the hills by the sea, for Demeter's wandering. Night ~0.7.
    Parallax: each depth on its own layer - par = {'sky': L, 'far': L+1, 'sea': L+2, 'near': L+3, 'road': L+4};
    depth = {layer: k} (0 = sky, does not move ... 1 = road, moves with the camera); shift with parallax_items().
    variants: 'night' (stars), 'dawn' (the same, fewer stars; use dyn dawn(k) to lift the dawn behind the hills)
    World x0..x0+width (3400 recommended for the long pans), y 0..1080.
    anchors: ground (road y at x), road [(x, y)], peak (the high peak, for the cry), sea (a point on the sea),
             horizon, night, dyn: dawn(k), sea(u), wind(u) (grass at the roadside), stars_twinkle(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    hor = 600
    par = {'sky': layer, 'far': layer + 1, 'sea': layer + 2, 'near': layer + 3, 'road': layer + 4}
    R.L(0)
    st = stars(sk, x0 - 300, x1 + 300, 30, 520, n=int(W / 22) if variant == 'night' else int(W / 60), a=0.85, seed=seed)
    # a pale haze above the horizon (lifts the umber night): glows stacked on three layers
    for k, hh in enumerate((110, 220, 340)):
        sk.on(layer + k)
        top = np.array([(x, hor - hh + 18 * math.sin(x / 260.0 + k)) for x in np.linspace(x0 - 400, x1 + 400, 30)])
        sk.glow(np.vstack([top, [(x1 + 400, hor + 30), (x0 - 400, hor + 30)]]), a=0.13, dur=0.8)
    sk.on(layer)
    R.L(1)
    # far mountains: a long range with a high peak, darker than the sky
    pk = x0 + W * 0.3
    pts = [(x0 - 300, 520)]
    xs = np.linspace(x0 - 300, x1 + 300, int(W / 150) + 4)
    for i, x in enumerate(xs[1:-1]):
        y = 480 + 50 * math.sin((x - x0) / 330.0) + (rng.uniform(-40, 10) if i % 2 else rng.uniform(0, 30)) - 170 * math.exp(-((x - pk) / 240.0) ** 2)
        pts.append((x, y))
    pts.append((x1 + 300, 500))
    P_ = ridge(sk, pts, DARK, 0.42, w=3.4, base=hor + 20, shade=0.55, a=0.95)
    peak_y = min(p[1] for p in pts)
    peak_x = [p[0] for p in pts if p[1] == peak_y][0]
    R.L(2)
    sea(sk, x0 - 300, x1 + 300, hor, 760, a=0.7, wa=0.22)
    sk.glow(rect(x0 - 400, hor + 2, x1 + 400, 700), a=0.22, dur=0.8)
    R.L(3)
    near = [(x0 - 300, 720)]
    for x in np.linspace(x0 - 300, x1 + 300, int(W / 300) + 4)[1:-1]:
        near.append((x, 690 + 50 * math.sin((x - x0) / 420.0 + 1.0) + rng.uniform(-24, 24)))
    near.append((x1 + 300, 700))
    NP = ridge(sk, near, OLIVE, 0.5, w=4.0, base=1200, shade=0.5)
    def near_y(x):
        return float(np.interp(x, NP[:, 0], NP[:, 1]))
    for k in range(int(W / 380)):
        tx = rng.uniform(x0, x1)
        if rng.random() < 0.6:
            cypress(sk, tx, near_y(tx) + 26, h=rng.uniform(90, 150), wa=0.5)
        else:
            olive(sk, tx, near_y(tx) + 30, h=rng.uniform(110, 150), f=rng.choice([-1, 1]), wa=0.45)
    R.L(4)
    def road(x):
        return 850 + 22 * math.sin((x - x0) / 520.0) + 10 * math.sin((x - x0) / 170.0 + 0.4)
    xs = np.linspace(x0 - 300, x1 + 300, 90)
    Rd = np.array([(x, road(x)) for x in xs])
    ground_poly = np.vstack([Rd - (0, 26), [(x1 + 300, 1200), (x0 - 300, 1200)]])
    sk.occ(ground_poly)
    pen(sk, Rd - (0, 26), 4.8)
    ln(sk, Rd + (0, 30), w=2.2, a=0.7)
    for x in np.arange(x0 - 200, x1 + 200, 80):
        x += rng.uniform(-30, 30)
        flick(sk, seg((x, road(x) + 4), (x + rng.uniform(18, 50), road(x) + 6)), w=1.2, a=0.45)
    tufts(sk, x0 - 200, x1 + 200, lambda x: road(x) - 26, n=W / 35, h=24, a=0.7)
    for _ in range(int(W / 40)):
        gx = rng.uniform(x0 - 100, x1 + 100)
        grass(sk, gx, rng.uniform(950, 1090), h=rng.uniform(34, 60), a=0.7, w=1.5)
    for k in range(int(W / 380)):
        rx = rng.uniform(x0, x1)
        rock(sk, rx, road(rx) + rng.uniform(90, 200), rng.uniform(40, 90), rng.uniform(22, 40), wa=0.35)
    wash(sk, ground_poly, UMBERW, 0.4)
    soft_band(sk, x0 - 300, x1 + 300, 930, 1200, DARK, 0.4, n=3, amp=14, seed=seed)
    wash(sk, np.vstack([Rd - (0, 24), (Rd + (0, 28))[::-1]]), OCHRE, 0.2, k=1)
    sk.glow(np.vstack([Rd - (0, 24), (Rd + (0, 28))[::-1]]), a=0.18, dur=0.8)
    an = {}
    an.update(par=par, depth={par['sky']: 0.0, par['far']: 0.12, par['sea']: 0.25, par['near']: 0.55, par['road']: 1.0},
              ground=road, road=[(x, road(x)) for x in np.linspace(x0, x1, 40)], peak=(peak_x, peak_y), sea=(x0 + W * 0.55, 680),
              horizon=hor, night=0.7, stars=st, bounds=(x0, x1, 0, 1080),
              glows=[])
    def dawn(k=1.0, L=layer):
        if k <= 0:
            return []
        return [('w', rect(x0 - 600, hor - 260 - 160 * k, x1 + 600, hor + 40), GLOW, 0.75 * k, L),
                ('w', rect(x0 - 600, hor - 200 * k, x1 + 600, hor + 20), OCHRE, 0.35 * k, L)]
    def twinkle(u, L=layer):
        out = []
        for i, (x, y) in enumerate(st[::5]):
            al = 0.5 + 0.5 * math.sin(u * 2.0 + i * 1.7)
            if al > 0.6:
                out.append(('s', seg((x - 5, y), (x + 5, y), 3), 1.0, 0.6 * al, L))
                out.append(('s', seg((x, y - 5), (x, y + 5), 3), 1.0, 0.6 * al, L))
        return out
    an['dyn'] = {'dawn': dawn, 'sea': lambda u, L=layer + 2: sea_ripples(x0 - 300, x1 + 300, hor, 700, u, L, a=0.3),
                 'wind': _wind_fn(x0, W, road, layer), 'stars_twinkle': twinkle}
    return R.finish(an)


# =================================================================== S6 Hecate's cave


def set_cave(sk, variant='night', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
             seed=61):
    """S6 Hecate's cave: a cave mouth in a rocky, ledged hillside under the night sky with a thin moon. Night ~0.72.
    variants: 'night' (default, wide), 'close' (the mouth larger, for busts and the two flames meeting)
    anchors: mouth (floor point at the cave mouth, where Hecate stands), inside (a point in the dark inside), path
             [(x, y)] leading out to the right, torch (suggested torch flame point), moon, ground, glows, dyn: wind(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    close = variant == 'close'
    sc = 1.5 if close else 1.0
    mx = x0 + W * (0.4 if not close else 0.42)
    my = 850 if not close else 1010
    R.L(0)
    stars(sk, x0 - 100, x1 + 100, 20, 520, n=int(W / 30), seed=seed)
    moon = (x0 + W * 0.84, 160)
    cres = crescent(moon[0], moon[1], 46)
    sk.occ(cres)
    ln(sk, np.vstack([cres, cres[:1]]), w=2.0)
    wash(sk, cres, OCHRE, 0.3)
    sk.glow(ellpoly(moon[0], moon[1], 90, 90, 20), a=0.45)
    if not close:
        ridge(sk, [(x0 + W * 0.45, 700), (x0 + W * 0.66, 560), (x0 + W * 0.82, 610), (x1 + 100, 530)], DARK, 0.3, w=2.8, base=1200, shade=0.3, a=0.8)
    R.L(1)
    # the hillside: a rock mass rising to the left, in ledges
    if close:
        hill = [(x0 - 100, -50), (x0 + W * 0.3, 40), (x0 + W * 0.62, 260), (x0 + W * 0.8, 520), (x1 + 100, 720)]
    else:
        hill = [(x0 - 100, 180), (x0 + W * 0.15, 240), (x0 + W * 0.33, 330), (x0 + W * 0.52, 450), (x0 + W * 0.7, 640), (x1 + 100, 790)]
    H_ = ridge(sk, hill, STONE, 0.38, w=5.0, base=1300, shade=0.6)
    def top_y(x):
        return float(np.interp(x, H_[:, 0], H_[:, 1]))
    mw, mh = 210 * sc, 320 * sc
    rockface(sk, lambda x, y: y > top_y(x) + 40 and y < my + 40, x0 - 60, x1 + 60, top_y(x1) * 0 + min(H_[:, 1]) + 60, my + 40,
             cell=175 * sc, a=0.7, seed=seed, avoid=lambda x, y: ((x - mx) / (mw * 1.15)) ** 2 + ((y - my + mh * 0.45) / (mh * 0.75)) ** 2 < 1)
    # a few bushes clinging to the ledges
    for k in range(7):
        bx = rng.uniform(x0, x1)
        by = top_y(bx) + rng.uniform(10, 60)
        for j in range(7):
            ang = -math.pi / 2 + rng.uniform(-1.1, 1.1)
            L = rng.uniform(18, 40)
            flick(sk, quad((bx, by), (bx + math.cos(ang) * L * 0.5, by + math.sin(ang) * L * 0.6), (bx + math.cos(ang) * L, by + math.sin(ang) * L)), w=1.3, a=0.7)
    # the cave mouth
    R.L(2)
    mouth = smooth((mx - mw, my), (mx - mw * 1.08, my - mh * 0.5), (mx - mw * 0.6, my - mh * 0.93), (mx + mw * 0.05, my - mh),
                   (mx + mw * 0.72, my - mh * 0.82), (mx + mw * 1.06, my - mh * 0.36), (mx + mw, my))
    inner = np.vstack([mouth, [(mx + mw, my + 10), (mx - mw, my + 10)]])
    sk.occ(inner)
    # the overhanging brow of rock above the opening
    brow = smooth((mx - mw * 1.35, my - mh * 0.75), (mx - mw * 0.8, my - mh * 1.18), (mx + mw * 0.2, my - mh * 1.22),
                  (mx + mw * 1.0, my - mh * 1.0), (mx + mw * 1.45, my - mh * 0.55))
    pen(sk, brow, 3.6, 0.9)
    hatch_lines(sk, np.vstack([brow, (brow + (0, 26 * sc))[::-1]]), ang=15, sp=6, w=1.1, a=0.5, total=0.2)
    for d in (-1, 1):
        flick(sk, quad((mx + d * mw * 1.0, my - mh * 0.35), (mx + d * mw * 1.25, my - mh * 0.15), (mx + d * mw * 1.3, my)), w=1.8, a=0.8)
    R.L(3)
    sk.occ(inner)
    pen(sk, mouth, 5.6)
    wash(sk, inner, DARK, 0.85, k=1)
    wash(sk, np.vstack([mouth[len(mouth) // 5: -len(mouth) // 5], [(mx + mw * 0.5, my + 10), (mx - mw * 0.5, my + 10)]]), DARK, 0.6, k=2)
    sk.inkfill(ellpoly(mx + mw * 0.1, my - mh * 0.45, mw * 0.5, mh * 0.36, 20), a=0.45, dur=1.2)
    R.L(4)
    # ground, path, shrubs
    def ground(x):
        return my + 20 + 0.07 * (x - mx) + 10 * math.sin((x - x0) / 200.0)
    G = np.array([(x, ground(x)) for x in np.linspace(x0 - 100, x1 + 100, 40)])
    gp = np.vstack([G, [(x1 + 100, 1300), (x0 - 100, 1300)]])
    sk.occ(gp)
    pen(sk, G, 3.8)
    path = smooth((mx, my + 26), (mx + 300 * sc, my + 70), (mx + 650 * sc, my + 140), (x1 + 100, 1120))
    ln(sk, path, w=2.0, a=0.7)
    ln(sk, path + (70, 30), w=1.6, a=0.55)
    tufts(sk, x0 - 50, x1 + 50, ground, n=W / 35, h=22, a=0.65)
    for _ in range(int(W / 60)):
        gx = rng.uniform(x0 - 50, x1 + 50)
        gy_ = ground(gx) + 50
        if gy_ < 1080:
            grass(sk, gx, rng.uniform(gy_, 1100), h=rng.uniform(26, 48), a=0.7, w=1.4)
    for k in range(3):
        rx = rng.uniform(x0, x1)
        if abs(rx - mx) < mw * 1.6:
            continue
        rock(sk, rx, ground(rx) + rng.uniform(60, 160), rng.uniform(50, 90), rng.uniform(26, 44), wa=0.35)
    wash(sk, gp, UMBERW, 0.42)
    an.update(mouth=(mx, my + 20), inside=(mx, my - mh * 0.3), path=[tuple(p) for p in path[::4]], torch=(mx + 70 * sc, my - 200 * sc),
              moon=moon, ground=ground, night=0.72, glows=[(mx + 70 * sc, my - 200 * sc, 300 * sc)], bounds=(x0, x1, 0, 1080))
    an['dyn'] = {'wind': _wind_fn(x0, W, ground, layer, h=36)}
    return R.finish(an)


# =================================================================== S7 the Sun's sky
def set_sun_sky(sk, variant='high', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
                seed=71):
    """S7 the Sun's sky: high bright air, long ray lines from the sun, the edges of a cloud floor, the ground far below
    seen through a gap (coast, fields). Day.
    variants: 'high' (the chariot on the cloud floor), 'low' (looking up from the ground: the chariot high on its course,
              hills along the bottom - for the low-angle tilt up)
    anchors: sun (centre), chariot (where the chariot stands/runs on the cloud floor), cloud_floor y, ground,
             dyn: rays(u, k) (a slow shimmer), light(k) (ochre warmth, fade to 0 as the Sun leaves)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    low = variant == 'low'
    an = {}
    sun = (x0 + W * 0.78, 190 if not low else 220)
    R.L(0)
    soft_band(sk, x0 - 200, x1 + 200, -200, 1100, OCHRE, 0.16, n=2, amp=30, seed=seed)
    # rays: long thin lines across the whole sky
    for i in range(34):
        ang = math.radians(100 + i * (230 / 34.0) + rng.uniform(-2, 2))
        r0 = 120
        r1 = 2600
        P = np.array([(sun[0] + math.cos(ang) * r0, sun[1] + math.sin(ang) * r0), (sun[0] + math.cos(ang) * r1, sun[1] + math.sin(ang) * r1)])
        P = seg(P[0], P[1], 40)
        ln(sk, P, w=1.1 if i % 3 else 1.6, a=0.32 if i % 3 else 0.45, wob=0.3, speed=9000)
    sk.occ(ellpoly(sun[0], sun[1], 92, 92, 40))
    pen(sk, ell(sun[0], sun[1], 92, 92), 3.4)
    ln(sk, ell(sun[0], sun[1], 74, 74), w=1.6, a=0.7)
    for i in range(16):
        ang = 2 * math.pi * i / 16
        flick(sk, seg((sun[0] + math.cos(ang) * 100, sun[1] + math.sin(ang) * 100), (sun[0] + math.cos(ang) * 124, sun[1] + math.sin(ang) * 124)), w=2.0, a=0.85)
    wash(sk, ellpoly(sun[0], sun[1], 92, 92, 40), GOLDW, 0.6)
    for k, (r_, a_) in enumerate([(560, 0.04), (470, 0.045), (390, 0.05), (320, 0.055), (250, 0.06), (180, 0.07)]):
        wash(sk, ellpoly(sun[0], sun[1], r_, r_ * 0.92, 40), OCHRE, a_, k=k + 1)
    R.L(1)
    if low:
        hills = [(x0 - 200, 900), (x0 + W * 0.2, 820), (x0 + W * 0.45, 870), (x0 + W * 0.7, 800), (x1 + 200, 880)]
        ridge(sk, hills, OLIVE, 0.34, w=4.0, base=1200, shade=0.45)
        cloud(sk, x0 + W * 0.2, 300, 1.2, a=0.6, wa=0.12)
        cloud(sk, x0 + W * 0.5, 520, 1.0, a=0.6, wa=0.12)
        an.update(chariot=(x0 + W * 0.45, 360), cloud_floor=None, ground=lambda x: 960.0)
    else:
        # the world far below, seen through a gap in the cloud floor
        gap = (x0 + W * 0.2, x0 + W * 0.62)
        far_y = 900
        pen(sk, smooth((gap[0] - 50, far_y + 10), (gap[0] + 160, far_y - 6), (gap[1] - 120, far_y + 4), (gap[1] + 40, far_y - 4)), 1.8, 0.7)
        for k in range(6):
            yy = far_y + 18 + k * 16
            flick(sk, seg((gap[0] + rng.uniform(0, 80), yy), (gap[1] - rng.uniform(0, 80), yy + rng.uniform(-3, 3))), w=1.0, a=0.35)
        for k in range(8):
            fx = rng.uniform(gap[0] + 40, gap[1] - 40)
            flick(sk, poly((fx, far_y + 20), (fx + 30, far_y + 26), (fx + 24, far_y + 40)), w=1.0, a=0.4)
        wash(sk, rect(gap[0] - 50, far_y - 6, gap[1] + 50, 1100), OLIVE, 0.22)
        R.L(2)
        cloud(sk, x0 + W * 0.12, 260, 0.8, a=0.5)
        cloud(sk, x0 + W * 0.42, 140, 0.6, a=0.5)
        cloud_bank(sk, x0 - 100, gap[0] + 60, 770, h=260, seed=seed, under=0.1, rows=2, L0=layer + 2)
        cloud_bank(sk, gap[1] - 60, x1 + 100, 760, h=260, seed=seed + 1, under=0.1, rows=2, L0=layer + 2)
        cloud_bank(sk, gap[0] - 100, gap[1] + 100, 1010, h=200, seed=seed + 2, under=0.08, rows=1, L0=layer + 4)
        an.update(chariot=(x0 + W * 0.78, 800), cloud_floor=800, ground=lambda x: 800.0)
    an.update(sun=sun, bounds=(x0, x1, 0, 1080), night=0.0)
    an['dyn'] = {'rays': lambda u, k=1.0, L=layer + 5: rays_items(sun[0], sun[1], 140, 520, u, n=30, k=k, L=L, a=0.4, w=1.3),
                 'light': lambda k=1.0, L=layer + 5: ([('w', ellpoly(sun[0], sun[1], 900, 800, 40), OCHRE, 0.25 * k, L)] if k > 0 else [])}
    return R.finish(an)


def _envelope(circ, y_base, k=0.62, n=None):
    xa = min(c[0] - c[2] for c in circ)
    xb = max(c[0] + c[2] for c in circ)
    xs = np.linspace(xa + 1, xb - 1, n or max(40, int((xb - xa) / 6)))
    T = []
    for xx in xs:
        ys = [cy - math.sqrt(max(0.0, r * r - (xx - cx) ** 2)) * k for (cx, cy, r) in circ if abs(xx - cx) < r]
        T.append((xx, min(ys) if ys else y_base))
    T = np.array(T)
    T[:, 1] = np.minimum(T[:, 1], y_base)
    return T


def rockface(sk, inside, x0, x1, y0, y1, cell=150, a=0.8, seed=0, avoid=None):
    """a natural rock face: lumpy boulder outlines (strong upper-left contour, broken lower-right), cracks, hatched shade.
    inside(x, y) -> bool limits it to the hill; avoid(x, y) -> bool keeps an area clear"""
    rng = np.random.default_rng(seed)
    y = y0
    row = 0
    while y < y1:
        x = x0 + (cell * 0.5 if row % 2 else 0) + rng.uniform(-30, 30)
        while x < x1:
            cx, cy = x + rng.uniform(-cell * 0.2, cell * 0.2), y + rng.uniform(-cell * 0.15, cell * 0.15)
            if inside(cx, cy) and not (avoid and avoid(cx, cy)):
                rx, ry = cell * rng.uniform(0.38, 0.6), cell * rng.uniform(0.25, 0.4)
                m = 10
                pts = []
                for i in range(m):
                    t = math.pi * 0.95 + 2 * math.pi * i / m
                    rr = 1 + rng.uniform(-0.18, 0.12)
                    pts.append((cx + math.cos(t) * rx * rr, cy + math.sin(t) * ry * rr))
                Q = smooth(*(pts + pts[:2]), n=5)
                n_ = len(Q)
                ln(sk, Q[: int(n_ * 0.55)], w=2.0, a=a, wob=0.8)
                if rng.random() < 0.6:
                    ln(sk, Q[int(n_ * 0.62): int(n_ * 0.85)], w=1.4, a=a * 0.7, wob=0.8)
                lo = Q[int(n_ * 0.5): int(n_ * 0.95)]
                if len(lo) > 3:
                    hatch_lines(sk, np.vstack([lo, [(cx, cy)]]), ang=rng.uniform(55, 75), sp=6, w=1.0, a=0.42, total=0.08)
                if rng.random() < 0.5:
                    flick(sk, poly((cx - rx * 0.2, cy - ry * 0.6), (cx - rx * 0.05, cy - ry * 0.1), (cx + rx * 0.1, cy + ry * 0.2)), w=1.2, a=0.55)
            x += cell * rng.uniform(0.85, 1.15)
        y += cell * 0.62
        row += 1


def crescent(cx, cy, r, phase=0.42, n=24):
    """a thin crescent moon polygon (lit side left)"""
    ic = (cx + r * phase, cy - r * 0.08)
    ir = r * 0.92
    def inside(t):
        x, y = cx + r * math.cos(t), cy + r * math.sin(t)
        return (x - ic[0]) ** 2 + (y - ic[1]) ** 2 < ir * ir
    ts = np.linspace(0, 2 * math.pi, 721)
    out = [t for t in ts if not inside(t)]
    # the outer arc is the contiguous run around pi
    t0, t1 = min(out, key=lambda t: abs(t - math.pi * 0.35)), max(out, key=lambda t: -abs(t - math.pi * 1.65))
    A = arc(cx, cy, r, r, math.degrees(t0), math.degrees(t1), n)
    pa, pb = A[0], A[-1]
    ia = math.degrees(math.atan2(pa[1] - ic[1], pa[0] - ic[0]))
    ib = math.degrees(math.atan2(pb[1] - ic[1], pb[0] - ic[0]))
    if ib < ia:
        ib += 360
    B = arc(ic[0], ic[1], ir, ir, ib, ia, n) if False else arc(ic[0], ic[1], ir, ir, ib, ia - 0.0001 if ia < ib else ia, n)
    return np.vstack([A, B])


def house_block(sk, x, y, w, h, roof='flat', a=0.9, wa=0.3, door=True, win=True, col=STONE):
    """a small Greek house seen from the front: walls, a flat roof with a parapet or a low tiled gable, door, window"""
    B = rect(x - w / 2, y - h, x + w / 2, y)
    sk.occ(B)
    ln(sk, np.vstack([B, B[:1]]), w=2.0, a=a)
    if roof == 'tile':
        rf = np.array([(x - w / 2 - 8, y - h), (x, y - h - h * 0.35), (x + w / 2 + 8, y - h)])
        sk.occ(rf)
        ln(sk, rf, w=2.0, a=a)
        wash(sk, rf, TERRA, 0.4)
    else:
        ln(sk, seg((x - w / 2 - 4, y - h - 6), (x + w / 2 + 4, y - h - 6)), w=1.6, a=a)
    if door:
        dw = w * 0.14
        ln(sk, poly((x - dw, y), (x - dw, y - h * 0.55), (x + dw, y - h * 0.55), (x + dw, y)), w=1.5, a=a)
        wash(sk, rect(x - dw, y - h * 0.55, x + dw, y), DARK, 0.45)
    if win and w > 50:
        wx = x + w * 0.28
        flick(sk, np.vstack([rect(wx - 6, y - h * 0.8, wx + 6, y - h * 0.62), rect(wx - 6, y - h * 0.8, wx + 6, y - h * 0.62)[:1]]), w=1.3, a=a)
    wash(sk, B, col, wa)


def town(sk, x0, x1, base, n=14, s=1.0, seed=0, a=0.85, rows=3, step=None):
    """a town of small houses: back rows first, each row on the next layer up so the front houses hide the back ones;
    houses in a row do not overlap. base = the front row's ground y; step = y rise per row back"""
    rng = np.random.default_rng(seed)
    L0 = sk.layer
    step = step if step is not None else 40 * s
    for r in range(rows):
        sk.on(L0 + r)
        yb = base - (rows - 1 - r) * step
        x = x0 + rng.uniform(0, 60 * s) + (r % 2) * 40 * s
        while x < x1:
            w = rng.uniform(62, 108) * s
            h = rng.uniform(42, 70) * s
            if rng.random() < 0.82:
                house_block(sk, x + w / 2, yb + rng.uniform(-5, 5), w, h, roof='tile' if rng.random() < 0.55 else 'flat', a=a, wa=0.32,
                            win=rng.random() < 0.6)
            elif rng.random() < 0.7:
                cypress(sk, x + w / 2, yb, h=h * 1.9, wa=0.45)
            x += w + rng.uniform(4, 40) * s
    sk.on(L0)


def set_well(sk, variant='day', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False, seed=81):
    """S8 the Maiden Well at Eleusis: a round stone well-head with a rope frame, a great olive giving shade, a path
    coming down from the town, the bay and hills beyond. Day. World x0..x0+width, y 0..1080.
    anchors: well (rim centre), well_side (where a girl stands to draw water), seat (top of the stone where the old woman
             sits in the olive's shade), seat_feet, path [(x, y)] from the far town down to the well, path_in (where the girls
             enter, right), town, ground, dyn: leaves(u) (a slow shimmer in the olive), wind(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    hor = 520
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, 0, hor, SKYW, 0.4)
    cloud(sk, x0 + W * 0.55, 140, 0.9, a=0.5)
    cloud(sk, x0 + W * 0.85, 220, 0.7, a=0.5)
    # the bay runs the whole width behind the hills: the land in front (occluding) gives it its coastline, so it never
    # ends in a hard edge in the open
    sea(sk, x0 - 200, x1 + 200, hor, 668, a=0.55, wa=0.26)
    ridge(sk, [(x0 - 200, 506), (x0 + W * 0.2, 494), (x0 + W * 0.5, 540), (x0 + W * 0.7, 470), (x0 + W * 0.9, 500),
               (x1 + 200, 480)], STONE, 0.24, w=2.4, base=hor + 6, shade=0.2, a=0.7)
    R.L(1)
    # the town on its hill (right, far)
    hill = [(x0 + W * 0.28, 700), (x0 + W * 0.42, 632), (x0 + W * 0.55, 560), (x0 + W * 0.68, 470), (x0 + W * 0.8, 462),
            (x0 + W * 0.92, 520), (x1 + 200, 600)]       # rising from behind the meadow's edge, not from the open grass
    ridge(sk, hill, OLIVE, 0.28, w=3.0, base=720, shade=0.35)
    town(sk, x0 + W * 0.6, x0 + W * 0.95, 560, n=12, s=0.6, seed=seed)
    ridge(sk, [(x0 - 200, 520), (x0 + W * 0.1, 470), (x0 + W * 0.3, 540), (x0 + W * 0.45, 600)], OLIVE, 0.3, w=3.2, base=700, shade=0.4)
    R.L(2)
    def ground(x):
        return 905 + 14 * math.sin((x - x0) / 380.0)
    G = smooth(*[(x, 640 + 20 * math.sin((x - x0) / 300.0)) for x in np.linspace(x0 - 200, x1 + 200, 10)])
    gp = np.vstack([G, [(x1 + 200, 1300), (x0 - 200, 1300)]])
    sk.occ(gp)
    pen(sk, G, 3.4)
    # the path down from the town to the well
    path = smooth((x0 + W * 0.74, 600), (x0 + W * 0.7, 680), (x0 + W * 0.8, 780), (x0 + W * 0.66, 880), (x0 + W * 0.56, 940), (x0 + W * 0.48, 1100))
    pl = path - (40, 0)
    pr = path + np.stack([np.linspace(6, 70, len(path)), np.zeros(len(path))], 1)
    ln(sk, pl, w=2.0, a=0.7)
    ln(sk, pr, w=2.0, a=0.7)
    for k in range(14):
        i = int(rng.integers(5, len(path) - 2))
        flick(sk, seg(path[i] + (rng.uniform(-10, 20), 0), path[i] + (rng.uniform(20, 40), 2)), w=1.1, a=0.4)
    wash(sk, gp, SAGE, 0.24)
    soft_band(sk, x0 - 200, x1 + 200, 800, 1300, OCHRE, 0.2, n=3, amp=16, seed=seed)
    wash(sk, np.vstack([pl, pr[::-1]]), OCHRE, 0.25, k=4)
    for _ in range(int(W / 40)):
        gx = rng.uniform(x0 - 100, x1 + 100)
        gy = rng.uniform(680, 1090)
        grass(sk, gx, gy, h=10 + (gy - 640) * 0.08, a=0.6, w=1.0 + (gy - 640) / 400)
    # the olive (left) and its shade
    R.L(3)
    ox, oy = x0 + W * 0.2, 900
    wash(sk, ellpoly(ox + 40, oy + 20, 330, 60, 24), UMBERW, 0.3)
    olive(sk, ox, oy, h=640, f=1, wa=0.45)
    seat_x = ox + 150
    st = rect(seat_x - 70, oy - 64, seat_x + 70, oy + 6)
    sk.occ(st)
    pen(sk, poly((seat_x - 70, oy + 6), (seat_x - 72, oy - 60), (seat_x - 40, oy - 68), (seat_x + 60, oy - 66), (seat_x + 72, oy - 56), (seat_x + 70, oy + 6)), 2.6)
    hatch_lines(sk, rect(seat_x + 30, oy - 60, seat_x + 70, oy + 4), ang=75, sp=6, w=1.0, a=0.45, total=0.1)
    wash(sk, st, STONE, 0.4)
    # the well-head with its rope frame
    R.L(4)
    wx, wy = x0 + W * 0.5, 930
    wr, wh = 150, 140
    top_y = wy - wh
    body = np.vstack([arc(wx, top_y, wr, wr * 0.26, 180, 360, 30)[::-1][::-1], arc(wx, wy, wr, wr * 0.26, 0, 180, 30)])
    shape = np.vstack([seg((wx - wr, top_y), (wx - wr, wy)), arc(wx, wy, wr, wr * 0.26, 180, 0, 30)[::-1] if False else arc(wx, wy, wr, wr * 0.26, 180, 0, 30), seg((wx + wr, wy), (wx + wr, top_y)), arc(wx, top_y, wr, wr * 0.26, 0, -180, 30)])
    sk.occ(shape)
    pen(sk, seg((wx - wr, top_y), (wx - wr, wy)), 3.0)
    pen(sk, seg((wx + wr, top_y), (wx + wr, wy)), 3.0)
    pen(sk, arc(wx, wy, wr, wr * 0.26, 180, 0, 30)[::-1], 3.0)
    pen(sk, ell(wx, top_y, wr, wr * 0.26), 3.0)
    ln(sk, ell(wx, top_y + 4, wr * 0.8, wr * 0.19, over=0), w=1.8)
    for k, yy in enumerate(np.linspace(top_y + 40, wy - 10, 3)):
        P = arc(wx, yy, wr, wr * 0.26, 180, 0, 30)[::-1]
        ln(sk, P, w=1.3, a=0.6)
        for j in range(6):
            t = (j + 0.5 * (k % 2)) / 6
            ang = math.pi * (1 - t)
            bx = wx + math.cos(ang) * wr
            by = yy + math.sin(ang) * wr * 0.26
            flick(sk, seg((bx, by), (bx, by - 44)), w=1.2, a=0.5)
    hatch_lines(sk, np.array([(wx + wr * 0.5, top_y + 20), (wx + wr, top_y), (wx + wr, wy), (wx + wr * 0.5, wy + 30)]), ang=80, sp=6, w=1.0, a=0.45, total=0.15)
    inner = ellpoly(wx, top_y + 4, wr * 0.8, wr * 0.19, 30)
    wash(sk, shape, STONE, 0.42)
    wash(sk, inner, DARK, 0.7, k=1)
    # rope frame: two posts, a cross-beam, a wheel, the rope and a jar. Posts, beam and wheel are solid (occluding):
    # the hills and the town's slope pass behind them, never through them
    beam = rect(wx - wr + 2, top_y - 236, wx + wr - 2, top_y - 218)
    for d in (-1, 1):
        px = wx + d * (wr - 20)
        post = seg((px, top_y + 12), (px + d * 6, top_y - 230))
        sk.occ(strip(post, 9))
        pen(sk, post, 3.0)
        wash(sk, strip(post, 9), UMBERW, 0.35)
    sk.occ(beam)
    sk.occ(ellpoly(wx, top_y - 206, 22, 22, 20))
    pen(sk, seg((wx - wr + 4, top_y - 226), (wx + wr - 4, top_y - 226)), 3.0)
    ln(sk, seg((wx - wr + 4, top_y - 236), (wx + wr - 4, top_y - 236)), w=1.6, a=0.8)
    ln(sk, seg((wx - wr + 4, top_y - 218), (wx + wr - 4, top_y - 218)), w=1.6, a=0.8)
    ln(sk, ell(wx, top_y - 206, 22, 22, over=0), w=2.0)
    ln(sk, seg((wx + 20, top_y - 206), (wx + 20, top_y - 40)), w=1.4)
    ln(sk, seg((wx - 20, top_y - 206), (wx - 34, top_y + 10)), w=1.4, a=0.8)
    wash(sk, beam, UMBERW, 0.4)
    # a water jar set down beside it
    jx = wx + wr + 60
    jar = np.vstack([smooth((jx - 14, wy + 10), (jx - 38, wy - 30), (jx - 30, wy - 70), (jx - 12, wy - 86)),
                     smooth((jx + 12, wy - 86), (jx + 30, wy - 70), (jx + 38, wy - 30), (jx + 14, wy + 10))])
    sk.occ(jar)
    ln(sk, np.vstack([jar, jar[:1]]), w=2.2)
    ln(sk, arc(jx + 40, wy - 60, 14, 18, 270, 450, 10), w=1.6)
    wash(sk, jar, TERRA, 0.5)
    pathpts = [tuple(p) for p in path[::max(1, len(path) // 10)]]
    an.update(well=(wx, top_y), well_side=(wx + wr + 130, ground(wx + wr + 130)), seat=(seat_x, oy - 66), seat_feet=(seat_x + 80, oy + 10),
              path=pathpts, path_in=(x1 + 80, ground(x1)), town=(x0 + W * 0.78, 520), jar=(jx, wy), ground=ground,
              bounds=(x0, x1, 0, 1080))
    def leaves(u, L=layer + 5, a=0.5):
        out = []
        r_ = np.random.default_rng(9)
        for i in range(24):
            px = ox + r_.uniform(-260, 280)
            py = oy - r_.uniform(300, 620)
            ang = -0.6 + 0.35 * math.sin(u * 1.6 + i)
            out.append(('s', np.array([(px, py), (px + 12 * math.cos(ang), py + 12 * math.sin(ang))]), 1.2, a, L))
        return out
    an['dyn'] = {'leaves': leaves, 'wind': _wind_fn(x0, W, ground, layer)}
    return R.finish(an)


def klismos(sk, x, y, s=1.0, f=1, a=1.0, col=UMBERW, wa=0.5):
    """a klismos chair in profile standing on y, the sitter facing +x*f: sabre legs, a curved back with a broad
    top rail; returns {'seat', 'feet'}"""
    sh = 108 * s
    sx0, sx1 = x - f * 52 * s, x + f * 56 * s
    seat = np.array([(sx0, y - sh - 10 * s), (sx1, y - sh - 12 * s), (sx1, y - sh + 4 * s), (sx0, y - sh + 4 * s)])
    sk.occ(seat)
    pen(sk, poly(seat[0], seat[1], seat[2], seat[3], seat[0]), 2.6, a)
    fl = smooth((sx1 - f * 6 * s, y - sh + 4 * s), (sx1 + f * 6 * s, y - sh * 0.5), (sx1 + f * 30 * s, y))
    bl = smooth((sx0 + f * 6 * s, y - sh + 4 * s), (sx0 - f * 6 * s, y - sh * 0.5), (sx0 - f * 30 * s, y))
    for L in (fl, bl):
        sk.occ(strip(L, 9 * s))
        pen(sk, L + (f * 4 * s, 0), 2.4, a)
        pen(sk, L - (f * 4 * s, 0), 2.4, a)
        wash(sk, strip(L, 9 * s), col, wa)
    back = smooth((sx0 + f * 2 * s, y - sh - 10 * s), (sx0 - f * 8 * s, y - sh - 60 * s), (sx0 - f * 26 * s, y - sh - 104 * s))
    sk.occ(strip(back, 9 * s))
    pen(sk, back + (f * 4 * s, 0), 2.4, a)
    pen(sk, back - (f * 4 * s, 0), 2.4, a)
    rail = smooth((sx0 - f * 4 * s, y - sh - 86 * s), (sx0 - f * 24 * s, y - sh - 110 * s), (sx0 - f * 44 * s, y - sh - 112 * s))
    sk.occ(strip(rail, 18 * s))
    ln(sk, np.vstack([strip(rail, 18 * s), strip(rail, 18 * s)[:1]]), w=2.2, a=a)
    wash(sk, strip(back, 9 * s), col, wa)
    wash(sk, strip(rail, 18 * s), col, wa)
    wash(sk, seat, col, wa)
    wash(sk, np.array([(sx0 + f * 4 * s, y - sh - 16 * s), (sx1 - f * 4 * s, y - sh - 18 * s), (sx1 - f * 4 * s, y - sh - 8 * s), (sx0 + f * 4 * s, y - sh - 6 * s)]), WINE, 0.45)
    return {'seat': (x, y - sh - 12 * s), 'feet': (x + f * 70 * s, y)}


def stool(sk, x, y, s=1.0, fleece=True, a=1.0):
    """a low jointed stool with a fleece thrown over it; returns the seat point"""
    h = 62 * s
    top = rect(x - 52 * s, y - h, x + 52 * s, y - h + 10 * s)
    sk.occ(top)
    pen(sk, poly(top[0], top[1], top[2], top[3], top[0]), 2.4, a)
    for d in (-1, 1):
        pen(sk, seg((x + d * 44 * s, y - h + 10 * s), (x - d * 40 * s, y)), 2.4, a)
    if fleece:
        fl = []
        n = 9
        for i in range(n + 1):
            t = i / n
            xx = x - 62 * s + 124 * s * t
            fl.append((xx, y - h - 6 * s - 6 * s * math.sin(math.pi * t)))
        lo = [(x + 66 * s, y - h + 30 * s), (x - 66 * s, y - h + 30 * s)]
        fp = np.vstack([fl, lo])
        sk.occ(fp)
        top_ = smooth(*fl)
        ln(sk, top_, w=2.0, a=a)
        bot = np.array([(x - 66 * s + 132 * s * i / 12, y - h + 24 * s + (5 * s if i % 2 else -2 * s)) for i in range(13)])
        ln(sk, bot, w=1.8, a=a)
        ln(sk, seg(fl[0], (x - 66 * s, y - h + 24 * s)), w=1.8, a=a)
        ln(sk, seg(fl[-1], (x + 66 * s, y - h + 24 * s)), w=1.8, a=a)
        for k in range(10):
            cx = x + sk.rng.uniform(-50, 50) * s
            cy = y - h + sk.rng.uniform(-2, 18) * s
            flick(sk, arc(cx, cy, 5 * s, 4 * s, 180, 400, 8), w=1.1, a=0.6)
        wash(sk, fp, CREAMW, 0.6)
    wash(sk, top, UMBERW, 0.4)
    return (x, y - h - 8 * s)


def loom(sk, x, y, s=1.0, a=0.9):
    """an upright warp-weighted loom against the wall, standing on y"""
    h = 380 * s
    w2 = 120 * s
    for d in (-1, 1):
        pen(sk, seg((x + d * w2, y), (x + d * w2 * 0.92, y - h)), 2.8, a)
    pen(sk, seg((x - w2 * 1.1, y - h + 20 * s), (x + w2 * 1.1, y - h + 20 * s)), 3.2, a)
    ln(sk, seg((x - w2, y - h * 0.4), (x + w2, y - h * 0.4)), w=2.0, a=a)
    for k in range(13):
        xx = x - w2 * 0.85 + k * w2 * 1.7 / 12
        flick(sk, seg((xx, y - h + 26 * s), (xx, y - h * 0.2)), w=0.9, a=0.55)
        sk.inkfill(ellpoly(xx, y - h * 0.2 + 8 * s, 5 * s, 7 * s, 8), a=0.7, dur=0.2)
    cloth = rect(x - w2 * 0.85, y - h + 26 * s, x + w2 * 0.85, y - h * 0.62)
    wash(sk, cloth, WINE, 0.4)
    for k in range(4):
        yy = y - h + 40 * s + k * 18 * s
        flick(sk, seg((x - w2 * 0.85, yy), (x + w2 * 0.85, yy)), w=1.0, a=0.45)


def amphora(sk, x, y, s=1.0, a=1.0, col=TERRA):
    """an amphora on a ring stand standing on y"""
    h = 150 * s
    L = smooth((x - 10 * s, y), (x - 40 * s, y - h * 0.35), (x - 36 * s, y - h * 0.72), (x - 12 * s, y - h * 0.86), (x - 12 * s, y - h))
    Rr = L * np.array([-1, 1]) + (2 * x, 0)
    body = np.vstack([L, Rr[::-1]])
    sk.occ(body)
    pen(sk, L, 2.4, a)
    pen(sk, Rr, 2.4, a)
    ln(sk, seg((x - 16 * s, y - h), (x + 16 * s, y - h)), w=2.0, a=a)
    for d in (-1, 1):
        ln(sk, quad((x + d * 12 * s, y - h * 0.9), (x + d * 34 * s, y - h * 0.92), (x + d * 30 * s, y - h * 0.72)), w=1.8, a=a)
    flick(sk, seg((x - 34 * s, y - h * 0.45), (x + 34 * s, y - h * 0.45)), w=1.2, a=0.6)
    wash(sk, body, col, 0.5)


def set_house(sk, variant='day', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
              seed=91, lamps=True):
    """S9 the house of Celeus: the hearth room seen from the front. Back wall with a painted dado, ceiling beams, a
    doorway at the right, a loom, a lamp niche, an amphora; a wooden pillar left of centre; the round hearth in the floor;
    a klismos chair by the pillar and a low stool with a fleece.
    variants: 'day' (light from the door), 'night' (night 0.7, the hearth and the lamp lit; set lamps=False to light them
              yourself), 'table' (a wooden table top seen from above, for the kykeon close: anchor 'bowl')
    anchors: hearth (centre), fire (flame base), pillar (foot), chair (klismos seat), chair_feet, stool (seat with fleece),
             stool_feet, door (threshold centre), doorway (opening centre), cradle (floor spot), lamp, floor y, ground,
             dyn: fire(u, k=1) (k 0.15 = embers), smoke(u), rays(u, k, cx, cy) (light filling the room)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    night = variant == 'night'
    if variant == 'table':
        R.L(0)
        top = rect(x0 - 100, -100, x1 + 100, 1200)
        for k in range(9):
            y = -100 + k * 150
            pen(sk, smooth(*[(x, y + rng.uniform(-3, 3)) for x in np.linspace(x0 - 100, x1 + 100, 6)]), 2.4, 0.8)
            for j in range(6):
                gx = rng.uniform(x0, x1)
                flick(sk, smooth((gx, y + 40 + rng.uniform(0, 60)), (gx + 120, y + 46 + rng.uniform(0, 60)), (gx + 260, y + 40 + rng.uniform(0, 60))), w=1.0, a=0.35)
        wash(sk, top, UMBERW, 0.36)
        wash(sk, top, OCHRE, 0.2)
        an.update(bowl=(x0 + W * 0.5, 540), ground=lambda x: 1080.0, bounds=(x0, x1, 0, 1080), night=0.0)
        return R.finish(an)
    floor = 770
    R.L(0)
    # back wall, dado, beams
    wall = rect(x0 - 100, 0, x1 + 100, floor)
    pen(sk, seg((x0 - 100, floor), (x1 + 100, floor)), 4.0)
    pen(sk, seg((x0 - 100, 118), (x1 + 100, 118)), 3.2)
    for bx in np.arange(x0 + 60, x1, 230):
        sk.occ(ellpoly(bx, 96, 26, 24, 16))
        ln(sk, ell(bx, 96, 26, 24), w=2.2)
        flick(sk, arc(bx, 96, 12, 11, 0, 300, 10), w=1.1, a=0.6)
    ln(sk, seg((x0 - 100, 640), (x1 + 100, 640)), w=2.0, a=0.85)
    ln(sk, seg((x0 - 100, 652), (x1 + 100, 652)), w=1.2, a=0.6)
    wash(sk, wall, LINEN, 0.35)
    wash(sk, rect(x0 - 100, 652, x1 + 100, floor), TERRA, 0.32)
    wash(sk, rect(x0 - 100, 0, x1 + 100, 118), UMBERW, 0.5)
    # the doorway (right)
    dx = x0 + W * 0.84
    op = doorway(sk, dx, floor, w2=95, h=430, dark=0.75 if night else 0.0)
    if not night:
        wash(sk, op, OCHRE, 0.18, k=1)
        ln(sk, seg((dx - 95, floor - 150), (dx + 95, floor - 160)), w=1.4, a=0.5)
        ln(sk, seg((dx + 30, floor - 160), (dx + 40, floor - 430)), w=1.6, a=0.45)
    # the loom (left) and the lamp niche, amphora
    loom(sk, x0 + W * 0.1, floor, 1.0)
    nx_, ny_ = x0 + W * 0.62, 400
    niche = np.vstack([arc(nx_, ny_ - 40, 46, 40, 180, 360, 14), [(nx_ + 46, ny_ + 50), (nx_ - 46, ny_ + 50)]])
    sk.occ(niche)
    ln(sk, np.vstack([niche, niche[:1]]), w=2.2)
    wash(sk, niche, UMBERW, 0.45, k=1)
    lamp = (nx_, ny_ + 32)
    ln(sk, np.vstack([arc(nx_, ny_ + 42, 22, 8, 0, 180, 10), [(nx_ - 22, ny_ + 42)]]), w=1.8)
    amphora(sk, x0 + W * 0.7, floor - 2, 1.0)
    amphora(sk, x0 + W * 0.74, floor - 2, 0.8, col=UMBERW)
    # floor
    R.L(1)
    fl = rect(x0 - 100, floor, x1 + 100, 1200)
    for yy in (820, 890, 980):
        flick(sk, seg((x0 - 100, yy), (x1 + 100, yy)), w=1.0, a=0.25)
    wash(sk, fl, UMBERW, 0.38)
    if not night:
        wash(sk, np.array([(dx - 95, floor), (dx + 95, floor), (dx + 260, 1100), (dx - 200, 1100)]), OCHRE, 0.2)
    # the hearth: a ring of stones in the floor, ash and logs
    hx, hy = x0 + W * 0.52, 900
    sk.occ(ellpoly(hx, hy, 170, 46, 30))
    pen(sk, ell(hx, hy, 170, 46), 3.2)
    ln(sk, ell(hx, hy - 4, 126, 30), w=1.8)
    for k in range(16):
        t = 2 * math.pi * k / 16
        px, py = hx + math.cos(t) * 148, hy + math.sin(t) * 38
        flick(sk, arc(px, py, 14, 8, 180, 360, 8), w=1.2, a=0.7)
    for d in (-1, 1):
        pen(sk, seg((hx - 80 * d, hy + 8), (hx + 60 * d, hy - 14)), 3.4)
    wash(sk, ellpoly(hx, hy, 170, 46, 30), STONE, 0.4)
    wash(sk, ellpoly(hx, hy - 4, 126, 30, 24), DARK if night else UMBERW, 0.5, k=1)
    R.L(2)
    # the wooden pillar, left of centre, with a capital block and a beam
    px = x0 + W * 0.3
    pl = rect(px - 30, 118, px + 30, floor + 30)
    sk.occ(pl)
    pen(sk, seg((px - 30, 150), (px - 26, floor + 30)), 3.4)
    pen(sk, seg((px + 30, 150), (px + 26, floor + 30)), 3.4)
    cap = rect(px - 52, 118, px + 52, 152)
    sk.occ(cap)
    pen(sk, poly(cap[0], cap[1], cap[2], cap[3], cap[0]), 2.6)
    for k in range(4):
        flick(sk, seg((px - 18 + k * 12, 170), (px - 16 + k * 12, floor + 20)), w=1.0, a=0.35)
    hatch_lines(sk, rect(px + 8, 152, px + 28, floor + 28), ang=88, sp=5, w=1.0, a=0.4, total=0.15)
    ln(sk, seg((px - 40, floor + 30), (px + 40, floor + 30)), w=2.4)
    wash(sk, pl, UMBERW, 0.55)
    wash(sk, cap, UMBERW, 0.55)
    R.L(3)
    ch = klismos(sk, px + 110, 940, 1.15, f=1)
    stl = stool(sk, x0 + W * 0.7, 980, 1.15)
    an.update(hearth=(hx, hy), fire=(hx, hy - 10), pillar=(px, floor + 30), chair=ch['seat'], chair_feet=ch['feet'],
              stool=stl, stool_feet=(x0 + W * 0.7 + 70, 990), door=(dx, floor + 20), doorway=(dx, floor - 215), cradle=(x0 + W * 0.4, 1000),
              lamp=lamp, floor=floor, ground=lambda x: 960.0, bounds=(x0, x1, 0, 1080), night=0.7 if night else 0.0)
    if night:
        an['glows'] = [(hx, hy - 120, 520), (lamp[0], lamp[1] - 20, 160)]
        if lamps:
            _glow(sk, hx, hy - 130, 560, 0.8)
            _glow(sk, lamp[0], lamp[1] - 30, 160, 0.6)
    else:
        an['glows'] = [(dx, floor - 200, 400)]
    an['dyn'] = {'fire': lambda u, k=1.0, L=layer + 4: fire_items(hx, hy - 8, u, s=1.8, k=k, L=L, tongues=4, glow=night, seed=3),
                 'lamp': lambda u, k=1.0, L=layer + 4: fire_items(lamp[0], lamp[1], u, s=0.45, k=k, L=L, tongues=1, glow=False, seed=5),
                 'smoke': lambda u, k=1.0, L=layer + 4: smoke_items(hx, hy - 120, u, h=420, k=k, L=L, a=0.3, seed=2),
                 'rays': lambda u, k=1.0, cx=hx, cy=500, L=layer + 4: rays_items(cx, cy, 120, 900, u, n=28, k=k, L=L, a=0.45, w=1.3)}
    return R.finish(an)


def roof_edge(sk, x0, x1, y, depth=70, a=1.0):
    """the tiled roof edge of a near house seen from above-front (antefixes along the eave)"""
    body = np.array([(x0, y + depth), (x0 + 40, y), (x1 - 40, y), (x1, y + depth)])
    sk.occ(np.vstack([body, [(x1, y + 400), (x0, y + 400)]]))
    pen(sk, poly(*body), 3.0, a)
    for yy in np.linspace(y + depth * 0.3, y + depth * 0.75, 3):
        fx = 40 * (1 - (yy - y) / depth)
        flick(sk, seg((x0 + fx + 6, yy), (x1 - fx - 6, yy)), w=1.0, a=0.45)
    for xx in np.arange(x0 + 50, x1 - 40, 46):
        flick(sk, seg((xx, y + 2), (xx - (xx - (x0 + x1) / 2) * 0.05, y + depth - 4)), w=1.3, a=0.6)
        sk.occ(np.array([(xx - 10, y + depth + 2), (xx, y + depth - 16), (xx + 10, y + depth + 2)]))
        flick(sk, poly((xx - 10, y + depth + 2), (xx, y + depth - 16), (xx + 10, y + depth + 2)), w=1.4, a=0.85)
    wash(sk, body, TERRA, 0.45)
    wash(sk, rect(x0, y + depth, x1, y + 400), STONE, 0.35)


def set_temple(sk, variant='built', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
               seed=101):
    """S10 the temple at Eleusis. Day unless noted.
    'bare'      the empty hill above the town; the roof of the house of Celeus in the foreground (rise from the roof to the hill)
    'plan'      the same with the temple's ground plan ruled onto the hilltop in thin lines
    'built'     the Doric temple standing on the hill (columns ink one by one: draw it with t0 for the time-lapse build)
    'interior'  the tall dim cella, a shaft of light from the door, Demeter's seat apart in the shadow (night ~0.45)
    'hillside'  a wooded slope running down from the temple (upper left) to the open ground (lower right) for the run and the embrace
    'front'     the temple front close: steps, columns, the great door; open ground before it for the queue of gods and the lords
    anchors: hill (hilltop centre), temple (stylobate centre), door, seat (interior), slope [(x, y)] (hillside run path),
             meet (hillside, where they embrace), roof (bare/plan/built), town, ground, night, glows,
             plan [(x, y) corner points] (plan), cols [x] (built/front), dyn: wind(u), dust(u) (interior: motes in the light)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant == 'interior':
        return _temple_interior(sk, R, x0, W, an)
    if variant == 'hillside':
        return _temple_hillside(sk, R, x0, W, an)
    if variant == 'front':
        return _temple_front_close(sk, R, x0, W, an)
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, 0, 640, SKYW, 0.4)
    cloud(sk, x0 + W * 0.2, 150, 0.9, a=0.5)
    cloud(sk, x0 + W * 0.8, 110, 0.7, a=0.5)
    sea(sk, x0 - 200, x0 + W * 0.4, 600, 700, a=0.55, wa=0.25)
    R.L(1)
    hx = x0 + W * 0.58
    htop = 380
    hill = [(x0 - 200, 720), (x0 + W * 0.25, 640), (hx - 330, 470), (hx - 220, htop + 6), (hx + 200, htop), (hx + 300, 420), (x0 + W * 0.9, 560), (x1 + 200, 640)]
    H_ = ridge(sk, hill, OLIVE, 0.3, w=4.0, base=1300, shade=0.5)
    # rocky scarp on the hill face
    for k in range(7):
        rx = hx + rng.uniform(-300, 300)
        ry_ = float(np.interp(rx, H_[:, 0], H_[:, 1])) + rng.uniform(30, 140)
        pen(sk, quad((rx - 60, ry_), (rx, ry_ - 14), (rx + 70, ry_ + 6)), 2.0, 0.75)
        hatch_lines(sk, np.array([(rx - 50, ry_ + 2), (rx + 64, ry_ + 8), (rx + 50, ry_ + 34), (rx - 40, ry_ + 28)]), ang=15, sp=7, w=1.0, a=0.4, total=0.1)
    R.L(2)
    town(sk, x0 + W * 0.02, x1 - W * 0.02, 790, s=0.9, seed=seed, rows=3, step=48)
    R.L(5)
    if variant == 'plan':
        P0 = [(hx - 190, htop - 2), (hx + 170, htop - 6), (hx + 220, htop + 30), (hx - 150, htop + 36)]
        ln(sk, np.array(P0 + [P0[0]]), w=1.6, a=0.85, wob=0.2, speed=900)
        inner = [((P0[0][0] * 3 + P0[2][0]) / 4, (P0[0][1] * 3 + P0[2][1]) / 4), ((P0[1][0] * 3 + P0[3][0]) / 4, (P0[1][1] * 3 + P0[3][1]) / 4),
                 ((P0[2][0] * 3 + P0[0][0]) / 4, (P0[2][1] * 3 + P0[0][1]) / 4), ((P0[3][0] * 3 + P0[1][0]) / 4, (P0[3][1] * 3 + P0[1][1]) / 4)]
        ln(sk, np.array(inner + [inner[0]]), w=1.2, a=0.7, wob=0.2, speed=900)
        for t in np.linspace(0, 1, 7):
            for (A_, B_) in ((P0[3], P0[2]), (P0[0], P0[1])):
                px_, py_ = A_[0] + (B_[0] - A_[0]) * t, A_[1] + (B_[1] - A_[1]) * t
                sk.inkfill(ellpoly(px_, py_, 4, 2.5, 8), a=0.85, dur=0.2)
        ln(sk, seg((P0[3][0] - 40, P0[3][1] + 30), (P0[2][0] + 40, P0[2][1] + 24)), w=1.0, a=0.5, wob=0.1)
        an['plan'] = P0
    if variant == 'built':
        tf = temple_front(sk, hx + 10, htop + 14, w2=190, h=230, n=6, order='doric', inner=0.35, wa=0.32, steps_n=3, door=True)
        an.update(temple=(hx + 10, tf['stylobate']), door=tf['door'], cols=tf['cols'])
    R.L(6)
    roof_edge(sk, x0 + W * 0.1, x0 + W * 0.9, 900, depth=110)
    an.update(hill=(hx, htop), roof=(x0 + W * 0.5, 900), town=(x0 + W * 0.5, 740), ground=lambda x: 930.0,
              bounds=(x0, x1, 0, 1080))
    an.setdefault('temple', (hx + 10, htop + 14 - 3 * 9))
    an['dyn'] = {'wind': _wind_fn(x0, W, lambda x: 930.0, layer, n=6, h=20)}
    return R.finish(an)


def _temple_interior(sk, R, x0, W, an):
    """the tall cella: side walls receding, two rows of columns, a high door at the left throwing a shaft of light"""
    rng = sk.rng
    x1 = x0 + W
    floor = 860
    vp = (x0 + W * 0.56, 470)
    R.L(0)
    back = rect(x0 + W * 0.36, 120, x0 + W * 0.76, floor - 160)
    ln(sk, np.vstack([back, back[:1]]), w=2.4)
    wash(sk, rect(x0 - 100, -100, x1 + 100, 1200), UMBERW, 0.4)
    wash(sk, back, DARK, 0.35, k=1)
    # receding wall/floor/ceiling lines
    for (px, py) in [(x0 - 100, -100), (x1 + 100, -100), (x0 - 100, 1180), (x1 + 100, 1180)]:
        ex = back[0][0] if px < vp[0] else back[1][0]
        ey = back[0][1] if py < vp[1] else back[2][1]
        pen(sk, seg((px, py), (ex, ey)), 2.8)
    for yy in np.linspace(200, floor - 200, 7):
        flick(sk, seg((x0 - 100, yy - (yy - vp[1]) * 0.2 - 160), back[0] + (0, yy - 120)), w=1.0, a=0.3)
    R.L(1)
    # two rows of columns receding toward the back wall
    for side in (-1, 1):
        for k in range(5):
            f = k / 5.0
            sc = 1.0 - f * 0.7
            cx = vp[0] + side * (W * 0.42 * (1 - f) + W * 0.12 * f)
            yb = floor + 180 * (1 - f) - 160 * f
            h_ = 900 * sc
            column(sk, cx, yb, h_, r=44 * sc, order='doric', wa=0.42, flutes=4, w=2.0 + sc)
    # the shaft of light from the door at the left
    door = (x0 + W * 0.08, floor + 60)
    shaft = np.array([(x0 - 100, 120), (x0 + W * 0.05, 60), (x0 + W * 0.62, floor + 140), (x0 + W * 0.3, floor + 220)])
    sk.glow(shaft, a=0.55)
    sk.on(R.L0 + 2)
    sk.glow(shaft * (1, 1) + (40, 20), a=0.25)
    sk.on(R.L0 + 1)
    # Demeter's seat in the shadow, right
    R.L(2)
    sx_, sy_ = x0 + W * 0.74, floor + 90
    bench = rect(sx_ - 110, sy_ - 80, sx_ + 110, sy_)
    sk.occ(bench)
    pen(sk, poly(bench[0], bench[1], bench[2], bench[3], bench[0]), 2.8)
    ln(sk, seg((sx_ - 120, sy_ - 80), (sx_ + 120, sy_ - 80)), w=2.2)
    wash(sk, bench, STONE, 0.4)
    wash(sk, bench, DARK, 0.3, k=1)
    an.update(seat=(sx_, sy_ - 82), seat_feet=(sx_, sy_), door=door, ground=lambda x: float(floor + 120), night=0.45,
              glows=[(x0 + W * 0.3, floor - 100, 500)], bounds=(x0, x1, 0, 1080))
    def dust(u, k=1.0, L=R.L0 + 5):
        out = []
        r_ = np.random.default_rng(4)
        for i in range(26):
            t = r_.uniform(0, 1)
            px = x0 + W * (0.05 + 0.4 * t) + r_.uniform(-80, 80)
            py = 120 + (floor - 40) * t + 30 * math.sin(u * 0.3 + i)
            out.append(('k', ellpoly(px + 10 * math.sin(u * 0.2 + i * 2), py, 1.8, 1.8, 6), 0.5 * k, L))
        return out
    an['dyn'] = {'dust': dust}
    return R.finish(an)


def _temple_hillside(sk, R, x0, W, an):
    rng = sk.rng
    x1 = x0 + W
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, 0, 520, SKYW, 0.38)
    ridge(sk, [(x0 + W * 0.45, 520), (x0 + W * 0.7, 440), (x0 + W * 0.9, 470), (x1 + 200, 430)], STONE, 0.22, w=2.4, base=900, shade=0.2, a=0.7)
    R.L(1)
    # the slope: from upper left down to lower right
    slope = smooth((x0 - 200, 260), (x0 + W * 0.2, 330), (x0 + W * 0.45, 560), (x0 + W * 0.7, 760), (x0 + W * 0.9, 830), (x1 + 200, 860))
    tf = temple_front(sk, x0 + W * 0.1, 300, w2=110, h=140, n=5, order='doric', inner=0.35, wa=0.3, steps_n=2)
    R.L(2)
    gp = np.vstack([slope, [(x1 + 200, 1300), (x0 - 200, 1300)]])
    sk.occ(gp)
    pen(sk, slope, 4.4)
    run = smooth((x0 + W * 0.2, 360), (x0 + W * 0.36, 500), (x0 + W * 0.52, 660), (x0 + W * 0.66, 800), (x0 + W * 0.8, 900))
    ln(sk, run + (-30, 0), w=1.8, a=0.6)
    ln(sk, run + (40, 10), w=1.8, a=0.6)
    wash(sk, gp, SAGE, 0.28)
    soft_band(sk, x0 - 200, x1 + 200, 700, 1300, OCHRE, 0.18, n=3, amp=16, seed=7)
    R.L(3)
    for k in range(20):
        t = rng.uniform(0.0, 1.0)
        tx = x0 - 100 + t * (W * 1.05)
        ty = float(np.interp(tx, slope[:, 0], slope[:, 1])) + rng.uniform(40, 260)
        if abs(ty - float(np.interp(tx, run[:, 0], run[:, 1]))) < 110 or ty > 1150:
            continue
        if rng.random() < 0.5:
            olive(sk, tx, ty, h=rng.uniform(200, 300), f=rng.choice([-1, 1]), wa=0.4)
        else:
            cypress(sk, tx, ty, h=rng.uniform(200, 320), wa=0.48)
    for _ in range(int(W / 35)):
        gx = rng.uniform(x0 - 100, x1 + 100)
        gy = float(np.interp(gx, slope[:, 0], slope[:, 1])) + rng.uniform(10, 500)
        if gy < 1090:
            grass(sk, gx, gy, h=18 + gy * 0.02, a=0.6)
    an.update(temple=(x0 + W * 0.1, 300), slope=[tuple(p) for p in run[::max(1, len(run) // 12)]], meet=(x0 + W * 0.8, 910),
              ground=lambda x: float(max(np.interp(x, run[:, 0], run[:, 1]), 380)), bounds=(x0, x1, 0, 1080))
    an['dyn'] = {'wind': _wind_fn(x0, W, lambda x: 1050.0, R.L0)}
    return R.finish(an)


def _temple_front_close(sk, R, x0, W, an):
    rng = sk.rng
    x1 = x0 + W
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, 0, 700, SKYW, 0.35)
    cloud(sk, x0 + W * 0.1, 140, 0.8, a=0.5)
    R.L(1)
    cx = x0 + W * 0.56
    tf = temple_front(sk, cx, 800, w2=560, h=700, n=6, order='doric', inner=0.42, wa=0.34, steps_n=3, door=True, r=40)
    R.L(2)
    G = rect(x0 - 200, 800, x1 + 200, 1300)
    sk.occ(G)
    pen(sk, seg((x0 - 200, 800), (x1 + 200, 800)), 3.4)
    for _ in range(int(W / 50)):
        gx = rng.uniform(x0 - 100, x1 + 100)
        grass(sk, gx, rng.uniform(820, 1090), h=rng.uniform(16, 34), a=0.55)
    wash(sk, G, OCHRE, 0.28)
    wash(sk, G, SAGE, 0.18)
    an.update(temple=(cx, tf['stylobate']), door=tf['door'], cols=tf['cols'], ground=lambda x: 960.0, bounds=(x0, x1, 0, 1080))
    an['dyn'] = {'wind': _wind_fn(x0, W, lambda x: 960.0, R.L0)}
    return R.finish(an)


# =================================================================== S11 the fields


def set_fields(sk, variant='wheat', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
               seed=111, temple=False, wash_k=1.0):
    """S11 the fields of the Rarian plain.
    'wheat'     rich standing wheat, ochre (the wheat wash is a separate dyn so a shot can drain it: wash_k=0 and dyn
                wheat_wash(k))
    'barren'    bare furrows, grey-brown and dry, cracked clods, a dead tree; temple=True puts the small temple on its far hill
    'blooming'  green shoots in the furrows, leaves and small flowers returning
    'cutaway'   below the soil line: the furrow above, a seed in the dark earth (anchor 'seed'), roots; y -300..1080
    'jars'      cutaway with tall storage jars (pithoi) sunk in the earth under a hard sun
    World x0..x0+width (2600 recommended for the long pans), y 0..1080. The plough furrow runs along ground(x).
    anchors: ground (the furrow line where oxen and people walk), furrow [(x, y)], horizon, temple, seed, seeds, jars,
             sun (jars), dyn: wind(u), wheat_wash(k), barren_wash(k), snow(u, k), heat(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant in ('cutaway', 'jars'):
        return _fields_cutaway(sk, R, x0, W, an, jars=variant == 'jars')
    hor = 470
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, 0, hor, SKYW, 0.4 if variant != 'barren' else 0.3)
    for (fx, fy, s) in [(0.15, 150, 0.9), (0.6, 100, 0.7), (0.9, 190, 0.8)]:
        cloud(sk, x0 + W * fx, fy, s, a=0.5)
    ridge(sk, [(x0 - 200, 470), (x0 + W * 0.2, 420), (x0 + W * 0.4, 440), (x0 + W * 0.62, 400), (x0 + W * 0.8, 430), (x1 + 200, 410)],
          STONE, 0.22, w=2.4, base=hor + 30, shade=0.2, a=0.7)
    if temple:
        hx = x0 + W * 0.7
        ridge(sk, [(hx - 220, 470), (hx - 120, 392), (hx + 110, 388), (hx + 220, 470)], OLIVE, 0.28, w=2.6, base=hor + 30, shade=0.3)
        tf = temple_front(sk, hx, 392, w2=60, h=70, n=6, order='doric', inner=0.3, wa=0.3, steps_n=2)
        an['temple'] = (hx, 392)
    R.L(1)
    # the plain: furrows converging to a vanishing point on the horizon
    vp = (x0 + W * 0.5, hor - 40)
    field = rect(x0 - 200, hor, x1 + 200, 1300)
    sk.occ(field)
    pen(sk, seg((x0 - 200, hor), (x1 + 200, hor)), 3.0)
    nfur = int(W / 70)
    for k in range(-nfur, nfur + 1):
        xb = vp[0] + k * 150
        A = (vp[0] + (xb - vp[0]) * 0.04, hor + 4)
        P = seg(A, (xb, 1150), 30)
        ln(sk, P, w=1.4 if variant != 'barren' else 1.7, a=0.55 if variant != 'barren' else 0.7, wob=0.8)
    def ground(x):
        return 940.0 + 10 * math.sin((x - x0) / 400.0)
    fur = [(x, ground(x)) for x in np.linspace(x0 - 100, x1 + 100, 30)]
    if variant == 'barren':
        for yy in np.linspace(hor + 30, 1060, 14):
            f = (yy - hor) / (1080 - hor)
            for _ in range(int(W / 220 * (0.4 + f))):
                cx = rng.uniform(x0 - 100, x1 + 100)
                r = 4 + 18 * f
                flick(sk, arc(cx, yy, r * 1.5, r * 0.6, 190, 350, 8), w=1.0 + f, a=0.55)
        for _ in range(int(W / 120)):
            cx, cy = rng.uniform(x0, x1), rng.uniform(760, 1060)
            P = [(cx, cy)]
            for j in range(4):
                P.append((P[-1][0] + rng.uniform(-30, 30), P[-1][1] + rng.uniform(-8, 8)))
            flick(sk, np.array(P), w=1.2, a=0.55)
        # a dead tree
        tx, ty = x0 + W * 0.18, 720
        pen(sk, smooth((tx, ty), (tx + 6, ty - 120), (tx - 10, ty - 230)), 3.2)
        for (a_, b_) in [((tx + 2, ty - 120), (tx + 80, ty - 200)), ((tx - 6, ty - 180), (tx - 70, ty - 250)), ((tx + 50, ty - 170), (tx + 70, ty - 260)), ((tx - 10, ty - 230), (tx + 10, ty - 300))]:
            ln(sk, quad(a_, ((a_[0] + b_[0]) / 2 + 6, (a_[1] + b_[1]) / 2), b_), w=2.0)
        R.L(2)
        an['dyn_wash'] = None
    elif variant == 'blooming':
        R.L(2)
        for yy in np.linspace(hor + 20, 1080, 18):
            f = (yy - hor) / (1080 - hor)
            for k in range(-nfur, nfur + 1):
                xb = vp[0] + k * 150
                x = vp[0] + (xb - vp[0]) * (yy - hor + 4) / (1150 - hor) + (xb - vp[0]) * 0.04 * (1 - (yy - hor) / (1150 - hor))
                if rng.random() < 0.7:
                    hh = 6 + 34 * f
                    for d in (-1, 1):
                        flick(sk, quad((x, yy), (x + d * hh * 0.3, yy - hh * 0.6), (x + d * hh * 0.6, yy - hh)), w=1.0 + 0.6 * f, a=0.7)
                    if f > 0.4 and rng.random() < 0.25:
                        flower(sk, ['daisy', 'poppy', 'crocus'][int(rng.integers(0, 3))], x + 6, yy, s=0.6 + f, a=0.8)
        wash(sk, field, SAGE, 0.3)
        soft_band(sk, x0 - 200, x1 + 200, 640, 1300, OLIVE, 0.2, n=3, amp=18, seed=seed)
    else:   # wheat
        R.L(2)
        nrow = 22
        for j in range(nrow):
            f = j / (nrow - 1)
            yy = hor + 14 + (1110 - hor) * f ** 1.6
            hh = 14 + 210 * f ** 1.5
            spacing = 18 + 60 * f
            x = x0 - 120 + rng.uniform(0, spacing)
            while x < x1 + 120:
                if f < 0.25:
                    flick(sk, seg((x, yy), (x + rng.uniform(-2, 2), yy - hh)), w=1.0, a=0.5)
                    flick(sk, seg((x - 2, yy - hh), (x + 2, yy - hh - hh * 0.3)), w=2.0, a=0.6)
                else:
                    wheat_ear(sk, x, yy, h=hh * rng.uniform(0.85, 1.1), lean=rng.uniform(-0.05, 0.22), a=0.85, w=1.0 + 0.6 * f,
                              grains=6 if f < 0.6 else 8)
                x += spacing * rng.uniform(0.7, 1.3)
        if wash_k > 0:
            for it in _wheat_wash_items(x0, W, hor, layer + 2, wash_k):
                sk.wash(it[1], it[2], it[3], dur=1.2, delay=0.2)
    if variant == 'barren':
        wash(sk, field, STONE, 0.35)
        soft_band(sk, x0 - 200, x1 + 200, 640, 1300, UMBERW, 0.3, n=3, amp=18, seed=seed)
    an.update(ground=ground, furrow=fur, horizon=hor, bounds=(x0, x1, 0, 1080))
    an['dyn'] = {'wind': _wheat_wind_fn(x0, W, layer) if variant == 'wheat' else _wind_fn(x0, W, ground, layer, h=30),
                 'wheat_wash': lambda k=1.0, L=layer + 2: _wheat_wash_items(x0, W, hor, L, k),
                 'barren_wash': lambda k=1.0, L=layer + 2: ([('w', rect(x0 - 200, hor, x1 + 200, 1300), tone(STONE, 7), 0.35 * k, L),
                                                             ('w', rect(x0 - 200, 700, x1 + 200, 1300), tone(UMBERW, 7), 0.22 * k, L)] if k > 0 else []),
                 'snow': lambda u, k=1.0, L=layer + 6: _snow_items(x0, W, u, k, L),
                 'heat': lambda u, k=1.0, L=layer + 6: [('s', wave(x0 - 100, x1 + 100, hor - 10 - i * 14, 3, 90, phase=u * 2 + i), 1.0, 0.25 * k, L) for i in range(3)]}
    return R.finish(an)


def _wheat_wash_items(x0, W, hor, L, k):
    if k <= 0:
        return []
    x1 = x0 + W
    return [('w', rect(x0 - 200, hor, x1 + 200, 1300), tone(OCHRE, 6), 0.42 * k, L),
            ('w', rect(x0 - 200, 760, x1 + 200, 1300), tone(GOLDW, 6), 0.22 * k, L)]


def _wheat_wind_fn(x0, W, layer):
    """wind through wheat: a soft light wave rolling across, and a fringe of near ears swaying at the bottom edge"""
    rng = np.random.default_rng(5)
    ears = [(x0 + rng.uniform(-50, W + 50), rng.uniform(1060, 1110), rng.uniform(0, 6)) for _ in range(int(W / 70))]
    def wind(u, L=layer + FG_LAYER, strength=1.0):
        out = []
        for (x, y, ph) in ears:
            sway = 0.12 * strength * math.sin(u * 1.3 + ph + x / 250.0)
            h = 230
            tip = (x + (0.1 + sway) * h, y - h)
            out.append(('s', quad((x, y), (x + (0.04 + sway * 0.4) * h, y - h * 0.55), tip, 12), 1.6, 0.85, L))
            ang = math.atan2(-1, 0.1 + sway)
            dx, dy = math.cos(ang), math.sin(ang)
            for g in range(7):
                f = g / 6
                px, py = tip[0] + dx * 60 * f, tip[1] + dy * 60 * f
                gl = 10 * (1 - 0.4 * f)
                for sd in (-1, 1):
                    out.append(('s', np.array([(px, py), (px + sd * dy * gl * 0.9 + dx * gl, py - sd * dx * gl * 0.9 + dy * gl)]), 1.5, 0.85, L))
        return out
    return wind


def _snow_items(x0, W, u, k, L):
    out = []
    if k <= 0:
        return out
    rng = np.random.default_rng(12)
    for i in range(int(90 * k)):
        x = x0 + (rng.uniform(0, W) + 20 * math.sin(u * 0.8 + i)) % W
        y = (rng.uniform(0, 1100) + u * rng.uniform(30, 60)) % 1100
        r = rng.uniform(1.5, 3.2)
        out.append(('s', seg((x - r, y), (x + r, y), 3), 1.1, 0.7, L))
        out.append(('s', seg((x, y - r), (x, y + r), 3), 1.1, 0.7, L))
    return out


def _fields_cutaway(sk, R, x0, W, an, jars=False):
    """the soil line at y=380 with the furrow above; dark earth below with a seed (or storage jars)"""
    rng = sk.rng
    x1 = x0 + W
    gy = 380
    R.L(0)
    sky(sk, x0 - 200, x1 + 200, -300, gy, SKYW, 0.35)
    if jars:
        sun = (x0 + W * 0.7, 110)
        sk.occ(ellpoly(sun[0], sun[1], 62, 62, 30))
        pen(sk, ell(sun[0], sun[1], 62, 62), 3.0)
        for i in range(16):
            ang = 2 * math.pi * i / 16
            flick(sk, seg((sun[0] + math.cos(ang) * 74, sun[1] + math.sin(ang) * 74), (sun[0] + math.cos(ang) * 104, sun[1] + math.sin(ang) * 104)), w=2.2, a=0.85)
        wash(sk, ellpoly(sun[0], sun[1], 62, 62, 30), GOLDW, 0.6)
        an['sun'] = sun
    R.L(1)
    S = np.array([(x, gy + 8 * math.sin((x - x0) / 90.0)) for x in np.linspace(x0 - 200, x1 + 200, 120)])
    earth = np.vstack([S, [(x1 + 200, 1300), (x0 - 200, 1300)]])
    sk.occ(earth)
    pen(sk, S, 4.2)
    for k in range(int(W / 180)):
        x = x0 + k * 180 + rng.uniform(-20, 20)
        flick(sk, arc(x, gy - 2, 40, 14, 180, 360, 10), w=1.6, a=0.7)
    for k, yy in enumerate([gy + 120, gy + 300, gy + 480, gy + 640]):
        P = smooth(*[(x, yy + rng.uniform(-14, 14)) for x in np.linspace(x0 - 200, x1 + 200, 9)])
        ln(sk, P, w=1.5, a=0.5)
    for _ in range(int(W / 50)):
        sx, sy = rng.uniform(x0, x1), gy + 40 + rng.uniform(0, 700)
        r = rng.uniform(5, 16)
        ln(sk, ell(sx, sy, r, r * 0.6, start=rng.uniform(0, 360), over=0), w=1.2, a=0.5)
    wash(sk, earth, UMBERW, 0.45)
    soft_band(sk, x0 - 200, x1 + 200, gy + 200, 1300, DARK, 0.5, n=3, amp=18, seed=3)
    R.L(2)
    seeds = []
    if jars:
        jars_ = []
        for k, jx in enumerate(np.linspace(x0 + W * 0.18, x0 + W * 0.82, 4)):
            jy = gy + 20
            h = 560
            Lp = smooth((jx - 60, jy), (jx - 130, jy + h * 0.3), (jx - 120, jy + h * 0.7), (jx - 40, jy + h))
            Rp = Lp * (-1, 1) + (2 * jx, 0)
            body = np.vstack([Lp, Rp[::-1]])
            sk.occ(body)
            pen(sk, Lp, 3.2)
            pen(sk, Rp, 3.2)
            ln(sk, ell(jx, jy, 64, 14), w=2.4)
            sk.occ(ellpoly(jx, jy - 18, 70, 18, 20))
            ln(sk, ell(jx, jy - 18, 70, 18), w=2.6)
            for yy in (jy + h * 0.25, jy + h * 0.5):
                ln(sk, arc(jx, yy, 125, 18, 0, 180, 20), w=1.4, a=0.6)
            wash(sk, body, TERRA, 0.5)
            wash(sk, ellpoly(jx, jy - 18, 70, 18, 20), UMBERW, 0.5)
            jars_.append((jx, jy))
        an['jars'] = jars_
    else:
        for k in range(int(W / 240)):
            sx = x0 + 120 + k * 240 + rng.uniform(-30, 30)
            sy = gy + rng.uniform(70, 150)
            big = k == int(W / 240) // 2
            rs = 2.2 if big else 1.3
            if big:
                sx, sy = x0 + W * 0.5, gy + 170
            P = ellpoly(sx, sy, 13 * rs, 7 * rs, 18)
            P = rot(P, (sx, sy), rng.uniform(-0.5, 0.5))
            sk.occ(P)
            pen(sk, np.vstack([P, P[:1]]), 2.2 if big else 1.6)
            flick(sk, quad((sx - 9 * rs, sy), (sx, sy + 2 * rs), (sx + 9 * rs, sy)), w=1.1, a=0.7)
            wash(sk, P, OCHRE, 0.6)
            wash(sk, P, GOLDW, 0.25, k=1)
            seeds.append((sx, sy))
        seeds.sort()
        an['seed'] = (x0 + W * 0.5, gy + 170)
        an['seeds'] = seeds
    an.update(ground=lambda x: float(gy), furrow=[(x, gy) for x in np.linspace(x0, x1, 20)], horizon=gy,
              bounds=(x0, x1, -300, 1080), night_at=lambda cy: float(min(0.6, max(0.0, (cy - 500) / 800.0 * 0.6))))
    an['dyn'] = {}
    return R.finish(an)


def stele(sk, x, y, s=1.0, a=0.9, herm=False):
    """a roadside grave stele (or a herm) standing on y"""
    if herm:
        P = rect(x - 16 * s, y - 120 * s, x + 16 * s, y)
        sk.occ(P)
        ln(sk, np.vstack([P, P[:1]]), w=2.0, a=a)
        hd = ellpoly(x, y - 136 * s, 16 * s, 18 * s, 14)
        sk.occ(hd)
        ln(sk, ell(x, y - 136 * s, 16 * s, 18 * s, over=0), w=2.0, a=a)
        flick(sk, quad((x - 10 * s, y - 128 * s), (x, y - 112 * s), (x + 10 * s, y - 128 * s)), w=1.4, a=a)
        wash(sk, P, STONE, 0.4)
        return
    P = np.array([(x - 22 * s, y), (x - 20 * s, y - 130 * s), (x, y - 146 * s), (x + 20 * s, y - 130 * s), (x + 22 * s, y)])
    sk.occ(P)
    ln(sk, np.vstack([P, P[:1]]), w=2.0, a=a)
    flick(sk, seg((x - 16 * s, y - 118 * s), (x + 16 * s, y - 118 * s)), w=1.2, a=0.6)
    flick(sk, ell(x, y - 80 * s, 8 * s, 12 * s, over=0), w=1.1, a=0.5)
    wash(sk, P, STONE, 0.42)


def set_sacred_way(sk, variant='road', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
                   seed=121, lights=True):
    """S12 the Sacred Way and the Telesterion.
    'road'      the road from Athens to Eleusis along the bay in autumn light: hills across the water, cypresses, olives,
                grave steles and a herm by the road. Parallax layers like S5: par {'sky','far','sea','near','road'}, depth.
                World x0..x0+width (3400 recommended for the long pan), y 0..1080.
    'exterior'  the Telesterion at night: a great square hall cut into the rock, its portico of columns, the door, torches
                on stands along the approach (night 0.75; lights=False leaves the torch glows to the shot)
    'interior'  the hall of initiation: a forest of columns and tiered steps along the walls; the CENTRE IS ALWAYS LEFT AS
                BARE PAPER (no line, no wash; a strong glow keeps it paper under the night). Night 0.7.
    'ruin'      the same place today in daylight: rock-cut tiers, broken column stumps and fallen drums, grass; centre blank
    anchors: ground, road (list), door, torches [(x, y) flame points], crowd (x, y) (where the crowd gathers/files),
             blank (x0, y0, x1, y1) (interior/ruin: the rectangle never drawn), par/depth (road), night, glows,
             dyn: torches(u, k), wind(u), sea(u)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    rng = sk.rng
    W = width
    x1 = x0 + W
    an = {}
    if variant == 'road':
        return _sw_road(sk, R, x0, W, an)
    if variant == 'exterior':
        return _sw_exterior(sk, R, x0, W, an, lights)
    return _sw_hall(sk, R, x0, W, an, ruin=variant == 'ruin', lights=lights)


def _sw_road(sk, R, x0, W, an):
    rng = sk.rng
    x1 = x0 + W
    L = R.L0
    par = {'sky': L, 'far': L + 1, 'sea': L + 2, 'near': L + 3, 'road': L + 4}
    hor = 560
    R.L(0)
    sky(sk, x0 - 400, x1 + 400, 0, hor, OCHRE, 0.32)
    for k in range(int(W / 700) + 1):
        cloud(sk, x0 + k * 700 + rng.uniform(0, 300), rng.uniform(100, 230), rng.uniform(0.7, 1.0), a=0.5)
    R.L(1)
    pts = [(x0 - 400, 540)]
    for x in np.linspace(x0 - 400, x1 + 400, int(W / 320) + 4)[1:-1]:
        pts.append((x, 470 + 50 * math.sin((x - x0) / 500.0) + rng.uniform(-20, 20)))
    pts.append((x1 + 400, 520))
    ridge(sk, pts, STONE, 0.28, w=2.8, base=hor + 10, shade=0.35, a=0.8)
    R.L(2)
    sea(sk, x0 - 400, x1 + 400, hor, 740, a=0.6, wa=0.28)
    R.L(3)
    def shore(x):
        return 720 + 16 * math.sin((x - x0) / 340.0)
    S_ = np.array([(x, shore(x)) for x in np.linspace(x0 - 400, x1 + 400, 80)])
    sp = np.vstack([S_, [(x1 + 400, 1300), (x0 - 400, 1300)]])
    sk.occ(sp)
    pen(sk, S_, 3.4)
    wash(sk, sp, SAGE, 0.24)
    xs = np.arange(x0 - 200, x1 + 200, 230)
    for i, tx in enumerate(xs):
        tx += rng.uniform(-60, 60)
        if rng.random() < 0.55:
            cypress(sk, tx, shore(tx) + 30, h=rng.uniform(170, 260), wa=0.5)
        elif rng.random() < 0.6:
            olive(sk, tx, shore(tx) + 34, h=rng.uniform(180, 240), f=rng.choice([-1, 1]), wa=0.42)
    R.L(4)
    def road(x):
        return 870 + 12 * math.sin((x - x0) / 600.0)
    top = np.array([(x, road(x) - 34) for x in np.linspace(x0 - 400, x1 + 400, 80)])
    bot = np.array([(x, road(x) + 40) for x in np.linspace(x0 - 400, x1 + 400, 80)])
    gp = np.vstack([top, [(x1 + 400, 1300), (x0 - 400, 1300)]])
    sk.occ(gp)
    pen(sk, top, 3.6)
    ln(sk, bot, w=2.4, a=0.8)
    for x in np.arange(x0 - 300, x1 + 300, 60):
        x += rng.uniform(-20, 20)
        flick(sk, seg((x, road(x) + rng.uniform(-20, 30)), (x + rng.uniform(16, 40), road(x) + rng.uniform(-20, 30))), w=1.1, a=0.4)
    for x in np.arange(x0 + 150, x1, 520):
        x += rng.uniform(-80, 80)
        stele(sk, x, road(x) - 40, 1.0, herm=rng.random() < 0.3)
    for _ in range(int(W / 30)):
        gx = rng.uniform(x0 - 200, x1 + 200)
        gy = rng.uniform(road(gx) + 60, 1100)
        grass(sk, gx, gy, h=rng.uniform(20, 44), a=0.65, w=1.3)
    wash(sk, gp, OCHRE, 0.26)
    wash(sk, np.vstack([top, bot[::-1]]), UMBERW, 0.2, k=1)
    an.update(par=par, depth={par['sky']: 0.0, par['far']: 0.15, par['sea']: 0.3, par['near']: 0.6, par['road']: 1.0},
              ground=road, road=[(x, road(x)) for x in np.linspace(x0, x1, 40)], horizon=hor, bounds=(x0, x1, 0, 1080), night=0.0)
    an['dyn'] = {'sea': lambda u, L=L + 2: sea_ripples(x0 - 400, x1 + 400, hor, 700, u, L, a=0.35),
                 'wind': _wind_fn(x0, W, road, L)}
    return R.finish(an)


def _sw_exterior(sk, R, x0, W, an, lights):
    rng = sk.rng
    x1 = x0 + W
    R.L(0)
    stars(sk, x0 - 100, x1 + 100, 20, 300, n=int(W / 40), seed=7)
    # the rock of the acropolis behind
    ridge(sk, [(x0 - 100, 260), (x0 + W * 0.2, 200), (x0 + W * 0.45, 240), (x0 + W * 0.7, 180), (x1 + 100, 260)], DARK, 0.35, w=3.4, base=1200, shade=0.5)
    R.L(1)
    cx = x0 + W * 0.5
    fy = 780
    hall = rect(cx - W * 0.42, 300, cx + W * 0.42, fy - 40)
    sk.occ(hall)
    pen(sk, poly(hall[3], hall[0], hall[1], hall[2]), 3.6)
    pen(sk, seg((cx - W * 0.44, 300), (cx + W * 0.44, 300)), 3.6)
    ln(sk, seg((cx - W * 0.44, 286), (cx + W * 0.44, 286)), w=2.0)
    for yy in np.arange(340, fy - 60, 52):
        flick(sk, seg((cx - W * 0.42, yy), (cx + W * 0.42, yy)), w=1.0, a=0.35)
    wash(sk, hall, STONE, 0.4)
    wash(sk, hall, UMBERW, 0.25, k=1)
    # the portico across the front
    R.L(2)
    tf = temple_front(sk, cx, fy + 40, w2=W * 0.36, h=330, n=12, order='doric', inner=0.0, wa=0.34, steps_n=3, pediment=0.0, r=17)
    R.L(3)
    door = rect(cx - 70, fy - 250, cx + 70, fy - 8)
    sk.occ(door)
    pen(sk, poly(door[3], door[0], door[1], door[2]), 2.8)
    wash(sk, door, DARK, 0.85)
    # approach and torches on stands
    G = rect(x0 - 100, fy + 40, x1 + 100, 1200)
    sk.occ(G)
    pen(sk, seg((x0 - 100, fy + 40), (x1 + 100, fy + 40)), 3.4)
    ln(sk, poly((cx - 140, fy + 40), (cx - 420, 1100)), w=1.8, a=0.6)
    ln(sk, poly((cx + 140, fy + 40), (cx + 420, 1100)), w=1.8, a=0.6)
    wash(sk, G, UMBERW, 0.4)
    torches = []
    for d in (-1, 1):
        for k, f in enumerate((0.25, 0.6, 1.0)):
            tx = cx + d * (180 + 300 * f)
            ty = fy + 60 + 260 * f
            h = 120 + 120 * f
            pen(sk, seg((tx, ty), (tx, ty - h)), 2.4 + f)
            ln(sk, poly((tx - 14 * (0.6 + f), ty - h), (tx, ty - h - 16 * (0.6 + f)), (tx + 14 * (0.6 + f), ty - h)), w=2.0)
            torches.append((tx, ty - h - 12 * (0.6 + f)))
    if lights:
        for (tx, ty) in torches:
            sk.glow(ellpoly(tx, ty - 10, 150, 130, 20), a=0.55)
        _glow(sk, cx, fy - 120, 380, 0.45)
    an.update(door=(cx, fy - 8), torches=torches, crowd=(cx, fy + 160), ground=lambda x: float(fy + 160), night=0.75,
              glows=[(t[0], t[1] - 10, 150) for t in torches], bounds=(x0, x1, 0, 1080), cols=tf['cols'])
    an['dyn'] = {'torches': lambda u, k=1.0, L=R.L0 + 5: sum([fire_items(t[0], t[1], u, s=0.7 + 0.3 * (i % 3) / 2, k=k, L=L, tongues=2, glow=False, seed=i)
                                                              for i, t in enumerate(torches)], [])}
    return R.finish(an)


def _sw_hall(sk, R, x0, W, an, ruin=False, lights=True):
    """the Telesterion interior (or its ruin): rows of columns, tiered steps along both walls, the centre left blank"""
    rng = sk.rng
    x1 = x0 + W
    cx = x0 + W * 0.5
    bx0, bx1, by0, by1 = cx - W * 0.17, cx + W * 0.17, 330, 820      # the blank
    hor = 560
    R.L(0)
    if not ruin:
        # back wall and ceiling dark; the wash leaves an oval of bare paper at the centre (a polygon with a slit hole)
        for j, (gr, ga) in enumerate([(0, 0.25), (40, 0.12), (90, 0.08)]):
            wash(sk, _holed(rect(x0 - 100, -100, x1 + 100, 1200), (cx, (by0 + by1) / 2), (bx1 - bx0) / 2 + gr, (by1 - by0) / 2 + gr),
                 UMBERW, ga, k=j)
        pen(sk, seg((x0 - 100, 140), (bx0 - 40, 140)), 2.6)
        pen(sk, seg((bx1 + 40, 140), (x1 + 100, 140)), 2.6)
        for k in range(10):
            xx = x0 + k * W / 9.0
            if bx0 - 60 < xx < bx1 + 60:
                continue
            flick(sk, seg((xx, -20), (xx, 140)), w=2.0, a=0.6)
    else:
        sky(sk, x0 - 200, x1 + 200, -100, 420, SKYW, 0.35)
        cloud(sk, x0 + W * 0.12, 120, 0.8, a=0.5)
        cloud(sk, x0 + W * 0.88, 90, 0.7, a=0.5)
        inside = lambda x, y: ((x - cx) / ((bx1 - bx0) / 2 + 20)) ** 2 + ((y - (by0 + by1) / 2) / ((by1 - by0) / 2 + 20)) ** 2 < 1
        P_ = smooth((x0 - 200, 380), (x0 + W * 0.15, 300), (cx - 120, 330), (cx + 140, 316), (x0 + W * 0.85, 290), (x1 + 200, 350))
        for Q in _clip_out(P_, inside):
            pen(sk, Q, 3.2)
        ex, ey, erx, ery = cx, (by0 + by1) / 2, (bx1 - bx0) / 2 + 20, (by1 - by0) / 2 + 20
        th = np.array([90 * min(1.0, max(0.0, (math.sqrt(((p[0] - ex) / erx) ** 2 + ((p[1] + 60 - ey) / ery) ** 2) - 1.0) / 0.5)) for p in P_])
        band = np.vstack([P_, (P_ + np.stack([np.zeros(len(P_)), th], 1))[::-1]])
        wash(sk, band, STONE, 0.3)
    # tiered steps up both side walls: diagonal tiers rising toward the viewer's sides
    R.L(1)
    for side in (-1, 1):
        for k in range(8):
            f = k / 8.0
            xa = cx + side * (W * 0.2 + W * 0.33 * f)
            xb = cx + side * (W * 0.2 + W * 0.33 * (f + 1 / 8.0))
            ya = by1 - 10 + k * 34
            if ruin and rng.random() < 0.2:
                continue
            P = np.array([(xa, ya), (x1 + 200 if side > 0 else x0 - 200, ya)])
            ln(sk, P, w=2.2, a=0.85)
            ln(sk, seg((xa, ya), (xa, ya + 34)), w=1.6, a=0.7)
            hatch_lines(sk, np.array([(xa, ya + 2), (x1 + 200 if side > 0 else x0 - 200, ya + 2), (x1 + 200 if side > 0 else x0 - 200, ya + 14), (xa, ya + 14)]), ang=0, sp=5, w=1.0, a=0.3, total=0.05)
        st = np.array([(cx + side * W * 0.2, by1 - 10), (x1 + 200 if side > 0 else x0 - 200, by1 - 10), (x1 + 200 if side > 0 else x0 - 200, 1300), (cx + side * W * 0.53, 1300)])
        wash(sk, st, STONE, 0.35)
    # floor
    if ruin:
        G = np.vstack([[(bx0 - 30, by1)], [(bx1 + 30, by1)], [(x1 + 200, 1300)], [(x0 - 200, 1300)]])
        wash(sk, np.array([(cx - W * 0.2, by1 + 4), (cx + W * 0.2, by1 + 4), (cx + W * 0.53, 1300), (cx - W * 0.53, 1300)]), OCHRE, 0.25)
    # the forest of columns: rows receding, the central aisle (the blank) kept clear
    R.L(2)
    rows = 5
    colx = []
    for r in reversed(range(rows)):
        f = r / (rows - 1)
        sc = 1.0 - 0.62 * f
        yb = 1080 - 260 * f if not ruin else 1060 - 260 * f
        h = 980 * sc
        n = 8
        for k in range(n):
            u_ = (k + 0.5) / n
            xx = cx + (u_ - 0.5) * W * (1.3 - 0.55 * f)
            rr = 40 * sc
            if bx0 - rr * 2 < xx < bx1 + rr * 2:
                continue
            if ruin:
                bk = rng.uniform(0.08, 0.35)
                column(sk, xx, yb, h, r=rr, order='doric', wa=0.38, broken=bk, w=1.8 + sc)
            else:
                column(sk, xx, yb, h, r=rr, order='doric', wa=0.42, w=1.8 + sc)
                wash(sk, rect(xx - rr * 1.1, yb - h, xx + rr * 1.1, yb), DARK, 0.2 * (1 - f) + 0.1, k=3)
            colx.append((xx, yb))
    if ruin:
        R.L(3)
        for k in range(7):
            dx_ = rng.uniform(x0 + 60, x1 - 60)
            if bx0 - 120 < dx_ < bx1 + 120:
                continue
            dy_ = rng.uniform(900, 1060)
            r_ = rng.uniform(26, 40)
            L_ = rng.uniform(70, 120)
            drum = np.vstack([arc(dx_ + L_, dy_ - r_, r_ * 0.45, r_, -90, 90, 14), arc(dx_, dy_ - r_, r_ * 0.45, r_, 90, 270, 14)])
            sk.occ(drum)
            ln(sk, np.vstack([drum, drum[:1]]), w=2.0)
            ln(sk, ell(dx_ + L_, dy_ - r_, r_ * 0.45, r_, over=0), w=1.6)
            for j in range(3):
                flick(sk, seg((dx_ + 6, dy_ - r_ * (0.5 + 0.5 * j)), (dx_ + L_ - 6, dy_ - r_ * (0.5 + 0.5 * j))), w=1.0, a=0.45)
            wash(sk, drum, STONE, 0.42)
        for _ in range(int(W / 25)):
            gx = rng.uniform(x0 - 100, x1 + 100)
            gy = rng.uniform(by1 + 20, 1100)
            if bx0 - 40 < gx < bx1 + 40 and gy < by1 + 120:
                continue
            grass(sk, gx, gy, h=rng.uniform(14, 34), a=0.6)
    an.update(blank=(bx0, by0, bx1, by1), ground=lambda x: 1000.0, bounds=(x0, x1, 0, 1080), crowd=(cx, 1000),
              night=0.0 if ruin else 0.7)
    if not ruin:
        an['glows'] = [(cx, (by0 + by1) / 2, W * 0.2)]
        if lights:
            sk.on(R.L0)
            sk.glow(ellpoly(cx, (by0 + by1) / 2, (bx1 - bx0) / 2 - 20, (by1 - by0) / 2 - 20, 40), a=1.0, dur=1.0)
            sk.on(R.L0 + 1)
            sk.glow(ellpoly(cx, (by0 + by1) / 2, (bx1 - bx0) / 2 + 30, (by1 - by0) / 2 + 30, 40), a=0.6, dur=1.0)
            sk.on(R.L0 + 2)
            sk.glow(ellpoly(cx, (by0 + by1) / 2 + 80, W * 0.36, 360, 30), a=0.35, dur=1.0)
        an['dyn'] = {'blank_light': lambda u, k=1.0, L=R.L0 + 5: [('w', ellpoly(cx, (by0 + by1) / 2, (bx1 - bx0) / 2 - 20, (by1 - by0) / 2 - 20, 40), GLOW, k, L)]}
    return R.finish(an)


def set_frieze(sk, variant='band', t0=0.0, pre=False, x0=0, width=1920, layer=0, speed=None, dur=None, book=False,
               seed=131, y0=250, height=580):
    """S13 the vase frieze: a long horizontal terracotta band like the painted zone of a black-figure pot, a meander
    border above and below (black on terracotta), a ground line the figures stand on. Compose scenes in it with
    frieze_figure(sk, kind, x, fr=anchors, ...). World x0..x0+width (any length: 4000 for a long slide), band y0..y0+height.
    variants: 'band' (default), 'garden' (a pomegranate tree in black figure at the band's centre for Proserpina's garden)
    anchors: base (y of the figure ground line), top (y of the band's inner top), fig_layer (layer for the black figures;
             their incisions go on fig_layer + 1), band (x0, y0, x1, y1), scale (figure scale for frieze_figure),
             ground, tree (garden)"""
    R = _Run(sk, t0, pre, layer, speed, dur, book, seed)
    W = width
    x1 = x0 + W
    an = {}
    yA, yB = y0, y0 + height
    bh = 34
    # paper outside, the band in terracotta (the band wash sits on layer+1, above the black figures, so incisions show clay)
    R.L(0)
    pen(sk, seg((x0 - 100, yA), (x1 + 100, yA)), 3.0)
    pen(sk, seg((x0 - 100, yB), (x1 + 100, yB)), 3.0)
    R.L(3)
    meander(sk, x0 - 80, x1 + 80, yA + 12, h=bh, w=2.4, a=1.0)
    meander(sk, x0 - 80, x1 + 80, yB - 12 - bh, h=bh, w=2.4, a=1.0)
    base = yB - 12 - bh - 26
    top = yA + 12 + bh + 26
    ln(sk, seg((x0 - 100, base), (x1 + 100, base)), w=3.0, wob=0.2)
    ln(sk, seg((x0 - 100, top), (x1 + 100, top)), w=2.0, wob=0.2)
    R.L(1)
    wash(sk, rect(x0 - 100, yA, x1 + 100, yB), TERRA, 0.62)
    wash(sk, rect(x0 - 100, yA, x1 + 100, yA + 40), TERRA, 0.15, k=1)
    wash(sk, rect(x0 - 100, yB - 40, x1 + 100, yB), TERRA, 0.15, k=2)
    # the black glaze bands just outside the meanders
    R.L(3)
    sk.inkfill(rect(x0 - 100, yA - 22, x1 + 100, yA - 6), a=0.92, dur=0.6)
    sk.inkfill(rect(x0 - 100, yB + 6, x1 + 100, yB + 22), a=0.92, dur=0.6)
    scale = (base - top) / 390.0
    an.update(base=base, top=top, fig_layer=layer + 0, band=(x0, yA, x1, yB), scale=scale, ground=lambda x: float(base),
              bounds=(x0, x1, yA - 40, yB + 40), night=0.0)
    if variant == 'garden':
        an['tree'] = (x0 + W * 0.5, base)
        frieze_figure(sk, 'tree', x0 + W * 0.5, fr=an)
    return R.finish(an)


def _incise(sk, P, w=2.4, L=None):
    """an incised line: an occluder strip on the layer above the black figure, so the terracotta shows through"""
    P = np.asarray(P, float)
    if len(P) < 2:
        return
    Ls = sk.layer
    if L is not None:
        sk.on(L)
    sk.occ(strip(P, w), dur=0.2)
    sk.on(Ls)


def _limb(sk, P, w, a=1.0):
    """a black-figure limb: a thick ink stroke"""
    sk.add(np.asarray(P, float), w=w, a=a, wob=0.2, speed=2200)


def _head(sk, x, y, s, f=1, beard=False, hair='bun', helmet=False, L2=None, female=False):
    """a black-figure head in profile facing +x*f, centre (x, y); incised eye, ear, hair line"""
    r = 17 * s
    sk.inkfill(ellpoly(x, y, r, r * 1.08, 22), a=1.0, dur=0.3)
    nose = np.array([(x + f * r * 0.75, y - r * 0.4), (x + f * r * 1.32, y + r * 0.12), (x + f * r * 0.8, y + r * 0.35)])
    sk.inkfill(nose, a=1.0, dur=0.3)
    chin = np.array([(x + f * r * 0.3, y + r * 0.6), (x + f * r * 0.95, y + r * 0.55), (x + f * r * 0.7, y + r * 1.05), (x, y + r * 1.0)])
    sk.inkfill(chin, a=1.0, dur=0.3)
    if beard:
        sk.inkfill(np.array([(x - f * r * 0.2, y + r * 0.4), (x + f * r * 0.85, y + r * 0.6), (x + f * r * 0.6, y + r * 1.9), (x - f * r * 0.1, y + r * 1.5)]), a=1.0, dur=0.3)
    if hair == 'bun':
        sk.inkfill(ellpoly(x - f * r * 0.95, y - r * 0.25, r * 0.55, r * 0.5, 14), a=1.0, dur=0.3)
    if hair == 'long':
        sk.inkfill(np.array([(x - f * r * 0.6, y - r * 0.6), (x - f * r * 1.2, y + r * 0.3), (x - f * r * 1.0, y + r * 2.4), (x - f * r * 0.3, y + r * 2.2), (x - f * r * 0.1, y + r * 0.6)]), a=1.0, dur=0.3)
    L2 = L2 if L2 is not None else sk.layer + 1
    # incisions: eye, hairline, ear (black figure: women's skin was white over black - we keep the clay incision only)
    _incise(sk, ell(x + f * r * 0.45, y - r * 0.12, r * 0.22, r * 0.1, over=0), w=1.8, L=L2)
    _incise(sk, arc(x - f * r * 0.05, y - r * 0.05, r * 0.85, r * 0.9, 200 if f > 0 else -20, 290 if f > 0 else -110, 10), w=1.8, L=L2)
    if beard:
        _incise(sk, seg((x + f * r * 0.1, y + r * 0.8), (x + f * r * 0.5, y + r * 1.6)), w=1.6, L=L2)
    if helmet:
        sk.inkfill(np.array([(x - f * r * 1.1, y - r * 0.2), (x - f * r * 0.6, y - r * 1.5), (x + f * r * 0.6, y - r * 1.3), (x + f * r * 0.9, y - r * 0.5)]), a=1.0)
    if female:
        _incise(sk, seg((x - f * r * 0.7, y - r * 0.7), (x + f * r * 0.6, y - r * 0.95)), w=1.6, L=L2)


def _fr_limb(sk, pts, w0, w1, a=1.0):
    """a tapered black-figure limb (a filled shape, thick at the top, slim at the end) through pts"""
    S = smooth(*[tuple(p) for p in pts])
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(S, axis=0).T))])
    t = d / max(1e-6, d[-1])
    wv = (w0 + (w1 - w0) * t) / 2.0
    T = np.gradient(S, axis=0)
    T = T / (np.hypot(T[:, 0], T[:, 1])[:, None] + 1e-9)
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    A, B = S + N * wv[:, None], S - N * wv[:, None]
    end = S[-1] + T[-1] * wv[-1] * 0.6
    sk.inkfill(np.vstack([A, [end], B[::-1]]), a=a, dur=0.25)


# one black-figure horse: (body outline, legs) in local coords facing +x, the band's base at y = 0
_FR_HORSE = [(-104, -164), (-100, -184), (-84, -198), (-40, -204), (20, -206), (40, -212), (62, -240), (80, -272),
             (94, -292), (96, -314), (106, -298), (118, -290), (134, -264), (144, -248), (138, -236), (122, -238),
             (106, -248), (94, -234), (86, -208), (84, -180), (76, -156), (62, -136), (10, -128), (-50, -130),
             (-86, -140)]
_FR_LEGS = {
    # (fore near, fore far, hind near, hind far): each a list of joint points, hoof last
    # chariot horses at full stretch as the painters drew them: fore legs raised and reaching, hind legs driving
    # off the ground line
    'gallop_a': ([(70, -150), (100, -124), (114, -96), (130, -88)], [(58, -146), (90, -140), (118, -128), (138, -122)],
                 [(-82, -150), (-96, -110), (-118, -60), (-126, -4)], [(-68, -146), (-74, -104), (-94, -58), (-96, -4)]),
    'gallop_b': ([(66, -150), (96, -136), (120, -114), (136, -108)], [(58, -146), (80, -112), (80, -80), (96, -70)],
                 [(-80, -150), (-90, -104), (-104, -58), (-108, -4)], [(-68, -146), (-84, -108), (-112, -72), (-130, -54)]),
    'walk': ([(64, -150), (72, -96), (68, -50), (74, -4)], [(54, -146), (46, -96), (48, -50), (40, -4)],
             [(-82, -150), (-76, -100), (-94, -54), (-88, -4)], [(-68, -146), (-58, -100), (-72, -52), (-62, -4)]),
}


def _fr_horse(sk, H, sc, gait='gallop_a', L2=None, mule=False, incise=True, far=False):
    """a black-figure horse (or mule) at the local->frame map H: the body and head as one silhouette, jointed legs
    (forearm thick, cannon slim, a hoof), a flowing tail; incised eye, mane, shoulder and harness lines"""
    legs = _FR_LEGS[gait]
    for k_, L in enumerate(legs):
        _fr_limb(sk, [H(*q) for q in L], 17 * sc if k_ in (0, 1) else 19 * sc, 7 * sc)
    body = smooth(*[H(*q) for q in _FR_HORSE + _FR_HORSE[:1]], n=4)
    sk.inkfill(body, a=1.0)
    if mule:
        sk.inkfill(np.array([H(100, -296), H(96, -336), H(110, -300)]), a=1.0)       # the long ear
    tail = smooth(H(-102, -180), H(-128, -184), H(-150, -160), H(-158, -126), H(-148, -132), H(-136, -152), H(-112, -164))
    sk.inkfill(tail, a=1.0)
    if incise:
        _incise(sk, ell(*H(118, -276), 4 * sc, 3 * sc, over=0), w=1.5, L=L2)                 # eye
        _incise(sk, smooth(H(92, -286), H(70, -252), H(50, -222)), w=1.5, L=L2)              # mane edge
        for j in range(4):
            _incise(sk, seg(H(86 - j * 9, -280 + j * 14), H(74 - j * 9, -276 + j * 14)), w=1.2, L=L2)
        _incise(sk, smooth(H(78, -186), H(66, -160), H(70, -140)), w=1.4, L=L2)              # shoulder
        _incise(sk, smooth(H(-70, -192), H(-88, -166), H(-80, -144)), w=1.4, L=L2)          # haunch
        _incise(sk, smooth(H(40, -208), H(70, -190), H(84, -170)), w=1.6, L=L2)              # breast band
        _incise(sk, smooth(H(110, -292), H(124, -258), H(138, -244)), w=1.2, L=L2)          # bridle
    if far:
        # the far horse's neck line stays readable where the near horse overlaps it
        _incise(sk, smooth(H(60, -232), H(82, -196), H(84, -170)), w=1.8, L=L2)


def frieze_figure(sk, kind, x, y=None, s=1.0, f=1, fr=None, t0=None, k=1.0):
    """a black-figure silhouette in the frieze, standing on y (default: the band's base line), facing +x*f.
    kinds: 'venus' (a goddess, arm out instructing), 'cupid' (a winged boy drawing his bow), 'jupiter' (enthroned with
    sceptre), 'dis_chariot' (Dis in his four-horse chariot carrying Proserpina), 'ceres' (striding with a torch),
    'proserpina' (a girl, arm raised, flowers spilling), 'proserpina_pick' (reaching up to the fruit), 'ascalaphus'
    (a man pointing), 'owl' ('ascalaphus' at k=1 turns into the owl: k 0..1 morph through a hunched figure),
    'tree' (a pomegranate tree in black figure, fruits incised), 'wedding' (a cart drawn by a mule with bride and groom),
    'torchbearer' (the bride's mother with two torches), 'dis_consoling' (the dark god wiping her tears with his cloak).
    Draw on fr['fig_layer']; incisions go one layer up. s multiplies fr['scale']. Returns key points (hand, torch, head...)."""
    sc = (fr['scale'] if fr else 1.0) * s
    yb = y if y is not None else (fr['base'] if fr else 900)
    Ls = sk.layer
    FL = fr['fig_layer'] if fr else Ls
    sk.on(FL)
    if t0 is not None:
        sk.at(t0)
    L2 = FL + 1
    out = {}

    def P(dx, dy):
        return (x + f * dx * sc, yb + dy * sc)

    def person(dress='long', head_y=-262, beard=False, hair='bun', stride=0.0, female=True, arms=()):
        # torso and dress
        neck = P(4, head_y + 22)
        sh_b, sh_f = P(-16, head_y + 46), P(18, head_y + 44)
        waist = (P(-14, -150), P(16, -150))
        torso = np.array([P(-17, head_y + 56), P(-14, head_y + 44), P(-8, head_y + 40), P(10, head_y + 39),
                          P(17, head_y + 42), P(21, head_y + 49), P(21, head_y + 56), waist[1], waist[0]])
        sk.inkfill(torso, a=1.0, dur=0.3)                # rounded shoulders (fix round 4)
        if dress == 'long':
            skirt = np.array([waist[0], waist[1], P(34 + stride * 40, -4), P(-30 - stride * 30, -4)])
            sk.inkfill(skirt, a=1.0, dur=0.3)
            for j in range(3):
                _incise(sk, seg(P(-6 + j * 12, -140), P(-12 + j * 18 + stride * 10, -14)), w=1.8, L=L2)
            sk.inkfill(np.array([P(28 + stride * 40, -6), P(54 + stride * 40, -6), P(50 + stride * 40, 0), P(26 + stride * 40, 0)]), a=1.0)
        else:   # short tunic and legs
            sk.inkfill(np.array([waist[0], waist[1], P(26, -96), P(-24, -96)]), a=1.0, dur=0.3)
            _limb(sk, [P(8, -100), P(28 + stride * 30, -52), P(34 + stride * 50, -4)], 13 * sc)
            _limb(sk, [P(-6, -100), P(-18 - stride * 20, -52), P(-30 - stride * 40, -4)], 13 * sc)
            sk.inkfill(np.array([P(30 + stride * 50, -8), P(52 + stride * 50, -6), P(50 + stride * 50, 0), P(28 + stride * 50, 0)]), a=1.0)
            _incise(sk, seg(P(-20, -100), P(22, -100)), w=1.8, L=L2)
        _limb(sk, [neck, P(4, head_y + 40)], 13 * sc)
        _head(sk, *P(6, head_y), sc, f=f, beard=beard, hair=hair, L2=L2, female=female)
        hands = []
        for (sh, pts) in arms:
            base_ = sh_f if sh == 'f' else sh_b
            Pl = [base_] + [P(*q) for q in pts]
            _limb(sk, Pl, 11 * sc)
            hands.append(Pl[-1])
        _incise(sk, seg(P(-12, head_y + 50), P(14, head_y + 48)), w=1.6, L=L2)
        return hands

    if kind == 'venus':
        h = person(arms=(('f', [(40, -190), (78, -214)]), ('b', [(-8, -170), (6, -150)])))
        out['hand'] = h[0]
        out['head'] = P(6, -262)
    elif kind == 'cupid':
        # a small winged boy, kneeling to draw the bow at +x
        sk.inkfill(np.array([P(-10, -150), P(22, -150), P(18, -80), P(-14, -80)]), a=1.0)
        _limb(sk, [P(10, -84), P(42, -60), P(40, -4)], 13 * sc)
        _limb(sk, [P(-6, -84), P(-30, -40), P(-56, -4)], 13 * sc)
        _head(sk, *P(6, -172), sc * 0.85, f=f, hair='none', L2=L2)
        wing = smooth(P(-6, -148), P(-30, -196), P(-70, -236), P(-104, -244), P(-96, -222), P(-112, -210), P(-98, -192),
                      P(-110, -176), P(-90, -162), P(-96, -146), P(-70, -136), P(-40, -118), P(-6, -120), n=4)
        sk.inkfill(wing, a=1.0)
        for j in range(4):
            _incise(sk, quad(P(-18, -136 + j * 2), P(-50 - j * 6, -170 + j * 8), P(-88 - j * 4, -226 + j * 22)), w=1.5, L=L2)
        _limb(sk, [P(18, -140), P(60, -130), P(96, -132)], 10 * sc)
        # the drawing hand at the string, the arm short and straight against the chest (fix round 4: no folded V)
        _limb(sk, [P(10, -140), P(26, -136), P(40, -132)], 10 * sc)
        bow = arc(*P(96, -132), 18 * sc, 70 * sc, -80, 80, 14)
        if f < 0:
            bow = arc(*P(96, -132), 18 * sc, 70 * sc, 100, 260, 14)
        sk.add(bow, w=4 * sc, a=1.0, wob=0.1)
        sk.add(np.array([bow[0], P(40, -132), bow[-1]]), w=1.6, a=1.0, wob=0.05)
        sk.add(np.array([P(40, -132), P(110, -132)]), w=2.4, a=1.0, wob=0.05)
        out['arrow'] = P(110, -132)
        out['head'] = P(6, -172)
    elif kind == 'jupiter':
        # enthroned: a block throne, seated figure, sceptre
        sk.inkfill(np.array([P(-60, -150), P(-40, -150), P(-40, 0), P(-60, 0)]), a=1.0)
        sk.inkfill(np.array([P(-70, -300), P(-50, -300), P(-46, -150), P(-66, -150)]), a=1.0)
        sk.inkfill(np.array([P(-60, -160), P(50, -160), P(50, -140), P(-60, -140)]), a=1.0)
        _limb(sk, [P(40, -150), P(46, -4)], 10 * sc)
        torso = np.array([P(-40, -270), P(-4, -272), P(10, -150), P(-46, -150)])
        sk.inkfill(torso, a=1.0)
        sk.inkfill(np.array([P(-46, -160), P(40, -160), P(60, -100), P(60, -6), P(30, -6), P(20, -110), P(-46, -130)]), a=1.0)
        _incise(sk, seg(P(-30, -150), P(50, -136)), w=1.8, L=L2)
        _incise(sk, seg(P(40, -110), P(42, -12)), w=1.6, L=L2)
        _limb(sk, [P(-20, -296), P(-20, -276)], 13 * sc)
        _head(sk, *P(-14, -310), sc, f=f, beard=True, hair='bun', L2=L2, female=False)
        _limb(sk, [P(-4, -260), P(30, -232), P(54, -250)], 11 * sc)
        sk.add(np.array([P(54, -340), P(56, -4)]), w=4 * sc, a=1.0, wob=0.05)
        sk.inkfill(ellpoly(*P(54, -346), 7 * sc, 9 * sc, 10), a=1.0)
        _limb(sk, [P(-30, -250), P(-10, -200), P(20, -196)], 11 * sc)
        out['hand'] = P(54, -250)
        out['head'] = P(-14, -310)
    elif kind in ('dis_chariot', 'wedding'):
        # a pair of horses (far one set back and up, its stride different) or one mule, then the car with its wheel
        if kind == 'dis_chariot':
            team = [((196, -18), 'gallop_b', True), ((150, 0), 'gallop_a', False)]
        else:
            team = [((150, 0), 'walk', False)]
        mouths = []
        for (ox_, oy_), gait, far in team:
            def H(dx, dy, ox_=ox_, oy_=oy_):
                return P(dx + ox_, dy + oy_)
            _fr_horse(sk, H, sc, gait, L2=L2, mule=kind == 'wedding', far=far)
            mouths.append(H(140, -242))
        yoke = P(150 + 40, -206)
        sk.add(np.array([P(0, -130), yoke]), w=5 * sc, a=1.0, wob=0.05)
        # the car
        car = np.array([P(-80, -110), P(10, -110), P(14, -180), P(-6, -184), P(-20, -130), P(-80, -126)])
        sk.inkfill(car, a=1.0)
        wc = P(-40, -60)
        sk.add(ell(wc[0], wc[1], 56 * sc, 56 * sc), w=8 * sc, a=1.0, wob=0.1)
        for j in range(4):
            ang = j * math.pi / 4
            sk.add(np.array([(wc[0] - math.cos(ang) * 52 * sc, wc[1] - math.sin(ang) * 52 * sc), (wc[0] + math.cos(ang) * 52 * sc, wc[1] + math.sin(ang) * 52 * sc)]), w=4 * sc, a=1.0, wob=0.05)
        if kind == 'dis_chariot':
            # Dis standing, reins forward; Proserpina held, one arm raised
            sk.inkfill(np.array([P(-50, -290), P(-10, -294), P(0, -120), P(-64, -120)]), a=1.0)
            _limb(sk, [P(-30, -310), P(-30, -290)], 13 * sc)
            _head(sk, *P(-24, -326), sc, f=f, beard=True, hair='bun', L2=L2, female=False)
            _limb(sk, [P(-10, -270), P(50, -244), P(110, -224)], 10 * sc)       # the rein arm, long and straight
            for m in mouths:
                sk.add(smooth(P(110, -224), ((P(110, -224)[0] + m[0]) / 2, (P(110, -224)[1] + m[1]) / 2 + 10 * sc), m),
                       w=1.6, a=1.0, wob=0.05)
            # Proserpina held at his side, leaning back
            sk.inkfill(np.array([P(-110, -280), P(-80, -284), P(-56, -160), P(-120, -150)]), a=1.0)
            sk.inkfill(np.array([P(-120, -170), P(-60, -170), P(-40, -120), P(-130, -116)]), a=1.0)
            _limb(sk, [P(-96, -300), P(-96, -284)], 12 * sc)
            _head(sk, *P(-100, -314), sc * 0.95, f=-f, hair='long', L2=L2, female=True)
            # her flung arm: one long, nearly straight line up and back (fix round 4: no kink at the elbow)
            _limb(sk, [P(-100, -270), P(-128, -330), P(-150, -390)], 10 * sc)
            _limb(sk, [P(-44, -260), P(-80, -220)], 10 * sc)
            out['hand_raised'] = P(-150, -390)
            out['head'] = P(-24, -326)
        else:
            # bride (veiled) and groom side by side on the cart
            for (dx, beard, veil) in ((-60, False, True), (-20, True, False)):
                sk.inkfill(np.array([P(dx - 20, -280), P(dx + 18, -282), P(dx + 24, -120), P(dx - 26, -120)]), a=1.0)
                _limb(sk, [P(dx, -300), P(dx, -280)], 12 * sc)
                _head(sk, *P(dx + 4, -314), sc * 0.95, f=f, beard=beard, hair='long' if veil else 'bun', L2=L2, female=veil)
                if veil:
                    sk.inkfill(np.array([P(dx - 10, -336), P(dx - 40, -300), P(dx - 46, -200), P(dx - 20, -210)]), a=1.0)
                    _incise(sk, seg(P(dx - 14, -330), P(dx - 40, -210)), w=1.6, L=L2)
            out['bride'] = P(-56, -314)
    elif kind == 'ceres':
        h = person(stride=0.5, arms=(('f', [(44, -200), (70, -250)]), ('b', [(-20, -190), (-36, -230)])))
        for hand in h:
            sk.add(np.array([hand, (hand[0] + f * 8 * sc, hand[1] - 60 * sc)]), w=6 * sc, a=1.0, wob=0.05)
        out['torch'] = (h[0][0] + f * 8 * sc, h[0][1] - 64 * sc)
        out['torch2'] = (h[1][0] + f * 8 * sc, h[1][1] - 64 * sc)
        for tp in (out['torch'], out['torch2']):
            sk.redfill(flame_poly(tp[0], tp[1] + 4 * sc, 0.6 * sc), a=0.95)
        out['head'] = P(6, -262)
    elif kind == 'torchbearer':
        h = person(stride=0.3, arms=(('f', [(40, -200), (60, -240)]), ('b', [(-14, -196), (-20, -236)])))
        for hand in h:
            sk.add(np.array([hand, (hand[0], hand[1] - 60 * sc)]), w=6 * sc, a=1.0, wob=0.05)
        out['torch'] = (h[0][0], h[0][1] - 64 * sc)
        out['torch2'] = (h[1][0], h[1][1] - 64 * sc)
        for tp in (out['torch'], out['torch2']):
            sk.redfill(flame_poly(tp[0], tp[1] + 4 * sc, 0.6 * sc), a=0.95)
    elif kind == 'proserpina':
        h = person(stride=0.4, hair='long', arms=(('b', [(-30, -240), (-44, -320)]), ('f', [(30, -190), (40, -150)])))
        out['hand_raised'] = h[0]
        out['flowers'] = P(40, -150)
        # flowers spilling from the fold of her tunic
        for j in range(6):
            fx, fy = P(46 + j * 10, -150 + j * 20)
            sk.inkfill(ellpoly(fx, fy, 6 * sc, 6 * sc, 10), a=1.0)
            _incise(sk, ell(fx, fy, 2.5 * sc, 2.5 * sc, over=0), w=1.4, L=L2)
    elif kind == 'proserpina_pick':
        h = person(hair='long', arms=(('f', [(40, -270), (60, -330)]), ('b', [(10, -200), (30, -190)])))
        out['hand'] = h[0]
    elif kind in ('ascalaphus', 'owl'):
        m = 1.0 if kind == 'owl' else min(1.0, max(0.0, k)) if kind == 'ascalaphus' and k < 1 else 0.0
        m = 1.0 if kind == 'owl' else 0.0
        if kind == 'ascalaphus' and 0 < k < 1:
            m = k
        if m < 0.5:
            hump = m * 2
            sk.inkfill(np.array([P(-22, -236 + 60 * hump), P(-16, -248 + 60 * hump), P(-6, -252 + 62 * hump),
                                 P(10, -252 + 66 * hump), P(20, -246 + 70 * hump), P(24, -234 + 70 * hump),
                                 P(26, -96), P(-24, -96)]), a=1.0)
            sk.inkfill(np.array([P(-22, -110), P(24, -110), P(28, -70), P(-26, -70)]), a=1.0)
            _limb(sk, [P(8, -76), P(14, -40), P(20, -4)], 12 * sc)
            _limb(sk, [P(-6, -76), P(-12, -40), P(-20, -4)], 12 * sc)
            _limb(sk, [P(2, -284 + 60 * hump), P(2, -262 + 60 * hump)], 12 * sc)
            _head(sk, *P(6, -298 + 70 * hump), sc, f=f, beard=True, hair='bun', L2=L2, female=False)
            # pointing up at the tree in one straight line from the shoulder (fix round 4, build 10: the level arm
            # beside the upright neck read as a right angle)
            _limb(sk, [P(16, -236 + 60 * hump), P(58, -262 + 50 * hump), P(100 - 20 * hump, -290 + 60 * hump)], 10 * sc)
            out['hand'] = P(100 - 20 * hump, -290 + 60 * hump)
        else:
            g = (m - 0.5) * 2
            ob = ellpoly(*P(0, -110 - 40 * (1 - g)), 46 * sc, 80 * sc, 26)
            sk.inkfill(ob, a=1.0)
            hd = ellpoly(*P(4, -206 - 30 * (1 - g)), 40 * sc, 34 * sc, 20)
            sk.inkfill(hd, a=1.0)
            for d in (-1, 1):
                sk.inkfill(np.array([P(4 + d * 26, -232), P(4 + d * 36, -262), P(4 + d * 12, -238)]), a=1.0)
                _incise(sk, ell(*P(4 + d * 16, -210), 11 * sc, 11 * sc, over=0), w=2.0, L=L2)
            _incise(sk, poly(P(-2, -198), P(4, -186), P(10, -198)), w=1.8, L=L2)
            for j in range(4):
                _incise(sk, arc(*P(0, -140 + j * 22), 30 * sc, 10 * sc, 20, 160, 10), w=1.6, L=L2)
            for d in (-1, 1):
                _limb(sk, [P(d * 14, -36), P(d * 16, -2)], 7 * sc)
            out['head'] = P(4, -206)
    elif kind == 'tree':
        sk.add(smooth(P(0, 0), P(-6, -120), P(10, -220)), w=16 * sc, a=1.0, wob=0.1)
        for (a_, b_) in [((0, -150), (-90, -240)), ((6, -180), (100, -250)), ((8, -210), (-20, -320))]:
            sk.add(quad(P(*a_), P((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2 - 20), P(*b_)), w=9 * sc, a=1.0, wob=0.1)
        rng = np.random.default_rng(4)
        fr_ = []
        crown = []
        m = 18
        for j in range(m):
            t = 2 * math.pi * j / m
            rr = 1 + (0.12 if j % 2 else -0.04)
            crown.append(P(math.cos(t) * 150 * rr, -300 + math.sin(t) * 72 * rr))
        Cr = smooth(*(crown + crown[:3]), n=4)
        sk.inkfill(Cr, a=1.0)
        for j in range(16):
            lx, ly = P(rng.uniform(-120, 120), rng.uniform(-340, -262))
            ang = rng.uniform(-0.8, 0.8)
            _incise(sk, np.array([(lx - 12 * sc * math.cos(ang), ly - 12 * sc * math.sin(ang)), (lx + 12 * sc * math.cos(ang), ly + 12 * sc * math.sin(ang))]), w=1.3, L=L2)
        for j in range(6):
            fx, fy = P(-120 + j * 48 + rng.uniform(-10, 10), -232 + rng.uniform(-6, 16))
            sk.inkfill(ellpoly(fx, fy, 15 * sc, 15 * sc, 16), a=1.0)
            sk.inkfill(np.array([(fx - 5 * sc, fy - 13 * sc), (fx, fy - 22 * sc), (fx + 5 * sc, fy - 13 * sc)]), a=1.0)
            _incise(sk, arc(fx, fy, 10 * sc, 10 * sc, 200, 340, 8), w=1.4, L=L2)
            fr_.append((fx, fy))
        out['fruits'] = fr_
    elif kind == 'dis_consoling':
        # Dis seated, drawing his cloak to the girl's face; she sits beside him, head bowed
        sk.inkfill(np.array([P(-120, -150), P(60, -150), P(60, -130), P(-120, -130)]), a=1.0)
        _limb(sk, [P(-110, -140), P(-110, -4)], 9 * sc)
        _limb(sk, [P(50, -140), P(50, -4)], 9 * sc)
        sk.inkfill(np.array([P(-90, -280), P(-50, -282), P(-30, -150), P(-100, -150)]), a=1.0)
        _limb(sk, [P(-70, -300), P(-70, -282)], 12 * sc)
        _head(sk, *P(-66, -314), sc, f=f, beard=True, hair='bun', L2=L2, female=False)
        cloak = np.array([P(-50, -270), P(20, -240), P(40, -200), P(-20, -160)])
        sk.inkfill(cloak, a=1.0)
        _limb(sk, [P(-40, -260), P(-4, -254), P(28, -258)], 10 * sc)
        sk.inkfill(np.array([P(10, -250), P(46, -252), P(52, -150), P(0, -150)]), a=1.0)
        _limb(sk, [P(30, -268), P(32, -250)], 11 * sc)
        _head(sk, *P(40, -264), sc * 0.95, f=-f, hair='long', L2=L2, female=True)
        sk.inkfill(np.array([P(-20, -150), P(60, -150), P(70, -6), P(-10, -6)]), a=1.0)
        _incise(sk, seg(P(-40, -260), P(20, -236)), w=1.6, L=L2)
    sk.on(Ls)
    return out


def _holed(outer, c, rx, ry, n=48):
    """a polygon covering `outer` (4 corners) with an elliptical hole, joined by a hair-thin slit"""
    E = arc(c[0], c[1], rx, ry, 270, -90, n)          # from the top point round and back to it
    top = (c[0], outer[0][1])
    return np.vstack([[top], outer[1:2], outer[2:3], outer[3:4], outer[0:1], [(c[0] - 0.5, outer[0][1])],
                      [(c[0] - 0.5, c[1] - ry)], E, [(c[0] + 0.5, c[1] - ry)], [(c[0] + 0.5, outer[0][1])]])


def _clip_out(P, inside):
    """the pieces of polyline P that lie outside the region inside(x, y)"""
    out, cur = [], []
    for p in np.asarray(P, float):
        if inside(p[0], p[1]):
            if len(cur) > 1:
                out.append(np.array(cur))
            cur = []
        else:
            cur.append(p)
    if len(cur) > 1:
        out.append(np.array(cur))
    return out
