"""Lost Worlds, film 2 (The Bronze Age Collapse): the drawn places (story plan, sections 3 and 5).

Same calling convention as film 1's sets (sets.py), so chapter builders work the same way:

    an = set_xxx(sk, variant, t0=0.0, pre=False, dur=None, layer=0, x0=0, width=1920, tod=<default>, seed=..., **kw)

  sk       an ink2.Sketch; the set inks into it, big forms first, detail after, washes bleeding in after the lines
  variant  the camera place or state (each set's docstring lists them)
  t0       shot time of the first stroke; pre=True: fully drawn at the shot's first frame (things we return to)
  dur      squeeze (or gently stretch) the inking into dur seconds (default ceiling 14 s)
  layer    the set uses layers layer .. layer+8:  +0 sky, +1 far, +2 back, +3 middle, +4 main, +5 main detail,
           +6 foreground, +7 foreground detail, +8 light and ground washes
  x0,width the world span in x (layouts are drawn for 1920 x 1080; width stretches skies, seas and grounds)
  tod      light: 'day' | 'raking' (low sun from the left: Thebes) | 'harbour' (bright sea light: Ugarit) |
           'haze' (hill haze: Hattusa) | 'dusk' | 'fire' (night lit by burning) | 'night'.  Sets the returned 'night'.
  ink_from 0..1: open with that share of the inking already down (a shot that returns to a set mid-way)
  pale     True or 0..1: the pale memory line (from sets.py)

Returns a dict of anchors (all world coordinates, 1920 x 1080 frame):
  'ground'  f(x) -> y where figures stand        'fig_s'  f(x) -> cast.put scale s for an adult at that x
  'behind_layer'  layer for figures standing BEHIND the foreground (layer+5): foreground props still overlap them
  'fig'     layer for figures in front of everything (layer+10)          'fx'  layer for fx (layer+40)
  'lights'  [(x, y, r)] light sources / sunlit spots                     'night' value for ink2.compose
  'focus'   (x, y) the set's focal point          'cam_*' (z, cx, cy) suggested push-in cameras
  't_end', 'items', 'layers', 'bounds' as in film 1;  named points listed in each docstring

Sets
  set_thebes_wall(variant)  1  'text' | 'text_close' | 'lifted' | 'reliefs' | 'oxcarts' | 'ships' | 'land'
                               cartouche_items(u, k, x, y, s=1, L=60)   dynamic: cartouche k drawn at (x, y) (lift-off)
  set_citadel(variant, state)  2  variant 'wide' | 'gate' | 'megaron';  state 'lived' | 'burned' | 'after'
  set_archive(variant, state)  3  variant 'room' | 'shelf';  state 'kept' | 'burned'
  set_ugarit(variant)       4  'harbour' | 'empty' | 'courtyard'
  set_hattusa(variant)      5  'gate' | 'hall' | 'hall_burned' | 'leaving' (carts going out by the gate)
  set_storeroom_ba(variant) 6  'wide' | 'scribe'
  set_ashkelon(variant)     7  'plan' | 'marks'          (an excavation plan; four small marks, label slots)
  set_wreck(variant)        8  'cutaway' | 'seabed'
  set_ground(variant)       9  'paper' | 'stone' | 'earth' | 'straw' | 'clay'   (neutral grounds under objects, maps)

Props drawn at a position (current layer): relief_figure, relief_horse, relief_ox, relief_cart, relief_ship,
glyph, cartouche, pithos, tablet_basket, oxhide_ingot, canaanite_jar, hut, merchant_ship.
Colours used only here: VERD (the accent, as a wash), SAND, SOOT, CHAR, CLAYW, STRAW, WATER.
No faces anywhere; relief figures are our own simplified profile line (never traced); no bodies, no blood.
"""
import math
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from ink2 import seg, poly, arc, ell, ellpoly, bez, quad, smooth, wave, rot, plen, GLOW
from sets import (_Run, pen, ln, flick, wash, rect, closed, hatch, soft_band, wobbly, dashed, sea, ridge, bush,
                  cypress, jar as jar_, amphora, PRE_T)
from pal import (OCHRE, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, LINEN, WOOD, HULL, BRONZE, DUSK,
                 DAWNW, SMOKE, LEAFG, EMBERW, PLASTER, BRICK, ASH, GOLDW)

# ---- colours used only by this module
VERD = (62, 138, 120)      # the accent, verdigris, as a WASH (focus marks only)
SAND = (214, 182, 130)     # Theban sandstone
SANDD = (176, 140, 96)     # sandstone in shade
SOOT = (70, 60, 54)        # soot washes
CHAR = (58, 46, 40)        # charred wood
CLAYW = (190, 150, 112)    # unbaked clay tablets
CLAYF = (150, 104, 76)     # tablets baked hard in the fire
STRAW = (222, 200, 140)    # pale straw ground
WATER = (120, 146, 138)    # deep water (the seabed set)
LIMES = (200, 190, 168)    # grey limestone (Mycenae, Hattusa)
ROOF = (168, 132, 92)      # flat mud roofs

LIGHT_BA = {
    'day':     dict(night=0.0, sky=None),
    'raking':  dict(night=0.03, sky=(DUSK, 0.32)),
    'harbour': dict(night=0.0, sky=(SKYW, 0.34)),
    'haze':    dict(night=0.0, sky=(DAWNW, 0.38)),
    'dusk':    dict(night=0.14, sky=(DUSK, 0.5)),
    'fire':    dict(night=0.55, sky=(EMBERW, 0.3)),
    'night':   dict(night=0.66, sky=None),
}
FIG_H = 300.0     # cast.py: an adult is 300 px tall at s = 1


def _light(sk, R, x0, X1, y_top, y_hor, tod, an):
    Lg = LIGHT_BA[tod]
    an['night'] = Lg['night']
    an['tod'] = tod
    if Lg['sky'] is not None:
        col, a = Lg['sky']
        soft_band(R.L(0), x0, X1, y_top - 40, y_hor + 4, col, a, n=4, amp=30, seed=7, delay=0.1)


def _finish(R, an, fig_h=None, gy=None):
    """common anchors: behind_layer, fig, fig_s (from an adult's height in px at ground y)"""
    L0 = R.L0
    an.setdefault('behind_layer', L0 + 5)
    an['fig'] = L0 + 10
    an['fx'] = L0 + 40
    an.setdefault('lights', [])
    if fig_h is not None and 'fig_s' not in an:
        if callable(fig_h):
            an['fig_s'] = lambda x, f=fig_h: f(x) / FIG_H
        else:
            an['fig_s'] = lambda x, v=fig_h: v / FIG_H
    if gy is not None and 'ground' not in an:
        an['ground'] = (lambda x, v=gy: v) if not callable(gy) else gy
    return R.finish(an)


def _vgrad(sk, x0, x1, y0, y1, col, a, n=5, left=True, k0=0):
    """a horizontal light gradient: shade building toward the right (left=True) in n overlapping strips"""
    for i in range(n):
        f = (i + 1) / n
        xa = x0 + (x1 - x0) * (1 - f) if left else x0
        xb = x1 if left else x0 + (x1 - x0) * f
        wash(sk, rect(xa, y0, xb, y1), col, a / n, k=k0 + i + 1, delay=0.2 + 0.05 * i)


# =================================================================== a little transform (wall panels drawn at any scale)
class _T:
    def __init__(self, s=1.0, ox=0.0, oy=0.0):
        self.s, self.ox, self.oy = s, ox, oy

    def __call__(self, P):
        P = np.asarray(P, float)
        return P * self.s + (self.ox, self.oy)

    def w(self, w):
        return w * self.s ** 0.6

    def g(self, geom):
        from shapely import affinity
        return affinity.affine_transform(geom, [self.s, 0, 0, self.s, self.ox, self.oy])


def _cap(p, q, r0, r1=None):
    """a tapered capsule p->q (radius r0 at p, r1 at q) as a shapely polygon"""
    r1 = r0 if r1 is None else r1
    p, q = np.asarray(p, float), np.asarray(q, float)
    n = 5
    parts = [Point(*(p + (q - p) * t)).buffer(r0 + (r1 - r0) * t, 8) for t in np.linspace(0, 1, n)]
    return unary_union(parts).convex_hull


def _chain(pts, r0, r1):
    pts = [np.asarray(p, float) for p in pts]
    rs = np.linspace(r0, r1, len(pts))
    return unary_union([_cap(pts[i], pts[i + 1], rs[i], rs[i + 1]) for i in range(len(pts) - 1)])


def _rings(g):
    gs = getattr(g, 'geoms', [g])
    out = []
    for p in gs:
        if p.is_empty or p.area < 2:
            continue
        out.append(np.asarray(p.exterior.coords))
    return out


def _relief_draw(sk, geom, strokes=(), w=2.2, a=0.95, col=SAND, wa=0.0, shadow=0.42, sun=(1, 1), sh=None,
                 fill_occ=True):
    """draw a raised-relief shape: one clean outline, the cast shadow on the side away from the sun, extra strokes"""
    geom = geom.buffer(0.6).buffer(-0.6)
    if sh is None:
        sh = max(2.0, w * 1.4)
    if shadow > 0:
        from shapely import affinity
        sd = affinity.translate(geom, sun[0] * sh, sun[1] * sh).difference(geom)
        for P in _rings(sd):
            wash(sk, P, UMBERW, shadow, k=2)
    for P in _rings(geom):
        if fill_occ:
            sk.occ(P)
        pen(sk, P, w, a, wob=0.5)
        if wa > 0:
            wash(sk, P, col, wa, k=1)
    for S, sw in strokes:
        ln(sk, S, w=sw, a=a * 0.95, wob=0.3)


# =================================================================== relief rigs (our own simplified profile line)
def relief_figure(kind='egypt', pose='walk', h=200.0, f=1, phase=0.0):
    """a profile relief figure (local coords: feet at 0,0, facing +x*f). kind: 'egypt' (wig, kilt) | 'feather'
    (Sea People, feathered crown, kilt, round shield with pose 'spear') | 'horn' (horned helmet) | 'woman' (long dress,
    long hair) | 'child'. pose: 'walk' | 'bow' | 'spear' | 'rein' | 'stand' | 'bust' (head, torso, arms only: riding
    in a cart) | 'goad' (walks with a stick raised). Returns (geom, strokes) in pixels. Elbows always bend softly."""
    s = h
    U = lambda x, y: (x * s * f, y * s)
    parts, strokes = [], []
    child = kind == 'child'
    head = (0.035, -0.905)
    hr = 0.062 if not child else 0.075
    if child:
        head = (0.03, -0.89)
    parts.append(Polygon(ellpoly(*U(*head), hr * s * 0.92, hr * s * 1.08, 20)))
    parts.append(_cap(U(0.02, -0.86), U(0.01, -0.80), 0.032 * s))                       # neck
    S1, S0 = (0.06, -0.795), (-0.07, -0.795)
    torso = Polygon([U(-0.085, -0.80), U(0.085, -0.80), U(0.05, -0.52), U(-0.05, -0.52)])
    parts.append(torso.buffer(0.012 * s))
    bust = pose == 'bust'
    sw = math.sin(phase * 2 * math.pi)
    if not bust:
        if kind == 'woman':
            parts.append(Polygon([U(-0.07, -0.56), U(0.06, -0.56), U(0.13, -0.02), U(-0.12, -0.02)]).buffer(0.01 * s))
            parts.append(_cap(U(0.10, -0.03), U(0.17, -0.01), 0.018 * s))
        else:
            st = 0.16 if pose in ('walk', 'bow', 'spear', 'goad') else 0.07
            st *= (0.8 + 0.2 * sw)
            for side, ff in ((1, st), (-1, -st * 0.9)):
                knee = (ff * 0.5 + 0.02, -0.26)
                foot = (ff, -0.025)
                parts.append(_chain([U(0.0, -0.50), U(*knee), U(*foot)], 0.036 * s, 0.022 * s))
                parts.append(_cap(U(foot[0] - 0.015, -0.015), U(foot[0] + 0.065, -0.01), 0.017 * s))
            kilt = [U(-0.065, -0.54), U(0.065, -0.54), U(0.13, -0.33), U(-0.075, -0.34)]
            if kind in ('feather', 'horn'):
                kilt = [U(-0.065, -0.54), U(0.065, -0.54), U(0.10, -0.38), U(-0.07, -0.38)]
            parts.append(Polygon(kilt))
    # arms (shoulder, elbow, hand): the elbow is never a hard right angle
    if pose == 'bow':
        arms = [(S1, (0.21, -0.79), (0.36, -0.80)), (S0, (-0.13, -0.83), (0.02, -0.865))]
    elif pose == 'spear':
        arms = [(S1, (0.15, -0.68), (0.25, -0.76)), (S0, (-0.02, -0.66), (0.06, -0.60))]
    elif pose == 'rein':
        arms = [(S1, (0.15, -0.66), (0.30, -0.70)), (S0, (0.08, -0.64), (0.24, -0.66))]
    elif pose == 'goad':
        arms = [(S1, (0.14, -0.70), (0.22, -0.84)), (S0, (-0.08, -0.62), (-0.10, -0.47))]
    elif pose == 'bust':
        arms = [(S1, (0.11, -0.66), (0.20, -0.71))]
    else:
        arms = [(S1, (0.09 + 0.02 * sw, -0.64), (0.13 + 0.04 * sw, -0.50)),
                (S0, (-0.08 - 0.02 * sw, -0.64), (-0.10 - 0.04 * sw, -0.50))]
    for sh_, el, hd in arms:
        parts.append(_chain([U(*sh_), U(*el), U(*hd)], 0.026 * s, 0.018 * s))
    # headgear
    hx, hy = head
    if kind == 'egypt':
        parts.append(Polygon(ellpoly(*U(hx - 0.012, hy - 0.006), 0.07 * s, 0.072 * s, 20)))
        parts.append(_cap(U(hx - 0.045, hy), U(hx - 0.05, hy + 0.10), 0.03 * s, 0.026 * s))
        strokes.append((np.array([U(hx + 0.035, hy - 0.05), U(hx + 0.045, hy + 0.04)]), 1.2))
    elif kind == 'feather':
        fan = Polygon([U(hx - 0.06, hy - 0.04), U(hx + 0.065, hy - 0.04), U(hx + 0.09, hy - 0.20),
                       U(hx + 0.02, hy - 0.225), U(hx - 0.07, hy - 0.205)])
        parts.append(fan.buffer(0.006 * s))
        strokes.append((np.array([U(hx - 0.065, hy - 0.045), U(hx + 0.068, hy - 0.045)]), 1.8))
        for t in np.linspace(-0.05, 0.075, 6):
            strokes.append((np.array([U(hx + t * 0.6, hy - 0.05), U(hx + t * 1.25, hy - 0.205)]), 1.0))
    elif kind == 'horn':
        parts.append(Polygon(np.vstack([arc(*U(hx, hy - 0.005), 0.075 * s, 0.07 * s, 180, 360, 16)])))
        for sg in (-1, 1):
            pts = [U(hx + sg * 0.05, hy - 0.05), U(hx + sg * 0.11, hy - 0.10), U(hx + sg * 0.10, hy - 0.17)]
            parts.append(_chain(pts, 0.018 * s, 0.006 * s))
        parts.append(_cap(U(hx, hy - 0.07), U(hx, hy - 0.12), 0.008 * s))
        parts.append(Polygon(ellpoly(*U(hx, hy - 0.135), 0.022 * s, 0.022 * s, 12)))
    elif kind in ('woman', 'child'):
        parts.append(_cap(U(hx - 0.04, hy - 0.02), U(hx - 0.06, hy + 0.17 if kind == 'woman' else hy + 0.07),
                          0.045 * s, 0.03 * s))
    # weapons
    if pose == 'bow':
        hx2 = 0.36
        bow = smooth(U(hx2 - 0.03, -1.10), U(hx2 + 0.07, -0.80), U(hx2 - 0.03, -0.50))
        strokes.append((bow, 2.2))
        strokes.append((np.array([U(hx2 - 0.03, -1.10), U(0.02, -0.865), U(hx2 - 0.03, -0.50)]), 0.9))
        strokes.append((np.array([U(0.02, -0.865), U(0.44, -0.865)]), 1.1))
    elif pose == 'spear':
        strokes.append((np.array([U(-0.10, -0.60), U(0.52, -0.96)]), 1.8))
        if kind in ('feather', 'horn'):
            parts.append(Polygon(ellpoly(*U(-0.02, -0.64), 0.12 * s, 0.12 * s, 22)))
    elif pose == 'goad':
        strokes.append((np.array([U(0.22, -0.84), U(0.50, -1.02)]), 1.6))
    geom = unary_union(parts)
    if pose == 'spear' and kind in ('feather', 'horn'):
        c = U(-0.02, -0.64)
        strokes.append((ell(c[0], c[1], 0.085 * s, 0.085 * s, 0, 8), 1.1))
        strokes.append((ellpoly(c[0], c[1], 0.018 * s, 0.018 * s, 8), 1.4))
    return geom, strokes


def relief_horse(h=200.0, f=1, rear=True):
    """a chariot horse in profile (charging: forelegs lifted, hind legs planted), plume; feet at 0,0, facing +x*f"""
    s = h
    U = lambda x, y: (x * s * f, y * s)
    parts = [_cap(U(-0.30, -0.56), U(0.15, -0.60), 0.135 * s, 0.145 * s),
             _chain([U(0.10, -0.62), U(0.21, -0.78), U(0.28, -0.88)], 0.115 * s, 0.065 * s),
             _cap(U(0.28, -0.89), U(0.47, -0.76), 0.062 * s, 0.036 * s),
             Polygon([U(0.25, -0.93), U(0.26, -1.01), U(0.30, -0.95)])]
    if rear:
        legs = [[(0.12, -0.53), (0.27, -0.44), (0.30, -0.27)], [(0.07, -0.51), (0.20, -0.36), (0.23, -0.19)],
                [(-0.27, -0.50), (-0.33, -0.26), (-0.45, -0.04)], [(-0.22, -0.50), (-0.25, -0.26), (-0.34, -0.02)]]
    else:
        legs = [[(0.12, -0.52), (0.14, -0.26), (0.13, -0.02)], [(0.06, -0.52), (0.05, -0.26), (0.03, -0.02)],
                [(-0.27, -0.50), (-0.31, -0.25), (-0.30, -0.02)], [(-0.21, -0.50), (-0.20, -0.26), (-0.20, -0.02)]]
    for L in legs:
        parts.append(_chain([U(*p) for p in L], 0.042 * s, 0.02 * s))
    parts.append(_chain([U(-0.40, -0.62), U(-0.48, -0.52), U(-0.47, -0.36)], 0.028 * s, 0.012 * s))
    strokes = [(smooth(U(0.28, -1.0), U(0.25, -1.12), U(0.19, -1.17)), 3.0),
               (smooth(U(0.08, -0.74), U(0.19, -0.90), U(0.28, -0.99)), 1.2),
               (np.array([U(0.42, -0.80), U(-0.05, -0.70)]), 1.1)]           # mane edge, rein
    return unary_union(parts), strokes


def relief_ox(h=150.0, f=1):
    """a humped ox in profile, head low, lyre horns; h = height at the hump; feet at 0,0, facing +x*f"""
    s = h
    U = lambda x, y: (x * s * f, y * s)
    parts = [_cap(U(-0.48, -0.62), U(0.26, -0.64), 0.2 * s, 0.21 * s),
             Polygon(ellpoly(*U(0.20, -0.84), 0.11 * s, 0.09 * s, 16)),
             _cap(U(0.36, -0.66), U(0.62, -0.50), 0.12 * s, 0.075 * s),
             Polygon([U(0.30, -0.48), U(0.44, -0.46), U(0.36, -0.36)])]                   # dewlap
    for L in ([(0.20, -0.48), (0.22, -0.22), (0.22, -0.02)], [(0.08, -0.48), (0.07, -0.22), (0.06, -0.02)],
              [(-0.44, -0.48), (-0.36, -0.24), (-0.42, -0.02)], [(-0.32, -0.48), (-0.26, -0.24), (-0.28, -0.02)]):
        parts.append(_chain([U(*p) for p in L], 0.055 * s, 0.035 * s))
    strokes = [(smooth(U(0.52, -0.62), U(0.46, -0.78), U(0.52, -0.90)), 2.6),
               (smooth(U(0.57, -0.62), U(0.64, -0.78), U(0.60, -0.90)), 2.6),
               (smooth(U(-0.66, -0.66), U(-0.70, -0.45), U(-0.66, -0.25)), 1.6)]
    return unary_union(parts), strokes


