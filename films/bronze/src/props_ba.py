"""Lost Worlds film 2 (The Bronze Age Collapse): the props (the case's exhibits) and the ships.

Every prop is built ONCE as a list of pen operations in local coordinates (an Ink recorder) and can then be
  * drawn into a Sketch, inking itself in stroke by stroke from t0 (fit into dur seconds if given), or already there
    (pre=True), or
  * returned as DYNAMIC items (per frame) for anything that moves (wheels turn, oxen walk, ships bob, a wall tilts).
Pieces sit on sub-layers (layer + 0..9) so moving parts stack cleanly over the still ones.

Common call (every exhibit and ship):
    an = NAME(sk, x, y, s=1.0, ang=0.0, t0=0.0, dur=None, pre=False, layer=60, f=1, **kw)   -> anchors (screen)
    its = NAME_items(x, y, s=1.0, ang=0.0, L=60, f=1, a=1.0, **kw)                           -> dynamic items
  x, y   the object's CENTRE for flat things laid on a table (ingots, tablets, scarab, arrowheads, gears, the slice);
         its FOOT (ground / waterline centre) for things that stand (jar, sack, cart, wall, core, ships, beam)
  s      scale (sizes below are at s=1);  ang  turn in degrees (+ = clockwise);  f  1 faces +x, -1 mirrors
  an     dict of anchors in screen coords; ALWAYS an['tag'] = the point where an exhibit tag (board.py) can be tied
         on (a handle, a corner, a hole); an['box'] = (x0, y0, x1, y1); an['items'] = (i0, i1) in sk.items; an['end']
         the time the inking finishes.

Exhibits (size at s=1)
  ingot_copper   oxhide copper ingot, four handles, pitted, a verdigris bloom (250 x 160)            tag: a handle tip
  ingot_tin      tin ingot: a small grey slab with stub lugs and a whitish bloom (170 x 100)         tag: a lug
  ingot_glass    cobalt-blue glass ingot: a cake, seen three-quarter, glints (150 x 90)              tag: the rim
  scarab         a gold scarab (top view), wing cases, legs tucked, threading hole (110 x 150)       tag: the hole
  tablet_linearb a leaf-shaped Linear B tablet: ruled, syllable signs in our own hand, small MAN
                 ideograms and numerals; burnt=True darkens it (fired), broken=True chips one end (340 x 110)
  tablet_cuneiform  a pillow-shaped clay tablet, three-quarter view, rows of wedges (230 x 180)
  bronze_blade   a finished leaf-shaped bronze sword with midrib and hilt (430 x 60)                 tag: the pommel
  feathered_crown  the Sea Peoples' feathered headdress as an object: a band of discs, a fan of reeds (200 x 190)
  horned_helmet  the horned helmet with a disc between the horns (230 x 190)
  sediment_core  a split core column, striped; the dry PALE band at band=(y0, y1) shares of its height
                 (140 x 640); an['band'] = (x0, y0, x1, y1). core_mark(sk, an, t0) marks the band in the accent ink
  tree_rings     a juniper cross-section: bark, ~60 rings drawn out from the centre, radial checks; three hairline
                 rings close together (r 0.62-0.66); grow=0..1 (items) draws rings out from the centre;
                 rings_mark(sk, an, t0) traces the three rings in the accent ink (380 x 330)
  plumb_wall     a section of block wall that leans by tilt degrees (about its foot) beside a plumb line on a
                 post that stays vertical; the gap reads the lean. Animate with plumb_wall_items(tilt=...)
  grain_sack     a tied, slumped sack (150 x 170)  spill=True: grain at its foot
  grain_jar      a big storage jar (pithos) with rope bands, filled to the mouth (200 x 300); fill=0..1
  juniper_beam   a long timber beam, three-quarter, end grain with rings, adze marks, a charred end (620 x 110)
  arrowheads     four tanged leaf-shaped bronze arrowheads laid in a fan (190 x 150)
  oxcart         a box cart on SOLID (tripartite) wheels drawn by two humped oxen (600 x 260).
                 wheel= wheel turn (radians), phase= the oxen's walk (0..1). oxcart_items(x, y, s, f, u=time, ...)
                 walks it (wheels turn with distance). an['ride'] = seats for riders, an['walk'] = foot points beside
  machine        the palace 'machine': three meshing gears labelled grain, bronze, scribes (520 x 300);
                 turn= angle, broken=0..1 (a crack and a lost tooth on 'bronze', the others jam).
                 machine_items(u, x, y, s, run=(t_start, t_stop), break_at=t) turns, then stops and breaks
  bronze_items(k, x, y, s, L)   ANIMATED helper: k 0..1: copper and tin slide together (0-0.35), melt into one
                 glowing lump (0.35-0.5), a blade draws out of it (0.5-1). Also bronze_forming(sk, ...) (still at k)

Ships (waterline centre at (x, y); length ~700 at s=1; bow toward +x*f)
  ship(sk, x, y, kind, s, ...) / ship_items(kind, x, y, s, f, u=time, L, bob=1, wake=1, ...)
  kind 'merchant' (Uluburun type: crescent hull, wicker fence, boom-footed sail, steering oar, cargo),
       'sea'      (Sea Peoples' warship: bird-head stem and stern posts, crow's nest, sail brailed; feathered and
                   horned heads along the rail), 'egypt' (lion-head prow, papyrus stern, crow's nest, oars, archers'
                   heads), 'grain' (broad grain ship, sacks heaped under a net, sail set)
  kw: sail=0..1 (0 brailed up to the yard), oars=None|n, crew=True, phase (oars)
  ship_items(... u) sails: a gentle bob and pitch, oars sweep, a wake and a bow wave; sea strokes at the hull
  collision_items(u, x, y, s=1, L=60, a_kind='egypt', b_kind='sea', t_meet=2.0)  two ships close from either side
       and meet (wide, abstract): a splash, the struck ship heels, its mast falls, a shield and oar float off.

Accent: marks (core_mark, rings_mark) use the accent ink items ('r'), which this film's renderer shows in
verdigris. Washes are the house earth washes; the copper is a warm copper wash, the bronze a dull gold.
"""
import math
import numpy as np
from ink2 import seg, poly, arc, ellpoly, smooth, rot, hatch_lines, plen, bez, quad
import ink2

try:
    from sets import PRE_T
except Exception:     # pragma: no cover
    PRE_T = -900.0
from pal import WOOD, HULL, LINEN, TERRA, STONE, UMBERW, OCHRE, BRONZE, IRON, CREAMW

# ---- this module's colours (washes, multiplied into the paper)
COPPER = (184, 108, 68)
COPPER2 = (150, 84, 54)
TINW = (170, 172, 168)
GLASS = (74, 98, 150)
GOLD = (206, 166, 74)
CLAY = (204, 170, 128)
CLAY2 = (176, 136, 98)
BURNT = (96, 76, 62)
VERD = (62, 138, 120)          # verdigris (the film's accent) as a wash
GRAIN = (216, 186, 120)
JUNI = (204, 160, 112)
JUNI2 = (160, 112, 76)
SAILW = (224, 210, 182)
SEDS = [(150, 128, 104), (120, 100, 84), (176, 156, 128), (136, 116, 94), (104, 90, 78), (166, 146, 118)]
DRYW = (232, 220, 190)


# ======================================================================= the recorder
class Ink:
    """records pen operations in local coordinates; sub-layer k (0..9) per op"""

    def __init__(self, seed=0):
        self.ops = []
        self.rng = np.random.default_rng(seed)
        self.k = 0

    def on(self, k):
        self.k = k
        return self

    def _wob(self, P, amt):
        P = np.asarray(P, float)
        if amt <= 0 or len(P) < 2:
            return P
        n = len(P)
        kk = max(2, n // 8)
        c = self.rng.normal(0, amt, (kk, 2))
        u, xs = np.linspace(0, 1, n), np.linspace(0, 1, kk)
        return P + np.stack([np.interp(u, xs, c[:, 0]), np.interp(u, xs, c[:, 1])], 1)

    def pen(self, P, w=3.0, a=1.0, wob=0.7):
        """a reed-pen stroke (tapered)"""
        if len(P) > 1:
            self.ops.append(('pen', self._wob(P, wob), w, a, self.k))
        return self

    def ln(self, P, w=1.6, a=1.0, wob=0.5):
        if len(P) > 1:
            self.ops.append(('ln', self._wob(P, wob), w, a, self.k))
        return self

    def acc(self, P, w=3.0, a=1.0, wob=0.4):
        if len(P) > 1:
            self.ops.append(('r', self._wob(P, wob), w, a, self.k))
        return self

    def pale(self, P, w=2.0, a=0.8, wob=0.3):
        if len(P) > 1:
            self.ops.append(('p', self._wob(P, wob), w, a, self.k))
        return self

    def wash(self, P, col, a=0.4):
        self.ops.append(('w', np.asarray(P, float), tuple(col), a, self.k))
        return self

    def occ(self, P):
        self.ops.append(('f', np.asarray(P, float), self.k))
        return self

    def ink(self, P, a=1.0):
        self.ops.append(('k', np.asarray(P, float), a, self.k))
        return self

    def hatch(self, P, ang=40, sp=8, w=1.1, a=0.5):
        for q in hatch_lines(np.asarray(P, float), ang, sp, self.rng):
            self.ln(q, w, a * self.rng.uniform(0.7, 1.0), wob=0.3)
        return self

    def text(self, txt, x, y, size=34, font='serif_i', a=0.9):
        self.ops.append(('t', dict(txt=txt, x=x, y=y, size=size, font=font, anchor='mm', red=False, track=0), a, self.k))
        return self

    def shape(self, g, col=None, a=0.45, w=2.4, occ=True, line=True, la=1.0):
        """a shapely geometry: occluder, wash, outline"""
        for P in _coords(g):
            if occ:
                self.occ(P)
            if col is not None:
                self.wash(P, col, a)
            if line:
                self.pen(np.vstack([P, P[:1]]), w, la, wob=0.4)
        return self

    def closed(self, P, w=2.6, a=1.0, col=None, wa=0.45, occ=True, wob=0.6):
        P = np.asarray(P, float)
        if occ:
            self.occ(P)
        if col is not None:
            self.wash(P, col, wa)
        self.pen(np.vstack([P, P[:1]]), w, a, wob)
        return self


def _coords(g, min_area=1.0):
    gs = list(g.geoms) if hasattr(g, 'geoms') else [g]
    return [np.asarray(q.exterior.coords, float)[:-1] for q in gs if hasattr(q, 'exterior') and q.area > min_area]


def _cap(pts, radii, res=8):
    """a tapered capsule chain (shapely)"""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    parts = []
    for i in range(len(pts) - 1):
        a_, b_ = np.asarray(pts[i], float), np.asarray(pts[i + 1], float)
        ra, rb = radii[i], radii[i + 1]
        n = max(2, int(np.hypot(*(b_ - a_)) / max(1e-3, min(ra, rb) * 0.6)) + 1)
        for t in np.linspace(0, 1, n):
            parts.append(Point(*(a_ + (b_ - a_) * t)).buffer(ra + (rb - ra) * t, res))
    return unary_union(parts)


def _hullg(pts):
    from shapely.geometry import MultiPoint
    return MultiPoint([tuple(p) for p in pts]).convex_hull


def _ellp(cx, cy, rx, ry, n=48, a0=0.0):
    return arc(cx, cy, rx, ry, a0, a0 + 360, n)[:-1]


def _closed(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])


def _rot_ops(ops, c, deg, dxy=(0.0, 0.0)):
    """turn recorded ops about local point c by deg (and shift)"""
    r = math.radians(deg)
    out = []
    for op in ops:
        if op[0] == 't':
            out.append(op)
            continue
        P = rot(op[1], c, r) + np.asarray(dxy, float)
        out.append((op[0], P) + tuple(op[2:]))
    return out


# ======================================================================= emitting
def _xf(P, x, y, s, ang, f):
    P = np.asarray(P, float) * np.array([f * s, s])
    if ang:
        P = rot(P, (0.0, 0.0), math.radians(ang))
    return P + np.array([x, y], float)


