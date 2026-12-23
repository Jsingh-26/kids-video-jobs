"""Lost Worlds, film 1 (Pompeii): the cast (plan 5b, F1-F8). A small, clean rig for SMALL figures: every figure is
built from tapered limb capsules and garment shapes, unioned (shapely) into ONE smooth outline, so it can be drawn as
a washed figure seen from behind, a solid ink silhouette, an EMPTY outline, a white cast outline or pale marks in the
dark. No figure here ever has a face: named people (the boy, his mother, the admiral, Pomponianus) are seen from
BEHIND or as side silhouettes, small, at a distance. Arms bend naturally: the elbow is never a stiff right angle (a
raised upper arm cannot carry a hanging forearm; see _safe_bend).

    F = figure(who='townsman', pose='stand', view='side', phase=0.0, **kw)      build (no drawing yet)
    put(sk, F, x, y, s=1.0, f=1, mode='wash', layer=None, a=1.0)               draw: feet at (x, y), facing +x*f
    anchor(F, name, x, y, s=1.0, f=1)                                           a named point in the frame

  height at s=1: an adult 300 px sole to crown (the boy 285, a child 190, the admiral 300 but broad).
  view   'side' (profile silhouette, facing +x) | 'back' (seen from behind: the figure faces INTO the picture)
  mode   'wash' (cloth and skin washes, ink outline: daylight, named people from behind) | 'sil' (solid ink
         silhouette) | 'line' (empty outline: those the surge reached) | 'dotted' (dotted outline: memory, the
         'mule that is not there') | 'cast' (white outline filled pale: the plaster casts, on ash) | 'pale' (pale ink
         outline: marks in the Darkness) | 'grey' (an ash-grey shaded figure: the count card; col= to change)
  who    'boy' (Pliny the Younger, 17: slight, short tunic, a scroll) | 'mother' (veiled, long dress) | 'admiral'
         (Pliny the Elder: heavy, cloaked; pillow=True ties a pillow on his head) | 'pomponianus' (stiff, slighter) |
         'sailor' | 'townsman' | 'townswoman' | 'child' | 'old' | 'servant' | 'toga' | 'friend' (arms spread) |
         'runner' | 'baker' | 'porter' | 'fuller' | 'worker' | 'visitor' (modern) | 'titus' (seated, canopy is a set)
  pose   side: 'stand' 'walk' 'run' 'point' 'look_up' 'gesture' 'carry' 'shoulder_jar' 'hold_overhead' 'seated'
         'seated_write' 'seated_read' 'kneel' 'recline' 'lie' 'push' 'lead' 'climb' 'tread' 'ladle' 'lean' 'raise_cup'
         'steer' 'knock' 'arms_spread' 'sit_ground' 'raise_hands' 'peel' 'listen' 'climb_out' 'pass_up' 'shield_head' 'cover_head'
         'stand_still' (the outlines upright in mid-stride: use 'walk' with mode='line')
         back: 'stand' 'point' 'walk' 'seated' 'seated_write' 'climb' 'gesture' 'raise_hands' 'hand_out' 'push'
               'rail' (hands on a parapet/rail) 'turn' (half turned, an open hand toward one side)
  phase  walk/run cycle 0..1;  props: held=('scroll'|'tablet'|'lamp'|'torch'|'bundle'|'cushion'|'pan'|'cup'|'jar'|
         'peel'|'basket'|'keys'|None) in the near hand; pillow=True (a pillow tied on with a linen strip)

Groups: child_on_shoulders(sk, x, y, s, f, mode), hand_in_hand(sk, x, y, s, f, mode, who=('mother', 'boy'), view),
  family(sk, x, y, s, f, mode, n=3, pose='walk', phase), crowd(sk, x0, x1, y, n, s, mode, seed, poses, lamps)
Animals: mule(phase, pose='walk'|'stand'|'lie', kind='mule'|'donkey'), sheep(), fish(kind=0..3) -> Fig; put() draws them
  (feet at y). mule_circle_items(u, centre, rx, ry, s, ...) dynamic: the donkey walking its circle at the mill.
Hands (F4): big_hand(sk, x, y, s=1.0, pose='write'|'hold'|'open'|'point'|'cup'|'pour'|'tie'|'pinch'|'fist',
  dressing='young'|'old'|'cuff19'|'modern'|'plain', ang=0.0, f=1, tool=None|'stylus'|'pen'|'brush'|'nail'|
  'charcoal'|'jug'|'cup'|'pumice'|'sandals', layer=None, mode='wash')  -> anchors tip (the writing point), grip
Dynamic: figure_items(F, x, y, s, f, mode, L) -> items (draw a figure per frame, e.g. a walk cycle)
"""
import math
import numpy as np
from ink2 import seg, poly, arc, ell, ellpoly, smooth, rot, HIC
from pal import (SKIN, SKIN2, LINEN, UMBERW, DARK, WINE, OCHRE, OLIVE, STONE, ASH, PUMICE_W, TERRA, WOOD, BRONZE, CREAMW,
                 IRON, SAGE)

H0 = 300.0
HAIR = (96, 72, 56)
HAIRG = (168, 158, 146)
CLOTH = {'boy': LINEN, 'mother': (150, 128, 110), 'admiral': (110, 84, 66), 'pomponianus': (170, 150, 120),
         'sailor': (182, 160, 128), 'townsman': (176, 150, 116), 'townswoman': (160, 120, 104), 'child': LINEN,
         'old': (150, 140, 120), 'servant': (170, 148, 118), 'toga': (232, 222, 200), 'friend': (160, 136, 110),
         'runner': (182, 160, 128), 'baker': LINEN, 'porter': (176, 150, 116), 'fuller': LINEN, 'worker': (176, 150, 116),
         'visitor': (120, 120, 124), 'titus': (150, 90, 80)}


# ======================================================================= geometry
def _dir(a):
    r = math.radians(a)
    return np.array([math.sin(r), math.cos(r)])


def _safe_bend(ua, bend):
    """no stiff right-angle elbows: when the upper arm is raised toward horizontal (60-120 deg from hanging) the elbow
    may not fold the forearm down; and no bend is ever within 20 deg of a square"""
    fa = ua + bend
    if 55 <= ua <= 125 and fa < ua - 10:
        bend = -10
    if 70 <= abs(bend) <= 110:
        bend = 65 * (1 if bend > 0 else -1)
    return bend


def _capsule_chain(pts, radii, res=10):
    from shapely.geometry import LineString, Point
    from shapely.ops import unary_union
    parts = []
    for i in range(len(pts) - 1):
        a, b = np.asarray(pts[i]), np.asarray(pts[i + 1])
        ra, rb = radii[i], radii[i + 1]
        n = max(2, int(np.hypot(*(b - a)) / max(1e-3, min(ra, rb) * 0.5)) + 1)
        for t in np.linspace(0, 1, n):
            p = a + (b - a) * t
            parts.append(Point(*p).buffer(ra + (rb - ra) * t, res))
    return unary_union(parts)


def _hull(points):
    from shapely.geometry import MultiPoint
    return MultiPoint([tuple(p) for p in points]).convex_hull


def _round(g, d):
    """round a shape's corners (opening then closing by d)"""
    try:
        return g.buffer(-d, 8).buffer(2 * d, 8).buffer(-d, 8)
    except Exception:
        return g


def _limb(pts, radii, bulges=None, res=10):
    """a tapered limb: the joints pts with radii, plus a muscle bulge part-way along each segment (bulges[i] = (t,
    radius) or None), so arms and legs swell and narrow like limbs instead of reading as straight sticks"""
    if bulges:
        P, R = [np.asarray(pts[0], float)], [radii[0]]
        for i in range(len(pts) - 1):
            a, b = np.asarray(pts[i], float), np.asarray(pts[i + 1], float)
            bg = bulges[i] if i < len(bulges) else None
            if bg is not None:
                P.append(a + (b - a) * bg[0])
                R.append(bg[1])
            P.append(b)
            R.append(radii[i + 1])
        pts, radii = P, R
    return _capsule_chain(pts, radii, res)


def _wavy_hem(g, hem_y, sc, amp=0.006, waves=3.5, phase=0.0):
    """cut a garment's lower edge into a soft wave (cloth hangs in folds, it is not ruled straight)"""
    from shapely.geometry import Polygon
    try:
        x0, y0, x1, y1 = g.bounds
    except Exception:
        return g
    if x1 - x0 < 1:
        return g
    xs = np.linspace(x0 - 4, x1 + 4, 48)
    ys = hem_y + amp * sc * 0.35 + amp * sc * np.sin((xs - x0) / (x1 - x0) * math.pi * 2 * waves + phase)
    cutp = Polygon([(x0 - 4, y0 - 50)] + [(x1 + 4, y0 - 50)] + list(zip(xs[::-1], ys[::-1])))
    try:
        out = g.intersection(cutp)
        return out if out.area > g.area * 0.6 else g
    except Exception:
        return g


