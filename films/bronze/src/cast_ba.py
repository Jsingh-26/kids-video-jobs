"""Lost Worlds film 2 (The Bronze Age Collapse): the figures. Built on the house rig (cast.py: tapered limbs unioned into
one outline, natural elbows via cast._safe_bend) with this film's dress, headgear and arms added as parts.

    F = fig(kind, pose='stand', phase=0.0, **kw)          build (cached); feet at (0, 0), facing +x, 300 px tall at s=1
    put(sk, F, x, y, s=1.0, f=1, mode=None, layer=None, a=1.0, dur=0.5)   draw into a sketch (inks in over dur)
    fig_items(F, x, y, s=1.0, f=1, mode=None, L=50, a=1.0)                 dynamic items (one frame)
    anchor(F, name, x, y, s, f)  a named point (head, top, hand_n, hand_f, hip, shoulder, feet)

kind  (default mode in brackets)
  Egyptians, profile relief figures (mode 'relief' on a wall, 'wash' live):
    'eg_soldier'  kilt, wig, bare chest, spear + shield     'eg_archer'  kilt, wig, a bow
    'pharaoh'     kilt and the tall war crown; NO face, only ever profile and small (also see chariot)
  Sea Peoples, silhouettes with their headgear only (mode 'sil'):
    'sea_warrior' feathered crown, round shield, long sword  'sea_horned' horned helmet, round shield, long sword
    'sea_sailor'  feathered crown, no shield                  'sea_woman' (veiled, long dress)  'sea_child'
    'sea_old'     an old man with a staff
  'scribe'    a Mycenaean scribe (wash) seated, pressing a stylus into a leaf tablet (pose 'press' / 'write')
  'hittite'   Hittite man in profile: tall conical cap, long robe, upturned shoes (wash)
  'porter'    harbour porter (wash): held='jar' (pose 'shoulder_jar'), held='ingot' (pose 'shoulder'), 'sack'
  'refugee_man' | 'refugee_woman' | 'refugee_child'  bundles (sil or wash)
  'rower'     seated at an oar (pose 'row', phase 0..1 is the stroke)
pose  'stand' 'walk' (phase 0..1) 'run' plus per kind: 'spear' 'shield_up' 'draw_bow' 'aim' 'sword_up' 'charge'
      'point' 'press' 'write' 'shoulder' 'shoulder_jar' 'carry' 'staff' 'row' 'fall' (a silhouette tipping
      over: only ever small and wide) 'look_up' 'kneel' 'raise_hands' and every cast.py side pose.
mode  'sil' 'wash' 'line' 'relief' (carved: stone washed, painted thinly, a shadow sliver at lower right) 'pale'

Groups and scenes (dynamic; u = scene time in seconds):
  walk_items(kind, u, x, y, s, f, speed=60, L, mode, **kw)   one walker moving at speed px/s (gait locked to it)
  column_items(u, x, y, s, f, kinds, gap=110, speed=50, L, mode, seed)  a file of walkers
  chariot_items(u, x, y, s=1, f=1, L=50, mode='wash', speed=0, gallop=True)  pharaoh drawing a bow in a chariot,
       two horses galloping (reins tied round his waist, as on the reliefs)
  family_cart_items(u, x, y, s, f, L, speed=36)   Sea Peoples families: an ox-cart with a woman and two children
       riding, a man with a staff and a boy walking beside; all silhouettes
  refugees_items(u, gate_x, y, s, f=1, L=50, n=9, speed=40)  a column with carts leaving a gate
       (draw the gate first with gate(sk, x, y, s)); figures come out of the gate opening
  rowers_items(u, x, y, s, f=1, n=8, L=50, mode='sil', rate=0.6)  a hull section with n rowers pulling together
  warriors_items(u, x, y, s, f, n=5, L, seed)  a band of Sea Peoples warriors standing (shields, swords)
  porters_items(u, x0, x1, y, s, f, L)  porters walking a quay with jars and ingots
Scale: s=1 is 300 px adults; a crowd at 0.35-0.5; a ship's crew at ~0.25 (ships in props_ba are ~700 px long).
No faces anywhere; the dead are never drawn; a 'fall' is a small silhouette, wide.
"""
import math
from functools import lru_cache
import numpy as np
import cast as C
from cast import _capsule_chain, _hull, _coords, _tf, figure_items as _figure_items
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from shapely import affinity
from pal import LINEN, WOOD, BRONZE, TERRA, STONE, UMBERW, OCHRE, SKIN2
import props_ba as PB

H0 = C.H0
KILT = (236, 228, 208)
EGSKIN = (176, 112, 76)
WIG = (52, 44, 40)
STONEW = (196, 182, 156)
SHADOW = (112, 96, 80)
SEACLOTH = (150, 132, 110)
HITCLOTH = (150, 110, 84)