def relief_cart(h=150.0, f=1):
    """a two-wheeled ox-cart with SOLID wheels and a wicker box (the Sea Peoples' families); h = box top height.
    Returns (geom, strokes, wheel (cx, cy, r), box (x0, y0, x1, y1), pole_end) in local pixels"""
    s = h
    U = lambda x, y: (x * s * f, y * s)
    r = 0.34 * s
    wc = U(0.0, -0.34)
    box = Polygon([U(-0.55, -1.0), U(0.55, -1.0), U(0.55, -0.56), U(-0.55, -0.56)])
    pole = _cap(U(0.5, -0.62), U(1.05, -0.74), 0.022 * s)
    parts = [box, pole, Polygon(ellpoly(wc[0], wc[1], r, r, 30))]
    strokes = []
    for t in (-0.36, 0.36):
        xx = wc[0] + t * r * f
        dy = math.sqrt(max(0, 1 - t * t)) * r
        strokes.append((np.array([(xx, wc[1] - dy), (xx, wc[1] + dy)]), 1.2))
    strokes.append((ellpoly(wc[0], wc[1], 0.08 * s, 0.08 * s, 12), 1.6))
    for k in range(1, 5):          # wicker
        y = -1.0 + 0.44 * k / 5
        strokes.append((np.array([U(-0.53, y), U(0.53, y)]), 0.9))
    for k in range(1, 9):
        x = -0.55 + 1.1 * k / 9
        strokes.append((np.array([U(x, -0.99), U(x, -0.57)]), 0.8))
    b = (min(U(-0.55, 0)[0], U(0.55, 0)[0]), -1.0 * s, max(U(-0.55, 0)[0], U(0.55, 0)[0]), -0.56 * s)
    return unary_union(parts), strokes, (wc[0], wc[1], r), b, U(1.05, -0.74)


def relief_ship(L=600.0, f=1, crew='feather', n_crew=5, sail=True, tilt=0.0):
    """a ship in profile with BIRD-HEAD prow and stern posts (the Sea Peoples' ships), furled sail on a yard, a
    crow's nest, crew heads with headgear above the gunwale. crew: 'feather' | 'horn' | 'mixed' | None. Local coords:
    keel at 0,0 (centre). Returns (geom, strokes)."""
    s = L
    U = lambda x, y: (x * s * f, y * s)
    hull = np.vstack([smooth(U(-0.44, -0.14), U(-0.30, -0.02), U(0.0, 0.0), U(0.30, -0.02), U(0.44, -0.14)),
                      smooth(U(0.40, -0.17), U(0.0, -0.13), U(-0.40, -0.17))])
    parts = [Polygon(hull).buffer(0.3)]
    for sg in (-1, 1):
        post = [U(sg * 0.43, -0.13), U(sg * 0.47, -0.26), U(sg * 0.455, -0.36)]
        parts.append(_chain(post, 0.022 * s, 0.016 * s))
        hc = U(sg * 0.468, -0.385)
        parts.append(Polygon(ellpoly(hc[0], hc[1], 0.026 * s, 0.022 * s, 14)))
        bk = Polygon([U(sg * 0.485, -0.395), U(sg * 0.545, -0.378), U(sg * 0.488, -0.368)])
        parts.append(bk)
    strokes = [(np.array([U(0.0, -0.13), U(0.0, -0.78)]), 2.4)]
    parts.append(Polygon([U(-0.04, -0.78), U(0.04, -0.78), U(0.035, -0.72), U(-0.035, -0.72)]))
    if sail:
        yard = smooth(U(-0.30, -0.66), U(0.0, -0.69), U(0.30, -0.66))
        strokes.append((yard, 2.2))
        furl = np.vstack([smooth(U(-0.29, -0.655), U(-0.15, -0.62), U(0.0, -0.64), U(0.15, -0.62), U(0.29, -0.655))])
        strokes.append((furl, 1.4))
        strokes.append((np.array([U(0.0, -0.78), U(-0.42, -0.30)]), 0.6))
        strokes.append((np.array([U(0.0, -0.78), U(0.42, -0.30)]), 0.6))
    for k in range(9):
        x = -0.36 + 0.72 * k / 8
        strokes.append((np.array([U(x - 0.01, -0.165), U(x + 0.01, -0.05)]), 0.8))
    if crew:
        for i in range(n_crew):
            x = -0.30 + 0.60 * (i + 0.5) / n_crew
            kind = crew if crew != 'mixed' else ('feather', 'horn')[i % 2]
            g, st = relief_figure(kind, 'bust', h=0.30 * s, f=f)
            from shapely import affinity
            dx, dy = U(x, -0.12)
            g = affinity.translate(g, dx, dy + 0.12 * s)
            g = g.intersection(Polygon([(-9e3, dy - 0.02 * s), (9e3, dy - 0.02 * s), (9e3, -9e3), (-9e3, -9e3)]))
            parts.append(g)
            strokes += [(np.asarray(S) + (dx, dy + 0.12 * s), w) for S, w in st]
    geom = unary_union(parts)
    if tilt:
        from shapely import affinity
        geom = affinity.rotate(geom, math.degrees(tilt), origin=(0, 0))
        strokes = [(rot(S, (0, 0), tilt), w) for S, w in strokes]
    return geom, strokes


def _place(geom, strokes, x, y):
    from shapely import affinity
    return affinity.translate(geom, x, y), [(np.asarray(S) + (x, y), w) for S, w in strokes]


def put_relief(sk, item, x, y, tr=None, w=2.2, a=0.95, shadow=0.42, wa=0.36, col=SAND, behind=None):
    """draw a relief item (geom, strokes) at (x, y) through transform tr; behind: a geom already drawn in front (this
    item is clipped by it, so overlapping reliefs read as layered)"""
    geom, strokes = item[0], item[1]
    geom, strokes = _place(geom, strokes, x, y)
    if tr is not None:
        geom = tr.g(geom)
        strokes = [(tr(S), tr.w(sw)) for S, sw in strokes]
        w = tr.w(w)
    if behind is not None:
        geom = geom.difference(behind.buffer(2))
        strokes = _clip_strokes(strokes, behind.buffer(2))
    _relief_draw(sk, geom, strokes, w=w, a=a, shadow=shadow, wa=wa, col=col,
                 sh=max(2.0, w * 1.3))
    return geom


def _clip_strokes(strokes, g):
    out = []
    for S, w in strokes:
        ls = LineString(S)
        d = ls.difference(g)
        for p in getattr(d, 'geoms', [d]):
            if not p.is_empty and p.length > 2:
                out.append((np.asarray(p.coords), w))
    return out


# =================================================================== glyphs (abstract signs in our own hand)
def _glyph_strokes(kind, cx, cy, s):
    """one abstract sign centred at cx, cy, size s (cell). kind 0..15. Returns [(P, w_factor)]"""
    h = s * 0.42
    out = []
    if kind == 0:
        out.append(ell(cx, cy, h * 0.8, h * 0.8, 0, 12)); out.append(ellpoly(cx, cy, h * 0.15, h * 0.15, 6))
    elif kind == 1:
        out.append(np.vstack([arc(cx, cy + h * 0.25, h * 1.1, h * 0.55, 200, 340, 10),
                              arc(cx, cy - h * 0.25, h * 1.1, h * 0.55, 20, 160, 10)]))
    elif kind == 2:
        out.append(np.array([(cx - h * 1.1 + i * h * 0.37, cy + (h * 0.25 if i % 2 else -h * 0.25)) for i in range(7)]))
    elif kind == 3:
        out.append(seg((cx, cy - h * 1.1), (cx, cy + h * 1.1), 4))
    elif kind == 4:
        out.append(np.vstack([arc(cx, cy + h * 0.4, h * 0.9, h * 0.9, 180, 360, 12), [(cx - h * 0.9, cy + h * 0.4)]]))
    elif kind == 5:
        out.append(closed(rect(cx - h * 0.55, cy - h * 0.55, cx + h * 0.55, cy + h * 0.55)))
    elif kind == 6:
        out.append(closed(np.array([(cx, cy - h * 0.8), (cx + h * 0.8, cy + h * 0.6), (cx - h * 0.8, cy + h * 0.6)])))
    elif kind == 7:
        out.append(wave(cx - h * 1.1, cx + h * 1.1, cy, h * 0.22, h * 0.7, step=max(2, h * 0.15)))
    elif kind == 8:
        out.append(np.vstack([arc(cx + h * 0.5, cy, h * 0.9, h * 1.1, 130, 230, 8), arc(cx - h * 0.5, cy, h * 0.9, h * 1.1, -50, 50, 8)]))
    elif kind == 9:
        out.append(np.vstack([seg((cx, cy + h * 1.1), (cx, cy - h * 0.5), 4), arc(cx + h * 0.35, cy - h * 0.5, h * 0.35, h * 0.4, 180, 360, 8)]))
    elif kind == 10:          # an abstract bird: body, head, tail, legs
        out.append(smooth((cx - h * 0.9, cy - h * 0.1), (cx - h * 0.2, cy + h * 0.3), (cx + h * 0.4, cy + h * 0.1),
                          (cx + h * 0.5, cy - h * 0.6)))
        out.append(seg((cx - h * 0.9, cy - h * 0.1), (cx - h * 0.3, cy - h * 0.25), 3))
        out.append(seg((cx, cy + h * 0.3), (cx - h * 0.1, cy + h * 1.0), 3))
        out.append(ellpoly(cx + h * 0.5, cy - h * 0.68, h * 0.12, h * 0.12, 6))
    elif kind == 11:
        out.append(seg((cx - h, cy - h * 0.25), (cx + h, cy - h * 0.25), 3)); out.append(seg((cx - h, cy + h * 0.25), (cx + h, cy + h * 0.25), 3))
    elif kind == 12:
        out.append(arc(cx, cy - h * 0.3, h * 0.7, h * 0.7, 0, 180, 10)); out.append(seg((cx, cy + h * 0.4), (cx, cy + h * 1.0), 3))
    elif kind == 13:
        out.append(ell(cx, cy, h * 0.7, h * 0.7, 0, 10)); out.append(seg((cx - h * 0.5, cy - h * 0.5), (cx + h * 0.5, cy + h * 0.5), 3))
    elif kind == 14:
        out.append(smooth((cx - h * 0.4, cy + h), (cx + h * 0.4, cy + h * 0.4), (cx - h * 0.4, cy - h * 0.2), (cx + h * 0.4, cy - h * 0.9)))
    else:
        out.append(np.array([(cx - h * 0.8, cy - h * 0.6), (cx - h * 0.8, cy + h * 0.4), (cx + h * 0.8, cy + h * 0.4), (cx + h * 0.8, cy - h * 0.6)]))
    return out


def glyph(sk, kind, cx, cy, s, w=1.8, a=0.85, cut=True):
    """an abstract incised sign (raking light: a thin shadow on its sunward side, because it is cut in)"""
    for P in _glyph_strokes(kind, cx, cy, s):
        if cut:
            flick(sk, P + (-w * 0.9, -w * 0.5), w=w * 0.8, a=a * 0.35)
        flick(sk, P, w=w, a=a)


def _cart_shape(cx, cy, cw, ch):
    """a cartouche ring: an upright rounded oblong and its tie bar"""
    r = cw / 2
    P = np.vstack([arc(cx, cy - ch / 2 + r, r, r, 180, 360, 12), arc(cx, cy + ch / 2 - r, r, r, 0, 180, 12)])
    return np.vstack([P, P[:1]])


def cartouche(sk, cx, cy, cw, ch, seed=0, w=2.2, a=0.95, wa=0.32, signs=True):
    """a name-ring: outline, tie bar at the foot, 3-4 abstract signs inside, a faint ochre paint wash"""
    rng = np.random.default_rng(seed)
    P = _cart_shape(cx, cy, cw, ch)
    sk.occ(P)
    pen(sk, P, w, a)
    flick(sk, P + (-w, -w * 0.6), w=w * 0.8, a=a * 0.3)
    pen(sk, seg((cx - cw * 0.55, cy + ch / 2 + w * 2), (cx + cw * 0.55, cy + ch / 2 + w * 2), 4), w, a)
    wash(sk, P, OCHRE, wa, k=3)
    if signs:
        n = 3 + int(rng.random() < 0.5)
        for i in range(n):
            yy = cy - ch / 2 + ch * (i + 0.6) / (n + 0.2)
            glyph(sk, int(rng.integers(0, 16)), cx, yy, cw * 0.62, w=w * 0.7, a=a, cut=False)
    return P


_CART_DYN = {}


def cartouche_items(u, k, x, y, s=1.0, L=60, seed=900, a=1.0, cw=54.0, ch=150.0):
    """DYNAMIC: cartouche k (0..4, the same five as on the wall) drawn whole at (x, y), scale s, on layer L. Use to
    lift a name off the wall: move (x, y, s) per frame from an['cartouches'][k] to a card."""
    key = (k, seed)
    if key not in _CART_DYN:
        from ink2 import Sketch, at_time
        sk = Sketch(seed + k)
        sk.at(-10)
        cartouche(sk, 0.0, 0.0, cw, ch, seed=seed + k * 17, wa=0.4)
        wash(sk, _cart_shape(0, 0, cw * 1.25, ch * 1.12), SAND, 0.45, k=1)
        _CART_DYN[key] = at_time(sk.items, 0.0)
    out = []
    for it in _CART_DYN[key]:
        P = it[1] * s + (x, y) if it[0] != 't' else it[1]
        if it[0] in ('s', 'r', 'p'):
            out.append((it[0], P, it[2] * s ** 0.6, it[3] * a, L))
        elif it[0] == 'w':
            out.append(('w', P, it[2], it[3] * a, L))
        else:
            out.append((it[0], P, it[2] * a, L))
    return out


# =================================================================== 1. the wall at Medinet Habu
def _sandstone(sk, R, x0, x1, y0, y1, ch=120.0, seed=0, tr=None, k_layer=2, light=True, joints=0.55):
    """sandstone courses: staggered blocks, joints, chips, raking light from the left"""
    tr = tr or _T()
    rng = np.random.default_rng(seed)
    s = R.L(k_layer)
    P = tr(rect(x0, y0, x1, y1))
    s.occ(P)
    wash(s, P, SAND, 0.42)
    y = y0
    row = 0
    while y < y1 - 2:
        yb = min(y1, y + ch)
        if y > y0:
            ln(s, tr(seg((x0, y), (x1, y))), w=tr.w(1.5), a=joints, wob=0.8)
            ln(s, tr(seg((x0, y + 3), (x1, y + 3))), w=tr.w(1.0), a=joints * 0.35, wob=0.8)
        x = x0 + (rng.uniform(0.1, 0.5) if row % 2 else rng.uniform(0.5, 0.9)) * ch * 2
        while x < x1 - 30:
            flick(s, tr(seg((x, y + 2), (x + rng.uniform(-2, 2), yb - 2), 4)), w=tr.w(1.3), a=joints * 0.9)
            if rng.random() < 0.35:
                wash(s, tr(rect(x - rng.uniform(150, 300), y, x, yb)), SANDD, rng.uniform(0.06, 0.12), k=5)
            x += rng.uniform(1.6, 2.8) * ch
        for _ in range(int((x1 - x0) / 260)):          # chips and weathering
            cx, cy = rng.uniform(x0, x1), rng.uniform(y + 10, yb - 10)
            r = rng.uniform(5, 16)
            Q = wobbly(ellpoly(cx, cy, r * 1.6, r, 9), r * 0.25, rng, step=6)
            wash(s, tr(Q), SANDD, 0.22, k=6)
            if rng.random() < 0.5:
                flick(s, tr(arc(cx, cy, r * 1.6, r, 200, 330, 6)), w=tr.w(1.0), a=0.4)
        y = yb
        row += 1
    if light:
        sl = R.L(8)
        _vgrad(sl, tr([x0, 0])[0], tr([x1, 0])[0], tr([0, y0])[1], tr([0, y1])[1], UMBERW, 0.26, n=5)
        wash(sl, tr(rect(x0, y0, x0 + (x1 - x0) * 0.35, y1)), GOLDW, 0.16, k=9)


_WALL_W, _WALL_H = 1920.0, 1080.0
_CARTS = [(4, 0.30), (9, 0.62), (13, 0.22), (18, 0.50), (23, 0.36)]        # (column, height share) of the 5 names


def _text_panel(sk, R, tr, seed=31, lifted=(), cart_seed=900):
    """the columns of signs and the five name-rings, in wall coordinates (0..1920 x 0..1080) through tr"""
    rng = np.random.default_rng(seed)
    x0, x1, y0, y1 = 150.0, 1770.0, 215.0, 905.0
    n = 26
    cw = (x1 - x0) / n
    s = R.L(4)
    pen(s, tr(seg((x0 - 6, y0 - 12), (x1 + 6, y0 - 12))), tr.w(2.0), 0.8)
    for i in range(n + 1):
        ln(s, tr(seg((x0 + i * cw, y0 - 10), (x0 + i * cw, y1))), w=tr.w(1.3), a=0.6, wob=0.4)
    carts = {c: hs for c, hs in _CARTS}
    out = []
    cell = cw * 0.86
    g = R.L(5)
    for i in range(n):
        cx = x0 + (i + 0.5) * cw
        y = y0 + cell * 0.25
        cy_cart = None
        if i in carts:
            cy_cart = y0 + (y1 - y0) * carts[i] + 90
        while y < y1 - cell * 0.55:
            if cy_cart is not None and cy_cart - 90 - cell * 0.55 < y + cell * 0.5 and y < cy_cart + 90 + cell * 0.5:
                y = cy_cart + 90 + cell * 0.6
                continue
            r = rng.random()
            if r < 0.55:
                glyph(g, int(rng.integers(0, 16)), *tr((cx, y + cell * 0.5))[None][0], tr.s * cell, w=tr.w(1.7))
                y += cell * rng.uniform(0.95, 1.15)
            elif r < 0.85:
                for dx in (-0.24, 0.24):
                    glyph(g, int(rng.integers(0, 16)), *tr((cx + dx * cw, y + cell * 0.3))[None][0], tr.s * cell * 0.5,
                          w=tr.w(1.5))
                y += cell * 0.62
            else:
                glyph(g, int(rng.choice([2, 7, 11, 15])), *tr((cx, y + cell * 0.25))[None][0], tr.s * cell, w=tr.w(1.7))
                y += cell * 0.5
        if cy_cart is not None:
            k = [c for c, _ in _CARTS].index(i)
            ccx, ccy = tr((cx, cy_cart))
            cwp, chp = cw * 0.86 * tr.s, 150 * tr.s
            out.append((float(ccx), float(ccy), cwp / 54.0))
            if k in lifted:
                Pc = _cart_shape(ccx, ccy, cwp, chp)
                ln(g, Pc, w=tr.w(1.4), a=0.45)
                wash(g, Pc, UMBERW, 0.28, k=4)
                wash(g, Pc, DARK, 0.1, k=5)
            else:
                cartouche(g, ccx, ccy, cwp, chp, seed=cart_seed + k * 17, w=tr.w(2.8), wa=0.5)
    return out


def _wall_frame(sk, R, tr, an, x0, X1, tod, seed):
    """sky, cornice, the wall face, the sand at its foot (shared by the text and relief variants)"""
    wy0, wy1 = 120.0, 980.0
    _light(sk, R, x0, X1, 0, tr((0, wy0))[1], tod, an)
    # back: a far pylon edge beyond the wall, in haze
    s1 = R.L(1)
    P = tr(np.array([(1500, wy0 + 10), (1560, -40), (2100, -40), (2100, wy0 + 10)]))
    s1.occ(P)
    ln(s1, tr(seg((1500, wy0), (1560, -40))), w=tr.w(1.8), a=0.5)
    wash(s1, P, SANDD, 0.25)
    _sandstone(sk, R, -40, _WALL_W + 40, wy0, wy1, ch=124, seed=seed, tr=tr)
    # the cornice: a cavetto lip and a torus roll along the top
    s3 = R.L(3)
    cor = tr(np.array([(-40, wy0 - 70), (_WALL_W + 40, wy0 - 70), (_WALL_W + 40, wy0), (-40, wy0)]))
    s3.occ(cor)
    pen(s3, tr(seg((-40, wy0 - 70), (_WALL_W + 40, wy0 - 70))), tr.w(2.6), 0.95)
    pen(s3, tr(seg((-40, wy0 - 22), (_WALL_W + 40, wy0 - 22))), tr.w(2.0), 0.9)
    pen(s3, tr(seg((-40, wy0), (_WALL_W + 40, wy0))), tr.w(2.4), 0.95)
    for x in np.arange(-20, _WALL_W + 40, 46):
        flick(s3, tr(seg((x, wy0 - 66), (x + 6, wy0 - 26), 3)), w=tr.w(1.1), a=0.5)
    wash(s3, cor, SAND, 0.42)
    wash(s3, tr(rect(-40, wy0 - 22, _WALL_W + 40, wy0)), SANDD, 0.3, k=1)
    wash(s3, tr(rect(-40, wy0, _WALL_W + 40, wy0 + 26)), UMBERW, 0.28, k=2)         # the cornice's shadow
    # the sand at the foot and a fallen block in the foreground
    s6 = R.L(6)
    G = tr(np.vstack([wave(-60, _WALL_W + 60, wy1, 3, 300), [(_WALL_W + 60, 1140), (-60, 1140)]]))
    s6.occ(G)
    pen(s6, tr(wave(-60, _WALL_W + 60, wy1, 3, 300)), tr.w(2.2), 0.85)
    wash(s6, G, SAND, 0.5)
    rng = np.random.default_rng(seed + 3)
    for _ in range(26):
        x = rng.uniform(0, _WALL_W)
        y = rng.uniform(wy1 + 14, 1080)
        flick(s6, tr(seg((x, y), (x + rng.uniform(20, 60), y + rng.uniform(-2, 2)), 3)), w=tr.w(1.0), a=0.35)
    return wy0, wy1