def _curve(a, b, bend, n=8):
    """a gently bowed line from a to b (bend: sideways bow as a share of the length)"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    nrm = np.array([-d[1], d[0]])
    t = np.linspace(0, 1, n)[:, None]
    return a + d * t + nrm * bend * 4 * t * (1 - t)


class Fig:
    def __init__(self):
        self.parts = []        # (role, geometry, wash colour or None, z) role: body|far|near|garment|head|hair|prop
        self.lines = []        # (Nx2 local, width, alpha) inner lines (folds, belt, hem)
        self.anchors = {}
        self.animal = False


# ======================================================================= poses
P_SIDE = {
    # torso lean, head tilt, near arm (ua, bend), far arm (ua, bend), near leg (thigh, knee), far leg (thigh, knee), seated
    'stand': dict(lean=0, head=0, na=(8, 10), fa=(-6, 8), nl=(2, 0), fl=(-3, 0)),
    'stand_still': dict(lean=0, head=0, na=(4, 6), fa=(-4, 6), nl=(0, 0), fl=(0, 0)),
    'recline_base': dict(drape=True, lean=0, head=34, na=(18, 60), fa=(-40, 64), nl=(30, 12), fl=(38, 22)),
    'point': dict(lean=4, head=-6, na=(118, 6), fa=(-8, 10), nl=(4, 0), fl=(-6, 0)),
    'look_up': dict(lean=-6, head=-28, na=(20, 40), fa=(-4, 10), nl=(2, 0), fl=(-3, 0)),
    'gesture': dict(lean=2, head=0, na=(50, 30), fa=(-4, 10), nl=(4, 0), fl=(-6, 0)),
    'carry': dict(lean=4, head=0, na=(30, 70), fa=(25, 66), nl=(10, 4), fl=(-12, 10)),
    'shoulder_jar': dict(lean=6, head=4, na=(140, -50), fa=(-6, 10), nl=(12, 6), fl=(-14, 14)),
    'hold_overhead': dict(lean=0, head=10, na=(150, 20), fa=(160, 20), nl=(2, 0), fl=(-3, 0)),
    'shield_head': dict(lean=10, head=12, na=(140, 40), fa=(150, 36), nl=(14, 6), fl=(-14, 12)),
    'cover_head': dict(lean=18, head=24, na=(150, 130), fa=(135, 120), nl=(14, 6), fl=(-14, 12)),   # forearms bent over the head
    'seated': dict(lean=4, head=0, na=(20, 50), fa=(15, 50), nl=(88, 88), fl=(84, 86), seated=True),
    'seated_write': dict(lean=16, head=14, na=(40, 60), fa=(36, 50), nl=(88, 88), fl=(84, 86), seated=True),
    'seated_read': dict(lean=10, head=18, na=(30, 64), fa=(28, 60), nl=(88, 88), fl=(84, 86), seated=True),
    'sit_ground': dict(lean=10, head=4, na=(30, 40), fa=(24, 44), nl=(70, 150), fl=(64, 140), seated=True, low=True),
    'kneel': dict(lean=18, head=10, na=(40, 30), fa=(30, 30), nl=(80, 85), fl=(-10, 80), kneel=True),
    'push': dict(lean=14, head=0, na=(80, 10), fa=(76, 12), nl=(14, 2), fl=(-24, 6)),
    'lead': dict(lean=6, head=0, na=(-30, 0), fa=(10, 10), nl=(14, 4), fl=(-16, 12)),
    'climb': dict(lean=10, head=0, na=(10, 20), fa=(-10, 10), nl=(55, 70), fl=(-6, 4)),
    'tread': dict(lean=0, head=0, na=(30, 20), fa=(25, 20), nl=(40, 60), fl=(-2, 2)),
    'ladle': dict(lean=24, head=14, na=(46, 20), fa=(20, 50), nl=(4, 0), fl=(-6, 0)),
    'lean': dict(lean=8, head=0, na=(40, 60), fa=(30, 66), nl=(10, 0), fl=(-14, 0)),
    'raise_cup': dict(lean=-4, head=-10, na=(130, 30), fa=(-6, 10), nl=(2, 0), fl=(-3, 0)),
    'steer': dict(lean=-6, head=0, na=(22, 34), fa=(30, 38), nl=(10, 0), fl=(-10, 0)),   # hands low on the tiller, elbows soft (Gemini Dec 17)
    'knock': dict(lean=6, head=0, na=(70, 40), fa=(-6, 10), nl=(4, 0), fl=(-6, 0)),
    'arms_spread': dict(lean=-4, head=-4, na=(100, 10), fa=(-100, -10), nl=(14, 2), fl=(-16, 8)),
    'raise_hands': dict(lean=0, head=-8, na=(150, 24), fa=(140, 24), nl=(2, 0), fl=(-3, 0)),
    'peel': dict(lean=20, head=10, na=(80, 6), fa=(60, 20), nl=(20, 4), fl=(-24, 10)),
    'listen': dict(lean=14, head=10, na=(60, 50), fa=(4, 10), nl=(4, 0), fl=(-6, 0)),
    'climb_out': dict(lean=-20, head=-10, na=(160, 20), fa=(150, 30), nl=(-10, 30), fl=(20, 10)),
    'pass_up': dict(lean=-6, head=-20, na=(165, 10), fa=(150, 20), nl=(6, 0), fl=(-6, 0)),
    'recline': dict(lean=-70, head=20, na=(70, 40), fa=(-30, 60), nl=(90, 10), fl=(94, 30), recline=True),
    'lie': dict(lean=-90, head=0, na=(-4, 0), fa=(4, 0), nl=(90, 0), fl=(92, 0), lie=True),
}
P_BACK = {
    # arms: (ua outward from hanging, bend); legs: (spread, knee)
    'stand': dict(ra=(8, 6), la=(8, 6), rl=(3, 0), ll=(3, 0)),
    'point': dict(ra=(135, 10), la=(10, 8), rl=(4, 0), ll=(2, 0)),
    'walk': dict(ra=(10, 10), la=(6, 6), rl=(2, 6), ll=(2, 0), step=True),
    'seated': dict(ra=(14, -30), la=(14, -30), rl=(8, 0), ll=(8, 0), seated=True),
    'seated_write': dict(ra=(26, -60), la=(24, -58), rl=(8, 0), ll=(8, 0), seated=True, bow=12),
    # the same, with the shins hanging below the seat (Astra, Dec 23: a seated back view must show legs and feet)
    'seated_write_shins': dict(ra=(26, -60), la=(24, -58), rl=(8, 0), ll=(8, 0), seated=True, bow=12, shins=0.14),
    'climb': dict(ra=(14, 10), la=(10, 10), rl=(4, 40), ll=(2, 0), step=True),
    'gesture': dict(ra=(55, 25), la=(8, 6), rl=(4, 0), ll=(3, 0)),
    'turn': dict(ra=(60, 20), la=(8, 6), rl=(4, 0), ll=(3, 0), turn=True),
    'raise_hands': dict(ra=(150, 20), la=(150, 20), rl=(3, 0), ll=(3, 0)),
    'hand_out': dict(ra=(30, 0), la=(8, 6), rl=(3, 0), ll=(3, 0)),
    'push': dict(ra=(40, 50), la=(40, 50), rl=(6, 10), ll=(3, 0)),
    'rail': dict(ra=(30, 40), la=(30, 40), rl=(3, 0), ll=(3, 0)),
}


def _walk(phase, run=False):
    """near/far thigh and knee and arm swings for a walk (or run) cycle"""
    a = 2 * math.pi * phase
    amp = 34 if run else 22
    th_n = amp * math.sin(a)
    th_f = -amp * math.sin(a)
    kn_n = (40 if run else 18) * max(0.0, math.sin(a + 2.4))
    kn_f = (40 if run else 18) * max(0.0, math.sin(a + 2.4 + math.pi))
    arm = (30 if run else 18) * math.sin(a)
    return dict(lean=8 if run else 3, head=0, na=(-arm, 30 if run else 12), fa=(arm, 30 if run else 12),
                nl=(th_n, kn_n), fl=(th_f, kn_f), bob=abs(math.cos(a)) * (6 if run else 3))


# ======================================================================= the figure
WHO = {
    # height, build (limb/torso), dress, hem (share of height from the ground), hair colour, veil, child
    'boy': (0.95, 0.9, 'tunic', 0.36, HAIR, False, False),
    'mother': (0.96, 1.0, 'long', 0.04, HAIR, True, False),
    'admiral': (1.0, 1.45, 'cloak', 0.16, HAIRG, False, False),
    'pomponianus': (1.0, 0.95, 'long', 0.12, HAIRG, False, False),
    'sailor': (1.0, 1.05, 'tunic', 0.4, HAIR, False, False),
    'townsman': (1.0, 1.0, 'tunic', 0.36, HAIR, False, False),
    'townswoman': (0.95, 0.95, 'long', 0.05, HAIR, True, False),
    'child': (0.63, 0.85, 'tunic', 0.32, HAIR, False, True),
    'old': (0.93, 0.95, 'long', 0.06, HAIRG, False, False),
    'servant': (0.98, 0.95, 'tunic', 0.36, HAIR, False, False),
    'toga': (1.0, 1.08, 'toga', 0.05, HAIR, False, False),
    'friend': (1.0, 1.05, 'long', 0.1, HAIR, False, False),
    'runner': (0.98, 0.92, 'tunic', 0.42, HAIR, False, False),
    'baker': (1.0, 1.05, 'tunic', 0.36, HAIR, False, False),
    'porter': (1.0, 1.15, 'tunic', 0.4, HAIR, False, False),
    'fuller': (1.0, 1.0, 'tunic', 0.45, HAIR, False, False),
    'worker': (1.0, 1.05, 'tunic', 0.4, HAIR, False, False),
    'visitor': (1.0, 1.0, 'modern', 0.0, HAIR, False, False),
    'titus': (1.0, 1.1, 'toga', 0.05, HAIR, False, False),
}


def figure(who='townsman', pose='stand', view='side', phase=0.0, held=None, pillow=False, lean=None, head=None, **kw):
    hgt, build, dress, hem, hair, veil, child = WHO[who]
    Hh = H0 * hgt
    F = Fig()
    F.who, F.view, F.pose = who, view, pose
    hr = Hh * (0.085 if child else 0.064)
    if view == 'side' and pose in ('lie', 'recline'):
        base = 'stand_still' if pose == 'lie' else 'recline_base'
        F = figure(who, base, view='side', held=held, pillow=pillow)
        _rotate_fig(F, -90 if pose == 'lie' else -56)
        F.lines = []          # standing folds do not survive the turn
        F.pose = pose
        return F
    if view == 'side':
        if pose in ('walk', 'run'):
            P = _walk(phase, pose == 'run')
        else:
            P = dict(P_SIDE[pose])
            P['bob'] = 0
        if lean is not None:
            P['lean'] = lean
        if head is not None:
            P['head'] = head
        _side(F, P, Hh, hr, build, dress, hem, hair, veil, child, held, pillow, who)
    else:
        P = dict(P_BACK[pose])
        _back(F, P, Hh, hr, build, dress, hem, hair, veil, child, held, pillow, who, phase)
    F.cloth = CLOTH[who]
    return F


def _rotate_fig(F, deg):
    """turn a built figure about its hip by deg (negative: falls backward, head toward -x), then set it on y=0"""
    from shapely import affinity
    hx, hy = F.anchors['hip']
    parts = [(r, affinity.rotate(g, deg, origin=(hx, hy)), c, z) for (r, g, c, z) in F.parts]
    a = math.radians(deg)
    def rp(p):
        x, y = p[0] - hx, p[1] - hy
        return (hx + x * math.cos(a) - y * math.sin(a), hy + x * math.sin(a) + y * math.cos(a))
    from shapely.ops import unary_union
    miny = unary_union([g for (_, g, _, _) in parts]).bounds[3]
    F.parts = [(r, affinity.translate(g, 0, -miny), c, z) for (r, g, c, z) in parts]
    F.lines = [(np.array([rp(q) for q in Q]) - (0, miny), w, al) for (Q, w, al) in F.lines]
    F.anchors = {k: (rp(v)[0], rp(v)[1] - miny) for k, v in F.anchors.items()}


def _side(F, P, Hh, hr, build, dress, hem, hair, veil, child, held, pillow, who):
    from shapely.geometry import Point
    sc = Hh
    seated, kneel = P.get('seated'), P.get('kneel')
    lie, recline = P.get('lie'), P.get('recline')
    L_th, L_sh = 0.245 * sc, 0.235 * sc
    if child:
        L_th, L_sh = 0.22 * sc, 0.2 * sc
    bob = P.get('bob', 0)
    # hips
    if seated:
        hip = np.array([0.0, -(0.27 if P.get('low') else 0.28) * sc * (0.3 if P.get('low') else 1.0)])
        if P.get('low'):
            hip = np.array([0.0, -0.06 * sc])
    elif kneel:
        hip = np.array([0.0, -0.3 * sc])
    elif lie or recline:
        hip = np.array([0.0, -0.08 * sc])
    else:
        hip = np.array([0.0, -(L_th + L_sh + 0.035 * sc) + bob])
    torso_L = (0.31 if not child else 0.24) * sc
    lean = P['lean']
    sh = hip + _dir(180 + lean) * torso_L * np.array([-1, 1])     # up and leaning forward
    sh = hip + np.array([math.sin(math.radians(lean)), -math.cos(math.radians(lean))]) * torso_L
    neck = sh + np.array([math.sin(math.radians(lean)), -math.cos(math.radians(lean))]) * 0.035 * sc
    ht = math.radians(lean + P['head'] * 0.6)
    hc = neck + np.array([math.sin(ht) * hr * 1.1 + hr * 0.15, -math.cos(ht) * hr * 1.15])
    # legs
    def leg(th, kn):
        knee = hip + _dir(th) * L_th
        if kneel and th < 0:        # the kneeling far leg: knee on the ground
            knee = np.array([hip[0] - 0.05 * sc, -0.02 * sc])
        ank = knee + _dir(th - kn) * L_sh
        if seated and not P.get('low'):
            ank = np.array([knee[0] + 0.02 * sc, -0.035 * sc])
        toe = ank + np.array([0.075 * sc, 0.025 * sc]) if not (lie or recline) else ank + np.array([0.02 * sc, -0.06 * sc])
        return [hip, knee, ank, toe]
    rl = np.array([0.058, 0.04, 0.025, 0.019]) * sc * build ** 0.5
    lb = [(0.45, 0.052 * sc * build ** 0.5), (0.3, 0.043 * sc * build ** 0.5), None]     # thigh, calf

    def leg_g(pts, k):
        g = _limb(pts, rl * k, lb and [(t, r * k) for t, r in lb[:2]] + [None])
        ank, toe = np.asarray(pts[2]), np.asarray(pts[3])
        if not (lie or recline):            # the heel behind the ankle: a foot, not a peg
            heel = ank + np.array([-0.016 * sc, 0.016 * sc])
            g = g.union(_capsule_chain([heel, ank + (toe - ank) * 0.5, toe], [0.02 * sc * k, 0.021 * sc * k, 0.016 * sc * k], 8))
        return g
    near_leg = leg_g(leg(*P['nl']), 1.0)
    far_leg = leg_g(leg(*P['fl']), 0.97)
    # torso
    tw = 0.075 * sc * build * (0.85 if child else 1.0)
    from shapely.geometry import Polygon
    perp = np.array([math.cos(math.radians(lean)), math.sin(math.radians(lean))])
    _up = np.array([math.sin(math.radians(lean)), -math.cos(math.radians(lean))])
    _ch = hip + _up * torso_L * 0.62
    _wa = hip + _up * torso_L * 0.3
    torso = _hull([hip + perp * tw * 0.98, hip - perp * tw * 0.95, _wa + perp * tw * 0.88, _wa - perp * tw * 0.82,
                   _ch + perp * tw * 1.08, _ch - perp * tw * 0.92, sh + perp * tw * 0.82 - _up * 0.012 * sc,
                   sh - perp * tw * 0.86 - _up * 0.01 * sc, sh + perp * tw * 0.3 + _up * 0.008 * sc,
                   sh - perp * tw * 0.35 + _up * 0.008 * sc,
                   neck + perp * 0.02 * sc, neck - perp * 0.02 * sc]).buffer(tw * 0.16)
    head_g = Point(*hc).buffer(hr, 18)
    # arms
    L_ua, L_fa = (0.18 if not child else 0.15) * sc, (0.155 if not child else 0.13) * sc
    def arm(ua, bend, shoulder):
        bend = _safe_bend(ua, bend)
        a0 = ua + lean
        el = shoulder + _dir(a0) * L_ua
        wr = el + _dir(a0 + bend) * L_fa
        hd = wr + _dir(a0 + bend * 1.1) * 0.065 * sc
        return [shoulder, el, wr, hd]
    ra = np.array([0.037, 0.024, 0.016, 0.013]) * sc * build ** 0.6
    ab = [(0.4, 0.032 * sc * build ** 0.6), (0.3, 0.025 * sc * build ** 0.6), (0.45, 0.02 * sc * build ** 0.6)]
    sh_n = sh + np.array([0.012 * sc, 0.01 * sc])
    sh_f = sh + np.array([-0.012 * sc, 0.0])
    near_pts = arm(*P['na'], sh_n)
    far_pts = arm(*P['fa'], sh_f)
    near_arm = _limb(near_pts, ra, ab)
    far_arm = _limb(far_pts, ra * 0.95, [(t, r * 0.95) for t, r in ab])
    # garment
    ky_n = leg(*P['nl'])
    ky_f = leg(*P['fl'])
    hem_y = -hem * sc
    def at_hem(pts):
        # the point on a leg chain at height hem_y (or its lowest point)
        Pp = np.array(pts)
        for i in range(len(Pp) - 1):
            a, b = Pp[i], Pp[i + 1]
            if (a[1] - hem_y) * (b[1] - hem_y) <= 0 and abs(b[1] - a[1]) > 1e-6:
                t = (hem_y - a[1]) / (b[1] - a[1])
                return a + (b - a) * t
        return Pp[2]
    gpts = [sh + perp * tw * 1.15, sh - perp * tw * 1.05, hip + perp * tw * 1.25, hip - perp * tw * 1.2]
    if dress != 'modern':
        for pts in ((ky_n,) if kneel else (ky_n, ky_f)):
            hp = at_hem(pts) if not (seated or lie or recline) else np.array(pts[1])
            spread = (0.07 if dress in ('long', 'toga', 'cloak') else 0.05) * sc
            gpts += [hp + np.array([spread, 0]), hp - np.array([spread * 0.8, 0])]
    if kneel:
        gpts += [np.array([hip[0] - 0.04 * sc, -0.01 * sc]), np.array([hip[0] + 0.06 * sc, -0.01 * sc])]
    if dress == 'cloak':
        gpts += [sh - perp * tw * 1.9, hip - perp * tw * 2.0, np.array([hip[0] - tw * 2.2, hem_y if not (seated or P.get('drape')) else hip[1] + 0.05 * sc])]
    garment = _round(_hull(gpts), 0.03 * sc) if dress != 'modern' else torso.buffer(0.01 * sc)
    up = np.array([math.sin(math.radians(lean)), -math.cos(math.radians(lean))])
    wb = hip + up * 0.04 * sc                    # the belt
    shaped = dress != 'modern' and not (seated or kneel or lie or recline or P.get('drape'))
    if shaped:
        # cloth that hangs: a bloused body over the belt, then a skirt that flares to a soft, uneven hem
        ch = hip + up * torso_L * 0.6
        dn = -up
        bod = _hull([sh + perp * tw * 1.12 + dn * 0.03 * sc, sh - perp * tw * 1.02 + dn * 0.025 * sc,
                     sh + perp * tw * 0.55 + dn * 0.004 * sc, sh - perp * tw * 0.6 + dn * 0.002 * sc,
                     sh + perp * 0.03 * sc - dn * 0.006 * sc, sh - perp * 0.028 * sc - dn * 0.008 * sc,
                     ch + perp * tw * 1.22, ch - perp * tw * 1.1, wb + perp * tw * 0.94, wb - perp * tw * 0.9])
        skirt = _hull([wb + perp * tw * 0.96, wb - perp * tw * 0.92, hip + perp * tw * 1.22, hip - perp * tw * 1.16] + gpts[4:])
        garment = _round(bod.union(skirt), 0.008 * sc)
        garment = _wavy_hem(garment, hem_y, sc, amp=0.007 if dress in ('long', 'toga', 'cloak') else 0.005,
                            waves=2.5, phase=hash(who) % 7)
        # sleeves: the near one over the arm (its own part, drawn over it), the far one part of the garment
        frac = {'tunic': 0.5, 'long': 0.92, 'toga': 0.62, 'cloak': 0.95}.get(dress, 0.5)
        for pts, k_ in ((far_pts, 0.95), (near_pts, 1.0)):
            a0, e0 = np.asarray(pts[0]), np.asarray(pts[1])
            end = a0 + (e0 - a0) * frac
            sl = _capsule_chain([a0, a0 + (e0 - a0) * 0.2, end], [ra[0] * 1.02 * k_, ra[0] * 1.16 * k_,
                                                                 ra[0] * (1.1 if frac < 0.7 else 0.92) * k_], 10)
            if k_ < 1:
                garment = garment.union(sl)
            else:
                F.parts.append(('sleeve', sl, None, 5.5))
    if dress == 'modern':
        garment = garment.union(near_leg.buffer(0.004 * sc)).union(far_leg.buffer(0.004 * sc))
    F.parts += [('far', far_leg, None, 0), ('far', far_arm, None, 1), ('body', torso, None, 2), ('garment', garment, None, 3),
                ('near', near_leg, None, 3.5), ('head', head_g, None, 4), ('near', near_arm, None, 5)]
    # hair (back of head), veil
    hair_g = Point(*(hc - np.array([hr * 0.25, hr * 0.15]))).buffer(hr * 0.9, 16).intersection(head_g)
    if not veil:
        F.parts.append(('hair', hair_g, hair, 4.2))
    if veil:
        # a hood: over the crown and the back of the head, falling to the shoulders, open at the face
        vp = [hc + np.array([hr * 0.55, -hr * 1.0]), hc + np.array([-hr * 0.2, -hr * 1.22]), hc + np.array([-hr * 1.25, -hr * 0.4]),
              sh - perp * tw * 1.2 + np.array([0, 0.07 * sc]), sh + perp * tw * 0.3 + np.array([0, 0.045 * sc]),
              hc + np.array([hr * 0.45, hr * 1.0])]
        hood = _round(_hull(vp).buffer(hr * 0.1), hr * 0.35)
        face = Point(*(hc + np.array([hr * 0.62, hr * 0.12]))).buffer(hr * 0.62, 14)
        F.parts.append(('veil', hood.difference(face), None, 4.5))
    if pillow:
        pc = hc + np.array([0, -hr * 1.05])
        F.parts.append(('prop', Point(*pc).buffer(1, 8).buffer(hr * 1.1).intersection(
            _hull([pc + (-hr * 1.5, -hr * 0.5), pc + (hr * 1.5, -hr * 0.5), pc + (hr * 1.4, hr * 0.5), pc + (-hr * 1.4, hr * 0.5)])),
            LINEN, 6))
        F.lines.append((np.array([pc + (-hr * 0.9, hr * 0.4), hc + (hr * 0.4, hr * 0.9)]), 1.6, 0.9))
    if shaped and dress in ('tunic', 'long', 'toga', 'cloak'):
        F.lines.append((_curve(wb - perp * tw * 0.98, wb + perp * tw * 1.02, 0.06), 1.5, 0.8))        # belt
        # the blousing over the belt: two short soft curves
        for k in (-0.35, 0.35):
            a_ = wb + perp * tw * k + up * 0.012 * sc
            F.lines.append((_curve(a_ + up * 0.05 * sc - perp * tw * 0.12, a_, 0.18 * (1 if k > 0 else -1), 6), 0.9, 0.35))
        # skirt folds: from the belt toward the hem, following the legs' swing, of uneven lengths
        hem_c = np.mean([p for p in gpts[4:8]], axis=0) if len(gpts) >= 8 else hip + np.array([0, -hem_y])
        n_f = 4 if dress in ('long', 'toga', 'cloak') else 3
        for i in range(n_f):
            k = -0.7 + 1.4 * i / max(1, n_f - 1)
            top = wb + perp * tw * k * 0.9 + np.array([0, 0.025 * sc])
            bx = hem_c[0] + k * 0.06 * sc * (1.2 if dress != 'tunic' else 0.9)
            ln_ = (0.92 if i % 2 == 0 else 0.7)
            bot = np.array([top[0] + (bx - top[0]) * ln_, top[1] + (hem_y - 0.012 * sc - top[1]) * ln_])
            F.lines.append((_curve(top, bot, 0.05 * (1 if k < 0 else -1)), 1.0, 0.42 if i % 2 == 0 else 0.3))
        F.lines.append((_curve(neck - perp * 0.02 * sc + np.array([0, 0.012 * sc]), neck + perp * 0.024 * sc, 0.2, 6), 1.0, 0.5))
    elif dress in ('tunic', 'long', 'toga', 'cloak'):
        wy = hip + np.array([0, -0.02 * sc])
        F.lines.append((np.array([wy - perp * tw * 1.1, wy + perp * tw * 1.2]), 1.4, 0.75))     # belt
        for k in (-0.5, 0.0, 0.5):
            top = wy + perp * tw * k + np.array([0, 0.03 * sc])
            bot = np.array([top[0] + k * 0.02 * sc, hem_y - 0.02 * sc]) if not seated else top + np.array([0.06 * sc, 0.06 * sc])
            F.lines.append((np.array([top, (top + bot) / 2 + np.array([0.006 * sc, 0]), bot]), 1.0, 0.45))
    if dress == 'toga':
        F.lines.append((np.array([sh + perp * tw, hip - perp * tw * 0.8]), 1.3, 0.6))
        F.lines.append((np.array([sh + perp * tw * 0.4, hip - perp * tw * 0.3 + np.array([0, 0.08 * sc])]), 1.2, 0.5))
    hand = np.array(near_pts[-1])
    F.anchors.update(head=tuple(hc), hand_n=tuple(hand), hand_f=tuple(far_pts[-1]), hip=tuple(hip), shoulder=tuple(sh),
                     feet=(0.0, 0.0), top=(float(hc[0]), float(hc[1] - hr)), elbow_n=tuple(near_pts[1]))
    _held(F, held, hand, near_pts, sc, hr)


def _back(F, P, Hh, hr, build, dress, hem, hair, veil, child, held, pillow, who, phase):
    from shapely.geometry import Point
    sc = Hh
    seated = P.get('seated')
    L_th, L_sh = (0.245 if not child else 0.22) * sc, (0.235 if not child else 0.2) * sc
    hip_y = -(L_th + L_sh + 0.035 * sc) if not seated else -0.03 * sc     # seated: y is the SEAT
    hw = 0.06 * sc * build
    sw = (0.11 if not child else 0.085) * sc * build ** 0.8
    torso_L = (0.31 if not child else 0.24) * sc
    bow = P.get('bow', 0)
    sh_y = hip_y - torso_L * math.cos(math.radians(bow))
    neck = np.array([0, sh_y - 0.03 * sc])
    hc = np.array([0, sh_y - 0.035 * sc - hr * 1.05 + bow * 0.4])
    turn = P.get('turn')
    legs = []
    st = P.get('step')
    for side, (sp, kn) in ((1, P['rl']), (-1, P['ll'])):
        hp = np.array([side * hw * 0.6, hip_y])
        if seated:
            knee = hp + np.array([side * 0.02 * sc, 0.02 * sc])
            ank = knee + np.array([0, 0.2 * sc])
        else:
            lift = (kn / 60.0) * 0.06 * sc if st else 0
            if st and side == 1:
                lift += 0.02 * sc * math.sin(2 * math.pi * phase)
            knee = hp + np.array([side * sp * 0.003 * sc, L_th - lift * 0.5])
            ank = knee + np.array([side * sp * 0.002 * sc, L_sh - lift])
        foot = ank + np.array([0, 0.02 * sc])
        bl = sc * build ** 0.5
        legs.append(_limb([hp, knee, ank, foot], np.array([0.056, 0.037, 0.024, 0.026]) * bl,
                          [(0.4, 0.05 * bl), (0.3, 0.041 * bl), None]))
    torso = _hull([(-hw * 1.15, hip_y + 0.02 * sc), (hw * 1.15, hip_y + 0.02 * sc), (-sw, sh_y + 0.015 * sc), (sw, sh_y + 0.015 * sc),
                   (-0.035 * sc, neck[1]), (0.035 * sc, neck[1])]).buffer(0.018 * sc)
    head_g = Point(*hc).buffer(hr, 18)
    if turn:
        head_g = Point(*hc).buffer(hr, 18)
    arms = []
    L_ua, L_fa = (0.18 if not child else 0.15) * sc, (0.155 if not child else 0.13) * sc
    hands = {}
    sleeve_ax = []
    for side, (ua, bend) in ((1, P['ra']), (-1, P['la'])):
        bend = _safe_bend(ua, bend)
        s0 = np.array([side * sw * 0.92, sh_y + 0.02 * sc])
        d1 = np.array([side * math.sin(math.radians(ua)), math.cos(math.radians(ua))])
        el = s0 + d1 * L_ua
        a2 = ua + bend if ua < 100 else ua - bend * 0.3
        d2 = np.array([side * math.sin(math.radians(a2)), math.cos(math.radians(a2))])
        if bend < -30:          # forearms reaching forward (into the picture): foreshortened
            d2 = d2 * 0.6
        wr = el + d2 * L_fa
        hd = wr + d2 * 0.06 * sc
        ba = sc * build ** 0.6
        arms.append(_limb([s0, el, wr, hd], np.array([0.038, 0.025, 0.017, 0.014]) * ba,
                          [(0.4, 0.033 * ba), (0.3, 0.026 * ba), (0.45, 0.021 * ba)]))
        sleeve_ax.append((s0, el))
        hands['r' if side == 1 else 'l'] = hd
    hem_y = -hem * sc if not seated else hip_y + 0.12 * sc
    hwid = (0.1 if dress in ('long', 'toga') else 0.085) * sc * build ** 0.7
    if dress == 'cloak':
        hwid = 0.17 * sc * build ** 0.5
    if dress == 'modern':
        garment = torso.buffer(0.01 * sc)
        for g in legs:
            garment = garment.union(g.buffer(0.004 * sc))
    else:
        k_ = 1.08 if dress == 'cloak' else 0.9
        gp = [(-sw * k_, sh_y + 0.02 * sc), (sw * k_, sh_y + 0.02 * sc), (-0.04 * sc, sh_y - 0.01 * sc), (0.04 * sc, sh_y - 0.01 * sc),
              (-hwid, hem_y), (hwid, hem_y), (-hw * 1.3, hip_y), (hw * 1.3, hip_y)]
        if dress == 'cloak' or seated:
            garment = _round(_hull(gp), 0.04 * sc) if dress == 'cloak' else _round(_hull(gp), 0.02 * sc)
            if not seated:
                garment = _wavy_hem(garment, hem_y, sc, amp=0.008, waves=3.0, phase=1.0)
        else:
            # a body bloused over the belt, a skirt flaring from it to a soft uneven hem (not a box)
            wb_y = hip_y - 0.035 * sc
            ch_y = sh_y + 0.55 * (hip_y - sh_y)
            bw = max(hw * 1.15, sw * 0.66)
            bod = _hull([(-sw * 1.1, sh_y + 0.03 * sc), (sw * 1.1, sh_y + 0.03 * sc), (-sw * 0.8, sh_y - 0.004 * sc),
                         (sw * 0.8, sh_y - 0.004 * sc), (-0.05 * sc, sh_y - 0.016 * sc), (0.05 * sc, sh_y - 0.016 * sc),
                         (-sw * 1.02, ch_y), (sw * 1.02, ch_y), (-bw, wb_y), (bw, wb_y)])
            skirt = _hull([(-bw * 1.02, wb_y), (bw * 1.02, wb_y), (-max(bw * 1.08, hw * 1.36), hip_y + 0.02 * sc),
                           (max(bw * 1.08, hw * 1.36), hip_y + 0.02 * sc), (-hwid, hem_y), (hwid, hem_y)])
            garment = _round(bod.union(skirt), 0.008 * sc)
            garment = _wavy_hem(garment, hem_y, sc, amp=0.006 if dress == 'tunic' else 0.008, waves=3.0,
                                phase=hash(who) % 5)
    if seated:
        legs = []
        if P.get('shins'):
            bl = sc * build ** 0.5
            for side in (1, -1):
                hp = np.array([side * hw * 0.55, hip_y + 0.02 * sc])
                knee = hp + np.array([side * 0.01 * sc, 0.04 * sc])
                ank = knee + np.array([side * 0.004 * sc, P['shins'] * sc])
                foot = ank + np.array([side * 0.006 * sc, 0.024 * sc])
                legs.append(_limb([hp, knee, ank, foot], np.array([0.05, 0.036, 0.024, 0.028]) * bl,
                                  [(0.4, 0.045 * bl), (0.3, 0.04 * bl), None]))
    F.parts += [('far', g, None, 0) for g in legs] + [('body', torso, None, 2), ('garment', garment, None, 3)]
    for g in arms:
        F.parts.append(('near', g, None, 5))
    F.parts.append(('head', head_g, None, 4))
    if not veil:
        F.parts.append(('hair', head_g.buffer(-hr * 0.04), hair, 4.2))
    if veil:
        vg = head_g.buffer(hr * 0.14).union(_hull([hc + (-hr * 0.9, 0), hc + (hr * 0.9, 0), (-sw * 1.12, sh_y + 0.07 * sc),
                                                    (sw * 1.12, sh_y + 0.07 * sc), (-sw * 0.6, sh_y + 0.17 * sc),
                                                    (sw * 0.6, sh_y + 0.17 * sc), (0, sh_y + 0.22 * sc)]))
        F.parts.append(('veil', _round(vg, hr * 0.5), None, 4.5))
    if pillow:
        pc = hc + np.array([0, -hr * 0.95])
        F.parts.append(('prop', _hull([pc + (-hr * 1.5, -hr * 0.4), pc + (hr * 1.5, -hr * 0.4), pc + (hr * 1.35, hr * 0.5),
                                       pc + (-hr * 1.35, hr * 0.5)]).buffer(hr * 0.2), LINEN, 6))
        F.lines.append((np.array([pc + (-hr * 1.2, hr * 0.3), hc + (-hr * 0.9, hr * 0.6)]), 1.6, 0.9))
        F.lines.append((np.array([pc + (hr * 1.2, hr * 0.3), hc + (hr * 0.9, hr * 0.6)]), 1.6, 0.9))
    # sleeves over the upper arms (cloth, drawn over the arm), cut to the dress
    if dress != 'modern':
        frac = {'tunic': 0.5, 'long': 0.9, 'toga': 0.62, 'cloak': 0.92}.get(dress, 0.5)
        ba = sc * build ** 0.6
        for (s0, el) in sleeve_ax:
            s0, el = np.asarray(s0), np.asarray(el)
            end = s0 + (el - s0) * frac
            r0 = 0.047 * ba if dress == 'cloak' else 0.043 * ba
            F.parts.append(('sleeve', _capsule_chain([s0, s0 + (el - s0) * 0.2, end],
                                                     [0.039 * ba, r0, r0 * (0.95 if frac < 0.7 else 0.82)], 10), None, 5.5))
    if dress in ('tunic', 'long', 'toga') and not seated:
        wb_y = hip_y - 0.035 * sc
        bw = max(hw * 1.15, sw * 0.66)
        F.lines.append((_curve((-bw, wb_y), (bw, wb_y), -0.03), 1.4, 0.75))           # the belt
        # folds hanging from the belt, bowed and of uneven length; the blousing pulled toward the belt
        ks = (-0.85, -0.42, 0.05, 0.5, 0.88)
        for i, k in enumerate(ks):
            top = np.array([k * bw * 0.9, wb_y + 0.03 * sc])
            bot = np.array([k * hwid * 0.92 + (6 if i % 2 else -6), hem_y - 0.015 * sc])
            ln_ = 1.0 if i % 2 == 0 else 0.72
            F.lines.append((_curve(top, top + (bot - top) * ln_, 0.04 * (1 if k > 0 else -1)), 1.0, 0.45 if i % 2 == 0 else 0.32))
        for side in (1, -1):
            F.lines.append((_curve((side * sw * 0.55, sh_y + 0.07 * sc), (side * bw * 0.35, wb_y - 0.025 * sc), 0.08 * side, 8),
                            0.9, 0.3))
        F.lines.append((_curve((-0.04 * sc, sh_y - 0.008 * sc), (0.04 * sc, sh_y - 0.008 * sc), 0.15, 8), 1.0, 0.55))
    elif dress == 'cloak' and not seated:
        # a heavy cloak: folds fall from the shoulders, the collar rolls at the neck
        for i, k in enumerate((-0.8, -0.45, -0.1, 0.3, 0.7)):
            top = np.array([k * sw * 0.8, sh_y + (0.05 + 0.04 * (i % 2)) * sc])
            bot = np.array([k * hwid * 0.95, hem_y - 0.02 * sc])
            F.lines.append((_curve(top, top + (bot - top) * (1.0 if i % 2 == 0 else 0.8), 0.03 * (1 if k > 0 else -1)), 1.0,
                            0.42 if i % 2 == 0 else 0.3))
        F.lines.append((_curve((-0.07 * sc, sh_y + 0.005 * sc), (0.07 * sc, sh_y + 0.005 * sc), 0.2, 10), 1.3, 0.6))
    else:
        F.lines.append((np.array([(0, sh_y + 0.05 * sc), (0, hip_y - 0.04 * sc)]), 0.9, 0.35))      # the spine fold
    F.anchors.update(head=tuple(hc), hand_n=tuple(hands['r']), hand_f=tuple(hands['l']), hip=(0.0, hip_y),
                     shoulder=(0.0, sh_y), feet=(0.0, 0.0), top=(0.0, float(hc[1] - hr)))
    _held(F, held, hands['r'], None, sc, hr)


def _held(F, held, hand, arm_pts, sc, hr):
    if not held:
        return
    from shapely.geometry import Point, LineString
    hx, hy = hand
    if held == 'scroll':
        g = LineString([(hx - 0.02 * sc, hy + 0.01 * sc), (hx + 0.03 * sc, hy - 0.05 * sc)]).buffer(0.014 * sc)
        F.parts.append(('prop', g, OCHRE, 6))
    elif held == 'tablet':
        g = _hull([(hx - 0.03 * sc, hy - 0.04 * sc), (hx + 0.05 * sc, hy - 0.04 * sc), (hx + 0.05 * sc, hy + 0.02 * sc),
                   (hx - 0.03 * sc, hy + 0.02 * sc)])
        F.parts.append(('prop', g, WOOD, 6))
    elif held in ('lamp', 'cup'):
        g = _hull([(hx - 0.02 * sc, hy - 0.01 * sc), (hx + 0.04 * sc, hy - 0.02 * sc), (hx + 0.04 * sc, hy + 0.005 * sc),
                   (hx - 0.02 * sc, hy + 0.01 * sc)])
        F.parts.append(('prop', g, TERRA if held == 'lamp' else BRONZE, 6))
        F.anchors['flame'] = (hx + 0.045 * sc, hy - 0.03 * sc)
    elif held == 'torch':
        g = LineString([(hx - 0.01 * sc, hy + 0.06 * sc), (hx + 0.02 * sc, hy - 0.12 * sc)]).buffer(0.01 * sc)
        F.parts.append(('prop', g, WOOD, 6))
        F.anchors['flame'] = (hx + 0.022 * sc, hy - 0.13 * sc)
    elif held in ('bundle', 'cushion', 'basket'):
        g = Point(hx, hy - 0.04 * sc).buffer(0.065 * sc, 10).intersection(
            _hull([(hx - 0.1 * sc, hy - 0.09 * sc), (hx + 0.1 * sc, hy - 0.09 * sc), (hx + 0.1 * sc, hy + 0.01 * sc), (hx - 0.1 * sc, hy + 0.01 * sc)]))
        F.parts.append(('prop', g.buffer(0.01 * sc), LINEN if held != 'basket' else OCHRE, 6))
    elif held == 'pan':
        g = Point(hx, hy - 0.03 * sc).buffer(0.06 * sc, 12).intersection(
            _hull([(hx - 0.1 * sc, hy - 0.03 * sc), (hx + 0.1 * sc, hy - 0.03 * sc), (hx + 0.1 * sc, hy - 0.12 * sc), (hx - 0.1 * sc, hy - 0.12 * sc)]))
        F.parts.append(('prop', g, BRONZE, 6))
    elif held == 'jar':
        c = np.array([hx, hy - 0.09 * sc])
        g = Point(*c).buffer(0.05 * sc, 12).union(LineString([c, c + (0.02 * sc, -0.09 * sc)]).buffer(0.015 * sc))
        F.parts.append(('prop', g, TERRA, 6))
    elif held == 'peel':
        a, b = (hx - 0.14 * sc, hy + 0.02 * sc), (hx + 0.26 * sc, hy - 0.03 * sc)
        g = LineString([a, b]).buffer(0.008 * sc).union(Point(*b).buffer(0.035 * sc, 10))
        F.parts.append(('prop', g, WOOD, 6))
        F.anchors['peel_end'] = b
    elif held == 'keys':
        g = Point(hx, hy + 0.025 * sc).buffer(0.018 * sc, 10)
        F.parts.append(('prop', g, IRON, 6))


# ======================================================================= drawing
def _coords(g, min_area=1.0):
    gs = list(g.geoms) if hasattr(g, 'geoms') else [g]
    return [np.asarray(q.exterior.coords, float) for q in gs if hasattr(q, 'exterior') and q.area > min_area]


def _tf(P, x, y, s, f):
    P = np.asarray(P, float)
    return np.column_stack([x + f * P[:, 0] * s, y + P[:, 1] * s])


def union_outline(F):
    from shapely.ops import unary_union
    U = unary_union([g for (_, g, _, _) in F.parts])
    return U


def figure_items(F, x, y, s=1.0, f=1, mode='wash', L=50, a=1.0, col=None):
    """the figure as DYNAMIC items (per frame); see put() for the modes"""
    U = union_outline(F)
    outs = [_tf(P, x, y, s, f) for P in _coords(U)]
    items = []
    lw = max(1.2, 2.4 * s ** 0.5)
    if mode in ('wash', 'grey', 'cast') or (mode == 'sil' and not F.animal):
        for P in outs:
            items.append(('f', P, 1.0, L))
    if mode == 'wash':
        cloth = F.cloth
        if not F.animal:
            from shapely.ops import unary_union as _uu
            cover = _uu([g for (r, g, c, z) in F.parts if r in ('garment', 'veil')])
            sleeves = _uu([g for (r, g, c, z) in F.parts if r == 'sleeve'])
            for role, g, wc, z in sorted(F.parts, key=lambda p: p[3]):
                gg = g
                if role in ('near', 'far', 'body', 'head') and z < 5:
                    gg = g.difference(cover)
                elif role == 'near' and not sleeves.is_empty:
                    gg = g.difference(sleeves)
                for P in _coords(gg):
                    Q = _tf(P, x, y, s, f)
                    if role == 'garment':
                        items.append(('w', Q, cloth, 0.72, L + 0.1))
                    elif role == 'veil':
                        items.append(('w', Q, (128, 104, 88), 0.65, L + 0.12))
                    elif role in ('near', 'far', 'head', 'body'):
                        items.append(('w', Q, SKIN, 0.5 if role != 'far' else 0.6, L + 0.05))
                    elif role in ('hair', 'prop') and wc is not None:
                        items.append(('w', Q, wc, 0.7, L + 0.15 + (0.05 if role == 'prop' else 0)))
            for P in _coords(cover):
                items.append(('s', _tf(P, x, y, s, f), lw * 0.55, 0.7 * a, L + 0.3))
            if not sleeves.is_empty:
                for P in _coords(sleeves.difference(cover)):
                    items.append(('w', _tf(P, x, y, s, f), cloth, 0.72, L + 0.1))
                cut_ = cover.buffer(-1.5) if F.view == 'back' else None
                for P in _coords(sleeves):
                    Q = _tf(P, x, y, s, f)
                    if cut_ is None:
                        items.append(('s', Q, lw * 0.6, 0.75 * a, L + 0.32))
                    else:
                        from shapely.geometry import LineString as _LS
                        ln = _LS(P).difference(cut_)
                        for gl in (list(ln.geoms) if hasattr(ln, 'geoms') else [ln]):
                            if gl.length > 2:
                                items.append(('s', _tf(np.asarray(gl.coords), x, y, s, f), lw * 0.6, 0.75 * a, L + 0.32))
            # the near arm and the far leg read through a darker tone and a contour line where they cross the body
            for role, g, wc, z in F.parts:
                if role == 'far':
                    for P in _coords(g.difference(cover)):
                        items.append(('w', _tf(P, x, y, s, f), UMBERW, 0.18, L + 0.12))
                if role == 'near' and z >= 5:
                    for P in _coords(g.difference(sleeves) if not sleeves.is_empty else g):
                        items.append(('s', _tf(P, x, y, s, f), lw * 0.6, 0.6 * a, L + 0.3))
                if role in ('prop', 'veil'):
                    for P in _coords(g):
                        items.append(('s', _tf(P, x, y, s, f), lw * 0.6, 0.8 * a, L + 0.3))
        else:
            for P in outs:
                items.append(('w', P, F.cloth, 0.5, L + 0.1))
        for P in outs:
            items.append(('s', P, lw, a, L + 0.4))
        for (Q, w, al) in F.lines:
            items.append(('s', _tf(Q, x, y, s, f), max(0.8, w * s ** 0.5), al * a, L + 0.35))
    elif mode == 'sil' and F.animal:
        for P in outs:
            items.append(('k', P, 0.9 * a, L))
            items.append(('s', P, lw * 0.8, a, L))
    elif mode == 'sil':
        # a silhouette that still reads as a person: the cloth a shade lighter (with a hint of its colour), skin, hair
        # and the near arm darker over it, the belt and folds as dark lines inside, the edge inked
        from shapely.ops import unary_union as _uu
        cover = _uu([g for (r, g, c, z) in F.parts if r in ('garment', 'veil', 'sleeve')])
        sleeves = _uu([g for (r, g, c, z) in F.parts if r == 'sleeve'])
        for P in outs:
            items.append(('k', P, 0.76 * a, L))
        for P in _coords(cover):
            items.append(('w', _tf(P, x, y, s, f), F.cloth, 0.55, L))
        for P in _coords(U.difference(cover)):
            items.append(('k', _tf(P, x, y, s, f), 0.93 * a, L))
        for role, g, wc, z in F.parts:
            if role == 'near' and z >= 5:
                for P in _coords(g.difference(sleeves) if not sleeves.is_empty else g):
                    Q = _tf(P, x, y, s, f)
                    items.append(('k', Q, 0.92 * a, L))
                    items.append(('s', Q, lw * 0.5, 0.97 * a, L))
            elif role in ('hair', 'head', 'prop'):
                for P in _coords(g.difference(cover) if role != 'prop' else g):
                    items.append(('k', _tf(P, x, y, s, f), 0.95 * a, L))
        for (Q, w, al) in F.lines:
            items.append(('s', _tf(Q, x, y, s, f), max(0.8, w * s ** 0.5) * 0.9, (0.8 + 0.2 * al) * a, L))
        for P in outs:
            items.append(('s', P, lw * 0.8, a, L))
    elif mode == 'grey':
        for P in outs:
            items.append(('w', P, col or ASH, 0.75, L + 0.1))
            items.append(('s', P, lw, a, L + 0.4))
    elif mode == 'cast':
        for P in outs:
            items.append(('w', P, HIC, 0.75, L + 0.1))
            items.append(('s', P, lw, a, L + 0.4))
    elif mode == 'line':
        for P in outs:
            items.append(('s', P, lw, a, L + 0.4))
    elif mode == 'dotted':
        for P in outs:
            d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
            step = 14 * max(0.6, s)
            for t0 in np.arange(0, d[-1], step * 1.7):
                ts = np.linspace(t0, min(d[-1], t0 + step), 4)
                items.append(('s', np.column_stack([np.interp(ts, d, P[:, 0]), np.interp(ts, d, P[:, 1])]), lw * 0.8, a, L))
    elif mode == 'pale':
        for P in outs:
            items.append(('p', P, lw * 1.1, a, L))
    return items


def put(sk, F, x, y, s=1.0, f=1, mode='wash', layer=None, a=1.0, col=None, dur=0.5):
    """write the figure into a sketch at the cursor: it appears over dur seconds (occluder first, so nothing behind
    shows through while it inks)"""
    L = sk.layer if layer is None else layer
    t = sk.t
    its = figure_items(F, x, y, s, f, mode, L, a, col)
    n = len(its)
    for i, it in enumerate(its):
        kind = it[0]
        if kind == 'f':
            sk.items.append(it + (t, 0.0))
        elif kind in ('s', 'r', 'p'):
            sk.items.append(it + (t + dur * 0.1 + dur * 0.6 * i / max(1, n), dur * 0.3))
        else:
            sk.items.append(it + (t + dur * 0.5, dur * 0.5))
    sk.t = t + dur * 0.9
    return F


def anchor(F, name, x, y, s=1.0, f=1):
    px, py = F.anchors[name]
    return (x + f * px * s, y + py * s)


# ======================================================================= groups
def child_on_shoulders(sk, x, y, s=1.0, f=1, mode='wash', who='townsman', phase=0.0, layer=None):
    A = figure(who, 'walk', phase=phase)
    hx, hy = A.anchors['head']
    C = figure('child', 'seated', lean=0)
    L = sk.layer if layer is None else layer
    put(sk, A, x, y, s, f, mode, layer=L)
    put(sk, C, x + f * (hx - 6) * s, y + (hy + 20) * s, s * 0.9, f, mode, layer=L + 2)
    return A


def hand_in_hand(sk, x, y, s=1.0, f=1, mode='wash', who=('mother', 'boy'), view='back', gap=110, layer=None, pose='walk',
                 phase=0.0):
    L = sk.layer if layer is None else layer
    if view == 'back':
        A = figure(who[0], 'hand_out' if pose != 'push' else 'push', view='back', phase=phase)
        B = figure(who[1], 'hand_out', view='back', phase=phase)
        put(sk, A, x - gap * s / 2, y, s, 1, mode, layer=L)
        put(sk, B, x + gap * s / 2, y, s, -1, mode, layer=L + 1)
    else:
        A = figure(who[0], 'lead', phase=phase)
        B = figure(who[1], 'walk', phase=phase + 0.5)
        put(sk, B, x - f * gap * s, y, s, f, mode, layer=L)
        put(sk, A, x, y, s, f, mode, layer=L + 1)
    return A, B


def family(sk, x, y, s=1.0, f=1, mode='sil', n=3, pose='walk', phase=0.0, layer=None, held=('bundle', None, 'lamp'),
           gap=95, seed=0):
    rng = np.random.default_rng(seed)
    L = sk.layer if layer is None else layer
    whos = ['townsman', 'townswoman', 'child', 'old', 'servant']
    out = []
    for k in range(n):
        w = whos[k % len(whos)]
        F = figure(w, pose, phase=(phase + 0.27 * k) % 1.0, held=held[k % len(held)] if held else None)
        put(sk, F, x - f * k * gap * s, y + rng.uniform(-4, 4), s, f, mode, layer=L + k * 2)
        out.append(F)
    return out


def crowd(sk, x0, x1, y, n=10, s=0.6, mode='sil', seed=0, poses=('walk',), f=1, lamps=0, held=None, layer=None,
          depth=0.0):
    """a line of small walkers (three or four gaits): returns [(F, x, y, s)] (lamps: that many carry lamps, their
    flame anchors in F.anchors['flame'] for fx.lamp_items)"""
    rng = np.random.default_rng(seed)
    L = sk.layer if layer is None else layer
    whos = ['townsman', 'townswoman', 'old', 'servant', 'porter', 'child', 'townsman', 'townswoman']
    out = []
    xs = np.sort(rng.uniform(x0, x1, n))
    for k, x in enumerate(xs):
        w = whos[int(rng.integers(0, len(whos)))]
        pz = poses[int(rng.integers(0, len(poses)))]
        hd = 'lamp' if k < lamps else (held[int(rng.integers(0, len(held)))] if held else (
            'bundle' if rng.random() < 0.4 else None))
        F = figure(w, pz, phase=rng.uniform(0, 1), held=hd)
        ss = s * (1 + depth * rng.uniform(-1, 1))
        yy = y + depth * rng.uniform(-30, 30) * s
        put(sk, F, float(x), yy, ss, f, mode, layer=L + (k % 4) * 0.3)
        out.append((F, float(x), yy, ss))
    return out


# ======================================================================= animals
def mule(phase=0.0, pose='walk', kind='mule'):
    """a mule or donkey (side view facing +x): feet at y=0, about 200 px tall at the withers at s=1; long ears"""
    from shapely.geometry import Point
    F = Fig()
    F.animal = True
    F.cloth = (150, 132, 112) if kind == 'mule' else (160, 150, 138)
    hgt = 1.0 if kind == 'mule' else 0.85
    sc = 200 * hgt
    body = _hull([(-0.55 * sc, -0.95 * sc), (0.45 * sc, -1.0 * sc), (0.55 * sc, -0.7 * sc), (-0.6 * sc, -0.62 * sc),
                  (0.3 * sc, -0.55 * sc), (-0.4 * sc, -0.52 * sc)]).buffer(0.08 * sc)
    neck = _capsule_chain([(0.45 * sc, -0.85 * sc), (0.72 * sc, -1.25 * sc)], [0.16 * sc, 0.11 * sc])
    head = _capsule_chain([(0.7 * sc, -1.3 * sc), (0.98 * sc, -1.05 * sc)], [0.1 * sc, 0.075 * sc])
    ears = _capsule_chain([(0.66 * sc, -1.36 * sc), (0.58 * sc, -1.66 * sc)], [0.035 * sc, 0.012 * sc]).union(
        _capsule_chain([(0.72 * sc, -1.36 * sc), (0.7 * sc, -1.68 * sc)], [0.035 * sc, 0.012 * sc]))
    tail = _capsule_chain([(-0.66 * sc, -0.92 * sc), (-0.78 * sc, -0.6 * sc), (-0.76 * sc, -0.42 * sc)], [0.03 * sc, 0.02 * sc, 0.04 * sc])
    legs = []
    a = 2 * math.pi * phase
    for k, (lx, ph) in enumerate(((0.42, 0), (0.3, math.pi), (-0.45, math.pi), (-0.55, 0))):
        sw = (0.16 * math.sin(a + ph) if pose == 'walk' else 0.0)
        if pose == 'lie':
            legs.append(_capsule_chain([(lx * sc, -0.5 * sc), (lx * sc + 0.2 * sc, -0.08 * sc)], [0.06 * sc, 0.03 * sc]))
            continue
        top = np.array([lx * sc, -0.62 * sc])
        knee = top + np.array([sw * sc * 0.6, 0.3 * sc])
        hoof = np.array([lx * sc + sw * sc, -0.0 * sc - max(0, math.sin(a + ph)) * 0.05 * sc * (pose == 'walk')])
        legs.append(_capsule_chain([top, knee, hoof], [0.07 * sc, 0.035 * sc, 0.03 * sc]))
    parts = [body, neck, head, ears, tail] + legs
    if pose == 'lie':
        from shapely import affinity
        parts = [affinity.translate(p, 0, 0.42 * sc) for p in parts]
    for p in parts:
        F.parts.append(('body', p, None, 1))
    F.anchors.update(head=(0.85 * sc, -1.2 * sc), back=(0.0, -1.0 * sc), feet=(0.0, 0.0), harness=(0.5 * sc, -1.0 * sc))
    F.lines.append((np.array([(0.72 * sc, -1.28 * sc), (0.45 * sc, -1.0 * sc)]), 1.2, 0.5))     # a halter strap
    return F


def sheep(kind=0):
    """a sheep (side view facing +x), about 90 px tall at s=1: a woolly body, a small head, thin legs"""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    F = Fig()
    F.animal = True
    F.cloth = CREAMW
    sc = 100
    rng = np.random.default_rng(kind)
    wool = unary_union([Point(x * sc, y * sc).buffer(r * sc, 10) for x, y, r in
                        [(-0.35, -0.62, 0.22), (-0.1, -0.7, 0.24), (0.15, -0.68, 0.23), (0.32, -0.62, 0.2), (0.0, -0.52, 0.25)]])
    head = _capsule_chain([(0.48, -0.72), (0.66, -0.6)], [0.1, 0.07]) if False else _capsule_chain(
        [(0.46 * sc, -0.76 * sc), (0.66 * sc, -0.62 * sc)], [0.09 * sc, 0.065 * sc])
    legs = [_capsule_chain([(x * sc, -0.4 * sc), (x * sc + rng.uniform(-3, 3), 0)], [0.04 * sc, 0.025 * sc]) for x in (-0.32, -0.18, 0.18, 0.3)]
    for p in [wool, head] + legs:
        F.parts.append(('body', p, None, 1))
    F.anchors.update(feet=(0.0, 0.0), head=(0.6 * sc, -0.7 * sc))
    return F


def fish(kind=0):
    """a stranded fish or small sea creature in outline (lying on sand): kind 0 fish, 1 flatfish, 2 crab, 3 squid"""
    from shapely.geometry import Point
    F = Fig()
    F.animal = True
    F.cloth = (170, 170, 160)
    if kind == 0:
        body = _hull([(-60, -10), (40, -14), (60, -6), (40, 2), (-60, -2)]).buffer(10)
        tail = _hull([(-60, -6), (-92, -24), (-92, 12)])
        F.parts += [('body', body, None, 1), ('body', tail, None, 1)]
        F.lines.append((np.array([(30, -18), (30, 0)]), 1.0, 0.6))
    elif kind == 1:
        F.parts.append(('body', Point(0, -12).buffer(1).buffer(40, 12).intersection(_hull([(-50, -40), (50, -40), (50, 0), (-50, 0)])), None, 1))
        F.parts.append(('body', _hull([(-40, -10), (-70, -26), (-70, 4)]), None, 1))
    elif kind == 2:
        F.parts.append(('body', Point(0, -16).buffer(22, 12), None, 1))
        for sg in (-1, 1):
            for k in range(3):
                F.parts.append(('body', _capsule_chain([(sg * 16, -14 + k * 6), (sg * 40, -2 + k * 6)], [4, 2]), None, 1))
    else:
        F.parts.append(('body', _hull([(-40, -10), (20, -14), (34, -8), (20, -2), (-40, -6)]).buffer(6), None, 1))
        for k in range(4):
            F.parts.append(('body', _capsule_chain([(28, -8 + k * 2), (70, -14 + k * 8)], [3, 1.5]), None, 1))
    F.anchors['feet'] = (0.0, 0.0)
    return F


def mule_circle_items(u, centre, rx=150, ry=40, s=0.8, period=8.0, mode='sil', L=50, kind='donkey'):
    """the donkey walking its circle round the mill: in front of the mill on the near half of the circle, behind it
    (drawn at L - 3) on the far half. Returns items."""
    a = 2 * math.pi * (u / period)
    cx, cy = centre
    x = cx + rx * math.cos(a)
    y = cy + ry * math.sin(a)
    f = -1 if math.sin(a) > 0 else 1
    F = mule(phase=(u * 1.2) % 1.0, kind=kind)
    sc = s * (0.9 + 0.1 * math.sin(a))
    return figure_items(F, x, y, sc, f, mode, L if math.sin(a) > 0 else L - 3)


# ======================================================================= hands (F4)
def big_hand(sk, x, y, s=1.0, pose='write', dressing='young', ang=0.0, f=1, tool=None, layer=None, mode='wash', a=1.0,
             dur=0.6):
    """a big hand seen from the thumb side, the wrist at (x, y) reaching toward +x*f (ang radians tilts it). Drawn
    like an ink study: a palm that widens from the wrist to the knuckles, four tapered fingers fanned a little and
    jointed in three, the nearest ones overlapping the ones behind with their own contour, knuckle creases and
    fingernails, a thumb with its own outline over the palm, the far fingers in a little shadow; the sleeve over the
    wrist with its opening, folds and hem (dressing: 'young' a loose linen sleeve; 'old' a heavier, darker sleeve and
    knuckled, lined fingers; 'cuff19' a dark coat sleeve with a white shirt cuff; 'modern' a modern cuff; 'plain' a
    bare forearm with a rolled linen sleeve). tool: 'stylus' | 'pen' | 'brush' | 'nail' | 'charcoal' (held for
    writing: it passes under the index finger and the thumb), 'jug' (pouring), 'cup', 'pumice' (a holey stone on the
    hand), 'sandals'. Returns anchors: tip (the writing point), grip, palm."""
    from shapely.geometry import Point, LineString, Polygon
    from shapely.ops import unary_union
    sc = 140.0
    _sm = lambda *p: smooth(*p, n=10)
    old = dressing == 'old'
    L = sk.layer if layer is None else layer
    t0 = sk.t
    lw = 2.2 * s ** 0.5

    # ---------------------------------------------------------------- the hand (local units, wrist at 0, 0)
    palm = Polygon(_sm((0.02, -0.17), (0.42, -0.215), (0.86, -0.255), (0.99, -0.17), (1.01, -0.03), (0.98, 0.1),
                          (0.9, 0.2), (0.66, 0.225), (0.36, 0.205), (0.08, 0.16), (-0.02, 0.0), (0.02, -0.17))).buffer(0)
    bases = [(0.9, -0.19), (0.965, -0.07), (0.96, 0.055), (0.89, 0.165)]
    lens = [0.44, 0.48, 0.45, 0.35]
    rads = [0.077, 0.08, 0.075, 0.064]
    fan = [-8, -2, 4, 10]
    curl = {'write': (40, 60), 'hold': (62, 82), 'open': (2, 6), 'point': (72, 92), 'cup': (22, 32), 'pour': (60, 80),
            'tie': (30, 40), 'pinch': (35, 55), 'fist': (92, 112)}[pose]
    chains = []
    for i, ((bx, by), Lf, fa) in enumerate(zip(bases, lens, fan)):
        c1, c2 = curl
        if pose == 'point' and i == 0:
            c1, c2 = (0, 4)
        a1 = math.radians(fa + c1 * 0.6)
        p0 = np.array([bx, by])
        p1 = p0 + np.array([math.cos(a1), math.sin(a1)]) * Lf * 0.45
        a2 = a1 + math.radians(c2 * 0.7)
        p2 = p1 + np.array([math.cos(a2), math.sin(a2)]) * Lf * 0.31
        a3 = a2 + math.radians(c2 * 0.5)
        p3 = p2 + np.array([math.cos(a3), math.sin(a3)]) * Lf * 0.24
        chains.append([p0, p1, p2, p3])
    if pose in ('write', 'pinch') and tool in ('stylus', 'pen', 'brush', 'nail', 'charcoal', None):
        # the writing grip: the index presses the shaft from above, the middle finger supports it from below
        chains[0] = [np.array(bases[0]), np.array([1.1, -0.165]), np.array([1.175, -0.035]), np.array([1.075, 0.075])]
        chains[1] = [np.array(bases[1]), np.array([1.15, 0.0]), np.array([1.2, 0.13]), np.array([1.1, 0.21])]
    fingers = []
    for i, ch in enumerate(chains):
        r = rads[i] * (1.1 if old else 1.0)
        fingers.append(_capsule_chain(ch, [r, r * 0.93, r * 0.86, r * 0.74], res=10))
    th_tip = {'write': ((0.62, -0.12), (0.9, 0.005)), 'pinch': ((0.62, -0.12), (0.9, 0.005)),
              'hold': ((0.62, -0.23), (0.9, -0.15)), 'fist': ((0.62, -0.23), (0.88, -0.14)),
              'pour': ((0.62, -0.23), (0.9, -0.16)), 'tie': ((0.64, -0.24), (0.9, -0.2)),
              'open': ((0.6, -0.27), (0.88, -0.31)), 'cup': ((0.58, -0.31), (0.83, -0.41)),
              'point': ((0.62, -0.17), (0.88, -0.09))}[pose]
    th = [np.array([0.3, -0.07]), np.array(th_tip[0]) + (0.02, 0.03), np.array(th_tip[1])]
    thumb = _capsule_chain([th[0], th[0] + (th[1] - th[0]) * 0.5, th[1], th[2]], [0.13, 0.11, 0.088, 0.066], res=10)
    fore = _capsule_chain([(-1.6, 0.0), (-0.8, -0.01), (-0.25, -0.02), (0.08, -0.02)], [0.25, 0.22, 0.178, 0.16], res=10)
    hand_u = unary_union([palm, thumb] + fingers).buffer(0.006)
    skin_u = unary_union([hand_u, fore])

    T = lambda P: rot(np.column_stack([x + f * np.asarray(P)[:, 0] * sc * s, y + np.asarray(P)[:, 1] * sc * s]), (x, y), ang)
    items = []

    def ring(g, kind, *rest, area=1e-4):
        for P in _coords(g, area):
            items.append((kind, T(P)) + rest)

    def lines(g, w, al, Ly, tt, dd):
        if g is None or g.is_empty:
            return
        gs = list(g.geoms) if hasattr(g, 'geoms') else [g]
        for q in gs:
            if q.geom_type == 'LineString' and q.length > 0.012:
                items.append(('s', T(np.asarray(q.coords)), w, al, Ly, tt, dd))
            elif q.geom_type in ('MultiLineString', 'GeometryCollection'):
                lines(q, w, al, Ly, tt, dd)

    # occluder, skin, shade
    ring(skin_u, 'f', 1.0, L, t0, 0.0)
    if mode == 'wash':
        ring(skin_u, 'w', SKIN, 0.52 if not old else 0.6, L + 0.1, t0 + dur * 0.5, dur * 0.4)
        back = unary_union(fingers[2:]).difference(unary_union(fingers[:2] + [thumb]))
        ring(back, 'w', UMBERW, 0.2, L + 0.12, t0 + dur * 0.55, dur * 0.35)
        under = hand_u.intersection(Polygon([(-0.1, 0.1), (1.6, 0.13), (1.6, 0.6), (-0.1, 0.6)]))
        ring(under, 'w', UMBERW, 0.13, L + 0.13, t0 + dur * 0.55, dur * 0.35)
        ring(Point(0.6, -0.12).buffer(0.2, 12).intersection(palm), 'w', HIC, 0.25, L + 0.14, t0 + dur * 0.6, dur * 0.3)
    ring(skin_u, 's', lw, a, L + 0.4, t0 + dur * 0.1, dur * 0.4)
    # the nearer fingers' contours where they lie over the ones behind; the thumb's contour over the palm
    core = palm.buffer(-0.035)
    for j in range(3):
        behind = unary_union(fingers[j + 1:]).buffer(0.004)
        lines(fingers[j].boundary.intersection(behind).difference(core), lw * 0.62, 0.75 * a, L + 0.38, t0 + dur * 0.3, dur * 0.3)
    beyond = Polygon([(th[1][0] - 0.1, -2), (3, -2), (3, 2), (th[1][0] - 0.1, 2)])     # the thumb shows past its first joint
    lines(thumb.boundary.intersection(unary_union([palm] + fingers).buffer(-0.004)).intersection(beyond), lw * 0.75,
          0.85 * a, L + 0.38, t0 + dur * 0.3, dur * 0.3)
    # the soft crease of the thumb's root on the palm
    items.append(('s', T(_curve(th[0] + (0.05, 0.1), th[1] + (-0.08, 0.08), 0.12, 8)), lw * 0.4, 0.3 * a, L + 0.39,
                  t0 + dur * 0.45, 0.15))
    # knuckle creases and nails
    for i, ch in enumerate(chains + [th]):
        isth = i == 4
        r = (rads[i] if not isth else 0.075) * (1.1 if old else 1.0)
        al_ = (0.42 if i < 2 or isth else 0.28) * a
        joints = ch[1:3] if not isth else ch[1:2]
        for k_, j in enumerate(joints):
            prev, nxt = np.asarray(ch[k_], float), np.asarray(j, float)
            d = nxt - prev
            d = d / (np.hypot(*d) + 1e-9)
            n_ = np.array([d[1], -d[0]])
            c = nxt + n_ * r * 0.15
            P = np.array([c - n_ * r * 0.6 - d * 0.012, c - d * 0.02, c + n_ * r * 0.6 - d * 0.012])
            items.append(('s', T(P), lw * 0.42, al_, L + 0.39, t0 + dur * 0.45, 0.12))
        a_, b_ = np.asarray(ch[-2], float), np.asarray(ch[-1], float)
        d = b_ - a_
        Ld = np.hypot(*d) + 1e-9
        d = d / Ld
        n_ = np.array([d[1], -d[0]])          # the back of the finger (the side away from the curl)
        if i < 2 or isth or pose in ('open', 'cup', 'point'):
            c = b_ - d * r * 0.25 + n_ * r * 0.42
            nl, nw = r * 1.0, r * 0.38
            NP = np.array([c + d * nl * math.cos(q) * 0.5 + n_ * nw * math.sin(q) for q in np.linspace(0, 2 * math.pi, 14)])
            if mode == 'wash':
                items.append(('w', T(NP), HIC, 0.35, L + 0.15, t0 + dur * 0.6, 0.2))
            items.append(('s', T(np.vstack([NP, NP[:1]])), lw * 0.4, 0.5 * a, L + 0.39, t0 + dur * 0.5, 0.15))
    if old:
        for k in range(4):
            bx, by = bases[k]
            items.append(('s', T(arc(bx - 0.02, by, 0.045, 0.035, 200, 330, 7)), lw * 0.45, 0.55 * a, L + 0.39, t0 + dur * 0.4, 0.1))
        for k in range(3):       # the tendons on the back of an old hand
            P = _curve((0.16, -0.13 + 0.03 * k), (0.84, -0.2 + 0.11 * k), 0.03, 8)
            items.append(('s', T(P), lw * 0.35, 0.22 * a, L + 0.37, t0 + dur * 0.45, 0.2))
    # the wrist crease where the hand meets the forearm
    items.append(('s', T(_curve((0.02, 0.08), (0.12, 0.17), -0.1, 6)), lw * 0.4, 0.35 * a, L + 0.39, t0 + dur * 0.5, 0.1))

    # ---------------------------------------------------------------- the tool
    tip = grip = None
    toolg = None
    tcol = None
    if tool in ('stylus', 'pen', 'brush', 'nail', 'charcoal'):
        g0 = np.array([0.95, 0.02])
        tip = g0 + np.array([0.5, 0.62])
        top = g0 - np.array([0.42, 0.6])
        wdt = {'stylus': 0.035, 'pen': 0.03, 'brush': 0.045, 'nail': 0.03, 'charcoal': 0.05}[tool]
        toolg = LineString([top, tip - (tip - top) * 0.04]).buffer(wdt).union(
            LineString([tip - (tip - top) * 0.1, tip]).buffer(wdt * 0.45))
        tcol = {'stylus': BRONZE, 'pen': WOOD, 'brush': WOOD, 'nail': IRON, 'charcoal': (60, 52, 46)}[tool]
        if tool == 'brush':
            toolg = toolg.union(_hull([tip - (0.06, 0.08), tip + (0.05, 0.02), tip + (0.02, 0.12)]).buffer(0.02))
        grip = g0
    elif tool == 'jug':
        c = np.array([0.9, 0.55])
        toolg = Point(*c).buffer(0.38, 14).union(LineString([c + (0.2, -0.28), c + (0.62, -0.1)]).buffer(0.08))
        tcol = TERRA
        tip = c + (0.66, -0.08)
    elif tool == 'cup':
        c = np.array([1.0, -0.36])
        toolg = _hull([c + (-0.3, -0.3), c + (0.3, -0.3), c + (0.2, 0.1), c + (-0.2, 0.1)]).buffer(0.03)
        tcol = BRONZE
        tip = c
    elif tool == 'pumice':
        c = np.array([0.62, -0.42])
        toolg = Polygon(_sm(*[(c[0] + 0.26 * math.cos(q) * (1 + 0.08 * math.sin(3 * q)),
                                  c[1] + 0.22 * math.sin(q) * (1 + 0.1 * math.cos(2 * q))) for q in np.linspace(0, 2 * math.pi, 13)])).buffer(0)
        tcol = (220, 216, 208)
        tip = c
    elif tool == 'sandals':
        toolg = _hull([(0.4, 0.2), (1.3, 0.14), (1.3, 0.32), (0.4, 0.36)]).buffer(0.04)
        tcol = (120, 90, 60)
    if toolg is not None:
        Lt = L + 0.5
        for P in _coords(toolg, 1e-4):
            Q = T(P)
            items += [('f', Q, 1.0, Lt, t0, 0.0), ('w', Q, tcol, 0.62, Lt + 0.05, t0 + dur * 0.5, dur * 0.4),
                      ('s', Q, lw * 0.8, a, Lt + 0.1, t0 + dur * 0.3, dur * 0.3)]
        if tool == 'pumice':
            rng = np.random.default_rng(5)
            for k in range(9):
                q = np.array([0.62, -0.42]) + np.array([math.cos(k * 1.3), math.sin(k * 1.9)]) * rng.uniform(0.05, 0.17)
                rr = rng.uniform(0.018, 0.035)
                items.append(('k', T(ellpoly(q[0], q[1], rr, rr * 0.8, 8)), 0.55 * a, Lt + 0.1, t0 + dur * 0.5, 0.1))
            items.append(('w', T(np.asarray(toolg.exterior.coords)[::1] + (0.0, 0.0)), UMBERW, 0.12, Lt + 0.06, t0 + dur * 0.6, 0.2))
        if tool in ('stylus', 'pen', 'brush', 'nail', 'charcoal'):
            # the thumb and the index finger close over the shaft
            near = unary_union([thumb, fingers[0]]) if pose in ('write', 'pinch') else thumb
            R = toolg.buffer(0.14)
            over = near.intersection(R)
            Lo = L + 0.62
            ring(over, 'f', 1.0, Lo, t0, 0.0)
            if mode == 'wash':
                ring(over, 'w', SKIN, 0.52 if not old else 0.6, Lo + 0.02, t0 + dur * 0.55, dur * 0.35)
            lines(near.boundary.intersection(R.buffer(0.004)), lw * 0.85, a, Lo + 0.05, t0 + dur * 0.5, dur * 0.25)
            if pose in ('write', 'pinch'):
                lines(fingers[0].boundary.intersection(thumb).intersection(R), lw * 0.6, 0.7 * a, Lo + 0.05, t0 + dur * 0.5, 0.2)

    # ---------------------------------------------------------------- the sleeve
    Ls = L + 0.7
    scol = {'young': LINEN, 'old': (120, 100, 84), 'cuff19': (60, 56, 54), 'modern': (110, 116, 124), 'plain': LINEN}[dressing]
    if dressing == 'plain':
        # a bare forearm; a linen sleeve rolled up to the elbow
        roll = Polygon(_sm((-1.95, -0.31), (-0.95, -0.31), (-0.82, -0.27), (-0.79, 0.0), (-0.82, 0.27), (-0.95, 0.31),
                              (-1.95, 0.33), (-1.95, -0.31))).buffer(0)
        ring(roll, 'f', 1.0, Ls, t0, 0.0)
        if mode == 'wash':
            ring(roll, 'w', scol, 0.55, Ls + 0.05, t0 + dur * 0.5, dur * 0.4)
        ring(roll, 's', lw, a, Ls + 0.1, t0, dur * 0.3)
        for k in range(2):        # the rolls
            xx = -0.9 - 0.11 * k
            items.append(('s', T(_curve((xx, -0.28), (xx + 0.015, 0.29), -0.06, 8)), lw * 0.6, 0.6 * a, Ls + 0.1, t0, 0.2))
        items.append(('s', T(_curve((-1.35, -0.22), (-1.15, 0.2), 0.06, 8)), lw * 0.45, 0.35 * a, Ls + 0.1, t0, 0.2))
        # the forearm's long muscle line
        items.append(('s', T(_curve((-0.7, -0.08), (-0.15, -0.06), -0.04, 8)), lw * 0.4, 0.25 * a, L + 0.39, t0 + dur * 0.4, 0.2))
    else:
        sw = {'young': 0.25, 'old': 0.29, 'cuff19': 0.235, 'modern': 0.225}[dressing]
        xe = -0.16 if dressing != 'cuff19' else -0.3
        if dressing == 'cuff19':
            # the white shirt cuff shows past the coat sleeve
            cuff = Polygon(_sm((-0.42, -0.2), (-0.12, -0.2), (-0.08, 0.0), (-0.12, 0.2), (-0.42, 0.21), (-0.42, -0.2))).buffer(0)
            ring(cuff, 'f', 1.0, Ls - 0.05, t0, 0.0)
            if mode == 'wash':
                ring(cuff, 'w', CREAMW, 0.75, Ls - 0.03, t0 + dur * 0.5, 0.2)
            ring(cuff, 's', lw * 0.85, a, Ls - 0.02, t0, 0.2)
            items.append(('k', T(ellpoly(-0.2, -0.05, 0.03, 0.03, 10)), 0.8 * a, Ls - 0.02, t0 + dur * 0.5, 0.1))
        bell = 1.1 if dressing in ('young', 'old') else 1.0
        sl = Polygon(_sm((-1.95, -sw * 0.96), (-0.9, -sw * 1.0), (xe - 0.03, -sw * bell), (xe + 0.04, -sw * 0.6),
                            (xe + 0.06, 0.0), (xe + 0.04, sw * 0.62), (xe - 0.03, sw * bell * 1.02), (-0.8, sw * 1.07),
                            (-1.95, sw * 1.0), (-1.95, -sw * 0.96))).buffer(0)
        ring(sl, 'f', 1.0, Ls, t0, 0.0)
        if mode == 'wash':
            ring(sl, 'w', scol, 0.58, Ls + 0.05, t0 + dur * 0.5, dur * 0.4)
            # the fold shadow along the sleeve's underside
            ring(sl.intersection(Polygon([(-2.1, sw * 0.35), (0, sw * 0.4), (0, 1), (-2.1, 1)])), 'w', UMBERW, 0.16,
                 Ls + 0.06, t0 + dur * 0.55, dur * 0.3)
        ring(sl, 's', lw, a, Ls + 0.1, t0, dur * 0.3)
        # the opening: a dark crescent of the sleeve's inside round the wrist
        if dressing in ('young', 'old'):
            # a hem band just behind the opening
            items.append(('s', T(_curve((xe - 0.12, -sw * 0.98), (xe - 0.1, sw * 1.0), -0.07, 10)), lw * 0.55, 0.5 * a, Ls + 0.1,
                          t0, 0.2))
        # folds: soft diagonals bunched toward the wrist
        for k in range(4):
            xa_ = -0.32 - 0.26 * k
            P = _curve((xa_, -sw * 0.88), (xa_ - 0.22, sw * (0.55 + 0.15 * (k % 2))), 0.09 * (1 if k % 2 else -1), 8)
            items.append(('s', T(P), lw * 0.5, (0.42 if k < 2 else 0.3) * a, Ls + 0.1, t0 + dur * 0.2, 0.2))
        if dressing == 'modern':
            items.append(('k', T(ellpoly(xe - 0.1, sw * 0.6, 0.028, 0.028, 10)), 0.8 * a, Ls + 0.1, t0 + dur * 0.5, 0.1))
    sk.items += items
    sk.t = t0 + dur * 0.9
    an = dict(tip=tuple(T(np.array([tip]))[0]) if tip is not None else None, grip=tuple(T(np.array([grip]))[0]) if grip is not None else None,
              palm=tuple(T(np.array([(0.55, -0.05)]))[0]))
    return an