# ---- this film's poses (side view); added to the house table under 'ba_' names. Elbows stay soft (cast._safe_bend).
BA_POSES = {
    'spear': dict(lean=2, head=0, na=(40, 70), fa=(48, 40), nl=(6, 0), fl=(-8, 0)),
    'shield_up': dict(lean=6, head=0, na=(20, 30), fa=(62, 44), nl=(10, 4), fl=(-14, 8)),
    'draw_bow': dict(lean=-2, head=0, na=(92, 4), fa=(-70, 150), nl=(14, 0), fl=(-12, 0)),
    'aim': dict(lean=-4, head=-8, na=(108, 6), fa=(-40, 140), nl=(16, 0), fl=(-14, 0)),
    'sword_up': dict(lean=8, head=0, na=(150, 24), fa=(58, 40), nl=(18, 6), fl=(-20, 14)),
    'charge': dict(lean=14, head=4, na=(60, 30), fa=(56, 44), nl=(30, 10), fl=(-30, 26)),
    'press': dict(lean=16, head=16, na=(44, 58), fa=(34, 52), nl=(88, 88), fl=(84, 86), seated=True),
    'write': dict(lean=10, head=10, na=(36, 62), fa=(42, 50), nl=(4, 0), fl=(-6, 0)),
    'shoulder': dict(lean=6, head=6, na=(150, -40), fa=(-6, 10), nl=(12, 6), fl=(-14, 14)),
    'staff': dict(lean=10, head=2, na=(30, 30), fa=(-4, 12), nl=(8, 4), fl=(-10, 8)),
    'reins': dict(lean=4, head=0, na=(60, 30), fa=(55, 34), nl=(4, 0), fl=(-8, 0)),
    'fall': dict(lean=-30, head=-20, na=(150, 30), fa=(120, 40), nl=(40, 40), fl=(-20, 30)),
    'mourn': dict(lean=20, head=26, na=(130, 140), fa=(110, 130), nl=(4, 0), fl=(-6, 0)),
}
for _k, _v in BA_POSES.items():
    C.P_SIDE['ba_' + _k] = _v


def _row_pose(phase):
    """a rowing stroke: 0 = the catch (leaning forward, arms long), 0.5 = the finish (leaning back, hands at chest)"""
    c = 0.5 - 0.5 * math.cos(2 * math.pi * phase)          # 0 at catch, 1 at finish
    return dict(lean=int(28 - 44 * c), head=int(6 - 10 * c), na=(int(78 - 40 * c), int(6 + 52 * c)),
                fa=(int(74 - 40 * c), int(8 + 50 * c)), nl=(int(70 + 10 * c), int(80 + 4 * c)), fl=(int(66 + 10 * c), int(78 + 4 * c)),
                seated=True)


# kind -> (cast 'who', default mode, held default)
KINDS = {
    'eg_soldier': ('runner', 'wash'), 'eg_archer': ('runner', 'wash'), 'pharaoh': ('townsman', 'wash'),
    'sea_warrior': ('sailor', 'sil'), 'sea_horned': ('sailor', 'sil'), 'sea_sailor': ('sailor', 'sil'),
    'sea_woman': ('townswoman', 'sil'), 'sea_child': ('child', 'sil'), 'sea_old': ('old', 'sil'),
    'scribe': ('servant', 'wash'), 'hittite': ('pomponianus', 'wash'), 'porter': ('porter', 'wash'),
    'refugee_man': ('townsman', 'sil'), 'refugee_woman': ('townswoman', 'sil'), 'refugee_child': ('child', 'sil'),
    'rower': ('sailor', 'sil'),
}
CLOTHS = {'eg_soldier': KILT, 'eg_archer': KILT, 'pharaoh': KILT, 'sea_warrior': SEACLOTH, 'sea_horned': SEACLOTH,
          'sea_sailor': SEACLOTH, 'sea_woman': (140, 120, 104), 'sea_child': SEACLOTH, 'sea_old': (140, 128, 110),
          'scribe': LINEN, 'hittite': HITCLOTH, 'porter': (176, 150, 116), 'refugee_man': (170, 146, 116),
          'refugee_woman': (150, 120, 104), 'refugee_child': LINEN, 'rower': SEACLOTH}


def _hr(F):
    hx, hy = F.anchors['head']
    tx, ty = F.anchors['top']
    return abs(hy - ty)


def _add(F, role, g, col=None, z=6):
    F.parts.append((role, g, col, z))


def _feather_crown(F, sc=1.0):
    hx, hy = F.anchors['head']
    r = _hr(F) * sc
    band = _hull([(hx - r * 1.05, hy - r * 0.35), (hx + r * 1.0, hy - r * 0.45), (hx + r * 1.0, hy - r * 0.8),
                  (hx - r * 1.05, hy - r * 0.7)])
    parts = [band]
    for i in range(7):
        t = i / 6 * 2 - 1
        b = (hx + t * r * 0.8, hy - r * 0.7)
        tip = (hx + t * r * 1.25 - r * 0.15, hy - r * (2.3 - 0.25 * t * t))
        parts.append(_capsule_chain([b, tip], [r * 0.12, r * 0.17], 6))
    _add(F, 'prop', unary_union(parts), (196, 176, 140), 6.5)
    F.anchors['top'] = (hx, hy - r * 2.3)