def _emit(ops, x, y, s, ang, f, L, a):
    """-> [(item, timing)] timing: 'adv' (advances the clock), 'same' (no advance), 'wash', 'occ', 'fill', 'text'"""
    ws = max(0.5, s) ** 0.5
    out = []
    for op in ops:
        kind = op[0]
        if kind == 'pen':
            _, P, w, al, k = op
            Q = _xf(P, x, y, s, ang, f)
            out.append((('s', Q, w * 0.55 * ws, al * a, L + k), 'adv'))
            n = len(Q)
            if n >= 5 and plen(Q) > 24:
                d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))])
                i0, i1 = int(np.searchsorted(d, d[-1] * 0.14)), int(np.searchsorted(d, d[-1] * 0.86))
                if i1 - i0 >= 2:
                    out.append((('s', Q[i0:i1], w * ws, al * a, L + k), 'same'))
        elif kind in ('ln', 'r', 'p'):
            _, P, w, al, k = op
            out.append((({'ln': 's'}.get(kind, kind), _xf(P, x, y, s, ang, f), w * ws, al * a, L + k), 'adv'))
        elif kind == 'w':
            _, P, col, al, k = op
            out.append((('w', _xf(P, x, y, s, ang, f), col, al * min(1.0, a), L + k), 'wash'))
        elif kind == 'f':
            _, P, k = op
            out.append((('f', _xf(P, x, y, s, ang, f), 1.0, L + k), 'occ'))
        elif kind == 'k':
            _, P, al, k = op
            out.append((('k', _xf(P, x, y, s, ang, f), al * a, L + k), 'fill'))
        elif kind == 't':
            _, pay, al, k = op
            q = dict(pay)
            px, py = _xf([(pay['x'], pay['y'])], x, y, s, ang, f)[0]
            q.update(x=float(px), y=float(py), size=max(8, int(pay['size'] * s)))
            out.append((('t', q, al * a, L + k), 'text'))
    return out


def emit_items(ops, x, y, s=1.0, ang=0.0, f=1, L=60, a=1.0):
    """recorded ops -> dynamic items"""
    res = []
    for it, tm in _emit(ops, x, y, s, ang, f, L, a):
        if it[0] == 't':
            res.append(('t', it[1], it[2], 1.0, it[3]))
        else:
            res.append(it)
    return res


def emit_sketch(sk, ops, x, y, s=1.0, ang=0.0, f=1, t0=None, dur=None, pre=False, layer=60, speed=1500.0, a=1.0):
    """recorded ops -> timed items in sk (inking in from t0, fit to dur), or already there (pre)"""
    t0 = sk.t if t0 is None else t0
    t = t0
    i0 = len(sk.items)
    for it, tm in _emit(ops, x, y, s, ang, f, layer, a):
        if tm == 'adv':
            d = max(0.03, plen(it[1]) / speed)
            sk.items.append(it + (t, d))
            t += d * 0.8
        elif tm == 'same':
            sk.items.append(it + (t + 0.01, max(0.03, plen(it[1]) / speed)))
        elif tm == 'wash':
            sk.items.append(it + (t + 0.12, 0.8))
        elif tm == 'occ':
            sk.items.append(it + (t, 0.2))
        elif tm == 'fill':
            sk.items.append(it + (t, 0.3))
            t += 0.03
        elif tm == 'text':
            d = max(0.3, 0.045 * len(it[1]['txt']))
            sk.items.append(('t', it[1], it[2], it[3], t, d))
            t += d * 0.9
    its = sk.items[i0:]
    if pre:
        sk.items[i0:] = [it[:-2] + (PRE_T, 0.0) for it in its]
        end = PRE_T
    else:
        end = max((it[-2] + it[-1] for it in its), default=t0)
        if dur and end - t0 > 1e-3:
            k = dur / (end - t0)
            if k < 1 or k < 1.8:
                sk.items[i0:] = [it[:-2] + (t0 + (it[-2] - t0) * k, it[-1] * k) for it in its]
                end = t0 + (end - t0) * k
        sk.t = end
    return (i0, len(sk.items)), end


def _anchors(loc, x, y, s, ang, f):
    out = {}
    for kk, v in loc.items():
        if v is None:
            continue
        if isinstance(v, (tuple, list)) and len(v) == 2 and np.isscalar(v[0]):
            out[kk] = tuple(float(c) for c in _xf([v], x, y, s, ang, f)[0])
        elif isinstance(v, np.ndarray) and v.ndim == 2:
            out[kk] = _xf(v, x, y, s, ang, f)
        elif isinstance(v, list):
            out[kk] = [(_xf(q, x, y, s, ang, f) if (isinstance(q, np.ndarray) and q.ndim == 2) else
                        tuple(_xf([q], x, y, s, ang, f)[0])) for q in v]
        else:
            out[kk] = v
    return out


def _box(ops, x, y, s, ang, f):
    pts = [_xf(op[1], x, y, s, ang, f) for op in ops if op[0] in ('pen', 'ln', 'f', 'w')]
    if not pts:
        return (x, y, x, y)
    P = np.vstack(pts)
    return (float(P[:, 0].min()), float(P[:, 1].min()), float(P[:, 0].max()), float(P[:, 1].max()))


BUILDERS = {}


def _build(name, seed=None, **kw):
    D = Ink(seed if seed is not None else (abs(hash(name)) % 997))
    loc = BUILDERS[name](D, **kw) or {}
    return D, loc


def draw(sk, name, x, y, s=1.0, ang=0.0, t0=None, dur=None, pre=False, layer=60, f=1, speed=1500.0, a=1.0, seed=None,
         **kw):
    """draw a prop by name into sk (see the module docstring); returns anchors"""
    D, loc = _build(name, seed, **kw)
    rng_, end = emit_sketch(sk, D.ops, x, y, s, ang, f, t0, dur, pre, layer, speed, a)
    an = _anchors(loc, x, y, s, ang, f)
    an.update(items=rng_, end=end, box=_box(D.ops, x, y, s, ang, f), layer=layer)
    an.setdefault('tag', (x, y))
    return an


def items(name, x, y, s=1.0, ang=0.0, L=60, f=1, a=1.0, seed=None, **kw):
    """a prop by name as dynamic items"""
    D, loc = _build(name, seed, **kw)
    return emit_items(D.ops, x, y, s, ang, f, L, a)


def _reg(name):
    def deco(fn):
        BUILDERS[name] = fn
        return fn
    return deco


# ======================================================================= ingots and small finds
def _oxhide_outline(w2, h2, cx=0.42, cy=0.30, lug=0.16):
    """outline of an oxhide ingot: concave sides, four splayed handles"""
    pts = []
    corners = [(w2, -h2), (w2, h2), (-w2, h2), (-w2, -h2)]
    for i in range(4):
        a_ = np.array(corners[i - 1], float)
        b_ = np.array(corners[i], float)
        m = (a_ + b_) / 2
        inward = -m / max(1e-6, np.hypot(*m))
        depth = (cx * w2 * 0.5 if abs(m[1]) < 1e-6 else cy * h2 * 1.1)
        q = m + inward * depth * 2
        pts += list(quad(a_, q, b_, 14)[:-1])
    P = np.array(pts)
    return P


@_reg('ingot_copper')
def _b_copper(D, verd=0.5):
    out = _oxhide_outline(125, 78, 0.3, 0.3)
    th = np.array([0, 13])
    # the thickness: the lower front edge
    low = out[(out[:, 1] > -20)]
    D.on(0)
    D.occ(np.vstack([out, out[::-1] + th]))
    D.wash(np.vstack([out, out[::-1] + th]), COPPER2, 0.55)
    D.closed(out, 3.0, col=COPPER, wa=0.55, occ=True)
    # front edge depth: the visible lower edges
    D.pen(out[26:40] + th, 2.4, 0.9)
    for p in (out[np.argmax(out[:, 0] + out[:, 1])], out[np.argmax(-out[:, 0] + out[:, 1])]):
        D.ln(seg(p, p + th), 1.8, 0.9)
    # the rough cast top: pits, a raised rim, a darker hollow, verdigris bloom
    inner = out * 0.86
    D.ln(_closed(inner)[3:40], 1.0, 0.35)
    r = D.rng
    for _ in range(46):
        px, py = r.uniform(-90, 90), r.uniform(-50, 50)
        if abs(px) > 70 and abs(py) > 34:
            continue
        rr = r.uniform(1.5, 4.5)
        D.ln(arc(px, py, rr, rr * 0.7, 180, 360, 6), 1.0, 0.55, wob=0.1)
    D.wash(_ellp(-10, 6, 70, 34), COPPER2, 0.3)
    if verd > 0:
        D.wash(_ellp(48, -26, 34 * verd + 8, 18 * verd + 4), VERD, 0.35)
        D.wash(_ellp(-62, 38, 22 * verd + 6, 10 * verd + 3), VERD, 0.3)
    D.pale(arc(-30, -40, 60, 18, 200, 300, 10), 2.0, 0.5)
    tip = out[np.argmax(out[:, 0] - out[:, 1])]
    return dict(tag=tuple(tip), centre=(0.0, 0.0), handles=[tuple(out[np.argmax(sx * out[:, 0] + sy * out[:, 1])])
                                                           for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))])


@_reg('ingot_tin')
def _b_tin(D):
    out = _oxhide_outline(82, 46, 0.22, 0.2)
    th = np.array([0, 14])
    D.occ(np.vstack([out, out[::-1] + th]))
    D.wash(np.vstack([out, out[::-1] + th]), (130, 132, 128), 0.5)
    D.closed(out, 2.8, col=TINW, wa=0.55)
    D.pen(out[26:40] + th, 2.2, 0.9)
    for p in (out[np.argmax(out[:, 0] + out[:, 1])], out[np.argmax(-out[:, 0] + out[:, 1])]):
        D.ln(seg(p, p + th), 1.6, 0.9)
    r = D.rng
    for _ in range(18):
        px, py = r.uniform(-55, 55), r.uniform(-28, 28)
        D.ln(arc(px, py, 3, 2, 180, 360, 5), 0.9, 0.5, wob=0.1)
    D.wash(_ellp(10, -6, 50, 22), (236, 234, 226), 0.5)       # a whitish bloom
    D.pale(seg((-50, -26), (20, -30)), 2.2, 0.55)
    tip = out[np.argmax(out[:, 0] - out[:, 1])]
    return dict(tag=tuple(tip))


@_reg('ingot_glass')
def _b_glass(D):
    top = _ellp(0, -18, 74, 26, 56)
    bot = arc(0, 14, 62, 20, 0, 180, 30)
    body = np.vstack([arc(0, -18, 74, 26, 0, 180, 30), bot[::-1]])
    D.occ(np.vstack([top, body]))
    D.wash(body, GLASS, 0.62)
    D.wash(top, GLASS, 0.42)
    D.pen(_closed(top), 2.6, 1.0)
    D.pen(seg((74, -18), (62, 14), 4), 2.4)
    D.pen(seg((-74, -18), (-62, 14), 4), 2.4)
    D.pen(bot, 2.6)
    D.wash(_ellp(-6, -16, 40, 12), (52, 70, 118), 0.3)
    D.pale(arc(0, -18, 60, 18, 200, 260, 10), 3.0, 0.85)
    D.pale(seg((40, -2), (36, 12)), 2.4, 0.6)
    D.ln(arc(0, -14, 66, 22, 20, 160, 18), 1.0, 0.35)
    return dict(tag=(70.0, -20.0))


@_reg('scarab')
def _b_scarab(D):
    from shapely.geometry import Point
    body = Point(0, 10).buffer(1).buffer(50, 24)
    from shapely import affinity
    body = affinity.scale(body, 0.82, 1.08)
    head = affinity.scale(Point(0, -52).buffer(26, 16), 1.1, 0.7)
    pron = affinity.scale(Point(0, -30).buffer(36, 20), 1.0, 0.55)
    legs = []
    for sg in (-1, 1):
        for k, (yy, dx) in enumerate(((-28, 14), (4, 12), (34, 10))):
            legs.append(_cap([(sg * 38, yy), (sg * (52 + dx * 0.4), yy + 6), (sg * (48 + dx * 0.2), yy + 18)], [5, 3.6, 3]))
    from shapely.ops import unary_union
    U = unary_union([body, head, pron] + legs)
    D.shape(U, GOLD, 0.6, 2.6)
    D.pen(_closed(_coords(head)[0]), 1.8, 0.9)
    D.pen(arc(0, -30, 36, 20, 0, 180, 18), 1.8, 0.9)
    D.pen(seg((0, -10), (0, 62)), 1.8, 0.9)                      # wing-case seam
    for sg in (-1, 1):
        D.ln(smooth((sg * 10, 0), (sg * 22, 20), (sg * 26, 46)), 1.0, 0.5)
    for k in range(3):
        D.ln(arc(0, -62, 16 - k * 4, 6, 200, 340, 8), 0.9, 0.5)
    D.wash(_ellp(14, 26, 18, 30), (150, 110, 50), 0.25)
    D.pale(arc(-12, 14, 22, 36, 200, 250, 8), 2.4, 0.7)
    D.ln(_closed(_ellp(0, -40, 5, 3, 10)), 1.4, 0.9)              # threading hole
    return dict(tag=(0.0, -64.0), hole=(0.0, -40.0))


