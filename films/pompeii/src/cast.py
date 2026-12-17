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
         'steer' 'knock' 'arms_spread' 'sit_ground' 'raise_hands' 'peel' 'listen' 'climb_out' 'pass_up' 'shield_head'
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
    'steer': dict(lean=-8, head=0, na=(40, 20), fa=(52, 18), nl=(16, 0), fl=(-16, 0)),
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
    rl = np.array([0.058, 0.042, 0.028, 0.02]) * sc * build ** 0.5
    near_leg = _capsule_chain(leg(*P['nl']), rl)
    far_leg = _capsule_chain(leg(*P['fl']), rl * 0.97)
    # torso
    tw = 0.075 * sc * build * (0.85 if child else 1.0)
    from shapely.geometry import Polygon
    perp = np.array([math.cos(math.radians(lean)), math.sin(math.radians(lean))])
    torso = _hull([hip + perp * tw * 0.95, hip - perp * tw * 0.9, sh + perp * tw * 1.05, sh - perp * tw * 0.95,
                   neck + perp * 0.02 * sc, neck - perp * 0.02 * sc]).buffer(tw * 0.25)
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
    ra = np.array([0.036, 0.029, 0.021, 0.018]) * sc * build ** 0.6
    sh_n = sh + np.array([0.012 * sc, 0.01 * sc])
    sh_f = sh + np.array([-0.012 * sc, 0.0])
    near_pts = arm(*P['na'], sh_n)
    far_pts = arm(*P['fa'], sh_f)
    near_arm = _capsule_chain(near_pts, ra)
    far_arm = _capsule_chain(far_pts, ra * 0.95)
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
    if dress == 'modern':
        garment = garment.union(near_leg.buffer(0.004 * sc)).union(far_leg.buffer(0.004 * sc))
    F.parts += [('far', far_leg, None, 0), ('far', far_arm, None, 1), ('body', torso, None, 2), ('garment', garment, None, 3),
                ('near', near_leg, None, 3.5), ('head', head_g, None, 4), ('near', near_arm, None, 5)]
    # hair (back of head), veil
    hair_g = Point(*(hc - np.array([hr * 0.25, hr * 0.15]))).buffer(hr * 0.9, 16).intersection(head_g)
    if not veil:
        F.parts.append(('hair', hair_g, hair, 4.2))
    if veil:
        vp = [hc + np.array([hr * 0.2, -hr * 1.1]), hc + np.array([-hr * 1.3, -hr * 0.7]), sh - perp * tw * 1.4,
              sh + np.array([-0.01 * sc, 0.1 * sc]), hc + np.array([hr * 0.5, -hr * 0.6])]
        F.parts.append(('veil', _round(_hull(vp).buffer(hr * 0.12), hr * 0.4), None, 4.5))
    if pillow:
        pc = hc + np.array([0, -hr * 1.05])
        F.parts.append(('prop', Point(*pc).buffer(1, 8).buffer(hr * 1.1).intersection(
            _hull([pc + (-hr * 1.5, -hr * 0.5), pc + (hr * 1.5, -hr * 0.5), pc + (hr * 1.4, hr * 0.5), pc + (-hr * 1.4, hr * 0.5)])),
            LINEN, 6))
        F.lines.append((np.array([pc + (-hr * 0.9, hr * 0.4), hc + (hr * 0.4, hr * 0.9)]), 1.6, 0.9))
    if dress in ('tunic', 'long', 'toga', 'cloak'):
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
        legs.append(_capsule_chain([hp, knee, ank, foot], np.array([0.056, 0.04, 0.028, 0.026]) * sc * build ** 0.5))
    torso = _hull([(-hw * 1.15, hip_y + 0.02 * sc), (hw * 1.15, hip_y + 0.02 * sc), (-sw, sh_y + 0.015 * sc), (sw, sh_y + 0.015 * sc),
                   (-0.035 * sc, neck[1]), (0.035 * sc, neck[1])]).buffer(0.018 * sc)
    head_g = Point(*hc).buffer(hr, 18)
    if turn:
        head_g = Point(*hc).buffer(hr, 18)
    arms = []
    L_ua, L_fa = (0.18 if not child else 0.15) * sc, (0.155 if not child else 0.13) * sc
    hands = {}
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
        arms.append(_capsule_chain([s0, el, wr, hd], np.array([0.036, 0.03, 0.022, 0.02]) * sc * build ** 0.6))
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
        garment = _round(_hull(gp), 0.04 * sc) if dress == 'cloak' else _round(_hull(gp), 0.02 * sc)
    if seated:
        legs = []
    F.parts += [('far', g, None, 0) for g in legs] + [('body', torso, None, 2), ('garment', garment, None, 3)]
    for g in arms:
        F.parts.append(('near', g, None, 5))
    F.parts.append(('head', head_g, None, 4))
    if not veil:
        F.parts.append(('hair', head_g.buffer(-hr * 0.04), hair, 4.2))
    if veil:
        vg = head_g.buffer(hr * 0.14).union(_hull([hc + (-hr * 0.9, 0), hc + (hr * 0.9, 0), (-sw * 1.15, sh_y + 0.14 * sc),
                                                    (sw * 1.15, sh_y + 0.14 * sc)]))
        F.parts.append(('veil', _round(vg, hr * 0.5), None, 4.5))
    if pillow:
        pc = hc + np.array([0, -hr * 0.95])
        F.parts.append(('prop', _hull([pc + (-hr * 1.5, -hr * 0.4), pc + (hr * 1.5, -hr * 0.4), pc + (hr * 1.35, hr * 0.5),
                                       pc + (-hr * 1.35, hr * 0.5)]).buffer(hr * 0.2), LINEN, 6))
        F.lines.append((np.array([pc + (-hr * 1.2, hr * 0.3), hc + (-hr * 0.9, hr * 0.6)]), 1.6, 0.9))
        F.lines.append((np.array([pc + (hr * 1.2, hr * 0.3), hc + (hr * 0.9, hr * 0.6)]), 1.6, 0.9))
    if dress in ('tunic', 'long', 'toga', 'cloak') and not seated:
        F.lines.append((np.array([(-hw * 1.2, hip_y), (hw * 1.2, hip_y)]), 1.3, 0.7))
        for k in (-0.6, 0.0, 0.6):
            F.lines.append((np.array([(k * hw, hip_y + 0.03 * sc), (k * hwid * 0.9, hem_y - 0.02 * sc)]), 1.0, 0.45))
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
    if mode in ('wash', 'grey', 'cast'):
        for P in outs:
            items.append(('f', P, 1.0, L))
    if mode == 'wash':
        cloth = F.cloth
        if not F.animal:
            from shapely.ops import unary_union as _uu
            cover = _uu([g for (r, g, c, z) in F.parts if r in ('garment', 'veil')])
            for role, g, wc, z in sorted(F.parts, key=lambda p: p[3]):
                gg = g
                if role in ('near', 'far', 'body', 'head') and z < 5:
                    gg = g.difference(cover)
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
            # the near arm and the far leg read through a darker tone and a contour line where they cross the body
            for role, g, wc, z in F.parts:
                if role == 'far':
                    for P in _coords(g):
                        items.append(('w', _tf(P, x, y, s, f), UMBERW, 0.18, L + 0.12))
                if role == 'near' and z >= 5:
                    for P in _coords(g):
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
    elif mode == 'sil':
        for P in outs:
            items.append(('k', P, 0.9 * a, L))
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
    """a big hand seen from the side, the wrist at (x, y) reaching toward +x*f (ang radians tilts it). Five tapered
    fingers built like the figures' limbs, a sleeve (dressing: 'young' a plain linen sleeve; 'old' a heavier, darker
    sleeve and knuckled fingers; 'cuff19' a nineteenth-century cuff; 'modern' a modern cuff; 'plain' bare forearm).
    tool: 'stylus' | 'pen' | 'brush' | 'nail' | 'charcoal' (held for writing), 'jug' (pouring), 'cup', 'pumice'
    (a holey stone on the open palm), 'sandals'. Returns anchors: tip (the writing point), grip, palm."""
    from shapely.geometry import Point, LineString
    from shapely.ops import unary_union
    sc = 140.0
    old = dressing == 'old'
    parts = []
    palm_c = np.array([0.55, -0.05])
    palm = _hull([(0.2, -0.22), (0.78, -0.3), (0.92, -0.05), (0.78, 0.18), (0.25, 0.14)]).buffer(0.06)
    parts.append(palm)
    # finger specs: base point, angles (deg, from +x), lengths
    curl = {'write': (40, 60), 'hold': (60, 80), 'open': (0, 5), 'point': (70, 90), 'cup': (20, 30), 'pour': (60, 80),
            'tie': (30, 40), 'pinch': (35, 55), 'fist': (90, 110)}[pose]
    bases = [(0.9, -0.24), (0.96, -0.1), (0.95, 0.04), (0.88, 0.16)]
    lens = [0.42, 0.46, 0.43, 0.34]
    for i, ((bx, by), L) in enumerate(zip(bases, lens)):
        c1, c2 = curl
        if pose == 'point' and i == 0:
            c1, c2 = (0, 4)
        a1 = math.radians(-6 + i * 6 + c1 * 0.6)
        p1 = np.array([bx, by]) + np.array([math.cos(a1), math.sin(a1)]) * L * 0.45
        a2 = a1 + math.radians(c2 * 0.7)
        p2 = p1 + np.array([math.cos(a2), math.sin(a2)]) * L * 0.32
        a3 = a2 + math.radians(c2 * 0.5)
        p3 = p2 + np.array([math.cos(a3), math.sin(a3)]) * L * 0.23
        r = 0.068 * (1.12 if old else 1.0)
        parts.append(_capsule_chain([(bx, by), p1, p2, p3], [r, r * 0.92, r * 0.85, r * 0.75], res=8))
    # thumb
    tb = np.array([0.42, -0.24])
    ta = math.radians(-60 + (curl[0] * 0.5))
    t1 = tb + np.array([math.cos(ta), math.sin(ta)]) * 0.25
    t2 = t1 + np.array([math.cos(ta + 0.5), math.sin(ta + 0.5)]) * 0.2
    parts.append(_capsule_chain([tb, t1, t2], [0.085, 0.075, 0.062], res=8))
    wrist = _capsule_chain([(-0.3, -0.04), (0.25, -0.04)], [0.17, 0.15])
    parts.append(wrist)
    hand_u = unary_union(parts).buffer(0.01)
    sleeve = None
    if dressing != 'plain':
        sw = {'young': 0.22, 'old': 0.27, 'cuff19': 0.2, 'modern': 0.19}[dressing]
        sleeve = _hull([(-1.4, -sw - 0.04), (-0.18, -sw), (-0.18, sw), (-1.4, sw + 0.06)]).buffer(0.03)
    T = lambda P: rot(np.column_stack([x + f * np.asarray(P)[:, 0] * sc * s, y + np.asarray(P)[:, 1] * sc * s]), (x, y), ang)
    L = sk.layer if layer is None else layer
    t0 = sk.t
    items = []
    lw = 2.2 * s ** 0.5
    tip = grip = None
    toolg = None
    tcol = None
    if tool in ('stylus', 'pen', 'brush', 'nail', 'charcoal'):
        g0 = np.array([0.95, 0.02])
        tip = g0 + np.array([0.5, 0.62])
        top = g0 - np.array([0.42, 0.6])
        wdt = {'stylus': 0.035, 'pen': 0.03, 'brush': 0.045, 'nail': 0.03, 'charcoal': 0.05}[tool]
        toolg = LineString([top, tip]).buffer(wdt)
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
        toolg = Point(*c).buffer(0.26, 10)
        tcol = (220, 216, 208)
        tip = c
    elif tool == 'sandals':
        toolg = _hull([(0.4, 0.2), (1.3, 0.14), (1.3, 0.32), (0.4, 0.36)]).buffer(0.04)
        tcol = (120, 90, 60)
    occ_shape = unary_union([hand_u] + ([sleeve] if sleeve is not None else []))
    for P in _coords(occ_shape, 1e-4):
        items.append(('f', T(P), 1.0, L, t0, 0.0))
    if toolg is not None:
        for P in _coords(toolg, 1e-4):
            Q = T(P)
            items += [('f', Q, 1.0, L + 0.5, t0, 0.0), ('w', Q, tcol, 0.6, L + 0.55, t0 + dur * 0.5, dur * 0.4),
                      ('s', Q, lw * 0.8, a, L + 0.6, t0 + dur * 0.3, dur * 0.3)]
        if tool == 'pumice':
            for k in range(7):
                q = np.array([0.62, -0.42]) + np.array([math.cos(k * 1.3), math.sin(k * 1.9)]) * 0.15
                items.append(('s', T(ellpoly(q[0], q[1], 0.03, 0.025, 8)), 1.0, a, L + 0.6, t0 + dur * 0.5, 0.1))
    hcol = SKIN if mode == 'wash' else None
    for P in _coords(hand_u, 1e-4):
        Q = T(P)
        if mode == 'wash':
            items.append(('w', Q, SKIN, 0.5 if not old else 0.58, L + 0.1, t0 + dur * 0.5, dur * 0.4))
        items.append(('s', Q, lw, a, L + 0.4, t0 + dur * 0.1, dur * 0.4))
    for g in parts[1:6]:
        for P in _coords(g, 1e-4):
            items.append(('s', T(P), lw * 0.45, 0.45 * a, L + 0.35, t0 + dur * 0.3, dur * 0.3))
    if old:
        for k in range(4):
            bx, by = bases[k]
            items.append(('s', T(arc(bx + 0.05, by, 0.04, 0.03, 200, 340, 6)), 1.0, 0.6, L + 0.4, t0 + dur * 0.4, 0.1))
    if sleeve is not None:
        for P in _coords(sleeve, 1e-4):
            Q = T(P)
            scol = {'young': LINEN, 'old': (120, 100, 84), 'cuff19': (60, 56, 54), 'modern': (110, 116, 124)}[dressing]
            items += [('w', Q, scol, 0.55, L + 0.2, t0 + dur * 0.5, dur * 0.4), ('s', Q, lw, a, L + 0.45, t0, dur * 0.3)]
        if dressing == 'cuff19':
            items.append(('s', T(np.array([(-0.22, -0.22), (-0.22, 0.22)])), lw, a, L + 0.5, t0, 0.2))
            items.append(('w', T(_hull([(-0.36, -0.24), (-0.2, -0.24), (-0.2, 0.24), (-0.36, 0.24)]).exterior.coords), CREAMW, 0.7,
                          L + 0.25, t0 + dur * 0.5, 0.2))
        for k in range(3):
            items.append(('s', T(np.array([(-1.2 + 0.3 * k, -0.18), (-1.0 + 0.3 * k, 0.16)])), 1.0, 0.4, L + 0.45, t0, 0.2))
    sk.items += items
    sk.t = t0 + dur * 0.9
    an = dict(tip=tuple(T(np.array([tip]))[0]) if tip is not None else None, grip=tuple(T(np.array([grip]))[0]) if grip is not None else None,
              palm=tuple(T(np.array([palm_c]))[0]))
    return an