def _horn_helmet(F):
    hx, hy = F.anchors['head']
    r = _hr(F)
    cap = Point(hx, hy - r * 0.1).buffer(r * 1.08, 16).intersection(
        Polygon([(hx - 2 * r, hy - 3 * r), (hx + 2 * r, hy - 3 * r), (hx + 2 * r, hy - r * 0.2), (hx - 2 * r, hy - r * 0.2)]))
    parts = [cap]
    for sg in (-1, 1):
        parts.append(_capsule_chain([(hx + sg * r * 0.7, hy - r * 0.7), (hx + sg * r * 1.5, hy - r * 1.2),
                                     (hx + sg * r * 1.55, hy - r * 1.9)], [r * 0.24, r * 0.15, r * 0.06], 6))
    parts.append(_capsule_chain([(hx, hy - r * 1.0), (hx, hy - r * 1.5)], [r * 0.08, r * 0.08], 6))
    parts.append(Point(hx, hy - r * 1.7).buffer(r * 0.28, 10))
    _add(F, 'prop', unary_union(parts), BRONZE, 6.5)
    F.anchors['top'] = (hx, hy - r * 2.0)


def _wig(F):
    hx, hy = F.anchors['head']
    r = _hr(F)
    w = _hull([(hx - r * 1.15, hy - r * 0.3), (hx - r * 0.4, hy - r * 1.12), (hx + r * 0.6, hy - r * 1.05),
               (hx + r * 0.75, hy - r * 0.5), (hx + r * 0.1, hy - r * 0.2), (hx - r * 0.05, hy + r * 1.2), (hx - r * 1.1, hy + r * 1.05)])
    F.parts = [p for p in F.parts if p[0] != 'hair']
    _add(F, 'hair', w.buffer(r * 0.3, 12).buffer(-r * 0.24, 12), WIG, 4.2)


def _war_crown(F):
    """the tall rounded war crown (khepresh), backswept"""
    hx, hy = F.anchors['head']
    r = _hr(F)
    g = _hull([(hx + r * 0.75, hy - r * 0.2), (hx + r * 0.8, hy - r * 1.2), (hx + r * 0.2, hy - r * 2.2),
               (hx - r * 0.9, hy - r * 2.3), (hx - r * 1.6, hy - r * 1.6), (hx - r * 1.2, hy - r * 0.2)]).buffer(r * 0.12)
    F.parts = [p for p in F.parts if p[0] != 'hair']
    _add(F, 'prop', g, (92, 110, 140), 6.5)
    F.lines.append((np.array([(hx - r * 0.3, hy - r * 2.1), (hx + r * 0.2, hy - r * 1.4)]), 1.2, 0.8))
    F.anchors['top'] = (hx - r * 0.4, hy - r * 2.4)


def _tall_cap(F):
    hx, hy = F.anchors['head']
    r = _hr(F)
    g = _hull([(hx + r * 0.85, hy - r * 0.35), (hx - r * 1.05, hy - r * 0.35), (hx - r * 0.7, hy - r * 2.9),
               (hx - r * 0.45, hy - r * 3.1)]).buffer(r * 0.08)
    F.parts = [p for p in F.parts if p[0] != 'hair']
    _add(F, 'prop', g, (130, 96, 74), 6.5)
    _add(F, 'hair', _hull([(hx - r * 1.0, hy - r * 0.3), (hx - r * 0.3, hy - r * 0.3), (hx - r * 0.5, hy + r * 1.3),
                           (hx - r * 1.05, hy + r * 1.2)]), C.HAIR, 4.2)
    F.anchors['top'] = (hx - r * 0.45, hy - r * 3.1)


def _upturned_shoes(F, sc):
    for role, g, c, z in list(F.parts):
        if role in ('near', 'far') and z in (0, 3.5):
            x0, y0, x1, y1 = g.bounds
            tip = (x1 - 0.004 * sc, -0.012 * sc)
            _add(F, role, _capsule_chain([tip, (x1 + 0.012 * sc, -0.03 * sc)], [0.012 * sc, 0.006 * sc], 6), None, z)


def _kilt(F, sc, apron=True):
    """bare chest: the garment kept only below the waist, plus a stiff triangular apron in front"""
    hipy = F.anchors['hip'][1]
    hx = F.anchors['hip'][0]
    cut_ = Polygon([(-sc, hipy - 0.06 * sc), (sc, hipy - 0.06 * sc), (sc, sc), (-sc, sc)])
    out = []
    for role, g, c, z in F.parts:
        if role == 'sleeve':
            continue
        if role == 'garment':
            g = g.intersection(cut_)
            if apron:
                g = g.union(_hull([(hx - 0.02 * sc, hipy - 0.05 * sc), (hx + 0.1 * sc, hipy - 0.05 * sc), (hx + 0.06 * sc, hipy + 0.17 * sc)]))
        out.append((role, g, c, z))
    F.parts = out
    F.lines = [(Q, w, a) for (Q, w, a) in F.lines if np.mean(Q[:, 1]) > hipy - 0.07 * sc]
    F.lines.append((np.array([(hx - 0.08 * sc, hipy - 0.055 * sc), (hx + 0.09 * sc, hipy - 0.06 * sc)]), 1.6, 0.85))
    for k in range(4):
        x_ = hx - 0.04 * sc + k * 0.03 * sc
        F.lines.append((np.array([(x_, hipy - 0.04 * sc), (x_ + 0.02 * sc, hipy + 0.12 * sc)]), 0.9, 0.45))