def _glyph(D, cx, cy, h, rng, w=1.5, a=0.95):
    """an invented syllabic sign in our own hand (not a real Linear B sign)"""
    kind = int(rng.integers(0, 9))
    h2 = h / 2
    if kind == 0:
        D.ln(seg((cx, cy - h2), (cx, cy + h2), 4), w, a, 0.2)
        D.ln(seg((cx - h * 0.3, cy - h * 0.1), (cx + h * 0.3, cy - h * 0.1), 3), w, a, 0.2)
    elif kind == 1:
        D.ln(np.array([(cx - h * 0.3, cy + h2), (cx, cy - h2), (cx + h * 0.3, cy + h2)]), w, a, 0.2)
        D.ln(seg((cx - h * 0.15, cy + h * 0.1), (cx + h * 0.15, cy + h * 0.1), 3), w, a, 0.2)
    elif kind == 2:
        D.ln(_closed(_ellp(cx, cy - h * 0.1, h * 0.25, h * 0.25, 12)), w, a, 0.1)
        D.ln(seg((cx, cy + h * 0.15), (cx, cy + h2), 3), w, a, 0.2)
    elif kind == 3:
        D.ln(np.array([(cx - h * 0.3, cy - h2), (cx + h * 0.3, cy - h * 0.15), (cx - h * 0.3, cy + h * 0.15),
                       (cx + h * 0.3, cy + h2)]), w, a, 0.2)
    elif kind == 4:
        D.ln(np.array([(cx - h * 0.3, cy + h2), (cx - h * 0.3, cy - h2), (cx + h * 0.3, cy - h2), (cx + h * 0.3, cy + h2)]), w, a, 0.2)
        D.ln(seg((cx, cy - h2), (cx, cy + h * 0.2), 3), w, a, 0.2)
    elif kind == 5:
        D.ln(seg((cx - h * 0.3, cy - h * 0.3), (cx + h * 0.3, cy + h * 0.3), 3), w, a, 0.2)
        D.ln(seg((cx + h * 0.3, cy - h * 0.3), (cx - h * 0.3, cy + h * 0.3), 3), w, a, 0.2)
        D.ln(seg((cx, cy - h2), (cx, cy + h2), 3), w, a, 0.2)
    elif kind == 6:
        D.ln(arc(cx, cy, h * 0.3, h2, 100, 260, 8), w, a, 0.1)
        D.ln(seg((cx - h * 0.05, cy), (cx + h * 0.3, cy), 3), w, a, 0.2)
    elif kind == 7:
        D.ln(np.array([(cx, cy - h2), (cx + h * 0.3, cy), (cx, cy + h2), (cx - h * 0.3, cy), (cx, cy - h2)]), w, a, 0.2)
    else:
        D.ln(seg((cx - h * 0.25, cy - h2), (cx - h * 0.25, cy + h2), 3), w, a, 0.2)
        D.ln(seg((cx + h * 0.25, cy - h2), (cx + h * 0.25, cy + h2), 3), w, a, 0.2)
        D.ln(seg((cx - h * 0.25, cy - h * 0.1), (cx + h * 0.25, cy + h * 0.1), 3), w, a, 0.2)


def _man(D, cx, cy, h, w=1.6, a=0.95):
    """the small MAN ideogram (a standing stick figure, arms bent softly)"""
    D.ln(_closed(_ellp(cx, cy - h * 0.38, h * 0.11, h * 0.11, 10)), w, a, 0.1)
    D.ln(seg((cx, cy - h * 0.27), (cx, cy + h * 0.12), 3), w, a, 0.2)
    D.ln(np.array([(cx - h * 0.18, cy + h * 0.5), (cx, cy + h * 0.12), (cx + h * 0.16, cy + h * 0.5)]), w, a, 0.2)
    D.ln(smooth((cx - h * 0.2, cy + h * 0.08), (cx - h * 0.14, cy - h * 0.1), (cx, cy - h * 0.2), (cx + h * 0.14, cy - h * 0.1),
                (cx + h * 0.22, cy + h * 0.06)), w, a, 0.2)


def _numeral(D, cx, cy, h, n, w=1.5, a=0.95):
    """tens as short bars, units as strokes"""
    tens, units = divmod(n, 10)
    x = cx
    for i in range(min(tens, 4)):
        D.ln(seg((x, cy + (i - 1.5) * h * 0.22), (x + h * 0.45, cy + (i - 1.5) * h * 0.22), 3), w, a, 0.15)
    if tens:
        x += h * 0.6
    for i in range(units):
        D.ln(seg((x + i * h * 0.16, cy - h * 0.35), (x + i * h * 0.16, cy + h * 0.35), 3), w, a, 0.15)


@_reg('tablet_linearb')
def _b_linearb(D, burnt=False, broken=True, seed=3, rows=3):
    rng = np.random.default_rng(seed)
    # leaf shape: long, pointed ends, a softly bowed top and bottom
    top = smooth((-172, 6), (-130, -36), (-40, -52), (60, -50), (140, -34), (174, 2))
    botm = smooth((174, 2), (140, 38), (60, 52), (-40, 54), (-130, 40), (-172, 6))
    out = np.vstack([top, botm[1:-1]])
    if broken:     # a chipped right end
        keep = out[:, 0] < 128 + 14 * np.sin(out[:, 1] * 0.3)
        out = out[keep]
        jag = np.array([(150, -30), (138, -14), (146, 0), (132, 14), (142, 32)])
        i = np.argmax(out[:, 0] * (out[:, 1] < 0))
        out = np.vstack([out[:i + 1], jag, out[i + 1:]])
    D.on(0)
    D.occ(out + (0, 7))
    D.wash(out + (0, 7), CLAY2, 0.5)
    D.closed(out, 2.8, col=BURNT if burnt else CLAY, wa=0.5 if burnt else 0.55)
    if burnt:
        D.wash(_ellp(-60, 10, 90, 34), (70, 56, 46), 0.35)
    D.pen(arc(0, 12, 168, 46, 50 if broken else 15, 165, 30), 2.0, 0.7)          # the rounded underside
    # ruled lines
    ys = [-26, 2, 30][:rows]
    for k in range(rows - 1):
        yy = (ys[k] + ys[k + 1]) / 2
        D.ln(seg((-150, yy), (130 if broken else 150, yy), 12), 1.0, 0.7, 0.4)
    ink_a = 0.95 if not burnt else 0.9
    for k, yy in enumerate(ys):
        x = -140 + rng.uniform(0, 8)
        lim = 70 if broken else 120
        while x < lim:
            r_ = rng.random()
            if r_ < 0.18 and k > 0:
                _man(D, x + 6, yy, 22, 1.5, ink_a)
                _numeral(D, x + 20, yy, 18, int(rng.integers(3, 34)), 1.4, ink_a)
                x += 58
            else:
                _glyph(D, x + 5, yy, 15, rng, 1.4, ink_a)
                x += 15 + rng.uniform(0, 6)
            if rng.random() < 0.15:
                x += 10            # word divider gap
                D.ln(seg((x - 6, yy + 4), (x - 6, yy + 8), 2), 1.3, ink_a)
    D.pale(arc(-40, -10, 110, 36, 210, 260, 10), 2.0, 0.45)
    return dict(tag=(-168.0, 6.0), lines=[(-140.0, float(y)) for y in ys])


@_reg('tablet_cuneiform')
def _b_cunei(D, seed=5, burnt=False):
    rng = np.random.default_rng(seed)
    # pillow: a rounded face plus a visible thickness below and right
    face = smooth((-104, -70), (0, -78), (104, -70), (112, 0), (104, 70), (0, 78), (-104, 70), (-112, 0), (-104, -70))
    D.occ(face + (10, 16))
    D.wash(face + (10, 16), CLAY2, 0.55)
    D.closed(face, 2.8, col=BURNT if burnt else (196, 160, 118), wa=0.55)
    D.pen(arc(10, 16, 112, 78, -10, 80, 20), 2.2, 0.9)
    D.wash(_ellp(-20, -20, 80, 50), (220, 196, 160), 0.3)
    # rows of wedges, ruled
    for r_ in range(7):
        yy = -54 + r_ * 18
        D.ln(seg((-94, yy + 9), (94, yy + 9), 10), 0.8, 0.45, 0.3)
        x = -88 + rng.uniform(0, 5)
        while x < 86:
            kind = rng.integers(0, 3)
            if kind == 0:            # a vertical wedge: head triangle + tail
                D.ink(np.array([(x - 3, yy - 6), (x + 3, yy - 6), (x, yy - 1)]), 0.92)
                D.ln(seg((x, yy - 2), (x, yy + 6), 2), 1.0, 0.9, 0)
                x += 7
            elif kind == 1:          # a horizontal wedge
                D.ink(np.array([(x, yy - 3), (x, yy + 3), (x + 5, yy)]), 0.92)
                D.ln(seg((x + 4, yy), (x + 12, yy), 2), 1.0, 0.9, 0)
                x += 15
            else:                    # a corner wedge
                D.ink(np.array([(x, yy - 4), (x + 6, yy), (x, yy + 4)]), 0.85)
                x += 8
            if rng.random() < 0.12:
                x += 8
    D.pale(arc(-10, -30, 90, 40, 200, 250, 10), 2.0, 0.4)
    return dict(tag=(-104.0, -70.0))


@_reg('bronze_blade')
def _b_blade(D, length=1.0, hilt=True, glow=0.0):
    Lb = 330 * length
    x0 = -150
    tipx = x0 + Lb
    up = smooth((x0, -16), (x0 + Lb * 0.35, -20), (x0 + Lb * 0.75, -13), (tipx, 0))
    dn = smooth((tipx, 0), (x0 + Lb * 0.75, 13), (x0 + Lb * 0.35, 20), (x0, 16))
    blade = np.vstack([up, dn[1:]])
    D.on(1)
    D.closed(blade, 2.6, col=BRONZE, wa=0.6)
    D.wash(np.vstack([up, up[::-1] * (1, 0) + (0, 1)]), (150, 110, 60), 0.25)
    D.ln(seg((x0 + 10, 0), (tipx - 24, 0), 12), 1.4, 0.85)
    D.pale(seg((x0 + 20, -8), (x0 + Lb * 0.7, -7), 6), 1.8, 0.6)
    if glow > 0:
        D.wash(_ellp(x0 + Lb * 0.5, 0, Lb * 0.6, 40), (232, 170, 90), 0.35 * glow)
    if hilt:
        D.on(2)
        D.closed(np.array([(x0 - 2, -30), (x0 + 6, -30), (x0 + 6, 30), (x0 - 2, 30)]), 2.4, col=WOOD, wa=0.5)
        grip = np.array([(x0 - 2, -9), (x0 - 70, -10), (x0 - 70, 10), (x0 - 2, 9)])
        D.closed(grip, 2.4, col=(120, 92, 66), wa=0.55)
        for k in range(5):
            D.ln(seg((x0 - 10 - k * 12, -9), (x0 - 16 - k * 12, 9), 3), 1.0, 0.6)
        D.closed(_ellp(x0 - 82, 0, 14, 18, 20), 2.4, col=BRONZE, wa=0.55)
        for yy in (-18, 18):
            D.ink(_ellp(x0 + 1, yy, 3, 3, 8), 0.9)
    return dict(tag=(x0 - 92.0, 0.0), tip=(tipx, 0.0))


@_reg('feathered_crown')
def _b_feather(D, n=13):
    # headband (with a row of discs), a fan of reeds/feathers, ear flaps and a chin strap
    band = smooth((-92, 40), (-40, 54), (40, 54), (92, 40))
    band2 = smooth((92, 40), (88, 14), (40, 24), (-40, 24), (-88, 14), (-92, 40))
    B = np.vstack([band, band2[1:-1]])
    D.on(2)
    D.closed(B, 2.6, col=BRONZE, wa=0.5)
    for k in range(9):
        xx = -72 + k * 18
        D.ln(_closed(_ellp(xx, 38 + 6 * (1 - (xx / 90) ** 2), 5, 5, 10)), 1.3, 0.9)
    D.on(1)
    for k in range(n):
        t = (k / (n - 1)) * 2 - 1
        bx = t * 76
        by = 22 + 10 * (1 - t * t)
        tip = (t * 104, -150 + 40 * t * t)
        mid = ((bx + tip[0]) / 2 + t * 6, (by + tip[1]) / 2)
        ax = smooth((bx, by), mid, tip, n=14)
        d = np.gradient(ax, axis=0)
        nrm = np.stack([-d[:, 1], d[:, 0]], 1)
        nrm /= np.maximum(1e-6, np.hypot(nrm[:, 0], nrm[:, 1]))[:, None]
        wid = 9 * np.sin(np.linspace(0.25, 2.9, len(ax)))[:, None]
        Pf = np.vstack([ax + nrm * wid, (ax - nrm * wid)[::-1]])
        D.occ(Pf)
        D.wash(Pf, LINEN if k % 2 else (196, 176, 140), 0.55)
        D.pen(_closed(Pf), 1.8, 0.95, 0.3)
        D.ln(ax[2:-1], 0.9, 0.6, 0.1)
    D.on(3)
    for sg in (-1, 1):
        flap = np.array([(sg * 92, 40), (sg * 100, 80), (sg * 84, 110), (sg * 74, 56)])
        D.closed(flap, 2.2, col=BRONZE, wa=0.45)
    return dict(tag=(92.0, 40.0), top=(0.0, -150.0))