def _fallen_block(sk, R, tr, x, y, w, h, seed=0):
    s = R.L(7)
    top = tr(np.array([(x, y - h), (x + w * 0.22, y - h - h * 0.3), (x + w * 1.1, y - h - h * 0.3), (x + w, y - h)]))
    front = tr(rect(x, y - h, x + w, y))
    side = tr(np.array([(x + w, y - h), (x + w * 1.1, y - h - h * 0.3), (x + w * 1.1, y - h * 0.25), (x + w, y)]))
    for P in (front, top, side):
        s.occ(P)
    for P in (front, top, side):
        pen(s, closed(P), tr.w(2.6), 0.95)
    wash(s, front, SAND, 0.5)
    wash(s, top, GOLDW, 0.25, k=1)
    wash(s, side, UMBERW, 0.4, k=2)
    hatch(s, side, ang=70, sp=tr.w(9), w=tr.w(1.0), a=0.4, total=0.3)
    # its long cast shadow on the sand, to the right (low sun from the left)
    sh = tr(np.array([(x + w, y), (x + w * 1.1, y - h * 0.25), (x + w * 2.6, y - h * 0.12), (x + w * 2.5, y + 6)]))
    wash(R.L(6), sh, UMBERW, 0.35, k=4)
    for i in range(3):
        cx = x + w * (0.25 + 0.25 * i)
        glyph(s, (3 * i + seed) % 16, *tr((cx, y - h * 0.5))[None][0], tr.s * h * 0.55, w=tr.w(1.6), a=0.7)


def _relief_panel(sk, R, tr, seed=41):
    """two registers (wall coords): the sea battle above, the land battle below with the ox-carts in the right corner.
    Returns named points (wall coords transformed)."""
    pts = {}
    s = R.L(4)
    xL, xR = 70.0, 1850.0
    # register lines and the water band
    for y in (180.0, 560.0, 586.0, 950.0):
        pen(s, tr(seg((xL, y), (xR, y))), tr.w(2.2), 0.85)
    wash(s, tr(rect(xL, 560, xR, 586)), SANDD, 0.28, k=2)
    for k in range(3):
        yy = 486 + k * 22
        P = np.array([(x, yy + (8 if i % 2 else 0)) for i, x in enumerate(np.arange(xL + 10, xR - 10, 22))])
        ln(s, tr(P), w=tr.w(1.1), a=0.5, wob=0.2)
    # ---- the sea battle: three ships, bird-head prows; an Egyptian ship with oars at the left
    g = R.L(5)
    eg, egs = relief_ship(360, f=1, crew=None, sail=True)
    egg = put_relief(g, (eg, egs), 330, 470, tr)
    for i in range(5):                # Egyptian archers on the deck (busts), drawing bows: abstract
        fg_, fst = relief_figure('egypt', 'bow', h=110, f=1)
        fg_ = fg_.intersection(Polygon([(-200, -200), (200, -200), (200, -45), (-200, -45)]))
        put_relief(g, (fg_, fst), 230 + i * 48, 418, tr, w=1.8, shadow=0.35)
    for i in range(7):
        x = 205 + i * 42
        ln(g, tr(seg((x, 445), (x - 30, 500))), w=tr.w(1.4), a=0.85)
    ships = [(800, 465, -1, 'feather', 0.0), (1180, 470, -1, 'horn', 0.05), (1560, 460, -1, 'mixed', -0.12)]
    for (x, y, f, crew, tl) in ships:
        sg, sst = relief_ship(380, f=f, crew=crew, n_crew=5, tilt=tl)
        put_relief(g, (sg, sst), x, y, tr)
    # arrows in flight (abstract, wide)
    rng = np.random.default_rng(seed)
    for _ in range(9):
        x = rng.uniform(470, 700)
        y = rng.uniform(240, 360)
        flick(g, tr(seg((x, y), (x + 34, y - 6), 3)), w=tr.w(1.2), a=0.75)
    pts['ships'] = tuple(tr((1180, 380)))
    pts['ship_prow'] = tuple(tr((1180 - 0.5 * 380, 470 - 0.39 * 380)))
    # ---- the land battle
    hg, hs = relief_horse(210, f=1, rear=True)
    horse = put_relief(g, (hg, hs), 430, 940, tr)
    # the chariot: wheel, box, pole, quiver
    cxw, cyw = 210, 900
    W6 = tr(ellpoly(cxw, cyw, 44, 44, 30))
    g.occ(W6)
    pen(g, closed(W6), tr.w(2.4), 0.95)
    for k in range(6):
        a_ = k * math.pi / 3
        ln(g, tr(seg((cxw, cyw), (cxw + 42 * math.cos(a_), cyw + 42 * math.sin(a_)), 3)), w=tr.w(1.4), a=0.85)
    box = tr(np.vstack([[(150, 848)], [(268, 848)], smooth((268, 848), (282, 820), (276, 796)), [(258, 796)],
                        smooth((258, 796), (262, 822), (250, 834)), [(150, 834)]]))
    g.occ(box)
    pen(g, closed(box), tr.w(2.2), 0.95)
    wash(g, box, SANDD, 0.3, k=2)
    ln(g, tr(smooth((265, 848), (330, 846), (380, 812))), w=tr.w(2.2), a=0.9)
    ln(g, tr(seg((176, 834), (226, 772))), w=tr.w(3.2), a=0.9)                 # quiver
    dr, drs = relief_figure('egypt', 'bow', h=190, f=1)
    put_relief(g, (dr, drs), 200, 846, tr, behind=horse)
    for i, x in enumerate((560, 660, 760)):
        ag, ast_ = relief_figure('egypt', 'bow', h=190, f=1, phase=i * 0.3)
        put_relief(g, (ag, ast_), x, 940, tr)
    # the clash: Sea People warriors facing left with round shields; one falls (a tilted silhouette, wide)
    for i, (x, kind) in enumerate(((910, 'feather'), (990, 'horn'), (1070, 'feather'))):
        wg, wst = relief_figure(kind, 'spear', h=185, f=-1, phase=0.2 * i)
        put_relief(g, (wg, wst), x, 940, tr)
    # a dropped shield on the ground line (no falling bodies: the clash stays wide and abstract)
    sh_ = tr(ellpoly(870, 934, 22, 8, 16))
    g.occ(sh_)
    ln(g, closed(sh_), w=tr.w(1.8), a=0.85)
    # ---- the corner: ox-carts with women and children (the detail we push into)
    s7 = R.L(6)
    for j, (bx, by, sc) in enumerate(((1560, 940, 1.0), (1255, 940, 0.92))):
        og, ost = relief_ox(150 * sc, f=1)
        og2, ost2 = relief_ox(150 * sc, f=1)
        cg, cst, wc, bb, pe = relief_cart(150 * sc, f=1)
        lay = R.L(5 if j else 6)
        oxn = put_relief(lay, (og, ost), bx + 170 * sc, by, tr)
        put_relief(lay, (og2, ost2), bx + 205 * sc, by - 24 * sc, tr, behind=oxn, shadow=0.3)
        occupants = [('woman', -0.30), ('child', 0.02), ('child', 0.24), ('woman', 0.42)] if j == 0 else \
                    [('woman', -0.25), ('child', 0.15), ('woman', 0.38)]
        cart_front = None
        cgp, _ = _place(cg, cst, bx, by)
        for kind, fx in occupants:
            hh = 150 * sc if kind == 'woman' else 112 * sc
            pg, pst = relief_figure(kind, 'bust', h=hh, f=1)
            put_relief(lay, (pg, pst), bx + fx * 150 * sc, by - 0.80 * 150 * sc + 0.52 * hh, tr, behind=cgp,
                       w=2.0, shadow=0.35)
        put_relief(lay, (cg, cst), bx, by, tr)
        if j == 0:
            pts['oxcart'] = tuple(tr((bx + 60, by - 120)))
            pts['oxcart_box'] = tuple(tr((bx, by - 0.78 * 150)))
            pts['child'] = tuple(tr((bx + 0.02 * 150, by - 0.95 * 150)))
    pts['chariot'] = tuple(tr((300, 820)))
    pts['clash'] = tuple(tr((1000, 820)))
    pts['sherden'] = tuple(tr((1020, 760)))
    return pts