def _shield(F, sc, hand='hand_f', r=0.105, kind='round'):
    hx, hy = F.anchors[hand]
    c = (hx + 0.01 * sc, hy - 0.02 * sc)
    g = Point(*c).buffer(r * sc, 24) if kind == 'round' else _hull(
        [(c[0] - 0.05 * sc, c[1] - 0.14 * sc), (c[0] + 0.05 * sc, c[1] - 0.14 * sc), (c[0] + 0.05 * sc, c[1] + 0.1 * sc),
         (c[0], c[1] + 0.14 * sc), (c[0] - 0.05 * sc, c[1] + 0.1 * sc)])
    _add(F, 'veil', g, None, 5.2)
    if kind == 'round':
        a = np.linspace(0, 2 * math.pi, 30)
        F.lines.append((np.stack([c[0] + r * 0.78 * sc * np.cos(a), c[1] + r * 0.78 * sc * np.sin(a)], 1), 1.2, 0.8))
        for k in range(6):
            aa = k * math.pi / 3
            F.lines.append((np.array([(c[0] + r * 0.25 * sc * math.cos(aa), c[1] + r * 0.25 * sc * math.sin(aa)),
                                      (c[0] + r * 0.7 * sc * math.cos(aa), c[1] + r * 0.7 * sc * math.sin(aa))]), 0.9, 0.55))
        F.lines.append((np.stack([c[0] + r * 0.16 * sc * np.cos(a), c[1] + r * 0.16 * sc * np.sin(a)], 1), 1.6, 0.95))
    F.anchors['shield'] = c


def _along(F, sc, length, back=0.12):
    """a straight held thing through the near hand along the forearm direction"""
    hx, hy = F.anchors['hand_n']
    ex, ey = F.anchors['elbow_n']
    d = np.array([hx - ex, hy - ey])
    d /= max(1e-6, np.hypot(*d))
    p0 = np.array([hx, hy]) - d * back * sc
    return p0, p0 + d * length * sc, d


def _sword(F, sc):
    p0, p1, d = _along(F, sc, 0.36, 0.06)
    nrm = np.array([-d[1], d[0]])
    blade = Polygon([p0 + d * 0.06 * sc + nrm * 0.012 * sc, p1, p0 + d * 0.06 * sc - nrm * 0.012 * sc])
    guard = _capsule_chain([p0 + d * 0.055 * sc + nrm * 0.03 * sc, p0 + d * 0.055 * sc - nrm * 0.03 * sc], [0.008 * sc] * 2, 6)
    _add(F, 'prop', unary_union([blade, guard, _capsule_chain([p0, p0 + d * 0.05 * sc], [0.01 * sc] * 2, 6)]), BRONZE, 6.4)


def _spear(F, sc):
    hx, hy = F.anchors['hand_n']
    p0, p1 = np.array([hx - 0.03 * sc, hy + 0.3 * sc]), np.array([hx + 0.03 * sc, hy - 0.42 * sc])
    d = (p1 - p0) / np.hypot(*(p1 - p0))
    nrm = np.array([-d[1], d[0]])
    head = Polygon([p1, p1 + d * 0.06 * sc + nrm * 0.0, p1 - d * 0.0 + nrm * 0.016 * sc]).union(
        Polygon([p1 - nrm * 0.016 * sc, p1 + d * 0.07 * sc, p1 + nrm * 0.016 * sc]))
    _add(F, 'prop', _capsule_chain([p0, p1], [0.0065 * sc] * 2, 6).union(head), WOOD, 6.4)


def _bow(F, sc, drawn=True):
    hx, hy = F.anchors['hand_n']
    fx_, fy_ = F.anchors['hand_f']
    r = 0.2 * sc
    top, bot = np.array([hx - 0.04 * sc, hy - r]), np.array([hx - 0.04 * sc, hy + r])
    mid = np.array([hx + 0.015 * sc, hy])
    arcp = PB.smooth(tuple(top), (hx + 0.005 * sc, hy - r * 0.55), tuple(mid), (hx + 0.005 * sc, hy + r * 0.55), tuple(bot))
    from shapely.geometry import LineString
    _add(F, 'prop', LineString(arcp).buffer(0.008 * sc), WOOD, 6.4)
    nock = np.array([fx_, fy_]) if drawn else np.array([hx - 0.05 * sc, hy])
    F.lines.append((np.array([top, nock, bot]), 1.0, 0.9))
    if drawn:
        F.lines.append((np.array([nock, mid + (0.06 * sc, 0)]), 1.2, 0.95))


def _staff(F, sc):
    hx, hy = F.anchors['hand_n']
    _add(F, 'prop', _capsule_chain([(hx + 0.01 * sc, hy - 0.1 * sc), (hx + 0.06 * sc, -0.004 * sc)], [0.007 * sc] * 2, 6), WOOD, 6.4)


def _stylus_tablet(F, sc):
    hx, hy = F.anchors['hand_f']
    tab = _hull([(hx - 0.07 * sc, hy - 0.005 * sc), (hx + 0.09 * sc, hy - 0.02 * sc), (hx + 0.1 * sc, hy + 0.006 * sc),
                 (hx - 0.06 * sc, hy + 0.016 * sc)])
    _add(F, 'prop', tab, PB.CLAY, 6.0)
    nx, ny = F.anchors['hand_n']
    _add(F, 'prop', _capsule_chain([(nx - 0.01 * sc, ny - 0.06 * sc), (nx + 0.004 * sc, ny + 0.012 * sc)], [0.005 * sc, 0.003 * sc], 6), WOOD, 6.6)
    F.anchors['tablet'] = (hx + 0.01 * sc, hy)