@_reg('horned_helmet')
def _b_horn(D, disc=True):
    dome = np.vstack([arc(0, 40, 82, 92, 180, 360, 36), [(82, 46), (-82, 46)]])
    D.on(2)
    D.closed(dome, 2.8, col=BRONZE, wa=0.55)
    D.ln(arc(0, 40, 82, 92, 190, 350, 24) * (1, 1) + (0, 14), 1.4, 0.6)
    D.closed(np.array([(-86, 36), (86, 36), (88, 54), (-88, 54)]), 2.4, col=(150, 110, 62), wa=0.5)
    for k in range(10):
        D.ink(_ellp(-74 + k * 16.5, 45, 3, 3, 8), 0.85)
    D.pale(arc(-20, 0, 50, 46, 200, 250, 8), 2.4, 0.6)
    D.on(1)
    for sg in (-1, 1):
        ax = smooth((sg * 60, -10), (sg * 110, -30), (sg * 128, -80), (sg * 110, -124), n=24)
        d = np.gradient(ax, axis=0)
        nrm = np.stack([-d[:, 1], d[:, 0]], 1)
        nrm /= np.maximum(1e-6, np.hypot(nrm[:, 0], nrm[:, 1]))[:, None]
        wid = np.linspace(17, 2, len(ax))[:, None]
        Ph = np.vstack([ax + nrm * wid, (ax - nrm * wid)[::-1]])
        D.closed(Ph, 2.4, col=CREAMW, wa=0.7)
        for t in (0.25, 0.45, 0.65):
            i = int(t * len(ax))
            D.ln(seg(ax[i] + nrm[i] * wid[i], ax[i] - nrm[i] * wid[i], 3), 1.0, 0.55)
    if disc:
        D.on(3)
        D.ln(seg((0, -52), (0, -86), 4), 2.4, 1.0)
        D.closed(_ellp(0, -100, 20, 20, 24), 2.4, col=BRONZE, wa=0.6)
    return dict(tag=(-86.0, 45.0), top=(0.0, -120.0))


@_reg('arrowheads')
def _b_arrows(D, n=4):
    out = {}
    for k in range(n):
        a_ = -34 + k * 9
        Dk = Ink(k + 30)
        Lh = 92 - k * 5
        P = np.vstack([smooth((0, 0), (Lh * 0.45, -14), (Lh * 0.85, -6), (Lh, 0)),
                       smooth((Lh, 0), (Lh * 0.85, 6), (Lh * 0.45, 14), (0, 0))[1:]])
        Dk.closed(P, 2.2, col=BRONZE if k != 2 else COPPER, wa=0.6)
        Dk.ln(seg((6, 0), (Lh - 12, 0), 6), 1.1, 0.75)
        Dk.closed(np.array([(0, -4), (-34, -2), (-34, 2), (0, 4)]), 1.8, col=(150, 110, 62), wa=0.5)
        Dk.pale(seg((Lh * 0.3, -6), (Lh * 0.7, -4), 4), 1.4, 0.6)
        if k == 1:
            Dk.wash(_ellp(Lh * 0.6, 0, 18, 8), VERD, 0.35)
        ops = _rot_ops(Dk.ops, (0, 0), a_, (-70 + k * 22, -30 + k * 34))
        D.ops += ops
    return dict(tag=(-98.0, -12.0))


@_reg('grain_sack')
def _b_sack(D, spill=False):
    body = smooth((-60, 0), (-74, -50), (-56, -112), (-24, -132), (24, -132), (58, -108), (72, -46), (62, 0), (0, 6), (-60, 0))
    D.on(1)
    D.closed(body, 2.8, col=LINEN, wa=0.55)
    neck = smooth((-24, -132), (-18, -150), (-26, -172), (0, -166), (24, -176), (18, -148), (24, -132))
    D.closed(neck, 2.4, col=LINEN, wa=0.55)
    D.pen(smooth((-24, -140), (0, -134), (26, -142)), 2.6)               # the tie
    D.ln(smooth((-4, -138), (-16, -124), (-12, -110)), 1.6, 0.8)
    for P in (smooth((-46, -96), (-40, -50), (-50, -10)), smooth((20, -120), (34, -70), (30, -20)), smooth((-10, -120), (-4, -80), (-14, -40))):
        D.ln(P, 1.0, 0.45)
    D.hatch(np.array([(30, -110), (66, -80), (66, -10), (40, -4)]), 60, 9, 1.0, 0.35)
    for k in range(6):
        D.ln(seg((-50 + k * 20, -2), (-44 + k * 20, -8), 2), 1.0, 0.6)
    if spill:
        D.on(0)
        heap = smooth((50, 2), (80, -14), (110, 2))
        D.closed(np.vstack([heap, [(50, 2)]]), 1.8, col=GRAIN, wa=0.6)
        for k in range(16):
            px, py = D.rng.uniform(40, 130), D.rng.uniform(-6, 4)
            D.ink(_ellp(px, py, 2.4, 1.4, 6), 0.8)
    return dict(tag=(18.0, -150.0))


@_reg('grain_jar')
def _b_jar(D, fill=1.0):
    prof = smooth((44, 0), (78, -60), (100, -150), (86, -230), (62, -268), (58, -284))
    left = prof[::-1] * (-1, 1)
    body = np.vstack([prof, left])
    D.on(1)
    D.closed(body, 3.0, col=TERRA, wa=0.5)
    D.closed(np.array([(-66, -284), (66, -284), (70, -298), (-70, -298)]), 2.6, col=TERRA, wa=0.55)
    D.ln(arc(0, -291, 66, 8, 180, 360, 20), 1.6, 0.8)
    for yy in (-80, -150, -210):
        w_ = np.interp(-yy, -prof[:, 1], prof[:, 0])
        for dy in (0, 10):
            D.ln(smooth((-w_ + 2, yy + dy), (0, yy + dy + 10), (w_ - 2, yy + dy)), 1.4, 0.75)
        xs = np.linspace(-w_ + 8, w_ - 8, 12)
        for x_ in xs:
            D.ln(seg((x_, yy + 2 + 10 * (1 - (x_ / w_) ** 2)), (x_ + 4, yy + 8 + 10 * (1 - (x_ / w_) ** 2)), 2), 1.0, 0.6)
    D.wash(np.vstack([prof, prof[::-1] * (0.2, 1)]), (140, 70, 50), 0.25)
    if fill > 0:
        D.on(2)
        h = 26 * fill
        mound = np.vstack([arc(0, -296, 60, h, 180, 360, 20), arc(0, -296, 60, 6, 0, 180, 10)])
        D.closed(mound, 2.0, col=GRAIN, wa=0.65)
        for k in range(12):
            D.ink(_ellp(D.rng.uniform(-40, 40), -296 - D.rng.uniform(2, h * 0.7), 2.2, 1.3, 6), 0.75)
    return dict(tag=(70.0, -292.0), mouth=(0.0, -298.0))


@_reg('juniper_beam')
def _b_beam(D, charred=True):
    Lb = 560
    top = np.array([(-Lb / 2, -40), (Lb / 2, -64)])
    # three-quarter: a front face, a top face, the end grain at the left
    front = np.array([(-Lb / 2, -40), (Lb / 2 - 6, -64), (Lb / 2, 2), (-Lb / 2 + 4, 26)])
    topf = np.array([(-Lb / 2, -40), (-Lb / 2 + 40, -70), (Lb / 2 + 34, -92), (Lb / 2 - 6, -64)])
    endg = smooth((-Lb / 2, -40), (-Lb / 2 + 40, -70), (-Lb / 2 + 46, -10), (-Lb / 2 + 4, 26), (-Lb / 2 - 4, -12), (-Lb / 2, -40))
    D.on(0)
    D.closed(front, 2.8, col=JUNI, wa=0.55)
    D.closed(topf, 2.6, col=JUNI, wa=0.35)
    D.pen(seg((Lb / 2 + 34, -92), (Lb / 2 + 38, -26)), 2.4)
    D.pen(seg((Lb / 2 + 38, -26), (Lb / 2, 2)), 2.4)
    for k in range(6):
        y0 = -30 + k * 9
        D.ln(smooth((-Lb / 2 + 50, y0), (-40, y0 - 10 + D.rng.normal(0, 3)), (Lb / 2 - 30, y0 - 22)), 1.0, 0.4)
    for k in range(7):                # adze marks
        xx = -180 + k * 60 + D.rng.uniform(-10, 10)
        D.ln(arc(xx, -10 - xx * 0.04, 18, 30, 100, 160, 6), 1.2, 0.55)
    D.on(1)
    D.closed(endg, 2.6, col=(214, 176, 126), wa=0.6)
    c = np.array([-Lb / 2 + 22, -22])
    for k in range(1, 7):
        r_ = k * 5.2
        D.ln(_closed(_ellp(c[0], c[1], r_ * 0.7, r_ * 1.25, 24)), 0.9, 0.55, 0.3)
    D.ln(seg(c, c + (12, -40), 4), 1.0, 0.6)
    if charred:
        D.on(2)
        cz = np.array([(Lb / 2 - 120, -60), (Lb / 2 + 34, -92), (Lb / 2 + 38, -26), (Lb / 2, 2), (Lb / 2 - 140, 12)])
        D.wash(cz, (60, 48, 40), 0.55)
        for k in range(9):
            xx = Lb / 2 - 110 + k * 14
            D.ln(seg((xx, -50 - k), (xx + 8, 0 - k * 0.5), 3), 1.6, 0.8)
            D.ln(seg((xx - 4, -30), (xx + 10, -30 + D.rng.uniform(-3, 3)), 2), 1.2, 0.7)
    return dict(tag=(-Lb / 2 + 2.0, -40.0), end=(-Lb / 2 + 22.0, -22.0))


# ======================================================================= sediment core and tree rings
@_reg('sediment_core')
def _b_core(D, band=(0.42, 0.55), seed=11, ticks=True, pale=1.0):
    Hc, W2 = 640, 62
    rng = np.random.default_rng(seed)
    D.on(0)
    out = np.array([(-W2, -Hc), (W2, -Hc), (W2, 0), (-W2, 0)])
    D.occ(out)
    # layered stripes (top = youngest), each a wavy band
    y = -Hc
    yb0, yb1 = -Hc + band[0] * Hc, -Hc + band[1] * Hc
    xs = np.linspace(-W2, W2, 14)
    prev = np.stack([xs, np.full_like(xs, -Hc)], 1)
    k = 0
    while y < 0:
        hh = rng.uniform(14, 46)
        y2 = min(0.0, y + hh)
        if y < yb0 < y2:
            y2 = yb0
        if y < yb1 < y2 and y >= yb0 - 1:
            y2 = yb1
        nxt = np.stack([xs, y2 + rng.normal(0, 2.2, len(xs))], 1) if y2 < 0 else np.stack([xs, np.zeros_like(xs)], 1)
        inband = yb0 - 1 <= y < yb1 - 1
        col = DRYW if inband else SEDS[k % len(SEDS)]
        P = np.vstack([prev, nxt[::-1]])
        D.wash(P, col if not inband else col, (0.55 if not inband else 0.15 * pale + 0.05) + (0 if inband else rng.uniform(-0.1, 0.1)))
        if y2 < 0:
            D.ln(nxt, 1.1 if not inband else 0.8, 0.55)
        if not inband and y2 - y > 8 and rng.random() < 0.5:
            for _ in range(4):
                px, py = rng.uniform(-W2 + 6, W2 - 6), rng.uniform(y + 3, y2 - 3)
                D.ln(seg((px, py), (px + rng.uniform(4, 10), py + rng.uniform(-1, 1)), 2), 0.9, 0.45, 0)
        prev = nxt
        y = y2
        k += 1
    D.on(1)
    D.pen(_closed(out), 2.8)
    D.ln(seg((-W2 + 10, -Hc), (-W2 + 10, 0), 30), 1.0, 0.35)       # the split face edge
    D.wash(np.array([(W2 - 16, -Hc), (W2, -Hc), (W2, 0), (W2 - 16, 0)]), UMBERW, 0.25)
    if ticks:
        for k in range(9):
            yy = -k * Hc / 8
            D.ln(seg((-W2 - 4, yy), (-W2 - (18 if k % 2 == 0 else 10), yy), 2), 1.4, 0.8)
    return dict(tag=(W2, -Hc + 8.0), band=(-W2, yb0, W2, yb1), top=(0.0, -Hc))