def set_thebes_wall(sk, variant='text', t0=0.0, pre=False, dur=None, layer=0, x0=0, width=1920, tod='raking',
                    seed=101, lifted=(), ink_from=0.0, pale=False, cart_seed=900, wall_pre=False):
    """1. The wall of the temple at Medinet Habu (Thebes): sandstone courses in low sun from the left, a cornice, a
    far pylon edge, sand and a fallen inscribed block in the foreground.
      'text'        the wall of sign columns (abstract signs in our own hand) with FIVE NAME-RINGS (cartouches).
                    anchors: cartouches [(x, y, s)] x5 (centre, scale for cartouche_items), focus, cam_names
      'text_close'  the same wall pushed in on names 1 and 2 (anchors cartouches as above, the visible ones)
      'lifted'      'text' after the names have lifted off: five empty, shadowed rings (lifted=(0..4) does the same
                    for any subset on 'text' / 'text_close')
      'reliefs'     relief registers: the sea battle above (bird-head prows, feathered and horned crews, an Egyptian
                    ship with archers), the land battle below (chariot, archers, a wide abstract clash) and, in the
                    lower right corner, OX-CARTS WITH SOLID WHEELS carrying women and children.
                    anchors: oxcart, oxcart_box, child, ships, ship_prow, chariot, clash, sherden,
                    cam_oxcart (z, cx, cy) a push-in that reads the cart clearly, cam_ships
      'oxcarts'     the corner detail drawn close (same layout as the push-in, line weights for that size)
      'ships'       the sea battle drawn close;  'land'  the chariot and clash drawn close
    lifted: indices of names that have gone (their rings stay as empty recesses).
    wall_pre: True = the bare wall (stone, cornice, sand) is already there and only the signs / reliefs ink on."""
    R = _Run(sk, t0, pre, layer, None, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(bounds=(x0, X1, 0, 1080))
    if variant == 'lifted':
        variant, lifted = 'text', (0, 1, 2, 3, 4)
    if variant in ('text', 'text_close'):
        tr = _T() if variant == 'text' else _T(2.4, -820 * 2.4 + 960, -560 * 2.4 + 540)
        i_a, t_a = len(sk.items), sk.t
        _wall_frame(sk, R, tr, an, x0, X1, tod, seed)
        if wall_pre and not pre:
            sk.items[i_a:] = [it[:-2] + (PRE_T, 0.0) for it in sk.items[i_a:]]
            sk.t = t_a
        cs = _text_panel(sk, R, tr, seed=seed + 1, lifted=lifted, cart_seed=cart_seed)
        an['cartouches'] = cs
        if variant == 'text':
            _fallen_block(sk, R, tr, 120, 1050, 330, 110, seed=2)
            an['focus'] = (960, 540)
            an['cam_names'] = (1.6, 960, 520)
        else:
            an['focus'] = cs[1][:2]
        an['ground'] = lambda x: 1040.0
        an['fig_s'] = lambda x: (190.0 if variant == 'text' else 456.0) / FIG_H
    elif variant in ('reliefs', 'oxcarts', 'ships', 'land'):
        tr = {'reliefs': _T(), 'oxcarts': _T(2.6, -1560 * 2.6 + 960, -830 * 2.6 + 560),
              'ships': _T(1.75, -1000 * 1.75 + 960, -380 * 1.75 + 540),
              'land': _T(1.8, -560 * 1.8 + 960, -800 * 1.8 + 560)}[variant]
        i_a, t_a = len(sk.items), sk.t
        _wall_frame(sk, R, tr, an, x0, X1, tod, seed)
        if wall_pre and not pre:
            sk.items[i_a:] = [it[:-2] + (PRE_T, 0.0) for it in sk.items[i_a:]]
            sk.t = t_a
        pts = _relief_panel(sk, R, tr, seed=seed + 2)
        an.update(pts)
        an['cam_oxcart'] = (2.6, 1560.0, 830.0)
        an['cam_ships'] = (1.75, 1000.0, 380.0)
        an['focus'] = pts['oxcart'] if variant != 'ships' else pts['ships']
        an['ground'] = lambda x: 1040.0
        an['fig_s'] = lambda x: 190.0 / FIG_H * tr.s
    else:
        raise ValueError(variant)
    an['lights'] = [(-200, 300, 400)]
    an['sun_dir'] = (1.0, 0.25)
    return _finish(R, an)


# =================================================================== shared props
def palm(sk, x, y, h=260, a=0.85, wa=0.4, lean=0.08):
    """a date palm: a curved trunk with ring marks and a crown of drooping fronds"""
    top = (x + h * lean, y - h)
    T = smooth((x, y), (x + h * lean * 0.2, y - h * 0.5), top)
    pen(sk, T, 3.0, a)
    pen(sk, T + (7, 0), 2.0, a * 0.8)
    for f in np.linspace(0.1, 0.9, 7):
        i = int(f * (len(T) - 1))
        flick(sk, seg(T[i], T[i] + (7, -2), 3), w=1.0, a=a * 0.6)
    for k, ang in enumerate(np.linspace(-170, -10, 8)):
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        L = h * 0.42
        tip = (top[0] + c * L, top[1] + s_ * L * 0.4 + L * 0.35)
        mid = (top[0] + c * L * 0.5, top[1] + s_ * L * 0.45 - 6)
        P = smooth(top, mid, tip)
        ln(sk, P, w=1.8, a=a)
        for t in np.linspace(0.2, 0.95, 6):
            q = P[int(t * (len(P) - 1))]
            flick(sk, seg(q, q + (c * 6, 10), 3), w=0.8, a=a * 0.6)
        wash(sk, strip(P, 14), LEAFG, wa)
    return top


def strip(P, w):
    from sets import strip as _s
    return _s(P, w)


def pithos(sk, x, y, h=200, a=0.92, wa=0.45, col=TERRA, bands=4, burned=False, broken=False):
    """a tall storage jar (taller than a man at h ~ 1.1 x figure): rope-pattern bands, a thick rim"""
    r = h * 0.3
    pts = [(-r * 0.45, 0), (-r * 0.85, -h * 0.25), (-r, -h * 0.6), (-r * 0.8, -h * 0.88), (-r * 0.5, -h * 0.96),
           (r * 0.5, -h * 0.96), (r * 0.8, -h * 0.88), (r, -h * 0.6), (r * 0.85, -h * 0.25), (r * 0.45, 0)]
    P = smooth(*pts) + (x, y)
    body = np.vstack([P, [(x + r * 0.45, y), (x - r * 0.45, y)]])
    if not broken:
        sk.occ(body)
    if broken:
        cut_y = y - h * 0.55
        sk.occ(body[body[:, 1] > cut_y - 1])
        P = P[P[:, 1] > cut_y - 1]
        for Q in (P,):
            pen(sk, Q, 2.2, a)
        ln(sk, np.array([(x - r * 0.95, cut_y), (x - r * 0.4, cut_y - 14), (x, cut_y + 6), (x + r * 0.5, cut_y - 10),
                         (x + r * 0.95, cut_y)]), w=1.8, a=a)
        wash(sk, body[body[:, 1] > cut_y - 14], CHAR if burned else col, wa)
        return body
    pen(sk, P, 2.2, a)
    rim = ellpoly(x, y - h * 0.97, r * 0.55, r * 0.14, 18)
    ln(sk, closed(rim), w=2.0, a=a)
    sk.inkfill(ellpoly(x, y - h * 0.97, r * 0.38, r * 0.08, 14), a=0.6)
    for k in range(bands):
        yy = y - h * (0.28 + 0.15 * k)
        f = np.interp(yy, (P[:, 1])[::-1], (P[:, 0] - x)[::-1]) if False else None
        half = r * (0.92 if 0.35 < (y - yy) / h < 0.85 else 0.85)
        B = arc(x, yy - 6, half, r * 0.12, 20, 160, 12)
        ln(sk, B, w=1.3, a=a * 0.8)
        for t in np.linspace(0.08, 0.92, 9):
            q = B[int(t * (len(B) - 1))]
            flick(sk, seg(q + (-4, -5), q + (4, 5), 2), w=0.9, a=a * 0.55)
    wash(sk, body, col, wa)
    wash(sk, np.vstack([P[len(P) // 2:], [(x, y)]]), UMBERW, 0.18, k=1)
    if burned:
        wash(sk, body, SOOT, 0.35, k=2)
    return body


def tablet_leaf(sk, x, y, w=40, h=12, ang=0.0, a=0.9, col=CLAYW, wa=0.55, lines=2, page=False):
    """a Linear B tablet: a palm-leaf shape (or a page shape with page=True), ruled lines of signs"""
    if page:
        P = np.array([(-w * 0.5, -h * 1.6), (w * 0.5, -h * 1.6), (w * 0.5, h * 1.6), (-w * 0.5, h * 1.6)])
    else:
        t = np.linspace(0, 1, 14)
        xs = -w / 2 + w * t
        hh = h * (0.5 * np.sin(np.pi * t) ** 0.6 + 0.08)
        P = np.vstack([np.stack([xs, -hh], 1), np.stack([xs, hh], 1)[::-1]])
    P = rot(P, (0, 0), ang) + (x, y)
    sk.occ(P)
    ln(sk, closed(P), w=1.4, a=a)
    wash(sk, P, col, wa)
    hh = h * (1.6 if page else 0.6)
    for k in range(lines):
        yy = -hh + 2 * hh * (k + 1) / (lines + 1)
        L = rot(np.array([(-w * 0.34, yy), (w * 0.34, yy)]), (0, 0), ang) + (x, y)
        flick(sk, L, w=0.7, a=a * 0.6)
    return P


def tablet_basket(sk, x, y, w=120, h=60, a=0.9, burned=False, n=7, seed=0):
    """a wicker basket of clay tablets: tablets standing on edge above the rim"""
    rng = np.random.default_rng(seed)
    for i in range(n):
        tx = x - w * 0.4 + w * 0.8 * (i + 0.5) / n + rng.uniform(-4, 4)
        pg = rng.random() < 0.35
        tablet_leaf(sk, tx, y - h - (w * 0.06 if pg else w * 0.08), w=w * (0.11 if pg else 0.26),
                    h=w * (0.045 if pg else 0.048), ang=(0 if pg else math.pi / 2) + rng.uniform(-0.25, 0.25), a=a,
                    col=CLAYF if burned else CLAYW, lines=1, page=pg)
    P = np.array([(x - w / 2, y - h), (x + w / 2, y - h), (x + w * 0.42, y), (x - w * 0.42, y)])
    sk.occ(P)
    pen(sk, closed(P), 2.0, a)
    for k in range(1, 4):
        yy = y - h + h * k / 4
        flick(sk, seg((x - w / 2 + 3, yy), (x + w / 2 - 3, yy), 3), w=0.9, a=a * 0.6)
    for k in range(1, 8):
        xx = x - w / 2 + w * k / 8
        flick(sk, seg((xx, y - h), (xx - (xx - x) * 0.16, y), 3), w=0.7, a=a * 0.45)
    wash(sk, P, CHAR if burned else STRAW, 0.6 if burned else 0.55)
    return P


def oxhide_ingot(sk, x, y, s=1.0, a=0.95, ang=0.0, col=BRONZE, top=True, squash=None, verd=0.0):
    """an oxhide copper ingot seen from above at a slant: a slab with four drawn-out corners"""
    w, h = 60 * s, 34 * s
    P = np.array([(-w, -h), (-w * 0.6, -h * 0.84), (w * 0.6, -h * 0.84), (w, -h), (w * 0.88, 0), (w, h),
                  (w * 0.6, h * 0.84), (-w * 0.6, h * 0.84), (-w, h), (-w * 0.88, 0)])
    P = smooth(*P, n=4)
    sq = squash if squash is not None else (0.55 if top else 1)
    P = rot(P, (0, 0), ang) * (1, sq) + (x, y)
    sk.occ(P)
    ln(sk, closed(P), w=1.6 * s ** 0.4, a=a)
    flick(sk, (rot(np.array([(-w * 0.6, h * 0.5), (w * 0.6, h * 0.5)]), (0, 0), ang) * (1, sq) + (x, y + 3 * s)),
          w=1.0, a=a * 0.5)
    wash(sk, P, col, 0.55)
    if verd:
        wash(sk, P, VERD, verd, k=1)
    return P


def canaanite_jar(sk, x, y, h=80, a=0.9, lean=0.0, col=TERRA, wa=0.5):
    return amphora(sk, x, y, h=h, a=a, wa=wa, col=col, lean=lean)


def hut(sk, x, y, s=1.0, a=0.9, smoke=True):
    """a small rubble-walled hut with a pitched thatch roof (life going on in the ruins)"""
    w, h = 70 * s, 36 * s
    wall = rect(x - w / 2, y - h, x + w / 2, y)
    roof = np.array([(x - w / 2 - 8 * s, y - h), (x, y - h - 34 * s), (x + w / 2 + 8 * s, y - h)])
    for P in (wall, roof):
        sk.occ(P)
    pen(sk, closed(wall), 2.0, a)
    pen(sk, roof, 2.2, a)
    for k in range(5):
        flick(sk, seg((x - w / 2 + k * w / 4 + 4, y - h + 3), (x - 4 + k * 2, y - h - 30 * s), 2), w=0.8, a=a * 0.5)
    wash(sk, wall, LIMES, 0.5)
    wash(sk, roof, STRAW, 0.6)
    dr = rect(x - 8 * s, y - 22 * s, x + 8 * s, y)
    sk.occ(dr)
    wash(sk, dr, DARK, 0.6)
    if smoke:
        Q = smooth((x + 10 * s, y - h - 26 * s), (x + 16 * s, y - h - 70 * s), (x + 4 * s, y - h - 110 * s),
                   (x + 20 * s, y - h - 150 * s))
        ln(sk, Q, w=1.0, a=0.35)
        wash(sk, strip(Q, 16 * s), SMOKE, 0.15)


def merchant_ship(sk, x, y, L=420, f=1, sail='furled', a=0.95, crew=0, wa=0.5, hold=False):
    """a Late Bronze Age merchant ship in profile (Uluburun / Ugarit type): a deep round hull, straight stem and
    stern posts, a wicker fence along the rail, a mast with yard and boom, steering oar. y = waterline. sail:
    'furled' | 'set' | None. Returns dict(hull=poly, deck_y, hold box (x0, y0, x1, y1), mast_top)"""
    U = lambda u, v: (x + u * L * f, y + v * L)
    keel = smooth(U(-0.50, -0.10), U(-0.38, 0.05), U(0.0, 0.085), U(0.38, 0.05), U(0.50, -0.10))
    rail = smooth(U(0.50, -0.12), U(0.0, -0.08), U(-0.50, -0.12))
    hull = np.vstack([keel, rail])
    sk.occ(hull)
    pen(sk, keel, 3.0, a)
    pen(sk, rail, 2.6, a)
    for sg in (-1, 1):
        pen(sk, smooth(U(sg * 0.50, -0.10), U(sg * 0.53, -0.20), U(sg * 0.52, -0.27)), 2.6, a)
    fence = np.array([U(-0.40, -0.10), U(-0.40, -0.16), U(0.40, -0.16), U(0.40, -0.10)])
    ln(sk, fence, w=1.4, a=a * 0.85)
    for u in np.linspace(-0.38, 0.38, 22):
        flick(sk, seg(U(u, -0.098), U(u + 0.01, -0.158), 2), w=0.8, a=a * 0.55)
    for v in (-0.03, 0.02):
        ln(sk, smooth(U(-0.46, v - 0.05), U(0.0, v + 0.02), U(0.46, v - 0.05)), w=1.0, a=a * 0.45)
    wash(sk, hull, HULL, wa)
    wash(sk, np.vstack([keel, [U(0.5, -0.02), U(-0.5, -0.02)]]), DARK, 0.18, k=1)
    pen(sk, seg(U(-0.43, -0.14), U(-0.56, 0.06)), 3.2, a)                   # steering oar
    out = dict(hull=hull, deck_y=U(0, -0.10)[1], mast_top=U(0.0, -0.80),
               hold=(min(U(-0.36, 0)[0], U(0.36, 0)[0]), U(0, -0.09)[1], max(U(-0.36, 0)[0], U(0.36, 0)[0]), U(0, 0.07)[1]))
    if sail is not None:
        pen(sk, seg(U(0.0, -0.10), U(0.0, -0.80)), 2.6, a)
        if sail == 'set':
            yard = smooth(U(-0.32, -0.74), U(0.0, -0.77), U(0.32, -0.74))
            boom = smooth(U(-0.30, -0.22), U(0.0, -0.20), U(0.30, -0.22))
            S = np.vstack([yard, smooth(U(0.32, -0.74), U(0.36, -0.48), U(0.30, -0.22)), boom[::-1],
                           smooth(U(-0.30, -0.22), U(-0.27, -0.48), U(-0.32, -0.74))])
            sk.occ(S)
            pen(sk, yard, 2.2, a)
            pen(sk, boom, 1.8, a)
            ln(sk, S, w=1.4, a=a * 0.8)
            for u in np.linspace(-0.25, 0.25, 6):
                flick(sk, seg(U(u, -0.74), U(u * 1.05, -0.23), 4), w=0.8, a=a * 0.35)
            wash(sk, S, LINEN, 0.55)
        else:
            yard = smooth(U(-0.34, -0.70), U(0.0, -0.73), U(0.34, -0.70))
            pen(sk, yard, 2.4, a)
            ln(sk, smooth(U(-0.33, -0.69), U(-0.16, -0.66), U(0.0, -0.69), U(0.16, -0.66), U(0.33, -0.69)), w=2.0, a=a)
            wash(sk, strip(smooth(U(-0.33, -0.685), U(0.0, -0.69), U(0.33, -0.685)), 10), LINEN, 0.5)
        for sg in (-1, 1):
            flick(sk, seg(U(0.0, -0.79), U(sg * 0.49, -0.20), 3), w=0.7, a=a * 0.6)
    return out


def _cyclopean(sk, P, size=60.0, seed=0, a=0.85, col=LIMES, wa=0.45, shade=True):
    """fill polygon P with big irregular polygonal blocks (Cyclopean masonry): Voronoi cells of a jittered grid,
    each rounded at the corners, the lower edge of each block shadowed, small packing stones in some joints"""
    from scipy.spatial import Voronoi
    rng = np.random.default_rng(seed)
    G = Polygon(P).buffer(0)
    x0, y0, x1, y1 = G.bounds
    sk.occ(P)
    wash(sk, P, col, wa)
    sx, sy = size * 1.3, size * 0.85
    pts = []
    for j, y in enumerate(np.arange(y0 - sy, y1 + 2 * sy, sy)):
        for x in np.arange(x0 - sx + (j % 2) * sx * 0.5, x1 + 2 * sx, sx):
            pts.append((x + rng.uniform(-0.32, 0.32) * sx, y + rng.uniform(-0.3, 0.3) * sy))
    vor = Voronoi(np.array(pts))
    r = size * 0.12
    for reg_i in vor.point_region:
        reg = vor.regions[reg_i]
        if not reg or -1 in reg:
            continue
        C = Polygon(vor.vertices[reg]).buffer(0)
        if not C.intersects(G):
            continue
        C = C.intersection(G).buffer(-2.2).buffer(-r).buffer(r)
        for ring in _rings(C):
            if len(ring) < 5:
                continue
            ln(sk, ring, w=1.5, a=a, wob=0.5, adv=0.25)
            if shade:
                cy = np.mean(ring[:, 1])
                lo = ring[ring[:, 1] > cy + (ring[:, 1].max() - cy) * 0.3]
                if len(lo) > 3:
                    lo = lo[np.argsort(lo[:, 0])]
                    flick(sk, lo + (1.5, 2.5), w=1.3, a=a * 0.3)
        if rng.random() < 0.25:
            v = vor.vertices[reg][int(rng.integers(0, len(reg)))]
            if G.contains(Point(*v)):
                sk.inkfill(ellpoly(v[0], v[1], size * 0.06, size * 0.045, 6), a=0.45, dur=0.05)


def _ground(sk, x0, X1, y, col=SAGE, wa=0.35, a=0.85, amp=4, seed=0, tufts=12):
    rng = np.random.default_rng(seed)
    top = wave(x0 - 40, X1 + 40, y, amp, 340, rng.uniform(0, 6))
    G = np.vstack([top, [(X1 + 40, 1120), (x0 - 40, 1120)]])
    sk.occ(G)
    pen(sk, top, 2.4, a)
    wash(sk, G, col, wa)
    for _ in range(tufts):
        x = rng.uniform(x0, X1)
        yy = rng.uniform(y + 20, 1070)
        for k in range(3):
            flick(sk, seg((x + k * 5, yy), (x + k * 5 + rng.uniform(-6, 6), yy - rng.uniform(8, 18)), 2), w=1.0, a=0.5)
    return G


def _soot(sk, P, a=0.45, k=6, seed=0):
    """soot: a soft dark stain, heaviest at the top of an area, its lower edge ragged (never a hard band)"""
    P = np.asarray(P, float)
    G = Polygon(P).buffer(0)
    x0, y0, x1, y1 = G.bounds
    rng = np.random.default_rng(abs(seed + int(x0)))
    n = 2
    for i in range(n):
        f = (i + 1) / n
        xs = np.linspace(x0 - 20, x1 + 20, 30)
        xs = np.linspace(x0 - 20, x1 + 20, 80)
        yb = y0 + (y1 - y0) * (0.15 + 0.5 * (1 - f)) + (y1 - y0) * 0.03 * (np.sin(xs / rng.uniform(25, 50) + rng.uniform(0, 6)) + 0.6 * np.sin(xs / rng.uniform(8, 14) + rng.uniform(0, 6)))
        Q = Polygon(np.vstack([[(x0 - 20, y0 - 20), (x1 + 20, y0 - 20)], np.stack([xs, yb], 1)[::-1]])).buffer(0)
        for ring in _rings(Q.intersection(G)):
            wash(sk, ring, SOOT, a * 0.6, k=k + i)


def _beam(sk, p, q, w=16, a=0.95, charred=True):
    """a (fallen) beam: a long dark plank with checked, charred grain"""
    p, q = np.asarray(p, float), np.asarray(q, float)
    S = strip(seg(p, q), w)
    sk.occ(S)
    pen(sk, closed(S), 2.0, a)
    wash(sk, S, CHAR if charred else WOOD, 0.75 if charred else 0.5)
    d = q - p
    n = int(np.hypot(*d) / 22)
    for i in range(1, n):
        c = p + d * i / n
        nn = np.array([-d[1], d[0]]) / np.hypot(*d)
        flick(sk, seg(c - nn * w * 0.45, c + nn * w * 0.45, 2), w=1.0, a=0.6)


def _smoke_column(sk, x, y, h=300, w0=20, a=0.3, seed=0):
    rng = np.random.default_rng(seed)
    pts = [(x, y)]
    for k in range(1, 6):
        pts.append((x + rng.uniform(-20, 30) + k * 14, y - h * k / 5))
    Q = smooth(*pts)
    ln(sk, Q, w=1.0, a=a)
    for k in range(3):
        wash(sk, strip(Q, w0 * (1.6 + k)), SMOKE, a * 0.35, k=k + 1)


# =================================================================== 2. the Mycenaean citadel
def set_citadel(sk, variant='wide', t0=0.0, pre=False, dur=None, layer=0, x0=0, width=1920, tod='day', state='lived',
                seed=201, ink_from=0.0, pale=False):
    """2. A Mycenaean citadel (Mycenae / Tiryns type).
      'wide'     the citadel on its hill: Cyclopean circuit walls, the gate, houses and the palace megaron on the top,
                 a road climbing to the gate, mountains behind. anchors gate, megaron, road [path], focus
      'gate'     the gate close: huge jambs, a lintel, the RELIEVING TRIANGLE over it with a carved slab (a column on
                 an altar), Cyclopean walls either side. anchors gate (threshold centre), lintel, triangle, opening
      'megaron'  the great hall cut open: porch columns, the ROUND HEARTH between four columns, a throne at the
                 right wall, painted floor. anchors hearth, throne, door, columns [4]
    state: 'lived' (smoke from the hearth, roofs, pots) | 'burned' (soot washes, fallen beams, roofs gone, no bodies)
           | 'afterwards' / 'after' (shrunk: broken walls, a few huts with smoke among the ruins)."""
    R = _Run(sk, t0, pre, layer, None, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(bounds=(x0, X1, 0, 1080))
    st = 'after' if state.startswith('after') else state
    rng = np.random.default_rng(seed)
    if variant == 'wide':
        yh = 470
        _light(sk, R, x0, X1, 0, yh, tod, an)
        ridge(R.L(1), [(x0 - 40, 430), (x0 + 300, 330), (x0 + 560, 380), (x0 + 900, 290), (x0 + 1250, 360),
                       (x0 + 1600, 300), (X1 + 40, 380)], col=OLIVE, wa=0.22, w=2.4, base=800, shade=0.2, a=0.6)
        ridge(R.L(2), [(x0 - 40, 560), (x0 + 400, 500), (x0 + 800, 540), (x0 + 1300, 490), (X1 + 40, 560)], col=SAGE,
              wa=0.3, w=2.8, base=900, shade=0.3, a=0.75)
        s3 = R.L(3)
        hill = [(x0 - 40, 900), (x0 + 250, 760), (x0 + 520, 600), (x0 + 820, 470), (x0 + 1150, 450),
                (x0 + 1450, 540), (x0 + 1750, 700), (X1 + 40, 820)]
        H = smooth(*hill)
        ridge(s3, hill, col=SAGE, wa=0.35, w=3.0, base=1100, shade=0.5)
        hy = lambda x: float(np.interp(x, H[:, 0], H[:, 1]))
        # the circuit wall following the hill
        s4 = R.L(4)
        wx = np.linspace(x0 + 420, x0 + 1640, 40)
        top = np.stack([wx, [hy(x) - 70 for x in wx]], 1)
        bot = np.stack([wx, [hy(x) + 60 for x in wx]], 1)
        gx = x0 + 640
        gaps = [] if st != 'after' else [(x0 + 1180, x0 + 1260), (x0 + 1480, x0 + 1530)]
        Wp = np.vstack([top, bot[::-1]])
        Wg = Polygon(Wp).buffer(0)
        for a_, b_ in gaps:
            Wg = Wg.difference(Polygon(rect(a_, 0, b_, 1100)))
        Wg = Wg.difference(Polygon(rect(gx - 22, hy(gx) - 10, gx + 22, hy(gx) + 70)))
        for ring in _rings(Wg):
            pen(s4, ring, 2.6, 0.95)
            _cyclopean(s4, ring, size=22, seed=seed, a=0.6)
        for a_, b_ in gaps:
            for k in range(6):
                xx = rng.uniform(a_ - 10, b_ + 10)
                yy = hy(xx) + 50 + rng.uniform(0, 20)
                Rr = ellpoly(xx, yy, rng.uniform(8, 14), rng.uniform(5, 8), 8)
                s4.occ(Rr); ln(s4, closed(Rr), w=1.2, a=0.8); wash(s4, Rr, LIMES, 0.5)
        # the gate: a dark opening, lintel and the little triangle
        gy_ = hy(gx) + 60
        op = rect(gx - 14, gy_ - 46, gx + 14, gy_)
        s4.occ(op); wash(s4, op, DARK, 0.6)
        pen(s4, seg((gx - 22, gy_ - 48), (gx + 22, gy_ - 48)), 3.0)
        ln(s4, closed(np.array([(gx - 12, gy_ - 50), (gx, gy_ - 70), (gx + 12, gy_ - 50)])), w=1.6)
        # houses and the megaron on the top
        s5 = R.L(5)
        mx = x0 + 1120
        houses = [(x0 + 860, 58, 44), (x0 + 940, 50, 36), (x0 + 1300, 64, 40), (x0 + 1390, 48, 34),
                  (x0 + 1010, 44, 30), (x0 + 1230, 46, 30)]
        if st == 'after':
            houses = []
        for hx, hw, hh in houses:
            by = hy(hx) - 60
            B = rect(hx - hw / 2, by - hh, hx + hw / 2, by)
            s5.occ(B); pen(s5, closed(B), 2.0, 0.9)
            wash(s5, B, PLASTER, 0.5)
            wash(s5, rect(hx + hw * 0.15, by - hh, hx + hw / 2, by), UMBERW, 0.25, k=1)
            if st == 'lived':
                win = rect(hx - 6, by - hh * 0.6, hx + 2, by - hh * 0.3)
                s5.occ(win); wash(s5, win, DARK, 0.5)
            else:
                _soot(s5, B, 0.5)
        my = hy(mx) - 74
        Mb = rect(mx - 110, my - 80, mx + 110, my)
        if st != 'after':
            s5.occ(Mb); pen(s5, closed(Mb), 2.6)
            wash(s5, Mb, PLASTER, 0.5)
            for cxp in (mx - 70, mx - 40):
                ln(s5, seg((cxp, my), (cxp, my - 60)), w=2.0)
            porch = rect(mx - 100, my - 64, mx - 20, my)
            wash(s5, porch, UMBERW, 0.4, k=1)
            if st == 'lived':
                ROOFp = np.array([(mx - 120, my - 80), (mx + 120, my - 80), (mx + 112, my - 92), (mx - 112, my - 92)])
                s5.occ(ROOFp); pen(s5, closed(ROOFp), 2.2); wash(s5, ROOFp, ROOF, 0.55)
                lan = rect(mx + 10, my - 112, mx + 50, my - 92)
                s5.occ(lan); pen(s5, closed(lan), 1.8); wash(s5, lan, ROOF, 0.5)
                _smoke_column(s5, mx + 30, my - 114, h=180, w0=10, a=0.3, seed=seed)
            else:
                _soot(s5, Mb, 0.6)
                ln(s5, np.array([(mx - 110, my - 80), (mx - 60, my - 70), (mx - 20, my - 86), (mx + 40, my - 66),
                                 (mx + 110, my - 80)]), w=1.6)
                for k in range(3):
                    _smoke_column(s5, mx - 60 + k * 60, my - 80, h=260 + 60 * k, w0=18, a=0.4, seed=seed + k)
        else:
            for k in range(5):           # low ruin lines where the palace stood
                xx = mx - 110 + k * 55
                ln(s5, seg((xx, my - rng.uniform(4, 14)), (xx + 40, my - rng.uniform(4, 14))), w=1.6, a=0.8)
            ln(s5, closed(rect(mx - 110, my - 16, mx + 110, my)), w=1.4, a=0.6)
            wash(s5, rect(mx - 110, my - 16, mx + 110, my), LIMES, 0.4)
            for k, (hx, s_) in enumerate(((mx - 30, 0.8), (x0 + 900, 0.7), (x0 + 1340, 0.75), (mx + 160, 0.6))):
                hut(s5, hx, hy(hx) - 60, s=s_, smoke=k % 2 == 0)
        # foreground: the road climbing to the gate, olive trees
        s6 = R.L(6)
        road = smooth((x0 + 120, 1100), (x0 + 380, 960), (x0 + 520, 850), (gx - 10, gy_ + 4))
        ln(s6, road, w=2.0, a=0.7)
        ln(s6, smooth((x0 + 300, 1100), (x0 + 480, 970), (x0 + 580, 860), (gx + 10, gy_ + 4)), w=1.6, a=0.6)
        for k, (tx, ty, r) in enumerate(((x0 + 140, 1000, 70), (x0 + 1700, 1010, 80), (x0 + 1820, 960, 60))):
            ln(s6, smooth((tx, ty + 70), (tx + 6, ty + 30), (tx - 4, ty)), w=3.0)
            bush(s6, tx, ty - r * 0.4, r=r, wa=0.42)
        an.update(gate=(gx, gy_), megaron=(mx, my - 40), road=road, focus=(mx, my - 40))
        an['ground'] = lambda x: hy(x) + 60
        an['fig_s'] = lambda x: 30.0 / FIG_H
    elif variant == 'gate':
        yh = 420
        _light(sk, R, x0, X1, 0, yh, tod, an)
        ridge(R.L(1), [(x0 - 40, 380), (x0 + 400, 300), (x0 + 900, 350), (x0 + 1500, 280), (X1 + 40, 340)], col=OLIVE,
              wa=0.2, w=2.2, base=700, shade=0.2, a=0.5)
        cx = x0 + 960
        gy = 900
        ow, oh = 150, 420            # half width, height of the opening
        s2 = R.L(2)
        # walls: the left bastion receding toward the gate, the right wall face-on
        Lw = np.array([(x0 - 40, 120), (cx - ow - 120, 210), (cx - ow - 120, gy), (x0 - 40, 1100)])
        Rw = np.array([(cx + ow + 110, 160), (X1 + 40, 160), (X1 + 40, gy + 30), (cx + ow + 110, gy)])
        if st == 'after':
            Lw = np.array([(x0 - 40, 260), (cx - ow - 120, 330), (cx - ow - 120, gy), (x0 - 40, 1100)])
            Rw = np.array([(cx + ow + 110, 330), (cx + ow + 300, 260), (X1 + 40, 380), (X1 + 40, gy + 30), (cx + ow + 110, gy)])
        for P in (Lw, Rw):
            pen(s2, closed(P), 2.8, 0.95)
            _cyclopean(s2, P, size=95, seed=seed + int(P[0][0]), a=0.75)
        wash(s2, Lw, UMBERW, 0.22, k=4)
        # the gate block: jambs, lintel, triangle
        s4 = R.L(4)
        tri0 = Polygon([(cx - 170, gy - oh - 110), (cx, gy - oh - 400), (cx + 170, gy - oh - 110)])
        up = Polygon(rect(cx - ow - 120, 120 if st != 'after' else 330, cx + ow + 110, gy - oh - 110)).difference(tri0)
        for ring in _rings(up):
            pen(s4, ring, 2.6)
            _cyclopean(s4, ring, size=80, seed=seed + 5, a=0.75)
        jl = rect(cx - ow - 120, gy - oh, cx - ow, gy)
        jr = rect(cx + ow, gy - oh, cx + ow + 110, gy)
        for J in (jl, jr):
            s4.occ(J); pen(s4, closed(J), 3.0); wash(s4, J, LIMES, 0.5, k=1)
        wash(s4, jl, UMBERW, 0.2, k=2)
        lint = np.array([(cx - ow - 140, gy - oh - 110), (cx + ow + 130, gy - oh - 110), (cx + ow + 130, gy - oh),
                         (cx - ow - 140, gy - oh)])
        s4.occ(lint); pen(s4, closed(lint), 3.4); wash(s4, lint, LIMES, 0.5, k=1)
        flick(s4, seg((cx - ow - 130, gy - oh + 8), (cx + ow + 120, gy - oh + 8)), w=1.0, a=0.4)
        tri = np.array([(cx - 170, gy - oh - 110), (cx, gy - oh - 400), (cx + 170, gy - oh - 110)])
        s4.occ(tri); pen(s4, closed(tri), 3.0)
        wash(s4, tri, STONE, 0.55, k=3)
        if st != 'burned' or True:          # the carved slab: a column on an altar (no figures: our own simple motif)
            col_ = np.array([(cx - 22, gy - oh - 330), (cx + 22, gy - oh - 330), (cx + 14, gy - oh - 175), (cx - 14, gy - oh - 175)])
            ln(s4, closed(col_), w=2.0)
            ln(s4, closed(rect(cx - 30, gy - oh - 350, cx + 30, gy - oh - 330)), w=1.8)
            ln(s4, closed(np.array([(cx - 70, gy - oh - 175), (cx + 70, gy - oh - 175), (cx + 50, gy - oh - 130),
                                    (cx - 50, gy - oh - 130)])), w=1.8)
            for sg in (-1, 1):
                ln(s4, smooth((cx + sg * 34, gy - oh - 140), (cx + sg * 75, gy - oh - 190), (cx + sg * 66, gy - oh - 260),
                              (cx + sg * 40, gy - oh - 300)), w=1.6, a=0.8)
        op = rect(cx - ow, gy - oh, cx + ow, gy)
        s4.occ(op)
        wash(s4, op, UMBERW, 0.55, k=4)
        _soot(s4, op, 0.6, k=12)
        ln(s4, seg((cx - ow - 20, gy + 4), (cx + ow + 20, gy + 4)), w=2.6)
        # beyond the opening: a glimpse of the inner court in light
        ln(s4, seg((cx - ow, gy - 120), (cx + ow, gy - 140)), w=1.4, a=0.5)
        wash(s4, wobbly(rect(cx - ow + 20, gy - 120, cx + ow - 20, gy), 6, rng, 20), OCHRE, 0.16, k=6)
        if st == 'lived':
            for sg in (-1, 1):            # the open door leaves folded back
                D = rect(cx + sg * ow - (24 if sg > 0 else 0), gy - oh + 20, cx + sg * ow + (0 if sg > 0 else 24), gy)
                s4.occ(D); ln(s4, closed(D), w=1.8); wash(s4, D, WOOD, 0.55)
        # ground
        s6 = R.L(6)
        _ground(s6, x0, X1, gy, col=SAGE, wa=0.35, seed=seed)
        ln(s6, smooth((cx - 300, 1100), (cx - 200, 1000), (cx - ow, gy + 6)), w=1.6, a=0.6)
        ln(s6, smooth((cx + 320, 1100), (cx + 210, 1000), (cx + ow, gy + 6)), w=1.6, a=0.6)
        wash(s6, np.array([(cx - 300, 1100), (cx - ow, gy + 4), (cx + ow, gy + 4), (cx + 320, 1100)]), LIMES, 0.3, k=2)
        wash(R.L(8), Lw, UMBERW, 0.0)
        if st == 'burned':
            s7 = R.L(7)
            _soot(s7, rect(cx - ow - 140, gy - oh - 260, cx + ow + 130, gy - oh), 0.4, k=8)
            _soot(s7, op, 0.4, k=10)
            _beam(s7, (cx - ow - 30, gy - 10), (cx + ow + 60, gy - 60), w=22)
            _beam(s7, (cx - 60, gy + 30), (cx + 220, gy - 10), w=18)
            for k in range(14):
                xx, yy = cx + rng.uniform(-ow - 100, ow + 120), gy + rng.uniform(-6, 70)
                Rr = ellpoly(xx, yy, rng.uniform(8, 20), rng.uniform(5, 10), 8)
                s7.occ(Rr); ln(s7, closed(Rr), w=1.2); wash(s7, Rr, LIMES, 0.5)
            for k in range(2):
                _smoke_column(s7, cx - 80 + 160 * k, gy - oh - 420, h=300, w0=20, a=0.3, seed=seed + k)
        if st == 'after':
            s7 = R.L(7)
            for k in range(18):
                xx, yy = rng.uniform(x0 + 40, X1 - 40), gy + rng.uniform(10, 120)
                if abs(xx - cx) < ow + 40:
                    continue
                Rr = ellpoly(xx, yy, rng.uniform(14, 34), rng.uniform(8, 16), 8)
                s7.occ(Rr); ln(s7, closed(Rr), w=1.4); wash(s7, Rr, LIMES, 0.5)
            hut(s7, x0 + 300, gy + 120, s=2.4)
            hut(s7, X1 - 300, gy + 90, s=1.8, smoke=False)
            for k in range(8):
                bush(s7, cx + rng.uniform(-ow - 60, ow + 60), gy - oh - 120 - rng.uniform(0, 10), r=14, wa=0.4)
        an.update(gate=(cx, gy), lintel=(cx, gy - oh - 55), triangle=(cx, gy - oh - 230),
                  opening=(cx - ow, gy - oh, cx + ow, gy), focus=(cx, gy - oh - 120), behind_layer=layer + 3)
        an['ground'] = lambda x: gy + 60.0
        an['fig_s'] = lambda x: 230.0 / FIG_H
    elif variant == 'megaron':
        fl = 760         # floor line at the back wall
        s1 = R.L(1)
        back = rect(x0 - 40, 120, X1 + 40, fl)
        s1.occ(back)
        if st == 'burned' or st == 'after':
            sky_ = rect(x0 - 40, -40, X1 + 40, 300)
            _light(sk, R, x0, X1, -40, 300, tod, an)
            ridge(s1, [(x0 - 40, 300), (x0 + 500, 250), (x0 + 1100, 290), (X1 + 40, 240)], col=OLIVE, wa=0.2, w=2.0,
                  base=700, a=0.5, shade=0.1)
            topw = np.array([(x0 - 40, 380), (x0 + 300, 340), (x0 + 600, 420), (x0 + 900, 330), (x0 + 1250, 400),
                             (x0 + 1550, 350), (X1 + 40, 410), (X1 + 40, fl), (x0 - 40, fl)])
            if st == 'after':
                topw[:7, 1] += 140
            s1.occ(topw); pen(s1, topw[:7], 2.6)
            wash(s1, topw, PLASTER, 0.45)
            wall_top = topw
        else:
            an['night'] = 0.12
            an['tod'] = tod
            pen(s1, seg((x0 - 40, 120), (X1 + 40, 120)), 2.6)
            wash(s1, back, PLASTER, 0.5)
            wall_top = back
        # painted dado and a frieze band (simple wave and rosette pattern: our own)
        if st != 'after':
            ln(s1, seg((x0 - 40, fl - 110), (X1 + 40, fl - 110)), w=1.6, a=0.8)
            ln(s1, seg((x0 - 40, fl - 80), (X1 + 40, fl - 80)), w=1.6, a=0.8)
            ln(s1, wave(x0 - 40, X1 + 40, fl - 95, 9, 90), w=1.4, a=0.7)
            wash(s1, rect(x0 - 40, fl - 110, X1 + 40, fl - 80), TERRA, 0.3, k=1)
        cx = x0 + 960
        if st != 'after':
            ln(s1, seg((x0 - 40, fl - 330), (X1 + 40, fl - 330)), w=1.4, a=0.7)
            for xx in np.arange(x0 + 40, X1, 120):
                ln(s1, closed(ellpoly(xx, fl - 355, 14, 14, 10)), w=1.2, a=0.6)
            ln(s1, seg((x0 - 40, fl - 380), (X1 + 40, fl - 380)), w=1.4, a=0.7)
            wash(s1, rect(x0 - 40, fl - 380, X1 + 40, fl - 330), OCHRE, 0.25, k=2)
        # floor in perspective with a painted grid
        s2 = R.L(2)
        Fp = rect(x0 - 40, fl, X1 + 40, 1120)
        s2.occ(Fp)
        pen(s2, seg((x0 - 40, fl), (X1 + 40, fl)), 2.6)
        wash(s2, Fp, LIMES, 0.4)
        vx, vy = cx, fl - 600
        for k in range(-9, 10):
            xb = cx + k * 260
            xt = vx + (xb - vx) * (fl - vy) / (1100 - vy)
            flick(s2, seg((xt, fl), (xb, 1100), 4), w=1.0, a=0.35)
        for y in (800, 855, 925, 1010):
            flick(s2, seg((x0 - 40, y), (X1 + 40, y), 4), w=1.0, a=0.35)
        # the hearth: a raised round disc with a painted rim
        hx, hy_ = cx, 900
        s3 = R.L(3)
        top = ellpoly(hx, hy_ - 30, 210, 58, 40)
        side = np.vstack([arc(hx, hy_ - 30, 210, 58, 0, 180, 24), arc(hx, hy_, 210, 58, 180, 0, 24)])
        s3.occ(side); s3.occ(top)
        pen(s3, arc(hx, hy_, 210, 58, 0, 180, 24), 2.8)
        ln(s3, seg((hx - 210, hy_ - 30), (hx - 210, hy_)), w=2.4)
        ln(s3, seg((hx + 210, hy_ - 30), (hx + 210, hy_)), w=2.4)
        pen(s3, closed(top), 2.8)
        ln(s3, closed(ellpoly(hx, hy_ - 30, 170, 44, 36)), w=1.4, a=0.8)
        for t in np.linspace(0, 2 * math.pi, 26, endpoint=False):     # painted flame pattern on the rim
            p = (hx + 190 * math.cos(t), hy_ - 30 + 51 * math.sin(t))
            flick(s3, seg(p, (p[0] + 6, p[1] - 6), 2), w=1.2, a=0.6)
        wash(s3, side, STONE, 0.5)
        wash(s3, top, PLASTER, 0.45, k=1)
        wash(s3, ellpoly(hx, hy_ - 30, 170, 44, 30), DARK if st != 'lived' else UMBERW, 0.35, k=2)
        # four columns around the hearth
        s4 = R.L(4)
        cols = [(hx - 300, 820), (hx + 300, 820), (hx - 380, 1000), (hx + 380, 1000)]
        lights = []
        for i, (px, py) in enumerate(cols):
            r_ = 26 + (py - 800) / 20
            if st == 'lived':
                Ptop = 60 if py < 900 else -40
                body = np.array([(px - r_ * 0.8, py), (px - r_, Ptop), (px + r_, Ptop), (px + r_ * 0.8, py)])
                s4.occ(body); pen(s4, closed(body), 2.4); wash(s4, body, TERRA, 0.45)
                cap = ellpoly(px, Ptop + 10, r_ * 1.5, 14, 16)
                s4.occ(cap); ln(s4, closed(cap), w=2.0); wash(s4, cap, CHAR, 0.6)
                base = ellpoly(px, py, r_ * 1.4, 10, 16)
                ln(s4, closed(base), w=1.8); wash(s4, base, STONE, 0.4)
            else:
                ht = 80 + 60 * rng.random()
                body = np.array([(px - r_ * 0.8, py), (px - r_ * 0.8, py - ht), (px - r_ * 0.2, py - ht - 20),
                                 (px + r_ * 0.4, py - ht + 10), (px + r_ * 0.8, py - ht), (px + r_ * 0.8, py)])
                s4.occ(body); pen(s4, closed(body), 2.4); wash(s4, body, CHAR, 0.7)
                base = ellpoly(px, py, r_ * 1.4, 10, 16)
                ln(s4, closed(base), w=1.8); wash(s4, base, STONE, 0.4)
        # throne against the right wall
        tx = x0 + 1600
        th = np.array([(tx - 50, fl + 40), (tx - 50, fl - 120), (tx - 30, fl - 120), (tx - 30, fl - 30),
                       (tx + 50, fl - 30), (tx + 50, fl + 40)])
        s5 = R.L(5)
        if st != 'after':
            s5.occ(th); pen(s5, closed(th), 2.4); wash(s5, th, STONE, 0.5)
        if st == 'lived':
            for k, (jx, jy) in enumerate(((x0 + 260, fl + 60), (x0 + 330, fl + 70), (x0 + 1440, fl + 90))):
                jar_(s5, jx, jy, r=26, wa=0.45)
            for k, (dx, hgt) in enumerate(((-50, 90), (0, 150), (45, 110), (-15, 70))):
                fl_ = smooth((hx + dx - 30, hy_ - 36), (hx + dx - 22, hy_ - 36 - hgt * 0.5), (hx + dx + 6, hy_ - 36 - hgt),
                             (hx + dx + 8, hy_ - 36 - hgt * 0.45), (hx + dx + 30, hy_ - 36))
                s5.occ(fl_); ln(s5, fl_, w=1.8); wash(s5, fl_, OCHRE if k % 2 else GOLDW, 0.6)
            for k in range(5):
                ln(s5, seg((hx - 70 + k * 35, hy_ - 30), (hx - 50 + k * 30, hy_ - 44)), w=3.0)
            s5.glow(ellpoly(hx, hy_ - 80, 380, 200, 30), a=0.8)
            _smoke_column(s5, hx, hy_ - 150, h=600, w0=26, a=0.3, seed=seed)
            # roof beams and the smoke hole
            s0 = R.L(7)
            for k in range(6):
                y = 40 + k * 14
                flick(s0, seg((x0 - 40, y), (X1 + 40, y), 4), w=1.4, a=0.5)
            sh_ = rect(cx - 90, 30, cx + 90, 120)
            ln(s0, closed(sh_), w=2.0)
            lights.append((hx, hy_ - 80, 380))
        elif st == 'burned':
            s7 = R.L(7)
            _soot(s7, wall_top, 0.55)
            for p, q, w_ in (((x0 + 200, 700), (x0 + 900, 1060), 26), ((x0 + 1100, 1080), (x0 + 1700, 760), 24),
                             ((cx - 260, 980), (cx + 200, 820), 20), ((x0 + 1500, 1100), (X1 - 60, 940), 18)):
                _beam(s7, p, q, w=w_)
            for k in range(20):
                xx, yy = rng.uniform(x0, X1), rng.uniform(fl + 20, 1070)
                Rr = ellpoly(xx, yy, rng.uniform(8, 22), rng.uniform(4, 9), 8)
                s7.occ(Rr); ln(s7, closed(Rr), w=1.0); wash(s7, Rr, CHAR if k % 2 else LIMES, 0.5)
            for k in range(3):
                _smoke_column(s7, x0 + 500 + k * 450, fl - 100, h=500, w0=24, a=0.25, seed=seed + k)
        else:        # afterwards: grass in the floor, a hut built inside the old hall
            s7 = R.L(7)
            for k in range(26):
                bush(s7, rng.uniform(x0, X1), rng.uniform(fl + 30, 1080), r=rng.uniform(8, 18), wa=0.35)
            hut(s7, x0 + 1500, 1000, s=3.0)
            hut(s7, x0 + 420, 900, s=2.0, smoke=False)
        an.update(hearth=(hx, hy_ - 30), throne=(tx, fl - 30), door=(cx, fl), columns=cols, focus=(hx, hy_ - 30),
                  lights=lights, behind_layer=layer + 3)
        an['ground'] = lambda x: 1000.0
        an['fig_s'] = lambda x: 330.0 / FIG_H
    else:
        raise ValueError(variant)
    return _finish(R, an)


# =================================================================== interiors (shared)
def _room_box(sk, R, x0, X1, top=90, fl=740, col=PLASTER, side_w=260, door_x=None, door_w=90, door_h=300,
              lit=True, socle=False):
    """a room seen from inside: back wall, side walls in perspective, floor, an optional doorway in the back wall
    lit from outside. Returns dict(fl, door, vp, left (polygon), right)"""
    s1 = R.L(1)
    back = rect(x0 + side_w, top, X1 - side_w, fl)
    left = np.array([(x0 - 40, -40), (x0 + side_w, top), (x0 + side_w, fl), (x0 - 40, 1120)])
    right = np.array([(X1 + 40, -40), (X1 - side_w, top), (X1 - side_w, fl), (X1 + 40, 1120)])
    for P in (back, left, right):
        s1.occ(P)
    pen(s1, seg((x0 + side_w, top), (x0 + side_w, fl)), 2.6)
    pen(s1, seg((X1 - side_w, top), (X1 - side_w, fl)), 2.6)
    pen(s1, seg((x0 + side_w, fl), (X1 - side_w, fl)), 2.6)
    pen(s1, seg((x0 + side_w, top), (X1 - side_w, top)), 2.2)
    ln(s1, seg((x0 + side_w, top), (x0 - 40, -40)), w=2.2)
    ln(s1, seg((X1 - side_w, top), (X1 + 40, -40)), w=2.2)
    wash(s1, back, col, 0.45)
    wash(s1, left, col, 0.5, k=1)
    wash(s1, right, col, 0.5, k=1)
    wash(s1, right, UMBERW, 0.22, k=2)
    if socle:
        sh = 150
        ln(s1, seg((x0 + side_w, fl - sh), (X1 - side_w, fl - sh)), w=1.8)
        _cyclopean(s1, rect(x0 + side_w, fl - sh, X1 - side_w, fl), size=50, seed=3, a=0.55, col=LIMES, wa=0.35)
        for P, sg in ((left, 1), (right, -1)):
            xa = x0 + side_w if sg > 0 else X1 - side_w
            xb = x0 - 40 if sg > 0 else X1 + 40
            Q = np.array([(xa, fl - sh), (xb, 1120 - sh * 1.9), (xb, 1120), (xa, fl)])
            ln(s1, Q[:2], w=1.6)
            wash(s1, Q, LIMES, 0.35, k=3)
    s2 = R.L(2)
    Fp = np.array([(x0 - 40, 1120), (x0 + side_w, fl), (X1 - side_w, fl), (X1 + 40, 1120)])
    s2.occ(Fp)
    wash(s2, Fp, LIMES, 0.38)
    vp = ((x0 + X1) / 2, fl - 420)
    for y in (790, 860, 960):
        f = (y - fl) / (1120 - fl)
        xa = x0 + side_w + (x0 - 40 - x0 - side_w) * f
        xb = X1 - side_w + (X1 + 40 - X1 + side_w) * f
        flick(s2, seg((xa, y), (xb, y), 4), w=1.0, a=0.3)
    out = dict(fl=fl, vp=vp, left=left, right=right, back=back)
    if door_x is not None:
        D = rect(door_x - door_w, fl - door_h, door_x + door_w, fl)
        s1.occ(D)
        pen(s1, closed(D), 2.6)
        ln(s1, seg((door_x - door_w - 14, fl - door_h - 10), (door_x + door_w + 14, fl - door_h - 10)), w=2.4)
        if lit:
            wash(s1, D, OCHRE, 0.3, k=4)
            pool = np.array([(door_x - door_w, fl), (door_x + door_w, fl), (door_x + door_w * 2.6, 1120),
                             (door_x - door_w * 0.6, 1120)])
            wash(R.L(8), pool, OCHRE, 0.22, k=5)
            wash(R.L(8), rect(x0 - 40, -40, X1 + 40, 1120), UMBERW, 0.16, k=6)
        else:
            wash(s1, D, DARK, 0.55, k=4)
        out['door'] = (door_x, fl)
        out['door_rect'] = D
    return out


def _shelf(sk, x0, x1, y, depth=40, a=0.92, burned=False, collapsed=False):
    """a wooden shelf board (front edge and top) with two posts"""
    if collapsed:
        _beam(sk, (x0, y + 60), (x1, y + 260), w=14, charred=True)
        return
    top = np.array([(x0, y), (x1, y), (x1 + depth * 0.5, y - depth * 0.4), (x0 + depth * 0.5, y - depth * 0.4)])
    front = rect(x0, y, x1, y + 12)
    sk.occ(top); sk.occ(front)
    pen(sk, closed(front), 2.0, a)
    ln(sk, top[1:], w=1.4, a=a * 0.8)
    wash(sk, front, CHAR if burned else WOOD, 0.6)
    wash(sk, top, CHAR if burned else WOOD, 0.35, k=1)


# =================================================================== 3. the Pylos archive room
def set_archive(sk, variant='room', t0=0.0, pre=False, dur=None, layer=0, x0=0, width=1920, tod='day', state='kept',
                seed=301, ink_from=0.0, pale=False):
    """3. The archive room at Pylos (small, by the palace entrance): clay tablets in baskets on shelves and on a
    clay bench, a doorway to the left with daylight.
      'room'   the whole room. anchors door, bench, shelf, baskets [(x, y)], tablet (one lying on the bench), focus
      'shelf'  close on the shelf and two baskets (tablets read as tablets). anchors baskets, tablet
    state: 'kept' | 'burned' (after the fire: the tablets baked hard and darker, scattered from a collapsed shelf,
    charred beams on the floor, soot on the walls; nothing else)."""
    R = _Run(sk, t0, pre, layer, None, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(bounds=(x0, X1, 0, 1080), night=LIGHT_BA[tod]['night'] + 0.08, tod=tod)
    burned = state == 'burned'
    rng = np.random.default_rng(seed)
    if variant == 'room':
        rb = _room_box(sk, R, x0, X1, top=110, fl=760, side_w=330, door_x=x0 + 560, door_w=80, door_h=330)
        fl = rb['fl']
        s3 = R.L(3)
        # the clay bench along the back wall
        bx0, bx1 = x0 + 760, X1 - 360
        bench = rect(bx0, fl - 90, bx1, fl)
        btop = np.array([(bx0, fl - 90), (bx1, fl - 90), (bx1 + 20, fl - 110), (bx0 + 20, fl - 110)])
        for P in (bench, btop):
            s3.occ(P)
        pen(s3, closed(bench), 2.4)
        ln(s3, btop[1:], w=1.6)
        wash(s3, bench, CLAYW, 0.45)
        wash(s3, btop, PLASTER, 0.4, k=1)
        tabs = []
        for i in range(7):
            tx = bx0 + 70 + i * (bx1 - bx0 - 140) / 6
            tablet_leaf(s3, tx, fl - 100, w=56, h=12, ang=rng.uniform(-0.15, 0.15), col=CLAYF if burned else CLAYW)
            tabs.append((tx, fl - 100))
        # shelves on the back wall above the bench
        s4 = R.L(4)
        baskets = []
        for j, y in enumerate((fl - 300, fl - 470)):
            _shelf(s4, bx0 + 20, bx1 - 20, y, burned=burned, collapsed=burned and j == 0)
            if not (burned and j == 0):
                for i in range(4):
                    bxx = bx0 + 120 + i * (bx1 - bx0 - 240) / 3
                    tablet_basket(s4, bxx, y, w=110, h=56, burned=burned, seed=seed + j * 7 + i)
                    baskets.append((bxx, y))
        # baskets on the floor at the right, a stool
        s5 = R.L(5)
        for i, (bxx, by) in enumerate(((X1 - 300, 900), (X1 - 470, 940))):
            if not burned:
                tablet_basket(s5, bxx, by, w=150, h=80, seed=seed + 20 + i)
                baskets.append((bxx, by))
        if burned:
            s7 = R.L(7)
            _soot(s7, rb['back'], 0.5)
            _soot(s7, rb['left'], 0.4, k=8)
            _soot(s7, rb['right'], 0.4, k=10)
            _beam(s7, (x0 + 700, 1060), (x0 + 1350, 820), w=26)
            _beam(s7, (x0 + 1150, 1100), (X1 - 120, 900), w=22)
            for k in range(26):         # tablets fallen and scattered, baked
                tablet_leaf(s7, rng.uniform(x0 + 760, X1 - 300), rng.uniform(fl + 30, 1060), w=rng.uniform(40, 64),
                            h=11, ang=rng.uniform(-0.6, 0.6), col=CLAYF, wa=0.7, lines=1)
            for k in range(3):
                tablet_basket(s7, x0 + 900 + k * 260, 1000 + (k % 2) * 40, w=130, h=60, burned=True, seed=seed + 40 + k)
        an.update(door=rb['door'], bench=((bx0 + bx1) / 2, fl - 100), shelf=((bx0 + bx1) / 2, fl - 300), baskets=baskets,
                  tablet=tabs[3], focus=((bx0 + bx1) / 2, fl - 300), lights=[(x0 + 560, fl - 160, 300)])
        an['ground'] = lambda x: 960.0
        an['fig_s'] = lambda x: 360.0 / FIG_H
    elif variant == 'shelf':
        s1 = R.L(1)
        wl = rect(x0 - 40, -40, X1 + 40, 1120)
        s1.occ(wl)
        wash(s1, wl, PLASTER, 0.45)
        _vgrad(R.L(8), x0 - 40, X1 + 40, -40, 1120, UMBERW, 0.22, n=6)
        wash(R.L(8), wobbly(rect(x0 - 80, -40, x0 + 500, 1120), 30, rng, 60), OCHRE, 0.12, k=9)
        s4 = R.L(4)
        baskets = []
        for j, y in enumerate((520, 980)):
            _shelf(s4, x0 - 40, X1 + 40, y, depth=90, burned=burned, collapsed=False)
            for i in range(3):
                bxx = x0 + 330 + i * 630
                if burned and j == 0 and i == 1:
                    continue
                tablet_basket(s4, bxx, y, w=380, h=190, n=9, burned=burned, seed=seed + j * 5 + i)
                baskets.append((bxx, y))
        if burned:
            s7 = R.L(7)
            _soot(s7, rect(x0 - 40, -40, X1 + 40, 520), 0.5)
            _beam(s7, (x0 + 700, 200), (x0 + 1400, 560), w=34)
        tl = tablet_leaf(R.L(5), x0 + 1640, 470, w=220, h=40, ang=-0.08, col=CLAYF if burned else CLAYW, lines=3)
        an.update(baskets=baskets, tablet=(x0 + 1640, 470), focus=baskets[1] if len(baskets) > 1 else baskets[0])
        an['ground'] = lambda x: 1080.0
        an['fig_s'] = lambda x: 1100.0 / FIG_H
    else:
        raise ValueError(variant)
    return _finish(R, an)


# =================================================================== 4. Ugarit
def _town_on_tell(sk, R, x0, x1, y, seed=0, s=1.0, burned=False):
    """a walled town on a low mound seen from afar: flat-roofed blocks stepping up, a temple tower at the top"""
    rng = np.random.default_rng(seed)
    s2 = R.L(2)
    mound = smooth((x0 - 60, y + 20), (x0 + (x1 - x0) * 0.2, y - 30 * s), (x0 + (x1 - x0) * 0.6, y - 50 * s), (x1 + 60, y + 20))
    ridge(s2, [tuple(p) for p in mound[::max(1, len(mound) // 6)]], col=SAGE, wa=0.3, w=2.2, base=y + 2, shade=0.2, a=0.7)
    my = lambda x: float(np.interp(x, mound[:, 0], mound[:, 1]))
    xs = np.arange(x0 + 20, x1 - 20, 36 * s)
    for i, x in enumerate(xs):
        w_ = rng.uniform(26, 44) * s
        h_ = rng.uniform(22, 40) * s
        by = my(x) + 6
        B = rect(x, by - h_, x + w_, by)
        s2.occ(B)
        ln(s2, closed(B), w=1.5, a=0.8)
        wash(s2, B, PLASTER if not burned else SOOT, 0.45)
        wash(s2, rect(x + w_ * 0.6, by - h_, x + w_, by), UMBERW, 0.2, k=1)
        if rng.random() < 0.4:
            dw = rect(x + w_ * 0.3, by - h_ * 0.5, x + w_ * 0.45, by - h_ * 0.2)
            wash(s2, dw, DARK, 0.5, k=2)
    tx = x0 + (x1 - x0) * 0.58
    T = rect(tx - 24 * s, my(tx) - 110 * s, tx + 24 * s, my(tx))
    s2.occ(T); pen(s2, closed(T), 2.0); wash(s2, T, PLASTER, 0.45)
    wash(s2, rect(tx + 6 * s, my(tx) - 110 * s, tx + 24 * s, my(tx)), UMBERW, 0.25, k=1)
    return my


def set_ugarit(sk, variant='harbour', t0=0.0, pre=False, dur=None, layer=0, x0=0, width=1920, tod='harbour', seed=401,
               ink_from=0.0, pale=False, ships=3):
    """4. Ugarit, the great port of the Syrian coast.
      'harbour'    the harbour in bright sea light: a stone mole curving out from the left foreground, mooring posts,
                   merchant ships moored (sails furled), the city on its mound behind, jars stacked on the quay.
                   anchors moorings [(x, y)] (post tops), ships [(x, y)], quay (x, y), city, focus
      'empty'      the same harbour with EMPTY moorings: slack ropes hanging from the posts, one small boat pulled up
      'courtyard'  a merchant's house: a paved court, ashlar walls, a stair to the upper floor, a well, doors to the
                   rooms, jars and an ingot by the store door, a niche with tablets; sun across half the court.
                   anchors well, stair [path], door_store, niche, focus"""
    R = _Run(sk, t0, pre, layer, None, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(bounds=(x0, X1, 0, 1080))
    rng = np.random.default_rng(seed)
    if variant in ('harbour', 'empty'):
        yh = 520
        _light(sk, R, x0, X1, 0, yh, tod, an)
        s0 = R.L(0)
        sun = ellpoly(x0 + 1500, 170, 46, 46, 30)
        ln(s0, closed(sun), w=1.4, a=0.5)
        wash(s0, sun, CREAMW, 0.5, k=6)
        ridge(R.L(1), [(x0 - 40, 470), (x0 + 400, 410), (x0 + 800, 440), (x0 + 1100, 420), (x0 + 1500, 480)],
              col=OLIVE, wa=0.18, w=2.0, base=yh + 4, shade=0.1, a=0.45)
        my = _town_on_tell(sk, R, x0 + 60, x0 + 1080, yh - 6, seed=seed)
        sea(R.L(2), x0, X1, yh, 1100, a=0.6, wa=0.26)
        # the mole: from the left foreground curving out to the right
        s3 = R.L(3)
        top = smooth((x0 - 40, 880), (x0 + 400, 790), (x0 + 900, 700), (x0 + 1300, 650), (x0 + 1520, 640))
        front = smooth((x0 - 40, 1050), (x0 + 400, 920), (x0 + 900, 790), (x0 + 1300, 705), (x0 + 1520, 675))
        M = np.vstack([top, front[::-1]])
        s3.occ(M)
        pen(s3, top, 2.8)
        pen(s3, front, 2.4)
        ln(s3, seg(top[-1], front[-1]), w=2.2)
        wash(s3, M, LIMES, 0.5)
        wash(s3, np.vstack([front, (top - (0, -30))[::-1]]), UMBERW, 0.22, k=1)
        for t in np.linspace(0.05, 0.95, 16):
            i = int(t * (len(top) - 1))
            j = int(t * (len(front) - 1))
            flick(s3, seg(top[i] + (0, 30 * (1 - t) + 6), front[j], 3), w=1.0, a=0.45)
        moor = []
        for t in (0.25, 0.45, 0.63, 0.8):
            i = int(t * (len(top) - 1))
            px, py = top[i]
            hgt = 50 * (1.2 - t)
            post = rect(px - 7 * (1.3 - t), py - hgt, px + 7 * (1.3 - t), py + 4)
            s3.occ(post); pen(s3, closed(post), 2.2); wash(s3, post, LIMES, 0.6)
            moor.append((float(px), float(py - hgt)))
        an['moorings'] = moor
        # ships moored off the mole (or their absence)
        s4 = R.L(4)
        ships_at = []
        if variant == 'harbour':
            for k, (mx_, my_, L, f) in enumerate(((x0 + 700, 700, 330, -1), (x0 + 1050, 625, 250, -1),
                                                  (x0 + 1500, 590, 180, 1))[:ships]):
                sh = merchant_ship(s4, mx_, my_ + 70, L=L, f=f, sail='furled')
                ships_at.append((mx_, my_ + 70))
                moor_pt = moor[min(k + 1, len(moor) - 1)]
                ln(s4, quad(np.array(sh['mast_top']) * 0 + (mx_ - 0.45 * L * f, my_ + 70 - 0.12 * L),
                            ((mx_ + moor_pt[0]) / 2, max(my_, moor_pt[1]) + 60), moor_pt), w=1.2, a=0.8)
        else:
            for k, (px, py) in enumerate(moor):
                ln(s4, smooth((px, py + 6), (px - 40, py + 70), (px - 70, py + 110)), w=1.4, a=0.85)
            boat = smooth((x0 + 220, 905), (x0 + 250, 935), (x0 + 360, 930), (x0 + 400, 890))
            s4.occ(np.vstack([boat, boat[:1]]))
            pen(s4, boat, 2.2); wash(s4, np.vstack([boat, boat[:1]]), HULL, 0.5)
        an['ships'] = ships_at
        # foreground quay with jars and bales (harbour) / a few left jars (empty)
        s6 = R.L(6)
        q = np.array([(x0 - 40, 900), (x0 + 640, 1000), (x0 + 720, 1120), (x0 - 40, 1120)])
        s6.occ(q); pen(s6, q[:3], 2.6); wash(s6, q, LIMES, 0.55)
        wash(s6, np.array([(x0 + 640, 1000), (x0 + 720, 1120), (x0 + 600, 1120), (x0 + 560, 1000)]), UMBERW, 0.3, k=1)
        for k in range(5):
            flick(s6, seg((x0 - 40, 930 + k * 40), (x0 + 600 + k * 20, 1010 + k * 26), 3), w=1.0, a=0.35)
        njar = 7 if variant == 'harbour' else 2
        for k in range(njar):
            canaanite_jar(s6, x0 + 70 + k * 74, 1050 + (k % 2) * 18, h=150, lean=rng.uniform(-0.08, 0.08))
        if variant == 'harbour':
            for k in range(2):
                B = rect(x0 + 560 + k * 80, 990, x0 + 630 + k * 80, 1050)
                s6.occ(B); ln(s6, closed(B), w=1.8); wash(s6, B, LINEN, 0.5)
                ln(s6, seg((x0 + 560 + k * 80, 1020), (x0 + 630 + k * 80, 1020)), w=1.0, a=0.6)
        an.update(quay=(x0 + 300, 1040), city=(x0 + 650, yh - 100), focus=moor[1],
                  lights=[(x0 + 1500, 170, 200)])
        an['ground'] = lambda x: float(np.interp(x, top[:, 0], top[:, 1])) + 20
        an['fig_s'] = lambda x: float(np.interp(x, (x0, x0 + 1520), (150, 40))) / FIG_H
    elif variant == 'courtyard':
        an['night'] = 0.0
        an['tod'] = tod
        s0 = R.L(0)
        sky_ = rect(x0 - 40, -40, X1 + 40, 120)
        wash(s0, sky_, SKYW, 0.35)
        rb = _room_box(sk, R, x0, X1, top=120, fl=700, side_w=380, col=PLASTER, door_x=x0 + 1260, door_w=60,
                       door_h=230, lit=False, socle=True)
        fl = rb['fl']
        s3 = R.L(3)
        # paving
        for k in range(-8, 9):
            xb = x0 + 960 + k * 200
            xt = x0 + 960 + k * 200 * (380 / 1130.0) * 2.5
            flick(R.L(2), seg((x0 + 960 + (xb - x0 - 960) * 0.33, fl), (xb, 1100), 4), w=1.0, a=0.3)
        # a stair up the left side of the back wall to a gallery door
        st_pts = []
        for k in range(9):
            sx = x0 + 420 + k * 42
            sy = fl - k * 30
            Sb = rect(sx, sy - 30, sx + 42, fl)
            s3.occ(Sb)
            ln(s3, np.array([(sx, sy), (sx, sy - 30), (sx + 42, sy - 30)]), w=2.0)
            wash(s3, Sb, LIMES, 0.4)
            st_pts.append((sx + 21, sy - 30))
        ln(s3, seg((x0 + 420, fl), (x0 + 420 + 9 * 42, fl - 270)), w=1.4, a=0.6)
        gd = rect(x0 + 820, fl - 470, x0 + 900, fl - 290)
        s3.occ(gd); pen(s3, closed(gd), 2.2); wash(s3, gd, DARK, 0.55)
        ln(s3, seg((x0 + 380, fl - 280), (X1 - 380, fl - 280)), w=2.0)
        # store door with jars and an ingot; a niche with tablets
        s4 = R.L(4)
        for k in range(4):
            canaanite_jar(s4, x0 + 1150 + k * 45 - (90 if k > 1 else 0), fl + 20 + (k > 1) * 30, h=100)
        oxhide_ingot(s4, x0 + 1400, fl + 60, s=1.1)
        ni = rect(x0 + 1000, fl - 420, x0 + 1100, fl - 340)
        s4.occ(ni); pen(s4, closed(ni), 2.0); wash(s4, ni, UMBERW, 0.45)
        for k in range(3):
            tablet_leaf(s4, x0 + 1025 + k * 26, fl - 362, w=20, h=10, ang=math.pi / 2, page=True, col=CLAYW)
        # the well: a round stone curb in the court, a rope and pulley beam
        s5 = R.L(5)
        wx, wy = x0 + 900, 930
        top = ellpoly(wx, wy - 70, 110, 32, 30)
        side = np.vstack([arc(wx, wy - 70, 110, 32, 0, 180, 20), arc(wx, wy, 110, 32, 180, 0, 20)])
        s5.occ(side); s5.occ(top)
        pen(s5, arc(wx, wy, 110, 32, 0, 180, 20), 2.6)
        ln(s5, seg((wx - 110, wy - 70), (wx - 110, wy)), w=2.2)
        ln(s5, seg((wx + 110, wy - 70), (wx + 110, wy)), w=2.2)
        pen(s5, closed(top), 2.4)
        wash(s5, side, LIMES, 0.5)
        sk.inkfill(ellpoly(wx, wy - 70, 80, 20, 24), a=0.55)
        R.L(5)
        for k in range(4):
            flick(s5, seg((wx - 110 + k * 70, wy - 60), (wx - 100 + k * 70, wy + 25), 3), w=1.0, a=0.4)
        canaanite_jar(s5, wx + 170, wy + 10, h=90, lean=0.3)
        # sun across the right half of the court, shadow from the left wall
        s8 = R.L(8)
        shade = np.array([(x0 - 40, -40), (x0 + 380, 120), (x0 + 380, fl), (x0 + 700, fl), (x0 + 400, 1120), (x0 - 40, 1120)])
        wash(s8, shade, UMBERW, 0.3, k=7)
        wash(s8, np.array([(x0 + 700, fl), (X1 - 380, fl), (X1 + 40, 1120), (x0 + 400, 1120)]), OCHRE, 0.14, k=8)
        an.update(well=(wx, wy - 70), stair=st_pts, door_store=(x0 + 1260, fl), niche=(x0 + 1050, fl - 380),
                  focus=(wx, wy - 70), lights=[(x0 + 1200, 900, 400)], behind_layer=layer + 4)
        an['ground'] = lambda x: 960.0
        an['fig_s'] = lambda x: 300.0 / FIG_H
    else:
        raise ValueError(variant)
    return _finish(R, an)


# =================================================================== 5. Hattusa
def _lion_jamb(sk, x, y, s=1.0, f=1, a=0.95):
    """a lion forepart carved on a gate jamb, in our own simple line: a scalloped mane, a heavy muzzle, a forepaw"""
    U = lambda u, v: (x + u * s * f, y + v * s)
    mane = np.array([U(0.5 * math.cos(t) * (1 + 0.08 * math.cos(9 * t)), 0.55 * math.sin(t) * (1 + 0.08 * math.cos(9 * t)))
                     for t in np.linspace(0, 2 * math.pi, 60)])
    sk.occ(mane)
    pen(sk, closed(mane), 2.6, a)
    face = smooth(U(0.05, -0.30), U(0.38, -0.22), U(0.62, -0.02), U(0.60, 0.20), U(0.30, 0.30), U(0.05, 0.20))
    sk.occ(np.vstack([face, face[:1]]))
    pen(sk, face, 2.4, a)
    ln(sk, smooth(U(0.42, 0.06), U(0.55, 0.12), U(0.60, 0.10)), w=1.6, a=a)
    ln(sk, smooth(U(0.30, -0.12), U(0.38, -0.14)), w=2.2, a=a)
    sk.inkfill(ellpoly(*U(0.58, 0.02), 4 * s / 100, 4 * s / 100, 6), a=0.8)
    paw = smooth(U(-0.1, 0.5), U(0.1, 0.9), U(0.15, 1.25), U(0.45, 1.25), U(0.40, 1.12), U(0.25, 1.05), U(0.25, 0.7))
    pen(sk, paw, 2.4, a)
    for k in range(3):
        flick(sk, seg(U(0.25 + k * 0.07, 1.25), U(0.25 + k * 0.07, 1.17), 2), w=1.2, a=a)
    for t in np.linspace(0.3, 2 * math.pi - 0.3, 12):
        flick(sk, seg(U(0.32 * math.cos(t), 0.36 * math.sin(t)), U(0.46 * math.cos(t), 0.5 * math.sin(t)), 2), w=1.0, a=a * 0.5)
    wash(sk, mane, LIMES, 0.5, k=2)
    wash(sk, np.vstack([face, face[:1]]), STONE, 0.4, k=3)


def set_hattusa(sk, variant='gate', t0=0.0, pre=False, dur=None, layer=0, x0=0, width=1920, tod='haze', seed=501,
                ink_from=0.0, pale=False, carts=3):
    """5. Hattusa, the Hittite capital in the hills of central Anatolia.
      'gate'        the great stone gate in the city wall (lion-gate type): two huge jambs leaning together into a
                    pointed-parabolic opening, a carved lion forepart on each outer jamb, towers either side, the stone
                    glacis of the rampart, the road; hill ridges behind in haze. anchors gate (threshold), road [path],
                    lions [2], focus
      'leaving'     the same gate with carts and walkers going out along the road (the court leaving: chapter 5)
      'hall'        an empty hall: stone socle walls, wooden pillars on stone bases, doorways to BARE rooms beyond,
                    high windows letting in shafts of light. Nothing on the floor. anchors doors [3], pillars, focus
      'hall_burned' the same hall burned later: pillars charred stumps, roof gone (haze sky), soot, fallen beams"""
    R = _Run(sk, t0, pre, layer, None, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(bounds=(x0, X1, 0, 1080))
    rng = np.random.default_rng(seed)
    if variant in ('gate', 'leaving'):
        yh = 520
        _light(sk, R, x0, X1, 0, yh, tod, an)
        for k, (pts, a_, wa_) in enumerate((
                ([(x0 - 40, 470), (x0 + 300, 390), (x0 + 700, 430), (x0 + 1100, 360), (x0 + 1500, 420), (X1 + 40, 380)], 0.35, 0.12),
                ([(x0 - 40, 540), (x0 + 400, 470), (x0 + 900, 510), (x0 + 1400, 450), (X1 + 40, 520)], 0.5, 0.2))):
            ridge(R.L(1 + k), pts, col=OLIVE, wa=wa_, w=2.0 + k * 0.6, base=900, shade=0.15, a=a_)
            soft_band(R.L(1 + k), x0, X1, 380 + k * 60, 600 + k * 60, DAWNW, 0.3, n=2, amp=20, seed=k, down=False)
        cx, gy = x0 + 960, 820
        s3 = R.L(3)
        # the rampart glacis (stone-faced slope) and the wall on it
        gl = np.array([(x0 - 40, 760), (X1 + 40, 760), (X1 + 40, 960), (x0 - 40, 960)])
        wall_ = np.array([(x0 - 40, 380), (X1 + 40, 380), (X1 + 40, 760), (x0 - 40, 760)])
        pen(s3, seg((x0 - 40, 380), (X1 + 40, 380)), 2.6)
        _cyclopean(s3, wall_, size=70, seed=seed, a=0.6)
        pen(s3, seg((x0 - 40, 760), (X1 + 40, 760)), 2.2)
        s3.occ(gl)
        wash(s3, gl, LIMES, 0.4)
        for x in np.arange(x0, X1, 60):
            flick(s3, seg((x, 765), (x - 30, 955), 3), w=1.0, a=0.35)
        # towers either side
        s4 = R.L(4)
        for sg in (-1, 1):
            tx0 = cx + sg * 260
            T = rect(min(tx0, tx0 + sg * 300), 250, max(tx0, tx0 + sg * 300), gy)
            pen(s4, closed(T), 2.8)
            _cyclopean(s4, T, size=80, seed=seed + sg, a=0.7)
            for k in range(5):
                bx = min(tx0, tx0 + sg * 300) + k * 66
                Bt = rect(bx, 222, bx + 40, 252)
                s4.occ(Bt); pen(s4, closed(Bt), 2.0); wash(s4, Bt, LIMES, 0.5)
            if sg > 0:
                wash(s4, T, UMBERW, 0.18, k=5)
        # the gate: two leaning jambs forming the opening
        jw = 260
        outer = np.vstack([[(cx - jw, gy)], smooth((cx - jw, gy), (cx - jw + 10, 420), (cx - 120, 260), (cx, 240)),
                           smooth((cx, 240), (cx + 120, 260), (cx + jw - 10, 420), (cx + jw, gy)), [(cx + jw, gy)]])
        inner = np.vstack([smooth((cx - 120, gy), (cx - 118, 560), (cx - 70, 400), (cx, 360)),
                           smooth((cx, 360), (cx + 70, 400), (cx + 118, 560), (cx + 120, gy))])
        s4.occ(outer)
        pen(s4, outer, 3.2)
        wash(s4, outer, LIMES, 0.5)
        G_ = Polygon(outer).difference(Polygon(np.vstack([inner, [(cx + 120, gy + 5), (cx - 120, gy + 5)]])))
        for ring in _rings(G_):
            _cyclopean(s4, ring, size=150, seed=seed + 9, a=0.75, wa=0.2)
        s4.occ(np.vstack([inner, [(cx - 120, gy)]]))
        pen(s4, inner, 3.0)
        wash(s4, np.vstack([inner, [(cx - 120, gy)]]), DARK, 0.55, k=6)
        # beyond the opening: the road going on, hills in light
        ln(s4, smooth((cx - 60, gy), (cx - 10, 640), (cx + 10, 560)), w=1.4, a=0.5)
        wash(s4, rect(cx - 100, 540, cx + 100, gy), DAWNW, 0.35, k=7)
        lions = []
        for sg in (-1, 1):
            lx = cx + sg * 190
            _lion_jamb(R.L(5), lx, 560, s=150, f=sg)
            lions.append((lx, 560))
        # ground: the road through the gate toward us
        s6 = R.L(6)
        _ground(s6, x0, X1, 960, col=STRAW, wa=0.35, seed=seed)
        road = np.array([(cx - 120, gy), (cx + 120, gy), (cx + 520, 1120), (cx - 460, 1120)])
        s6.occ(road)
        ln(s6, seg((cx - 120, gy), (cx - 460, 1120)), w=2.0)
        ln(s6, seg((cx + 120, gy), (cx + 520, 1120)), w=2.0)
        wash(s6, road, LIMES, 0.4)
        for k in range(10):
            y = gy + 20 + k * 28
            f = (y - gy) / 300
            flick(s6, seg((cx - 110 - 340 * f, y), (cx + 110 + 400 * f, y), 4), w=1.0, a=0.3)
        path = [(cx, gy - 4), (cx + 30, 940), (cx + 60, 1100)]
        if variant == 'leaving':
            s7 = R.L(7)
            import_ = [(cx - 30, gy + 40, 0.7), (cx + 130, gy + 140, 1.0), (cx + 330, gy + 265, 1.35)]
            for k, (px, py, sc) in enumerate(import_[:carts]):
                og, ost = relief_ox(110 * sc, f=-1)
                cg, cst, wc, bb, pe = relief_cart(110 * sc, f=-1)
                put_relief(s7, (og, ost), px - 130 * sc, py, None, w=2.0 * sc ** 0.5, shadow=0.0, wa=0.5, col=UMBERW)
                put_relief(s7, (cg, cst), px, py, None, w=2.0 * sc ** 0.5, shadow=0.0, wa=0.45, col=WOOD)
                for j in range(3):
                    bx = px - 40 * sc + j * 30 * sc
                    Bb = ellpoly(bx, py - 128 * sc, 18 * sc, 12 * sc, 10)
                    s7.occ(Bb); ln(s7, closed(Bb), w=1.4); wash(s7, Bb, LINEN, 0.55)
            path = [(p[0], p[1]) for p in import_]
        an.update(gate=(cx, gy), road=path, lions=lions, focus=(cx, 520), behind_layer=layer + 6)
        an['ground'] = lambda x: gy + 60.0
        an['fig_s'] = lambda x: 150.0 / FIG_H
    elif variant in ('hall', 'hall_burned'):
        burned = variant == 'hall_burned'
        an['night'] = 0.34 if not burned else 0.0
        an['tod'] = tod
        if burned:
            _light(sk, R, x0, X1, -40, 300, tod, an)
        rb = _room_box(sk, R, x0, X1, top=160 if not burned else 330, fl=720, side_w=280, col=PLASTER, lit=False, socle=True)
        fl = rb['fl']
        s3 = R.L(3)
        doors = []
        for k, dx in enumerate((x0 + 560, x0 + 960, x0 + 1360)):
            D = rect(dx - 60, fl - 260, dx + 60, fl)
            s3.occ(D); pen(s3, closed(D), 2.4)
            ln(s3, seg((dx - 72, fl - 270), (dx + 72, fl - 270)), w=2.2)
            # a bare room beyond: its back wall and floor line, empty, lit from a high slot
            wash(s3, D, PLASTER, 0.45, k=4)
            ln(s3, seg((dx - 60, fl - 70), (dx + 60, fl - 70)), w=1.2, a=0.6)
            ln(s3, seg((dx - 60, fl - 70), (dx - 30, fl - 120)) if False else seg((dx - 60, fl), (dx - 40, fl - 70)), w=1.0, a=0.5)
            ln(s3, seg((dx + 60, fl), (dx + 40, fl - 70)), w=1.0, a=0.5)
            wash(s3, rect(dx - 60, fl - 260, dx - 20, fl), UMBERW, 0.3, k=5)
            if burned:
                _soot(s3, D, 0.4, k=8)
            doors.append((dx, fl))
        # windows high up with light shafts (unburned)
        s8 = R.L(8)
        if not burned:
            for k, wx in enumerate((x0 + 760, x0 + 1160)):
                Wd = rect(wx - 34, 200, wx + 34, 250)
                R.L(3).occ(Wd)
                ln(R.L(3), closed(Wd), w=2.0)
                wash(R.L(3), Wd, CREAMW, 0.5, k=6)
                shaft = np.array([(wx - 34, 250), (wx + 34, 250), (wx + 260, 1000), (wx + 120, 1000)])
                s8.glow(shaft, a=0.7)
                s8.glow(np.array([(wx + 100, 990), (wx + 280, 990), (wx + 290, 1040), (wx + 90, 1040)]), a=0.8)
                an['lights'] = an.get('lights', []) + [(wx + 190, 1000, 140)]
                wash(s8, np.array([(wx + 120, 1000), (wx + 260, 1000), (wx + 270, 1030), (wx + 100, 1030)]), OCHRE, 0.25, k=10 + k)
        # pillars on stone bases, two rows in perspective
        s4 = R.L(4)
        pillars = []
        for row, (yb, hgt, w_) in enumerate(((800, 600, 30), (1000, 900, 44))):
            for i in range(4):
                px = x0 + 960 + (i - 1.5) * (380 if row == 0 else 640)
                base = rect(px - w_ * 1.5, yb - 24, px + w_ * 1.5, yb)
                s4.occ(base); pen(s4, closed(base), 2.2); wash(s4, base, LIMES, 0.5)
                pillars.append((px, yb))
                if not burned:
                    P = rect(px - w_, yb - hgt, px + w_, yb - 24)
                    s4.occ(P); pen(s4, closed(P), 2.4); wash(s4, P, WOOD, 0.5)
                    wash(s4, rect(px + w_ * 0.2, yb - hgt, px + w_, yb - 24), UMBERW, 0.25, k=1)
                else:
                    ht = rng.uniform(60, 160) * (1 + row)
                    P = np.array([(px - w_, yb - 24), (px - w_, yb - 24 - ht), (px - w_ * 0.2, yb - 24 - ht - 30),
                                  (px + w_ * 0.5, yb - 24 - ht + 10), (px + w_, yb - 24 - ht * 0.7), (px + w_, yb - 24)])
                    s4.occ(P); pen(s4, closed(P), 2.4); wash(s4, P, CHAR, 0.75)
        if not burned:
            s7 = R.L(7)
            for k in range(3):
                flick(s7, seg((x0 - 40, 40 + k * 20), (X1 + 40, 40 + k * 20), 4), w=2.0, a=0.6)
            wash(s7, rect(x0 - 40, -40, X1 + 40, 100), WOOD, 0.4)
        else:
            s7 = R.L(7)
            _soot(s7, rb['back'], 0.55)
            _soot(s7, rb['left'], 0.45, k=8)
            _soot(s7, rb['right'], 0.45, k=10)
            for p, q, w_ in (((x0 + 150, 760), (x0 + 820, 1050), 28), ((x0 + 1000, 1090), (x0 + 1750, 820), 26),
                             ((x0 + 640, 880), (x0 + 1100, 940), 18)):
                _beam(s7, p, q, w=w_)
            for k in range(30):
                xx, yy = rng.uniform(x0, X1), rng.uniform(fl + 20, 1070)
                Rr = ellpoly(xx, yy, rng.uniform(6, 18), rng.uniform(3, 8), 8)
                s7.occ(Rr); ln(s7, closed(Rr), w=1.0); wash(s7, Rr, CHAR if k % 3 else LIMES, 0.5)
            _smoke_column(s7, x0 + 1300, fl - 200, h=500, w0=22, a=0.2, seed=seed)
        an.update(doors=doors, pillars=pillars, focus=doors[1], behind_layer=layer + 3)
        an.setdefault('lights', [])
        an['ground'] = lambda x: 900.0
        an['fig_s'] = lambda x: 250.0 / FIG_H
    else:
        raise ValueError(variant)
    return _finish(R, an)


# =================================================================== 6. the palace storeroom
def set_storeroom_ba(sk, variant='wide', t0=0.0, pre=False, dur=None, layer=0, x0=0, width=1920, tod='day', seed=601,
                     ink_from=0.0, pale=False, state='kept'):
    """6. A palace storeroom (chapters 1 and 6): rows of tall jars (pithoi, taller than a man) along a long room,
    a doorway with daylight at the far end, and a scribe's corner.
      'wide'    the long room in perspective, three ranks of pithoi each side, a lamp niche, the door at the end.
                anchors jars [(x, y top)], door, aisle [path down the middle], focus
      'scribe'  the scribe's corner: a bench with tablets drying on a board, a basket of tablets, a stylus, a lamp in
                a niche, two pithoi beside. anchors seat (where a scribe sits), board, basket, lamp, focus
    state: 'kept' | 'empty' (chapter 6: the jars stand empty and some are broken; the board holds blank clay)."""
    R = _Run(sk, t0, pre, layer, None, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(bounds=(x0, X1, 0, 1080), night=0.18, tod=tod)
    rng = np.random.default_rng(seed)
    empty = state == 'empty'
    if variant == 'wide':
        rb = _room_box(sk, R, x0, X1, top=330, fl=560, side_w=780, col=PLASTER, door_x=x0 + 960, door_w=60, door_h=160)
        fl = rb['fl']
        jars = []
        for depth in range(4):
            f = depth / 3.0
            y = 1020 - f * 400
            sc = 1.0 - f * 0.7
            for sg in (-1, 1):
                for j in range(2):
                    x = x0 + 960 + sg * (300 + j * 300) * sc + sg * 60 * sc
                    lay = R.L(6 - depth if depth < 3 else 3)
                    pithos(lay, x, y, h=420 * sc, broken=empty and (depth + j) % 3 == 1)
                    jars.append((x, y - 420 * sc))
        ln(R.L(7), closed(rect(x0 + 300, 250, x0 + 380, 330)), w=1.6)
        R.L(8).glow(ellpoly(x0 + 960, fl - 80, 150, 120, 24), a=0.7)
        an.update(jars=jars, door=rb['door'], aisle=[(x0 + 960, 1080), (x0 + 960, fl + 20)], focus=rb['door'],
                  lights=[(x0 + 960, fl - 80, 150)])
        an['ground'] = lambda x: 1000.0
        an['fig_s'] = lambda x: 360.0 / FIG_H
        an['fig_s_at'] = lambda y: (360.0 * (y - 520) / 480) / FIG_H
    elif variant == 'scribe':
        rb = _room_box(sk, R, x0, X1, top=60, fl=700, side_w=200, col=PLASTER, door_x=None)
        fl = rb['fl']
        s3 = R.L(3)
        ni = np.vstack([[(x0 + 560, fl - 380)], arc(x0 + 620, fl - 440, 60, 60, 180, 360, 14), [(x0 + 680, fl - 380)]])
        s3.occ(np.vstack([ni, ni[:1]])); pen(s3, closed(ni), 2.2); wash(s3, np.vstack([ni, ni[:1]]), UMBERW, 0.45)
        lamp = smooth((x0 + 590, fl - 382), (x0 + 600, fl - 396), (x0 + 640, fl - 396), (x0 + 652, fl - 388), (x0 + 640, fl - 382))
        ln(s3, lamp, w=1.8)
        fl_ = smooth((x0 + 646, fl - 392), (x0 + 652, fl - 420), (x0 + 658, fl - 392))
        ln(s3, fl_, w=1.4)
        wash(s3, np.vstack([fl_, fl_[:1]]), OCHRE, 0.7)
        R.L(8).glow(ellpoly(x0 + 650, fl - 410, 260, 220, 24), a=0.8)
        # bench and board with tablets drying
        s4 = R.L(4)
        bench = rect(x0 + 300, fl + 40, x0 + 1300, fl + 140)
        btop = np.array([(x0 + 300, fl + 40), (x0 + 1300, fl + 40), (x0 + 1330, fl + 10), (x0 + 330, fl + 10)])
        for P in (bench, btop):
            s4.occ(P)
        pen(s4, closed(bench), 2.4); ln(s4, btop[1:], w=1.6)
        wash(s4, bench, CLAYW, 0.4); wash(s4, btop, PLASTER, 0.4, k=1)
        board = np.array([(x0 + 700, fl + 30), (x0 + 1200, fl + 30), (x0 + 1220, fl + 8), (x0 + 720, fl + 8)])
        s4.occ(board); ln(s4, closed(board), w=1.8); wash(s4, board, WOOD, 0.55)
        for i in range(6):
            tablet_leaf(s4, x0 + 760 + i * 74, fl + 18, w=58, h=8, ang=0.0, lines=0 if empty else 2)
        tablet_basket(R.L(5), x0 + 460, fl + 40, w=200, h=100, seed=seed)
        ln(R.L(5), seg((x0 + 1240, fl + 30), (x0 + 1330, fl - 10)), w=3.2)        # stylus
        # a reed mat where the scribe sits, and the pithoi beside
        s6 = R.L(6)
        mat = np.array([(x0 + 600, 900), (x0 + 1260, 900), (x0 + 1340, 1000), (x0 + 520, 1000)])
        s6.occ(mat); ln(s6, closed(mat), w=1.8); wash(s6, mat, STRAW, 0.55)
        for k in range(8):
            flick(s6, seg((x0 + 600 + k * 82, 900), (x0 + 520 + k * 102, 1000), 3), w=0.9, a=0.5)
        pithos(R.L(6), X1 - 380, 1040, h=620, broken=empty)
        pithos(R.L(5), X1 - 140, 940, h=520)
        an.update(seat=(x0 + 930, 960), board=(x0 + 960, fl + 20), basket=(x0 + 460, fl - 60),
                  lamp=(x0 + 650, fl - 410), focus=(x0 + 960, fl + 20), lights=[(x0 + 650, fl - 410, 260)])
        an['ground'] = lambda x: 960.0
        an['fig_s'] = lambda x: 420.0 / FIG_H
    else:
        raise ValueError(variant)
    return _finish(R, an)


# =================================================================== 7. Ashkelon: the house as an excavation plan
def set_ashkelon(sk, variant='plan', t0=0.0, pre=False, dur=None, layer=0, x0=0, width=1920, tod='day', seed=701,
                 ink_from=0.0, pale=False, label_slots=True):
    """7. An early Iron Age house at Ashkelon drawn as an excavation plan (top view): grid squares lettered and
    numbered, stone walls as hatched double lines, a courtyard with a hearth and an oven, doorways, a scale bar and a
    north arrow; under the floor of one room FOUR SMALL MARKS (dotted ovals, no bodies) with leader lines to empty
    label slots.
      'plan'   the whole house on its grid. anchors marks [4 (x, y)], slots [4 (x0, y0, x1, y1)] for labels, room
               (centre of the room with the marks), title (x, y) a slot for a caption, focus
      'marks'  pushed in on that room: the four marks large, slots beside them"""
    R = _Run(sk, t0, pre, layer, None, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(bounds=(x0, X1, 0, 1080), night=0.0, tod=tod)
    tr = _T() if variant == 'plan' else _T(2.0, -1500 * 2.0 + 960, -735 * 2.0 + 540)
    s0 = R.L(0)
    wash(s0, rect(x0 - 40, -40, X1 + 40, 1120), CREAMW, 0.4)
    # grid
    g = R.L(1)
    gx0, gy0, step = 360, 150, 200
    for i in range(8):
        dashed(g, tr(seg((gx0 + i * step, gy0), (gx0 + i * step, gy0 + 4 * step))), dash=10, gap=8, w=tr.w(1.0), a=0.4, dur=0.2)
    for j in range(5):
        dashed(g, tr(seg((gx0, gy0 + j * step), (gx0 + 7 * step, gy0 + j * step))), dash=10, gap=8, w=tr.w(1.0), a=0.4, dur=0.2)
    for i in range(7):
        p = tr((gx0 + (i + 0.5) * step, gy0 - 26))
        g.text('ABCDEFG'[i], float(p[0]), float(p[1]), size=26 * tr.s ** 0.7, font='serif', a=0.6, dur=0.15)
    for j in range(4):
        p = tr((gx0 - 30, gy0 + (j + 0.5) * step))
        g.text(str(j + 1), float(p[0]), float(p[1]), size=26 * tr.s ** 0.7, font='serif', a=0.6, dur=0.15)
    # walls: the house outline and rooms (double lines with stone hatching)
    s2 = R.L(2)
    T_ = 34

    def wall(a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = (b - a) / np.hypot(*(b - a))
        n = np.array([-d[1], d[0]]) * T_ / 2
        P = np.array([a + n, b + n, b - n, a - n])
        Pt = tr(P)
        s2.occ(Pt)
        pen(s2, tr(seg(a + n, b + n)), tr.w(2.4), 0.95)
        pen(s2, tr(seg(a - n, b - n)), tr.w(2.4), 0.95)
        L = np.hypot(*(b - a))
        for k in range(int(L / 28)):
            c = a + d * (k + 0.5) * 28
            Q = ellpoly(c[0], c[1], 11, 9, 7)
            flick(s2, tr(closed(Q)), w=tr.w(1.0), a=0.55)
        wash(s2, Pt, LIMES, 0.5)
    X0, Y0, XE, YE = 520, 260, 1700, 900
    segs = [((X0, Y0), (XE, Y0)), ((XE, Y0), (XE, YE)), ((X0, YE), (X0 + 380, YE)), ((X0 + 520, YE), (XE, YE)),
            ((X0, Y0), (X0, YE)),
            ((X0 + 440, Y0), (X0 + 440, Y0 + 260)), ((X0 + 440, Y0 + 380), (X0 + 440, YE)),
            ((X0 + 440, Y0 + 330), (X0 + 440, Y0 + 330)),
            ((X0 + 800, Y0), (X0 + 800, Y0 + 270)), ((X0 + 800, Y0 + 270), (XE - 220, Y0 + 270)),
            ((XE - 100, Y0 + 270), (XE, Y0 + 270))]
    for a, b in segs:
        if a != b:
            wall(a, b)
    # courtyard: hearth and oven, a floor of beaten earth (stipple)
    s3 = R.L(3)
    hc = (X0 + 220, Y0 + 470)
    ln(s3, tr(closed(ellpoly(*hc, 60, 60, 24))), w=tr.w(1.8))
    hatch(s3, tr(ellpoly(*hc, 56, 56, 20)), ang=45, sp=tr.w(10), w=tr.w(0.9), a=0.5, total=0.3)
    ov = (X0 + 300, Y0 + 150)
    ln(s3, tr(closed(ellpoly(*ov, 48, 48, 20))), w=tr.w(1.8))
    ln(s3, tr(closed(ellpoly(*ov, 32, 32, 16))), w=tr.w(1.2))
    rng = np.random.default_rng(seed)
    for _ in range(160):
        x, y = rng.uniform(X0 + 30, XE - 30), rng.uniform(Y0 + 30, YE - 30)
        sk.inkfill(tr(ellpoly(x, y, 1.6, 1.6, 5)), a=0.35, dur=0.02)
    # the room with the marks (east room, lower right)
    s4 = R.L(4)
    marks = []
    room_c = (X0 + 820 + 180, Y0 + 470)
    for k, (dx, dy, ang) in enumerate(((-150, -60, 0.2), (-30, 40, -0.3), (90, -40, 0.1), (190, 70, 0.5))):
        c = (room_c[0] + dx, room_c[1] + dy)
        Q = rot(ellpoly(0, 0, 26, 15, 18), (0, 0), ang) + c
        dashed(s4, tr(closed(Q)), dash=6, gap=5, w=tr.w(1.8), a=0.95, dur=0.3)
        wash(s4, tr(Q), UMBERW, 0.3)
        marks.append(tuple(tr(c)))
    # floor line section mark and a label 'floor'
    ln(s4, tr(seg((X0 + 820, Y0 + 330), (XE - 40, Y0 + 330))), w=tr.w(1.2), a=0.5)
    # leader lines and label slots
    slots = []
    if label_slots:
        for k, m in enumerate(marks):
            wpt = np.array(m)
            sx0 = tr((XE + 60, 0))[0] if variant == 'plan' else wpt[0] + 160
            sy0 = (tr((0, Y0 + 300 + k * 110))[1] if variant == 'plan' else wpt[1] - 60 + (k % 2) * 30)
            if variant == 'plan':
                box = (float(sx0), float(sy0), float(sx0 + 150), float(sy0 + 56))
                dashed(s4, np.array([wpt + (20 * tr.s, 0), (box[0], (box[1] + box[3]) / 2)]), dash=8, gap=6, w=1.2,
                       a=0.6, dur=0.2)
            else:
                up = k % 2 == 1
                by = wpt[1] - 150 if up else wpt[1] + 90
                box = (float(wpt[0] - 100), float(by), float(wpt[0] + 100), float(by + 60))
                dashed(s4, np.array([wpt + (0, -40 if up else 40), (wpt[0], box[3] if up else box[1])]), dash=8, gap=6,
                       w=1.4, a=0.6, dur=0.2)
            ln(s4, closed(rect(*box)), w=1.4, a=0.7)
            slots.append(box)
    # scale bar, north arrow, title slot
    s5 = R.L(5)
    if variant == 'plan':
        bx, by = x0 + 360, 1000
        for k in range(4):
            Bk = rect(bx + k * 100, by, bx + (k + 1) * 100, by + 14)
            ln(s5, closed(Bk), w=1.6)
            if k % 2 == 0:
                sk.inkfill(Bk, a=0.8)
        for k, lab in enumerate(('0', '1', '2', '3', '4 m')):
            s5.text(lab, bx + k * 100, by + 38, size=24, font='serif', a=0.8, dur=0.1)
        nx, ny = X1 - 180, 960
        ln(s5, seg((nx, ny + 60), (nx, ny - 60)), w=2.2)
        sk.inkfill(np.array([(nx, ny - 70), (nx - 14, ny - 30), (nx + 14, ny - 30)]), a=0.9)
        s5.text('N', nx, ny - 100, size=34, font='serif', dur=0.1)
        ln(s5, closed(rect(x0 + 900, 970, x0 + 1500, 1050)), w=1.4, a=0.6)
    an.update(marks=marks, slots=slots, room=tuple(tr(room_c)), title=(x0 + 1200, 1010), focus=tuple(tr(room_c)),
              cam_marks=(2.0, 1500.0, 735.0))
    an['ground'] = lambda x: 1080.0
    an['fig_s'] = lambda x: 0.0
    an['scale_px_per_m'] = 100.0 * tr.s
    return _finish(R, an)


# =================================================================== 8. the Uluburun wreck
def set_wreck(sk, variant='cutaway', t0=0.0, pre=False, dur=None, layer=0, x0=0, width=1920, tod='day', seed=801,
              ink_from=0.0, pale=False):
    """8. The Uluburun ship (sunk off southern Turkey, about 1320 BCE).
      'cutaway'  the merchant ship afloat on a calm sea, its side cut away below the waterline so the HOLD shows: rows
                 of oxhide copper ingots stacked in courses, tin ingots (smaller, darker) at one end, Canaanite jars
                 in rows, two big pithoi amidships, glass ingots in a basket. anchors copper, tin, jars, pithoi, glass,
                 ship, mast_top, waterline, labels [(name, x, y)] for cargo tags
      'seabed'   the same ship on the seabed, 45-60 m down: the calm sea surface far above with light, a rocky
                 slope, the hull timbers mostly gone, ingot rows still in courses down the slope, jars spilled.
                 anchors copper, jars, pithoi, ship, surface, labels"""
    R = _Run(sk, t0, pre, layer, None, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(bounds=(x0, X1, 0, 1080), night=0.0, tod=tod)
    rng = np.random.default_rng(seed)
    if variant == 'cutaway':
        yw = 450
        _light(sk, R, x0, X1, 0, yw, tod, an)
        ridge(R.L(1), [(x0 - 40, 435), (x0 + 200, 400), (x0 + 450, 420), (x0 + 700, 442)], col=OLIVE, wa=0.2, w=2.0,
              base=yw + 2, shade=0.1, a=0.45)
        s2 = R.L(2)
        pen(s2, seg((x0 - 40, yw), (X1 + 40, yw)), 2.4, 0.8)
        under = rect(x0 - 40, yw, X1 + 40, 1120)
        wash(s2, under, SEA, 0.32)
        soft_band(s2, x0, X1, yw, 1100, WATER, 0.35, n=4, amp=10, seed=3, down=False)
        for y in np.arange(yw + 14, yw + 80, 12):
            for _ in range(5):
                x = rng.uniform(x0, X1)
                flick(s2, seg((x, y), (x + rng.uniform(30, 80), y), 2), w=1.0, a=0.35)
        cx = x0 + 960
        L = 1500
        ys = yw + 0.045 * L                  # the ship sits down in the water
        s4 = R.L(4)
        sh = merchant_ship(s4, cx, ys, L=L, f=1, sail='set', wa=0.45)
        U = lambda u, v: (cx + u * L, ys + v * L)
        hold = np.vstack([smooth(U(-0.37, -0.106), U(0.0, -0.082), U(0.37, -0.106)),
                          smooth(U(0.37, -0.07), U(0.27, 0.025), U(0.0, 0.058), U(-0.27, 0.025), U(-0.37, -0.07))])
        s5 = R.L(5)
        s5.occ(hold)
        pen(s5, closed(hold), 2.6)
        wash(s5, hold, WOOD, 0.35)
        wash(s5, hold, UMBERW, 0.2, k=1)
        for k in range(9):                 # ribs
            u = -0.30 + k * 0.075
            ln(s5, seg(U(u, -0.085), U(u * 0.9, 0.045)), w=1.4, a=0.4)
        labels = []
        s6 = R.L(6)
        cy = ys + 0.03 * L                 # cargo floor
        for row in range(6):               # copper oxhide ingots in courses, seen from the side
            for i in range(6):
                ix = cx - 0.13 * L + i * 0.05 * L + (row % 2) * 0.025 * L
                oxhide_ingot(s6, ix, cy - row * 22, s=1.1, squash=0.32)
        labels.append(('copper', cx, cy - 150))
        for i in range(6):                 # tin ingots: smaller, darker, aft
            P = rect(cx - 0.235 * L + (i % 3) * 44, cy - 18 - (i // 3) * 20, cx - 0.235 * L + (i % 3) * 44 + 38, cy - (i // 3) * 20)
            s6.occ(P); ln(s6, closed(P), w=1.3); wash(s6, P, IRONW, 0.6)
        labels.append(('tin', cx - 0.205 * L, cy - 50))
        for k, px in enumerate((cx + 0.16 * L, cx + 0.215 * L)):
            pithos(s6, px, cy + 8, h=165, bands=2)
        labels.append(('pithoi', cx + 0.19 * L, cy - 120))
        for k in range(9):
            canaanite_jar(s6, cx + 0.265 * L + (k % 3) * 34, cy + 2 - (k // 3) * 46, h=86, lean=0.3)
        for k in range(4):
            canaanite_jar(s6, cx - 0.33 * L + 10 + k * 32, cy - 6, h=80, lean=-0.25)
        labels.append(('jars', cx + 0.30 * L, cy - 80))
        gb = rect(cx - 0.165 * L - 40, cy - 34, cx - 0.165 * L + 40, cy)
        s6.occ(gb); ln(s6, closed(gb), w=1.4); wash(s6, gb, STRAW, 0.5)
        for k in range(4):
            G = ellpoly(cx - 0.165 * L - 30 + k * 20, cy - 40, 10, 7, 10)
            s6.occ(G); ln(s6, closed(G), w=1.1); wash(s6, G, VERD, 0.55)
        labels.append(('glass', cx - 0.165 * L, cy - 60))
        wash(R.L(8), rect(x0 - 40, yw, X1 + 40, 1120), SEA, 0.22, k=3)      # the water over the hull below the line
        ln(R.L(8), seg((cx - 0.5 * L, yw), (cx + 0.5 * L, yw)), w=1.6, a=0.6)
        an.update(copper=(cx, cy - 30), tin=(cx - 0.205 * L, cy - 14), pithoi=(cx + 0.19 * L, cy - 60),
                  jars=(cx + 0.30 * L, cy - 20), glass=(cx - 0.165 * L, cy - 20), ship=(cx, yw), mast_top=sh['mast_top'],
                  waterline=yw, labels=labels, focus=(cx, cy))
        an['ground'] = lambda x: float(sh['deck_y'])
        an['fig_s'] = lambda x: 120.0 / FIG_H
    elif variant == 'seabed':
        an['night'] = 0.0
        s0 = R.L(0)
        bg = rect(x0 - 40, -40, X1 + 40, 1120)
        wash(s0, bg, SEA, 0.35)
        soft_band(s0, x0, X1, 0, 1100, WATER, 0.6, n=5, amp=12, seed=5, down=False)
        sy = 70
        ln(s0, wave(x0 - 40, X1 + 40, sy, 4, 160), w=1.6, a=0.6)
        ln(s0, wave(x0 - 40, X1 + 40, sy + 12, 3, 120, 1.0), w=1.0, a=0.35)
        wash(s0, rect(x0 - 40, -40, X1 + 40, sy), CREAMW, 0.5, k=6)
        s1 = R.L(1)
        for k in range(5):                  # light from the surface, soft rays
            x = x0 + 200 + k * 380
            ray = np.array([(x, sy), (x + 90, sy), (x + 380, 1000), (x + 200, 1000)])
            wash(s1, ray, CREAMW, 0.0)
            ln(s1, seg((x + 40, sy + 20), (x + 260, 700)), w=1.0, a=0.18)
        # the slope
        s2 = R.L(2)
        slope = smooth((x0 - 40, 560), (x0 + 400, 620), (x0 + 900, 720), (x0 + 1400, 850), (X1 + 40, 960))
        Sp = np.vstack([slope, [(X1 + 40, 1120), (x0 - 40, 1120)]])
        s2.occ(Sp)
        pen(s2, slope, 2.6)
        wash(s2, Sp, STRAW, 0.45)
        wash(s2, Sp, WATER, 0.25, k=1)
        sl = lambda x: float(np.interp(x, slope[:, 0], slope[:, 1]))
        for k in range(14):
            x = rng.uniform(x0, X1)
            r = rng.uniform(20, 70)
            Rk = np.vstack([arc(x, sl(x) + 10, r, r * 0.55, 180, 360, 12)])
            s2.occ(np.vstack([Rk, Rk[:1]]))
            ln(s2, Rk, w=1.8, a=0.85)
            wash(s2, np.vstack([Rk, Rk[:1]]), LIMES, 0.45, k=2)
        for _ in range(140):
            x = rng.uniform(x0, X1)
            y = rng.uniform(sl(x) + 10, 1080)
            sk.inkfill(ellpoly(x, y, 1.6, 1.2, 5), a=0.4, dur=0.02)
        # what is left of the hull: a few timbers, the keel line
        s3 = R.L(3)
        kx0, kx1 = x0 + 560, x0 + 1420
        keel = np.stack([np.linspace(kx0, kx1, 20), [sl(x) + 40 for x in np.linspace(kx0, kx1, 20)]], 1)
        pen(s3, keel, 3.0)
        for k in range(8):
            x = kx0 + 40 + k * 105
            ln(s3, smooth((x, sl(x) + 40), (x - 20, sl(x) - 20), (x - 10, sl(x) - 60)), w=2.2, a=0.85)
        # ingots in courses, still in rows down the slope
        s4 = R.L(4)
        for row in range(4):           # laid flat in rows on the slope, as they were found
            for i in range(7):
                ix = kx0 + 150 + i * 84 + (row % 2) * 40
                iy = sl(ix) + 18 + row * 24
                oxhide_ingot(s4, ix, iy, s=0.6, ang=0.22, squash=0.55, verd=0.22)
        # jars spilled downslope, pithoi
        s5 = R.L(5)
        for k in range(10):
            jx = kx1 - 60 + k * 50 + rng.uniform(-10, 10)
            canaanite_jar(s5, jx, sl(jx) + 26 + rng.uniform(0, 30), h=70, lean=rng.uniform(1.2, 1.9))
        for k in range(4):
            jx = kx0 - 120 + k * 46
            canaanite_jar(s5, jx, sl(jx) + 30, h=66, lean=rng.uniform(-1.8, -1.2))
        pithos(s5, kx0 + 760, sl(kx0 + 760) + 30, h=130, bands=2)
        P2 = pithos(s5, kx0 + 40, sl(kx0 + 40) + 34, h=120, bands=2, broken=True)
        labels = [('copper', kx0 + 420, sl(kx0 + 420) - 90), ('jars', kx1 + 140, sl(kx1 + 140) - 40),
                  ('pithoi', kx0 + 760, sl(kx0 + 760) - 140)]
        an.update(copper=(kx0 + 420, sl(kx0 + 420)), jars=(kx1 + 140, sl(kx1 + 140)), pithoi=(kx0 + 760, sl(kx0 + 760)),
                  ship=((kx0 + kx1) / 2, sl((kx0 + kx1) / 2)), surface=sy, labels=labels,
                  focus=(kx0 + 420, sl(kx0 + 420)))
        an['ground'] = sl
        an['fig_s'] = lambda x: 120.0 / FIG_H
    else:
        raise ValueError(variant)
    return _finish(R, an)


IRONW = (112, 110, 108)


# =================================================================== 9. neutral grounds
GROUND_COL = {'paper': None, 'stone': SAND, 'earth': (176, 142, 100), 'straw': STRAW, 'clay': CLAYW}


def set_ground(sk, variant='paper', t0=0.0, pre=True, dur=None, layer=0, x0=0, width=1920, tod='day', seed=901,
               ink_from=0.0, pale=False, strength=1.0, margin=0):
    """9. Neutral grounds under objects, tags and maps (calm: low contrast, nothing in the middle).
      'paper'  the bare cream paper with a faint deckle frame
      'stone'  chapter 3: wall stone (faint sandstone courses)        'earth'  chapter 4: cracked earth (polygon cracks)
      'straw'  chapter 5: pale straw (fine fibres, a dry wash)        'clay'   chapter 6: smooth clay (finger smears)
    strength scales the texture; margin > 0 leaves a clean border of that many px. pre=True by default (grounds are
    usually just there). anchors focus (centre), safe (x0, y0, x1, y1) the calm area for content"""
    R = _Run(sk, t0, pre, layer, None, dur, seed=seed, pale=pale, ink_from=ink_from)
    X1 = x0 + width
    an = dict(bounds=(x0, X1, 0, 1080), night=0.0, tod=tod)
    rng = np.random.default_rng(seed)
    m = margin
    A = rect(x0 + m - (40 if not m else 0), m - (40 if not m else 0), X1 - m + (40 if not m else 0), 1080 - m + (40 if not m else 0))
    s0 = R.L(0)
    k = strength
    if variant == 'paper':
        ln(s0, closed(rect(x0 + 40, 40, X1 - 40, 1040)), w=1.0, a=0.18 * k, wob=1.5)
        wash(s0, A, CREAMW, 0.3 * k)
        soft_band(s0, x0, X1, 900, 1100, OCHRE, 0.08 * k, n=2, amp=20, seed=seed)
    elif variant == 'stone':
        wash(s0, A, SAND, 0.38 * k)
        y = 0
        while y < 1080:
            ln(s0, seg((x0 - 40, y), (X1 + 40, y)), w=1.2, a=0.22 * k, wob=1.0)
            x = x0 + rng.uniform(0, 300)
            while x < X1:
                flick(s0, seg((x, y + 2), (x, y + 178), 3), w=1.0, a=0.2 * k)
                x += rng.uniform(260, 480)
            y += 180
        for _ in range(30):
            cx, cy = rng.uniform(x0, X1), rng.uniform(0, 1080)
            wash(s0, wobbly(ellpoly(cx, cy, rng.uniform(20, 60), rng.uniform(10, 26), 9), 5, rng, 8), SANDD, 0.12 * k, k=2)
    elif variant == 'earth':
        wash(s0, A, GROUND_COL['earth'], 0.4 * k)
        gx, gy_ = np.meshgrid(np.arange(x0 - 100, X1 + 200, 200.0), np.arange(-100, 1280, 180.0))
        pts = np.stack([gx.ravel(), gy_.ravel()], 1) + rng.uniform(-70, 70, (gx.size, 2))
        from scipy.spatial import Voronoi
        vor = Voronoi(pts)
        for (a_, b_) in vor.ridge_vertices:
            if a_ < 0 or b_ < 0:
                continue
            p, q = vor.vertices[a_], vor.vertices[b_]
            if not (x0 - 50 < p[0] < X1 + 50 and -50 < p[1] < 1130):
                continue
            P = seg(p, q)
            ln(s0, P, w=1.6, a=0.32 * k, wob=1.2, adv=0.2)
            wash(s0, strip(P, 8), UMBERW, 0.1 * k, k=1)
    elif variant == 'straw':
        wash(s0, A, STRAW, 0.42 * k)
        for _ in range(220):
            x, y = rng.uniform(x0, X1), rng.uniform(0, 1080)
            ang = rng.normal(-0.15, 0.25)
            L = rng.uniform(30, 90)
            flick(s0, seg((x, y), (x + math.cos(ang) * L, y + math.sin(ang) * L), 3), w=0.9, a=0.18 * k)
        soft_band(s0, x0, X1, 0, 300, OCHRE, 0.1 * k, n=2, amp=30, seed=seed, down=True)
    elif variant == 'clay':
        wash(s0, A, CLAYW, 0.45 * k)
        for _ in range(26):
            cx, cy = rng.uniform(x0, X1), rng.uniform(0, 1080)
            r = rng.uniform(40, 120)
            a0 = rng.uniform(0, 360)
            for j in range(3):
                flick(s0, arc(cx, cy, r + j * 7, r * 0.5 + j * 4, a0, a0 + 70, 8), w=1.0, a=0.14 * k)
            wash(s0, wobbly(ellpoly(cx, cy, r, r * 0.45, 10), 6, rng, 10), CLAYF, 0.06 * k, k=2)
    else:
        raise ValueError(variant)
    an.update(focus=(x0 + width / 2, 540), safe=(x0 + 160, 120, X1 - 160, 960))
    an['ground'] = lambda x: 1080.0
    an['fig_s'] = lambda x: 1.0
    return _finish(R, an)