def _shoulder_load(F, sc, what):
    hx, hy = F.anchors['hand_n']
    if what == 'ingot':
        c = np.array([hx - 0.04 * sc, hy + 0.005 * sc])
        P = PB._oxhide_outline(0.11 * sc, 0.028 * sc, 0.3, 0.3)
        g = Polygon(P + c).buffer(0.004 * sc)
        _add(F, 'prop', g, PB.COPPER, 6.3)
    elif what == 'sack':
        c = (hx - 0.05 * sc, hy + 0.01 * sc)
        _add(F, 'prop', affinity.scale(Point(*c).buffer(0.07 * sc, 14), 1.3, 0.75), LINEN, 6.3)


@lru_cache(maxsize=2048)
def _fig_cached(kind, pose, ph, held):
    who, _ = KINDS[kind]
    sc = H0 * C.WHO[who][0]
    phase = ph / 24.0
    kw = {}
    if pose == 'row':
        C.P_SIDE['ba_row_%d' % ph] = _row_pose(phase)
        p = 'ba_row_%d' % ph
    elif ('ba_' + pose) in C.P_SIDE:
        p = 'ba_' + pose
    else:
        p = pose
    hd = held if held not in ('ingot', 'sack', 'none') else None
    if pose == 'fall':
        F = C.figure(who, 'ba_fall', held=None)
        C._rotate_fig(F, -55)
        F.cloth = CLOTHS[kind]
        F.kind = kind
        return F
    F = C.figure(who, p, phase=phase, held=hd, **kw)
    F.cloth = CLOTHS[kind]
    F.kind = kind
    if kind in ('eg_soldier', 'eg_archer', 'pharaoh'):
        _kilt(F, sc)
        if kind == 'pharaoh':
            _war_crown(F)
        else:
            _wig(F)
        if kind == 'eg_soldier':
            if pose in ('spear', 'stand', 'walk', 'run', 'charge', 'shield_up'):
                _spear(F, sc)
            _shield(F, sc, 'hand_f', kind='tall')
        if kind in ('eg_archer', 'pharaoh') and pose in ('draw_bow', 'aim', 'stand', 'walk', 'reins'):
            _bow(F, sc, drawn=pose in ('draw_bow', 'aim'))
    elif kind in ('sea_warrior', 'sea_horned', 'sea_sailor'):
        if kind == 'sea_horned':
            _horn_helmet(F)
        else:
            _feather_crown(F)
        if kind != 'sea_sailor':
            _shield(F, sc, 'hand_f')
            if pose not in ('point', 'raise_hands', 'mourn'):
                _sword(F, sc)
    elif kind == 'sea_old' or pose == 'staff':
        _staff(F, sc)
    elif kind == 'rower':
        _feather_crown(F, 0.9)
    if kind == 'hittite':
        _tall_cap(F)
        _upturned_shoes(F, sc)
    if kind == 'scribe' and pose in ('press', 'write'):
        _stylus_tablet(F, sc)
    if pose in ('press', 'seated') and kind == 'scribe':
        hx_, hy_ = F.anchors['hip']
        _add(F, 'prop', _hull([(hx_ - 0.09 * sc, hy_ + 0.02 * sc), (hx_ + 0.06 * sc, hy_ + 0.02 * sc), (hx_ + 0.05 * sc, 0),
                               (hx_ - 0.08 * sc, 0)]).difference(_hull([(hx_ - 0.06 * sc, hy_ + 0.05 * sc), (hx_ + 0.03 * sc, hy_ + 0.05 * sc),
                                                                      (hx_ + 0.03 * sc, 0), (hx_ - 0.06 * sc, 0)])), WOOD, 1.5)
    if held in ('ingot', 'sack'):
        _shoulder_load(F, sc, held)
    return F


def fig(kind, pose='stand', phase=0.0, held=None):
    """build (cached) a figure; see the module docstring"""
    if kind == 'porter' and held is None:
        held = {'shoulder_jar': 'jar', 'shoulder': 'ingot', 'carry': 'basket'}.get(pose)
    if kind.startswith('refugee') and held is None and pose == 'walk':
        held = 'bundle' if kind == 'refugee_man' else None
    ph = int(round((phase % 1.0) * 24)) % 24
    return _fig_cached(kind, pose, ph, held or 'none')


def _relief_items(F, x, y, s, f, L, a):
    """carved relief: the figure washed thinly over the stone, a shadow sliver at lower right, cut outline"""
    its = _figure_items(F, x, y, s, f, 'wash', L, a)
    U = C.union_outline(F)
    out = []
    off = np.array([4.0, 4.0]) * max(0.5, s)
    for P in _coords(U):
        Q = _tf(P, x, y, s, f)
        out.append(('w', Q + off, SHADOW, 0.55, L - 0.2))
    for it in its:
        if it[0] == 'w':
            col = it[2]
            if col == C.SKIN:
                col = EGSKIN
            out.append(('w', it[1], col, it[3] * 0.7, it[4]))
        elif it[0] == 'f':
            out.append(it)
            out.append(('w', it[1], STONEW, 0.5, L + 0.02))
        else:
            out.append(it)
    return out