def core_mark(sk, an, t0=None, dur=0.9, layer=None, label=None, s=1.0):
    """mark the dry band of a drawn sediment_core in the accent ink: a bracket at the side and a ring round it"""
    b = an['bandpts']
    L = (layer if layer is not None else an.get('layer', sk.layer)) + 9
    t = sk.t if t0 is None else t0
    (ax, ay), (bx, by) = b
    pad = 10 * s
    P = np.array([(bx + pad + 26 * s, ay), (bx + pad + 40 * s, ay), (bx + pad + 40 * s, by), (bx + pad + 26 * s, by)])
    sk.items.append(('r', P, 5.0 * s ** 0.5, 1.0, L, t, dur * 0.5))
    R = np.array([(ax - pad, ay - pad * 0.4), (bx + pad, ay - pad * 0.4), (bx + pad, by + pad * 0.4), (ax - pad, by + pad * 0.4),
                  (ax - pad, ay - pad * 0.4)])
    sk.items.append(('r', R, 3.0 * s ** 0.5, 0.9, L, t + dur * 0.45, dur * 0.55))
    if label:
        sk.items.append(('t', dict(txt=label, x=bx + pad + 56 * s, y=(ay + by) / 2, size=int(40 * s), font='serif_i',
                                   anchor='lm', red=True, track=0), 1.0, L, t + dur, 0.6))
    sk.t = t + dur
    return dict(mark=((bx + pad + 40 * s), (ay + by) / 2))


def _ring_path(r, rng, cx=0.0, cy=0.0, ex=1.12, n=72, irr=None):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    if irr is None:
        irr = rng.normal(0, 1, 6)
    rr = r * (1 + 0.05 * irr[0] * np.sin(a + irr[1]) + 0.04 * irr[2] * np.sin(2 * a + irr[3])
              + 0.025 * irr[4] * np.sin(3 * a + irr[5]))
    return np.stack([cx + rr * np.cos(a) * ex, cy + rr * np.sin(a)], 1)


@_reg('tree_rings')
def _b_rings(D, grow=1.0, seed=2, nring=46, narrow=(0.62, 0.636, 0.652)):
    rng = np.random.default_rng(seed)
    irr = rng.normal(0, 1, 6)
    R = 150.0
    cx = 14.0
    bark = _ring_path(R + 14, rng, cx * 0.4, 0, irr=irr)
    D.on(0)
    D.occ(bark)
    D.wash(bark, JUNI2, 0.55)
    D.wash(_ring_path(R, rng, cx * 0.4, 0, irr=irr), JUNI, 0.5)
    D.wash(_ring_path(R * 0.45, rng, cx * 0.7, 0, irr=irr), (150, 100, 66), 0.3)      # heartwood darker
    D.on(1)
    # rings from the pith outward: spacing varies (good years wide, bad narrow); three hairline rings close together
    radii = []
    r_ = 0.0
    while r_ < 1.0:
        r_ += rng.uniform(0.022, 0.042)
        if not any(abs(r_ - q) < 0.02 for q in narrow):
            radii.append(r_)
    radii = sorted([q for q in radii if q < 0.985] + list(narrow))
    keep = [q for q in radii if q <= grow + 1e-6]
    paths = {}
    for q in keep:
        c = cx * (1 - q) * 0.9
        P = _ring_path(R * q, rng, c, 0, irr=irr)
        P = np.vstack([P, P[:1]])
        isn = any(abs(q - nq) < 1e-9 for nq in narrow)
        D.ln(P, 0.9 if isn else 1.15, 0.75 if isn else 0.6, 0.25)
        if isn:
            paths[q] = P
    D.ink(_ellp(cx, 0, 4, 3.5, 10), 0.9)                       # the pith
    if grow >= 1.0:
        D.on(2)
        D.pen(_closed(bark), 3.0)
        D.pen(_closed(_ring_path(R, rng, cx * 0.4, 0, irr=irr)), 1.8, 0.9)
        for k in range(18):          # bark texture
            a_ = rng.uniform(0, 2 * math.pi)
            p = np.array([cx * 0.4 + (R + 7) * math.cos(a_) * 1.12, (R + 7) * math.sin(a_)])
            D.ln(seg(p - (3, 3), p + (3, 3), 2), 1.0, 0.6)
        for a_ in (0.6, 2.3, 4.1):   # radial drying checks
            r0, r1 = R * rng.uniform(0.75, 0.9), R + 6
            D.pen(np.array([(cx * 0.3 + r0 * math.cos(a_) * 1.12, r0 * math.sin(a_)),
                            (cx * 0.3 + (r0 + r1) / 2 * math.cos(a_ + 0.02) * 1.12, (r0 + r1) / 2 * math.sin(a_ + 0.02)),
                            (cx * 0.3 + r1 * math.cos(a_) * 1.12, r1 * math.sin(a_))]), 2.0)
    loc = dict(tag=(cx * 0.4 + (R + 14) * 1.12, 0.0), centre=(cx, 0.0))
    loc['narrow'] = [paths[q] for q in sorted(paths)]
    return loc


def rings_mark(sk, an, t0=None, dur=1.2, layer=None, pointer=True, s=1.0):
    """trace the three hairline rings of a drawn tree_rings slice in the accent ink, with a short pointer"""
    L = (layer if layer is not None else an.get('layer', sk.layer)) + 9
    t = sk.t if t0 is None else t0
    for i, P in enumerate(an.get('narrow', [])):
        sk.items.append(('r', P, 2.6 * s ** 0.5, 0.95, L, t + i * dur * 0.25, dur * 0.4))
    out = {}
    if pointer and an.get('narrow'):
        P = an['narrow'][-1]
        i = int(len(P) * 0.88)
        p = P[i]
        q = p + np.array([90, -70]) * s
        sk.items.append(('r', np.array([q, p + (6, -5)]), 3.2 * s ** 0.5, 1.0, L, t + dur * 0.8, 0.3))
        out['pointer'] = tuple(q)
    sk.t = t + dur + 0.3
    return out


# ======================================================================= the wall and the plumb line
@_reg('plumb_wall')
def _b_plumb(D, tilt=0.0, seed=4, line=True):
    # wall section: 260 wide, 300 high, of big irregular blocks, leaning about its right foot by tilt degrees
    rng = np.random.default_rng(seed)
    Wd, Hw = 260, 300
    piv = (Wd / 2, 0.0)
    W = Ink(seed + 1)
    W.on(1)
    rows = [0, -70, -132, -200, -252, -300]
    outline = np.array([(-Wd / 2, 0), (Wd / 2, 0), (Wd / 2, -Hw), (-Wd / 2, -Hw)])
    W.occ(outline)
    W.wash(outline, STONE, 0.5)
    for i in range(len(rows) - 1):
        y0, y1 = rows[i], rows[i + 1]
        x = -Wd / 2 + (0 if i % 2 == 0 else rng.uniform(30, 60))
        xs = [-Wd / 2]
        while x < Wd / 2 - 40:
            x += rng.uniform(60, 110)
            if x < Wd / 2 - 25:
                xs.append(x)
        xs.append(Wd / 2)
        for j in range(len(xs) - 1):
            b = np.array([(xs[j] + 3, y0 - 3), (xs[j + 1] - 3, y0 - 3), (xs[j + 1] - 3, y1 + 3), (xs[j] + 3, y1 + 3)])
            b = b + rng.normal(0, 2.2, b.shape)
            W.pen(_closed(b), 2.0, 0.85, 0.5)
            if rng.random() < 0.5:
                W.wash(b, (150, 138, 120), 0.25)
    W.on(2)
    W.pen(_closed(outline), 2.8, 1.0)
    W.hatch(np.array([(Wd / 2 - 18, 0), (Wd / 2, 0), (Wd / 2, -Hw), (Wd / 2 - 18, -Hw)]), 70, 7, 1.0, 0.5)
    D.ops += _rot_ops(W.ops, piv, -tilt)
    D.on(0)
    D.ln(seg((-Wd / 2 - 90, 0), (Wd / 2 + 190, 0), 20), 2.2, 0.9)     # the ground
    for k in range(10):
        xx = -Wd / 2 - 70 + k * 46
        D.ln(seg((xx, 4), (xx - 12, 16), 2), 1.0, 0.5)
    loc = dict(tag=(-Wd / 2.0, -Hw * 0.5), foot=piv)
    if line:
        # a post with an arm, beyond the wall's right face; the line hangs straight down
        px = Wd / 2 + 120
        top = -Hw - 50
        D.on(3)
        D.closed(np.array([(px - 6, 0), (px + 6, 0), (px + 6, top), (px - 6, top)]), 2.4, col=WOOD, wa=0.5)
        arm_end = Wd / 2 + 40
        D.closed(np.array([(px + 6, top), (arm_end, top), (arm_end, top + 10), (px + 6, top + 10)]), 2.2, col=WOOD, wa=0.5)
        D.ln(np.array([(px, top + 60), (px - 40, top + 10)]), 1.8, 0.9)
        D.on(4)
        bob_y = -30
        D.ln(seg((arm_end + 4, top + 10), (arm_end + 4, bob_y - 22), 30), 1.3, 1.0, 0)
        bob = np.array([(arm_end - 6, bob_y - 22), (arm_end + 14, bob_y - 22), (arm_end + 4, bob_y + 8)])
        D.closed(bob, 2.0, col=BRONZE, wa=0.6)
        loc.update(line_x=(arm_end + 4, top + 10), bob=(arm_end + 4, bob_y))
        # the gap: from the leaning top corner to the line
        tr = rot(np.array([(Wd / 2, -Hw)]), piv, math.radians(-tilt))[0]
        loc['wall_top'] = tuple(tr)
        loc['gap'] = ((float(tr[0]), float(tr[1])), (arm_end + 4.0, float(tr[1])))
    return loc


# ======================================================================= the ox-cart
def _ox_geom(phase=0.0, walk=True):
    """a humped ox, facing +x, feet at y=0, ~150 high at the withers. Returns (body+near legs, far legs)"""
    from shapely.ops import unary_union
    body = _hullg([(-128, -128), (-100, -142), (20, -142), (62, -150), (92, -132), (96, -100), (64, -74), (-110, -72),
                   (-134, -100)]).buffer(10)
    hump = _cap([(30, -146), (50, -160), (70, -146)], [16, 16, 14])
    neck = _hullg([(70, -146), (96, -134), (138, -106), (128, -86), (96, -82), (70, -100)]).buffer(6)
    head = _cap([(132, -104), (156, -78), (164, -66)], [17, 14, 11])
    dewlap = _hullg([(84, -86), (116, -86), (100, -56)]).buffer(3)
    horns = _cap([(132, -118), (140, -142), (128, -160)], [6, 4, 2]).union(_cap([(126, -118), (118, -138), (104, -148)], [5, 3.6, 2]))
    ear = _cap([(122, -112), (108, -104)], [6, 3])
    tail = _cap([(-136, -122), (-146, -80), (-142, -40)], [5, 3.6, 3]).union(_cap([(-142, -44), (-142, -30)], [6, 3]))
    a = 2 * math.pi * phase
    near, far = [], []
    for lx, ph, isfar in ((72, 0.0, False), (56, math.pi, True), (-96, math.pi, False), (-112, 0.0, True)):
        sw = 0.16 * math.sin(a + ph) if walk else 0.0
        lift = max(0.0, math.sin(a + ph + 1.2)) * 10 if walk else 0.0
        top = np.array([lx, -88.0])
        hind = lx < 0
        knee = top + np.array([sw * 46 + (-6 if hind else 4), 42 - lift * 0.3])
        hoof = np.array([lx + sw * 100, -lift])
        g = _cap([top, knee, hoof], [17, 8.5, 7.5]).union(_hullg([hoof + (-8, 0), hoof + (9, 0), hoof + (6, -9), hoof + (-7, -9)]))
        (far if isfar else near).append(g)
    main = unary_union([body, hump, neck, head, dewlap, horns, ear, tail] + near)
    return main, unary_union(far)


def _ox_ops(D, phase=0.0, dx=0.0, dy=0.0, k0=0, col=(150, 128, 104), walk=True):
    from shapely import affinity
    main, far = _ox_geom(phase, walk)
    main = affinity.translate(main, dx, dy)
    far = affinity.translate(far, dx, dy)
    D.on(k0)
    D.shape(far, (108, 90, 74), 0.6, 2.2)
    D.on(k0 + 1)
    D.shape(main, col, 0.5, 2.6)
    D.ln(np.array([(60 + dx, -96 + dy), (40 + dx, -120 + dy), (50 + dx, -142 + dy)]), 1.1, 0.45)     # shoulder
    D.ln(np.array([(-96 + dx, -96 + dy), (-80 + dx, -122 + dy), (-104 + dx, -136 + dy)]), 1.1, 0.45)  # haunch
    D.ink(_ellp(146 + dx, -92 + dy, 3, 2.4, 8), 0.8)


@_reg('oxcart')
def _b_oxcart(D, wheel=0.0, phase=0.0, load=True, walk=True):
    # cart behind (x<0), the pair of oxen in front (x>0); the near wheel's hub at (-150, -52)
    R = 52
    hub = np.array([-150.0, -R])
    # far ox, then far wheel, then cart, then near ox and near wheel
    _ox_ops(D, (phase + 0.5) % 1, 150 + 34, -14, 0, (128, 110, 92), walk)
    D.on(2)
    fw = hub + (26, -10)
    D.closed(_ellp(fw[0], fw[1], R, R, 30), 2.2, col=(120, 92, 66), wa=0.55)
    # the box: wicker sides on a frame, the pole to the yoke
    D.on(3)
    box = np.array([(-250, -140), (-60, -140), (-56, -70), (-246, -70)])
    D.closed(box, 2.8, col=(176, 150, 110), wa=0.5)
    D.hatch(box, 62, 11, 1.0, 0.45)
    D.hatch(box, -62, 11, 1.0, 0.3)
    for xx in (-250, -186, -122, -60):
        D.ln(seg((xx, -146), (xx + 2, -70), 6), 2.2, 0.9)
    D.pen(seg((-258, -146), (-52, -146), 10), 3.0)
    D.pen(np.array([(-58, -82), (80, -112), (226, -152)]), 3.0)            # the pole up to the yoke
    D.on(6)
    yoke = np.array([(214, -160), (290, -174), (290, -163), (214, -149)])
    D.closed(yoke, 2.2, col=WOOD, wa=0.55)
    if load:
        D.on(2)
        for cxx, r_ in ((-210, 22), (-166, 18), (-120, 24)):
            D.closed(np.vstack([arc(cxx, -140, r_, r_ * 0.8, 180, 360, 12)]), 2.0, col=LINEN, wa=0.5)
    _ox_ops(D, phase, 150, 0, 4, (156, 134, 108), walk)
    D.on(6)
    D.closed(yoke, 2.2, col=WOOD, wa=0.55)
    D.ln(np.array([(232, -154), (236, -120)]), 1.6, 0.8)
    # the near solid wheel: three planks, a hub, two cross-battens; turns with wheel
    D.on(7)
    D.closed(_ellp(hub[0], hub[1], R, R, 36), 2.8, col=(150, 116, 80), wa=0.55)
    D.ln(_closed(_ellp(hub[0], hub[1], R - 6, R - 6, 36)), 1.2, 0.6)
    for dd in (-0.34, 0.34):
        c_ = math.cos(wheel), math.sin(wheel)
        nx, ny = -c_[1], c_[0]
        h = math.sqrt(max(0.0, 1 - dd * dd)) * (R - 2)
        p = hub + np.array([nx, ny]) * dd * R
        D.ln(seg(p - np.array(c_) * h, p + np.array(c_) * h, 6), 1.5, 0.85, 0.2)
    for dd in (-0.62, 0.62):
        c2 = (math.cos(wheel + math.pi / 2), math.sin(wheel + math.pi / 2))
        p = hub + np.array(c2) * dd * R
        n2 = np.array([-c2[1], c2[0]]) * (R * 0.72)
        D.ln(seg(p - n2, p + n2, 5), 3.0, 0.8, 0.2)
    D.closed(_ellp(hub[0], hub[1], 11, 11, 14), 2.2, col=(110, 84, 60), wa=0.6)
    return dict(tag=(-250.0, -146.0), ride=[(-215.0, -140.0), (-150.0, -140.0), (-95.0, -140.0)],
                walk=[(-60.0, 0.0), (-320.0, 0.0), (260.0, 0.0)], hub=tuple(hub), head=(310.0, -80.0))


def oxcart_items(x, y, s=1.0, f=1, u=0.0, L=60, speed=40.0, a=1.0, load=True, x_move=True):
    """the ox-cart walking at speed px/s (scaled): returns (items, anchors). x is its position at u=0; with
    x_move=False it walks on the spot (the wheels and legs still move)"""
    dist = speed * u * s
    xx = x + (f * dist if x_move else 0.0)
    D, loc = _build('oxcart', wheel=dist / (52 * s), phase=(dist / (140 * s)) % 1.0, load=load)
    return emit_items(D.ops, xx, y, s, 0.0, f, L, a), _anchors(loc, xx, y, s, 0.0, f)


# ======================================================================= the palace machine
def _gear_pts(cx, cy, r, n, ang, tooth=0.14, broken=None):
    pts = []
    for i in range(n):
        a0 = ang + 2 * math.pi * i / n
        da = 2 * math.pi / n
        rt = r * (1 + tooth)
        if broken is not None and i == broken:
            rt = r * 0.98
        for k, (fa, rr) in enumerate(((0.0, r), (0.18, rt), (0.5, rt), (0.68, r))):
            pts.append((cx + rr * math.cos(a0 + da * fa), cy + rr * math.sin(a0 + da * fa)))
    return np.array(pts)


GEARS = [('grain', (-180.0, 10.0), 92, 16, GRAIN), ('bronze', (10.0, -40.0), 70, 12, BRONZE), ('scribes', (172.0, 30.0), 60, 10, CLAY)]


@_reg('machine')
def _b_machine(D, turn=0.0, broken=0.0, labels=True, frame=True):
    if frame:
        D.on(0)
        D.ln(seg((-300, 150), (300, 150), 20), 2.0, 0.6)
        for (_, (cx, cy), r, n, _) in GEARS:
            D.ln(np.array([(cx - 24, 150), (cx, cy), (cx + 24, 150)]), 2.0, 0.6)
    ratios = [1.0, -92 / 70, 92 / 60]
    for gi, (name, (cx, cy), r, n, col) in enumerate(GEARS):
        a = turn * ratios[gi] + (math.pi / n if gi == 1 else 0.0)
        brk = 3 if (gi == 1 and broken > 0.3) else None
        P = _gear_pts(cx, cy, r, n, a, broken=brk)
        D.on(2 + gi)
        D.closed(P, 2.6, col=col, wa=0.5)
        D.ln(_closed(_ellp(cx, cy, r * 0.62, r * 0.62, 28)), 1.4, 0.7)
        for k in range(4):
            aa = a + k * math.pi / 2
            D.ln(seg((cx + 12 * math.cos(aa), cy + 12 * math.sin(aa)), (cx + r * 0.6 * math.cos(aa), cy + r * 0.6 * math.sin(aa)), 4),
                 2.0, 0.85)
        D.closed(_ellp(cx, cy, 12, 12, 14), 2.0, col=(110, 90, 70), wa=0.6)
        if gi == 1 and broken > 0:
            k_ = min(1.0, broken / 0.6)
            crack = np.array([(cx + 8, cy - 10), (cx + 22, cy - 26), (cx + 18, cy - 40), (cx + 34, cy - 56), (cx + 38, cy - 76)])
            crack = rot(crack, (cx, cy), a)
            D.pen(crack[:max(2, int(len(crack) * k_ + 0.5))], 3.0)
            if broken > 0.6:
                # the lost tooth, fallen below
                q = _gear_pts(0, 0, r, n, 0)[12:16] * 0.9
                D.closed(q - q.mean(0) + (cx + 40, 130), 2.0, col=col, wa=0.5)
    if labels:
        D.on(8)
        for (name, (cx, cy), r, n, _) in GEARS:
            D.text(name, cx, cy + r + 46 if cy > 0 else cy - r - 34, 34, 'serif_i', 0.95)
    return dict(tag=(-180.0, 10.0 - 92 * 1.14), centres=[tuple(g[1]) for g in GEARS])


def machine_items(u, x, y, s=1.0, L=60, run=(0.0, 3.0), break_at=None, rate=0.6, labels=True):
    """the machine as dynamic items at time u: turning between run[0] and run[1] (then stopped); from break_at the
    'bronze' gear cracks and drops a tooth (and the others shudder once)"""
    t_on = min(max(0.0, u - run[0]), run[1] - run[0])
    turn = rate * t_on
    brk = 0.0 if break_at is None else max(0.0, min(1.0, (u - break_at) / 0.8))
    jolt = 0.0
    if break_at is not None and 0 < u - break_at < 0.4:
        jolt = 0.03 * math.sin((u - break_at) * 60)
    D, loc = _build('machine', turn=turn + jolt, broken=brk, labels=labels)
    return emit_items(D.ops, x, y, s, 0.0, 1, L)


# ======================================================================= bronze forming (animated helper)
def bronze_items(k, x, y, s=1.0, L=60, labels=False):
    """k 0..1: copper (left) and tin (right) slide together, melt into one lump, then a blade draws out"""
    out = []
    ease = lambda v: 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, v)))
    if k < 0.5:
        m = ease(k / 0.35)
        fade = 1.0 - max(0.0, (k - 0.35) / 0.15)
        cx_c = x - (230 - 150 * m) * s
        cx_t = x + (210 - 150 * m) * s
        out += items('ingot_copper', cx_c, y, 0.7 * s, -6 * (1 - m), L, a=fade)
        out += items('ingot_tin', cx_t, y, 0.62 * s, 8 * (1 - m), L + 2, a=fade)
        if labels and k < 0.3:
            out.append(('t', dict(txt='copper', x=cx_c, y=y + 90 * s, size=int(36 * s), font='serif_i', anchor='mm', red=False,
                                  track=0), 0.9, 1.0, L + 9))
            out.append(('t', dict(txt='tin', x=cx_t, y=y + 90 * s, size=int(36 * s), font='serif_i', anchor='mm', red=False,
                                  track=0), 0.9, 1.0, L + 9))
    if 0.3 < k < 0.62:
        g = min(1.0, (k - 0.3) / 0.15) * (1 - max(0.0, (k - 0.52) / 0.1))
        r_ = 70 * s
        P = smooth((x - r_ * 1.4, y + 6 * s), (x - r_ * 0.9, y - r_ * 0.55), (x, y - r_ * 0.7), (x + r_ * 0.9, y - r_ * 0.5),
                   (x + r_ * 1.4, y + 6 * s), (x, y + r_ * 0.4), (x - r_ * 1.4, y + 6 * s))
        if g > 0.5:
            out.append(('f', P, 1.0, L + 4))
        out.append(('w', P, (232, 168, 92), 0.6 * g, L + 4))
        out.append(('w', P, BRONZE, 0.5 * g, L + 5))
        out.append(('s', P, 2.6 * s ** 0.5, g, L + 5))
        out.append(('p', smooth((x - r_ * 0.8, y - r_ * 0.3), (x - r_ * 0.2, y - r_ * 0.5), (x + r_ * 0.3, y - r_ * 0.45)), 2.4, 0.7 * g, L + 5))
    if k >= 0.5:
        e = ease((k - 0.5) / 0.4)
        e = max(0.08, e)
        out += items('bronze_blade', x + (150 - 165 * e) * s, y, s, 0.0, L + 6, length=e, hilt=k > 0.82,
                     glow=max(0.0, 1 - (k - 0.5) / 0.3))
    return out


def bronze_forming(sk, x, y, k=1.0, s=1.0, t0=None, dur=None, pre=False, layer=60):
    """a still of the bronze helper at stage k (k=1: the finished blade)"""
    its = bronze_items(k, x, y, s, layer)
    t = sk.t if t0 is None else t0
    for it in its:
        sk.items.append(_timed(it, PRE_T if pre else t, 0.0 if pre else (dur or 0.6)))
    return dict(tag=(x - 230 * s, y))


def _timed(it, t, d):
    if it[0] == 't':
        return ('t', it[1], it[2], it[4], t, d)
    return it + (t, d)