def fig_items(F, x, y, s=1.0, f=1, mode=None, L=50, a=1.0):
    mode = mode or KINDS.get(getattr(F, 'kind', ''), (None, 'wash'))[1]
    if mode == 'relief':
        return _relief_items(F, x, y, s, f, L, a)
    its = _figure_items(F, x, y, s, f, mode, L, a)
    if mode == 'wash' and getattr(F, 'kind', '') in ('eg_soldier', 'eg_archer', 'pharaoh'):
        its = [('w', it[1], EGSKIN, it[3], it[4]) if it[0] == 'w' and it[2] == C.SKIN else it for it in its]
    return its


def put(sk, F, x, y, s=1.0, f=1, mode=None, layer=None, a=1.0, dur=0.5, pre=False):
    L = sk.layer if layer is None else layer
    t = sk.t
    its = fig_items(F, x, y, s, f, mode, L, a)
    n = len(its)
    for i, it in enumerate(its):
        if pre:
            sk.items.append(it + (PB.PRE_T, 0.0))
        elif it[0] == 'f':
            sk.items.append(it + (t, 0.0))
        elif it[0] in ('s', 'r', 'p'):
            sk.items.append(it + (t + dur * 0.1 + dur * 0.6 * i / max(1, n), dur * 0.3))
        else:
            sk.items.append(it + (t + dur * 0.5, dur * 0.5))
    if not pre:
        sk.t = t + dur * 0.9
    return F


def anchor(F, name, x, y, s=1.0, f=1):
    px, py = F.anchors[name]
    return (x + f * px * s, y + py * s)


# ======================================================================= movers and groups
STRIDE = 150.0       # px per walk cycle at s=1


def walk_items(kind, u, x, y, s=1.0, f=1, speed=60.0, L=50, mode=None, phase0=0.0, run=False, held=None):
    d = speed * u * s
    ph = (phase0 + d / (STRIDE * s * (1.6 if run else 1.0))) % 1.0
    F = fig(kind, 'run' if run else 'walk', ph, held)
    return fig_items(F, x + f * d, y, s, f, mode, L)


def column_items(u, x, y, s=1.0, f=1, kinds=('refugee_man', 'refugee_woman', 'refugee_child'), gap=110, speed=50.0, L=50,
                 mode=None, seed=0, n=None):
    rng = np.random.default_rng(seed)
    n = n or len(kinds)
    out = []
    for i in range(n):
        k = kinds[i % len(kinds)]
        xx = x - f * i * gap * s * rng.uniform(0.85, 1.15)
        sc = s * (0.62 if 'child' in k else rng.uniform(0.94, 1.03))
        out += walk_items(k, u, xx, y + rng.uniform(-4, 4) * s, sc, f, speed * s / sc, L + (i % 3) * 0.3, mode, rng.uniform(0, 1))
    return out


def _horse_geom(phase, gallop=True):
    """a slender horse (side, facing +x), feet at 0, ~170 high at the withers (s=1), plumed"""
    a = 2 * math.pi * phase
    body = _hull([(-110, -150), (60, -160), (90, -140), (80, -100), (-100, -98), (-124, -128)]).buffer(14)
    neck = _hull([(60, -160), (100, -146), (150, -196), (124, -214)]).buffer(10)
    head = _capsule_chain([(130, -206), (156, -184), (184, -166)], [16, 13, 10], 8)
    ear = _capsule_chain([(128, -214), (126, -232)], [4.5, 1.5], 6)
    plume = Point(118, -226).buffer(8, 10)
    tail = _capsule_chain([(-128, -142), (-150, -120), (-160, -90)], [8, 9, 5], 6)
    near, far = [], []
    for lx, ph, isfar in ((62, 0.0, False), (46, 0.5, True), (-92, 0.25, False), (-108, 0.75, True)):
        top = np.array([lx, -100.0])
        if gallop:      # the flying gallop of the reliefs: forelegs reach forward and up, hind legs push back
            sw = math.sin(a + ph * 2 * math.pi)
            if lx > 0:
                knee = top + (34 + 14 * sw, 30 - 10 * sw)
                hoof = knee + (34 + 8 * sw, 22 + 18 * sw)
            else:
                knee = top + (-20 - 10 * sw, 46)
                hoof = knee + (-44 - 14 * sw, 46 - 6 * sw)
        else:
            knee, hoof = top + (2, 48), np.array([lx, 0.0])
        g = _capsule_chain([top, knee, hoof], [15, 7, 6], 8)
        (far if isfar else near).append(g)
    return unary_union([body, neck, head, ear, plume, tail] + near), unary_union(far)