# ======================================================================= ships
def _bird_head(D, base, up_len, f_out, crest=True):
    """a post rising from base, curving outward into a bird's (duck's) head with a beak pointing outward"""
    bx, by = base
    s_ = f_out
    post = smooth((bx, by), (bx + s_ * 6, by - up_len * 0.6), (bx + s_ * 2, by - up_len), (bx + s_ * 14, by - up_len - 18), n=20)
    d = np.gradient(post, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    nrm /= np.maximum(1e-6, np.hypot(nrm[:, 0], nrm[:, 1]))[:, None]
    wid = np.linspace(9, 6, len(post))[:, None]
    P = np.vstack([post + nrm * wid, (post - nrm * wid)[::-1]])
    D.closed(P, 2.4, col=HULL, wa=0.55)
    hc = np.array([bx + s_ * 20, by - up_len - 24])
    head = _ellp(hc[0], hc[1], 15, 12, 16)
    D.closed(head, 2.4, col=HULL, wa=0.6)
    beak = np.array([hc + (s_ * 10, -6), hc + (s_ * 36, 2), hc + (s_ * 10, 7)])
    D.closed(beak, 2.2, col=HULL, wa=0.6)
    if crest:
        D.ln(np.array([hc + (-s_ * 6, -10), hc + (-s_ * 12, -24)]), 2.2, 0.9)
    D.ink(_ellp(hc[0] + s_ * 4, hc[1] - 3, 2.6, 2.6, 8), 0.9)
    return hc


def _lion_head(D, at, f_out=1):
    hx, hy = at
    s_ = f_out
    mane = np.array([(hx + s_ * c * 26, hy + sn * 24) for c, sn in
                     [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15, endpoint=False)]])
    mane = mane + np.array([(s_ * (5 if i % 2 else -2) * math.cos(i), (5 if i % 2 else -2) * math.sin(i)) for i in range(15)])
    D.closed(mane, 2.2, col=OCHRE, wa=0.55)
    face = np.array([(hx, hy - 14), (hx + s_ * 30, hy - 10), (hx + s_ * 40, hy + 2), (hx + s_ * 34, hy + 14), (hx + s_ * 10, hy + 16)])
    D.closed(smooth(*face, face[0]), 2.2, col=(196, 156, 92), wa=0.6)
    D.ln(np.array([(hx + s_ * 22, hy + 6), (hx + s_ * 40, hy + 6)]), 1.4, 0.9)        # the open jaw
    D.ink(_ellp(hx + s_ * 22, hy - 4, 2.5, 2.2, 8), 0.9)
    D.ln(np.array([(hx + s_ * 4, hy - 16), (hx + s_ * 8, hy - 28), (hx + s_ * 14, hy - 16)]), 1.6, 0.9)    # ear


def _heads(D, xs, y, kind, rng):
    """small crew heads along a rail: no faces; kind 'feather' | 'horn' | 'wig' | 'mixed'"""
    for i, x in enumerate(xs):
        k = kind if kind != 'mixed' else ('feather' if i % 3 != 1 else 'horn')
        r_ = 8.5
        hy = y - r_ - rng.uniform(0, 4)
        D.ink(_ellp(x, hy, r_, r_ * 1.08, 12), 0.95)
        D.ink(np.array([(x - 6, hy + 6), (x + 6, hy + 6), (x + 8, y + 2), (x - 8, y + 2)]), 0.95)
        if k == 'feather':
            for j in range(7):
                t = j / 6 * 2 - 1
                D.ln(np.array([(x + t * 7, hy - 6), (x + t * 11, hy - 28 + 4 * t * t)]), 2.6, 0.95, 0.1)
            D.ln(seg((x - 10, hy - 5), (x + 10, hy - 5), 3), 3.0, 0.95, 0)
        elif k == 'horn':
            for sg in (-1, 1):
                D.ln(np.array([(x + sg * 6, hy - 6), (x + sg * 16, hy - 14), (x + sg * 14, hy - 26)]), 2.6, 0.95, 0.1)
            D.ink(_ellp(x, hy - 16, 3.5, 3.5, 8), 0.95)
        elif k == 'wig':
            D.ink(np.array([(x - 10, hy - 6), (x + 6, hy - 10), (x + 10, hy + 8), (x - 12, hy + 12)]), 0.95)


def _shields(D, xs, y, col=(176, 150, 110)):
    for x in xs:
        P = _ellp(x, y, 13, 13, 18)
        D.closed(P, 1.8, col=col, wa=0.55)
        D.ink(_ellp(x, y, 3, 3, 8), 0.9)


@_reg('ship')
def _b_ship(D, kind='merchant', sail=None, oars=None, phase=0.0, crew=True, part='all', mast_fall=0.0):
    """see ship(); part: 'all' | 'hull' | 'rig' (for the collision: the mast and sail fall as one piece)"""
    rng = np.random.default_rng({'merchant': 1, 'sea': 2, 'egypt': 3, 'grain': 4}[kind])
    if sail is None:
        sail = {'merchant': 1.0, 'sea': 0.0, 'egypt': 0.0, 'grain': 1.0}[kind]
    if oars is None:
        oars = {'merchant': 0, 'sea': 0, 'egypt': 9, 'grain': 0}[kind]
    hull_on = part in ('all', 'hull')
    rig_on = part in ('all', 'rig')
    # ---- hull profile (waterline y=0, bow +x)
    if kind == 'merchant':
        sheer = smooth((-330, -96), (-280, -62), (-100, -46), (120, -48), (290, -62), (330, -90))
        wl = (-290, 280)
        mast_x, mast_h = 10.0, 380.0
    elif kind == 'sea':
        sheer = smooth((-300, -70), (-260, -52), (0, -42), (260, -52), (300, -70))
        wl = (-260, 260)
        mast_x, mast_h = 0.0, 320.0
    elif kind == 'egypt':
        sheer = smooth((-330, -110), (-290, -60), (0, -44), (250, -56), (310, -70))
        wl = (-270, 260)
        mast_x, mast_h = -10.0, 330.0
    else:   # grain
        sheer = smooth((-320, -100), (-270, -72), (0, -60), (260, -72), (310, -96))
        wl = (-280, 270)
        mast_x, mast_h = 0.0, 400.0
    bottom = smooth((sheer[-1][0], sheer[-1][1]), (wl[1] + 20, -24), (wl[1], 0), (0, 8), (wl[0], 0), (wl[0] - 24, -24),
                    (sheer[0][0], sheer[0][1]))
    hullP = np.vstack([sheer, bottom[1:-1]])
    loc = dict(mast=(mast_x, -mast_h), mast_foot=(mast_x, float(np.interp(mast_x, sheer[:, 0], sheer[:, 1]))),
               bow=(float(sheer[-1][0]), float(sheer[-1][1])), stern=(float(sheer[0][0]), float(sheer[0][1])))
    deck = lambda xx: float(np.interp(xx, sheer[:, 0], sheer[:, 1]))
    # ---- far side / behind: oars far, steering oar
    if hull_on:
        D.on(0)
        if kind in ('merchant', 'grain', 'egypt'):
            sx = sheer[0][0] + 40
            so = np.array([(sx, deck(sx) - 10), (sx - 70, 30)])
            D.pen(so, 4.0)
            blade = np.array([(sx - 52, 4), (sx - 78, 50), (sx - 92, 46), (sx - 66, 0)])
            D.closed(blade, 2.0, col=WOOD, wa=0.5)
        # ---- the hull
        D.on(2)
        D.closed(hullP, 3.0, col=HULL if kind in ('sea', 'egypt') else WOOD, wa=0.6)
        D.wash(np.vstack([sheer + (0, 18), bottom[1:-1]]), (80, 62, 48), 0.25)
        for k in (12, 24):
            st = np.array([p for p in sheer if wl[0] - 10 < p[0] < wl[1] + 10]) + (0, k)
            D.ln(st, 1.2, 0.55)
        # ---- ends
        D.on(3)
        if kind == 'merchant':
            post = smooth(sheer[0], (-350, -140), (-342, -170), (-322, -176), n=20)
            D.pen(post, 6.0)
            D.pen(smooth(sheer[-1], (342, -118), (340, -132), n=10), 5.0)
            fence = np.array([(x, deck(x)) for x in np.linspace(-220, 220, 30)])
            D.closed(np.vstack([fence, (fence + (0, -26))[::-1]]), 2.0, col=(190, 160, 110), wa=0.45)
            for x in np.linspace(-214, 214, 24):
                D.ln(seg((x, deck(x) - 25), (x, deck(x) - 1), 3), 1.0, 0.7, 0.2)
            if crew:
                # cargo: jar necks and the edge of an ingot stack above the fence
                for x in (-160, -120, -80, 60, 100):
                    D.closed(np.array([(x - 7, deck(x) - 26), (x + 7, deck(x) - 26), (x + 5, deck(x) - 42), (x - 5, deck(x) - 42)]),
                             1.6, col=TERRA, wa=0.55)
                _heads(D, [-250, 200], deck(-250) + 2, 'none', rng)
        elif kind == 'sea':
            loc['prow'] = tuple(_bird_head(D, (sheer[-1][0], sheer[-1][1] + 4), 110, 1))
            _bird_head(D, (sheer[0][0], sheer[0][1] + 4), 100, -1)
            for (x0, x1) in ((-250, -170), (170, 250)):          # raised fighting decks
                D.closed(np.array([(x0, deck(x0) - 30), (x1, deck(x1) - 30), (x1, deck(x1)), (x0, deck(x0))]), 2.2,
                         col=HULL, wa=0.45)
            if crew:
                _heads(D, list(np.linspace(-150, 150, 8)), deck(0) - 4, 'mixed', rng)
                _shields(D, list(np.linspace(-140, 140, 7)), deck(0) - 6)
        elif kind == 'egypt':
            # the lion-head prow on a forward post, the papyrus stern
            px = sheer[-1][0]
            D.pen(np.array([(px - 20, sheer[-1][1] + 6), (px + 26, sheer[-1][1] - 16)]), 7.0)
            _lion_head(D, (px + 30, sheer[-1][1] - 26), 1)
            loc['prow'] = (px + 56.0, sheer[-1][1] - 26.0)
            st = smooth(sheer[0], (-352, -160), (-336, -196), n=16)
            D.pen(st, 7.0)
            umb = np.array([(-336, -196), (-366, -228), (-330, -238), (-306, -222)])
            D.closed(umb, 2.2, col=(150, 140, 96), wa=0.55)
            bulwark = np.array([(x, deck(x) - 24) for x in np.linspace(-240, 230, 24)])
            D.closed(np.vstack([np.array([(x, deck(x)) for x in np.linspace(-240, 230, 24)]), bulwark[::-1]]), 2.2,
                     col=(196, 176, 130), wa=0.5)
            for x in np.linspace(-230, 220, 14):
                D.ln(seg((x, deck(x) - 22), (x, deck(x) - 2), 2), 1.2, 0.6)
            if crew:
                _heads(D, list(np.linspace(-200, 180, 9)), deck(0) - 22, 'wig', rng)
        else:   # grain
            D.pen(smooth(sheer[0], (-344, -150), (-326, -170), n=14), 6.0)
            D.pen(smooth(sheer[-1], (332, -130), (322, -146), n=10), 5.0)
            heap = []
            for k in range(9):
                cx_ = -200 + k * 50
                heap.append((cx_, deck(cx_) - 28 - 18 * math.sin(math.pi * (k + 0.5) / 9)))
            for k, (cx_, cy_) in enumerate(heap):
                P = _ellp(cx_, cy_, 30, 22, 18)
                D.closed(P, 2.0, col=LINEN if k % 2 else (210, 192, 152), wa=0.55)
                D.ln(seg((cx_ - 6, cy_ - 20), (cx_ + 2, cy_ - 28), 2), 1.6, 0.8)
            for k in range(6):
                D.ln(smooth((-230 + k * 10, deck(-230) - 4), (-100 + k * 40, -150), (200 - k * 8, deck(200) - 4)), 0.9, 0.4, 0.2)
        # oars (near side) with phase
        if oars:
            D.on(4)
            xs = np.linspace(-190, 170, oars)
            for i, xo in enumerate(xs):
                sw = math.sin(2 * math.pi * phase + 0.0)
                top = np.array([xo + 14 * sw, deck(xo) - 18])
                bot = np.array([xo - 50 - 28 * sw, 34 + 6 * math.cos(2 * math.pi * phase)])
                D.ln(seg(top, bot, 6), 2.4, 0.95, 0.1)
                d = bot - top
                d /= np.hypot(*d)
                nn = np.array([-d[1], d[0]])
                bl = np.array([bot - d * 22 + nn * 5, bot + nn * 5, bot - nn * 5, bot - d * 22 - nn * 5])
                D.closed(bl, 1.4, col=WOOD, wa=0.5, occ=False)
    # ---- the rig (mast, yard, sail, stays) on its own sub-layer
    if rig_on:
        foot = np.array(loc['mast_foot'])
        R = Ink(rng.integers(0, 99) + 7)
        R.on(1)
        top = np.array([mast_x, -mast_h])
        R.pen(np.array([foot + (0, 4), top]), 5.0)
        yw = {'merchant': 190, 'sea': 150, 'egypt': 170, 'grain': 200}[kind]
        yy = top[1] + 24
        yard = smooth((mast_x - yw, yy + 8), (mast_x, yy), (mast_x + yw, yy + 8))
        R.on(5)
        R.pen(yard, 4.0)
        if kind in ('sea', 'egypt'):
            nest = np.array([(mast_x - 16, top[1] - 6), (mast_x + 16, top[1] - 6), (mast_x + 12, top[1] + 16), (mast_x - 12, top[1] + 16)])
            R.closed(nest, 2.2, col=WOOD, wa=0.55)
            if crew:
                _heads(R, [mast_x + 2], top[1] - 4, 'feather' if kind == 'sea' else 'wig', rng)
        if sail > 0.02:
            by = yy + (abs(foot[1]) - abs(yy) - 40) * sail + 0
            by = yy + (foot[1] - 40 - yy) * sail
            belly = 26 * sail
            Ls = smooth((mast_x - yw, yy + 8), (mast_x - yw - belly * 0.3, (yy + by) / 2), (mast_x - yw + 4, by))
            Rs = smooth((mast_x + yw, by), (mast_x + yw + belly, (yy + by) / 2), (mast_x + yw, yy + 8))
            boom = smooth((mast_x - yw + 4, by), (mast_x, by + 10 * sail), (mast_x + yw, by))
            SP = np.vstack([yard, Rs, boom[::-1], Ls[::-1]])
            R.on(3)
            R.occ(SP)
            R.wash(SP, SAILW, 0.5)
            R.wash(np.vstack([Rs, ((Rs - (mast_x + yw, 0)) * (0.2, 1) + (mast_x + yw - 40, 0))[::-1]]), (176, 160, 130), 0.3)
            R.pen(Ls, 2.0)
            R.pen(Rs, 2.0)
            R.pen(boom, 3.6 if kind == 'merchant' else 2.4)
            for k in range(1, 7):
                xk = mast_x - yw + 2 * yw * k / 7
                R.ln(seg((xk, yy + 10), (xk + belly * 0.4 * math.sin(math.pi * k / 7), by - 2), 5), 1.0, 0.45, 0.4)
            R.pen(np.array([foot + (0, 4), top]), 5.0)
        else:
            furl = np.vstack([yard + (0, -3), (yard + (0, 14))[::-1]])
            R.closed(furl, 2.2, col=SAILW, wa=0.55)
            for k in range(8):
                xk = mast_x - yw + 20 + k * (2 * yw - 40) / 7
                R.ln(arc(xk, yy + 10, 7, 10, 20, 160, 6), 1.2, 0.7)
        R.on(0)
        R.ln(np.array([top, loc['bow']]), 1.4, 0.75, 0.2)
        R.ln(np.array([top, loc['stern']]), 1.4, 0.75, 0.2)
        R.ln(np.array([top + (0, 10), (mast_x - yw + 10, yy + 8)]), 1.0, 0.5, 0.2)
        R.ln(np.array([top + (0, 10), (mast_x + yw - 10, yy + 8)]), 1.0, 0.5, 0.2)
        D.ops += _rot_ops(R.ops, tuple(foot), mast_fall) if mast_fall else R.ops
    loc['tag'] = loc['stern']
    loc['rail'] = (0.0, deck(0) - 10)
    return loc