def chariot_items(u, x, y, s=1.0, f=1, L=50, mode='wash', speed=0.0, gallop=True, draw=True):
    """pharaoh in a light chariot, two horses: returns items (the pair gallops; the wheel turns with speed)"""
    out = []
    xx = x + f * speed * u * s
    ph = (u * 1.8) % 1.0 if gallop else 0.0
    D = PB.Ink(3)
    for k, (dx, dy, col, sub) in enumerate(((40, -14, (120, 104, 88), 0), (0, 0, (176, 150, 120), 3))):
        main, far = _horse_geom((ph + 0.18 * k) % 1.0, gallop)
        main = affinity.translate(main, 190 + dx, dy)
        far = affinity.translate(far, 190 + dx, dy)
        D.on(sub)
        D.shape(far, (100, 84, 70), 0.6, 2.2)
        D.on(sub + 1)
        D.shape(main, col, 0.5, 2.6)
        D.ln(np.array([(345 + dx, -186 + dy), (270 + dx, -150 + dy), (60, -150)]), 1.4, 0.8)    # reins
    # the chariot: a six-spoked wheel, a light box with a quiver, the pole
    D.on(6)
    D.pen(np.array([(-20, -78), (100, -110), (230, -150)]), 3.4)
    box = np.array([(-80, -150), (-6, -150), (14, -128), (10, -78), (-90, -78)])
    D.closed(box, 2.6, col=(196, 160, 100), wa=0.5)
    D.closed(np.array([(4, -170), (26, -178), (30, -110), (14, -104)]), 2.0, col=OCHRE, wa=0.5)     # quiver
    D.on(8)
    hub = np.array([-46.0, -50.0])
    D.closed(PB._ellp(hub[0], hub[1], 50, 50, 30), 3.0, col=None, occ=False)
    rot_ = speed * u / 50.0 if speed else u * 2.0
    for k in range(6):
        aa = rot_ + k * math.pi / 3
        D.ln(np.array([hub + 8 * np.array([math.cos(aa), math.sin(aa)]), hub + 48 * np.array([math.cos(aa), math.sin(aa)])]), 2.2, 0.95, 0)
    D.closed(PB._ellp(hub[0], hub[1], 8, 8, 12), 2.0, col=WOOD, wa=0.6)
    out += PB.emit_items(D.ops, xx, y, s, 0.0, f, L)
    F = fig('pharaoh', 'draw_bow' if draw else 'reins')
    out += fig_items(F, xx + f * (-46 * s), y - 78 * s, s * 0.82, f, mode, L + 5)
    return out


def family_cart_items(u, x, y, s=1.0, f=1, L=50, speed=36.0, mode='sil'):
    """Sea Peoples families: an ox-cart with a woman and children riding, a man with a staff and a boy walking"""
    out = []
    its, an = PB.oxcart_items(x, y, s, f, u, L, speed=speed)
    d = speed * u * s
    # riders (sit behind the near wheel, on the layer between the box and the near ox)
    for i, (kind, off) in enumerate((('sea_woman', 0), ('sea_child', 1), ('sea_child', 2))):
        rx, ry = an['ride'][off]
        F = fig(kind, 'seated' if kind == 'sea_woman' else 'raise_hands' if i == 2 else 'seated')
        out += fig_items(F, rx, ry + 62 * s, s * (0.6 if kind == 'sea_woman' else 0.42), f, mode, L + 2.5)
    out += its
    ph = (d / (STRIDE * s * 0.5)) % 1.0
    wx, wy = an['walk'][0]
    out += fig_items(fig('sea_old', 'staff' if int(u * 2) % 2 else 'walk', ph), wx + f * 30 * s, wy, s * 0.55, f, mode, L + 9)
    out += fig_items(fig('sea_child', 'walk', (ph + 0.4) % 1), wx - f * 60 * s, wy + 4 * s, s * 0.36, f, mode, L - 1)
    return out


def gate(sk, x, y, s=1.0, pre=True, layer=30, t0=None):
    """a city gate (two towers, a lintel over a dark opening) for the refugees to leave; foot at (x, y);
    returns anchors: opening (x, y) and box"""
    D = PB.Ink(8)
    D.on(0)
    for sg in (-1, 1):
        tw = np.array([(sg * 90, 0), (sg * 220, 0), (sg * 214, -420), (sg * 96, -420)])
        D.closed(tw, 3.0, col=STONE, wa=0.5)
        for k in range(1, 8):
            D.ln(PB.seg((sg * 92, -k * 52), (sg * 216, -k * 52 + 3), 6), 1.2, 0.5)
        for k in range(4):
            D.ln(PB.seg((sg * (96 + k * 30), -420), (sg * (96 + k * 30), -436), 2), 2.0, 0.8)
    D.closed(np.array([(-96, -300), (96, -300), (96, -340), (-96, -340)]), 3.0, col=STONE, wa=0.55)
    D.closed(np.array([(-90, 0), (90, 0), (90, -300), (-90, -300)]), 2.6, col=UMBERW, wa=0.7)
    D.wash(np.array([(-90, 0), (90, 0), (90, -300), (-90, -300)]), (70, 56, 46), 0.35)
    D.ln(PB.seg((-400, 0), (400, 0), 20), 2.2, 0.8)
    PB.emit_sketch(sk, D.ops, x, y, s, 0.0, 1, t0, None, pre, layer)
    return dict(opening=(x, y), box=(x - 220 * s, y - 436 * s, x + 220 * s, y))


def refugees_items(u, gate_x, y, s=1.0, f=1, L=50, n=9, speed=40.0, mode='sil', seed=4, cart_every=4):
    """a column leaving a gate: walkers (and an ox-cart) emerge from the gate opening and file away along +x*f.
    Items behind the gate face are hidden by drawing the gate's towers... use L above the gate layer, and the
    figures only appear once they are clear of the opening's edge."""
    rng = np.random.default_rng(seed)
    out = []
    kinds = ['refugee_man', 'refugee_woman', 'refugee_child', 'sea_old', 'refugee_woman', 'refugee_man']
    pos = 0.0
    for i in range(n):
        if cart_every and i % cart_every == cart_every - 1:
            ln_ = 560 * s
            xx = gate_x + f * (speed * u * s - pos - ln_ * 0.5)
            if f * (xx - gate_x) > -200 * s:
                its, an = PB.oxcart_items(xx, y, s * 0.5, f, u, L + i * 0.1, speed=speed / 0.5 * 0, x_move=False)
                its, an = PB.oxcart_items(xx, y, s * 0.5, f, u, L + i * 0.1, speed=speed, x_move=False)
                out += its
            pos += ln_ * 0.55
            continue
        k = kinds[int(rng.integers(0, len(kinds)))]
        sc = s * (0.3 if 'child' in k else 0.46) * rng.uniform(0.96, 1.04)
        xx = gate_x + f * (speed * u * s - pos)
        pos += rng.uniform(70, 110) * s
        if f * (xx - gate_x) > -60 * s:
            d = speed * u * s
            ph = (rng.uniform(0, 1) + d / (STRIDE * sc)) % 1.0
            out += fig_items(fig(k, 'walk', ph), xx, y + rng.uniform(-3, 3) * s, sc, f, mode, L + i * 0.1)
    return out


def rowers_items(u, x, y, s=1.0, f=1, n=8, L=50, mode='sil', rate=0.6, hull=True, kind='rower'):
    """a hull section seen from the side with n rowers pulling together (stroke rate in strokes/s)"""
    out = []
    ph = (u * rate) % 1.0
    gap = 66 * s
    x0 = x - f * gap * (n - 1) / 2
    c = 0.5 - 0.5 * math.cos(2 * math.pi * ph)
    for i in range(n):
        xi = x0 + f * i * gap
        F = fig(kind, 'row', ph)
        out += fig_items(F, xi, y - 10 * s, s * 0.34, f, mode, L + 1)
        hx, hy = anchor(F, 'hand_n', xi, y - 10 * s, s * 0.34, f)
        piv = np.array([xi + f * 34 * s, y - 26 * s])
        d = piv - np.array([hx, hy])
        d /= max(1e-6, np.hypot(*d))
        tip = piv + d * 120 * s
        out.append(('s', np.array([(hx, hy), tip]), 2.6 * s ** 0.5, 1.0, L + 3))
        nn = np.array([-d[1], d[0]])
        bl = np.array([tip - d * 26 * s + nn * 5 * s, tip + nn * 5 * s, tip - nn * 5 * s, tip - d * 26 * s - nn * 5 * s])
        out += [('f', bl, 1.0, L + 3), ('w', bl, WOOD, 0.5, L + 3), ('s', PB._closed(bl), 1.6, 0.9, L + 3)]
    if hull:
        xa, xb = x - (gap * n / 2 + 60 * s), x + (gap * n / 2 + 60 * s)
        P = np.array([(xa, y - 30 * s), (xb, y - 30 * s), (xb - 30 * s, y + 40 * s), (xa + 30 * s, y + 40 * s)])
        out += [('f', P, 1.0, L + 2), ('w', P, PB.HULL, 0.55, L + 2), ('s', PB._closed(P), 2.8 * s ** 0.5, 1.0, L + 2)]
        out.append(('s', np.array([(xa + 10 * s, y - 14 * s), (xb - 10 * s, y - 14 * s)]), 1.2, 0.5, L + 2))
        for i in range(n):
            px = x0 + f * i * gap + f * 34 * s
            out.append(('s', PB._closed(PB._ellp(px, y - 26 * s, 5 * s, 5 * s, 10)), 1.6, 0.9, L + 2.5))
    return out


def warriors_items(u, x, y, s=1.0, f=1, n=5, L=50, seed=1, mode='sil', gap=165):
    rng = np.random.default_rng(seed)
    out = []
    poses = ['stand', 'shield_up', 'sword_up', 'spear', 'point', 'stand']
    for i in range(n):
        k = 'sea_horned' if i % 3 == 1 else 'sea_warrior'
        F = fig(k, poses[int(rng.integers(0, len(poses)))])
        out += fig_items(F, x + f * (i - n / 2) * gap * s + rng.uniform(-10, 10) * s, y + rng.uniform(-6, 6) * s,
                         s * rng.uniform(0.95, 1.03), f, mode, L + (i % 2) * 0.5)
    return out


def porters_items(u, x0, x1, y, s=1.0, f=1, L=50, mode='wash', speed=50.0, n=4, seed=2):
    rng = np.random.default_rng(seed)
    out = []
    loads = [('shoulder_jar', 'jar'), ('shoulder', 'ingot'), ('shoulder', 'sack'), ('carry', 'basket')]
    span = abs(x1 - x0)
    for i in range(n):
        pose, held = loads[i % len(loads)]
        d = (speed * u * s + i * span / n) % span
        xx = x0 + f * d
        F = fig('porter', pose, 0.0, held)
        bob = 3 * s * abs(math.sin(d / (STRIDE * s) * math.pi * 2))
        out += fig_items(F, xx, y - bob, s, f, mode, L + i * 0.2)
    return out