def _sea_ops(D, x0, x1, u, wake=1.0, speed=1.0, seed=0, stern=-300, bow=300):
    """strokes on the water round a hull at y=0: ripples, a bow wave, a wake trailing behind (in local coords)"""
    rng = np.random.default_rng(seed)
    D.on(8)
    # water line strokes across the hull foot (the hull sits IN the water)
    for k in range(7):
        xa = x0 + (x1 - x0) * k / 7 + rng.uniform(-10, 10)
        D.ln(wave_seg(xa, xa + rng.uniform(40, 80), 2 + rng.uniform(0, 3), 3, 60, u * 2 + k), 1.6, 0.8, 0)
    D.on(9)
    D.pale(smooth((bow - 6, -6), (bow + 18, -18), (bow + 34, -6)), 2.6, 0.75 * wake)
    D.ln(smooth((bow - 10, 2), (bow + 22, -10), (bow + 46, 4)), 1.6, 0.8 * wake, 0)
    if wake > 0:
        for k in range(6):
            ph = (u * 0.5 * speed + k / 6) % 1.0
            xx = stern - 30 - ph * 360
            yy = 8 + ph * 26 * (1 if k % 2 else -0.3)
            ln_ = 50 * (1 - ph) + 16
            al = wake * (1 - ph) * 0.9
            D.ln(seg((xx, yy), (xx - ln_, yy + (4 if k % 2 else -2)), 4), 1.6, al, 0)
            if k % 2 == 0:
                D.pale(seg((xx + 6, yy - 3), (xx - ln_ * 0.6, yy - 2), 3), 2.0, al * 0.7)


def wave_seg(xa, xb, y, amp, per, ph):
    xs = np.linspace(xa, xb, 10)
    return np.stack([xs, y + amp * np.sin(xs / per * 2 * math.pi + ph)], 1)


def ship(sk, x, y, kind='merchant', s=1.0, ang=0.0, t0=None, dur=None, pre=False, layer=60, f=1, water=True, **kw):
    """draw a ship (see the module docstring); returns anchors (tag, mast, bow, stern, prow, rail)"""
    D, loc = _build('ship', kind=kind, **kw)
    if water:
        _sea_ops(D, -280, 280, 0.0, wake=0.0)
    rng_, end = emit_sketch(sk, D.ops, x, y, s, ang, f, t0, dur, pre, layer)
    an = _anchors(loc, x, y, s, ang, f)
    an.update(items=rng_, end=end, box=_box(D.ops, x, y, s, ang, f))
    return an


def ship_items(kind, x, y, s=1.0, f=1, u=0.0, L=60, bob=1.0, wake=1.0, speed=0.0, a=1.0, **kw):
    """a ship sailing at time u (gentle bob and pitch, oars sweeping, wake). speed px/s moves it along +x*f.
    Returns (items, anchors)."""
    xx = x + f * speed * u * s
    dy = 4.0 * s * bob * math.sin(u * 1.6 + x * 0.01)
    pitch = 1.3 * bob * math.sin(u * 1.1 + 0.7 + x * 0.013)
    kw.setdefault('phase', (u * 0.55) % 1.0)
    D, loc = _build('ship', kind=kind, **kw)
    W = Ink(5)
    _sea_ops(W, -280, 280, u, wake=wake, speed=1.0 + speed / 40.0)
    its = emit_items(D.ops, xx, y + dy, s, pitch * f, f, L, a)
    its += emit_items(W.ops, xx, y, s, 0.0, f, L, a)
    return its, _anchors(loc, xx, y + dy, s, pitch * f, f)


def collision_items(u, x, y, s=1.0, L=60, a_kind='egypt', b_kind='sea', t_meet=2.0, gap=900.0):
    """two ships close from either side and collide at (x, y) at t_meet (wide and abstract): A from the left facing
    +x, B from the right facing -x. After contact B heels over, its mast falls, a splash goes up and debris floats."""
    out = []
    ease = lambda v: 1 - (1 - max(0.0, min(1.0, v))) ** 2
    m = ease(u / t_meet)
    after = max(0.0, u - t_meet)
    ax = x - (gap * (1 - m) + 300) * s
    bx = x + (gap * (1 - m) + 300) * s
    # A: shudders once then holds
    sh = 2.5 * math.exp(-after * 3) * math.sin(after * 30) if after > 0 else 0.0
    ia, _ = ship_items(a_kind, ax - after * 10 * s, y, s, 1, u, L, bob=0.8, wake=1.0 - min(1, after), sail=0.0)
    out += ia
    # B: heels away and settles lower; the rig falls
    heel = min(24.0, after * 14.0)
    sink = min(40.0, after * 16.0) * s
    fall = min(80.0, max(0.0, after - 0.4) * 70.0)
    D, loc = _build('ship', kind=b_kind, part='hull', sail=0.0)
    out += emit_items(D.ops, bx + after * 30 * s, y + sink, s, heel + sh, -1, L + 0.5)
    R, _ = _build('ship', kind=b_kind, part='rig', sail=0.0, mast_fall=fall)
    out += emit_items(R.ops, bx + after * 30 * s, y + sink, s, heel + sh, -1, L + 0.6)
    W = Ink(9)
    _sea_ops(W, -280, 280, u, wake=0.0)
    out += emit_items(W.ops, bx + after * 30 * s, y, s, 0.0, -1, L + 0.7)
    # the splash at the meeting point
    if 0 < after < 1.6:
        k = after / 1.6
        rng = np.random.default_rng(3)
        cx = x
        for i in range(12):
            ang = math.radians(-160 + i * 12 + rng.uniform(-4, 4))
            r0, r1 = (40 + 200 * k) * s, (90 + 300 * k) * s * rng.uniform(0.6, 1.0)
            p0 = np.array([cx + math.cos(ang) * r0 * 0.6, y - 40 * s + math.sin(ang) * r0])
            p1 = np.array([cx + math.cos(ang) * r1 * 0.6, y - 40 * s + math.sin(ang) * r1 + 120 * k * k * s])
            al = (1 - k) * 0.95
            out.append(('s', seg(p0, p1, 4), 2.2 * s ** 0.5, al, L + 9))
            if i % 2 == 0:
                out.append(('p', seg(p0 + (4, 0), (p0 + p1) / 2, 3), 3.0 * s ** 0.5, al * 0.8, L + 9))
    # debris: a round shield and a broken oar drifting off
    if after > 0.6:
        dd = after - 0.6
        sx_, sy_ = x + (80 + 60 * dd) * s, y + 14 * s + 3 * s * math.sin(u * 2)
        P = _ellp(sx_, sy_, 22 * s, 7 * s, 18)
        out += [('f', P, 1.0, L + 9), ('w', P, (176, 150, 110), 0.55, L + 9), ('s', _closed(P), 2.0 * s ** 0.5, 0.9, L + 9)]
        o0 = np.array([x - (40 + 40 * dd) * s, y + 20 * s])
        out.append(('s', np.array([o0, o0 + (90 * s, -10 * s)]), 3.0 * s ** 0.5, 0.9, L + 9))
    return out


def ship_sketch_kinds():
    return ['merchant', 'sea', 'egypt', 'grain']


# ======================================================================= public wrappers
def _wrap(name, doc):
    def fn(sk, x, y, s=1.0, ang=0.0, t0=None, dur=None, pre=False, layer=60, f=1, **kw):
        return draw(sk, name, x, y, s, ang, t0, dur, pre, layer, f, **kw)

    def fn_items(x, y, s=1.0, ang=0.0, L=60, f=1, a=1.0, **kw):
        return items(name, x, y, s, ang, L, f, a, **kw)
    fn.__name__, fn_items.__name__ = name, name + '_items'
    fn.__doc__ = doc
    fn_items.__doc__ = doc + ' (dynamic items)'
    return fn, fn_items


for _n, _d in [('ingot_copper', 'oxhide copper ingot'), ('ingot_tin', 'tin ingot'), ('ingot_glass', 'blue glass ingot'),
               ('scarab', 'gold scarab'), ('tablet_linearb', 'Linear B tablet'), ('tablet_cuneiform', 'cuneiform tablet'),
               ('bronze_blade', 'bronze sword blade'), ('feathered_crown', 'feathered crown'),
               ('horned_helmet', 'horned helmet'), ('sediment_core', 'sediment core'), ('tree_rings', 'juniper slice'),
               ('plumb_wall', 'wall and plumb line'), ('grain_sack', 'grain sack'), ('grain_jar', 'grain jar'),
               ('juniper_beam', 'juniper beam'), ('arrowheads', 'arrowheads'), ('oxcart', 'ox-cart'),
               ('machine', 'palace machine')]:
    _f1, _f2 = _wrap(_n, _d)
    globals()[_n] = _f1
    if _n + '_items' not in globals():
        globals()[_n + '_items'] = _f2

EXHIBITS = ['ingot_copper', 'ingot_tin', 'ingot_glass', 'scarab', 'tablet_linearb', 'tablet_cuneiform', 'bronze_blade',
            'feathered_crown', 'horned_helmet', 'sediment_core', 'tree_rings', 'plumb_wall', 'grain_sack', 'grain_jar',
            'juniper_beam', 'arrowheads', 'oxcart', 'machine']


def _fix_core(an):
    """sediment_core anchors: band corners as two points for core_mark"""
    return an


_core_draw = globals()['sediment_core']


def sediment_core(sk, x, y, s=1.0, ang=0.0, t0=None, dur=None, pre=False, layer=60, f=1, **kw):
    """sediment core; an['bandpts'] = ((x0, y0), (x1, y1)) the dry band's corners (screen) for core_mark"""
    an = _core_draw(sk, x, y, s, ang, t0, dur, pre, layer, f, **kw)
    b = an['band']
    p0 = _xf([(b[0], b[1])], x, y, s, ang, f)[0]
    p1 = _xf([(b[2], b[3])], x, y, s, ang, f)[0]
    an['bandpts'] = ((float(min(p0[0], p1[0])), float(min(p0[1], p1[1]))), (float(max(p0[0], p1[0])), float(max(p0[1], p1[1]))))
    return an
