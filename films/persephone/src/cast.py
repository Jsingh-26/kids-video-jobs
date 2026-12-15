"""Myths in Ink, film 1 (Persephone and Hades): the cast and the living / moving props.

Every figure is a figs.Fig in side view facing +x, feet (or, for seated poses, the feet of the sitter) at y=0,
up is -y (one exception: persephone_front(), the frontal enthroned queen, centred on x=0). Write one into a Sketch with figs.place(sk, fig, x, y, s=s, f=+1/-1) (or the shortcut put() below).
Heights at s=1: an ordinary woman (Persephone, the girls) is about 262 px from sole to crown; Demeter the goddess
about 282, Hades about 290; seated figures about 200. Busts are about 650 px tall at s=1.

Layers: a figure placed at layer L uses L-3 .. L+7 (seat -3, trailing veil/wings -2, far arm -1, body 0,
himation 1, head 2, hair 3, veil 4, near arm 5, near hand and held things 6, front props 7). Place figures that
overlap at least 10 layers apart. Group functions (chariot_team, embrace_pair, hold_pair, ...) handle their own.

Anchors: every figure function also stores useful points in fig.anchors (local coords, before place):
  'head' centre of the head, 'hand_n' / 'hand_f' near / far hand (grip point), 'torch_n' / 'torch_f' flame point
  of a held torch, 'seat' top of the seat, 'feet' (0, 0). anchor(fig, name, x, y, s, f) maps one to the frame.

Public API (details in each docstring):
  figures   demeter, persephone (+ persephone_front), hades, zeus, hecate, helios, messenger, matron, girl
  busts     bust(who, expr, angle, crown, gesture)
  motion    dynfig(u, fig_fn, x, y, ...), walk_params(u, period), put(sk, fig, x, y, s, f)
  groups    embrace_pair, hold_shoulders_pair, hand_over_pair, abduction_group (chariot with Hades and Persephone)
  props     chariot / chariot_dyn / horse / gallop, torch / flame, infant, pomegranate, seed, wheat, water_jar,
            stool, throne / throne_prop, couch, sceptre, owl, seabird, seabird_dyn, oxen_and_plough / plod, narcissus, flowers,
            basket, cup, bowl, cradle, pithos, roman_bust, big_hand, radiance, silhouette (vase-frieze black figure)
"""
import math
import numpy as np
import figs
from figs import Fig, place
from ink2 import (seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot, wave, Sketch, at_time, GLOW, clip_below,
                  clip_poly_below)
from pal import (OCHRE, GOLDW, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, SKIN, SKIN2, SKIN3,
                 LINEN, WINE, FIRE)

HAIRD = (96, 72, 56)          # dark hair wash (Hades, Persephone)
from ink2 import HIC as HIC_
HAIRG = (168, 150, 128)       # greying hair (Demeter)
HAIRB = (140, 98, 64)         # warm brown hair (girls)
BRONZE = (184, 134, 76)       # water jars, bronze
FLEECE = (232, 220, 196)
LEAF = (118, 122, 84)         # flower leaves, myrtle
WOOD = (150, 112, 76)

TAU = 2 * math.pi


# ======================================================================= small geometry
def _P(*pts):
    return np.asarray(pts, float)


def _resample(P, step=4.0):
    P = np.asarray(P, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    if d[-1] < 1e-6:
        return P
    n = max(3, int(d[-1] / step) + 1)
    s = np.linspace(0, d[-1], n)
    return np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], 1)


def _normals(S):
    T = np.gradient(S, axis=0)
    L = np.hypot(T[:, 0], T[:, 1])[:, None] + 1e-9
    T = T / L
    return np.stack([-T[:, 1], T[:, 0]], 1)


def _limb_outline(pts, widths, step=3.0):
    """a limb along a spine through pts with the given full widths at each point -> (side_a, side_b, closed poly)"""
    S = smooth(*pts)
    S = _resample(S, step)
    # arc-length position of each control point (nearest sample)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(S, axis=0).T))])
    cp = []
    for p in pts:
        k = int(np.argmin(np.hypot(S[:, 0] - p[0], S[:, 1] - p[1])))
        cp.append(d[k])
    cp = np.maximum.accumulate(np.array(cp, float))
    cp[0], cp[-1] = 0.0, d[-1]
    wv = np.interp(d, cp, np.asarray(widths, float)) / 2.0
    N = _normals(S)
    A = S + N * wv[:, None]
    B = S - N * wv[:, None]
    return A, B, np.vstack([A, B[::-1]])


def _tf(P, c, ang, sc=1.0, flip=1):
    """local -> world: flip x, scale, rotate by ang about origin, then move to c"""
    P = np.asarray(P, float) * np.array([flip * sc, sc])
    if ang:
        P = rot(P, (0, 0), ang)
    return P + np.asarray(c, float)


def _ik(S, H, L1, L2, prefer='down'):
    """elbow for a two-bone limb from S to H. prefer 'down' (the lower elbow, as real arms hang), 'back', 'up'"""
    S, H = np.asarray(S, float), np.asarray(H, float)
    v = H - S
    d = float(np.hypot(*v))
    dmax = L1 + L2 - 0.5
    if d > dmax:
        H = S + v / d * dmax
        d = dmax
    d = max(d, abs(L1 - L2) + 1.0)
    a = math.atan2(v[1], v[0])
    b = math.acos(max(-1.0, min(1.0, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    E1 = S + L1 * np.array([math.cos(a + b), math.sin(a + b)])
    E2 = S + L1 * np.array([math.cos(a - b), math.sin(a - b)])
    if prefer == 'down':
        E = E1 if E1[1] >= E2[1] else E2
    elif prefer == 'up':
        E = E1 if E1[1] < E2[1] else E2
    elif prefer == 'back':
        E = E1 if E1[0] < E2[0] else E2
    else:
        E = E1 if E1[0] > E2[0] else E2
    return E, H


# ======================================================================= hands
# A hand is drawn in a local frame: wrist at (0, 0), the forearm pointing to +x, thumb on the -y side.
# Length about 25 units at sc=1 (a 262 px figure). Kinds:
#   relaxed   loose open hand, fingers together, a slight curl
#   open      fingers extended forward, slightly spread (reaching, gesturing)
#   grip      a fist closed around a rod crossing the palm at (11, 0) (torch, sceptre, reins, jar handle)
#   fist      a closed fist (Hades hiding the seed)
#   palm_out  the hand bent up at the wrist, palm forward, fingers up (refusing, stopping)
#   palm_up   flat, palm up, fingers slightly cupped (offering one seed)
#   point     a fist with the index finger out
#   cup       fingers curled round something round (an infant, a bowl)
def _hand_shape(kind, detail=0):
    """-> (outline polys [closed], detail lines, grip point) in local hand coords"""
    if kind in ('relaxed', 'open'):
        sp = 1.0 if kind == 'open' else 0.0
        out = smooth((-1, -4.6), (6, -6.2), (12, -6.4), (18, -5.4 - sp), (24.5, -3 - sp), (26.5, 0.2), (24, 2.6),
                     (17, 4.4), (10, 5.4), (4, 5.6), (-1, 4.6))
        thumb = smooth((4, -5.4), (9, -9.8), (14.5, -11.2 - sp), (17.5, -10), (14, -7.4), (11, -6.4))
        lines = [smooth((13, -1.4), (19, -1.2 - sp * 1.6), (24, -0.8 - sp * 2))]
        if detail:
            lines += [smooth((13, 1.6), (19, 2.0), (23, 2.0)), arc(10, 0.5, 3.6, 3.0, 200, 300)]
        return [out, thumb], lines, (12, 0)
    if kind in ('grip', 'fist', 'cup'):
        if kind == 'cup':
            out = smooth((-1, -4.8), (7, -6.6), (14, -6.8), (20, -4), (21.5, 1.5), (18, 6.5), (11, 7.6), (4, 6.4), (-1, 4.8))
            thumb = smooth((5, -5.6), (11, -9.4), (16.5, -9.6), (15, -6.6))
            lines = [arc(16, 1, 4.4, 4.6, 280, 420), arc(12, 3, 3.6, 4.0, 300, 420)]
            return [out, thumb], lines, (12, 0)
        out = smooth((-1, -5), (7, -7.4), (14, -7.8), (19, -5.2), (20.5, 0), (19, 5.4), (13, 7.6), (5, 7), (-1, 5))
        thumb = smooth((5, -6.4), (11, -9.6), (16, -8.6), (13, -6))
        lines = [smooth((15.5, -3.4), (18, -1.6)), smooth((15.5, 0.6), (18, 2.4)), smooth((14.5, 4.2), (17, 5.6))]
        return [out, thumb], lines, (11, 0)
    if kind == 'palm_out':
        # fingers up: the hand axis turned ~ -80 deg from the forearm; seen edge-on, thumb forward
        out = smooth((-1, -4.2), (4, -9), (6, -16), (6.4, -24), (4.4, -28), (1.4, -27.4), (0, -20), (-2.6, -12),
                     (-5, -7), (-4.4, -2), (-1, 4))
        thumb = smooth((4, -9), (10, -13.4), (13.2, -15.6), (11.4, -12), (6.4, -7))
        lines = [smooth((2.6, -14), (3.4, -22.6)), smooth((0.2, -13), (1.2, -22))]
        return [out, thumb], lines, (2, -10)
    if kind == 'palm_up':
        out = smooth((-1, -3.6), (7, -4.4), (14, -4.6), (21, -4.8), (25.6, -6.6), (27, -4.6), (24, -1), (17, 3.4),
                     (9, 4.8), (2, 4.4), (-1, 3.6))
        thumb = smooth((4, -4.2), (9, -7.6), (13.2, -8.6), (13.2, -6), (10, -4.6))
        lines = [smooth((14, -2.2), (21, -2.8), (25, -4.4))]
        return [out, thumb], lines, (14, -5.4)
    if kind == 'point':
        out = smooth((-1, -5), (7, -7.4), (13, -7.4), (19, -6.6), (27, -6.2), (30.4, -4.8), (27, -3.4), (19.5, -2.8),
                     (20, 1.8), (17.5, 6), (11, 7.4), (4, 6.8), (-1, 5))
        thumb = smooth((5, -6.4), (11, -10), (16, -9), (13, -6.4))
        lines = [smooth((15, 0.8), (17.6, 2.6)), smooth((14, 4.2), (16.4, 5.4))]
        return [out, thumb], lines, (30, -4.8)
    raise ValueError(kind)


def _hand(F, wrist, ang, kind='relaxed', sc=1.0, flip=1, col=SKIN, lo=6, g='arm', w=1.9, detail=0, wash=0.42):
    """draw a hand at wrist, the forearm direction ang (radians, screen), into Fig F; returns world grip point"""
    outs, lines, grip = _hand_shape(kind, detail)
    fl = -1 if flip < 0 else 1
    def T(P):
        P = np.asarray(P, float) * np.array([1.0, fl])
        return _tf(P, wrist, ang, sc)
    O = T(outs[0])
    Th = T(outs[1])
    F.occ(O, g=g, lo=lo)
    F.occ(Th, g=g, lo=lo)
    F.s(O, w=w, g=g, lo=lo)
    F.s(Th, w=w * 0.9, g=g, lo=lo)
    for L in lines:
        F.s(T(L), w=w * 0.62, a=0.7, g=g, lo=lo)
    F.wash(O, col, wash, g=g, lo=lo)
    F.wash(Th, col, wash, g=g, lo=lo)
    return T(np.array([grip]))[0]


# ======================================================================= heads
# Profile head facing +x, centre (cx, cy), r = half the head height from crown to chin (chin at cy + 0.88 r).
# All feature points are in units of r. hf = +1 faces +x, -1 faces back (-x).
PROFILE_F = [(0.30, -0.95), (0.62, -0.76), (0.80, -0.48), (0.86, -0.20), (0.93, 0.0), (1.01, 0.16), (1.07, 0.25),
             (1.03, 0.30), (0.95, 0.32), (0.95, 0.39), (0.99, 0.43), (0.94, 0.48), (0.97, 0.53), (0.90, 0.60),
             (0.94, 0.69), (0.89, 0.80), (0.74, 0.87), (0.52, 0.87), (0.40, 0.84)]     # woman / youth
PROFILE_M = [(0.30, -0.95), (0.64, -0.76), (0.82, -0.48), (0.89, -0.20), (0.96, 0.0), (1.04, 0.17), (1.10, 0.27),
             (1.05, 0.32), (0.96, 0.34), (0.96, 0.41), (1.00, 0.45), (0.95, 0.50), (0.98, 0.55), (0.91, 0.62),
             (0.97, 0.72), (0.92, 0.84), (0.76, 0.92), (0.52, 0.92), (0.40, 0.88)]     # man
PROFILE_O = [(0.30, -0.95), (0.62, -0.76), (0.80, -0.48), (0.86, -0.20), (0.92, 0.0), (1.00, 0.16), (1.05, 0.27),
             (1.00, 0.32), (0.93, 0.33), (0.93, 0.40), (0.96, 0.44), (0.91, 0.49), (0.94, 0.54), (0.88, 0.61),
             (0.93, 0.71), (0.87, 0.82), (0.70, 0.89), (0.50, 0.88), (0.38, 0.85)]     # older woman, firmer jaw


def _hp(cx, cy, r, hf, pts):
    return np.array([(cx + hf * u * r * 0.86 if False else cx + hf * u * r, cy + v * r) for (u, v) in pts])


def _head(F, cx, cy, r, hf=1, kind='woman', expr='calm', lo=2, g='head', skin=SKIN, lw=None, ear=True, detail=0,
          eye_dir=0.0):
    """profile head; returns dict of feature points (world) for hair/headwear builders.
    kind: woman | old | man | youth ; expr: calm | grief | smile | speak | fear | stern | closed | down"""
    lw = lw or max(1.6, r * 0.13)
    prof = {'woman': PROFILE_F, 'youth': PROFILE_F, 'old': PROFILE_O, 'man': PROFILE_M}[kind]
    rx = r * 0.84
    # skull back: from the crown point round the back to the nape
    back = arc(cx, cy, rx, r, 290, 106, 30)
    if hf < 0:
        back[:, 0] = 2 * cx - back[:, 0]
    front = smooth(*[(cx + hf * u * r, cy + v * r) for (u, v) in prof], n=None)
    # occluder: skull + face
    occ = np.vstack([back[::-1], front])
    bw = arc(cx, cy, rx + 1, r + 1, 290, 74, 30)
    if hf < 0:
        bw[:, 0] = 2 * cx - bw[:, 0]
    F.occ(np.vstack([bw, front[::-1]]), g=g, lo=lo)
    F.s(front, w=lw, g=g, lo=lo)
    F.s(back, w=lw, g=g, lo=lo)
    F.wash(np.vstack([bw, front[::-1]]), skin, 0.36, g=g, lo=lo)
    # a soft terracotta shadow under the cheekbone and along the jaw
    F.wash(np.array([(cx + hf * u * r, cy + v * r) for (u, v) in
                     [(0.1, 0.2), (0.5, 0.36), (0.66, 0.6), (0.5, 0.82), (0.1, 0.66)]]), SKIN3, 0.14, g=g, lo=lo)
    H = lambda u, v: (cx + hf * u * r, cy + v * r)
    # ear
    if ear:
        F.s(smooth(H(0.06, -0.08), H(-0.06, -0.12), H(-0.15, -0.02), H(-0.12, 0.18), H(-0.02, 0.28), H(0.06, 0.26)),
            w=lw * 0.8, g=g, lo=lo)
        F.s(smooth(H(0.0, -0.02), H(-0.07, 0.04), H(-0.04, 0.16)), w=lw * 0.5, a=0.7, g=g, lo=lo)
    # nostril, jaw hint
    F.s(smooth(H(0.86, 0.24), H(0.82, 0.28), H(0.87, 0.31)), w=lw * 0.6, a=0.8, g=g, lo=lo)
    F.s(smooth(H(0.12, 0.52), H(0.30, 0.72), H(0.48, 0.84)), w=lw * 0.5, a=0.35, g=g, lo=lo)
    # eye, brow, mouth by expression
    ex, ey = 0.70, -0.06
    lid_up = {'calm': 0.0, 'grief': 0.05, 'smile': 0.02, 'speak': 0.0, 'fear': -0.05, 'stern': 0.04,
              'closed': 0.0, 'down': 0.06}.get(expr, 0.0)
    if expr in ('closed',):
        F.s(smooth(H(ex - 0.2, ey), H(ex - 0.08, ey + 0.05), H(ex + 0.06, ey + 0.01)), w=lw * 0.85, g=g, lo=lo)
        F.s(smooth(H(ex - 0.06, ey + 0.06), H(ex - 0.01, ey + 0.12)), w=lw * 0.4, a=0.6, g=g, lo=lo)
    elif expr == 'down':
        F.s(smooth(H(ex - 0.2, ey - 0.01), H(ex - 0.08, ey + 0.04), H(ex + 0.07, ey + 0.03)), w=lw * 0.85, g=g, lo=lo)
        F.s(smooth(H(ex - 0.14, ey + 0.07), H(ex - 0.02, ey + 0.09)), w=lw * 0.5, a=0.7, g=g, lo=lo)
        F.s(smooth(H(ex - 0.18, ey - 0.08), H(ex - 0.04, ey - 0.07)), w=lw * 0.4, a=0.5, g=g, lo=lo)   # lid crease
    else:
        op = 0.075 if expr != 'fear' else 0.11
        F.s(smooth(H(ex - 0.20, ey - 0.02 + lid_up), H(ex - 0.08, ey - op + lid_up), H(ex + 0.06, ey - 0.01)),
            w=lw * 0.85, g=g, lo=lo)                                       # upper lid
        F.s(smooth(H(ex - 0.15, ey + 0.05), H(ex - 0.03, ey + 0.055), H(ex + 0.06, ey + 0.0)), w=lw * 0.5,
            a=0.75, g=g, lo=lo)                                            # lower lid
        ix = ex - 0.04 + 0.04 * eye_dir
        F.ink(ellpoly(*H(ix, ey - 0.005 + lid_up * 0.4), r * 0.045, r * 0.05, 10), g=g, lo=lo, a=0.95)
        if expr == 'fear':
            F.s(smooth(H(ex - 0.12, ey + 0.09), H(ex + 0.02, ey + 0.08)), w=lw * 0.35, a=0.5, g=g, lo=lo)
    # brow
    by = -0.24
    if expr == 'grief':
        F.s(smooth(H(0.46, by + 0.06), H(0.62, by + 0.03), H(0.80, by - 0.03)), w=lw * 0.75, g=g, lo=lo)
        F.s(smooth(H(0.66, by - 0.10), H(0.74, by - 0.13)), w=lw * 0.4, a=0.5, g=g, lo=lo)
    elif expr == 'fear':
        F.s(smooth(H(0.46, by - 0.02), H(0.64, by - 0.08), H(0.80, by - 0.06)), w=lw * 0.75, g=g, lo=lo)
    elif expr == 'stern':
        F.s(smooth(H(0.46, by - 0.02), H(0.64, by + 0.0), H(0.82, by + 0.05)), w=lw * 0.85, g=g, lo=lo)
    else:
        F.s(smooth(H(0.46, by + 0.0), H(0.64, by - 0.03), H(0.80, by + 0.0)), w=lw * 0.7, g=g, lo=lo)
    mx = 0.93
    if expr == 'smile':
        F.s(smooth(H(mx + 0.01, 0.48), H(mx - 0.08, 0.485), H(mx - 0.16, 0.45)), w=lw * 0.7, g=g, lo=lo)
        F.s(smooth(H(0.60, 0.30), H(0.70, 0.40), H(0.76, 0.46)), w=lw * 0.4, a=0.45, g=g, lo=lo)
    elif expr in ('speak', 'fear'):
        o = 0.035 if expr == 'speak' else 0.05
        F.ink(np.array([H(mx + 0.02, 0.47), H(mx - 0.11, 0.48), H(mx - 0.07, 0.48 + o), H(mx + 0.02, 0.48 + o)]),
              g=g, lo=lo, a=0.85)
    elif expr == 'grief':
        F.s(smooth(H(mx + 0.01, 0.48), H(mx - 0.08, 0.49), H(mx - 0.15, 0.52)), w=lw * 0.7, g=g, lo=lo)
    else:
        F.s(smooth(H(mx + 0.01, 0.48), H(mx - 0.08, 0.49), H(mx - 0.14, 0.49)), w=lw * 0.7, g=g, lo=lo)
    if kind == 'old':
        F.s(smooth(H(0.80, 0.36), H(0.74, 0.46), H(0.73, 0.56)), w=lw * 0.4, a=0.45, g=g, lo=lo)
        F.s(smooth(H(0.52, -0.02), H(0.46, 0.03)), w=lw * 0.35, a=0.4, g=g, lo=lo)
    return dict(c=(cx, cy), r=r, hf=hf, H=H)


# ---------------------------------------------------------------- hair, beards, headgear (figure scale)
def _flow(F, A, B, n, g='head', lo=3, w=1.0, a=0.5, trim=0.12, seed=0, wav=0.0):
    """n strand lines flowing between two curves A and B (same direction), trimmed at random at both ends"""
    rng = np.random.default_rng(seed)
    N = 40
    A = _resample(A, max(1.0, _plen(A) / N))
    B = _resample(B, max(1.0, _plen(B) / N))
    m = min(len(A), len(B))
    A = A[np.linspace(0, len(A) - 1, m).astype(int)]
    B = B[np.linspace(0, len(B) - 1, m).astype(int)]
    for k in range(n):
        t = (k + 0.5) / n + rng.uniform(-0.3, 0.3) / n
        P = A * (1 - t) + B * t
        i0 = int(rng.uniform(0, trim) * m)
        i1 = m - int(rng.uniform(0, trim) * m)
        Q = P[i0:i1]
        if wav:
            Q = Q + _normals(Q) * (wav * np.sin(np.linspace(0, 3 * math.pi, len(Q)) + k))[:, None]
        if len(Q) > 2:
            F.s(Q, w=w, a=a * rng.uniform(0.7, 1.0), g=g, lo=lo)


def _plen(P):
    return float(np.sum(np.hypot(*np.diff(np.asarray(P, float), axis=0).T)))


def _strands(F, P0, P1, n, g='head', lo=3, w=1.0, a=0.5, bulge=0.0):
    """n strand lines between two guide curves (each resampled), for hair masses"""
    A = _resample(P0, 2.0)
    B = _resample(P1, 2.0)
    for k in range(n):
        t = (k + 0.5) / n
        ia, ib = int(t * (len(A) - 1)), int(t * (len(B) - 1))
        p, q = A[ia], B[ib]
        m = (p + q) / 2 + np.array([bulge, -abs(bulge)]) * math.sin(math.pi * t)
        F.s(smooth(tuple(p), tuple(m), tuple(q)), w=w, a=a, g=g, lo=lo)


def _hair(F, hd, style, col=HAIRD, lo=3, g='head', lw=None, ribbon=OCHRE):
    """hair masses over a profile head (from _head). style:
       bun      hair drawn back over the crown into a knot at the nape, bound by a ribbon (Persephone, girls)
       veiled   only the wave of hair at the forehead shows (under a veil or hood)
       long     loose hair down the back (a maiden of Ocean)
       sakkos   hair in a cloth bag behind (a working girl)
       cropped  short cropped hair (the slave in the procession)
       man      thick hair to the nape with a fillet (Hades, Zeus, lords)
       curls    short curls (Helios, Hermes)
    """
    (cx, cy), r, hf, H = hd['c'], hd['r'], hd['hf'], hd['H']
    lw = lw or max(1.4, r * 0.11)
    if style in ('bun', 'long', 'sakkos', 'veiled', 'cropped'):
        cap = smooth(H(0.56, -0.62), H(0.62, -0.80), H(0.40, -1.04), H(0.0, -1.10), H(-0.46, -0.98), H(-0.82, -0.62),
                     H(-0.94, -0.18), H(-0.86, 0.22), H(-0.62, 0.50))
        inner = smooth(H(-0.62, 0.50), H(-0.30, 0.34), H(-0.12, 0.10), H(0.06, -0.10), H(0.22, -0.30),
                       H(0.40, -0.44), H(0.56, -0.62))
        if style == 'cropped':
            cap = smooth(H(0.58, -0.66), H(0.52, -0.90), H(0.2, -1.03), H(-0.3, -1.0), H(-0.72, -0.72), H(-0.88, -0.3),
                         H(-0.80, 0.16), H(-0.6, 0.4))
            inner = smooth(H(-0.6, 0.4), H(-0.28, 0.16), H(0.0, -0.18), H(0.3, -0.46), H(0.58, -0.66))
        mass = np.vstack([cap, inner[1:]])
        F.occ(mass, g=g, lo=lo)
        F.s(cap, w=lw, g=g, lo=lo)
        F.s(inner, w=lw * 0.7, a=0.85, g=g, lo=lo)
        F.wash(mass, col, 0.62, g=g, lo=lo)
        # strands sweep from the hairline back toward the knot
        nstr = 4 if r < 40 else 11
        _flow(F, inner[::-1], cap, nstr, g=g, lo=lo, w=lw * (0.42 if r < 40 else 0.3), a=0.55, trim=0.18, seed=int(r),
              wav=0.0 if r < 40 else r * 0.012)
        # a soft wave of hair over the brow
        F.s(smooth(H(0.58, -0.64), H(0.46, -0.56), H(0.40, -0.64), H(0.28, -0.52), H(0.24, -0.40)), w=lw * 0.55,
            a=0.75, g=g, lo=lo)
        if style == 'bun':
            kc = H(-0.98, -0.32)
            knot = ellpoly(kc[0], kc[1], r * 0.36, r * 0.30, 22)
            F.occ(knot, g=g, lo=lo)
            F.s(ell(kc[0], kc[1], r * 0.36, r * 0.30), w=lw, g=g, lo=lo)
            F.wash(knot, col, 0.66, g=g, lo=lo)
            for k in range(3):
                F.s(arc(kc[0] + hf * r * 0.03 * k, kc[1] + r * 0.02 * k, r * (0.30 - 0.07 * k), r * (0.24 - 0.05 * k),
                        200 + 40 * k, 420 + 30 * k, 18), w=lw * 0.42, a=0.6, g=g, lo=lo)
            # ribbon: a band over the crown and a wrap round the knot, with two short ends
            band = smooth(H(0.44, -0.82), H(0.0, -1.06), H(-0.50, -0.94), H(-0.76, -0.62))
            bw_ = r * (0.09 if r < 40 else 0.055)
            F.s(band, w=lw * 0.9, g=g, lo=lo)
            F.s(band + np.array([hf * -0.5, bw_]), w=lw * 0.6, a=0.8, g=g, lo=lo)
            F.wash(np.vstack([band, (band + np.array([hf * -0.5, bw_]))[::-1]]), ribbon, 0.75 if r < 40 else 0.55, g=g, lo=lo)
            # a loose lock in front of the ear
            F.s(smooth(H(0.30, -0.42), H(0.22, -0.14), H(0.28, 0.12)), w=lw * 0.55, a=0.8, g=g, lo=lo)
        elif style == 'long':
            fall = smooth(H(-0.86, 0.22), H(-1.02, 0.9), H(-0.96, 1.8), H(-0.80, 2.6))
            fin = smooth(H(-0.80, 2.6), H(-0.50, 2.2), H(-0.44, 1.4), H(-0.44, 0.8), H(-0.62, 0.50))
            mass2 = np.vstack([fall, fin[1:]])
            F.occ(mass2, g=g, lo=lo)
            F.s(fall, w=lw, g=g, lo=lo)
            F.s(fin, w=lw * 0.8, g=g, lo=lo)
            F.wash(mass2, col, 0.6, g=g, lo=lo)
            for k in range(3):
                F.s(smooth(H(-0.8 + 0.1 * k, 0.4), H(-0.86 + 0.12 * k, 1.3), H(-0.74 + 0.1 * k, 2.2)), w=lw * 0.45,
                    a=0.55, g=g, lo=lo)
            band = smooth(H(0.44, -0.82), H(0.0, -1.06), H(-0.50, -0.94), H(-0.86, -0.56))
            F.s(band, w=lw * 0.8, g=g, lo=lo)
        elif style == 'sakkos':
            bag = smooth(H(0.30, -0.92), H(-0.10, -1.16), H(-0.70, -1.10), H(-1.22, -0.70), H(-1.30, -0.10),
                         H(-1.02, 0.36), H(-0.62, 0.46), H(-0.30, 0.20), H(0.0, -0.40), H(0.30, -0.92))
            F.occ(bag, g=g, lo=lo)
            F.s(bag, w=lw, g=g, lo=lo)
            F.wash(bag, ribbon, 0.55, g=g, lo=lo)
            for k in range(3):
                F.s(smooth(H(0.1 - 0.3 * k, -1.0 + 0.04 * k), H(-0.3 - 0.3 * k, -0.6), H(-0.4 - 0.25 * k, 0.1)),
                    w=lw * 0.45, a=0.5, g=g, lo=lo)
        elif style == 'veiled':
            F.s(smooth(H(0.56, -0.64), H(0.40, -0.58), H(0.26, -0.70), H(0.12, -0.62)), w=lw * 0.6, a=0.8, g=g, lo=lo)
        return
    if style in ('man', 'curls'):
        pts = [H(0.60, -0.66), H(0.62, -0.86), H(0.36, -1.06), H(-0.10, -1.12), H(-0.60, -0.96), H(-0.92, -0.56),
               H(-1.00, -0.08), H(-0.92, 0.40), H(-0.70, 0.72)]
        cap = smooth(*pts)
        inner = smooth(H(-0.70, 0.72), H(-0.40, 0.56), H(-0.24, 0.30), H(-0.10, -0.06), H(0.14, -0.30),
                       H(0.40, -0.46), H(0.60, -0.66))
        mass = np.vstack([cap, inner[1:]])
        F.occ(mass, g=g, lo=lo)
        if style == 'curls':
            # a scalloped outline of small curls
            C = _resample(cap, r * 0.26)
            N = _normals(C)
            for i in range(len(C) - 1):
                p, q = C[i], C[i + 1]
                m = (p + q) / 2 + N[i] * hf * r * 0.12 * (1 if hf > 0 else 1)
                F.s(smooth(tuple(p), tuple(m), tuple(q)), w=lw * 0.9, g=g, lo=lo)
        else:
            F.s(cap, w=lw, g=g, lo=lo)
        F.s(inner, w=lw * 0.7, a=0.85, g=g, lo=lo)
        F.wash(mass, col, 0.72 if r < 40 else 0.5, g=g, lo=lo)
        if style == 'curls':
            for (u, v) in [(0.1, -0.86), (-0.34, -0.84), (-0.66, -0.52), (-0.72, -0.04), (-0.58, 0.36), (-0.3, -0.36)]:
                p = H(u, v)
                F.s(arc(p[0], p[1], r * 0.1, r * 0.09, 160, 430, 10), w=lw * 0.45, a=0.55, g=g, lo=lo)
        else:
            if col[0] + col[1] + col[2] < 300 and r < 40:
                F.ink(mass, g=g, lo=lo, a=0.45)
            if r >= 40:
                _flow(F, inner[::-1], cap, 14, g=g, lo=lo, w=lw * 0.42, a=0.6, trim=0.15, seed=3, wav=r * 0.014)
            for k in range(4):
                F.s(smooth(H(0.48 - 0.16 * k, -0.78 + 0.1 * k), H(0.0 - 0.18 * k, -0.88 + 0.18 * k),
                           H(-0.56 - 0.06 * k, -0.44 + 0.22 * k), H(-0.66 - 0.02 * k, 0.1 + 0.14 * k)), w=lw * 0.45,
                    a=0.55, g=g, lo=lo)


def _beard(F, hd, kind='dark', col=HAIRD, lo=3, g='head', lw=None):
    """kind: dark (Hades: a full, squared dark beard), curly (Zeus: fuller, curled), grey, trim (lords, short)"""
    (cx, cy), r, hf, H = hd['c'], hd['r'], hd['hf'], hd['H']
    lw = lw or max(1.4, r * 0.11)
    L = {'dark': 1.55, 'curly': 1.7, 'grey': 1.5, 'trim': 1.18}[kind]
    P = smooth(H(0.86, 0.40), H(1.0, 0.50), H(1.0, 0.70), H(0.98, 0.95), H(0.92, L - 0.08), H(0.70, L), H(0.40, L - 0.14),
               H(0.16, L - 0.40), H(-0.04, 0.80), H(-0.20, 0.44), H(-0.18, 0.14), H(0.10, 0.36), H(0.40, 0.46),
               H(0.62, 0.36), H(0.86, 0.40))
    F.occ(P, g=g, lo=lo)
    F.s(P, w=lw, g=g, lo=lo)
    c = {'grey': HAIRG}.get(kind, col)
    if kind == 'dark':
        if r < 40:
            F.ink(P, g=g, lo=lo, a=0.72)
        else:
            F.wash(P, c, 0.62, g=g, lo=lo)
    else:
        F.wash(P, c, 0.66, g=g, lo=lo)
    nst = 5 if kind != 'trim' else 3
    for k in range(nst):
        u = 0.14 + 0.16 * k
        F.s(smooth(H(u + 0.04, 0.62), H(u + 0.08, 0.62 + 0.4 * (L - 0.6)), H(u + 0.02, L - 0.1 - 0.06 * (k % 2))),
            w=lw * 0.45, a=0.55 if kind != 'dark' else 0.35, g=g, lo=lo)
    if kind == 'curly':
        for (u, v) in [(0.3, 1.0), (0.6, 1.1), (0.82, 1.3), (0.5, 1.4), (0.2, 1.2), (0.7, 0.86)]:
            p = H(u, v)
            F.s(arc(p[0], p[1], r * 0.1, r * 0.09, 160, 470, 12), w=lw * 0.45, a=0.6, g=g, lo=lo)
    # moustache over the lip
    F.s(smooth(H(1.0, 0.37), H(0.92, 0.44), H(0.78, 0.47), H(0.66, 0.52)), w=lw * 0.9, g=g, lo=lo)
    # redraw the mouth line on top so it reads through a dark beard
    F.s(smooth(H(0.94, 0.49), H(0.84, 0.50)), w=lw * 0.6, a=0.9, g=g, lo=lo)


def _wheat_ear(F, base, ang, L, lw=1.2, g='head', lo=4, a=1.0, col=OCHRE, wash=0.7):
    """one ear of wheat: a stalk from base along ang and a head of paired grains with awns"""
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([-d[1], d[0]])
    b = np.asarray(base, float)
    tip = b + d * L
    F.s(seg(b, b + d * L * 0.45), w=lw, g=g, lo=lo, a=a)
    h0 = b + d * L * 0.42
    m = 5
    pts = []
    for k in range(m):
        c = h0 + d * (L * 0.58) * (k / m)
        for sgn in (1, -1):
            g0 = c + n * sgn * L * 0.055
            gr = smooth(tuple(c), tuple(g0 + d * L * 0.04), tuple(c + d * L * 0.11 + n * sgn * L * 0.02))
            F.s(gr, w=lw * 0.9, g=g, lo=lo, a=a)
            F.s(seg(c + d * L * 0.1 + n * sgn * L * 0.03, c + d * L * 0.26 + n * sgn * L * 0.1), w=lw * 0.45,
                a=0.6 * a, g=g, lo=lo)
            pts.append(g0)
    hull = np.array([h0 + n * L * 0.06, tip + n * L * 0.02, tip - n * L * 0.02, h0 - n * L * 0.06])
    F.wash(hull, col, wash, g=g, lo=lo)


def _crown(F, hd, kind, lo=4, g='head', lw=None):
    """kind: diadem (thin band, Persephone queen), polos (Rhea: a low cylinder crown), radiate (Helios),
    wheat (ears of wheat in the hair, Demeter), laurel (a Roman), fillet (plain band)"""
    (cx, cy), r, hf, H = hd['c'], hd['r'], hd['hf'], hd['H']
    lw = lw or max(1.4, r * 0.11)
    if kind == 'diadem':
        hh = 0.14 if r < 40 else 0.09
        b = smooth(H(0.58, -0.72), H(0.30, -0.98), H(-0.1, -1.1), H(-0.5, -1.0))
        top = smooth(H(0.57, -0.72 - hh), H(0.31, -0.98 - hh * 1.4), H(-0.08, -1.1 - hh * 1.5), H(-0.32, -1.08 - hh),
                     H(-0.5, -1.0))
        P = np.vstack([b, top[::-1]])
        F.occ(P, g=g, lo=lo)
        F.s(b, w=lw * 0.8, g=g, lo=lo)
        F.s(top, w=lw * 0.8, g=g, lo=lo)
        F.wash(P, GOLDW, 0.85, g=g, lo=lo)
        for t in (0.25, 0.5, 0.75):
            i = int(t * (len(b) - 1)); j = int(t * (len(top) - 1))
            F.s(seg(b[i], top[j]), w=lw * 0.45, a=0.7, g=g, lo=lo)
    elif kind == 'polos':
        P = np.array([H(0.5, -0.84), H(0.56, -1.36), H(-0.62, -1.44), H(-0.70, -0.86), H(0.0, -1.0)])
        P = smooth(H(0.52, -0.80), H(0.60, -1.30), H(0.0, -1.40), H(-0.66, -1.38), H(-0.72, -0.84), H(-0.1, -1.0), H(0.52, -0.80))
        F.occ(P, g=g, lo=lo)
        F.s(P, w=lw, g=g, lo=lo)
        F.s(smooth(H(0.56, -1.16), H(0.0, -1.26), H(-0.70, -1.16)), w=lw * 0.5, a=0.7, g=g, lo=lo)
        F.wash(P, GOLDW, 0.8, g=g, lo=lo)
        for u in (-0.4, -0.05, 0.3):
            p = H(u, -1.12)
            F.s(ell(p[0], p[1], r * 0.06, r * 0.06), w=lw * 0.45, g=g, lo=lo)
    elif kind == 'radiate':
        for k in range(9):
            a = math.radians(-160 + 140 * k / 8)
            p0 = (cx + hf * math.cos(a) * r * 1.02, cy + math.sin(a) * r * 1.05)
            p1 = (cx + hf * math.cos(a) * r * 1.62, cy + math.sin(a) * r * 1.62)
            pm = (cx + hf * math.cos(a + 0.09) * r * 1.04, cy + math.sin(a + 0.09) * r * 1.06)
            pm2 = (cx + hf * math.cos(a - 0.09) * r * 1.04, cy + math.sin(a - 0.09) * r * 1.06)
            P = np.array([pm2, p1, pm])
            F.occ(P, g=g, lo=lo - 2)
            F.s(np.vstack([P, P[:1]]), w=lw * 0.7, g=g, lo=lo - 2)
            F.wash(P, GOLDW, 0.85, g=g, lo=lo - 2)
        b = smooth(H(0.58, -0.72), H(0.24, -1.0), H(-0.3, -1.04), H(-0.82, -0.66))
        F.s(b, w=lw * 0.9, g=g, lo=lo)
    elif kind == 'wheat':
        big = r >= 40
        spots = [(-0.55, -1.02, -62), (-0.12, -1.16, -42), (0.28, -1.08, -18)] if not big else \
            [(-0.62, -1.04, -40), (-0.30, -1.16, -24), (0.02, -1.20, -10), (0.32, -1.10, 6)]
        for k, (u, v, ang) in enumerate(spots):
            p = H(u, v)
            a = math.radians(ang if hf > 0 else 180 - ang)
            _wheat_ear(F, p, a, r * ((1.1 - 0.1 * k) if not big else 0.5), lw=lw * 0.62, g=g, lo=lo)
        b = smooth(H(0.60, -0.80), H(0.30, -1.06), H(-0.2, -1.16), H(-0.6, -1.06))
        F.s(b, w=lw * 0.8, g=g, lo=lo)
    elif kind == 'laurel':
        b = smooth(H(0.56, -0.74), H(0.2, -1.0), H(-0.4, -0.98), H(-0.86, -0.6))
        F.s(b, w=lw * 0.6, g=g, lo=lo)
        B = _resample(b, r * 0.18)
        for i in range(1, len(B) - 1):
            p = B[i]
            for sgn in (1, -1):
                q = p + np.array([-hf * r * 0.14, sgn * r * 0.1])
                F.s(smooth(tuple(p), tuple((p + q) / 2 + np.array([0, sgn * r * 0.04])), tuple(q)), w=lw * 0.55, g=g, lo=lo)
        F.wash(np.vstack([b + [0, -r * 0.08], (b + [0, r * 0.08])[::-1]]), LEAF, 0.6, g=g, lo=lo)
    elif kind == 'fillet':
        b = smooth(H(0.56, -0.74), H(0.2, -1.0), H(-0.4, -0.98), H(-0.86, -0.6))
        F.s(b, w=lw * 0.9, g=g, lo=lo)


def _petasos(F, hd, lo=4, g='head', lw=None, col=UMBERW):
    """Hermes' traveller's hat: a low crown with a wide round brim"""
    (cx, cy), r, hf, H = hd['c'], hd['r'], hd['hf'], hd['H']
    lw = lw or max(1.4, r * 0.11)
    brim = smooth(H(1.22, -0.60), H(0.6, -0.86), H(-0.2, -0.86), H(-1.02, -0.70), H(-1.14, -0.58), H(-0.4, -0.56),
                  H(0.6, -0.5), H(1.22, -0.60))
    crown = smooth(H(0.56, -0.74), H(0.46, -1.24), H(-0.1, -1.36), H(-0.56, -1.2), H(-0.62, -0.74))
    P = np.vstack([crown, [H(0.56, -0.74)]])
    F.occ(P, g=g, lo=lo)
    F.occ(brim, g=g, lo=lo)
    F.s(crown, w=lw, g=g, lo=lo)
    F.s(brim, w=lw, g=g, lo=lo)
    F.wash(P, col, 0.6, g=g, lo=lo)
    F.wash(brim, col, 0.5, g=g, lo=lo)
    F.s(seg(H(0.2, -0.56), H(0.2, 0.74)), w=lw * 0.4, a=0.6, g=g, lo=lo)      # chin strap
    # two small wings on the crown
    for d_ in (0, 1):
        p = H(-0.3 + 0.1 * d_, -1.06)
        F.s(smooth(p, (p[0] - hf * r * 0.5, p[1] - r * (0.45 - 0.1 * d_)), (p[0] - hf * r * 0.7, p[1] - r * 0.2),
                   (p[0] - hf * r * 0.2, p[1] + r * 0.02)), w=lw * 0.6, g=g, lo=lo)


def _veil_shape(hd, kind, k=1.0):
    """polygon of a veil over the head and down the back (world). kind: long (to the hip), short (to the shoulder
    blades), hood (the nurse: forward over the brow, down to the knee-ish handled by the cloak)."""
    (cx, cy), r, hf, H = hd['c'], hd['r'], hd['hf'], hd['H']
    if kind == 'hood':
        P = smooth(H(0.70, -0.40), H(0.76, -0.86), H(0.30, -1.22), H(-0.40, -1.22), H(-1.06, -0.84), H(-1.30, 0.0),
                   H(-1.46, 1.2), H(-1.60, 2.6), H(-0.40, 2.4), H(-0.30, 1.1), H(-0.30, 0.4), H(0.10, -0.40),
                   H(0.44, -0.58), H(0.70, -0.40))
        return P
    drop = {'long': 3.6, 'short': 2.2}[kind]
    P = smooth(H(0.62, -0.64), H(0.58, -0.92), H(0.20, -1.18), H(-0.40, -1.20), H(-1.00, -0.88), H(-1.22, -0.12),
               H(-1.30, 0.9 * k), H(-1.36, drop * 0.55), H(-1.24, drop * 0.92), H(-1.02, drop), H(-0.80, drop * 0.9),
               H(-0.66, drop * 0.5), H(-0.56, 0.9), H(-0.44, 0.30), H(-0.10, -0.38), H(0.30, -0.60), H(0.62, -0.64))
    return P


# ======================================================================= the body rig
# Landmarks (k=1, standing, facing +x): head centre (8, -238), head r 20.5; nape (-4, -214); throat (16, -212);
# near shoulder joint (4, -200); waist -150; hip -126; knee -72; ankle -10. Upper arm 48, forearm 44, hand about 22.
HEAD_C = np.array([8.0, -238.0])
HEAD_R = 20.5
NECK = np.array([6.0, -214.0])
SHOULDER_N = np.array([6.0, -199.0])
SHOULDER_F = np.array([-6.0, -202.0])
WAIST_Y = -150.0
L_UP, L_FORE = 48.0, 44.0


class Spec(dict):
    """pose / dress parameters for _rig (a dict with attribute access)"""
    __getattr__ = dict.get


def _xf_factory(sp):
    """build the point transform for the groups: legs | upper | head | veil | arm | ground"""
    bow = sp.bow or 0.0
    tilt = sp.tilt or 0.0
    lean = sp.lean or 0.0
    seated = sp.seat is not None
    waist = WAIST_Y + (sp.seat_dy or 0.0) + (sp.dy or 0.0)
    pivot = np.array([4.0, waist])
    neck = NECK + np.array([0, (sp.seat_dy or 0.0) + (sp.dy or 0.0)])

    def bend(P):
        if abs(bow) < 1e-5:
            return P
        w = np.clip((waist + 16 - P[:, 1]) / 32.0, 0, 1)
        w = w * w * (3 - 2 * w)
        out = P.copy()
        cs, sn = np.cos(bow * w), np.sin(bow * w)
        d = P - pivot
        out[:, 0] = pivot[0] + d[:, 0] * cs - d[:, 1] * sn
        out[:, 1] = pivot[1] + d[:, 0] * sn + d[:, 1] * cs
        return out

    def headx(P):
        return rot(P, neck, tilt) if tilt else P

    def leanx(P):
        return rot(P, (0, 0), lean) if lean else P

    def X(P, g):
        P = np.asarray(P, float)
        if g == 'ground':
            return P
        if g == 'head':
            P = bend(headx(P))
        elif g == 'veil':
            w = np.clip((neck[1] - P[:, 1]) / 18.0, 0, 1)[:, None]
            P = bend(headx(P) * w + P * (1 - w))
        elif g == 'upper':
            P = bend(P)
        return leanx(P)
    X.bend = bend
    X.headx = headx
    X.leanx = leanx
    X.neck = neck
    return X


def _posed_point(X, p, g='upper'):
    return X(np.array([p], float), g)[0]


# ---- natural arms: a two-bone solve that never leaves a straight 'T' arm or a square elbow
ARM_RAISED_MAX = math.radians(154.0)   # a raised arm keeps a soft bend (>= 26 deg)
ARM_HANG_MAX = math.radians(170.0)     # a hanging arm may be nearly straight
SQUARE_DOWN = 36.0                     # an elbow this many degrees below the shoulder hangs naturally (any fold)
SQUARE_THETA = 130.0                   # an elbow opened wider than this is a soft, natural bend
SQUARE_UP = -55.0                      # an upper arm raised this steeply (hand overhead) may fold to 60 deg


def _ik2(sx, sy, hx, hy, L1, L2, prefer):
    """pure-float two-bone solve with the natural reach limit -> (ex, ey, wx, wy, theta_deg, phi_deg)"""
    vx, vy = hx - sx, hy - sy
    d = math.hypot(vx, vy)
    tmax = ARM_RAISED_MAX if hy < sy + 0.4 * L1 else ARM_HANG_MAX
    dmax = math.sqrt(L1 * L1 + L2 * L2 - 2 * L1 * L2 * math.cos(tmax))
    if d > dmax:
        hx, hy = sx + vx / d * dmax, sy + vy / d * dmax
        vx, vy, d = hx - sx, hy - sy, dmax
    dmin = abs(L1 - L2) + 1.0
    if d < dmin:
        if d < 1e-6:
            vx, vy, d = 0.0, 1.0, 1.0
        hx, hy = sx + vx / d * dmin, sy + vy / d * dmin
        vx, vy, d = hx - sx, hy - sy, dmin
    a = math.atan2(vy, vx)
    b = math.acos(max(-1.0, min(1.0, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    e1 = (sx + L1 * math.cos(a + b), sy + L1 * math.sin(a + b))
    e2 = (sx + L1 * math.cos(a - b), sy + L1 * math.sin(a - b))
    if prefer == 'down':
        e = e1 if e1[1] >= e2[1] else e2
    elif prefer == 'up':
        e = e1 if e1[1] < e2[1] else e2
    elif prefer == 'back':
        e = e1 if e1[0] < e2[0] else e2
    else:
        e = e1 if e1[0] > e2[0] else e2
    th = math.degrees(math.acos(max(-1.0, min(1.0, (L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2)))))
    phi = math.degrees(math.atan2(e[1] - sy, abs(e[0] - sx) + 1e-9))
    return e[0], e[1], hx, hy, th, phi


def _is_square(th, phi):
    """the banned elbow: upper arm out roughly level (or raised a little), forearm folded up or down at about a
    right angle. phi = upper arm angle below the horizontal (deg), th = the elbow's inside angle (deg)."""
    if phi >= SQUARE_DOWN or th >= SQUARE_THETA:
        return False
    if phi <= SQUARE_UP and th >= 60.0:
        return False
    return True


# fix round 3 (the owner's standing rule, flagged by Gemini on every instance): no elbow whose inside angle lies in
# the right-angle band, whichever way the arm points (upper arm level with the forearm hanging or raised, upper arm
# hanging with the forearm level, a raised arm folded at 90 deg), unless the hand rests on the body or the face or
# holds something close against the chest, with the elbow low and in.
BAND_LO, BAND_HI = 70.0, 124.0
NEAR_PHI = 50.0            # a hand on the body is allowed a folded elbow only with the upper arm hanging this low
ELBOW_LOG = None           # a list to append (theta, phi, near) of every arm drawn (the film-wide elbow scan)


def _elbow_bad(th, phi, near):
    if _is_square(th, phi) and not near:
        return True
    if BAND_LO <= th <= BAND_HI:
        return not (near and phi >= NEAR_PHI)
    return False


def _near_body_fn(S, seated=False):
    """hand-near-body test for a rig arm (posed coords, figure facing +x), from the shoulder S: the hand on the chest
    or belly (or holding something close against them), on the hip or back, at the face, or on the lap"""
    sx, sy = float(S[0]), float(S[1])

    def near(wx, wy):
        dx, dy = wx - sx, wy - sy
        if math.hypot(dx - 2.0, dy + 39.0) < 42.0:        # at the face / head
            return True
        if -32.0 <= dx <= 44.0 and -15.0 < dy < 80.0:      # against the chest, belly, hip or back, or close in front
            return True
        if seated and dx <= 80.0 and 40.0 <= dy <= 95.0:   # on the lap / thigh
            return True
        return False
    return near


def _arm_solve(S, H, L1, L2, prefer='down', free=False, near=None):
    """the elbow and the wrist actually reached for a hand wanted at H. The two-bone solve keeps the elbow on the
    `prefer` side; then a pose whose elbow would be square (see _elbow_bad: the right-angle band, or the upper arm
    out level with the forearm folded) has its wrist moved to the nearest natural place (elbow dropped, the arm
    opened, or the hand brought in against the body). free=True no longer turns that off (fix round 3): nothing
    draws a square elbow. near(x, y) -> True where the hand would rest on the body. Returns (E, W, moved)."""
    sx, sy = float(S[0]), float(S[1])
    hx, hy = float(H[0]), float(H[1])
    nr = near or (lambda x, y: False)
    ex, ey, wx, wy, th, phi = _ik2(sx, sy, hx, hy, L1, L2, prefer)
    n0 = nr(wx, wy)
    if not _elbow_bad(th, phi, n0):
        if ELBOW_LOG is not None:
            ELBOW_LOG.append((th, phi, n0))
        return np.array([ex, ey]), np.array([wx, wy]), False
    best = None
    for r in range(4, 120, 4):
        for k in range(36):
            t = k * TAU / 36
            cx, cy = hx + r * math.cos(t), hy + r * math.sin(t)
            e2x, e2y, w2x, w2y, th2, ph2 = _ik2(sx, sy, cx, cy, L1, L2, prefer)
            n2 = nr(w2x, w2y)
            if _elbow_bad(th2, ph2, n2):
                continue
            # prefer opening the arm (dropping the elbow, the hand lower and further out) over closing it, and
            # keep a hand that was meant away from the body away from it (no torch pulled through the chest)
            cost = r + 0.25 * math.hypot(w2x - cx, w2y - cy) + (0.0 if cy >= hy else 1.0 * (hy - cy))
            cost += 14.0 if th2 < BAND_LO else 0.0
            cost += 12.0 if (n2 and not n0) else 0.0
            if best is None or cost < best[0]:
                best = (cost, e2x, e2y, w2x, w2y, th2, ph2, n2)
        if best is not None and best[0] <= r + 4:
            break
    if best is None:
        if ELBOW_LOG is not None:
            ELBOW_LOG.append((th, phi, n0))
        return np.array([ex, ey]), np.array([wx, wy]), False
    if ELBOW_LOG is not None:
        ELBOW_LOG.append((best[5], best[6], best[7]))
    return np.array([best[1], best[2]]), np.array([best[3], best[4]]), True


def _deloop(P):
    """remove the small loops a tight bend makes in an offset outline (the inside of a folded elbow): wherever the
    polyline crosses itself, the part between the two crossing segments is cut out"""
    P = np.asarray(P, float)
    for _ in range(4):
        n = len(P)
        if n < 5:
            return P
        a0, a1 = P[:-1], P[1:]
        d = a1 - a0
        # all segment pairs (i, j), j >= i + 2
        I, J = np.triu_indices(n - 1, 2)
        if len(I) == 0:
            return P
        p, r = a0[I], d[I]
        q, s_ = a0[J], d[J]
        den = r[:, 0] * s_[:, 1] - r[:, 1] * s_[:, 0]
        ok = np.abs(den) > 1e-9
        qp = q - p
        t = np.where(ok, (qp[:, 0] * s_[:, 1] - qp[:, 1] * s_[:, 0]) / np.where(ok, den, 1), -1)
        u_ = np.where(ok, (qp[:, 0] * r[:, 1] - qp[:, 1] * r[:, 0]) / np.where(ok, den, 1), -1)
        hit = ok & (t > 0) & (t < 1) & (u_ > 0) & (u_ < 1)
        if not hit.any():
            return P
        k = int(np.argmax(hit))
        i, j = int(I[k]), int(J[k])
        x = p[k] + r[k] * t[k]
        P = np.vstack([P[:i + 1], [x], P[j + 1:]])
    return P


def _cap_pts(c, n0, u, sgn, n=12):
    """a half circle round the back of a joint at c, from the A side (n0 offset) to the B side"""
    rr = max(1e-6, float(np.hypot(*n0)))
    a0 = math.atan2(n0[1], n0[0])
    return np.array([c + rr * np.array([math.cos(a0 + sgn * t), math.sin(a0 + sgn * t)])
                     for t in np.linspace(0, math.pi, n)])


def _up_runs(P, cy, margin):
    """the runs of polyline P lying above y = cy - margin (the visible top of a shoulder cap)"""
    keep = P[:, 1] < cy - margin
    runs, cur = [], []
    for p, k in zip(P, keep):
        if k:
            cur.append(p)
        elif cur:
            runs.append(np.array(cur)); cur = []
    if cur:
        runs.append(np.array(cur))
    return [r_ for r_ in runs if len(r_) >= 2]


def _arm(F, sp, X, side, hand, kind='relaxed', sleeve='short', col=LINEN, skin=SKIN, prefer='down', wrist=0.0,
         lo=None, wa=0.42, aim=None, free=False, sleeve_a=None, sh_off=None):
    """an arm from the (posed) shoulder to `hand` (the wrist, in posed, pre-lean coords). side 'n' near, 'f' far.
    The elbow is found by a natural two-bone solve (_arm_solve): it hangs below the shoulder-hand line
    (prefer='down'), a raised arm keeps a soft bend, and a pose that would give a square elbow has its wrist moved
    to the nearest natural place (free=True turns that off). The limb is a tapered outline (deltoid, elbow,
    forearm belly, wrist). sleeve: short (the chiton sleeve, pinned along the top of the upper arm and hanging
    below it: it moves with the upper arm) | long (to the wrist) | bare | cloak (heavy, to the wrist).
    wrist: extra hand angle (radians) relative to the forearm; aim=(x, y) points the hand at that point instead.
    Returns (grip point, hand angle)."""
    if hand is None:
        return None, 0.0
    sh = SHOULDER_N if side == 'n' else SHOULDER_F
    sh = sh + np.array([0, (sp.seat_dy or 0.0) + (sp.dy or 0.0)])
    if sh_off is not None:
        sh = sh + np.asarray(sh_off, float)
    S = X.bend(np.array([sh], float))[0]
    kk = sp.arm_k or 1.0
    H0 = np.asarray(hand, float)
    E, Hh, moved = _arm_solve(S, H0, L_UP * kk, L_FORE * kk, prefer, free,
                              near=_near_body_fn(S, seated=sp.seat is not None and sp.seat != 'chariot'))
    lo = lo if lo is not None else (5 if side == 'n' else -1)
    far = side == 'f'
    hv = 1.12 if sp.heavy else 1.0
    # full widths: shoulder root, deltoid, mid upper arm, elbow, forearm belly, wrist
    w0, wd, w1, we, wf, w3 = 17.5 * hv, 18.6 * hv, 15.2 * hv, 12.2 * hv, 13.2 * hv, 8.6 * hv
    w0 *= kk; wd *= kk; w1 *= kk; we *= kk; wf *= kk; w3 *= kk
    u = (E - S) / max(1e-6, np.hypot(*(E - S)))
    S0 = S + u * 1.0
    W_ = Hh
    pts = [tuple(S0), tuple(S + (E - S) * 0.18), tuple(S + (E - S) * 0.55), tuple(E), tuple(E + (W_ - E) * 0.3),
           tuple(W_)]
    wids = [w0, wd, w1, we, wf, w3]
    ex = 0.0 if sleeve in ('bare', 'short') else 5.0 * kk
    A, B, _ = _limb_outline(pts, [w + ex for w in wids])
    A, B = _deloop(A), _deloop(B)
    n0 = A[0] - S0
    v_back = -u
    cross = n0[0] * v_back[1] - n0[1] * v_back[0]
    sgn = 1 if cross > 0 else -1
    # the shoulder: a round joint centred on the shoulder itself (not pushed back along the arm), so a raised
    # arm turns about it instead of laying a cap across the chest
    r_cap = (w0 + ex) / 2.0
    cap = _cap_pts(S0, n0, u, sgn)
    if sleeve == 'short':
        cap = S0 + (cap - S0) - np.outer(np.clip((cap - S0) @ (-u), 0, None), -u) * 0.5
    O = np.vstack([cap[::-1], A, B[::-1]])
    L = lambda P: X.leanx(np.asarray(P, float))
    lw = 2.3 if not far else 2.0
    g = 'ground'
    tone = 0.85 if far else 1.0
    F.occ(L(O), g=g, lo=lo)
    # outlines: both sides of the limb from just past the shoulder; of the round shoulder only the part that
    # shows above the joint (the top of the shoulder), never the side that lies on the chest
    ia = int(len(A) * 0.14)
    cap_top = _up_runs(cap, S0[1], 0.3 * r_cap)
    def _outline(width):
        F.s(L(A[ia:]), w=width, g=g, lo=lo)
        F.s(L(B[ia:]), w=width, g=g, lo=lo)
        for run in cap_top:
            F.s(L(run), w=width, g=g, lo=lo)
    if sleeve in ('long', 'cloak'):
        _outline(lw * 1.05)
        F.s(L(seg(A[-1], B[-1])), w=lw * 0.7, g=g, lo=lo)
        F.wash(L(O), col, (0.55 if sleeve == 'cloak' else 0.45) * tone, g=g, lo=lo)
        fa = lambda P, t: P[min(len(P) - 1, max(0, int(t * (len(P) - 1))))]
        F.s(L(smooth(tuple(fa(A, 0.46)), tuple((fa(A, 0.52) + fa(B, 0.52)) / 2 + u * 2), tuple(fa(B, 0.57)))), w=1.1, a=0.5,
            g=g, lo=lo)
        F.s(L(smooth(tuple(fa(A, 0.75)), tuple((fa(A, 0.78) + fa(B, 0.78)) / 2), tuple(fa(B, 0.81)))), w=1.0, a=0.4, g=g, lo=lo)
    else:
        _outline(lw)
        F.wash(L(O), skin, wa * tone, g=g, lo=lo)
        if sleeve == 'short':
            _sleeve(F, S, E, S0, u, sgn, w0, wd, w1, col, sleeve_a if sleeve_a is not None else (sp.col_a or 0.42),
                    tone, lw, lo, L, g)
    hw = X.leanx(np.array([W_]))[0]
    v = W_ - E
    if aim is not None:
        va = np.asarray(aim, float) - W_
        ang = math.atan2(va[1], va[0]) + (sp.lean or 0.0)
    elif moved and Hh[1] > H0[1] + 6 and np.hypot(*(H0 - Hh)) > 8:
        # the wrist was dropped to keep the elbow natural: the hand still reaches up toward where it was meant to go
        va = H0 - Hh
        ang = math.atan2(va[1], va[0]) + (sp.lean or 0.0)
    else:
        ang = math.atan2(v[1], v[0]) + (sp.lean or 0.0) + wrist
    grip = _hand(F, hw, ang, kind, sc=kk * 0.9, col=skin, lo=lo + (0 if far else 1), g=g, wash=0.42 * tone)
    return grip, ang


def _sleeve(F, S, E, S0, u, sgn, w0, wd, w1, col, a, tone, lw, lo, L, g):
    """the chiton sleeve on the upper arm: its top edge pinned along the arm, the cloth hanging a little below
    it (more when the arm is raised level), ending at about 60% of the upper arm. It is built on the upper
    arm's own axis, so it turns with the arm; its root merges into the dress (no outline on the chest side)."""
    Lu = float(np.hypot(*(E - S)))
    n = np.array([-u[1], u[0]])
    # 'below' the arm: the side of the arm's normal that points down the page
    nb = n if n[1] >= 0 else -n
    level = abs(u[0])                       # 1 = upper arm level (cloth hangs most), 0 = hanging straight down
    tt = np.linspace(0.0, 1.0, 14)
    t_end = 0.6
    axis = S0[None, :] + (S + (E - S) * t_end - S0)[None, :] * tt[:, None]
    half = (np.interp(tt, [0, 0.3, 1.0], [w0, wd, w1]) / 2.0 + 2.2)
    sag = (2.0 + 7.5 * level) * np.sin(np.pi * np.clip(tt * 0.95 + 0.05, 0, 1)) * (0.4 + 0.6 * tt)
    top = axis - nb[None, :] * half[:, None]
    bot = axis + nb[None, :] * (half + sag)[:, None]
    # the cuff: from the top edge round to the hanging lower edge, bowed slightly toward the elbow
    hem = smooth(tuple(top[-1]), tuple((top[-1] + bot[-1]) / 2 + u * (3.0 + 2 * level)), tuple(bot[-1] + u * 1.5))
    # the root: round over the shoulder from the lower edge to the top edge (filled, outlined only on top)
    # a short half ellipse round the joint: from the top edge, a little back past the shoulder, to the lower edge
    rr = half[0]
    root = np.array([S0 - nb * rr * math.cos(t_) - u * (0.5 * rr * math.sin(t_)) for t_ in np.linspace(0, math.pi, 10)])
    sl = np.vstack([top, hem[1:], bot[::-1][1:], root[::-1][1:-1]])
    F.occ(L(sl), g=g, lo=lo)
    F.wash(L(sl), col, a * tone, g=g, lo=lo)
    i0 = 3
    F.s(L(top[i0:]), w=lw * 0.95, g=g, lo=lo)
    F.s(L(bot[i0 + 2:]), w=lw * 0.9, g=g, lo=lo)
    F.s(L(hem), w=lw * 0.85, g=g, lo=lo)
    for run in _up_runs(np.vstack([root, top[:i0 + 1]]), S0[1], 0.3 * rr):
        F.s(L(run), w=lw * 0.95, g=g, lo=lo)
    # two pins on the top edge, small folds hanging from them
    for t_ in (0.38, 0.78):
        i = int(t_ * (len(top) - 1))
        c = top[i] + nb * 2.6
        F.s(L(ell(c[0], c[1], 1.3, 1.3)), w=1.0, a=0.8, g=g, lo=lo)
        q1 = bot[min(len(bot) - 1, i + 1)] - nb * 1.5
        F.s(L(smooth(tuple(c + nb * 2), tuple((c + q1) / 2 + u * 1.5), tuple(q1))), w=0.9, a=0.42, g=g, lo=lo)


def _foot(F, X, x, lift, col=SKIN, lo=0, toe_down=0.0, far=False):
    """a sandalled foot in side view; heel at x, ground at -lift. toe_down tips the foot (heel up), radians."""
    pts = _P((-4, -9), (-6, -2), (-2, 0), (10, 0), (21, -0.5), (24, -3), (19, -6), (8, -9.5), (-1, -11))
    P = rot(pts, (20, 0), -toe_down) if toe_down else pts
    P = P + np.array([x, -lift])
    P = X(P, 'legs')
    F.occ(P, g='ground', lo=lo)
    F.s(P, w=2.0 if not far else 1.8, g='ground', lo=lo)
    F.wash(P, col, 0.4 if not far else 0.32, g='ground', lo=lo)
    sole = rot(_P((-6, 0.6), (23, 0.6)), (20, 0), -toe_down) + np.array([x, -lift]) if toe_down else \
        _P((-6, 0.6), (23, 0.6)) + np.array([x, -lift])
    F.s(X(sole, 'legs'), w=2.4, g='ground', lo=lo)
    st = rot(_P((2, -1), (8, -8), (14, -1)), (20, 0), -toe_down) + np.array([x, -lift]) if toe_down else \
        _P((2, -1), (8, -8), (14, -1)) + np.array([x, -lift])
    F.s(X(st, 'legs'), w=1.1, a=0.75, g='ground', lo=lo)
    return P


def _folds(F, X, top_l, top_r, bot_l, bot_r, n, g='legs', lo=0, w=1.15, a=0.5, sway=0.0, seed=0):
    """n fine vertical chiton folds between a top edge and a hem edge (each given as two end points)"""
    rng = np.random.default_rng(seed)
    for k in range(n):
        t = (k + 0.5 + rng.uniform(-0.2, 0.2)) / n
        p = np.asarray(top_l) + (np.asarray(top_r) - np.asarray(top_l)) * t
        q = np.asarray(bot_l) + (np.asarray(bot_r) - np.asarray(bot_l)) * t
        q = q + np.array([0, -rng.uniform(2, 14)])
        m = (p + q) / 2 + np.array([sway * (0.5 - abs(t - 0.5)) * 8 + rng.uniform(-1.5, 1.5), 0])
        F.s(X(smooth(tuple(p), tuple(m), tuple(q)), g), w=w, a=a * rng.uniform(0.75, 1.0), g='ground', lo=lo)


def _rig(sp):
    """build a figure from a Spec. Main keys:
      k (overall scale), gx (girth), dress 'long'|'short'|'robe'|'peplos', col (chiton), col2 (himation),
      himation None|'wrap'|'heavy'|'shoulders'|'lap'|'bare'|'flying'|'cloak', veil None|'long'|'short'|'hood',
      stride (signed), lift (near, far), bow, tilt, lean, dy, seat None|'stool'|'fleece'|'throne'|'couch'|'rock'|'low'|'chariot',
      head kind, expr, hf (head facing), hair, beard, crown, skin,
      arm_n / arm_f = dict(hand=(x,y), kind, sleeve, prefer, wrist) or None, held items via hold_n / hold_f callables.
    """
    F = Fig()
    F.anchors = {}
    seated = sp.seat is not None and sp.seat not in ('chariot',)
    if seated:
        sp['seat_y'] = -66.0 if sp.seat in ('low', 'well', 'rock') else -84.0
        sp['seat_dy'] = sp['seat_y'] + 128.0
    X = _xf_factory(sp)
    skin = sp.skin or SKIN
    col = sp.col or LINEN
    col2 = sp.col2 or UMBERW
    gx = sp.gx or 1.0
    st = sp.stride or 0.0
    ln, lf = sp.lift or (0.0, 0.0)
    dy = sp.dy or 0.0
    # ------------------------------------------------ body: feet, dress, himation (one contour each)
    if seated:
        _body_seated(F, sp, X, col, col2, skin, gx)
    else:
        _body_standing(F, sp, X, col, col2, skin, gx, st, ln, lf, dy)
    _upper_extras(F, sp, X, col, col2, skin, gx)
    # ------------------------------------------------ arms (far first)
    for side in ('f', 'n'):
        a = sp.get('arm_' + side)
        if not a:
            continue
        dsl = sp.sleeve or 'short'
        if side == 'f' and dsl == 'short':
            dsl = 'bare'
        lo_, sh_off = a.get('lo'), None
        if (side == 'f' and a['hand'] is not None and a['hand'][0] < SHOULDER_F[0] - 24 and lo_ is None
                and (sp.veil in ('long', 'short', 'hood') or sp.hair == 'long') and not sp.flying):
            # a far arm reaching back: it leaves the body at the back of the shoulder (as on the vases), not out of
            # the middle of the back below a veil or a fall of hair. The joint moves to the back contour and, when
            # a veil or long hair hangs down the back, the arm is drawn over it (fix round 2, the reveal at 9:56).
            sh_off = (-12.0, 6.0)
            # over the body and the mantle, under the hair and the veil: it comes out from under the veil's back
            # edge at shoulder height
            lo_ = 2.5 if sp.hair == 'long' and not sp.veil else 3.5
        grip, ang = _arm(F, sp, X, side, a['hand'], a.get('kind', 'relaxed'), a.get('sleeve', dsl),
                         a.get('col', col if sp.sleeve != 'cloak' else col2), skin, a.get('prefer', 'down'),
                         a.get('wrist', 0.0), lo=lo_, aim=a.get('aim'), free=a.get('free', False), sh_off=sh_off)
        F.anchors['hand_' + side] = tuple(grip)
        F.anchors['ang_' + side] = ang
        h = sp.get('hold_' + side)
        if h is not None:
            h(F, grip, ang, side)
    # ------------------------------------------------ head
    hc = HEAD_C + np.array([0, dy + (sp.seat_dy or 0.0)])
    _head_and_hair(F, sp, X, hc, skin)
    if sp.extra:
        sp.extra(F, X)
    # ------------------------------------------------ overall scale
    k = sp.k or 1.0
    if k != 1.0:
        for p in F.parts:
            p['P'] = p['P'] * k
        F.anchors = {n: (tuple(np.asarray(v) * k) if isinstance(v, tuple) else v) for n, v in F.anchors.items()}
    for p in F.parts:
        p['g'] = 'body'
    return F


def _head_and_hair(F, sp, X, hc, skin):
    r = HEAD_R * (sp.head_k or 1.0)
    hf = sp.hf or 1
    kind = sp.head or 'woman'
    # neck
    nb = 'upper'
    nk = X(np.array([[hc[0] - 10, hc[1] + 20], [hc[0] - 12, hc[1] + 34]]), 'head')
    nf = X(np.array([[hc[0] + 7 * hf + (4 if hf < 0 else 0), hc[1] + 17], [hc[0] + 10, hc[1] + 32]]), 'head')
    neck = np.vstack([nk, nf[::-1]])
    F.occ(neck, g='ground', lo=2)
    F.s(nk, w=2.0, g='ground', lo=2)
    F.s(nf, w=2.0, g='ground', lo=2)
    F.wash(neck, skin, 0.36, g='ground', lo=2)
    n0 = len(F.parts)
    hd = _head(F, hc[0], hc[1], r, hf, kind, sp.expr or 'calm', lo=2, g='head', skin=skin)
    n_hair = len(F.parts)
    if sp.hair:
        _hair(F, hd, sp.hair, col=sp.hair_col or HAIRD, lo=3, ribbon=sp.ribbon or OCHRE)
    if sp.beard:
        _beard(F, hd, sp.beard, col=sp.hair_col or HAIRD, lo=3)
    turned_veil = sp.veil in ('long', 'short') and hf < 0
    if turned_veil:
        V = _veil_shape(hd, 'short')
        vc = sp.veil_col or col_or(sp.col2, UMBERW)
        F.occ(V, g='head', lo=4)
        F.s(V, w=2.4, g='head', lo=4)
        F.wash(V, vc, sp.veil_a or 0.5, g='head', lo=4)
    elif sp.veil:
        V = _veil_shape(hd, sp.veil)
        vc = sp.veil_col or col_or(sp.col2, UMBERW)
        F.occ(V, g='head', lo=4)
        F.s(V, w=2.4, g='head', lo=4)
        F.wash(V, vc, sp.veil_a or 0.5, g='head', lo=4)
        H = hd['H']
        F.s(smooth(H(-0.6, -0.9), H(-1.0, 0.2), H(-1.2, 1.6)), w=1.1, a=0.5, g='head', lo=4)
        F.s(smooth(H(-0.1, -1.0), H(-0.8, -0.3), H(-1.0, 1.0)), w=1.0, a=0.4, g='head', lo=4)
    if sp.crown:
        for c in (sp.crown if isinstance(sp.crown, (list, tuple)) else [sp.crown]):
            _crown(F, hd, c, lo=5 if sp.veil else 4)
    if sp.petasos:
        _petasos(F, hd, lo=4)
    # head parts are built in the 'head' group: transform them now (tilt + bend + lean)
    for i_, p in enumerate(F.parts[n0:]):
        p['hb'] = 1 if n0 + i_ < n_hair else 2      # 1 head and face, 2 hair / beard / veil / crown
        if p['g'] in ('head',):
            p['P'] = X(p['P'], 'head')
            p['g'] = 'ground'
    F.anchors['head'] = tuple(X(np.array([hc]), 'head')[0])
    F.hd = hd
    if turned_veil:
        vc = sp.veil_col or col_or(sp.col2, UMBERW)
        o_ = hc[1] - HEAD_C[1]
        D = smooth((2, -222 + o_), (-12, -222 + o_), (-20, -200 + o_), (-24, -170 + o_), (-26, -146 + o_), (-14, -140 + o_),
                   (-10, -170 + o_), (-4, -204 + o_), (2, -222 + o_))
        D = X(D, 'upper')
        n_d = len(F.parts)
        F.occ(D, g='ground', lo=4)
        F.s(D, w=2.3, g='ground', lo=4)
        F.wash(D, vc, sp.veil_a or 0.5, g='ground', lo=4)
        for p in F.parts[n_d:]:
            p['hb'] = 2


def col_or(c, d):
    return c if c is not None else d


def _off(P, d):
    """offset a polyline sideways by d (positive = to the left of travel in screen coords: (-ty, tx))"""
    P = np.asarray(P, float)
    return P + _normals(P) * d


def _body_standing(F, sp, X, col, col2, skin, gx, st, ln, lf, dy):
    """feet, the dress as ONE contour from the shoulders to the hem, the girdle, folds, himation"""
    dress = sp.dress or 'long'
    male = sp.head == 'man' or sp.male
    xn = 8 + 34 * st
    xf = 8 - 34 * st
    toe_f = 0.35 if lf > 4 else 0.0
    toe_n = 0.35 if ln > 4 else 0.0
    _foot(F, X, xf, lf, skin, lo=-1, toe_down=toe_f, far=True)
    _foot(F, X, xn, ln, skin, lo=0, toe_down=toe_n)
    fx, bx = max(xn, xf), min(xn, xf)
    fl, bl = (ln, lf) if xn >= xf else (lf, ln)
    a_st = abs(st)
    short = dress == 'short'
    o = dy
    if short:
        for (x, l, far) in ((xf, lf, True), (xn, ln, False)):
            kx = x + 4 + 10 * (1 if x == fx else -0.6) * a_st
            L0 = smooth((x - 2, -9 - l), (kx - 4, -52 - l * 0.4), (x * 0.5 - 2, -96 + o))
            L1 = smooth((x + 8, -9 - l), (kx + 9, -56 - l * 0.4), (x * 0.5 + 14, -96 + o))
            leg = np.vstack([L0, L1[::-1]])
            F.occ(X(leg, 'legs'), g='ground', lo=-1 if far else 0)
            F.s(X(L0, 'legs'), w=2.0, g='ground', lo=-1 if far else 0)
            F.s(X(L1, 'legs'), w=2.0, g='ground', lo=-1 if far else 0)
            F.wash(X(leg, 'legs'), skin, 0.38, g='ground', lo=-1 if far else 0)
            F.s(X(arc(kx + 3, -56 - l * 0.4, 4, 3, 200, 330), 'legs'), w=1.0, a=0.5, g='ground', lo=-1 if far else 0)
        back_hem = (-24 * gx - 6 * a_st, -88 + o)
        front_hem = (34 * gx + 10 * a_st, -92 + o)
    else:
        # a foot set down on a lower step (negative lift) takes the hem down with it, so the sandal never hangs
        # loose below the dress
        back_hem = (bx - 14 - 6 * a_st, -12 - (bl * 1.02 if bl < 0 else bl * 0.5))
        front_hem = (fx + 25 + 4 * a_st, -11 - (fl * 1.02 if fl < 0 else fl * 0.45))
    knee = (min(fx + 18, 24 * gx + 26 * a_st), -78)
    # one back contour: nape, shoulder blade, small of the back, hip, down to the hem
    if male:
        bpts = [(-2, -214), (-13 * gx, -200), (-16 * gx, -176), (-14 * gx, -150), (-17 * gx, -124)]
        fpts = [(14, -212), (22 * gx, -199), (26 * gx, -182), (24 * gx, -162), (21 * gx, -146), (22 * gx, -128)]
    else:
        bpts = [(-2, -214), (-12 * gx, -201), (-14 * gx, -178), (-11 * gx, -154), (-19 * gx, -122)]
        fpts = [(14, -212), (20 * gx, -199), (25 * gx, -182), (22 * gx, -167), (19 * gx, -150), (22 * gx, -126)]
    bpts = [(x, y + o) for (x, y) in bpts]
    fpts = [(x, y + o) for (x, y) in fpts]
    if short:
        back = smooth(*bpts, (-20 * gx - 3 * a_st, -104 + o), back_hem)
        front = smooth(*fpts, (24 * gx + 6 * a_st, -108 + o), front_hem)
    else:
        back = smooth(*bpts, (-21 * gx - 4 * a_st, -76), ((bpts[-1][0] + back_hem[0]) / 2 - 6, -40), back_hem)
        front = smooth(*fpts, (22 * gx + 8 * a_st, -104), knee, ((knee[0] + front_hem[0]) / 2 + 1, -44), front_hem)
    midh = ((back_hem[0] + front_hem[0]) / 2 + 3, max(back_hem[1], front_hem[1]) + (3 if a_st < 0.3 else -5))
    hem = smooth(back_hem, midh, front_hem)
    dress_poly = np.vstack([back, hem, front[::-1]])
    Xu = lambda P: X(P, 'upper')
    bare = sp.himation == 'bare'
    F.occ(Xu(dress_poly), g='ground', lo=0)
    F.s(Xu(back), w=2.8, g='ground', lo=0)
    F.s(Xu(front), w=2.8, g='ground', lo=0)
    F.s(Xu(hem), w=2.4, g='ground', lo=0)
    F.wash(Xu(dress_poly), col, sp.col_a or 0.42, g='ground', lo=0)
    if bare:
        chest = np.vstack([back[:12], [(10, -150 + o)], front[:14][::-1]])
        F.wash(Xu(np.vstack([smooth(*bpts[:4]), smooth(*fpts[:5])[::-1]])), skin, 0.4, g='ground', lo=0)
        F.s(Xu(smooth((17, -186 + o), (23 * gx, -177 + o), (17, -170 + o))), w=1.2, a=0.55, g='ground', lo=0)
    else:
        F.s(Xu(smooth((2, -211 + o), (8, -205 + o), (14, -209 + o))), w=1.3, a=0.8, g='ground', lo=0)
        if not sp.no_girdle:
            gy = (-166 if not male else -150) + o
            F.s(Xu(smooth((-13 * gx, gy + 2), (3, gy + 4), (22 * gx, gy))), w=1.8, g='ground', lo=0)
            for kq in range(3):
                F.s(Xu(smooth((-5 + 8 * kq, -200 + o), (-3 + 8 * kq, -186 + o), (-5 + 9 * kq, gy - 2))), w=1.0, a=0.42,
                    g='ground', lo=0)
    # fine folds of the chiton below the girdle
    nf = 8 if not short else 4
    gy2 = (-160 if not male else -144) + o
    _folds(F, X, (-10 * gx, gy2 + 12), (17 * gx, gy2 + 12), (back_hem[0] + 9, back_hem[1]),
           (front_hem[0] - 9, front_hem[1]), nf, lo=0, sway=st * 1.5, seed=int(sp.seed or 3))
    if a_st > 0.25 and not short:
        F.s(Xu(smooth((knee[0] - 18, -116), (knee[0] - 4, -86), (fx + 12, -30 - fl * 0.6))), w=1.3, a=0.55,
            g='ground', lo=0)
    if sp.border and not short:
        bb = _off(hem, -7)
        F.s(Xu(bb), w=1.1, a=0.7, g='ground', lo=0)
        B = _resample(bb, 8)
        for i in range(1, len(B) - 1):
            F.s(Xu(ell(B[i][0], B[i][1] + 3.6, 1.3, 1.3)), w=1.0, a=0.65, g='ground', lo=0)
    # himation: from the near hip across the chest up to the far shoulder, round the back and down to the shin
    him = sp.himation
    F.anchors['dress_back'] = back
    F.anchors['dress_front'] = front
    if him in ('wrap', 'heavy', 'bare', 'cloak', 'mantle'):
        hemf = {'wrap': -74, 'heavy': -34, 'bare': -56, 'cloak': -70, 'mantle': -66}[him]
        hemb = {'wrap': -42, 'heavy': -22, 'bare': -32, 'cloak': -56, 'mantle': -38}[him]
        if short:
            hemf, hemb = -104 + o, -96 + o
        bk = _off(back, 3.5)
        fr = _off(front, -3.5)
        ib = int(np.argmin(np.abs(bk[:, 1] - hemb)))
        ifr = int(np.argmin(np.abs(fr[:, 1] - hemf)))
        if him == 'cloak':
            itop = int(np.argmin(np.abs(fr[:, 1] - (-205 + o))))
            edge = fr[itop:ifr + 1]
            diag = smooth((14, -214 + o), (-2, -218 + o))
        else:
            iw = int(np.argmin(np.abs(fr[:, 1] - ((-124 if him != 'heavy' else -140) + o))))
            diag = smooth((-6, -212 + o), (4, -190 + o), (14, -162 + o), tuple(fr[iw]))
            edge = fr[iw:ifr + 1]
        hb = tuple(bk[ib])
        hf_ = tuple(fr[ifr])
        hem2 = smooth(hf_, (hf_[0] - 10, hf_[1] + 8), ((hb[0] + hf_[0]) / 2 - 4, (hb[1] + hf_[1]) / 2 + 10), hb)
        backl = bk[2:ib + 1]
        P = np.vstack([diag, edge[1:], hem2[1:], backl[::-1]])
        F.occ(Xu(P), g='ground', lo=1)
        F.s(Xu(np.vstack([diag, edge[1:]])), w=2.8, g='ground', lo=1)
        F.s(Xu(backl), w=3.0, g='ground', lo=1)
        F.s(Xu(hem2), w=2.6, g='ground', lo=1)
        if him != 'cloak':
            F.s(Xu(_off(diag, 3.4)), w=1.2, a=0.6, g='ground', lo=1)     # the rolled overfold along the diagonal
        F.wash(Xu(P), col2, sp.col2_a or 0.5, g='ground', lo=1)
        # catenary folds sagging from the back toward the diagonal, then long folds falling to the hem
        for kq in range(4):
            y0 = -190 + kq * 20 + o
            t_ = min(1.0, (kq + 1) / 4.5)
            q = diag[min(len(diag) - 1, int(t_ * (len(diag) - 1)))] if him != 'cloak' else (20 * gx, y0 + 26)
            F.s(Xu(smooth((-12 * gx, y0 + 6), ((q[0] - 12) / 2, y0 + 22 + kq * 4), (q[0] - 3, q[1] + 3))), w=1.2,
                a=0.5, g='ground', lo=1)
        for kq in range(3):
            x0 = -8 + 9 * kq
            F.s(Xu(smooth((x0, -128 + o + 6 * kq), (x0 - 2 - 3 * a_st, -96), (x0 - 6 + 4 * kq, max(hemb, hemf) - 6 + kq * 4))),
                w=1.15, a=0.45, g='ground', lo=1)
        F.s(Xu(smooth(tuple(hf_ + np.array([-6, -2])), (hf_[0] - 4, hf_[1] + 14), (hf_[0] - 1, hf_[1] + 22))), w=1.2,
            a=0.6, g='ground', lo=1)    # the weighted corner hanging at the front
        F.anchors['him_hem'] = hemb


def _body_seated(F, sp, X, col, col2, skin, gx):
    """seated: one contour from the shoulders down the back to the seat, and from the throat over the lap and
    knee down to the hem at the feet. Seat top at sp.seat_y."""
    sy = sp.seat_y
    o = sp.seat_dy
    male = sp.head == 'man' or sp.male
    knee = np.array([64.0, sy - 14]) + np.array(sp.knee or (0, 0))
    feet_x = knee[0] + 2 + (sp.feet_dx or 0)
    feet_y = -(sp.feet_up or 0.0)
    if sp.seat not in ('none', 'well', 'low'):
        _seat(F, sp.seat, sy, lo=-3)
    F.anchors['seat'] = (0.0, sy)
    F.anchors['knee'] = tuple(knee)
    _foot(F, X, feet_x - 16, feet_y, skin, lo=-1, far=True)
    _foot(F, X, feet_x - 2, feet_y, skin, lo=0)
    if male:
        bpts = [(-2, -214), (-13 * gx, -200), (-16 * gx, -176), (-14 * gx, -150), (-17 * gx, -128)]
        fpts = [(14, -212), (22 * gx, -199), (26 * gx, -182), (24 * gx, -162), (21 * gx, -146)]
    else:
        bpts = [(-2, -214), (-12 * gx, -201), (-14 * gx, -178), (-11 * gx, -154), (-16 * gx, -128)]
        fpts = [(14, -212), (20 * gx, -199), (25 * gx, -182), (22 * gx, -167), (19 * gx, -150)]
    bpts = [(x, y + o) for (x, y) in bpts]
    fpts = [(x, y + o) for (x, y) in fpts]
    hem_f = (feet_x + 24, feet_y - 11)
    hem_b = (feet_x - 30, feet_y - 11)
    back = smooth(*bpts, (-17 * gx, sy + 2))
    front = smooth(*fpts, (19 * gx, sy - 24), (36, sy - 27), (knee[0] - 2, knee[1] - 11), (knee[0] + 12, knee[1] - 3),
                   (knee[0] + 15, knee[1] + 12), (knee[0] + 16, (knee[1] + hem_f[1]) / 2), hem_f)
    hem = smooth(hem_f, ((hem_f[0] + hem_b[0]) / 2, hem_f[1] + 4), hem_b)
    calf = smooth(hem_b, (hem_b[0] + 1, sy + 34), (knee[0] - 30, sy + 10))
    under = smooth((knee[0] - 30, sy + 10), (10, sy + 5), (-17 * gx, sy + 2))
    poly_ = np.vstack([front, hem[1:], calf[1:], under[1:], back[::-1]])
    Xu = lambda P: X(P, 'upper')
    bare = sp.himation == 'bare'
    F.occ(Xu(poly_), g='ground', lo=0)
    for q in (back, front, hem, calf):
        F.s(Xu(q), w=2.7, g='ground', lo=0)
    F.wash(Xu(poly_), col, sp.col_a or 0.42, g='ground', lo=0)
    if bare:
        F.wash(Xu(np.vstack([smooth(*bpts[:4]), smooth(*fpts[:5])[::-1]])), skin, 0.4, g='ground', lo=0)
        F.s(Xu(smooth((17, -186 + o), (23 * gx, -177 + o), (17, -170 + o))), w=1.2, a=0.55, g='ground', lo=0)
    else:
        F.s(Xu(smooth((2, -211 + o), (8, -205 + o), (14, -209 + o))), w=1.3, a=0.8, g='ground', lo=0)
        gy = (-166 if not male else -150) + o
        F.s(Xu(smooth((-13 * gx, gy + 2), (3, gy + 4), (22 * gx, gy))), w=1.8, g='ground', lo=0)
    for kq in range(6):
        x0 = knee[0] - 8 + kq * 5
        F.s(Xu(smooth((x0, knee[1] + 6), (x0 + 2, (knee[1] + hem_f[1]) / 2), (x0 - 2 + kq * 3, hem_f[1] - 4))),
            w=1.1, a=0.48, g='ground', lo=0)
    F.s(Xu(smooth((10, sy - 14), (36, sy - 20), (knee[0] - 4, knee[1] - 2))), w=1.1, a=0.45, g='ground', lo=0)
    him = sp.himation
    if him in ('wrap', 'heavy', 'lap', 'bare', 'cloak', 'mantle'):
        hem_y = feet_y - (34 if him != 'cloak' else 24)
        fr = _off(front, -3.5)
        bk = _off(back, 3.5)
        # the mantle: from the waist over the lap and the knee down over the shins; on the torso a diagonal
        iw = int(np.argmin(np.abs(fr[:, 1] - (-150 + o))))
        ik = int(np.argmin(np.abs(fr[:, 1] - hem_y) + (fr[:, 0] < knee[0]) * 1e4))
        edge = fr[iw:ik + 1]
        hf_ = tuple(fr[ik])
        hb = (knee[0] - 30, hem_y - 4)
        hem2 = smooth(hf_, ((hf_[0] + hb[0]) / 2, hem_y + 5), hb)
        backl = smooth(hb, (knee[0] - 28, sy + 12), (10, sy + 7), (-19 * gx, sy + 4))
        if him == 'lap':
            topl = smooth((-19 * gx, sy + 4), (-20 * gx, sy - 30), tuple(fr[iw]))
        else:
            topl = np.vstack([bk[::-1][:int(len(bk) * 0.85)][::-1][::-1], smooth((-6, -211 + o), (0, -196 + o),
                                                                                 (12, -170 + o), tuple(fr[iw]))])
            topl = np.vstack([smooth((-19 * gx, sy + 4), tuple(bk[-6]), tuple(bk[len(bk) // 2]), tuple(bk[2])),
                              smooth(tuple(bk[2]), (0, -196 + o), (12, -170 + o), tuple(fr[iw]))])
        P = np.vstack([edge, hem2[1:], backl[1:], topl[1:]])
        F.occ(Xu(P), g='ground', lo=1)
        for q in (edge, hem2, backl[:len(backl) // 2 + 2], topl):
            F.s(Xu(q), w=2.8, g='ground', lo=1)
        F.wash(Xu(P), col2, sp.col2_a or 0.55, g='ground', lo=1)
        for kq in range(4):
            F.s(Xu(smooth((10 + kq * 12, sy - 32 + kq * 3), (knee[0] - 4 + kq * 2, knee[1] + 10 + kq * 12),
                          (knee[0] + 6 + kq * 3, hem_y - 10 - kq * 6))), w=1.2, a=0.5, g='ground', lo=1)
        if him != 'lap':
            for kq in range(3):
                F.s(Xu(smooth((-12 * gx, -192 + kq * 18 + o), (0, -178 + kq * 16 + o), (10 + kq * 4, -164 + kq * 14 + o))),
                    w=1.2, a=0.5, g='ground', lo=1)
    F.anchors['dress_back'] = back
    F.anchors['dress_front'] = front


def _upper_extras(F, sp, X, col, col2, skin, gx):
    """chlamys, apron, a cloak flying behind, Iris' wings"""
    dy = (sp.dy or 0.0) + (sp.seat_dy or 0.0)
    o = np.array([0.0, dy])
    Xu = lambda P: X(np.asarray(P, float) + o, 'upper')
    if sp.chlamys:
        back = smooth((10, -210), (-4, -214), (-16, -204), (-22, -176), (-28, -140), (-34, -112), (-38, -100), (-26, -104),
                      (-18, -112), (-12, -128), (-10, -160), (-4, -190), (10, -210))
        F.occ(Xu(back), g='ground', lo=1)
        F.s(Xu(back), w=2.4, g='ground', lo=1)
        F.wash(Xu(back), col2, 0.55, g='ground', lo=1)
        for kq in range(3):
            F.s(Xu(smooth((-8 - 3 * kq, -196 + 6 * kq), (-18 - 4 * kq, -160), (-24 - 4 * kq, -118 + 4 * kq))), w=1.1, a=0.5,
                g='ground', lo=1)
        front = smooth((12, -210), (22, -192), (26, -170), (30, -150), (22, -154), (16, -176), (10, -200), (12, -210))
        F.occ(Xu(front), g='ground', lo=1)
        F.s(Xu(front), w=2.2, g='ground', lo=1)
        F.wash(Xu(front), col2, 0.55, g='ground', lo=1)
        F.s(Xu(ell(12, -207, 2.8, 2.8)), w=1.5, g='ground', lo=1)
        F.s(Xu(ell(-37, -99, 2.2, 2.2)), w=1.2, g='ground', lo=1)
    if sp.apron:
        P = smooth((-12, -150), (20, -152), (26, -110), (30, -66), (-4, -62), (-14, -100), (-12, -150))
        F.occ(Xu(P), g='ground', lo=1)
        F.s(Xu(P), w=2.2, g='ground', lo=1)
        F.wash(Xu(P), sp.apron, 0.5, g='ground', lo=1)
        F.s(Xu(smooth((-12, -150), (6, -146), (24, -152))), w=1.6, g='ground', lo=1)
    if sp.flying:
        fl = sp.flying
        P = smooth((-4, -212), (-26, -214 + 4 * fl), (-56, -206 + 8 * fl), (-88, -196 + 10 * fl), (-108, -188 + 8 * fl),
                   (-86, -178 + 6 * fl), (-100, -166 + 4 * fl), (-66, -164), (-36, -168), (-12, -180), (-4, -212))
        F.occ(Xu(P), g='ground', lo=-2)
        F.s(Xu(P), w=2.6, g='ground', lo=-2)
        F.wash(Xu(P), sp.flying_col or col2, 0.55, g='ground', lo=-2)
        for kq in range(3):
            F.s(Xu(smooth((-10, -204 + kq * 8), (-40 - 8 * kq, -198 + kq * 8 + 6 * fl), (-80 + 6 * kq, -186 + kq * 6 + 8 * fl))),
                w=1.1, a=0.5, g='ground', lo=-2)
    if sp.wings:
        for kw, (dx, a_) in enumerate(((-8, 0.0), (8, -0.28))):
            base = np.array([-6 + dx, -194])
            lead = smooth(tuple(base), (-20 + dx, -232), (-46 + dx, -268), (-84 + dx, -290), (-112 + dx, -294))
            prim = [(-112 + dx, -294), (-98 + dx, -276), (-114 + dx, -268), (-96 + dx, -254), (-108 + dx, -240),
                    (-88 + dx, -232), (-96 + dx, -214), (-74 + dx, -210), (-76 + dx, -192), (-54 + dx, -192),
                    (-48 + dx, -176), (-28 + dx, -180), tuple(base)]
            W_ = np.vstack([lead, smooth(*prim)])
            ang = a_ - (sp.wing_up or 0.0)
            W_ = rot(W_, base, ang)
            L = -2 - kw
            F.occ(Xu(W_), g='ground', lo=L)
            F.s(Xu(W_), w=2.2, g='ground', lo=L)
            F.wash(Xu(W_), OCHRE if kw == 0 else STONE, 0.5, g='ground', lo=L)
            cov = rot(smooth((-12 + dx, -214), (-36 + dx, -238), (-66 + dx, -258), (-88 + dx, -268)), base, ang)
            F.s(Xu(cov), w=1.2, a=0.6, g='ground', lo=L)
            for j in range(5):
                q = rot(smooth((-34 + dx - 8 * j, -226 + 3 * j), (-56 + dx - 7 * j, -234 + 7 * j), (-74 + dx - 4 * j, -248 + 9 * j)),
                        base, ang)
                F.s(Xu(q), w=0.9, a=0.45, g='ground', lo=L)


def _seat(F, kind, sy, lo=-3):
    """the seat under a seated figure (drawn behind it). sy = seat top."""
    g = 'ground'
    if kind in ('stool', 'fleece'):
        top = np.array([(-30, sy - 2), (40, sy - 2), (40, sy + 6), (-30, sy + 6)])
        F.occ(top, g=g, lo=lo)
        F.s(np.vstack([top, top[:1]]), w=2.4, g=g, lo=lo)
        F.wash(top, WOOD, 0.5, g=g, lo=lo)
        for (x0, x1) in ((-24, -30), (34, 40)):
            F.s(smooth((x0, sy + 6), ((x0 + x1) / 2 + (2 if x1 > 0 else -2), sy * 0.5), (x1, 0)), w=2.4, g=g, lo=lo)
        F.s(smooth((-26, sy * 0.45), (5, sy * 0.42), (37, sy * 0.45)), w=1.6, g=g, lo=lo)
        if kind == 'fleece':
            fl = smooth((-36, sy - 4), (-30, sy - 12), (0, sy - 14), (30, sy - 12), (46, sy - 4), (50, sy + 14),
                        (40, sy + 26), (30, sy + 18), (20, sy + 28), (10, sy + 16), (-4, sy + 26), (-16, sy + 16),
                        (-30, sy + 24), (-40, sy + 12), (-36, sy - 4))
            F.occ(fl, g=g, lo=lo + 1)
            F.s(fl, w=2.0, g=g, lo=lo + 1)
            F.wash(fl, FLEECE, 0.6, g=g, lo=lo + 1)
            for x in (-20, 0, 22):
                F.s(arc(x, sy + 8, 5, 4, 180, 520, 14), w=1.0, a=0.55, g=g, lo=lo + 1)
    elif kind == 'throne':
        throne(F, sy=sy, lo=lo)
    elif kind == 'couch':
        top = smooth((-150, sy - 4), (60, sy - 4))
        P = np.array([(-150, sy - 6), (58, sy - 6), (58, sy + 10), (-150, sy + 10)])
        F.occ(P, g=g, lo=lo)
        F.s(np.vstack([P, P[:1]]), w=2.4, g=g, lo=lo)
        F.wash(P, WOOD, 0.5, g=g, lo=lo)
        # mattress and cushion
        M = smooth((-148, sy - 6), (-140, sy - 22), (56, sy - 22), (60, sy - 8))
        F.s(M, w=2.0, g=g, lo=lo)
        F.wash(np.vstack([M, [(58, sy - 6), (-150, sy - 6)]]), LINEN, 0.5, g=g, lo=lo)
        cu = smooth((-150, sy - 10), (-160, sy - 50), (-130, sy - 64), (-112, sy - 40), (-118, sy - 18), (-150, sy - 10))
        F.occ(cu, g=g, lo=lo)
        F.s(cu, w=2.0, g=g, lo=lo)
        F.wash(cu, OCHRE, 0.45, g=g, lo=lo)
        # headrest scroll and turned legs
        F.s(smooth((-150, sy - 6), (-168, sy - 40), (-158, sy - 76), (-140, sy - 74), (-146, sy - 60)), w=2.4, g=g, lo=lo)
        for x in (-140, 48):
            L = smooth((x, sy + 10), (x - 5, sy * 0.7), (x + 4, sy * 0.45), (x - 3, sy * 0.25), (x, 0))
            F.s(L, w=2.4, g=g, lo=lo)
            F.s(L + np.array([12, 0]), w=2.0, g=g, lo=lo)
            F.wash(np.vstack([L, (L + np.array([12, 0]))[::-1]]), WOOD, 0.45, g=g, lo=lo)
    elif kind == 'rock':
        P = smooth((-50, 0), (-56, sy * 0.6), (-36, sy - 4), (10, sy - 10), (44, sy - 2), (56, sy * 0.4), (60, 0))
        F.occ(np.vstack([P, [(60, 0), (-50, 0)]]), g=g, lo=lo)
        F.s(P, w=2.6, g=g, lo=lo)
        F.wash(np.vstack([P, [(60, 0), (-50, 0)]]), STONE, 0.55, g=g, lo=lo)
        F.s(smooth((-30, sy * 0.4), (0, sy * 0.5), (30, sy * 0.3)), w=1.2, a=0.5, g=g, lo=lo)
        F.hatch = True


def throne(F=None, sy=-84.0, lo=-3, footstool=True, sk=None, x=0, y=0, s=1.0, f=1):
    """a Greek throne in side view (facing +x): high back with a palmette finial, lion-paw legs, armrest,
    footstool. Draws into a Fig (F) at local coords, or with sk= into a Sketch at (x, y, s, f)."""
    own = F is None
    G = Fig() if own else F
    g = 'ground'
    seat = np.array([(-36, sy - 4), (44, sy - 4), (44, sy + 8), (-36, sy + 8)])
    bt = sy - 118
    backp = smooth((-34, sy + 6), (-40, sy - 50), (-46, bt + 14), (-52, bt), (-44, bt - 8), (-34, bt - 4), (-26, bt + 10),
                   (-24, sy - 50), (-20, sy - 4))
    G.occ(backp, g=g, lo=lo)
    G.occ(seat, g=g, lo=lo)
    G.s(backp, w=2.6, g=g, lo=lo)
    G.s(np.vstack([seat, seat[:1]]), w=2.4, g=g, lo=lo)
    G.wash(backp, GOLDW, 0.42, g=g, lo=lo)
    G.wash(seat, WOOD, 0.5, g=g, lo=lo)
    G.s(smooth((-38, sy - 40), (-31, sy - 44), (-24, sy - 40)), w=1.2, a=0.6, g=g, lo=lo)
    G.s(smooth((-42, bt + 30), (-35, bt + 26), (-27, bt + 30)), w=1.2, a=0.6, g=g, lo=lo)
    # a scroll (volute) at the top of the back
    G.s(arc(-44, bt + 2, 7, 6, 90, 420, 18), w=1.6, g=g, lo=lo)
    G.s(arc(-44, bt + 2, 3, 2.6, 90, 400, 12), w=1.2, g=g, lo=lo)
    # armrest
    G.s(smooth((-24, sy - 52), (10, sy - 56), (30, sy - 50), (34, sy - 40)), w=2.2, g=g, lo=lo)
    G.s(smooth((30, sy - 48), (30, sy - 4)), w=2.0, g=g, lo=lo)
    # legs with paw feet
    for (x0, k) in ((-30, -1), (38, 1)):
        L = smooth((x0, sy + 8), (x0 + 4 * k, sy * 0.66), (x0 - 2 * k, sy * 0.3), (x0 + 2 * k, -8))
        G.s(L, w=2.6, g=g, lo=lo)
        G.s(L + np.array([10, 0]), w=2.2, g=g, lo=lo)
        G.wash(np.vstack([L, (L + np.array([10, 0]))[::-1]]), WOOD, 0.5, g=g, lo=lo)
        paw = smooth((x0 - 2, -10), (x0 - 6, -2), (x0 + 4, 0), (x0 + 16, -1), (x0 + 13, -10))
        G.s(paw, w=2.0, g=g, lo=lo)
    if footstool:
        fs = np.array([(48, 0), (48, -12), (106, -12), (106, 0)])
        G.occ(fs, g=g, lo=lo)
        G.s(np.vstack([fs[:-1]]), w=2.2, g=g, lo=lo)
        G.wash(fs, WOOD, 0.45, g=g, lo=lo)
    if own and sk is not None:
        place(sk, G, x, y, s, f)
    return G


# ======================================================================= held things (drawn inside a Fig)
def _torch_shaft(F, grip, tilt=0.0, lo=6, L=118, below=22, name='torch_n'):
    """a hand torch held at grip: a wooden shaft and a bound head of resinous sticks; the flame is dynamic
    (torch_flames / dynfig) and starts at the anchor `name`."""
    d = np.array([math.sin(tilt), -math.cos(tilt)])
    n = np.array([-d[1], d[0]])
    g = np.asarray(grip, float)
    a, b = g - d * below, g + d * (L - 18)
    sh = np.array([a + n * 2.6, b + n * 2.6, b - n * 2.6, a - n * 2.6])
    F.occ(sh, g='ground', lo=lo)
    F.s(seg(a + n * 2.6, b + n * 2.6), w=1.7, g='ground', lo=lo)
    F.s(seg(a - n * 2.6, b - n * 2.6), w=1.7, g='ground', lo=lo)
    F.wash(sh, WOOD, 0.55, g='ground', lo=lo)
    top = g + d * L
    head = np.array([b + n * 4.0, top + n * 5.6, top - n * 5.6, b - n * 4.0])
    F.occ(head, g='ground', lo=lo)
    F.s(np.vstack([head, head[:1]]), w=1.9, g='ground', lo=lo)
    F.wash(head, UMBERW, 0.55, g='ground', lo=lo)
    for t in (0.3, 0.65):
        p = b + (top - b) * t
        F.s(seg(p + n * (4.2 + 1.4 * t), p - n * (4.2 + 1.4 * t) + d * 2), w=1.1, a=0.8, g='ground', lo=lo)
    F.anchors[name] = tuple(top)
    F.anchors.setdefault('torch_lo', {})[name] = lo
    F.anchors.setdefault('torch_tilt', {})[name] = tilt


def _rod(F, p0, p1, lo=6, w=2.0, col=WOOD, r=2.6):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = (p1 - p0) / max(1e-6, np.hypot(*(p1 - p0)))
    n = np.array([-d[1], d[0]])
    P = np.array([p0 + n * r, p1 + n * r, p1 - n * r, p0 - n * r])
    F.occ(P, g='ground', lo=lo)
    F.s(seg(p0 + n * r, p1 + n * r), w=w, g='ground', lo=lo)
    F.s(seg(p0 - n * r, p1 - n * r), w=w, g='ground', lo=lo)
    F.wash(P, col, 0.55, g='ground', lo=lo)


def _sceptre(F, grip, bottom_y=0.0, top_y=-300.0, lo=6, finial='plain', x_top=None):
    """a long plain sceptre held upright through the grip, from the floor to above the head"""
    gx_, gy = grip
    xt = gx_ if x_top is None else x_top
    xb = gx_ - (xt - gx_) * (bottom_y - gy) / max(1e-6, (gy - top_y)) if x_top is not None else gx_
    _rod(F, (xb, bottom_y - 2), (xt, top_y), lo=lo, w=1.8, col=GOLDW if finial != 'plain' else WOOD, r=2.4)
    t = np.array([xt, top_y])
    if finial == 'plain':
        F.s(ell(t[0], t[1] - 5, 5, 5.5), w=1.8, g='ground', lo=lo)
        F.wash(ellpoly(t[0], t[1] - 5, 5, 5.5), GOLDW, 0.8, g='ground', lo=lo)
    elif finial == 'flower':
        bud = smooth((t[0] - 2, t[1]), (t[0] - 8, t[1] - 6), (t[0] - 6, t[1] - 14), (t[0], t[1] - 22), (t[0] + 6, t[1] - 14),
                     (t[0] + 8, t[1] - 6), (t[0] + 2, t[1]))
        F.occ(bud, g='ground', lo=lo)
        F.s(bud, w=1.6, g='ground', lo=lo)
        F.s(smooth((t[0], t[1] - 2), (t[0] - 2, t[1] - 12), (t[0], t[1] - 20)), w=1.0, a=0.6, g='ground', lo=lo)
        F.wash(bud, GOLDW, 0.8, g='ground', lo=lo)
    F.anchors['sceptre_top'] = tuple(t)


def _kerykeion(F, grip, lo=6, L=150, below=40, tilt=0.15):
    """the herald's staff: a rod topped by two snakes twined into a figure of eight"""
    d = np.array([math.sin(tilt), -math.cos(tilt)])
    g = np.asarray(grip, float)
    a, b = g - d * below, g + d * L
    _rod(F, a, b, lo=lo, w=1.7, col=GOLDW, r=2.2)
    n = np.array([-d[1], d[0]])
    c1 = b + d * 7
    P = np.array([c1 + 6.5 * (n * math.cos(t) + d * math.sin(t)) for t in np.linspace(0, TAU, 22)])
    F.s(P, w=1.6, g='ground', lo=lo)
    for sg in (1, -1):
        Q = smooth(tuple(c1 + d * 6.5), tuple(c1 + d * 12 + n * sg * 9), tuple(c1 + d * 22 + n * sg * 8),
                   tuple(c1 + d * 25 + n * sg * 2), tuple(c1 + d * 21 + n * sg * 1.5))
        F.s(Q, w=1.6, g='ground', lo=lo)
        F.s(ell(*(c1 + d * 21.5 + n * sg * 2.2), 1.6, 1.6), w=1.6, g='ground', lo=lo)


def _branch(F, grip, lo=6, L=120, tilt=0.1, kind='myrtle'):
    """a branch carried upright (myrtle for the procession, olive for suppliants)"""
    d = np.array([math.sin(tilt), -math.cos(tilt)])
    n = np.array([-d[1], d[0]])
    g = np.asarray(grip, float)
    stem = smooth(tuple(g - d * 16), tuple(g + d * L * 0.5 + n * 4), tuple(g + d * L))
    F.s(stem, w=1.6, g='ground', lo=lo)
    S = _resample(stem, 9)
    for i in range(3, len(S)):
        p = S[i]
        for sg in (1, -1):
            if (i + (sg > 0)) % 2:
                continue
            q = p + n * sg * 13 + d * 8
            leaf = np.vstack([smooth(tuple(p), tuple((p + q) / 2 + n * sg * 0 + d * 4), tuple(q)),
                              smooth(tuple(q), tuple((p + q) / 2 - d * 2), tuple(p))])
            F.occ(leaf, g='ground', lo=lo)
            F.s(leaf, w=1.1, g='ground', lo=lo)
            F.wash(leaf, LEAF, 0.6, g='ground', lo=lo)


def _infant(F, c, ang=0.0, sc=1.0, lo=6, head_fwd=1):
    """the swaddled infant Demophon: a long bundle with crossed bands, a small capped head at one end
    (head toward +x along ang if head_fwd=1). c = bundle centre."""
    L, R = 44 * sc, 11 * sc
    loc = np.array([[-L / 2 + R * 0.3, -R], [L / 2 - R * 0.6, -R * 1.05]])
    body = np.vstack([arc(-L / 2 + R, 0, R, R, 90, 270, 10), smooth((-L / 2 + R, -R), (0, -R * 1.1), (L / 2 - R * 1.4, -R * 0.95)),
                      smooth((L / 2 - R * 1.4, R * 0.95), (0, R * 1.08), (-L / 2 + R, R))])
    body = smooth(*[(-L / 2 + R * (1 - math.cos(t)) * 0.0 + (-L / 2 + R - R * math.sin(t)) * 0 + 0, 0) for t in [0]]) if False else body
    outl = smooth((-L / 2, 0), (-L / 2 + 3 * sc, -R * 0.9), (-L / 4, -R * 1.08), (L / 6, -R * 1.02), (L / 2 - R * 1.2, -R * 0.84),
                  (L / 2 - R * 1.2, R * 0.84), (L / 6, R * 1.02), (-L / 4, R * 1.08), (-L / 2 + 3 * sc, R * 0.9), (-L / 2, 0))
    hc = np.array([L / 2 - R * 0.55, -R * 0.08])
    head = ellpoly(hc[0], hc[1], R * 0.92, R * 0.86, 20)
    fl = 1 if head_fwd > 0 else -1
    def T(P):
        P = np.asarray(P, float) * np.array([fl, 1.0])
        return _tf(P, c, ang)
    F.occ(T(outl), g='ground', lo=lo)
    F.s(T(outl), w=1.9 * sc ** 0.5, g='ground', lo=lo)
    F.wash(T(outl), LINEN, 0.5, g='ground', lo=lo)
    for k in range(4):
        x0 = -L / 2 + 6 * sc + k * 9 * sc
        F.s(T(smooth((x0, -R * 0.95), (x0 + 4 * sc, 0), (x0 + 8 * sc, R * 0.98))), w=1.1, a=0.6, g='ground', lo=lo)
    F.occ(T(head), g='ground', lo=lo)
    F.s(T(ell(hc[0], hc[1], R * 0.92, R * 0.86)), w=1.8 * sc ** 0.5, g='ground', lo=lo)
    F.wash(T(head), SKIN, 0.45, g='ground', lo=lo)
    capP = np.vstack([arc(hc[0], hc[1], R * 0.96, R * 0.9, 140, 320, 12), [(hc[0] - R * 0.2, hc[1] + R * 0.3)]])
    F.occ(T(capP), g='ground', lo=lo)
    F.s(T(arc(hc[0], hc[1], R * 0.96, R * 0.9, 140, 320, 12)), w=1.6, g='ground', lo=lo)
    F.wash(T(capP), OCHRE, 0.5, g='ground', lo=lo)
    F.s(T(arc(hc[0] + R * 0.35, hc[1] + R * 0.1, R * 0.16, R * 0.1, 20, 160, 6)), w=1.1, g='ground', lo=lo)    # closed eye
    F.anchors['infant'] = tuple(np.asarray(c, float))


def _jar(F, c, sc=1.0, lo=6, ang=0.0, kind='hydria'):
    """a water jar (hydria: three handles) with its mouth up at c - (0, 30*sc) ... c is the jar's belly centre"""
    P = smooth((-7, -34), (-8, -28), (-6, -24), (-14, -18), (-20, -6), (-20, 8), (-14, 22), (-6, 28), (6, 28), (14, 22),
               (20, 8), (20, -6), (14, -18), (6, -24), (8, -28), (7, -34))
    P = _tf(np.asarray(P) * sc, c, ang)
    F.occ(np.vstack([P, P[:1]]), g='ground', lo=lo)
    F.s(P, w=2.0, g='ground', lo=lo)
    F.s(_tf(np.array([(-7, -34), (7, -34)]) * sc, c, ang), w=1.8, g='ground', lo=lo)
    F.wash(P, BRONZE, 0.6, g='ground', lo=lo)
    F.s(_tf(smooth((-19, -2), (0, 2), (19, -2)) * sc, c, ang), w=1.1, a=0.6, g='ground', lo=lo)
    F.s(_tf(smooth((-17, 14), (0, 18), (17, 14)) * sc, c, ang), w=1.0, a=0.5, g='ground', lo=lo)
    F.s(_tf(smooth((14, -16), (24, -12), (20, -2)) * sc, c, ang), w=1.6, g='ground', lo=lo)      # side handle
    F.s(_tf(smooth((-8, -26), (-22, -30), (-16, -14)) * sc, c, ang), w=1.6, g='ground', lo=lo)   # back handle


def _basket(F, c, sc=1.0, lo=6, full=True, ang=0.0):
    """a wicker basket held by its rim at c (c = middle of the rim)"""
    P = smooth((-22, 0), (-18, 22), (0, 28), (18, 22), (22, 0))
    Q = _tf(np.asarray(P) * sc, c, ang)
    rim = _tf(ell(0, 0, 22, 5) * sc, c, ang)
    body = np.vstack([Q, _tf(arc(0, 0, 22, 5, 0, -180, 12) * sc, c, ang)])
    F.occ(body, g='ground', lo=lo)
    F.s(Q, w=1.9, g='ground', lo=lo)
    F.s(rim, w=1.7, g='ground', lo=lo)
    F.wash(body, OCHRE, 0.5, g='ground', lo=lo)
    for k in range(4):
        F.s(_tf(smooth((-20 + 3 * k, 6 + 5 * k), (0, 11 + 5 * k), (20 - 3 * k, 6 + 5 * k)) * sc, c, ang), w=1.0,
            a=0.55, g='ground', lo=lo)
    if full:
        for k, (x, y) in enumerate([(-12, -6), (-3, -9), (7, -7), (14, -4), (2, -2)]):
            p = _tf(np.array([[x, y]]) * sc, c, ang)[0]
            F.s(ell(p[0], p[1], 4 * sc, 3.6 * sc), w=1.2, g='ground', lo=lo + 1)
            F.wash(ellpoly(p[0], p[1], 4 * sc, 3.6 * sc), [CREAMW, OCHRE, STONE, CREAMW, SAGE][k], 0.6, g='ground', lo=lo + 1)


# ======================================================================= the cast
POSES = {}


def _pose_list(name):
    return sorted(POSES.get(name, {}))


def _A(hand, kind='relaxed', **kw):
    d = dict(hand=hand, kind=kind)
    d.update(kw)
    return d


DEMETER = dict(col=OCHRE, col_a=0.34, col2=UMBERW, col2_a=0.6, himation='wrap', veil='long', veil_col=UMBERW,
               veil_a=0.52, hair='veiled', hair_col=HAIRG, crown='wheat', head='old', k=1.08, gx=1.08, border=True)
NURSE = dict(col=LINEN, col_a=0.36, col2=(150, 128, 102), col2_a=0.6, himation='cloak', veil='hood',
             veil_col=(150, 128, 102), veil_a=0.6, hair='veiled', hair_col=HAIRG, crown=None, head='old', k=1.0,
             gx=1.1, bow=0.16, tilt=0.12, sleeve='cloak')


def demeter(pose='stand', form='goddess', veil=True, stride=0.0, lift=(0.0, 0.0), expr=None, **kw):
    """Demeter. form 'goddess' (tall, ochre chiton, dark himation, veil, ears of wheat) or 'nurse' (the same
    body stooped, hood forward, plain cloak, no wheat). Poses:
      stand, walk (stride/lift: use walk_params), torches (a torch in each hand, walking; flames via
      torch_flames), stand_torch (one torch), run, tear_veil, seated_grieve, refuse (raised palm, head turned
      away), radiant (arms open wide), embrace, hold_shoulders, sit_stool_veil (veil held before the face),
      hold_infant, lower_infant, sit_well, hold_sheaf, seated (plain, hands in lap), speak (level gesture),
      stand_over (standing tall over someone, a hand lowered)
    veil=False takes the veil off (after tear_veil). expr overrides the face."""
    base = dict(DEMETER if form == 'goddess' else NURSE)
    if not veil:
        base.update(veil=None, hair='bun', hair_col=HAIRG)
    sp = Spec(base)
    sp.update(stride=stride, lift=lift, seed=11)
    p = pose
    if p == 'stand':
        sp.update(arm_n=_A((20, -112)), arm_f=_A((0, -114)))
    elif p == 'walk':
        sw = -stride
        sp.update(arm_n=_A((14 + 22 * sw, -114 + 3 * abs(sw))), arm_f=_A((4 - 20 * sw, -114)))
    elif p == 'torches':
        # build 9 (Gemini): torches held low and forward, arms long and open (hands at chest height folded the
        # elbows square). Fix round 4 (build 10, shots 623/624): the long upright shafts still put the flames above
        # her shoulders and read as forearms raised square; now both arms hang long and open (elbows ~170 deg), the
        # near hand forward at the hip, the far hand back and clear of the cloak, and the shorter shafts lean out
        # along the arms, so the flames burn at chest height, ahead of and behind her, clear of her head
        sp.update(arm_n=_A((90, -104), 'grip'), arm_f=_A((-50, -108), 'grip'),
                  hold_n=lambda F, g, a, s_: _torch_shaft(F, g, 0.22, lo=5, L=92, name='torch_n'),
                  hold_f=lambda F, g, a, s_: _torch_shaft(F, g, -0.24, lo=-1, L=92, name='torch_f'))
        if form == 'goddess':
            sp.update(expr=expr or 'stern')
    elif p == 'stand_torch':
        sp.update(arm_n=_A((62, -126), 'grip'), arm_f=_A((0, -114)),
                  hold_n=lambda F, g, a, s_: _torch_shaft(F, g, 0.04, lo=5, name='torch_n'))
    elif p == 'run':
        sp.update(stride=stride or 1.1, lift=lift if any(lift) else (6, 26), lean=0.2, flying=1.0,
                  arm_n=_A((60, -170), 'open'), arm_f=_A((-34, -128), 'open'), expr=expr or 'fear')
    elif p == 'tear_veil':
        sp.update(arm_n=_A((-30, -280), 'grip', prefer='down'), arm_f=_A((-20, -124), 'fist'), expr=expr or 'grief',
                  tilt=-0.08, veil=None, hair='bun', extra=_torn_veil)
    elif p == 'seated_grieve':
        sp.update(seat='rock', bow=0.28, tilt=0.42, expr=expr or 'down', himation='heavy' if form == 'goddess' else 'cloak',
                  arm_n=_A((44, -100), 'relaxed', wrist=0.4), arm_f=_A((36, -96)))
    elif p == 'seated':
        sp.update(seat=kw.get('seat', 'stool'), arm_n=_A((46, -112), wrist=0.3), arm_f=_A((38, -108)))
    elif p == 'refuse':
        sp.update(arm_n=_A((74, -226), 'palm_out'), arm_f=_A((0, -116)), hf=-1, tilt=-0.1, expr=expr or 'stern')
    elif p == 'radiant':
        # arms opened wide and held low, palms turned out: elbows soft and down (no raised 'L' arms)
        sp.update(arm_n=_A((82, -164), 'open', wrist=-0.45), arm_f=_A((-60, -160), 'open', wrist=0.45), tilt=-0.1,
                  expr=expr or 'calm', k=(sp.k or 1.0) * 1.06)
    elif p == 'embrace':
        sp.update(arm_n=_A((62, -186), 'open', wrist=0.6), arm_f=_A((50, -196), 'open'), tilt=0.16, bow=0.08,
                  expr=expr or 'closed')
    elif p == 'hold_shoulders':
        sp.update(arm_n=_A((82, -178), 'open', wrist=0.7), arm_f=_A((76, -184), 'open', wrist=0.7), tilt=0.06,
                  expr=expr or 'calm')
    elif p == 'sit_stool_veil':
        sp.update(seat='fleece', tilt=0.18, bow=0.12, expr='down', arm_n=_A((40, -150), 'grip', wrist=-1.2),
                  arm_f=_A((40, -110)), extra=_veil_before_face)
    elif p == 'hold_infant':
        sp.update(arm_n=_A((48, -150), 'cup', wrist=-0.6), arm_f=_A((40, -168), 'cup', wrist=-1.0), tilt=0.22,
                  expr=expr or 'down', extra=lambda F, X: _infant(F, (40, -168), -0.25, lo=3))
    elif p == 'lower_infant':
        sp.update(bow=0.42, tilt=0.2, arm_n=_A((78, -100), 'cup', wrist=-0.3), arm_f=_A((68, -102), 'cup'),
                  expr=expr or 'calm', extra=lambda F, X: _infant(F, (88, -112), 0.06, lo=4))
    elif p == 'sit_well':
        sp.update(seat='low', bow=0.18, tilt=0.2, expr=expr or 'down', arm_n=_A((46, -98), wrist=0.3), arm_f=_A((40, -94)))
    elif p == 'hold_sheaf':
        # fix round 4 (build 10, shot 011): the sheaf cradled at the chest folded the near elbow into an L (upper arm
        # hanging, forearm level); now the sheaf is held by its stalks in the near hand at the hip, the arm long and
        # open (elbow ~160 deg), the ears rising and fanning forward before her chest; the far arm hangs relaxed
        sp.update(arm_n=_A((46, -118), 'grip'), arm_f=_A((0, -114)),
                  hold_n=lambda F, g, a, s_: _sheaf_in_hand(F, g))
    elif p == 'speak':
        # an open speaking gesture: the hand low and out, palm turned up, the elbow wide open (fix round 3: the
        # level forearm on a hanging upper arm read as a square elbow)
        sp.update(arm_n=_A((80, -156), 'open', wrist=-0.35), arm_f=_A((0, -116)), expr=expr or 'speak')
    elif p == 'stand_over':
        sp.update(arm_n=_A((70, -138), 'open', wrist=0.4), arm_f=_A((0, -116)), tilt=0.22, expr=expr or 'stern')
    else:
        raise ValueError('demeter pose: ' + pose)
    if expr:
        sp['expr'] = expr
    sp.update({k_: v for k_, v in kw.items() if k_ not in ('seat',)})
    return _rig(sp)


POSES['demeter'] = dict.fromkeys('stand walk torches stand_torch run tear_veil seated_grieve seated refuse radiant '
                                 'embrace hold_shoulders sit_stool_veil hold_infant lower_infant sit_well hold_sheaf '
                                 'speak stand_over'.split())


def _torn_veil(F, X):
    """tear_veil: the veil pulled off the head by the near hand, streaming back"""
    g = np.array(F.anchors['hand_n'])
    P = smooth(tuple(g + [4, -6]), tuple(g + [-26, -16]), tuple(g + [-60, -8]), tuple(g + [-90, 14]), tuple(g + [-112, 44]),
               tuple(g + [-120, 70]), tuple(g + [-96, 56]), tuple(g + [-74, 40]), tuple(g + [-46, 26]), tuple(g + [-20, 16]),
               tuple(g + [-2, 8]), tuple(g + [4, -6]))
    F.occ(P, g='ground', lo=4)
    F.s(P, w=2.4, g='ground', lo=4)
    F.wash(P, UMBERW, 0.55, g='ground', lo=4)
    for k in range(3):
        F.s(smooth(tuple(g + [-8 - 6 * k, -2 + 4 * k]), tuple(g + [-50 - 8 * k, 4 + 10 * k]), tuple(g + [-96 + 6 * k, 40 + 6 * k])),
            w=1.1, a=0.5, g='ground', lo=4)


def _veil_before_face(F, X):
    """sit_stool_veil: the hood drawn forward over the face like a curtain, held shut by the near hand"""
    hcx, hcy = F.anchors['head']
    r = HEAD_R
    g = np.array(F.anchors['hand_n'])
    top = (hcx + r * 0.5, hcy - r * 1.05)
    P = smooth(top, (hcx + r * 1.2, hcy - r * 0.7), (hcx + r * 1.45, hcy), (hcx + r * 1.4, hcy + r * 0.9),
               (g[0] + 10, g[1] + 6), (g[0] + 6, g[1] + 34), (g[0] - 10, g[1] + 40), (hcx + r * 0.2, hcy + r * 1.6),
               (hcx + r * 0.1, hcy + r * 0.4), (hcx + r * 0.2, hcy - r * 0.6), top)
    F.occ(P, g='ground', lo=6)
    F.s(P, w=2.3, g='ground', lo=6)
    F.wash(P, (150, 128, 102), 0.6, g='ground', lo=6)
    for k in range(3):
        F.s(smooth((hcx + r * (0.6 + 0.25 * k), hcy - r * 0.7), (hcx + r * (0.8 + 0.2 * k), hcy + r * 0.3),
                   (g[0] - 2 + 5 * k, g[1] + 30)), w=1.0, a=0.5, g='ground', lo=6)
    _hand(F, g + np.array([-6, 2]), F.anchors['ang_n'], 'grip', sc=0.86, lo=7, g='ground')


def _sheaf_in_hand(F, g, lean=0.34, lo=7):
    """a sheaf of wheat held by its stalks in one hand at g: the stalk ends below the fist, the ears fanning up and
    a little forward (lean, radians from upright, + = forward), a binding twist just above the hand"""
    g = np.asarray(g, float)
    for k in range(7):
        a = -math.pi / 2 + lean + math.radians((k - 3) * 6)
        d = np.array([math.cos(a), math.sin(a)])
        base = g - d * 30 + np.array([(k - 3) * 1.6, 0])
        _wheat_ear(F, base, a, 112 + 8 * math.cos(k * 1.7), lw=1.0, g='ground', lo=lo, wash=0.35)
    d0 = np.array([math.sin(lean), -math.cos(lean)])
    n0 = np.array([-d0[1], d0[0]])
    c = g + d0 * 14
    F.s(seg(c - n0 * 9, c + n0 * 9), w=2.0, g='ground', lo=lo)


def _sheaf_in_arms(F, c):
    c = np.asarray(c, float)
    for k in range(7):
        a = math.radians(-92 + (k - 3) * 7)
        base = c + np.array([(k - 3) * 2.0, 44])
        _wheat_ear(F, base, a, 96 + 8 * math.cos(k * 1.7), lw=1.0, g='ground', lo=4, wash=0.35)
    F.s(seg(c + [-10, 6], c + [12, 6]), w=2.0, g='ground', lo=4)


PERSE = dict(col=(232, 204, 164), col_a=0.52, hair='bun', hair_col=(132, 92, 62), ribbon=TERRA, head='woman', k=1.0, gx=1.0,
             border=True, ribbon_col=OCHRE)


def persephone(pose='stand', crown=False, stride=0.0, lift=(0.0, 0.0), expr=None, **kw):
    """Persephone (Kore): young, hair bound up with a ribbon, a light short-sleeved chiton, no veil;
    crown=True adds the thin diadem of the queen below. Poses:
      stand, walk (stride/lift), gather (bending to the flowers, a basket on the far arm), reach_both (both
      hands forward toward a flower), lifted (being carried: one arm flung up, legs off the ground),
      seated_away (on the couch, head lowered; place with f=-1 to turn her from Hades), spring_up, leap,
      embrace, enthroned (throne and sceptre, crowned), descend (going down a stair: near foot one step
      lower), offer (one hand held out at chest height), hold_fruit (lifting the pomegranate), speak, look_down"""
    sp = Spec(PERSE)
    sp.update(stride=stride, lift=lift, seed=5)
    if crown:
        sp['crown'] = 'diadem'
    p = pose
    if p == 'stand':
        sp.update(arm_n=_A((20, -112)), arm_f=_A((0, -114)))
    elif p == 'walk':
        sw = -stride
        sp.update(arm_n=_A((14 + 22 * sw, -114)), arm_f=_A((4 - 20 * sw, -114)))
    elif p == 'gather':
        sp.update(bow=0.55, tilt=0.2, arm_n=_A((86, -54), 'open', wrist=0.3), arm_f=_A((34, -96), 'grip'),
                  hold_f=lambda F, g, a, s_: _basket(F, (g[0] + 2, g[1] + 12), 0.9, lo=-1), expr=expr or 'calm')
    elif p == 'reach_both':
        sp.update(bow=0.3, tilt=0.18, arm_n=_A((82, -108), 'open', wrist=0.2), arm_f=_A((76, -118), 'open', wrist=0.2),
                  expr=expr or 'calm', stride=stride or 0.35)
    elif p == 'lifted':
        sp.update(lean=-0.2, stride=0.6, lift=(36, 22), arm_n=_A((34, -296), 'open', prefer='down', wrist=-0.2),
                  arm_f=_A((-50, -186), 'open'), tilt=-0.42, expr=expr or 'fear', extra=_falling_flowers)
    elif p == 'seated_away':
        sp.update(seat=kw.pop('seat', 'couch'), tilt=0.34, bow=0.16, expr=expr or 'down', arm_n=_A((44, -106), wrist=0.3),
                  arm_f=_A((36, -104)))
    elif p == 'spring_up':
        # fix round 3: one arm lifted high for joy, nearly straight with a soft elbow; the other relaxed at her side,
        # a little back (it pointed stiffly down and back)
        sp.update(lean=-0.06, stride=0.3, lift=(0, 14), arm_n=_A((58, -282), 'open', wrist=-0.25),
                  arm_f=_A((-20, -120), 'relaxed', wrist=0.2), tilt=-0.14, expr=expr or 'smile')
    elif p == 'leap':
        sp.update(lean=0.18, stride=0.9, lift=(26, 44), dy=-30, arm_n=_A((84, -222), 'open'), arm_f=_A((70, -236), 'open'),
                  flying=0.6, flying_col=LINEN, expr=expr or 'smile')
    elif p == 'embrace':
        sp.update(arm_n=_A((60, -184), 'open', wrist=0.6), arm_f=_A((50, -196), 'open'), tilt=0.12, expr=expr or 'closed')
    elif p == 'enthroned':
        sp.update(seat='throne', feet_up=12, crown=sp.crown or 'diadem', himation='lap', col2=WINE,
                  arm_n=_A((52, -150), 'grip'), arm_f=_A((40, -110)), expr=expr or 'calm',
                  hold_n=lambda F, g, a, s_: _sceptre(F, g, -12, -262, lo=6, finial='flower'))
    elif p == 'descend':
        sp.update(stride=0.5, lift=(-30, 0), tilt=0.12, arm_n=_A((14, -116)), arm_f=_A((0, -116)), expr=expr or 'calm')
    elif p == 'offer':
        sp.update(arm_n=_A((84, -170), 'palm_up'), arm_f=_A((0, -114)), tilt=0.06, expr=expr or 'calm')
    elif p == 'hold_fruit':
        sp.update(arm_n=_A((60, -196), 'cup', wrist=-0.7), arm_f=_A((0, -114)), tilt=0.1, expr=expr or 'calm',
                  hold_n=lambda F, g, a, s_: _fruit_in_hand(F, g))
    elif p == 'speak':
        sp.update(arm_n=_A((72, -174), 'open', wrist=-0.2), arm_f=_A((0, -114)), expr=expr or 'speak')
    elif p == 'look_down':
        sp.update(arm_n=_A((20, -112)), arm_f=_A((0, -114)), tilt=0.3, expr=expr or 'down')
    else:
        raise ValueError('persephone pose: ' + pose)
    if expr:
        sp['expr'] = expr
    sp.update(kw)
    return _rig(sp)


POSES['persephone'] = dict.fromkeys('stand walk gather reach_both lifted seated_away spring_up leap embrace enthroned '
                                    'descend offer hold_fruit speak look_down'.split())


def _fruit_in_hand(F, g):
    c = np.asarray(g, float) + np.array([2, -10])
    P = _pomegranate_shape(c[0], c[1], 11)
    F.occ(P, g='ground', lo=7)
    F.s(P, w=1.8, g='ground', lo=7)
    F.wash(P, TERRA, 0.6, g='ground', lo=7)


def _falling_flowers(F, X):
    rng = np.random.default_rng(4)
    for k in range(7):
        x, y = rng.uniform(-40, 60), rng.uniform(-120, -10)
        for j in range(5):
            a = j * TAU / 5 + rng.uniform(0, 1)
            F.s(ell(x + 4 * math.cos(a), y + 4 * math.sin(a), 2.6, 2.6), w=1.0, g='ground', lo=7)
        F.wash(ellpoly(x, y, 7, 7), [CREAMW, OCHRE, SAGE][k % 3], 0.55, g='ground', lo=7)


HADES = dict(col=(108, 90, 78), col_a=0.5, col2=DARK, col2_a=0.72, himation='heavy', head='man', hair='man',
             hair_col=HAIRD, beard='dark', male=True, k=1.1, gx=1.16, heavy=True, sleeve='long', expr='calm')


def hades(pose='stand', stride=0.0, lift=(0.0, 0.0), expr=None, **kw):
    """Hades (Aidoneus): bearded, heavy dark himation, plain sceptre; grave, not monstrous. Poses:
      stand, walk, drive (both hands forward on the reins; legs hidden by the car), hold_her (near arm round
      someone's waist in front of him: see abduction_group), enthroned (throne, sceptre), gesture_go (an open
      hand toward the way up), offer_seed (hand forward, palm up; the seed is red), seated_soft (seated,
      head bowed, for the picture-book page), hand_behind (the near hand closed behind his back), smile"""
    sp = Spec(HADES)
    sp.update(stride=stride, lift=lift, seed=17)
    p = pose
    if p == 'stand':
        sp.update(arm_n=_A((22, -116), sleeve='long'), arm_f=_A((0, -118)))
    elif p == 'walk':
        sw = -stride
        sp.update(arm_n=_A((16 + 20 * sw, -116)), arm_f=_A((4 - 18 * sw, -116)))
    elif p == 'drive':
        sp.update(lean=0.12, arm_n=_A((76, -152), 'grip'), arm_f=_A((70, -158), 'grip'), expr=expr or 'stern')
    elif p == 'hold_her':
        sp.update(lean=0.04, arm_n=_A((58, -150), 'open', wrist=0.7, lo=25), arm_f=_A((70, -166), 'grip'),
                  expr=expr or 'stern')
    elif p == 'enthroned':
        sp.update(seat='throne', feet_up=12, himation='heavy', arm_n=_A((54, -150), 'grip'), arm_f=_A((42, -112)),
                  hold_n=lambda F, g, a, s_: _sceptre(F, g, -12, -290, lo=6))
    elif p == 'gesture_go':
        sp.update(arm_n=_A((80, -214), 'open', wrist=-0.35), arm_f=_A((0, -118)), tilt=-0.04)
    elif p == 'offer_seed':
        sp.update(arm_n=_A((76, -170), 'palm_up'), arm_f=_A((0, -118)), tilt=0.1, expr=expr or 'smile',
                  hold_n=lambda F, g, a, s_: _seed_in_hand(F, g))
    elif p == 'seated_soft':
        sp.update(seat='throne', feet_up=12, tilt=0.36, bow=0.18, expr=expr or 'down', arm_n=_A((48, -104), wrist=0.3),
                  arm_f=_A((40, -100)))
    elif p == 'hand_behind':
        sp.update(arm_n=_A((-26, -132), 'fist'), arm_f=_A((0, -118)), expr=expr or 'smile')
    elif p == 'smile':
        sp.update(arm_n=_A((22, -116)), arm_f=_A((0, -118)), expr='smile')
    else:
        raise ValueError('hades pose: ' + pose)
    if expr:
        sp['expr'] = expr
    sp.update(kw)
    return _rig(sp)


POSES['hades'] = dict.fromkeys('stand walk drive hold_her enthroned gesture_go offer_seed seated_soft hand_behind smile'.split())


def _seed_in_hand(F, g):
    """one pomegranate aril in the palm, in the accent red (a 'q' red fill is not a Fig part, so it is kept in
    anchors['red'] and written by place_red / put)"""
    c = np.asarray(g, float) + np.array([0, -3.5])
    F.anchors.setdefault('red', []).append(_aril(c[0], c[1], 3.6, -0.3))


ZEUS = dict(col=LINEN, col_a=0.35, col2=WINE, col2_a=0.6, himation='bare', head='man', hair='curls', hair_col=(120, 104, 86),
            beard='curly', male=True, k=1.12, gx=1.2, crown='fillet', expr='calm', sleeve='bare')


def zeus(pose='enthroned', expr=None, **kw):
    """Zeus: bearded, curled hair, a bare shoulder and chest, the himation over the far shoulder and the lap;
    sceptre. Poses: enthroned, enthroned_away (half turned away: shoulder to us, head lifted and turned off),
    point_down (seated, pointing down), look_down (seated, leaning to look down), stand, incline (seated, head
    bowed toward someone in front, as in agreement)"""
    sp = Spec(ZEUS)
    sp.update(seed=23)
    p = pose
    if p == 'enthroned':
        sp.update(seat='throne', feet_up=12, arm_n=_A((56, -150), 'grip', sleeve='bare'), arm_f=_A((44, -112)),
                  hold_n=lambda F, g, a, s_: _sceptre(F, g, -12, -300, lo=6))
    elif p == 'enthroned_away':
        # build 6 (Gemini): the far hand grips the sceptre low, near the knee, so that arm hangs from the shoulder
        # with a long soft elbow instead of a level upper arm and a raised forearm
        sp.update(seat='throne', feet_up=12, hf=-1, tilt=-0.2, bow=-0.05, arm_n=_A((40, -108), wrist=0.3, sleeve='bare'),
                  arm_f=_A((40, -122), 'grip'), expr=expr or 'stern',
                  hold_f=lambda F, g, a, s_: _sceptre(F, g, -12, -300, lo=-1))
    elif p == 'point_down':
        sp.update(seat='throne', feet_up=12, arm_n=_A((96, -120), 'point', wrist=0.1, sleeve='bare'),
                  arm_f=_A((50, -150), 'grip'), tilt=0.18, expr=expr or 'stern',
                  hold_f=lambda F, g, a, s_: _sceptre(F, g, -12, -300, lo=-1))
    elif p == 'look_down':
        sp.update(seat='throne', feet_up=12, bow=0.2, tilt=0.4, arm_n=_A((58, -112), wrist=0.3, sleeve='bare'),
                  arm_f=_A((50, -150), 'grip'), expr=expr or 'down',
                  hold_f=lambda F, g, a, s_: _sceptre(F, g, -12, -300, lo=-1))
    elif p == 'incline':
        sp.update(seat='throne', feet_up=12, tilt=0.26, bow=0.06, arm_n=_A((56, -150), 'grip', sleeve='bare'),
                  arm_f=_A((44, -112)), hold_n=lambda F, g, a, s_: _sceptre(F, g, -12, -300, lo=6))
    elif p == 'stand':
        sp.update(arm_n=_A((44, -150), 'grip', sleeve='bare'), arm_f=_A((0, -118)),
                  hold_n=lambda F, g, a, s_: _sceptre(F, g, 0, -330, lo=6))
    else:
        raise ValueError('zeus pose: ' + pose)
    if expr:
        sp['expr'] = expr
    sp.update(kw)
    return _rig(sp)


POSES['zeus'] = dict.fromkeys('enthroned enthroned_away point_down look_down incline stand'.split())


HECATE = dict(col=SAGE, col_a=0.42, col2=OLIVE, veil='short', veil_col=STONE, veil_a=0.55, hair='veiled',
              hair_col=HAIRD, head='woman', k=1.0, gx=1.0, border=False)


def hecate(pose='stand_torch', stride=0.0, lift=(0.0, 0.0), expr=None, **kw):
    """Hecate: a young woman, short veil, a single torch. Poses: stand_torch, walk_torch (stride/lift),
    hand_to_ear (listening), hand_eyes (a hand passed across her eyes), look_up (head lifting), stand"""
    sp = Spec(HECATE)
    sp.update(stride=stride, lift=lift, seed=29)
    torch = lambda F, g, a, s_: _torch_shaft(F, g, 0.05, lo=5, name='torch_n')
    p = pose
    if p == 'stand_torch':
        sp.update(arm_n=_A((54, -150), 'grip'), arm_f=_A((0, -114)), hold_n=torch)
    elif p == 'walk_torch':
        sp.update(arm_n=_A((56, -148), 'grip'), arm_f=_A((4 + 18 * stride, -114)), hold_n=torch)
    elif p == 'hand_to_ear':
        sp.update(arm_n=_A((22, -206), 'open', aim=(2, -238)), arm_f=_A((50, -146), 'grip'), tilt=-0.06,
                  hold_f=lambda F, g, a, s_: _torch_shaft(F, g, 0.05, lo=-1, name='torch_f'), expr=expr or 'calm')
    elif p == 'hand_eyes':
        sp.update(arm_n=_A((36, -208), 'open', aim=(22, -244)), arm_f=_A((50, -146), 'grip'), tilt=0.12,
                  hold_f=lambda F, g, a, s_: _torch_shaft(F, g, 0.05, lo=-1, name='torch_f'), expr=expr or 'closed')
    elif p == 'look_up':
        sp.update(arm_n=_A((54, -150), 'grip'), arm_f=_A((0, -114)), tilt=-0.3, hold_n=torch, expr=expr or 'calm')
    elif p == 'stand':
        sp.update(arm_n=_A((20, -112)), arm_f=_A((0, -114)))
    else:
        raise ValueError('hecate pose: ' + pose)
    if expr:
        sp['expr'] = expr
    sp.update(kw)
    return _rig(sp)


POSES['hecate'] = dict.fromkeys('stand_torch walk_torch hand_to_ear hand_eyes look_up stand'.split())


HELIOS = dict(col=(236, 220, 186), col_a=0.55, col2=OCHRE, himation='mantle', col2_a=0.5, head='youth', hair='curls', hair_col=(150, 108, 64), crown='radiate',
              k=1.06, gx=1.04, male=True, no_girdle=False, border=True, sleeve='long', expr='calm')


def helios(pose='drive', expr=None, **kw):
    """Helios, the Sun: radiate crown, the long white charioteer's robe. Poses: drive (reins forward),
    rein_in (leaning back, reins pulled to the chest), speak_point_up (pointing up toward Olympus), stand"""
    sp = Spec(HELIOS)
    sp.update(seed=31)
    p = pose
    if p == 'drive':
        sp.update(lean=0.1, arm_n=_A((78, -154), 'grip'), arm_f=_A((72, -160), 'grip'))
    elif p == 'rein_in':
        sp.update(lean=-0.14, arm_n=_A((50, -170), 'grip'), arm_f=_A((44, -176), 'grip'), tilt=-0.06)
    elif p == 'speak_point_up':
        sp.update(arm_n=_A((54, -296), 'point', wrist=-0.6), arm_f=_A((60, -156), 'grip'), expr=expr or 'speak')
    elif p == 'stand':
        sp.update(arm_n=_A((20, -114)), arm_f=_A((0, -114)))
    else:
        raise ValueError('helios pose: ' + pose)
    if expr:
        sp['expr'] = expr
    sp.update(kw)
    return _rig(sp)


POSES['helios'] = dict.fromkeys('drive rein_in speak_point_up stand'.split())


def messenger(pose='stand', as_='hermes', stride=0.0, lift=(0.0, 0.0), expr=None, **kw):
    """the messenger of the gods. as_='hermes': traveller's hat (petasos), short tunic and cloak, the herald's
    staff, bare legs; as_='iris': wings, a long dress, the staff. Poses: stand, walk, deliver (an arm out,
    speaking), descend (down a stair), fly (Iris: body tilted down an arc), hold_reins / drive (in a chariot)"""
    if as_ == 'hermes':
        sp = Spec(col=LINEN, col_a=0.38, col2=TERRA, dress='short', chlamys=True, head='youth', hair='curls',
                  hair_col=(130, 96, 66), petasos=True, male=True, k=1.0, gx=1.0, seed=37)
    else:
        sp = Spec(col=SAGE, col_a=0.38, col2=OCHRE, head='woman', hair='bun', hair_col=(132, 96, 66), wings=True,
                  k=1.0, gx=1.0, border=True, seed=41)
    sp.update(stride=stride, lift=lift)
    staff = lambda F, g, a, s_: _kerykeion(F, g, lo=6 if s_ == 'n' else -1)
    p = pose
    if p == 'stand':
        sp.update(arm_n=_A((40, -146), 'grip'), arm_f=_A((0, -114)), hold_n=staff)
    elif p == 'walk':
        sp.update(arm_n=_A((42, -146), 'grip'), arm_f=_A((4 + 18 * stride, -114)), hold_n=staff)
    elif p == 'deliver':
        sp.update(arm_n=_A((86, -196), 'open', wrist=-0.2), arm_f=_A((30, -146), 'grip'), hold_f=staff,
                  expr=expr or 'speak')
    elif p == 'descend':
        sp.update(stride=0.5, lift=(-30, 0), tilt=0.16, arm_n=_A((44, -150), 'grip'), arm_f=_A((-6, -118)), hold_n=staff)
    elif p == 'fly':
        sp.update(lean=0.62, stride=0.5, lift=(24, 40), arm_n=_A((70, -190), 'open'), arm_f=_A((30, -150), 'grip'),
                  hold_f=staff, wing_up=0.25, tilt=-0.3)
    elif p in ('hold_reins', 'drive'):
        sp.update(lean=0.08, arm_n=_A((74, -154), 'grip'), arm_f=_A((68, -160), 'grip'))
    else:
        raise ValueError('messenger pose: ' + pose)
    if expr:
        sp['expr'] = expr
    sp.update(kw)
    return _rig(sp)


POSES['messenger'] = dict.fromkeys('stand walk deliver descend fly hold_reins'.split())


def matron(pose='stand', as_='metaneira', expr=None, **kw):
    """a veiled woman of rank. as_='metaneira' (wine-dark himation) or 'rhea' (olive himation, crowned with the
    polos). Poses: stand, seated_infant (a chair, the infant on her lap), hand_over (holding the infant out),
    hands_to_face (alarm), speak, hold_infant (standing, the son in her arms)"""
    if as_ == 'rhea':
        sp = Spec(col=LINEN, col_a=0.38, col2=OLIVE, col2_a=0.6, himation='wrap', veil='long', veil_col=OLIVE,
                  veil_a=0.5, hair='veiled', hair_col=HAIRG, head='old', crown='polos', k=1.06, gx=1.06, border=True, seed=43)
    else:
        sp = Spec(col=LINEN, col_a=0.38, col2=WINE, col2_a=0.55, himation='wrap', veil='short', veil_col=WINE,
                  veil_a=0.5, hair='veiled', hair_col=HAIRD, head='woman', k=1.0, gx=1.06, border=True, seed=47)
    p = pose
    if p == 'stand':
        sp.update(arm_n=_A((20, -114)), arm_f=_A((0, -114)))
    elif p == 'seated_infant':
        sp.update(seat='stool', arm_n=_A((54, -118), 'cup', wrist=-0.3), arm_f=_A((44, -128), 'cup'), tilt=0.2,
                  expr=expr or 'down', extra=lambda F, X: _infant(F, (40, -118), -0.1, lo=3))
    elif p == 'hand_over':
        sp.update(arm_n=_A((80, -168), 'cup', wrist=-0.4), arm_f=_A((72, -176), 'cup'), tilt=0.12, bow=0.06,
                  extra=lambda F, X: _infant(F, (86, -178), -0.05, lo=4))
    elif p == 'hands_to_face':
        # both hands up to the mouth, elbows down and in against the chest
        sp.update(arm_n=_A((34, -204), 'open', aim=(24, -236)), arm_f=_A((30, -208), 'open', aim=(20, -238)),
                  lean=-0.06, expr=expr or 'fear')
    elif p == 'speak':
        sp.update(arm_n=_A((74, -176), 'open', wrist=-0.2), arm_f=_A((0, -114)), expr=expr or 'speak')
    elif p == 'hold_infant':
        sp.update(arm_n=_A((48, -150), 'cup', wrist=-0.6), arm_f=_A((40, -168), 'cup', wrist=-1.0), tilt=0.22,
                  expr=expr or 'smile', extra=lambda F, X: _infant(F, (40, -168), -0.25, lo=3))
    else:
        raise ValueError('matron pose: ' + pose)
    if expr:
        sp['expr'] = expr
    sp.update(kw)
    return _rig(sp)


POSES['matron'] = dict.fromkeys('stand seated_infant hand_over hands_to_face speak hold_infant'.split())


GIRL_COLS = [LINEN, (214, 186, 140), (196, 176, 150), (206, 170, 128)]
GIRL_HIM = [TERRA, OLIVE, OCHRE, WINE]
GIRL_HAIR = ['bun', 'sakkos', 'long', 'bun']
GIRL_HAIRC = [(132, 92, 62), (96, 72, 56), (150, 108, 70), (110, 80, 60)]


def girl(pose='stand', role='daughter', variant=0, stride=0.0, lift=(0.0, 0.0), expr=None, **kw):
    """one light rig for the crowd: role daughter (of Celeus, water jars), ocean (daughters of Ocean, loose
    hair), iambe (apron, lively), villager, initiate, slave (cropped hair), lord (a bearded robed man of
    Eleusis), roman (laurelled). variant 0..3 changes colours, hair and proportions. Poses:
      stand, walk (stride), carry_jar (a hydria on the head, the near hand steadying it), jar_hip, gather,
      run, joke (Iambe's comic flourish), procession (walking, a myrtle branch held up), torch (walking with a
      torch), finger_to_lips, shield_eyes, hold_infant, carry_basket (empty=True for the year without bread),
      offer (holding something out), speak, look_up"""
    v = variant % 4
    male = role in ('lord', 'roman')
    if male:
        sp = Spec(col=GIRL_COLS[v], col_a=0.38, col2=[UMBERW, OLIVE, TERRA, WINE][v], himation='mantle', head='man',
                  hair='man', hair_col=[HAIRD, (130, 112, 96), HAIRG, (110, 84, 64)][v], beard=['trim', 'grey', 'dark', 'trim'][v],
                  male=True, k=1.04 + 0.02 * (v % 2), gx=1.1 + 0.04 * (v % 3), seed=50 + v, sleeve='short')
        if role == 'roman':
            sp.update(beard=None, hair='cropped', crown='laurel', head='man', col2=LINEN, col2_a=0.4)
    else:
        sp = Spec(col=GIRL_COLS[v], col_a=0.4, col2=GIRL_HIM[v], head='woman', hair=GIRL_HAIR[v],
                  hair_col=GIRL_HAIRC[v], ribbon=[OCHRE, LINEN, SAGE, TERRA][v], k=0.95 + 0.02 * v, gx=0.96 + 0.03 * v,
                  border=v % 2 == 0, seed=60 + v)
        if role == 'ocean':
            sp.update(hair='long', col=[SAGE, LINEN, (200, 196, 170), SKYW][v])
        if role == 'iambe':
            sp.update(apron=OCHRE, hair='sakkos', col=(206, 170, 128), ribbon=TERRA, head='woman')
        if role in ('villager', 'initiate') and v in (1, 3):
            sp.update(himation='wrap', col2_a=0.5)
        if role == 'slave':
            sp.update(hair='cropped', col=(196, 176, 150), border=False)
    sp.update(stride=stride, lift=lift)
    p = pose
    if p == 'stand':
        sp.update(arm_n=_A((18, -114)), arm_f=_A((0, -114)))
    elif p == 'walk':
        sw = -stride
        sp.update(arm_n=_A((14 + 22 * sw, -114)), arm_f=_A((4 - 20 * sw, -114)))
    elif p == 'carry_jar':
        sp.update(arm_n=_A((8, -280), 'open', wrist=-1.0), arm_f=_A((4 - 18 * stride, -114)),
                  extra=lambda F, X: _jar(F, (F.anchors['head'][0] - 4, F.anchors['head'][1] - 46), 1.05, lo=4))
    elif p == 'jar_hip':
        sp.update(arm_n=_A((30, -132), 'cup', wrist=-0.4), arm_f=_A((4 - 18 * stride, -114)),
                  extra=lambda F, X: _jar(F, (28, -150), 0.95, lo=4, ang=0.2))
    elif p == 'gather':
        sp.update(bow=0.55, tilt=0.2, arm_n=_A((86, -54), 'open', wrist=0.3), arm_f=_A((34, -96), 'grip'),
                  hold_f=lambda F, g, a, s_: _basket(F, (g[0] + 2, g[1] + 12), 0.9, lo=-1))
    elif p == 'run':
        sp.update(stride=stride or 1.1, lift=lift if any(lift) else (6, 26), lean=0.2,
                  arm_n=_A((56, -168), 'open'), arm_f=_A((-34, -128), 'open'))
    elif p == 'joke':
        sp.update(stride=0.4, lift=(18, 0), lean=-0.08, bow=-0.04, arm_n=_A((70, -236), 'open', wrist=-0.4),
                  arm_f=_A((-24, -150), 'fist', wrist=1.0), tilt=-0.1, expr=expr or 'smile')
    elif p == 'procession':
        sp.update(arm_n=_A((60, -132), 'grip'), arm_f=_A((4 + 18 * stride, -114)),
                  hold_n=lambda F, g, a, s_: _branch(F, g, lo=6))
    elif p == 'torch':
        sp.update(arm_n=_A((62, -126), 'grip'), arm_f=_A((4 + 18 * stride, -114)),
                  hold_n=lambda F, g, a, s_: _torch_shaft(F, g, 0.05, lo=5, name='torch_n'))
    elif p == 'finger_to_lips':
        sp.update(arm_n=_A((38, -206), 'point', aim=(34, -232)), arm_f=_A((0, -114)), expr=expr or 'calm')
    elif p == 'shield_eyes':
        sp.update(arm_n=_A((38, -212), 'open', aim=(30, -250)), arm_f=_A((-10, -130), 'open'), lean=-0.1, tilt=0.12,
                  expr=expr or 'closed')
    elif p == 'hold_infant':
        sp.update(arm_n=_A((48, -150), 'cup', wrist=-0.6), arm_f=_A((40, -168), 'cup', wrist=-1.0), tilt=0.22,
                  expr=expr or 'smile', extra=lambda F, X: _infant(F, (40, -168), -0.25, lo=3))
    elif p == 'carry_basket':
        empty = kw.pop('empty', False)
        sp.update(arm_n=_A((34, -140), 'grip'), arm_f=_A((4 + 18 * stride, -114)),
                  hold_n=lambda F, g, a, s_: _basket(F, (g[0] + 6, g[1] + 6), 1.0, lo=6, full=not empty))
    elif p == 'offer':
        sp.update(arm_n=_A((80, -172), 'palm_up'), arm_f=_A((70, -178), 'palm_up'), tilt=0.1)
    elif p == 'speak':
        sp.update(arm_n=_A((72, -176), 'open', wrist=-0.2), arm_f=_A((0, -114)), expr=expr or 'speak')
    elif p == 'look_up':
        sp.update(arm_n=_A((18, -114)), arm_f=_A((0, -114)), tilt=-0.3)
    else:
        raise ValueError('girl pose: ' + pose)
    if expr:
        sp['expr'] = expr
    sp.update(kw)
    return _rig(sp)


POSES['girl'] = dict.fromkeys('stand walk carry_jar jar_hip gather run joke procession torch finger_to_lips '
                              'shield_eyes hold_infant carry_basket offer speak look_up'.split())


# ======================================================================= placing, anchors, red accents
def _map(p, x, y, s, f):
    p = np.asarray(p, float)
    return np.stack([x + f * p[..., 0] * s, y + p[..., 1] * s], -1)


def anchor(fig, name, x, y, s=1.0, f=1):
    """a named local anchor of fig (fig.anchors[name]) -> frame coords for a figure placed at (x, y, s, f)"""
    return tuple(_map(np.array(fig.anchors[name], float), x, y, s, f))


def _place_ordered(sk, fig, x, y, s=1.0, f=1, bow=0.0, waist=-150, pivot=(8, -150), tilt=0.0, neck=(10, -258),
                   water=None, wash=True, timed=True, wash_delay=0.0, occ_ramp=True):
    """figs.place with a drawing order that reads at once (fix round 2: no bald mannequins).
    Two pens work at once from the cursor: one draws the head's silhouette with its hair, veil and crown (parts tagged
    hb, heavy lines first) and then the face's fine lines; the other draws the body's main contours (a >= 0.75) and
    then its fine lines (folds, strands). Hair / veil / skin washes come in as soon as the head silhouette is down, the
    body's washes as soon as its contours are. The cursor still advances by the full inking time of figs.place, so
    code that sequences after put() keeps its timing."""
    t_start = sk.t
    base = sk.layer
    Pb = np.array(pivot, float)
    parts = []
    for p in fig.parts:
        P = p['P']
        if p['g'] == 'head' and tilt:
            P = rot(P, neck, tilt)
        if p['g'] != 'ground':
            P = figs._bend(P, waist, bow, Pb)
        P = np.stack([x + f * P[:, 0] * s, y + P[:, 1] * s], 1)
        parts.append((p, P, base + p['lo']))
    def wcut(h):
        ws = [p['w'] for p, _, _ in parts if p['k'] == 's' and p.get('hb') == h and p['a'] >= 0.75]
        return 0.6 * max(ws) if ws else 0.0
    wc = {1: wcut(1), 2: wcut(2)}
    # blocks: 0 head silhouette, 1 head fine, 2 hair silhouette, 3 hair fine, 4 body main, 5 body fine
    blocks = ([], [], [], [], [], [])
    for p, P, L in parts:
        hb = p.get('hb') or 0
        if hb:
            hb = 1 if hb == 1 else 2
            b0 = 0 if hb == 1 else 2
            if p['k'] == 's':
                b = b0 if (p['a'] >= 0.75 and p['w'] >= wc[hb]) else b0 + 1
            else:
                b = b0
        elif p['k'] == 's':
            b = 4 if p['a'] >= 0.75 else 5
        else:
            b = 4
        blocks[b].append((p, P, L))
    total = 0.0
    tb = [t_start] * 6
    deferred = []
    for pen in ((0, 1), (2, 3), (4, 5)):
        sk.t = t_start
        for b in pen:
            for p, P, L in blocks[b]:
                if p['k'] == 's':
                    pieces = [P] if water is None else clip_below(P, water)
                    for Q in pieces:
                        t_ = sk.t
                        sk.layer = L
                        sk.add(Q, w=p['w'] * s ** 0.6, a=p['a'], speed=p['speed'])
                        total += sk.t - t_
                else:
                    if water is not None:
                        P = clip_poly_below(P, water)
                        if P is None:
                            continue
                    deferred.append((b, p, P, L))
            tb[b] = sk.t
    t_end = t_start + total
    t_head = max(tb[0], tb[2])
    t_body = tb[4] if blocks[4] else t_head
    for b, p, P, L in deferred:
        hb = b < 4
        te = t_head if hb else t_body
        if p['k'] == 'f':
            # fix round 3: the figure's paper is down, opaque, with its first stroke (a paper that faded in over the
            # inking let the set's lines and flowers show through the body for a second or two); its washes start
            # with it and soak in while the contours are drawn, so the shape never reads as a blank cut-out
            sk.items.append(('f', P, 1.0, L, t_start, 0.05))
        elif p['k'] == 'k':
            sk.items.append(('k', P, p['a'], L, min(te, t_start + 0.25), 0.3))
        elif p['k'] == 'w' and wash:
            tw = t_start + 0.05 + wash_delay
            sk.items.append(('w', P, tuple(p['col']), p['a'], L, tw, max(0.35 if hb else 0.6, te - tw)))
    sk.layer = base
    sk.t = t_end
    return t_end


def put(sk, fig, x, y, s=1.0, f=1, **kw):
    """figs.place plus the figure's red accents (the seed in Hades' palm) on the near-hand layer.
    Figures built by the rig or bust() ink head and hair first, then the main contours, then fine lines (see
    _place_ordered); pass order=False for figs.place's plain order. Returns the end time like place."""
    t0 = sk.t
    base = sk.layer
    order = kw.pop('order', True)
    if order and any(p.get('hb') for p in fig.parts):
        t = _place_ordered(sk, fig, x, y, s, f, **kw)
    else:
        t = place(sk, fig, x, y, s, f, **kw)
    for P in getattr(fig, 'anchors', {}).get('red', []):
        sk.items.append(('q', _map(P, x, y, s, f), 1.0, base + 7, t, 0.4))
    return t


# ======================================================================= fire: torch, hearth flame
def _flame_poly(u, x, y, s=1.0, h=46.0, w=15.0, seed=0, tilt=0.0):
    """one flickering tongue of flame, base at (x, y), rising (-y); time u in seconds"""
    ph = seed * 1.7
    n = 18
    t = np.linspace(0, 1, n)
    sway = (math.sin(u * 7.3 + ph) * 0.18 + math.sin(u * 13.1 + ph * 2) * 0.08) * h
    hh = h * (1 + 0.12 * math.sin(u * 9.7 + ph) + 0.06 * math.sin(u * 21.0 + ph))
    wid = w * (1 - t) ** 0.85 * (0.75 + 0.6 * np.sin(np.pi * np.minimum(1, t * 1.6)))
    cx = x + sway * t ** 1.8 + tilt * hh * t
    cy = y - hh * t
    L = np.stack([cx - wid * s, cy * 1.0], 1)
    R = np.stack([cx + wid * s, cy], 1)
    L[:, 1] = y - (y - L[:, 1]) * s
    R[:, 1] = L[:, 1]
    L[:, 0] = x + (L[:, 0] - x) * 1.0
    P = np.vstack([L, R[::-1]])
    P[:, 0] = x + (P[:, 0] - x) * s if s != 1 else P[:, 0]
    return P


def flame(u, x, y, s=1.0, layer=50, size=1.0, light=0.75, glow_r=None, seed=0, tongues=3):
    """dynamic items for a fire at (x, y) (base of the flames), time u. Red-ink tongues over an ochre FIRE
    wash and a GLOW light (lifts the night; glow_r = light radius, default 150*s*size). For hearths use
    size 1.4-2 and tongues 5."""
    out = []
    S = s * size
    gr = glow_r if glow_r is not None else 150 * S
    out.append(('w', ellpoly(x, y - 18 * S, gr, gr * 0.9, 28), GLOW, light, layer))
    out.append(('w', ellpoly(x, y - 22 * S, 30 * S, 40 * S, 24), FIRE, 0.28, layer))
    out.append(('w', ellpoly(x, y - 16 * S, 16 * S, 24 * S, 20), FIRE, 0.45, layer))
    order = sorted(range(tongues), key=lambda k: -abs(k - (tongues - 1) / 2))
    for k in order:
        c = k - (tongues - 1) / 2
        dx = c * 7.0 * S
        main = abs(c) < 0.6
        h = (52 if main else 30 + 4 * (k % 2)) * S
        P = _flame_poly(u, x + dx, y, 1.0, h=h, w=(8.0 if main else 5.0) * S, seed=seed * 5 + k, tilt=0.12 * c)
        out.append(('q', P, 0.9 if main else 0.75, layer + 1))
        out.append(('r', np.vstack([P, P[:1]]), 1.3 * max(0.6, S ** 0.5), 1.0, layer + 1))
        if main:
            Q = _flame_poly(u, x + dx, y + 2 * S, 1.0, h=h * 0.5, w=3.6 * S, seed=seed * 5 + k + 11)
            out.append(('w', Q, (250, 222, 160), 0.9, layer + 2))
            out.append(('f', Q, 0.55, layer + 2))
    return out


def torch(u, x, y, s=1.0, layer=50, tilt=0.0, light=0.8, glow_r=None, flame_only=False, seed=0):
    """a hand torch standing alone (the flame at the top of a short shaft) as dynamic items at time u; (x, y) is
    the hand / grip point. For a figure's torches use torch_flames(u, fig, ...) instead (flame on its anchor)."""
    out = []
    if not flame_only:
        G = Fig()
        G.anchors = {}
        _torch_shaft(G, (0, 0), tilt, lo=0)
        sk = Sketch(seed + 3)
        sk.on(layer)
        place(sk, G, x, y, s, 1)
        out += at_time(sk.items, 1e9)
        top = _map(np.array(G.anchors['torch_n']), x, y, s, 1)
    else:
        top = np.array([x, y])
    out += flame(u, top[0], top[1] + 2 * s, s, layer + 2, size=1.0, light=light, glow_r=glow_r, seed=seed)
    return out


def torch_flames(u, fig, x, y, s=1.0, f=1, layer=50, light=0.8, glow_r=None, seed=0):
    """flames on all torches a placed figure holds (anchors torch_n / torch_f). layer = the figure's base layer;
    the near flame goes in front of the figure, the far one just behind its head."""
    out = []
    A = getattr(fig, 'anchors', {})
    for k, name in enumerate(('torch_n', 'torch_f')):
        if name not in A:
            continue
        p = _map(np.array(A[name]), x, y, s, f)
        L = layer + (8 if name == 'torch_n' else 1)
        out += flame(u, p[0], p[1] + 3 * s, s, L, size=1.0, light=light, glow_r=glow_r, seed=seed + k)
    return out


# ======================================================================= pomegranate, seed
def _pomegranate_shape(cx, cy, r):
    """outline of a whole pomegranate with its crown (calyx) on top, centre (cx, cy), radius r"""
    P = []
    for t in np.linspace(0, TAU, 40, endpoint=False):
        rr = r * (1 + 0.04 * math.cos(3 * t))
        P.append((cx + rr * math.cos(t), cy + rr * 0.94 * math.sin(t)))
    body = smooth(*P, P[0])
    return body


def _aril(x, y, r, ang=0.0):
    """one pomegranate aril: a faceted, slightly pointed drop (polygon)"""
    P = np.array([(r * 1.25, 0), (r * 0.6, -r * 0.9), (-r * 0.5, -r * 0.95), (-r * 1.05, -r * 0.2), (-r * 0.8, r * 0.75),
                  (r * 0.3, r * 0.95)])
    P = smooth(*P, P[0])
    return _tf(P, (x, y), ang)


def pomegranate(sk, x, y, r=60, cut=False, seeds=True, s=1.0, f=1, layer=None, seed=0):
    """a pomegranate in ink: whole (crown on top, terracotta wash) or cut in half (cut=True): the rind, the pale
    pith walls and the seeds (accent red) packed in chambers. (x, y) = centre, r = radius."""
    if layer is not None:
        sk.on(layer)
    r = r * s
    rng = np.random.default_rng(seed + 9)
    L0 = sk.layer
    body = _pomegranate_shape(x, y, r)
    # crown (calyx): a short neck and five pointed sepals
    cx_, cy_ = x + r * 0.1 * f, y - r * 0.92
    crown = smooth((cx_ - r * 0.22, cy_ + r * 0.08), (cx_ - r * 0.2, cy_ - r * 0.16), (cx_ - r * 0.32, cy_ - r * 0.34),
                   (cx_ - r * 0.12, cy_ - r * 0.22), (cx_ - r * 0.04, cy_ - r * 0.40), (cx_ + r * 0.06, cy_ - r * 0.22),
                   (cx_ + r * 0.24, cy_ - r * 0.36), (cx_ + r * 0.20, cy_ - r * 0.14), (cx_ + r * 0.24, cy_ + r * 0.08))
    sk.occ(np.vstack([body]))
    sk.occ(np.vstack([crown, crown[:1]]))
    if not cut:
        sk.add(body, w=max(2.0, r * 0.045))
        sk.add(crown, w=max(1.6, r * 0.035))
        sk.wash(body, TERRA, 0.55)
        sk.wash(np.vstack([crown, crown[:1]]), TERRA, 0.5)
        sk.wash(ellpoly(x - r * 0.35 * f, y - r * 0.3, r * 0.3, r * 0.22), (250, 240, 220), 0.35)   # soft highlight
        sk.add(arc(x, y, r * 0.7, r * 0.8, 200 if f > 0 else -20, 250 if f > 0 else 30), w=max(1.2, r * 0.02), a=0.35)
        return
    # cut face: rind ring, pith, chambers of seeds
    sk.add(body, w=max(2.0, r * 0.045))
    sk.add(crown, w=max(1.6, r * 0.035))
    sk.wash(np.vstack([crown, crown[:1]]), TERRA, 0.5)
    inner = _resample(body, 3)
    c = np.array([x, y])
    inner = c + (inner - c) * 0.88
    sk.add(np.vstack([inner, inner[:1]]), w=max(1.3, r * 0.022), a=0.85)
    sk.wash(np.vstack([body, inner[::-1]]), TERRA, 0.6)
    sk.wash(inner, CREAMW, 0.55)
    # pith walls (membranes) radiating, chambers between them
    walls = 6
    angs = [i * TAU / walls + 0.3 for i in range(walls)]
    for a in angs:
        P = smooth(tuple(c + r * 0.12 * np.array([math.cos(a), math.sin(a)])),
                   tuple(c + r * 0.5 * np.array([math.cos(a + 0.12), math.sin(a + 0.12)])),
                   tuple(c + r * 0.86 * np.array([math.cos(a), math.sin(a)])))
        sk.add(P, w=max(1.0, r * 0.018), a=0.55)
    if not seeds:
        return
    ar = r * 0.085
    t0 = sk.t
    pts = []
    for ring in range(5):
        rad = r * (0.22 + ring * 0.15)
        if rad > r * 0.8:
            break
        n = int(TAU * rad / (ar * 2.35))
        for i in range(n):
            a = i * TAU / n + ring * 0.37 + rng.uniform(-0.05, 0.05)
            # skip the membrane lines
            if min(abs(((a - b + math.pi) % TAU) - math.pi) for b in angs) < 0.09:
                continue
            p = c + rad * np.array([math.cos(a), math.sin(a)]) + rng.normal(0, ar * 0.12, 2)
            pts.append((p, a))
    for i, (p, a) in enumerate(pts):
        sk.items.append(('q', _aril(p[0], p[1], ar * rng.uniform(0.85, 1.05), a + rng.uniform(-0.4, 0.4)), 1.0,
                         sk.layer, t0 + 0.6 + i * 0.012, 0.3))
    for i, (p, a) in enumerate(pts[::3]):
        q = p + ar * 0.3 * np.array([-1, -1])
        sk.items.append(('w', ellpoly(q[0], q[1], ar * 0.3, ar * 0.25, 8), (250, 240, 225), 0.0, sk.layer + 1, 0, 0.1))
    sk.t = t0 + 0.6 + len(pts) * 0.012


def seed(sk, x, y, s=1.0, ang=-0.3, ghost=False, layer=None):
    """one pomegranate aril (about 9 px across at s=1) in the accent red with an ink edge and a small highlight.
    ghost=True draws only a pale ink outline (the five seeds that fade in part 1)."""
    if layer is not None:
        sk.on(layer)
    r = 4.6 * s
    P = _aril(x, y, r, ang)
    if ghost:
        sk.add(np.vstack([P, P[:1]]), w=max(1.0, 1.2 * s ** 0.5), a=0.35)
        return
    sk.redfill(P)
    sk.add(np.vstack([P, P[:1]]), w=max(1.0, 1.1 * s ** 0.5), a=0.7)
    hp = _tf(np.array([(r * 0.2, -r * 0.45)]), (x, y), ang)[0]
    sk.wash(ellpoly(hp[0], hp[1], r * 0.3, r * 0.22, 8), (250, 240, 225), 0.5)


# ======================================================================= the big hand (busts, close-ups)
# Local frame: wrist at (0, 0), the hand along +x, palm side toward +y, seen from the thumb side.
# L = hand length (wrist to the middle fingertip). Finger curls are per-joint angles (radians, toward the palm).
_FING = [  # name, length, knuckle offset (x, y), width, fan angle
    ('little', 0.35, (0.41, 0.035), 0.076, 0.08),
    ('ring', 0.44, (0.445, 0.015), 0.088, 0.05),
    ('middle', 0.49, (0.46, 0.00), 0.094, 0.02),
    ('index', 0.44, (0.455, -0.025), 0.094, -0.02),
]
HAND_POSES = {
    #            curls per finger (little, ring, middle, index) as (base, mid, tip); thumb (angle, curl, reach)
    'open':     (((0.10, 0.08, 0.05),) * 4, (0.42, 0.10, 1.0)),
    'relaxed':  (((0.30, 0.30, 0.20), (0.24, 0.26, 0.16), (0.18, 0.22, 0.14), (0.12, 0.18, 0.10)), (0.40, 0.25, 0.95)),
    'cup':      (((0.55, 0.50, 0.30), (0.48, 0.46, 0.28), (0.42, 0.42, 0.26), (0.36, 0.38, 0.22)), (0.30, 0.30, 0.95)),
    'palm_up':  (((0.20, 0.22, 0.18), (0.16, 0.18, 0.14), (0.12, 0.16, 0.12), (0.10, 0.12, 0.10)), (0.55, 0.15, 0.95)),
    'fist':     (((1.30, 1.45, 0.50), (1.25, 1.45, 0.50), (1.20, 1.42, 0.50), (1.15, 1.40, 0.50)), (0.0, 0.55, 0.85)),
    'half':     (((0.85, 0.85, 0.60), (0.78, 0.80, 0.55), (0.70, 0.75, 0.50), (0.62, 0.70, 0.45)), (0.20, 0.40, 0.9)),
    'point':    (((1.30, 1.45, 0.50), (1.25, 1.45, 0.50), (1.20, 1.42, 0.50), (0.02, 0.02, 0.02)), (0.0, 0.60, 0.85)),
    'grasp':    (((1.10, 1.10, 0.80), (1.05, 1.10, 0.80), (1.00, 1.05, 0.75), (0.95, 1.00, 0.70)), (0.10, 0.45, 0.9)),
}


def _big_hand(F, wrist, ang, L=150.0, pose='open', flip=1, lo=6, skin=SKIN, w=None, g='ground', nails=True, wash=0.4):
    """a carefully drawn hand (wrist at `wrist`, pointing along ang); flip=-1 mirrors it (palm side up when the
    hand points right). pose: open | relaxed | cup | palm_up | fist | half | point | grasp. Returns a dict of
    local points: 'palm' (centre of the palm surface), 'tip_index', 'tip_middle', 'thumb_tip'."""
    w = w or max(1.6, L * 0.02)
    curls, (ta, tc, tr) = HAND_POSES[pose]
    fy = 1 if flip > 0 else -1
    def T(P):
        P = np.asarray(P, float) * np.array([1.0, fy])
        return _tf(P, wrist, ang, L)
    out = {}
    # palm (back of the hand on top, the fleshy heel below)
    palm = smooth((0.0, -0.10), (0.12, -0.115), (0.30, -0.10), (0.46, -0.07), (0.49, 0.02), (0.44, 0.10), (0.28, 0.135),
                  (0.12, 0.13), (0.0, 0.10))
    Pp = T(palm)
    F.occ(np.vstack([Pp, Pp[:1]]), g=g, lo=lo)
    F.wash(Pp, skin, wash, g=g, lo=lo)
    F.s(T(smooth((0.0, -0.10), (0.12, -0.115), (0.30, -0.10), (0.46, -0.07))), w=w, g=g, lo=lo)
    F.s(T(smooth((0.44, 0.10), (0.28, 0.135), (0.12, 0.13), (0.0, 0.10))), w=w, g=g, lo=lo)
    out['palm'] = T(np.array([[0.36, 0.09]]))[0]
    for i, (name, fl, (kx, ky), fw, fan) in enumerate(_FING):
        c = curls[i]
        seglen = [fl * 0.46, fl * 0.30, fl * 0.24]
        a = fan
        p = np.array([kx, ky])
        pts = [tuple(p - np.array([0.05, 0]))]
        for j in range(3):
            a += c[j]
            p = p + seglen[j] * np.array([math.cos(a), math.sin(a)])
            pts.append(tuple(p))
        A, B, O = _limb_outline(pts, [fw * 1.05, fw, fw * 0.92, fw * 0.8], step=0.01)
        tipd = np.array(pts[-1]) - np.array(pts[-2])
        tipd = tipd / max(1e-9, np.hypot(*tipd))
        tip = smooth(tuple(A[-1]), tuple(np.array(pts[-1]) + tipd * fw * 0.45), tuple(B[-1]))
        Q = np.vstack([A, tip, B[::-1]])
        lo_f = lo + 1 + i
        F.occ(T(Q), g=g, lo=lo_f)
        F.wash(T(Q), skin, wash * (0.9 + 0.03 * i), g=g, lo=lo_f)
        F.s(T(np.vstack([A[2:], tip, B[::-1][:-2]])), w=w * 0.9, g=g, lo=lo_f)
        # joint creases
        for j in (1, 2):
            k = int(np.argmin(np.hypot(*(np.array(pts[j]) - (A + B) / 2).T)))
            k = min(k, len(A) - 1)
            m = (A[k] + B[k]) / 2
            F.s(T(smooth(tuple(A[k] * 0.7 + m * 0.3), tuple(m + tipd * 0.004), tuple(A[k] * 0.25 + m * 0.75))),
                w=w * 0.5, a=0.6, g=g, lo=lo_f)
        if nails and L > 80 and c[2] < 0.9:
            n0 = np.array(pts[-1]) - tipd * fw * 0.55
            nn = np.array([-tipd[1], tipd[0]])
            F.s(T(smooth(tuple(n0 - nn * fw * 0.32), tuple(n0 + tipd * fw * 0.38 - nn * fw * 0.36),
                         tuple(n0 + tipd * fw * 0.62 - nn * fw * 0.05))), w=w * 0.5, a=0.6, g=g, lo=lo_f)
        out['tip_' + name] = T(np.array([pts[-1]]))[0]
    # knuckle bumps on the back of the hand
    F.s(T(smooth((0.40, -0.085), (0.43, -0.10), (0.47, -0.08))), w=w * 0.6, a=0.6, g=g, lo=lo + 4)
    # thumb: metacarpal from the wrist side, two phalanges, nearest to the viewer
    base = np.array([0.07, -0.02])
    a = ta * 0.55
    p1 = base + 0.20 * tr * np.array([math.cos(a), math.sin(a)])
    a += tc
    p2 = p1 + 0.17 * tr * np.array([math.cos(a), math.sin(a)])
    a += tc * 0.8
    p3 = p2 + 0.13 * tr * np.array([math.cos(a), math.sin(a)])
    A, B, O = _limb_outline([tuple(base), tuple(p1), tuple(p2), tuple(p3)], [0.15, 0.115, 0.10, 0.085], step=0.01)
    td = (p3 - p2) / max(1e-9, np.hypot(*(p3 - p2)))
    tip = smooth(tuple(A[-1]), tuple(p3 + td * 0.04), tuple(B[-1]))
    Q = np.vstack([A, tip, B[::-1]])
    F.occ(T(Q), g=g, lo=lo + 6)
    F.wash(T(Q), skin, wash, g=g, lo=lo + 6)
    F.s(T(np.vstack([A[3:], tip, B[::-1][:-1]])), w=w * 0.9, g=g, lo=lo + 6)
    k = int(len(A) * 0.62)
    F.s(T(smooth(tuple(A[k]), tuple((A[k] + B[k]) / 2))), w=w * 0.5, a=0.6, g=g, lo=lo + 6)
    if nails and L > 80:
        n0 = p3 - td * 0.05
        nn = np.array([-td[1], td[0]])
        F.s(T(smooth(tuple(n0 - nn * 0.03), tuple(n0 + td * 0.035 - nn * 0.035), tuple(n0 + td * 0.06))), w=w * 0.5, a=0.6,
            g=g, lo=lo + 6)
    out['thumb_tip'] = T(np.array([p3]))[0]
    return out


def big_hand(sk, x, y, s=1.0, pose='open', ang=0.0, f=1, flip=1, L=420.0, seed=False, fruit=False, sleeve=None,
             layer=None, skin=SKIN):
    """a close-up hand drawn into a Sketch (shots 10, 34, 41, 54): wrist at (x, y), pointing along ang (radians;
    0 = toward +x, f=-1 mirrors), L = hand length at s=1. pose as _big_hand, plus:
      seed=True   one red pomegranate seed resting in the palm (use pose 'palm_up' or 'open', flip=-1 = palm up)
      fruit=True  a pomegranate held in the hand (use pose 'cup' or 'grasp', flip=-1)
      sleeve      None | 'chiton' | 'dark' (a sleeve or cloak edge over the forearm, for Hades use 'dark')
    Returns the frame point of the palm (where a seed sits)."""
    if layer is not None:
        sk.on(layer)
    G = Fig()
    G.anchors = {}
    Ls = L
    # forearm coming in from behind the wrist
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([-d[1], d[0]])
    fa0 = -d * Ls * 0.75
    fw = 0.24 * Ls
    fy_ = -1 if flip < 0 else 1
    e1 = smooth(tuple(fa0 + n * fw * 0.6), tuple(-d * Ls * 0.35 + n * fw * 0.52), tuple(d * Ls * 0.04 + n * Ls * 0.105 * fy_ * -1 * -1))
    top_w = n * Ls * (0.10 if fy_ > 0 else 0.10)
    e1 = smooth(tuple(fa0 + n * fw * 0.62), tuple(-d * Ls * 0.38 + n * fw * 0.54), tuple(-d * Ls * 0.1 + n * Ls * 0.112),
                tuple(d * Ls * 0.03 + n * Ls * 0.104))
    e2 = smooth(tuple(fa0 - n * fw * 0.64), tuple(-d * Ls * 0.38 - n * fw * 0.5), tuple(-d * Ls * 0.1 - n * Ls * 0.108),
                tuple(d * Ls * 0.03 - n * Ls * 0.104))
    arm = np.vstack([e1, e2[::-1]])
    G.occ(arm, g='ground', lo=0)
    G.s(e1, w=max(1.6, Ls * 0.02), g='ground', lo=0)
    G.s(e2, w=max(1.6, Ls * 0.02), g='ground', lo=0)

    G.wash(arm, skin, 0.4, g='ground', lo=0)
    if sleeve:
        col = DARK if sleeve == 'dark' else LINEN
        sl = np.array([fa0 * 1.05 + n * fw * 0.9, -d * Ls * 0.42 + n * fw * 0.82, -d * Ls * 0.5 - n * fw * 0.9,
                       fa0 * 1.05 - n * fw * 0.95])
        sl = smooth(*[tuple(p) for p in sl])
        G.occ(np.vstack([sl, sl[:1]]), g='ground', lo=1)
        G.s(sl, w=max(1.8, Ls * 0.022), g='ground', lo=1)
        G.wash(sl, col, 0.6 if sleeve == 'dark' else 0.45, g='ground', lo=1)
        for k in range(3):
            G.s(smooth(tuple(-d * Ls * (0.48 + 0.08 * k) + n * fw * (0.7 - 0.5 * k)), tuple(fa0 * 0.95 + n * fw * (0.4 - 0.4 * k))),
                w=max(1.0, Ls * 0.01), a=0.5, g='ground', lo=1)
    P = _big_hand(G, (0, 0), ang, Ls, pose, flip=flip, lo=2, skin=skin)
    place(sk, G, x, y, s, f)
    palm = _map(P['palm'], x, y, s, f)
    if seed:
        q = P['palm'] + (np.array([0, -1]) if flip < 0 else np.array([0, 1])) * Ls * 0.015
        sp_ = _map(q, x, y, s, f)
        sk.items.append(('q', _aril(sp_[0], sp_[1], Ls * 0.04 * s, -0.4), 1.0, sk.layer + 9, sk.t, 0.5))
        sk.items.append(('s', np.vstack([_aril(sp_[0], sp_[1], Ls * 0.04 * s, -0.4)] * 1)[:: 1], max(1.2, Ls * 0.006 * s),
                         0.7, sk.layer + 9, sk.t, 0.5))
        hp = sp_ + np.array([-Ls * 0.012, -Ls * 0.018]) * s
        sk.items.append(('w', ellpoly(hp[0], hp[1], Ls * 0.012 * s, Ls * 0.009 * s, 8), (250, 240, 225), 0.6, sk.layer + 9, sk.t, 0.5))
    if fruit:
        c = _map(P['palm'] + np.array([0.0, -0.20 if flip < 0 else 0.2]) * Ls * np.array([1, 1]), x, y, s, f)
        L0 = sk.layer
        sk.on(L0 + 5)
        pomegranate(sk, c[0], c[1] - Ls * 0.05 * s, r=Ls * 0.2 * s, f=f)
        sk.on(L0)
    return tuple(palm)


# ======================================================================= busts (head and shoulders, ~650 px at s=1)
BUST_R = 112.0                 # half head height (crown to chin) at s=1
BUST_HC = np.array([46.0, -440.0])

WHO = {
    'demeter':   dict(kind='old', hair='veiled', hair_col=HAIRG, veil='long', veil_col=UMBERW, crown='wheat',
                      dress='chiton', col=OCHRE, col2=UMBERW, mantle=True),
    'nurse':     dict(kind='old', hair='veiled', hair_col=HAIRG, veil='hood', veil_col=(150, 128, 102), dress='cloak',
                      col=LINEN, col2=(150, 128, 102)),
    'persephone': dict(kind='woman', hair='bun', hair_col=(132, 92, 62), dress='chiton', col=(232, 204, 164), ribbon=TERRA),
    'hades':     dict(kind='man', hair='man', hair_col=HAIRD, beard='dark', dress='heavy', col=(108, 90, 78), col2=DARK,
                      mantle=True),
    'zeus':      dict(kind='man', hair='curls', hair_col=(120, 104, 86), beard='curly', dress='bare', col=LINEN, col2=WINE,
                      crown='fillet', mantle=True),
    'helios':    dict(kind='youth', hair='curls', hair_col=(150, 108, 64), dress='chiton', col=(236, 220, 186), col2=OCHRE,
                      crown='radiate', mantle=True),
    'hecate':    dict(kind='woman', hair='veiled', hair_col=HAIRD, veil='short', veil_col=STONE, dress='chiton', col=SAGE),
    'metaneira': dict(kind='woman', hair='veiled', hair_col=HAIRD, veil='short', veil_col=WINE, dress='chiton', col=LINEN,
                      col2=WINE, mantle=True),
    'rhea':      dict(kind='old', hair='veiled', hair_col=HAIRG, veil='long', veil_col=OLIVE, crown='polos', dress='chiton',
                      col=LINEN, col2=OLIVE, mantle=True),
    'initiate':  dict(kind='woman', hair='bun', hair_col=(110, 80, 60), dress='chiton', col=(214, 186, 140), crown='myrtle',
                      col2=TERRA, mantle=True),
    'iambe':     dict(kind='woman', hair='sakkos', hair_col=HAIRB, dress='chiton', col=(206, 170, 128), ribbon=TERRA),
}


def _bust_profile_head(F, hc, r, hf, kind, expr, skin, lo=2, eye_dir=0.0):
    """a detailed profile head for busts (line weights for a ~650 px bust)"""
    cx, cy = hc
    lw = r * 0.032
    prof = {'woman': PROFILE_F, 'youth': PROFILE_F, 'old': PROFILE_O, 'man': PROFILE_M}[kind]
    H = lambda u, v: (cx + hf * u * r, cy + v * r)
    rx = r * 0.84
    back = arc(cx, cy, rx, r, 290, 106, 40)
    if hf < 0:
        back[:, 0] = 2 * cx - back[:, 0]
    front = smooth(*[H(u, v) for (u, v) in prof])
    g = 'ground'
    bw = arc(cx, cy, rx + 1.5, r + 1.5, 290, 70, 40)
    if hf < 0:
        bw[:, 0] = 2 * cx - bw[:, 0]
    F.occ(np.vstack([bw, front[::-1]]), g=g, lo=lo)
    F.s(front, w=lw, g=g, lo=lo)
    F.s(back, w=lw, g=g, lo=lo)
    F.wash(np.vstack([bw, front[::-1]]), skin, 0.38, g=g, lo=lo)
    F.wash(smooth(*[H(u, v) for (u, v) in [(0.0, 0.2), (0.4, 0.3), (0.58, 0.55), (0.46, 0.8), (0.1, 0.7), (0.0, 0.2)]]), SKIN3,
           0.10, g=g, lo=lo)
    F.wash(smooth(*[H(u, v) for (u, v) in [(0.55, -0.15), (0.78, -0.13), (0.8, -0.02), (0.58, 0.0), (0.55, -0.15)]]), SKIN3,
           0.10, g=g, lo=lo)
    # ear (often under the hair)
    F.s(smooth(H(0.06, -0.10), H(-0.06, -0.14), H(-0.16, -0.04), H(-0.14, 0.16), H(-0.04, 0.29), H(0.06, 0.27)),
        w=lw * 0.85, g=g, lo=lo)
    F.s(smooth(H(0.0, -0.05), H(-0.08, 0.0), H(-0.07, 0.12), H(-0.01, 0.17)), w=lw * 0.55, a=0.75, g=g, lo=lo)
    # nostril wing and the line from the nose to the mouth
    F.s(smooth(H(0.92, 0.215), H(0.84, 0.225), H(0.82, 0.275), H(0.88, 0.31)), w=lw * 0.7, g=g, lo=lo)
    F.s(smooth(H(0.83, 0.33), H(0.80, 0.42), H(0.82, 0.47)), w=lw * 0.4, a=0.35, g=g, lo=lo)
    # jaw and neck shadow
    F.s(smooth(H(0.06, 0.48), H(0.22, 0.70), H(0.44, 0.84)), w=lw * 0.5, a=0.4, g=g, lo=lo)
    # ---- eye
    ex, ey = 0.70, -0.06
    lid = {'grief': 0.035, 'down': 0.05, 'closed': 0.0, 'smile': 0.015, 'fear': -0.035, 'stern': 0.025}.get(expr, 0.0)
    H0 = H
    H = lambda u, v: H0(ex + (u - ex) * 1.22, ey + (v - ey) * 1.22)     # the eye a little larger than life
    if expr in ('closed', 'down'):
        F.s(smooth(H(ex - 0.20, ey - 0.01), H(ex - 0.09, ey + 0.045), H(ex + 0.06, ey + 0.015)), w=lw * 1.0, g=g, lo=lo)
        for k in range(4):
            p = H(ex - 0.15 + 0.05 * k, ey + 0.04 + 0.005 * k)
            F.s(seg(p, (p[0] + hf * r * 0.01, p[1] + r * 0.03)), w=lw * 0.45, a=0.7, g=g, lo=lo)
        if expr == 'down':
            F.s(smooth(H(ex - 0.17, ey + 0.08), H(ex - 0.05, ey + 0.095), H(ex + 0.04, ey + 0.07)), w=lw * 0.45, a=0.5, g=g, lo=lo)
        F.s(smooth(H(ex - 0.20, ey - 0.08), H(ex - 0.08, ey - 0.09), H(ex + 0.03, ey - 0.05)), w=lw * 0.45, a=0.5, g=g, lo=lo)
    else:
        op = 0.08 + (0.035 if expr == 'fear' else 0.0)
        up = smooth(H(ex - 0.21, ey - 0.015 + lid), H(ex - 0.10, ey - op + lid), H(ex - 0.01, ey - op * 0.75 + lid),
                    H(ex + 0.065, ey - 0.005))
        low = smooth(H(ex - 0.16, ey + 0.045 - lid * 0.3), H(ex - 0.05, ey + 0.05 - lid * 0.4), H(ex + 0.065, ey - 0.005))
        F.s(up, w=lw * 1.05, g=g, lo=lo)
        F.s(low, w=lw * 0.55, a=0.85, g=g, lo=lo)
        # iris: a partial disc under the upper lid, a pupil, a highlight
        ix, iy = ex - 0.035 + 0.025 * eye_dir, ey - 0.005 + lid * 0.5
        icx, icy = H(ix, iy)
        rr = r * 0.06
        F.ink(ellpoly(icx, icy, rr * 0.55, rr, 16), g=g, lo=lo, a=0.9)
        F.wash(ellpoly(icx + hf * rr * 0.1, icy - rr * 0.35, rr * 0.25, rr * 0.25, 8), (250, 244, 230), 0.9, g=g, lo=lo + 1)
        # lid crease and lashes
        F.s(smooth(H(ex - 0.19, ey - 0.07 + lid), H(ex - 0.08, ey - op - 0.035 + lid), H(ex + 0.01, ey - op * 0.6 - 0.02)),
            w=lw * 0.45, a=0.55, g=g, lo=lo)
        for k in range(3):
            p = H(ex + 0.02 - 0.03 * k, ey - op * 0.8 + lid + 0.004 * k)
            F.s(seg(p, (p[0] + hf * r * 0.03, p[1] - r * 0.02)), w=lw * 0.4, a=0.7, g=g, lo=lo)
        if expr == 'smile':
            F.s(smooth(H(ex - 0.12, ey + 0.10), H(ex - 0.02, ey + 0.11)), w=lw * 0.4, a=0.45, g=g, lo=lo)
    # ---- brow
    H = H0
    by = -0.27
    if expr == 'grief':
        F.s(smooth(H(0.46, by + 0.05), H(0.62, by + 0.02), H(0.80, by - 0.04)), w=lw * 0.9, g=g, lo=lo)
        F.s(smooth(H(0.72, by - 0.11), H(0.76, by - 0.15)), w=lw * 0.45, a=0.5, g=g, lo=lo)
        F.s(smooth(H(0.70, by - 0.02), H(0.74, by - 0.05)), w=lw * 0.4, a=0.45, g=g, lo=lo)
    elif expr == 'fear':
        F.s(smooth(H(0.46, by - 0.01), H(0.63, by - 0.08), H(0.80, by - 0.07)), w=lw * 0.9, g=g, lo=lo)
        for k in range(2):
            F.s(smooth(H(0.5 + 0.1 * k, by - 0.16 - 0.04 * k), H(0.7, by - 0.18 - 0.04 * k)), w=lw * 0.35, a=0.4, g=g, lo=lo)
    elif expr == 'stern':
        F.s(smooth(H(0.46, by - 0.02), H(0.64, by + 0.0), H(0.82, by + 0.05)), w=lw * 1.0, g=g, lo=lo)
    else:
        F.s(smooth(H(0.46, by + 0.01), H(0.64, by - 0.025), H(0.80, by + 0.005)), w=lw * 0.85, g=g, lo=lo)
    # ---- mouth
    mx = 0.94
    if expr == 'smile':
        F.s(smooth(H(mx + 0.01, 0.48), H(mx - 0.08, 0.485), H(mx - 0.17, 0.445)), w=lw * 0.85, g=g, lo=lo)
        F.s(smooth(H(mx - 0.18, 0.43), H(mx - 0.20, 0.46)), w=lw * 0.5, a=0.6, g=g, lo=lo)
        F.s(smooth(H(0.62, 0.28), H(0.70, 0.38), H(0.74, 0.44)), w=lw * 0.45, a=0.4, g=g, lo=lo)
    elif expr in ('speak', 'fear'):
        o = 0.04 if expr == 'speak' else 0.06
        P = np.array([H(mx + 0.02, 0.475), H(mx - 0.06, 0.48), H(mx - 0.13, 0.49), H(mx - 0.06, 0.49 + o),
                      H(mx + 0.015, 0.49 + o)])
        F.ink(P, g=g, lo=lo, a=0.85)
    elif expr == 'grief':
        F.s(smooth(H(mx + 0.01, 0.48), H(mx - 0.08, 0.49), H(mx - 0.16, 0.52)), w=lw * 0.85, g=g, lo=lo)
    else:
        F.s(smooth(H(mx + 0.01, 0.48), H(mx - 0.08, 0.488), H(mx - 0.15, 0.483)), w=lw * 0.85, g=g, lo=lo)
    # lips: a faint warm wash on the lips
    F.wash(np.array([H(0.99, 0.42), H(0.93, 0.47), H(0.97, 0.54), H(0.88, 0.55), H(0.86, 0.45)]), TERRA, 0.22, g=g, lo=lo)
    if kind == 'old':
        F.s(smooth(H(0.82, 0.34), H(0.76, 0.46), H(0.75, 0.58)), w=lw * 0.45, a=0.45, g=g, lo=lo)
        F.s(smooth(H(0.50, 0.02), H(0.44, 0.07)), w=lw * 0.4, a=0.4, g=g, lo=lo)
        F.s(smooth(H(0.55, -0.50), H(0.70, -0.52)), w=lw * 0.35, a=0.35, g=g, lo=lo)
    return dict(c=(cx, cy), r=r, hf=hf, H=H)


def _bust_three_quarter_head(F, hc, r, kind, expr, skin, lo=2, eye_dir=0.0):
    """a three-quarter head turned toward +x (the far side to the right). Returns the hd dict (u, v in r units,
    H(u, v) maps like the profile head, hf=+1)."""
    cx, cy = hc
    lw = r * 0.032
    H = lambda u, v: (cx + u * r, cy + v * r)
    g = 'ground'
    male = kind == 'man'
    jaw = 0.06 if male else 0.0
    outline = smooth(H(0.30, -1.0), H(0.64, -0.80), H(0.76, -0.50), H(0.79, -0.22), H(0.78, 0.04), H(0.73, 0.34),
                     H(0.62, 0.62 + jaw * 0.5), H(0.47, 0.83 + jaw), H(0.31, 0.92 + jaw), H(0.15, 0.88 + jaw),
                     H(-0.10, 0.72 + jaw), H(-0.30, 0.52 + jaw * 0.5), H(-0.40, 0.30), H(-0.66, 0.40),
                     H(-0.80, 0.0), H(-0.78, -0.42), H(-0.54, -0.84), H(-0.10, -1.02), H(0.30, -1.0))
    F.occ(outline, g=g, lo=lo)
    F.wash(outline, skin, 0.38, g=g, lo=lo)
    # far contour (cheek and jaw) and near jaw line
    F.s(smooth(H(0.76, -0.50), H(0.80, -0.22), H(0.79, 0.04), H(0.73, 0.34), H(0.61, 0.62 + jaw * 0.5),
               H(0.47, 0.83 + jaw), H(0.31, 0.92 + jaw)), w=lw, g=g, lo=lo)
    F.s(smooth(H(0.32, 0.92 + jaw), H(0.14, 0.88 + jaw), H(-0.10, 0.72 + jaw), H(-0.30, 0.52 + jaw * 0.5), H(-0.40, 0.32)),
        w=lw, g=g, lo=lo)
    F.s(smooth(H(-0.66, 0.40), H(-0.80, 0.0), H(-0.78, -0.42), H(-0.54, -0.84), H(-0.10, -1.02), H(0.30, -1.0), H(0.64, -0.80),
               H(0.76, -0.50)), w=lw, g=g, lo=lo)
    # ear (near side)
    F.s(smooth(H(-0.40, -0.10), H(-0.50, -0.16), H(-0.60, -0.04), H(-0.58, 0.18), H(-0.48, 0.30), H(-0.40, 0.26)),
        w=lw * 0.85, g=g, lo=lo)
    F.s(smooth(H(-0.44, -0.04), H(-0.52, 0.02), H(-0.50, 0.14)), w=lw * 0.5, a=0.7, g=g, lo=lo)
    # shading: the near cheek plane, under the cheekbone
    F.wash(smooth(*[H(u, v) for (u, v) in [(-0.34, 0.06), (0.04, 0.22), (0.12, 0.5), (-0.1, 0.64), (-0.34, 0.44), (-0.34, 0.06)]]),
           SKIN3, 0.09, g=g, lo=lo)
    F.wash(smooth(*[H(u, v) for (u, v) in [(0.58, 0.2), (0.74, 0.24), (0.68, 0.54), (0.58, 0.48), (0.58, 0.2)]]), SKIN3, 0.08,
           g=g, lo=lo)
    # nose: bridge on the far side of the midline, tip, wing, base
    F.s(smooth(H(0.38, -0.18), H(0.42, -0.02), H(0.50, 0.16), H(0.56, 0.25), H(0.52, 0.31), H(0.46, 0.31)), w=lw * 0.9, g=g, lo=lo)
    F.s(smooth(H(0.34, 0.25), H(0.30, 0.30), H(0.34, 0.33), H(0.40, 0.32)), w=lw * 0.75, g=g, lo=lo)
    F.ink(ellpoly(*H(0.43, 0.31), r * 0.03, r * 0.014, 8), g=g, lo=lo, a=0.7)
    F.wash(np.array([H(0.38, -0.14), H(0.46, 0.1), H(0.5, 0.26), H(0.42, 0.28), H(0.36, 0.04)]), SKIN3, 0.2, g=g, lo=lo)
    # eyes
    lid = {'grief': 0.035, 'down': 0.05, 'smile': 0.015, 'fear': -0.035, 'stern': 0.025}.get(expr, 0.0)
    for (ex, ew, sc_) in ((0.06, 0.17, 1.0), (0.59, 0.10, 0.72)):
        ey = -0.06
        if expr in ('closed', 'down'):
            F.s(smooth(H(ex - ew, ey), H(ex, ey + 0.045), H(ex + ew, ey + 0.005)), w=lw * 0.95, g=g, lo=lo)
            for k in range(4):
                p = H(ex - ew * 0.6 + ew * 0.4 * k, ey + 0.04)
                F.s(seg(p, (p[0] + r * 0.006, p[1] + r * 0.03)), w=lw * 0.4, a=0.7, g=g, lo=lo)
            continue
        op = 0.075 * sc_ + (0.03 if expr == 'fear' else 0.0)
        up = smooth(H(ex - ew, ey + lid), H(ex - ew * 0.3, ey - op + lid), H(ex + ew * 0.5, ey - op * 0.8 + lid),
                    H(ex + ew, ey + 0.005))
        low = smooth(H(ex - ew * 0.85, ey + 0.01), H(ex, ey + 0.055 * sc_ - lid * 0.3), H(ex + ew, ey + 0.005))
        F.s(up, w=lw * 1.0, g=g, lo=lo)
        F.s(low, w=lw * 0.55, a=0.85, g=g, lo=lo)
        ixy = H(ex + 0.03 * eye_dir + 0.02, ey - 0.005 + lid * 0.5)
        rr = r * 0.05 * sc_
        F.ink(ellpoly(ixy[0], ixy[1], rr * 0.85, rr, 16), g=g, lo=lo, a=0.9)
        F.wash(ellpoly(ixy[0] + rr * 0.3, ixy[1] - rr * 0.35, rr * 0.28, rr * 0.28, 8), (250, 244, 230), 0.9, g=g, lo=lo + 1)
        F.s(smooth(H(ex - ew * 0.9, ey - 0.06 + lid), H(ex, ey - op - 0.04 + lid), H(ex + ew * 0.8, ey - op * 0.7 - 0.02)),
            w=lw * 0.42, a=0.5, g=g, lo=lo)
    # brows
    for (bx0, bx1, k_) in ((-0.16, 0.24, 1.0), (0.48, 0.80, 0.8)):
        if expr == 'grief':
            mid = 0.5 if bx0 < 0 else 0.5
            F.s(smooth(H(bx0, -0.25 if bx0 < 0 else -0.29), H((bx0 + bx1) / 2, -0.28), H(bx1, -0.31 if bx0 < 0 else -0.24)),
                w=lw * 0.85 * k_, g=g, lo=lo)
        elif expr == 'stern':
            F.s(smooth(H(bx0, -0.30), H((bx0 + bx1) / 2, -0.28), H(bx1, -0.24 if bx0 < 0 else -0.28)), w=lw * 0.95 * k_, g=g, lo=lo)
        elif expr == 'fear':
            F.s(smooth(H(bx0, -0.30), H((bx0 + bx1) / 2, -0.36), H(bx1, -0.33)), w=lw * 0.85 * k_, g=g, lo=lo)
        else:
            F.s(smooth(H(bx0, -0.26), H((bx0 + bx1) / 2, -0.30), H(bx1, -0.27)), w=lw * 0.8 * k_, g=g, lo=lo)
    # mouth
    my = 0.52
    if expr in ('speak', 'fear'):
        o = 0.045 if expr == 'speak' else 0.07
        P = smooth(H(0.20, my), H(0.38, my - 0.02), H(0.56, my - 0.005), H(0.40, my + o), H(0.20, my))
        F.ink(P, g=g, lo=lo, a=0.85)
    elif expr == 'smile':
        F.s(smooth(H(0.16, my - 0.04), H(0.30, my + 0.005), H(0.44, my + 0.01), H(0.58, my - 0.03)), w=lw * 0.85, g=g, lo=lo)
    elif expr == 'grief':
        F.s(smooth(H(0.18, my + 0.03), H(0.30, my), H(0.44, my + 0.0), H(0.58, my + 0.03)), w=lw * 0.85, g=g, lo=lo)
    else:
        F.s(smooth(H(0.18, my + 0.005), H(0.30, my - 0.012), H(0.40, my + 0.004), H(0.48, my - 0.01), H(0.58, my + 0.005)),
            w=lw * 0.85, g=g, lo=lo)
    F.s(smooth(H(0.28, my + 0.08), H(0.40, my + 0.09), H(0.50, my + 0.075)), w=lw * 0.45, a=0.5, g=g, lo=lo)   # lower lip
    F.wash(smooth(H(0.20, my), H(0.38, my - 0.04), H(0.56, my), H(0.40, my + 0.09), H(0.20, my)), TERRA, 0.22, g=g, lo=lo)
    F.s(smooth(H(0.32, my + 0.24), H(0.38, my + 0.27), H(0.44, my + 0.24)), w=lw * 0.45, a=0.45, g=g, lo=lo)   # chin
    return dict(c=(cx, cy), r=r, hf=1, H=H, tq=True)


def _bust_hair(F, hd, style, col, lo=3, ribbon=OCHRE, tq=False):
    """hair at bust scale: the figure-scale hair builder with a lighter line, plus many strands"""
    r = hd['r']
    lw = r * 0.034
    H = hd['H']
    if tq:
        # three-quarter: hair parted from the brow, drawn back over the near temple to a knot behind
        cap = smooth(H(0.80, -0.42), H(0.74, -0.80), H(0.40, -1.08), H(-0.10, -1.14), H(-0.58, -1.0), H(-0.88, -0.62),
                     H(-0.94, -0.12), H(-0.80, 0.34), H(-0.62, 0.44))
        inner = smooth(H(-0.62, 0.44), H(-0.50, 0.10), H(-0.46, -0.20), H(-0.30, -0.50), H(0.02, -0.64), H(0.36, -0.66),
                       H(0.62, -0.60), H(0.80, -0.42))
        mass = np.vstack([cap, inner[1:]])
        F.occ(mass, g='ground', lo=lo)
        F.s(cap, w=lw, g='ground', lo=lo)
        F.s(inner, w=lw * 0.8, g='ground', lo=lo)
        F.wash(mass, col, 0.62, g='ground', lo=lo)
        _flow(F, inner[::-1], cap, 12, g='ground', lo=lo, w=lw * 0.36, a=0.55, trim=0.12, seed=5, wav=r * 0.012)
        if style in ('bun', 'sakkos', 'veiled'):
            kc = H(-0.96, -0.40)
            if style == 'bun':
                F.occ(ellpoly(kc[0], kc[1], r * 0.32, r * 0.28, 24), g='ground', lo=lo)
                F.s(ell(kc[0], kc[1], r * 0.32, r * 0.28), w=lw, g='ground', lo=lo)
                F.wash(ellpoly(kc[0], kc[1], r * 0.32, r * 0.28, 24), col, 0.66, g='ground', lo=lo)
                F.s(arc(kc[0], kc[1], r * 0.2, r * 0.16, 200, 560, 30), w=lw * 0.45, a=0.6, g='ground', lo=lo)
                band = smooth(H(0.60, -0.84), H(0.1, -1.10), H(-0.50, -1.00), H(-0.80, -0.62))
                F.s(band, w=lw * 0.9, g='ground', lo=lo)
                F.s(band + np.array([0, r * 0.07]), w=lw * 0.6, a=0.8, g='ground', lo=lo)
                F.wash(np.vstack([band, (band + np.array([0, r * 0.07]))[::-1]]), ribbon, 0.75, g='ground', lo=lo)
        return
    _hair(F, hd, style, col=col, lo=lo, g='ground', lw=lw, ribbon=ribbon)
    # extra fine strands at bust scale
    if style in ('bun', 'veiled', 'long', 'sakkos'):
        for k in range(6):
            t = k / 5
            F.s(smooth(H(0.52 - 0.2 * t, -0.66 + 0.1 * t), H(0.1 - 0.26 * t, -0.92 + 0.2 * t), H(-0.34 - 0.2 * t, -0.86 + 0.3 * t),
                       H(-0.74 - 0.06 * t, -0.48 + 0.4 * t)), w=lw * 0.35, a=0.42, g='ground', lo=lo)
    if style in ('man',):
        for k in range(6):
            t = k / 5
            F.s(smooth(H(0.5 - 0.3 * t, -0.74 + 0.1 * t), H(-0.1 - 0.3 * t, -0.94 + 0.3 * t), H(-0.7 - 0.1 * t, -0.3 + 0.5 * t)),
                w=lw * 0.35, a=0.45, g='ground', lo=lo)


def bust(who='persephone', expr='calm', angle='profile', crown=False, gesture=None, eye_dir=0.0, veil=None, seed=7):
    """head and shoulders for push-ins, about 650 px tall at s=1, bottom edge at y=0, facing +x.
    who: demeter | nurse | persephone | hades | zeus | helios | hecate | metaneira | rhea | initiate | iambe
    expr: calm | grief | smile | speak | fear | stern | down | closed
    angle: profile | three_quarter (face turned toward the viewer, looking to +x)
    crown: True gives Persephone the diadem (other figures wear their own attributes)
    gesture: None | tear_veil (Demeter) | hand_ear | hand_eyes (Hecate) | finger_lips (initiate) |
             point_up (Helios) | hand_chin (thoughtful) — a hand and forearm drawn in front
    veil: override (None keeps the character's own; False removes it).
    Anchors: 'head', 'eye', 'mouth', 'chin', 'hand' (if a gesture)."""
    W_ = dict(WHO[who])
    F = Fig()
    F.anchors = {}
    r = BUST_R
    hc = BUST_HC.copy()
    tq = angle == 'three_quarter'
    skin = SKIN
    male = W_['kind'] == 'man'
    col, col2 = W_.get('col', LINEN), W_.get('col2', UMBERW)
    vstyle = W_.get('veil') if veil is None else (veil or None)
    if gesture == 'tear_veil':
        vstyle = None
    g = 'ground'
    # ------------------------------------------------ shoulders and chest (lo 0..2)
    lw = 3.6
    if tq:
        _bust_body_tq(F, hc, r, W_, skin, col, col2)
    else:
        gx = 1.12 if male else 1.0
        neck_f = smooth((hc[0] + 0.40 * r, hc[1] + 0.80 * r), (hc[0] + 0.44 * r, hc[1] + 1.25 * r), (hc[0] + 0.50 * r, -262))
        neck_b = smooth((hc[0] - 0.62 * r, hc[1] + 0.50 * r), (hc[0] - 0.66 * r, hc[1] + 1.0 * r), (hc[0] - 0.92 * r, -300))
        if tq:
            neck_f = smooth((hc[0] + 0.40 * r, hc[1] + 0.86 * r), (hc[0] + 0.44 * r, hc[1] + 1.3 * r), (hc[0] + 0.56 * r, -262))
            neck_b = smooth((hc[0] - 0.36 * r, hc[1] + 0.58 * r), (hc[0] - 0.42 * r, hc[1] + 1.0 * r), (hc[0] - 0.78 * r, -296))
        back = smooth((hc[0] - 0.92 * r, -300), (-130 * gx, -268), (-176 * gx, -226), (-196 * gx, -140), (-200 * gx, 0))
        front = smooth((hc[0] + 0.50 * r, -262), (118 * gx, -226), (136 * gx, -170), (150 * gx, -100), (146 * gx, -40),
                       (140 * gx, 0))
        torso = np.vstack([neck_b[::-1], back, [(150 * gx, 0)], front[::-1], neck_f[::-1]])
        F.occ(np.vstack([back, front[::-1]]), g=g, lo=0)
        F.occ(np.vstack([neck_b, neck_f[::-1]]), g=g, lo=0)
        lw = 3.6
        F.s(neck_f, w=lw, g=g, lo=0)
        F.s(neck_b, w=lw, g=g, lo=0)
        nline = smooth((hc[0] - 0.92 * r, -300), (10, -262), (hc[0] + 0.50 * r, -262))
        F.wash(np.vstack([neck_b, nline[1:-1], neck_f[::-1]]), skin, 0.38, g=g, lo=0)
        F.s(smooth((hc[0] + 0.30 * r, hc[1] + 1.05 * r), (hc[0] + 0.18 * r, hc[1] + 1.5 * r), (hc[0] + 0.32 * r, -270)), w=1.6,
            a=0.4, g=g, lo=0)    # the long neck muscle
        dress = W_.get('dress', 'chiton')
        bare = dress == 'bare'
        F.s(back, w=lw, g=g, lo=0)
        F.s(front, w=lw, g=g, lo=0)
        if bare:
            F.wash(np.vstack([back, front[::-1]]), skin, 0.4, g=g, lo=0)
        else:
            F.wash(np.vstack([back, front[::-1], nline[::-1][1:-1]]), col, 0.45, g=g, lo=0)
        if bare:
            F.s(smooth((40, -232), (96, -238), (140, -224)), w=1.6, a=0.45, g=g, lo=0)       # collarbone
            F.s(smooth((118 * gx, -170), (140 * gx, -130), (120 * gx, -112)), w=1.8, a=0.5, g=g, lo=0)     # chest
        else:
            # neckline and the shoulder seam with pins, radiating folds
            F.s(smooth((hc[0] - 0.62 * r, -300), (10, -262), (hc[0] + 0.56 * r, -246), (130 * gx, -232)), w=2.2, a=0.9, g=g, lo=0)
            for k in range(5):
                x0 = -90 + 34 * k
                F.s(smooth((x0, -270 + 4 * k), (x0 + 8 + 4 * k, -180), (x0 + 22 + 8 * k, -40)), w=1.6, a=0.45, g=g, lo=0)
        # near upper arm with the sleeve: a rounded shoulder falling into the arm (left out when a gesture lifts
        # the arm: _bust_gesture then draws the whole arm from the shoulder)
        ax = -40
        raised = gesture in _BUST_RAISED
        cap_ = smooth((ax - 70, -226), (ax - 56, -262), (ax - 16, -280), (ax + 30, -270), (ax + 56, -238))
        arm_f = smooth((ax + 56, -238), (ax + 68, -170), (ax + 66, -80), (ax + 60, 0))
        arm_b = smooth((ax - 70, -226), (ax - 84, -150), (ax - 88, -60), (ax - 86, 0))
        armP = np.vstack([cap_, arm_f[1:], [(ax - 86, 0)], arm_b[::-1]])
        if not raised:
            F.occ(armP, g=g, lo=1)
            F.s(np.vstack([arm_b[::-1], cap_[1:], arm_f[1:]]), w=lw, g=g, lo=1)
            if bare or dress == 'heavy':
                F.wash(armP, skin if bare else col, 0.38 if bare else 0.5, g=g, lo=1)
                if bare:
                    F.s(smooth((ax + 10, -210), (ax + 34, -160), (ax + 42, -110)), w=1.6, a=0.4, g=g, lo=1)
            else:
                F.wash(armP, col, 0.48, g=g, lo=1)
                for k in range(3):     # buttons along the top of the sleeve, folds hanging between them
                    p = (ax - 46 + 34 * k, -268 + 6 * abs(k - 1) - 2)
                    F.s(ell(p[0], p[1], 4.2, 4.2), w=2.0, g=g, lo=1)
                    F.s(smooth((p[0] + 6, p[1] + 8), (p[0] + 10, p[1] + 40), (p[0] + 4 + 8 * k, p[1] + 110)), w=1.5, a=0.45, g=g, lo=1)
                    F.s(smooth((p[0] + 16, p[1] + 4), (p[0] + 22, p[1] + 24)), w=1.3, a=0.4, g=g, lo=1)
                F.s(smooth((ax - 60, -150), (ax - 20, -140), (ax + 40, -150)), w=1.4, a=0.35, g=g, lo=1)
        # himation / mantle over the far shoulder and across the chest
        if W_.get('mantle') or dress in ('heavy', 'cloak'):
            if dress in ('heavy', 'cloak'):
                M = smooth((hc[0] - 0.92 * r, -300), (-150 * gx, -258), (-200 * gx, -200), (-212 * gx, -100), (-210 * gx, 4),
                           (156 * gx, 4), (160 * gx, -84), (150 * gx, -150), (130 * gx, -200), (hc[0] + 0.52 * r, -256),
                           (hc[0] + 0.1 * r, -270), (hc[0] - 0.5 * r, -292))
                F.occ(M, g=g, lo=2)
                F.s(M, w=lw, g=g, lo=2)
                F.wash(M, col2, 0.6, g=g, lo=2)
                for k in range(5):
                    F.s(smooth((-170 + 60 * k, -250 + 10 * k), (-150 + 64 * k, -140), (-160 + 70 * k, 0)), w=1.6, a=0.5, g=g, lo=2)
                F.s(smooth((hc[0] + 0.5 * r, -254), (60, -226), (-40, -232), (-140, -250)), w=1.8, a=0.6, g=g, lo=2)
            else:
                M = smooth((hc[0] - 0.80 * r, -296), (-120, -276), (-196 * gx, -206), (-210 * gx, -100), (-208 * gx, 4),
                           (154 * gx, 4), (158 * gx, -40), (100, -84), (20, -150), (-60, -230), (hc[0] - 0.80 * r, -296))
                F.occ(M, g=g, lo=2)
                F.s(M, w=lw, g=g, lo=2)
                F.wash(M, col2, 0.55, g=g, lo=2)
                F.s(smooth((-60, -224), (20, -144), (100, -78), (154 * gx, -36)), w=1.8, a=0.6, g=g, lo=2)  # rolled edge
                for k in range(4):
                    F.s(smooth((-150 + 20 * k, -200 + 30 * k), (-40 + 30 * k, -90 + 10 * k), (60 + 30 * k, -20)), w=1.6,
                        a=0.5, g=g, lo=2)

    # ------------------------------------------------ head (lo 3..)
    n_h = len(F.parts)
    if tq:
        hd = _bust_three_quarter_head(F, hc, r, W_['kind'], expr, skin, lo=3, eye_dir=eye_dir)
    else:
        hd = _bust_profile_head(F, hc, r, 1, W_['kind'], expr, skin, lo=3, eye_dir=eye_dir)
    n_hair = len(F.parts)
    hst = W_.get('hair')
    if vstyle and hst == 'bun':
        hst = 'veiled'
    if not vstyle and hst == 'veiled':
        hst = 'bun'
    if hst:
        _bust_hair(F, hd, hst, W_.get('hair_col', HAIRD), lo=4, ribbon=W_.get('ribbon', OCHRE), tq=tq)
    if W_.get('beard'):
        if tq:
            _beard_tq(F, hd, W_['beard'], W_.get('hair_col', HAIRD), lo=4)
        else:
            _beard(F, hd, W_['beard'], col=W_.get('hair_col', HAIRD), lo=4, g='ground', lw=r * 0.034)
            H = hd['H']
            for k in range(11):
                u = 0.0 + 0.085 * k
                F.s(smooth(H(u + 0.05, 0.62), H(u + 0.08, 0.95 + 0.04 * (k % 2)), H(u + 0.02, 1.36 + 0.07 * (k % 3))), w=2.0,
                    a=0.55, g='ground', lo=4)
    if vstyle:
        if vstyle == 'hood':
            V = _veil_shape(hd, 'hood') if not tq else _veil_tq(hd, 'short')
        else:
            V = _bust_veil(hd, vstyle, tq)
        vc = W_.get('veil_col', UMBERW)
        F.occ(V, g=g, lo=5)
        F.s(V, w=lw, g=g, lo=5)
        F.wash(V, vc, 0.52, g=g, lo=5)
        H = hd['H']
        for k in range(4):
            F.s(smooth(H(-0.2 - 0.2 * k, -1.06 + 0.1 * k), H(-0.8 - 0.1 * k, -0.4 + 0.2 * k), H(-1.0 - 0.05 * k, 0.6 + 0.4 * k)),
                w=1.6, a=0.45, g=g, lo=5)
    cr = W_.get('crown')
    if crown and who == 'persephone':
        cr = 'diadem'
    if cr == 'myrtle':
        _crown(F, hd, 'laurel', lo=6, g='ground', lw=r * 0.03)
    elif cr:
        _crown(F, hd, cr, lo=6, g='ground', lw=r * 0.03)
    for i_, p in enumerate(F.parts[n_h:]):
        p['hb'] = 1 if n_h + i_ < n_hair else 2     # head and hair / veil / crown ink together (see _place_ordered)
    F.anchors['head'] = tuple(hc)
    F.anchors['eye'] = tuple(hd['H'](0.66 if not tq else 0.3, -0.06))
    F.anchors['mouth'] = tuple(hd['H'](0.9 if not tq else 0.38, 0.49))
    F.anchors['chin'] = tuple(hd['H'](0.88 if not tq else 0.32, 0.86))
    # ------------------------------------------------ gesture (lo 8..)
    if gesture:
        _bust_gesture(F, hd, gesture, skin, col, col2, tq=tq, sleeve=W_.get('dress', 'chiton') != 'bare')
    return F


def _bust_body_tq(F, hc, r, W_, skin, col, col2):
    """shoulders and chest for a three-quarter bust: both shoulders, a round neckline, sleeves pinned with buttons"""
    g = 'ground'
    lw = 3.6
    male = W_['kind'] == 'man'
    gx = 1.12 if male else 1.0
    dress = W_.get('dress', 'chiton')
    bare = dress == 'bare'
    cx = hc[0]
    nl = smooth((cx - 0.36 * r, hc[1] + 0.62 * r), (cx - 0.42 * r, hc[1] + 1.1 * r), (cx - 0.58 * r, -282))
    nr = smooth((cx + 0.46 * r, hc[1] + 0.84 * r), (cx + 0.50 * r, hc[1] + 1.2 * r), (cx + 0.62 * r, -278))
    F.occ(np.vstack([nl, nr[::-1]]), g=g, lo=0)
    F.s(nl, w=lw, g=g, lo=0)
    F.s(nr, w=lw, g=g, lo=0)
    neck0 = smooth((cx - 0.62 * r, -268), (cx - 0.3 * r, -232), (cx + 0.1 * r, -222), (cx + 0.6 * r, -246), (cx + 0.78 * r, -262))
    F.wash(np.vstack([nl, neck0, nr[::-1]]) if dress != 'bare' else np.vstack([nl, nr[::-1]]), skin, 0.38, g=g, lo=0)
    left = smooth((cx - 0.58 * r, -282), (-110 * gx, -262), (-186 * gx, -236), (-214 * gx, -180), (-222 * gx, -90), (-220 * gx, 0))
    right = smooth((cx + 0.62 * r, -278), (130 * gx, -256), (186 * gx, -232), (206 * gx, -170), (212 * gx, -90), (210 * gx, 0))
    F.occ(np.vstack([left, right[::-1]]), g=g, lo=0)
    F.s(left, w=lw, g=g, lo=0)
    F.s(right, w=lw, g=g, lo=0)
    neck = smooth((cx - 0.62 * r, -268), (cx - 0.3 * r, -232), (cx + 0.1 * r, -222), (cx + 0.6 * r, -246), (cx + 0.78 * r, -262))
    if bare:
        F.wash(np.vstack([left, right[::-1]]), skin, 0.4, g=g, lo=0)
    else:
        F.wash(np.vstack([left[2:], right[::-1][:-2], neck[::-1]]), col, 0.46, g=g, lo=0)
    # the arms' inner edges (sleeves falling from the shoulders)
    F.s(smooth((-150 * gx, -236), (-140 * gx, -150), (-142 * gx, 0)), w=lw * 0.8, g=g, lo=0)
    F.s(smooth((150 * gx, -244), (148 * gx, -150), (152 * gx, 0)), w=lw * 0.8, g=g, lo=0)
    if bare:
        F.s(smooth((cx - 0.4 * r, -240), (cx, -230), (cx + 0.6 * r, -244)), w=1.6, a=0.45, g=g, lo=0)
        F.s(smooth((cx - 0.9 * r, -170), (cx - 0.2 * r, -150), (cx + 0.3 * r, -170)), w=1.6, a=0.45, g=g, lo=0)
    else:
        F.s(neck, w=2.2, g=g, lo=0)
        for side, xs in ((-1, (-176, -146, -116)), (1, (170, 148))):
            for x in xs:
                y = -246 + abs(x) * 0.05
                F.s(ell(x * gx, y, 4.2, 4.2), w=2.0, g=g, lo=0)
                F.s(smooth((x * gx + 4, y + 8), (x * gx + 8 * side, y + 60), (x * gx + 2, y + 140)), w=1.5, a=0.45, g=g, lo=0)
        for k in range(5):
            x0 = cx - 0.7 * r + 0.35 * r * k
            F.s(smooth((x0, -218 + 4 * abs(k - 2)), (x0 + 6, -140), (x0 + (k - 2) * 10, -20)), w=1.5, a=0.42, g=g, lo=0)
    if W_.get('mantle') or dress in ('heavy', 'cloak'):
        M = smooth((-150 * gx, -246), (-190 * gx, -230), (-218 * gx, -170), (-226 * gx, -80), (-224 * gx, 4), (214 * gx, 4),
                   (214 * gx, -40), (100, -70), (0, -120), (-90, -190), (-150 * gx, -246))
        F.occ(M, g=g, lo=2)
        F.s(M, w=lw, g=g, lo=2)
        F.wash(M, col2, 0.55, g=g, lo=2)
        F.s(smooth((-90, -186), (0, -114), (100, -64), (214 * gx, -34)), w=1.8, a=0.6, g=g, lo=2)
        for k in range(4):
            F.s(smooth((-200 + 20 * k, -170 + 30 * k), (-80 + 40 * k, -80 + 10 * k), (40 + 40 * k, -10)), w=1.6, a=0.5, g=g, lo=2)


def _bust_veil(hd, kind, tq=False):
    """a veil at bust scale: over the head, behind the neck, and spreading down over the shoulder and back to the
    bottom edge (long) or to the shoulders (short)"""
    H = hd['H']
    if tq:
        top = [H(0.66, -0.74), H(0.50, -1.02), H(0.0, -1.20), H(-0.56, -1.10), H(-0.94, -0.70), H(-1.04, 0.0)]
        inner = [H(-0.62, 0.9), H(-0.60, 0.2), H(-0.50, -0.40), H(-0.10, -0.74), H(0.30, -0.80), H(0.66, -0.74)]
    else:
        top = [H(0.62, -0.64), H(0.58, -0.92), H(0.20, -1.18), H(-0.40, -1.20), H(-1.00, -0.88), H(-1.20, -0.10)]
        inner = [H(-0.62, 1.0), H(-0.50, 0.40), H(-0.10, -0.38), H(0.30, -0.60), H(0.62, -0.64)]
    if kind == 'long':
        down = [(-150, -250), (-200, -170), (-214, -60), (-212, 0), (-130, 0), (-110, -120), (-90, -220)]
    else:
        down = [(-140, -268), (-176, -232), (-150, -220), (-110, -244)]
    return smooth(*top, *down, *inner)


def _veil_tq(hd, kind):
    H = hd['H']
    drop = 3.4 if kind == 'long' else 2.0
    return smooth(H(0.66, -0.74), H(0.5, -1.02), H(0.0, -1.20), H(-0.56, -1.10), H(-0.94, -0.70), H(-1.06, 0.0),
                  H(-1.10, drop * 0.6), H(-1.16, drop), H(-0.70, drop * 0.96), H(-0.66, 0.9), H(-0.64, 0.2),
                  H(-0.52, -0.4), H(-0.10, -0.74), H(0.30, -0.80), H(0.66, -0.74))


def _beard_tq(F, hd, kind, col, lo=4):
    H = hd['H']
    r = hd['r']
    L = {'dark': 1.5, 'curly': 1.62, 'grey': 1.45, 'trim': 1.15}[kind]
    P = smooth(H(0.80, 0.30), H(0.74, 0.62), H(0.56, L - 0.2), H(0.34, L), H(0.10, L - 0.12), H(-0.18, 0.86), H(-0.38, 0.40),
               H(-0.30, 0.30), H(-0.06, 0.56), H(0.18, 0.62), H(0.40, 0.60), H(0.62, 0.56), H(0.80, 0.30))
    F.occ(P, g='ground', lo=lo)
    F.s(P, w=r * 0.034, g='ground', lo=lo)
    F.wash(P, col, 0.66, g='ground', lo=lo)
    if kind == 'dark':
        F.ink(P, g='ground', lo=lo, a=0.4)
    for k in range(9):
        u = -0.2 + 0.11 * k
        F.s(smooth(H(u, 0.66), H(u + 0.03, 0.95), H(u - 0.01, L - 0.16)), w=1.5, a=0.45, g='ground', lo=lo)
    F.s(smooth(H(0.12, 0.44), H(0.30, 0.42), H(0.40, 0.44), H(0.52, 0.42), H(0.66, 0.46)), w=r * 0.04, g='ground', lo=lo)
    F.s(smooth(H(0.24, 0.53), H(0.40, 0.535), H(0.54, 0.52)), w=r * 0.022, g='ground', lo=lo)


# gestures that lift the near arm: the whole arm is drawn from the shoulder (the hanging near arm is left out)
_BUST_RAISED = ('tear_veil', 'hand_eyes', 'point_up', 'hand_ear', 'finger_lips', 'hand_chin')


def _bust_gesture(F, hd, gesture, skin, col, col2, tq=False, sleeve_col=None, sleeve=True):
    """the near arm raised in a gesture, drawn whole from the shoulder: the upper arm (its sleeve pinned along
    it, so the sleeve moves with the arm), a natural elbow (never a square one), the forearm and a big hand.
    Profile busts only draw the arm from the shoulder; three-quarter busts bring the forearm up from below the
    bottom edge (the elbow out of frame)."""
    H = hd['H']
    r = hd['r']
    L = r * 1.25
    J = np.array([-50.0, -236.0])            # the near shoulder joint of a profile bust
    Lu, Lf = r * 2.5, r * 2.2
    prefer, free = 'down', False
    aim = None
    if gesture == 'hand_ear':
        W, aim, pose, flip = H(-0.12, 1.14), H(-0.42, -0.08), 'cup', 1
    elif gesture == 'hand_eyes':
        W, aim, pose, flip = H(0.98, 1.05), H(0.55, -0.12), 'open', -1
    elif gesture == 'finger_lips':
        W, aim, pose, flip = H(0.98, 1.62), H(1.04, 0.52), 'point', -1
    elif gesture == 'point_up':
        W, pose, flip = H(1.05, -1.05), 'point', -1
        aim = (W[0] + 10, W[1] - 120)
    elif gesture == 'hand_chin':
        W, aim, pose, flip = H(0.80, 1.70), H(0.86, 0.95), 'relaxed', 1
    elif gesture == 'tear_veil':
        W, pose, flip = H(-0.30, -1.10), 'grasp', 1
        aim = (W[0] + 60, W[1] - 46)
        prefer, free = 'back', True
    else:
        raise ValueError(gesture)
    W = np.asarray(W, float)
    if tq:
        E = np.array([W[0] + 0.25 * r, 60.0])
        Ww = W
        Sx = None
    else:
        # a hand at the face rests on it (a folded elbow is allowed there, with the elbow low)
        at_face = gesture in ('hand_ear', 'hand_eyes', 'finger_lips', 'hand_chin')
        E, Ww, _ = _arm_solve(J, W, Lu, Lf, prefer, free, near=(lambda x_, y_: at_face))
        Sx = J
    va = np.asarray(aim, float) - Ww
    ang = math.atan2(va[1], va[0])
    g = 'ground'
    lw = 3.4
    # the limb: shoulder root, deltoid, mid upper arm, elbow, forearm belly, wrist
    if Sx is not None:
        u = (E - J) / max(1e-6, np.hypot(*(E - J)))
        S0 = J + u * 2.0
        pts = [tuple(S0), tuple(J + (E - J) * 0.2), tuple(J + (E - J) * 0.55), tuple(E), tuple(E + (Ww - E) * 0.3), tuple(Ww)]
        wids = [r * 0.86, r * 0.84, r * 0.68, r * 0.54, r * 0.58, r * 0.36]
    else:
        u = (Ww - E) / max(1e-6, np.hypot(*(Ww - E)))
        S0 = E
        pts = [tuple(E), tuple(E + (Ww - E) * 0.3), tuple(Ww)]
        wids = [r * 0.56, r * 0.58, r * 0.36]
    A, B, _ = _limb_outline(pts, wids, step=5.0)
    A, B = _deloop(A), _deloop(B)
    n0 = A[0] - S0
    cross = n0[0] * (-u[1]) - n0[1] * (-u[0])
    cap = _cap_pts(S0, n0, u, 1 if cross > 0 else -1, 16)
    if Sx is not None:
        # a shallow round over the joint (not a full half circle pushed back across the chest)
        cap = S0 + (cap - S0) - np.outer(np.clip((cap - S0) @ (-u), 0, None), -u) * 0.55
    O = np.vstack([cap[::-1], A, B[::-1]])
    Oc = clip_poly_below(O, 2.0)
    if Oc is not None:
        F.occ(Oc, g=g, lo=8)
        F.wash(Oc, skin, 0.4, g=g, lo=8)
    for P in (A[2:], B[2:]):
        for q in clip_below(P, 2.0):
            F.s(q, w=lw, g=g, lo=8)
    if Sx is not None:
        for run in _up_runs(cap, S0[1], 0.3 * wids[0] / 2):
            F.s(run, w=lw, g=g, lo=8)
    if Sx is not None and sleeve:
        # the chiton sleeve along the upper arm, pinned on top, the cloth hanging below
        n = np.array([-u[1], u[0]])
        nb = n if n[1] >= 0 else -n
        level = abs(u[0])
        tt = np.linspace(0, 1, 16)
        ax_ = S0[None, :] + ((J + (E - J) * 0.52) - S0)[None, :] * tt[:, None]
        half = np.interp(tt, [0, 0.3, 1], [wids[0], wids[1], wids[2]]) / 2 + r * 0.06
        sag = r * (0.04 + 0.14 * level) * np.sin(np.pi * np.clip(tt * 0.95 + 0.05, 0, 1)) * (0.4 + 0.6 * tt)
        top = ax_ - nb[None, :] * half[:, None]
        bot = ax_ + nb[None, :] * (half + sag)[:, None]
        hem = smooth(tuple(top[-1]), tuple((top[-1] + bot[-1]) / 2 + u * r * 0.08), tuple(bot[-1] + u * r * 0.03))
        rr = half[0]
        root = np.array([S0 - nb * rr * math.cos(t_) - u * (0.45 * rr * math.sin(t_)) for t_ in np.linspace(0, math.pi, 12)])
        sl = np.vstack([top, hem[1:], bot[::-1][1:], root[::-1][1:-1]])
        sc = sleeve_col or col
        slc = clip_poly_below(sl, 2.0)
        if slc is not None:
            F.occ(slc, g=g, lo=9)
            F.wash(slc, sc, 0.48, g=g, lo=9)
        for P in (top[2:], bot[3:], hem):
            for q in clip_below(P, 2.0):
                F.s(q, w=lw * 0.95, g=g, lo=9)
        for run in _up_runs(np.vstack([root, top[:3]]), S0[1], 0.3 * rr):
            F.s(run, w=lw * 0.95, g=g, lo=9)
        for t_ in (0.3, 0.62, 0.92):
            i = int(t_ * (len(top) - 1))
            c = top[i] + nb * r * 0.05
            F.s(ell(c[0], c[1], 4.2, 4.2), w=2.0, g=g, lo=9)
            q1 = bot[min(len(bot) - 1, i + 1)] - nb * 3
            F.s(smooth(tuple(c + nb * 6), tuple((c + q1) / 2 + u * 4), tuple(q1)), w=1.5, a=0.45, g=g, lo=9)
    P = _big_hand(F, Ww, ang, L, pose, flip=flip, lo=10, skin=skin, w=3.0)
    F.anchors['hand'] = tuple(Ww)
    if gesture == 'tear_veil':
        # the veil wrenched off: a long cloth streaming back from the fist
        c = np.array(P['tip_middle'])
        V = smooth(tuple(c + [10, -6]), tuple(c + [-60, -40]), tuple(c + [-170, -50]), tuple(c + [-280, -10]),
                   tuple(c + [-330, 80]), tuple(c + [-300, 200]), tuple(c + [-250, 120]), tuple(c + [-190, 50]),
                   tuple(c + [-110, 20]), tuple(c + [-40, 20]), tuple(c + [10, -6]))
        F.occ(V, g='ground', lo=7)
        F.s(V, w=3.4, g='ground', lo=7)
        F.wash(V, col2, 0.55, g='ground', lo=7)
        for k in range(4):
            F.s(smooth(tuple(c + [-20, 4 * k]), tuple(c + [-140 - 20 * k, -20 + 20 * k]), tuple(c + [-270 + 10 * k, 60 + 30 * k])),
                w=1.6, a=0.5, g='ground', lo=7)


# ======================================================================= horses, oxen (one quadruped rig)
def _leg_pose(p, gait, fore):
    """(upper angle, flex) for one leg at cycle phase p (0..1). Angles from straight down, + forward.
    gait: stand | gallop | walk | plod"""
    p = p % 1.0
    if gait == 'stand':
        return (0.05 if fore else -0.12), 0.0
    if gait == 'gallop':
        st = 0.42
        if p < st:
            a = 0.55 - 1.15 * (p / st)
            flex = 0.08 * math.sin(math.pi * p / st)
        else:
            q = (p - st) / (1 - st)
            a = -0.60 + 1.15 * (0.5 - 0.5 * math.cos(math.pi * q))
            flex = 1.45 * math.sin(math.pi * min(1.0, q * 1.15)) if fore else 1.1 * math.sin(math.pi * q)
        return a, flex
    # walk / plod: long stance, short swing
    st = 0.62
    amp = 0.30 if gait == 'walk' else 0.24
    if p < st:
        a = amp - 2 * amp * (p / st)
        flex = 0.0
    else:
        q = (p - st) / (1 - st)
        a = -amp + 2 * amp * (0.5 - 0.5 * math.cos(math.pi * q))
        flex = (0.9 if fore else 0.7) * math.sin(math.pi * q)
    return a, flex


QUAD = {
    # body: barrel centre, radii; fore / hind shoulder points; leg segment lengths (upper, lower, pastern)
    'horse': dict(bc=(0, -150), brx=104, bry=40, fs=(78, -146), hs=(-74, -146), up=(62, 58), lo=(52, 52), pas=18,
                  wid=(28, 13, 10), hoof=11),
    'ox':    dict(bc=(0, -118), brx=112, bry=50, fs=(74, -112), hs=(-80, -112), up=(46, 50), lo=(38, 38), pas=12,
                  wid=(34, 17, 13), hoof=13),
}
LEG_PHASE = {'gallop': (0.0, 0.11, 0.50, 0.61), 'walk': (0.0, 0.5, 0.25, 0.75), 'plod': (0.0, 0.5, 0.25, 0.75),
             'stand': (0, 0, 0, 0)}     # hind far, hind near, fore far, fore near


def _quad_leg(F, sh, a, flex, Q, fore, col, lo, tone=1.0, lw=2.2, plant=False, top_cut=None, gaps=None):
    """one leg from the shoulder / hip point: forearm or gaskin (muscular, tapering), the knee or hock (a knob),
    the slim cannon, the fetlock (a small bulge), the sloping pastern and the hoof. plant=True stands the hoof flat
    (sole level). Returns the lowest point of the hoof."""
    L1, L2 = (Q['up'][0], Q['lo'][0]) if fore else (Q['up'][1], Q['lo'][1])
    if not fore:
        a1 = a - 0.32                    # gaskin slopes down and back
        a2 = a + 0.28 + flex             # the hock: cannon forward when flexed
    else:
        a1 = a
        a2 = a - flex                    # the knee folds the cannon back
    d1 = np.array([math.sin(a1), math.cos(a1)])
    d2 = np.array([math.sin(a2), math.cos(a2)])
    S = np.asarray(sh, float)
    K = S + d1 * L1
    Fk = K + d2 * L2
    a3 = a2 - (0.5 if fore else 0.45) - 0.4 * flex
    d3 = np.array([math.sin(a3), math.cos(a3)])
    P = Fk + d3 * Q['pas']
    w0, w1, w2 = Q['wid']
    pts = [tuple(S - d1 * 10), tuple(S + d1 * L1 * 0.3), tuple(S + d1 * L1 * 0.72), tuple(K), tuple(K + d2 * L2 * 0.25),
           tuple(K + d2 * L2 * 0.7), tuple(Fk), tuple(P)]
    wid = [w0 * 1.25, w0 * 1.1, w0 * 0.74, w1 * 1.38, w1 * 0.98, w1 * 0.92, w1 * 1.28, w2 * 0.98]
    A, B, _ = _limb_outline(pts, wid, step=2.5)
    A, B = _deloop(A), _deloop(B)
    O = np.vstack([A, B[::-1]])
    # the outline starts where the leg leaves the body (no seam drawn across the belly or the haunch), and the leg's
    # fill stops a little above that, so no patch of a second wash shows on the body
    y_in = S[1] + (top_cut if top_cut is not None else (26 if fore else 16))
    flipy = np.array([1.0, -1.0])
    Ow = clip_poly_below(O * flipy, -(y_in - 1))          # the wash overlaps the body a hair (no paper seam)
    Oo = clip_poly_below(O * flipy, -(y_in + 3))          # the occluder stays below the body's edge
    Ow = Ow * flipy if Ow is not None else O
    Oo = Oo * flipy if Oo is not None else O
    F.occ(Oo, g='ground', lo=lo)
    xr = []
    for side in (A, B):
        keep = side[:, 1] > y_in
        if keep.any():
            i0 = int(np.argmax(keep))
            F.s(side[i0:], w=lw, g='ground', lo=lo)
            xr.append(float(side[i0][0]))
    F.wash(Ow, col, 0.5 * tone, g='ground', lo=lo)
    if gaps is not None and len(xr) == 2:
        gaps.append((min(xr) + 1.0, max(xr) - 1.0))
    # hoof: a small truncated wedge; standing, its sole lies flat on the ground
    hd = d3
    if plant:
        v = d3 * 0.3 + np.array([0.0, 1.0]) * 0.7
        hd = v / np.hypot(*v)
    hn = np.array([-hd[1], hd[0]])
    if hn[0] < 0:
        hn = -hn                         # hn points to the toe (forward)
    h = Q['hoof']
    top0, top1 = P - hn * h * 0.42, P + hn * h * 0.42
    bot0, bot1 = P - hn * h * 0.5 + hd * h * 0.95, P + hn * h * 0.86 + hd * h * 0.95
    hoof = np.array([top0, top1, bot1, bot0])
    F.occ(hoof, g='ground', lo=lo)
    F.s(np.vstack([hoof, hoof[:1]]), w=lw, g='ground', lo=lo)
    F.wash(hoof, DARK, 0.55 * tone, g='ground', lo=lo)
    # knee / hock and fetlock marks
    F.s(arc(K[0], K[1], 4.5, 4.5, 0, 180) if fore else arc(K[0] - 2, K[1], 5, 4, 180, 330), w=1.0, a=0.45, g='ground', lo=lo)
    F.s(arc(Fk[0], Fk[1], 3.5, 3.0, 300, 420), w=0.9, a=0.4, g='ground', lo=lo)
    return max((bot0, bot1), key=lambda q: q[1])


# a standing horse's four legs: (upper angle, flex) for hind far, hind near, fore far, fore near; two stances so a
# pair never stands as copies (one hind leg resting, the fore legs a little apart)
STANCES = [
    # weight on three legs, the near hind resting on the toe of its hoof (hock bent), fore legs a little apart
    [(-0.06, 0.12), (0.10, 0.55), (-0.06, 0.04), (0.16, 0.06)],
    # the far fore leg lifted, pawing; the hind legs set wide (one under the belly, one back)
    [(-0.26, 0.06), (0.06, 0.14), (0.34, 1.05), (-0.04, 0.08)],
]


def horse(phase=0.0, gait='gallop', col=None, mane_phase=None, head_up=0.0, tone=1.0, harness=True, kind='horse',
          horns=True, stance=0, ground=True):
    """a horse (or kind='ox') in side view facing +x, ground at y=0, as a Fig. gait: stand | gallop | walk | plod;
    phase 0..1 through the stride (legs, body bob, head nod, mane and tail all follow it). col: wash colour
    (Hades: DARK, Helios: GOLDW or CREAMW). stance (0 or 1) picks one of two standing poses (gait='stand').
    ground=True sets the lowest hoof on y=0 (no floating, no sinking). Anchors: 'withers', 'mouth' (rein ring),
    'yoke'. About 300 px long."""
    Q = QUAD[kind]
    F = Fig()
    F.anchors = {}
    col = col or (STONE if kind == 'horse' else (176, 150, 116))
    mp = phase if mane_phase is None else mane_phase
    bob = 0.0
    pitch = 0.0
    if gait == 'gallop':
        bob = -9 * math.sin(TAU * (phase + 0.1))
        pitch = 0.06 * math.sin(TAU * (phase + 0.35))
    elif gait in ('walk', 'plod'):
        bob = -2.5 * math.sin(TAU * phase * 2)
    ph = LEG_PHASE[gait]
    bc = np.array(Q['bc'], float) + [0, bob]
    R = lambda P: rot(np.asarray(P, float) + [0, bob], (0, Q['bc'][1] + bob), pitch)
    fs = R([Q['fs']])[0]
    hs = R([Q['hs']])[0]
    lw = 2.3
    st = STANCES[stance % len(STANCES)]
    plant = gait in ('stand', 'walk', 'plod')

    def pose(idx, fore):
        if gait == 'stand':
            return st[idx]
        return _leg_pose(phase + ph[idx], gait, fore)
    lows = []
    # far legs first (behind the body), then the body, then the near legs
    for idx, fore, sh in ((0, False, hs), (2, True, fs)):
        a, fl = pose(idx, fore)
        lows.append(_quad_leg(F, sh + np.array([6, -4]), a, fl, Q, fore, col, lo=-1, tone=0.8 * tone, lw=2.0,
                              plant=plant and fl < 0.3))
    nb = len(F.parts)
    if kind == 'horse':
        _horse_body(F, R, Q, col, phase, mp, gait, head_up, tone, harness)
    else:
        _ox_body(F, R, Q, col, phase, gait, tone, horns)
    belly_i = getattr(F, 'belly_i', None)
    gaps = []
    cut = {'horse': (34, 30), 'ox': (38, 34)}[kind]
    for idx, fore, sh in ((1, False, hs), (3, True, fs)):
        a, fl = pose(idx, fore)
        lows.append(_quad_leg(F, sh, a, fl, Q, fore, col, lo=1, tone=tone, lw=lw, plant=plant and fl < 0.3,
                              top_cut=cut[0] if fore else cut[1], gaps=gaps))
    if belly_i is not None and gaps:
        # the near legs grow out of the body: the belly line is not drawn across their tops
        P = F.parts[belly_i]['P']
        keep = np.ones(len(P), bool)
        for (xa, xb) in gaps:
            keep &= ~((P[:, 0] > xa) & (P[:, 0] < xb) & (P[:, 1] > P[:, 1].min() + 20))
        runs, cur = [], []
        for q, k_ in zip(P, keep):
            if k_:
                cur.append(q)
            elif cur:
                runs.append(np.array(cur)); cur = []
        if cur:
            runs.append(np.array(cur))
        base = F.parts[belly_i]
        new_parts = [dict(base, P=r_) for r_ in runs if len(r_) >= 2]
        F.parts[belly_i:belly_i + 1] = new_parts
    if ground:
        low = max(q[1] for q in lows)
        dy = -low
        if gait == 'gallop' and low < 0:
            dy = min(-low, 14.0)             # a hoof near the ground comes down to it; a high leap stays airborne
        for p in F.parts:
            p['P'] = p['P'] + np.array([0.0, dy])
        F.anchors = {k_: (tuple(np.asarray(v_) + [0.0, dy]) if isinstance(v_, tuple) else v_) for k_, v_ in F.anchors.items()}
    for p in F.parts:
        p['g'] = 'body'
    return F


def _horse_body(F, R, Q, col, phase, mp, gait, head_up, tone, harness):
    lw = 2.4
    nod = 0.0
    if gait == 'gallop':
        nod = 0.10 * math.sin(TAU * (phase + 0.6))
    nod -= head_up
    # barrel, chest and haunch as one contour (belly, chest, withers, back, croup, buttock)
    top = [(-112, -160), (-96, -186), (-62, -188), (-20, -178), (24, -180), (62, -190)]
    chest = [(112, -150), (104, -122), (80, -112)]
    belly = [(80, -112), (30, -104), (-30, -108), (-76, -116), (-104, -126), (-114, -146), (-112, -160)]
    # neck root at the withers and the chest
    neck_pivot = np.array([86, -170])
    def NR(P):
        return rot(np.asarray(P, float), neck_pivot, nod)
    crest = NR(smooth((62, -190), (96, -226), (122, -262), (138, -282)))
    throat = NR(smooth((150, -246), (136, -206), (122, -170), (112, -150)))
    head = NR(smooth((138, -282), (150, -284), (168, -268), (196, -232), (206, -216), (204, -206), (192, -204),
                     (176, -214), (160, -228), (150, -246)))
    body = np.vstack([R(smooth(*belly[::-1]))[::-1] if False else R(smooth(*belly)), R(smooth(*top)), crest, head[1:],
                      throat[1:], R(smooth(*chest))])
    F.occ(body, g='ground', lo=0)
    F.s(R(smooth(*top)), w=lw, g='ground', lo=0)
    F.belly_i = len(F.parts)
    F.s(R(smooth(*chest, *belly[1:])), w=lw, g='ground', lo=0)
    F.s(crest, w=lw, g='ground', lo=0)
    F.s(head, w=lw, g='ground', lo=0)
    F.s(throat, w=lw, g='ground', lo=0)
    F.wash(body, col, 0.5 * tone, g='ground', lo=0)
    # muscle hints: shoulder, haunch, jaw
    F.s(R(smooth((70, -176), (58, -148), (66, -124))), w=1.2, a=0.45, g='ground', lo=0)
    F.s(R(smooth((-50, -176), (-74, -150), (-66, -124))), w=1.2, a=0.45, g='ground', lo=0)
    F.s(NR(smooth((158, -260), (166, -240), (176, -226))), w=1.2, a=0.5, g='ground', lo=0)
    # eye, nostril, mouth, ear
    e = NR([(166, -258)])[0]
    F.ink(ellpoly(e[0], e[1], 3.2, 2.4, 10), g='ground', lo=0, a=0.9)
    F.s(NR(arc(166, -259, 6, 4, 200, 340)), w=1.2, g='ground', lo=0)
    n_ = NR([(198, -220)])[0]
    F.s(arc(n_[0], n_[1], 4, 3, 120, 330), w=1.3, g='ground', lo=0)
    F.s(NR(smooth((192, -206), (184, -210))), w=1.3, g='ground', lo=0)
    ear = NR(smooth((140, -280), (138, -300), (146, -306), (150, -284)))
    F.occ(np.vstack([ear, ear[:1]]), g='ground', lo=0)
    F.s(ear, w=1.8, g='ground', lo=0)
    F.wash(np.vstack([ear, ear[:1]]), col, 0.5 * tone, g='ground', lo=0)
    # mane: strands from the crest streaming back, rippling with the stride
    C = _resample(crest, 9)
    for i in range(1, len(C)):
        p = C[i]
        L = 26 + 6 * math.sin(i * 1.7)
        wv = math.sin(TAU * mp * (1 if gait == 'gallop' else 0.5) + i * 0.8) * 6
        q = p + np.array([-L * 0.8, -L * 0.45 + wv])
        m = (p + q) / 2 + np.array([0, -6 + wv * 0.5])
        F.s(smooth(tuple(p), tuple(m), tuple(q)), w=1.6, g='ground', lo=0)
    forelock = NR(smooth((142, -284), (152, -292), (160, -280)))
    F.s(forelock, w=1.4, g='ground', lo=0)
    # tail: a flowing plume
    tr = R([(-110, -168)])[0]
    sw = math.sin(TAU * mp + 1.0) * (14 if gait == 'gallop' else 5)
    lift = 40 if gait == 'gallop' else 0
    tail_a = smooth(tuple(tr), tuple(tr + [-30, -8 - lift * 0.3]), tuple(tr + [-58, 26 - lift * 0.8 + sw]),
                    tuple(tr + [-72, 70 - lift + sw * 1.4]))
    tail_b = smooth(tuple(tr + [-72, 70 - lift + sw * 1.4]), tuple(tr + [-50, 52 - lift * 0.6 + sw]),
                    tuple(tr + [-30, 22 - lift * 0.2]), tuple(tr + [-4, 10]))
    T = np.vstack([tail_a, tail_b[1:]])
    F.occ(T, g='ground', lo=-1)
    F.s(T, w=1.8, g='ground', lo=-1)
    F.wash(T, col, 0.6 * tone, g='ground', lo=-1)
    for k in range(3):
        F.s(smooth(tuple(tr + [-10 - 6 * k, 2]), tuple(tr + [-40 - 4 * k, 24 - lift * 0.5 + sw]),
                   tuple(tr + [-60 + 4 * k, 60 - lift * 0.9 + sw * 1.3])), w=1.0, a=0.5, g='ground', lo=-1)
    # harness: breast band, bridle, the yoke saddle on the withers
    F.anchors['withers'] = tuple(R([(60, -190)])[0])
    F.anchors['mouth'] = tuple(NR([(190, -210)])[0])
    F.anchors['yoke'] = tuple(R([(50, -194)])[0])
    if harness:
        F.s(NR(smooth((150, -276), (164, -246), (186, -214))), w=1.3, g='ground', lo=0)       # cheek strap
        F.s(NR(smooth((166, -236), (196, -228))), w=1.2, g='ground', lo=0)                      # noseband
        F.s(R(smooth((44, -190), (92, -170), (112, -146))), w=1.6, g='ground', lo=0)           # breast band
        F.s(R(smooth((30, -188), (40, -200), (60, -202), (70, -192))), w=1.8, g='ground', lo=0)  # yoke saddle


def _ox_body(F, R, Q, col, phase, gait, tone, horns):
    lw = 2.5
    nod = 0.04 * math.sin(TAU * phase * 2)
    top = [(-118, -126), (-104, -158), (-60, -162), (0, -156), (46, -164), (80, -172)]
    chest = [(122, -110), (112, -84), (86, -74)]
    belly = [(86, -74), (30, -68), (-30, -72), (-86, -80), (-114, -96), (-122, -112), (-118, -126)]
    pv = np.array([96, -140])
    NR = lambda P: rot(np.asarray(P, float), pv, nod)
    crest = NR(smooth((80, -172), (110, -168), (140, -152)))
    head = NR(smooth((140, -152), (150, -150), (168, -124), (182, -96), (184, -84), (172, -80), (160, -90), (144, -100)))
    dew = NR(smooth((144, -100), (130, -86), (122, -110)))
    body = np.vstack([R(smooth(*belly)), R(smooth(*top)), crest, head[1:], dew[1:], R(smooth(*chest))])
    F.occ(body, g='ground', lo=0)
    F.s(R(smooth(*top)), w=lw, g='ground', lo=0)
    F.belly_i = len(F.parts)
    F.s(R(smooth(*chest, *belly[1:])), w=lw, g='ground', lo=0)
    F.s(crest, w=lw, g='ground', lo=0)
    F.s(head, w=lw, g='ground', lo=0)
    F.s(dew, w=lw, g='ground', lo=0)
    F.wash(body, col, 0.5 * tone, g='ground', lo=0)
    F.s(R(smooth((66, -150), (54, -120), (62, -90))), w=1.2, a=0.45, g='ground', lo=0)
    F.s(R(smooth((-60, -150), (-84, -118), (-76, -92))), w=1.2, a=0.45, g='ground', lo=0)
    e = NR([(158, -134)])[0]
    F.ink(ellpoly(e[0], e[1], 3.0, 2.4, 10), g='ground', lo=0, a=0.9)
    F.s(arc(*NR([(178, -90)])[0], 4, 3, 120, 330), w=1.3, g='ground', lo=0)
    ear = NR(smooth((142, -146), (126, -150), (120, -144), (138, -140)))
    F.s(ear, w=1.8, g='ground', lo=0)
    if horns:
        hn = NR(smooth((146, -152), (140, -170), (150, -186), (164, -190)))
        F.s(hn, w=2.8, g='ground', lo=0)
        F.s(hn + np.array([-6, 2]), w=1.6, a=0.7, g='ground', lo=0)
    tr = R([(-118, -124)])[0]
    sw = math.sin(TAU * phase + 1.0) * 4
    F.s(smooth(tuple(tr), tuple(tr + [-10, 30]), tuple(tr + [-12 + sw, 70]), tuple(tr + [-8 + sw, 92])), w=2.0, g='ground', lo=-1)
    F.s(ell(*(tr + [-8 + sw, 96]), 4, 7), w=1.6, g='ground', lo=-1)
    F.anchors['withers'] = tuple(R([(70, -172)])[0])
    F.anchors['yoke'] = tuple(R([(74, -176)])[0])
    F.anchors['mouth'] = tuple(NR([(176, -86)])[0])


def gallop(u, x, y, s=1.0, f=1, layer=50, col=None, speed=2.2, phase0=0.0, seed=3, t_rev=None, gait='gallop'):
    """a galloping horse as dynamic items at time u (speed = strides per second)"""
    F = horse((phase0 + u * speed) % 1.0, gait, col=col)
    return _fig_items(F, x, y, s, f, layer, seed, t_rev, u)


def _fig_items(F, x, y, s, f, layer, seed=7, t_rev=None, u=0.0):
    sk = Sketch(seed)
    sk.on(layer)
    sk.at(t_rev if t_rev is not None else -100.0)
    put(sk, F, x, y, s, f)
    if t_rev is not None:
        # inking stroke by stroke: the washes bleed in while the lines are still being drawn (from 40% of the
        # inking time), so the figure is never a bare wireframe for long
        T = max([it[-2] for it in sk.items if it[0] == 'w'] + [t_rev])
        k = 0.4
        sk.items = [(it[:-2] + (t_rev + (it[-2] - t_rev) * k, min(it[-1], 0.6))) if it[0] == 'w' and T > t_rev else it
                    for it in sk.items]
    return at_time(sk.items, u if t_rev is not None else 1e9)


# ======================================================================= the chariot
def chariot(sk, x, y, s=1.0, f=1, team=2, gold=True, phase=0.0, gait='stand', horse_col=None, wheel_rot=0.0,
            layer=None, outline_only=False, driver=None, passenger=None, reins=True, seed=3):
    """a Greek chariot (light two-wheeled car, six-spoked wheel, curved front rail, pole to the yoke) with its
    team of `team` horses (2 or 4) in profile, facing +x. (x, y) = ground under the wheel's hub (car floor 66 px up). gold=True washes
    the car in gold (Hades, Helios). driver / passenger: Figs (e.g. hades('drive'), helios('drive')) placed
    standing in the car. phase/gait animate the horses (see chariot_dyn). outline_only draws the car as a bare
    outline (the wedding cart overlay, picture-book). Uses layers layer .. layer+50. Returns anchors (frame
    coords): 'car' (car floor centre), 'mouths' (list), 'hands' (driver's hands)."""
    L = sk.layer if layer is None else layer
    X = lambda P: _map(np.asarray(P, float), x, y, s, f)
    hc = horse_col or (DARK if not gold else GOLDW)
    out = {'mouths': []}
    # --- horses (far to near), the pole between them. A team is a PAIR (team >= 2; team=4 also draws the pair: four
    # overlapping horses read as one horse copied): the far horse stands back and up a little, its stride out of step
    # (gallop) or its stance different (standing), its head carried differently. team=0: no horses.
    n = 2 if team >= 2 else (1 if team == 1 else 0)
    # far horse: a touch smaller and set back and up (depth), its stride a third of a cycle out of step with the
    # near one, its head carried high (the near one's nose tucked), mane blown differently: two horses, not a copy
    offs = [(46, -18, 0.36, 0.8, 1, 0.30, 0.95, 0.45), (0, 0, 0.0, 1.0, 0, -0.10, 1.0, 0.0)][-n:] if n else []
    hx0 = 166
    for i, (dx, dy, dp, tone, stc, hu, hs_, mp_) in enumerate(offs):
        ph_ = (phase + dp * (1 if gait != 'stand' else 0)) % 1.0
        H_ = horse(ph_, gait, col=hc, tone=tone, head_up=hu, stance=stc, mane_phase=(ph_ + mp_) % 1.0)
        sk.on(L + 4 + 4 * i)
        hx_, hy_ = x + f * (hx0 + 104 + dx) * s, y + dy * s
        place(sk, H_, hx_, hy_, s * hs_, f)
        out['mouths'].append(tuple(_map(np.array(H_.anchors['mouth']), hx_, hy_, s * hs_, f)))
        if i == max(0, n - 2):
            # the pole and yoke run between the near pair
            sk.on(L + 4 + 4 * i + 2)
            yk = _map(np.array(H_.anchors['yoke']), hx_, hy_, s * hs_, f)
            p0 = X([(56, -70)])[0]
            sk.add(smooth(tuple(p0), tuple((p0 + yk) / 2 + np.array([0, 10 * s])), tuple(yk)), w=3.0 * s ** 0.6)
            sk.add(smooth(tuple(p0 + np.array([0, 5 * s])), tuple((p0 + yk) / 2 + np.array([0, 15 * s])),
                          tuple(yk + np.array([0, 5 * s]))), w=2.0 * s ** 0.6, a=0.8)
    # --- driver and passenger stand in the car (floor at y = -60)
    if driver is not None:
        dxd = -24 if passenger is not None else -6
        sk.on(L + 24)
        put(sk, driver, x + f * dxd * s, y - 66 * s, s, f)
        if 'hand_n' in driver.anchors:
            out['hands'] = [tuple(_map(np.array(driver.anchors[k]), x + f * dxd * s, y - 66 * s, s, f))
                            for k in ('hand_n', 'hand_f') if k in driver.anchors]
    if passenger is not None:
        sk.on(L + 34)
        put(sk, passenger, x + f * 72 * s, y - 76 * s, s, f)
    # --- the car: an open car. A low wicker siding (washed, not solid: the driver's legs and feet show through it,
    # standing on the floor), the curved breastwork rail, the floor beam; the wheel in front
    sk.on(L + 44)
    side = smooth((-44, -66), (-50, -100), (-40, -124), (0, -130), (40, -142), (58, -160), (64, -120), (56, -66))
    rail = smooth((58, -160), (50, -180), (24, -178), (-10, -160), (-34, -136), (-40, -124))
    car = np.vstack([side, [(-44, -66)]])
    Xs = X(car)
    sk.add(X(side), w=2.6 * s ** 0.6)
    sk.add(X(rail), w=2.4 * s ** 0.6)
    sk.add(X(rail + np.array([0.0, 5.0])), w=1.4 * s ** 0.6, a=0.6)
    floor = np.array([(-50, -62), (64, -62), (64, -71), (-50, -71)])
    if not outline_only:
        sk.occ(X(floor))
        sk.wash(X(floor), GOLDW if gold else WOOD, 0.75)
    sk.add(X(seg((-50, -66), (64, -66))), w=3.0 * s ** 0.6)
    sk.add(X(seg((-50, -71), (64, -71))), w=1.6 * s ** 0.6, a=0.8)
    if not outline_only:
        sk.wash(Xs, GOLDW if gold else WOOD, 0.6)
        # the wicker: thin uprights and one rail through the siding
        for k in range(7):
            xk = -38 + 15 * k
            ytop = float(np.interp(xk, [-40, 0, 40, 58], [-124, -130, -142, -160]))
            sk.add(X(seg((xk, -72), (xk + 1.5, ytop + 2))), w=1.0 * s ** 0.6, a=0.55)
        sk.add(X(smooth((-46, -96), (8, -100), (62, -106))), w=1.1 * s ** 0.6, a=0.6)
    sk.on(L + 46)
    _wheel(sk, X, s, gold and not outline_only, wheel_rot, outline_only)
    out['car'] = tuple(X([(0, -66)])[0])
    # --- reins from the driver's hands to the mouths
    if reins and driver is not None and 'hands' in out:
        # one pair of reins in each fist: the near hand holds the near horse's, the far hand the far horse's; each
        # rein leaves from inside the fist (not from a point in the air ahead of it)
        sk.on(L + 48)
        hs = [np.array(h_) for h_ in out['hands']]
        nm = len(out['mouths'])
        for j, m in enumerate(out['mouths']):
            m = np.array(m)
            h = hs[0] if (j == nm - 1 or len(hs) == 1) else hs[-1]
            d = m - h
            h = h + d / max(1e-6, np.hypot(*d)) * 4 * s       # start just inside the fist's front edge
            sag = np.array([0, 16 * s])
            sk.add(smooth(tuple(h), tuple((h + m) / 2 + sag), tuple(m)), w=1.2 * s ** 0.6, a=0.85)
    return out


def _wheel(sk, X, s, gold, rot_a, outline_only):
    c = np.array([0.0, -62.0])
    R0 = 60.0
    rim = arc(c[0], c[1], R0, R0, 0, 360, 60)
    rim2 = arc(c[0], c[1], R0 - 7, R0 - 7, 0, 360, 60)
    if not outline_only:
        sk.occ(X(rim))
    sk.add(X(rim), w=3.0 * s ** 0.6)
    sk.add(X(rim2), w=1.8 * s ** 0.6)
    if not outline_only:
        sk.wash(X(np.vstack([rim, rim2[::-1]])), GOLDW if gold else WOOD, 0.55)
    for k in range(6):
        a = rot_a + k * TAU / 6
        d = np.array([math.cos(a), math.sin(a)])
        nn = np.array([-d[1], d[0]])
        p0, p1 = c + d * 8, c + d * (R0 - 7)
        sk.add(X(seg(p0 + nn * 2.2, p1 + nn * 2.8)), w=1.6 * s ** 0.6)
        sk.add(X(seg(p0 - nn * 2.2, p1 - nn * 2.8)), w=1.6 * s ** 0.6)
    sk.add(X(ell(c[0], c[1], 9, 9)), w=2.2 * s ** 0.6)
    sk.add(X(ell(c[0], c[1], 3, 3)), w=1.8 * s ** 0.6)
    if not outline_only:
        sk.wash(X(ellpoly(c[0], c[1], 9, 9)), GOLDW if gold else WOOD, 0.7)


def chariot_dyn(u, x, y, s=1.0, f=1, team=2, gold=True, layer=50, speed=2.2, gait='gallop', horse_col=None,
                driver=None, passenger=None, seed=3, t_rev=None, outline_only=False):
    """chariot() as dynamic items at time u: horses galloping (speed strides/s), the wheel turning. x and y may
    be numbers or functions of u (to drive it across the frame). driver / passenger may be Figs or functions of u
    returning Figs."""
    xx = x(u) if callable(x) else x
    yy = y(u) if callable(y) else y
    dv = driver(u) if callable(driver) else driver
    pv = passenger(u) if callable(passenger) else passenger
    sk = Sketch(seed)
    sk.at(t_rev if t_rev is not None else -100.0)
    chariot(sk, xx, yy, s, f, team, gold, phase=(u * speed) % 1.0, gait=gait, horse_col=horse_col,
            wheel_rot=-u * speed * 2.4 * f, layer=layer, driver=dv, passenger=pv, outline_only=outline_only)
    return at_time(sk.items, u if t_rev is not None else 1e9)


# ======================================================================= props drawn straight into a Sketch
def _put_fig(sk, G, x, y, s, f, layer=None):
    if layer is not None:
        sk.on(layer)
    for p in G.parts:
        p['g'] = 'body'
    return place(sk, G, x, y, s, f)


def _new():
    G = Fig()
    G.anchors = {}
    return G


def stool(sk, x, y, s=1.0, f=1, fleece=False, layer=None):
    """a four-legged stool (diphros), seat 84 px high at s=1; fleece=True lays a fleece over it (the stranger's
    seat in the house of Celeus)"""
    G = _new()
    _seat(G, 'fleece' if fleece else 'stool', -84.0, lo=0)
    return _put_fig(sk, G, x, y, s, f, layer)


def couch(sk, x, y, s=1.0, f=1, layer=None):
    """a couch (kline) with a scrolled headrest at the left (-x) end; seat 84 px high"""
    G = _new()
    _seat(G, 'couch', -84.0, lo=0)
    return _put_fig(sk, G, x, y, s, f, layer)


def throne_prop(sk, x, y, s=1.0, f=1, layer=None, footstool=True):
    """an empty throne (seat 84 px high, back to the left)"""
    G = _new()
    throne(G, -84.0, lo=0, footstool=footstool)
    return _put_fig(sk, G, x, y, s, f, layer)


def sceptre(sk, x, y, h=320, s=1.0, f=1, finial='plain', layer=None):
    """a sceptre standing upright from (x, y), h tall; finial plain | flower"""
    G = _new()
    _sceptre(G, (0, -h * 0.5), 0.0, -h, lo=0, finial=finial)
    return _put_fig(sk, G, x, y, s, f, layer)


def infant(sk, x, y, s=1.0, ang=0.0, f=1, layer=None):
    """the swaddled infant Demophon, centred at (x, y), 44 px long at s=1, head toward +x (f=-1 flips)"""
    G = _new()
    _infant(G, (0, 0), ang, 1.0, lo=0)
    return _put_fig(sk, G, x, y, s, f, layer)


def water_jar(sk, x, y, s=1.0, f=1, layer=None):
    """a bronze hydria standing on the ground at (x, y), about 62 px tall at s=1"""
    G = _new()
    _jar(G, (0, -28), 1.0, lo=0)
    return _put_fig(sk, G, x, y, s, f, layer)


def basket(sk, x, y, s=1.0, f=1, full=True, spilled=False, layer=None):
    """a wicker flower basket, rim centre at (x, y). spilled=True: tipped over, flowers scattered (the empty meadow)"""
    G = _new()
    if spilled:
        _basket(G, (0, 0), 1.0, lo=0, full=False, ang=1.2)
        rng = np.random.default_rng(12)
        for k in range(9):
            px, py = 26 + k * 9 + rng.uniform(-5, 5), 14 + rng.uniform(-6, 8)
            _bloom(G, px, py, 5.5, [CREAMW, OCHRE, TERRA, SAGE][k % 4], lo=1, petals=5 + k % 2)
    else:
        _basket(G, (0, 0), 1.0, lo=0, full=full)
    return _put_fig(sk, G, x, y, s, f, layer)


def _bloom(G, x, y, r, col, lo=0, petals=5, cup=False, g='ground', lw=1.1):
    P = []
    for k in range(petals * 2 + 1):
        a = math.pi * k / petals - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.45
        P.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    P = smooth(*P)
    G.occ(P, g=g, lo=lo)
    G.s(P, w=lw, g=g, lo=lo)
    G.wash(P, col, 0.6, g=g, lo=lo)
    if cup:
        G.s(ell(x, y, r * 0.32, r * 0.32), w=lw, g=g, lo=lo)
        G.wash(ellpoly(x, y, r * 0.3, r * 0.3, 10), OCHRE, 0.7, g=g, lo=lo)


def cup(sk, x, y, s=1.0, f=1, kind='kylix', layer=None):
    """a drinking cup: kind 'kylix' (wide shallow cup on a stem, two handles) or 'skyphos' (deep cup).
    (x, y) = the foot on the table"""
    G = _new()
    if kind == 'kylix':
        bowl = smooth((-34, -26), (-30, -14), (-14, -8), (0, -7), (14, -8), (30, -14), (34, -26))
        P = np.vstack([bowl, [(34, -26), (-34, -26)]])
        G.occ(P, g='ground', lo=0)
        G.s(bowl, w=2.0, g='ground', lo=0)
        G.s(ell(0, -26, 34, 4), w=1.8, g='ground', lo=0)
        G.s(smooth((-3, -7), (-3, -2), (-12, 0), (12, 0), (3, -2), (3, -7)), w=1.8, g='ground', lo=0)
        for sg in (-1, 1):
            G.s(smooth((sg * 30, -22), (sg * 44, -24), (sg * 40, -16), (sg * 28, -16)), w=1.6, g='ground', lo=0)
        G.wash(P, TERRA, 0.55, g='ground', lo=0)
        G.s(smooth((-28, -19), (0, -14), (28, -19)), w=1.0, a=0.6, g='ground', lo=0)
    else:
        body = smooth((-20, -40), (-20, -20), (-14, -4), (0, 0), (14, -4), (20, -20), (20, -40))
        P = np.vstack([body, [(20, -40), (-20, -40)]])
        G.occ(P, g='ground', lo=0)
        G.s(body, w=2.0, g='ground', lo=0)
        G.s(ell(0, -40, 20, 3.5), w=1.8, g='ground', lo=0)
        for sg in (-1, 1):
            G.s(smooth((sg * 19, -34), (sg * 30, -34), (sg * 19, -28)), w=1.6, g='ground', lo=0)
        G.wash(P, TERRA, 0.55, g='ground', lo=0)
    return _put_fig(sk, G, x, y, s, f, layer)


def bowl(sk, x, y, s=1.0, f=1, contents=None, layer=None):
    """a wide earthenware bowl (the kykeon bowl), foot at (x, y). contents: None | 'barley' | 'water' | 'mint' |
    'kykeon' (all three) — drawn in on top"""
    G = _new()
    body = smooth((-60, -46), (-56, -24), (-36, -6), (0, -2), (36, -6), (56, -24), (60, -46))
    P = np.vstack([body, [(60, -46), (-60, -46)]])
    G.occ(P, g='ground', lo=0)
    G.s(body, w=2.4, g='ground', lo=0)
    G.s(ell(0, -46, 60, 9), w=2.0, g='ground', lo=0)
    G.s(smooth((-14, -2), (-16, 2), (16, 2), (14, -2)), w=2.0, g='ground', lo=0)
    G.wash(P, TERRA, 0.5, g='ground', lo=0)
    for k in range(5):
        G.s(seg((-44 + 22 * k, -30), (-40 + 22 * k, -22)), w=1.2, a=0.5, g='ground', lo=0)
    G.s(smooth((-58, -34), (0, -26), (58, -34)), w=1.0, a=0.5, g='ground', lo=0)
    c = contents
    if c in ('water', 'kykeon'):
        G.wash(ellpoly(0, -46, 54, 6.5, 30), SEA, 0.5, g='ground', lo=1)
        G.s(arc(0, -46, 40, 4, 200, 340), w=1.0, a=0.6, g='ground', lo=1)
    if c in ('barley', 'kykeon'):
        rng = np.random.default_rng(4)
        for k in range(14):
            px, py = rng.uniform(-40, 40), -46 + rng.uniform(-4, 3)
            G.s(ell(px, py, 2.8, 1.6), w=1.0, g='ground', lo=2)
            G.wash(ellpoly(px, py, 2.8, 1.6, 8), OCHRE, 0.8, g='ground', lo=2)
    if c in ('mint', 'kykeon'):
        for k, (px, a) in enumerate(((-18, -0.5), (4, 0.1), (24, 0.6))):
            st = np.array([px, -48])
            d = np.array([math.sin(a), -math.cos(a)])
            G.s(seg(st, st + d * 34), w=1.3, g='ground', lo=3)
            for j in range(3):
                q = st + d * (10 + 9 * j)
                for sg in (-1, 1):
                    nn = np.array([-d[1], d[0]]) * sg
                    leaf = smooth(tuple(q), tuple(q + nn * 7 + d * 3), tuple(q + nn * 10 + d * 8), tuple(q + d * 4), tuple(q))
                    G.occ(leaf, g='ground', lo=3)
                    G.s(leaf, w=1.0, g='ground', lo=3)
                    G.wash(leaf, LEAF, 0.6, g='ground', lo=3)
    return _put_fig(sk, G, x, y, s, f, layer)


def cradle(sk, x, y, s=1.0, f=1, infant_in=True, glow=0.0, layer=None):
    """the winnowing-basket cradle (liknon): a scoop of wicker open at one end, the swaddled infant inside.
    glow > 0 adds a pale gold light round it (part 29)"""
    G = _new()
    P = smooth((-70, -40), (-74, -14), (-50, 0), (40, 0), (70, -12), (78, -30), (60, -26), (30, -30), (-40, -36), (-70, -40))
    G.occ(P, g='ground', lo=0)
    G.s(P, w=2.2, g='ground', lo=0)
    G.wash(P, OCHRE, 0.5, g='ground', lo=0)
    for k in range(6):
        G.s(smooth((-60 + 22 * k, -34 + 2 * k), (-56 + 22 * k, -16), (-52 + 22 * k, -2)), w=1.0, a=0.5, g='ground', lo=0)
    if infant_in:
        _infant(G, (0, -30), -0.05, 1.1, lo=-1)
    _put_fig(sk, G, x, y, s, f, layer)
    if glow > 0:
        sk.glow(ellpoly(x, y - 30 * s, 120 * s, 70 * s, 24), a=glow)
        sk.wash(ellpoly(x, y - 30 * s, 100 * s, 54 * s, 24), GOLDW, 0.25 * glow)


def pithos(sk, x, y, s=1.0, f=1, sunk=0.0, layer=None):
    """a tall storage jar for grain (pithos), about 230 px tall at s=1; sunk = fraction buried (the line of the
    ground is the caller's)"""
    G = _new()
    P = smooth((-30, -228), (-34, -214), (-60, -190), (-84, -130), (-82, -60), (-56, -12), (0, 0), (56, -12), (82, -60),
               (84, -130), (60, -190), (34, -214), (30, -228))
    G.occ(np.vstack([P, P[:1]]), g='ground', lo=0)
    G.s(P, w=2.6, g='ground', lo=0)
    G.s(ell(0, -228, 30, 6), w=2.2, g='ground', lo=0)
    G.wash(P, TERRA, 0.5, g='ground', lo=0)
    for yy in (-170, -150):
        G.s(smooth((-74, yy), (0, yy + 8), (74, yy)), w=1.4, a=0.7, g='ground', lo=0)
    G.s(wave(-70, 70, -160, 3, 22), w=1.2, a=0.6, g='ground', lo=0)
    G.s(smooth((-60, -100), (-66, -60), (-50, -24)), w=1.2, a=0.4, g='ground', lo=0)
    return _put_fig(sk, G, x, y, s, f, layer)


def owl(sk, x, y, s=1.0, f=1, layer=None):
    """a small owl perched (Ascalaphus' fate), feet at (x, y), about 70 px tall at s=1, three-quarter face"""
    G = _new()
    body = smooth((-18, 0), (-24, -26), (-20, -52), (-8, -64), (10, -64), (22, -50), (24, -24), (16, 0))
    G.occ(body, g='ground', lo=0)
    G.s(body, w=2.0, g='ground', lo=0)
    G.wash(body, UMBERW, 0.5, g='ground', lo=0)
    head = smooth((-20, -50), (-22, -70), (-14, -80), (-6, -72), (6, -72), (14, -80), (22, -70), (20, -50))
    G.occ(np.vstack([head, head[:1]]), g='ground', lo=1)
    G.s(head, w=2.0, g='ground', lo=1)
    G.wash(head, UMBERW, 0.5, g='ground', lo=1)
    for ex in (-8, 8):
        G.s(ell(ex, -60, 6.5, 6.5), w=1.6, g='ground', lo=1)
        G.wash(ellpoly(ex, -60, 6, 6, 12), CREAMW, 0.8, g='ground', lo=1)
        G.ink(ellpoly(ex, -60, 2.4, 2.4, 10), g='ground', lo=1)
    G.s(smooth((-2, -56), (0, -50), (2, -56)), w=1.6, g='ground', lo=1)
    G.s(smooth((-18, -40), (-8, -20), (-12, 0)), w=1.4, g='ground', lo=0)       # wing
    for k in range(3):
        for j in range(3):
            G.s(arc(-4 + 7 * j, -38 + 9 * k, 3, 2, 20, 160), w=1.0, a=0.6, g='ground', lo=0)
    for fx in (-6, 6):
        G.s(smooth((fx - 4, 2), (fx, -2), (fx + 4, 2)), w=1.4, g='ground', lo=0)
    return _put_fig(sk, G, x, y, s, f, layer)


def _seabird_fig(wing=0.0):
    """a gull-like seabird in flight facing +x; wing -1 (down) .. +1 (up)"""
    G = _new()
    body = smooth((-34, 2), (-10, -4), (20, -4), (34, 0), (20, 6), (-10, 8), (-34, 2))
    G.occ(body, g='ground', lo=1)
    G.s(body, w=1.8, g='ground', lo=1)
    G.wash(body, CREAMW, 0.6, g='ground', lo=1)
    G.s(smooth((34, 0), (44, 2), (36, 4)), w=1.6, g='ground', lo=1)
    G.ink(ellpoly(28, -1, 1.6, 1.6, 8), g='ground', lo=1)
    G.s(smooth((-34, 2), (-46, -2), (-44, 6), (-34, 4)), w=1.4, g='ground', lo=1)
    for k, sgn in enumerate((1, 0.7)):
        tip = (-20 - 6 * k, -40 * wing * sgn - 6)
        elbow = (2 - 4 * k, -18 * wing * sgn - 6)
        Wg = smooth((10, -3), elbow, tip, (-22 - 6 * k, -30 * wing * sgn), (-8 - 4 * k, -12 * wing * sgn), (-6, -1))
        lo = 2 if k == 0 else 0
        G.occ(Wg, g='ground', lo=lo)
        G.s(Wg, w=1.6, g='ground', lo=lo)
        G.wash(Wg, STONE, 0.5, g='ground', lo=lo)
    return G


def seabird(sk, x, y, s=1.0, f=1, wing=0.3, layer=None):
    """a seabird in flight at (x, y) (its body), about 90 px wingspan at s=1"""
    return _put_fig(sk, _seabird_fig(wing), x, y, s, f, layer)


def seabird_dyn(u, x, y, s=1.0, f=1, layer=60, flap=2.4, seed=5):
    """a flapping seabird as dynamic items at time u (x, y may be functions of u)"""
    xx = x(u) if callable(x) else x
    yy = y(u) if callable(y) else y
    wing = math.sin(TAU * flap * u)
    return _fig_items(_seabird_fig(wing), xx, yy - 6 * wing * s, s, f, layer, seed)


def oxen_and_plough(sk, x, y, s=1.0, f=1, phase=0.0, gait='stand', ploughman=True, layer=None, seed=3):
    """two oxen yoked to a wooden plough with a ploughman (a girl(role='lord') rig, bent to the handle), facing +x.
    (x, y) = the plough's share in the furrow. phase/gait animate (see plod). Layers layer .. layer+40."""
    L = sk.layer if layer is None else layer
    X = lambda P: _map(np.asarray(P, float), x, y, s, f)
    ox_x = 250
    for i, (dx, dy, tone, dp) in enumerate(((22, -10, 0.85, 0.25), (0, 0, 1.0, 0.0))):
        O = horse((phase + dp) % 1.0, gait, kind='ox', tone=tone, col=[(170, 146, 112), (184, 160, 124)][i])
        sk.on(L + 10 + 6 * i)
        place(sk, O, x + f * (ox_x + dx) * s, y + dy * s, s, f)
        if i == 0:
            yk = _map(np.array(O.anchors['yoke']), x + f * (ox_x + dx) * s, y + dy * s, s, f)
    # yoke beam over the necks, the plough beam back to the share (between the two oxen), the handle
    sk.on(L + 13)
    yb = X([(ox_x + 70, -176)])[0]
    sk.add(X(smooth((ox_x + 50, -186), (ox_x + 80, -192), (ox_x + 96, -180))), w=3.4 * s ** 0.6)
    beam = smooth((0, -10), (60, -40), (160, -110), (ox_x + 74, -178))
    sk.add(X(beam), w=3.0 * s ** 0.6)
    sk.add(X(beam + np.array([0, 5])), w=1.8 * s ** 0.6, a=0.8)
    share = np.array([(-6, 0), (30, -4), (6, -18), (-10, -14)])
    sk.occ(X(share))
    sk.add(X(np.vstack([share, share[:1]])), w=2.2 * s ** 0.6)
    sk.wash(X(share), DARK, 0.55)
    handle = smooth((-4, -14), (-30, -70), (-52, -112))
    sk.add(X(handle), w=2.8 * s ** 0.6)
    sk.wash(X(np.vstack([beam, (beam + [0, 5])[::-1]])), WOOD, 0.6)
    # the furrow behind the share
    sk.on(L)
    sk.add(X(smooth((-260, 6), (-120, 4), (-10, 2))), w=1.6 * s ** 0.6, a=0.6)
    sk.add(X(smooth((-240, 12), (-110, 10), (-6, 8))), w=1.2 * s ** 0.6, a=0.45)
    if ploughman:
        st = math.sin(TAU * phase) * 0.35 if gait != 'stand' else 0.2
        P_ = girl('walk', role='lord', variant=1, stride=st, lift=(max(0, 6 * math.sin(TAU * phase)), max(0, -6 * math.sin(TAU * phase))),
                  bow=0.32, arm_n=_A((40, -118), 'grip'), arm_f=_A((34, -124), 'grip'))
        sk.on(L + 30)
        put(sk, P_, x + f * (-96) * s, y + 2 * s, s * 0.95, f)


def plod(u, x, y, s=1.0, f=1, layer=50, speed=0.45, ploughman=True, seed=3, t_rev=None):
    """oxen and plough as dynamic items at time u, plodding (speed = steps per second); x may be a function of u"""
    xx = x(u) if callable(x) else x
    sk = Sketch(seed)
    sk.at(t_rev if t_rev is not None else -100.0)
    oxen_and_plough(sk, xx, y, s, f, phase=(u * speed) % 1.0, gait='plod', ploughman=ploughman, layer=layer)
    return at_time(sk.items, u if t_rev is not None else 1e9)


def wheat(sk, x, y, h=160, n_ears=5, bent=False, barren=False, s=1.0, f=1, sway=0.0, seed=0, layer=None):
    """a clump of wheat growing from (x, y): n_ears stalks about h tall with ears and awns. bent=True: ripe heads
    nodding; barren=True: dry stalks, empty ears, a grey-brown wash (the year without bread). sway: wind lean
    (radians, animate it for wind)."""
    G = _new()
    rng = np.random.default_rng(seed)
    col = OCHRE if not barren else (168, 150, 126)
    for k in range(n_ears):
        a0 = (k - (n_ears - 1) / 2) * 0.12 + rng.uniform(-0.05, 0.05) + sway
        hh = h * rng.uniform(0.82, 1.0)
        base = np.array([(k - (n_ears - 1) / 2) * 3.0, 0])
        bend = (0.9 if bent else 0.15) * (1 if a0 >= 0 else -1) * (0.6 + 0.4 * abs(a0) / 0.4)
        top = base + hh * np.array([math.sin(a0), -math.cos(a0)])
        mid = base + hh * 0.55 * np.array([math.sin(a0), -math.cos(a0)])
        stalk = smooth(tuple(base), tuple(mid), tuple(top))
        G.s(stalk, w=1.3, a=0.85, g='ground', lo=0)
        # a leaf or two
        j = int(len(stalk) * 0.35)
        q = stalk[j]
        sg = 1 if k % 2 else -1
        G.s(smooth(tuple(q), tuple(q + np.array([sg * 14, -10])), tuple(q + np.array([sg * 26, 4]))), w=1.1, a=0.7, g='ground', lo=0)
        if barren:
            ear_a = math.atan2(top[1] - mid[1], top[0] - mid[0]) + (0.9 if rng.uniform() < 0.5 else 0.3) * (1 if a0 >= 0 else -1)
            _wheat_ear(G, top, ear_a, h * 0.30, lw=1.0, g='ground', lo=1, a=0.6, col=col, wash=0.35)
        else:
            ear_a = math.atan2(top[1] - mid[1], top[0] - mid[0]) + bend
            _wheat_ear(G, top - np.array([math.sin(a0), -math.cos(a0)]) * h * 0.16, ear_a, h * 0.44, lw=1.2, g='ground',
                       lo=1, col=col, wash=0.6)
    return _put_fig(sk, G, x, y, s, f, layer)


def narcissus(sk, x, y, s=1.0, f=1, blooms=100, layer=None, seed=8, sway=0.0, glow=True):
    """the narcissus (part 14): one bulb-root, a fountain of stems, each carrying a cluster of pale blooms (six
    cream petals round a small ochre cup; never red) - about `blooms` heads in all - and long strap leaves.
    (x, y) = the bulb's neck at the ground line; about 330 px tall at s=1. sway leans the crown (wind, ripple).
    glow=True lays a faint white lift behind the crown so it reads luminous. Returns dict(root, crown)."""
    G = _new()
    rng = np.random.default_rng(seed)
    # the bulb and its roots (a little below the ground line)
    bulb = smooth((-3, -20), (-9, -10), (-19, 4), (-17, 16), (-6, 22), (6, 22), (17, 16), (19, 4), (9, -10), (3, -20))
    G.occ(np.vstack([bulb, bulb[:1]]), g='ground', lo=0)
    G.s(bulb, w=1.6, g='ground', lo=0)
    G.wash(bulb, CREAMW, 0.6, g='ground', lo=0)
    G.s(smooth((-8, 18), (-2, -4), (2, -16)), w=1.0, a=0.5, g='ground', lo=0)
    for k in range(7):
        a = math.radians(60 + k * 10)
        G.s(smooth((0, 22), (math.cos(a) * 16, 22 + math.sin(a) * 14), (math.cos(a) * 26, 22 + math.sin(a) * 26)), w=0.9,
            a=0.5, g='ground', lo=0)
    # strap leaves
    for k in range(10):
        a = (k - 4.5) * 0.17 + rng.uniform(-0.04, 0.04)
        L = rng.uniform(120, 175)
        tip = np.array([math.sin(a) * L * 0.95 + sway * 20, -math.cos(a) * L - 14])
        mid = tip * 0.5 + np.array([math.sin(a) * 14, -4])
        A = smooth((-3, -12), tuple(mid + [-4, 0]), tuple(tip))
        B = smooth(tuple(tip), tuple(mid + [5, 0]), (3, -12))
        P = np.vstack([A, B[1:]])
        G.occ(P, g='ground', lo=1)
        G.s(P, w=1.1, a=0.8, g='ground', lo=1)
        G.wash(P, LEAF, 0.5, g='ground', lo=1)
    # stems and flower clusters
    nst = max(8, blooms // 3)
    heads = []
    for i in range(nst):
        t = (i + 0.5) / nst
        ang = (t - 0.5) * 1.5 + rng.uniform(-0.06, 0.06)
        L = rng.uniform(210, 320) * (1 - 0.25 * abs(t - 0.5))
        tip = np.array([math.sin(ang) * L * 0.75 + sway * L * 0.25, -math.cos(ang) * L - 14])
        mid = np.array([math.sin(ang) * L * 0.3, -L * 0.5 - 14])
        stem = smooth((rng.uniform(-2, 2), -14), tuple(mid), tuple(tip))
        G.s(stem, w=1.0, a=0.42, g='ground', lo=2)
        k_ = 3 if i % 4 else 2
        for j in range(k_):
            aj = -math.pi / 2 + (j - (k_ - 1) / 2) * 0.9 + rng.uniform(-0.25, 0.25)
            pedicel = rng.uniform(10, 18)
            c = tip + pedicel * np.array([math.cos(aj), math.sin(aj)])
            G.s(seg(tip, c), w=0.8, a=0.4, g='ground', lo=2)
            heads.append((c[1], c[0], rng.uniform(8.5, 11.0), rng.uniform(0, TAU), rng.uniform(0.6, 1.0), rng.uniform(-0.6, 0.6)))
    heads.sort()          # top (back) first: lower blooms overlap them
    if glow:
        hx = np.array([h[1] for h in heads])
        hy = np.array([h[0] for h in heads])
        G.wash(ellpoly(hx.mean(), hy.mean(), (hx.max() - hx.min()) * 0.66, (hy.max() - hy.min()) * 0.76, 30), HIC_, 0.22,
               g='ground', lo=1)
    nh = len(heads)
    for i, (py, px, r, rot0, sq, tilt) in enumerate(heads):
        lo = 3 + (i * 4) // max(1, nh)
        Pt = []
        for k in range(13):
            a = rot0 + math.pi * k / 6
            rr = r * (1.0 if k % 2 == 0 else 0.5)
            Pt.append((rr * math.cos(a), rr * math.sin(a) * sq))
        Pt = rot(smooth(*Pt), (0, 0), tilt) + np.array([px, py])
        G.occ(Pt, g='ground', lo=lo)
        G.s(Pt, w=0.95, a=0.6, g='ground', lo=lo)
        G.wash(Pt, HIC_, 0.95, g='ground', lo=lo)
        G.wash(Pt, CREAMW, 0.35, g='ground', lo=lo)
        cc = np.array([px, py]) + np.array([math.sin(tilt), -math.cos(tilt)]) * r * 0.08
        G.s(ell(cc[0], cc[1], r * 0.26, r * 0.26 * sq), w=0.9, a=0.6, g='ground', lo=lo)
        G.wash(ellpoly(cc[0], cc[1], r * 0.26, r * 0.26 * sq, 10), OCHRE, 0.45, g='ground', lo=lo)
    _put_fig(sk, G, x, y, s, f, layer)
    return dict(root=(x, y), crown=(x, y - 300 * s))


FLOWER_COL = {'rose': TERRA, 'crocus': OCHRE, 'violet': WINE, 'iris': UMBERW, 'hyacinth': WINE}


def flowers(sk, x, y, kind='rose', s=1.0, f=1, n=1, spread=60, h=70, seed=0, layer=None):
    """small meadow flowers of one kind (rose | crocus | violet | iris | hyacinth), n stems around (x, y) on the
    ground, about h tall. Earth colours only (rose terracotta, crocus ochre, violet and hyacinth wine, iris umber)."""
    G = _new()
    rng = np.random.default_rng(seed + hash(kind) % 97)
    col = FLOWER_COL[kind]
    for i in range(n):
        bx = (i - (n - 1) / 2) * spread / max(1, n - 1) * 2 if n > 1 else 0.0
        bx += rng.uniform(-6, 6)
        hh = h * rng.uniform(0.8, 1.1)
        a = rng.uniform(-0.15, 0.15)
        top = np.array([bx + math.sin(a) * hh, -hh])
        G.s(smooth((bx, 0), (bx + math.sin(a) * hh * 0.4, -hh * 0.5), tuple(top)), w=1.1, g='ground', lo=0)
        for sg in (-1, 1):
            q = np.array([bx + math.sin(a) * hh * 0.25, -hh * 0.25])
            leaf = smooth(tuple(q), tuple(q + [sg * 8, -6]), tuple(q + [sg * 16, -2]), tuple(q + [sg * 6, 0]), tuple(q))
            G.occ(leaf, g='ground', lo=0)
            G.s(leaf, w=1.0, g='ground', lo=0)
            G.wash(leaf, LEAF, 0.5, g='ground', lo=0)
        cx, cy = top
        if kind == 'rose':
            P = ellpoly(cx, cy, 9, 8, 20)
            G.occ(P, g='ground', lo=1)
            G.s(arc(cx, cy, 9, 8, 0, 360, 20), w=1.2, g='ground', lo=1)
            t = np.linspace(0, 3 * math.pi, 26)
            rr = (1 - t / (3.4 * math.pi)) * 6
            G.s(np.stack([cx + rr * np.cos(t), cy + 0.85 * rr * np.sin(t)], 1), w=1.0, a=0.75, g='ground', lo=1)
            G.wash(P, col, 0.6, g='ground', lo=1)
        elif kind == 'crocus':
            P = smooth((cx - 6, cy + 6), (cx - 8, cy - 6), (cx - 4, cy - 14), (cx, cy - 8), (cx + 4, cy - 14), (cx + 8, cy - 6),
                       (cx + 6, cy + 6), (cx, cy + 9), (cx - 6, cy + 6))
            G.occ(P, g='ground', lo=1)
            G.s(P, w=1.2, g='ground', lo=1)
            G.s(seg((cx, cy - 6), (cx, cy + 6)), w=0.9, a=0.6, g='ground', lo=1)
            G.wash(P, col, 0.65, g='ground', lo=1)
        elif kind == 'violet':
            _bloom(G, cx, cy, 6.5, col, lo=1, petals=5, lw=1.0)
            G.ink(ellpoly(cx, cy, 1.4, 1.4, 6), g='ground', lo=1, a=0.6)
        elif kind == 'iris':
            P = smooth((cx, cy + 4), (cx - 10, cy + 2), (cx - 12, cy + 12), (cx - 4, cy + 8), (cx, cy - 2), (cx + 4, cy + 8),
                       (cx + 12, cy + 12), (cx + 10, cy + 2), (cx, cy + 4))
            up = smooth((cx - 4, cy), (cx - 6, cy - 12), (cx, cy - 18), (cx + 6, cy - 12), (cx + 4, cy))
            for Q in (up, P):
                G.occ(Q, g='ground', lo=1)
                G.s(Q, w=1.1, g='ground', lo=1)
                G.wash(Q, col, 0.55, g='ground', lo=1)
        elif kind == 'hyacinth':
            for j in range(7):
                yy = cy + 6 - j * 5
                for sg in (-1, 1):
                    if j == 6 and sg > 0:
                        continue
                    bx2 = cx + sg * (5 - j * 0.4)
                    bell = smooth((bx2 - 2.5, yy - 2), (bx2 - 3, yy + 2), (bx2, yy + 3.5), (bx2 + 3, yy + 2), (bx2 + 2.5, yy - 2))
                    G.s(bell, w=0.9, g='ground', lo=1)
                    G.wash(ellpoly(bx2, yy, 3.2, 3.2, 8), col, 0.6, g='ground', lo=1)
    return _put_fig(sk, G, x, y, s, f, layer)


def roman_bust(sk, x, y, s=1.0, f=1, layer=None):
    """a marble portrait bust of an older Roman (for the Cicero caption) on a small pedestal, about 300 px tall
    at s=1, (x, y) = the foot of the pedestal. Stone-washed, blank eyes like sculpture."""
    G = _new()
    ped = np.array([(-40, 0), (40, 0), (34, -14), (18, -20), (14, -56), (30, -64), (-30, -64), (-14, -56), (-18, -20), (-34, -14)])
    G.occ(ped, g='ground', lo=0)
    G.s(np.vstack([ped, ped[:1]]), w=2.0, g='ground', lo=0)
    G.wash(ped, STONE, 0.5, g='ground', lo=0)
    chest = smooth((-90, -64), (-88, -110), (-60, -140), (-20, -150), (30, -148), (70, -132), (92, -100), (90, -64))
    G.occ(np.vstack([chest, [(90, -64), (-90, -64)]]), g='ground', lo=1)
    G.s(chest, w=2.2, g='ground', lo=1)
    G.s(seg((-90, -64), (90, -64)), w=2.0, g='ground', lo=1)
    G.wash(np.vstack([chest, [(90, -64), (-90, -64)]]), STONE, 0.5, g='ground', lo=1)
    for k in range(4):
        G.s(smooth((-60 + 30 * k, -136 + 4 * k), (-50 + 32 * k, -100), (-56 + 34 * k, -70)), w=1.2, a=0.5, g='ground', lo=1)
    # the head: older man, receding hair, firm mouth (profile from the figure head)
    sub = _new()
    hd = _head(sub, 14, -220, 52, 1, 'man', 'stern', lo=2, g='ground', skin=STONE, lw=2.2)
    sub.s(smooth(hd['H'](0.40, -0.74), hd['H'](-0.1, -0.98), hd['H'](-0.7, -0.7), hd['H'](-0.86, -0.2)), w=1.4, a=0.6,
          g='ground', lo=2)
    for k in range(3):
        sub.s(smooth(hd['H'](-0.2 - 0.2 * k, -0.86 + 0.1 * k), hd['H'](-0.5 - 0.15 * k, -0.5 + 0.12 * k)), w=1.0, a=0.45,
              g='ground', lo=2)
    sub.s(smooth(hd['H'](0.5, -0.5), hd['H'](0.7, -0.52)), w=1.1, a=0.5, g='ground', lo=2)
    sub.s(smooth(hd['H'](0.78, 0.36), hd['H'](0.72, 0.5)), w=1.1, a=0.5, g='ground', lo=2)
    G.parts += sub.parts
    neck = np.array([(-14, -150), (-10, -186), (40, -182), (46, -148)])
    G.occ(neck, g='ground', lo=1)
    G.s(seg((-14, -150), (-10, -186)), w=2.0, g='ground', lo=1)
    G.s(seg((46, -148), (42, -176)), w=2.0, g='ground', lo=1)
    G.wash(neck, STONE, 0.5, g='ground', lo=1)
    return _put_fig(sk, G, x, y, s, f, layer)


def radiance(sk, x, y, r0=60, r1=420, n=28, s=1.0, a=0.8, layer=None, glow=0.9, seed=2):
    """rays of light from (x, y) (Demeter revealed, part 32): fine ink rays plus a GLOW light and a gold wash"""
    if layer is not None:
        sk.on(layer)
    rng = np.random.default_rng(seed)
    sk.glow(ellpoly(x, y, r1 * 0.75 * s, r1 * 0.75 * s, 40), a=glow)
    sk.wash(ellpoly(x, y, r1 * 0.55 * s, r1 * 0.55 * s, 40), GOLDW, 0.22)
    for k in range(n):
        ang = TAU * k / n + rng.uniform(-0.04, 0.04)
        d = np.array([math.cos(ang), math.sin(ang)])
        L = rng.uniform(0.7, 1.0) * r1
        p0 = np.array([x, y]) + d * r0 * s
        p1 = np.array([x, y]) + d * L * s
        sk.add(seg(p0, p1), w=1.4 * (1 if k % 2 else 0.7), a=a * (0.6 if k % 2 else 0.35), dur=0.05, adv=0.4)


def silhouette(F, incise=True, col=None):
    """vase-frieze black figure: a new Fig where the figure's occluders become solid ink and (incise=True) its fine
    inner lines are 'incised' (cut through the black in the clay colour, TERRA). Use on any figure, horse or
    prop Fig, then place it on a TERRA band."""
    G = Fig()
    G.anchors = dict(getattr(F, 'anchors', {}))
    los = sorted(set(p['lo'] for p in F.parts))
    for p in F.parts:
        if p['k'] == 'f':
            G.parts.append(dict(k='k', P=p['P'], a=0.94, g=p['g'], lo=p['lo']))
            G.parts.append(dict(k='f', P=p['P'], g=p['g'], lo=p['lo']))
    if incise:
        top = max(los) + 1
        for p in F.parts:
            if p['k'] == 's' and p['w'] <= 1.9 and len(p['P']) > 2:
                P = p['P']
                N = _normals(P)
                rib = np.vstack([P + N * 0.9, (P - N * 0.9)[::-1]])
                G.parts.append(dict(k='f', P=rib, g=p['g'], lo=top))
                G.parts.append(dict(k='w', P=rib, col=col or TERRA, a=0.7, g=p['g'], lo=top))
    return G


# ======================================================================= motion
def walk_params(u, period=1.15, run=False):
    """(stride, lift) for a natural walk cycle at time u: one full cycle (two steps) every `period` seconds.
    stride is signed (the near foot ahead when > 0); lift raises the foot that is swinging forward.
    run=True gives a longer stride and higher lift."""
    ph = TAU * u / period
    amp = 0.62 if not run else 1.1
    st = amp * math.sin(ph)
    v = math.cos(ph)                     # d(stride)/dt sign: the near foot swings forward while v > 0
    hl = (8 if not run else 26) * max(0.0, abs(v)) ** 1.5
    return st, ((hl if v > 0 else 0.0), (hl if v < 0 else 0.0))


def dynfig(u, fig_fn, x, y, s=1.0, f=1, t_rev=None, layer=20, seed=7, walk=None, flames=True, light=0.8, **kw):
    """a figure built fresh at time u (walks, pose changes) -> dynamic items.
    fig_fn: one of the figure functions (or any function returning a Fig). x, y, s and any keyword may be a
    function of u. walk=period (seconds) fills stride/lift from walk_params (walk=(period, 'run') to run).
    t_rev=None draws it complete; t_rev=t reveals it stroke by stroke from shot time t.
    flames=True adds torch flames for any torch the figure holds."""
    V = lambda v: v(u) if callable(v) else v
    args = {k: V(v) for k, v in kw.items()}
    if walk:
        per, mode = (walk, None) if not isinstance(walk, tuple) else walk
        st, lf = walk_params(u, per, run=(mode == 'run'))
        args.setdefault('stride', st)
        args.setdefault('lift', lf)
    F = fig_fn(**args)
    xx, yy, ss = V(x), V(y), V(s)
    its = _fig_items(F, xx, yy, ss, f, layer, seed, t_rev, u)
    if flames and getattr(F, 'anchors', None) and ('torch_n' in F.anchors or 'torch_f' in F.anchors):
        its += torch_flames(u, F, xx, yy, ss, f, layer, light=light)
    return its


# ======================================================================= groups (two figures that touch)
def embrace_pair(sk, x, y, s=1.0, layer=None, gap=78, left='demeter', right='persephone', form='goddess'):
    """mother and daughter embracing: `left` faces +x at x - gap/2, `right` faces -x. The right figure's arms go
    round the left one in front; the left one's near arm is drawn over the right one's back."""
    L = sk.layer if layer is None else layer
    D = demeter('embrace', form=form) if left == 'demeter' else persephone('embrace')
    P_ = persephone('embrace') if right == 'persephone' else demeter('embrace', form=form)
    _split_arm(D, 'n', 30)
    sk.on(L)
    put(sk, D, x - gap / 2 * s, y, s, 1)
    sk.on(L + 12)
    put(sk, P_, x + gap / 2 * s, y, s, -1)
    sk.on(L)


def hold_shoulders_pair(sk, x, y, s=1.0, layer=None, gap=118):
    """Demeter (left) holds her daughter at arm's length by the shoulders, searching her face (part 43)"""
    L = sk.layer if layer is None else layer
    D = demeter('hold_shoulders')
    P_ = persephone('stand', expr='calm', arm_n=_A((14, -116)), arm_f=_A((0, -116)))
    _split_arm(D, 'n', 30)
    sk.on(L)
    put(sk, D, x - gap / 2 * s, y, s, 1)
    sk.on(L + 12)
    put(sk, P_, x + gap / 2 * s, y, s, -1)
    sk.on(L)


def hand_over_pair(sk, x, y, s=1.0, layer=None, gap=150):
    """Metaneira (left) places the infant in the nurse's arms (right, facing her) (part 29)"""
    L = sk.layer if layer is None else layer
    M = matron('hand_over')
    N = demeter('hold_infant', form='nurse', extra=None, arm_n=_A((70, -164), 'cup', wrist=-0.4),
                arm_f=_A((62, -170), 'cup'))
    sk.on(L)
    put(sk, N, x + gap / 2 * s, y, s, -1)
    sk.on(L + 12)
    put(sk, M, x - gap / 2 * s, y, s, 1)
    sk.on(L)


def _split_arm(F, side, dl):
    """lift the near arm (and hand) of a figure dl layers up, so it can pass in front of a partner"""
    for p in F.parts:
        if p['lo'] in (5, 6) and side == 'n':
            p['lo'] += dl


def abduction_group(sk, x, y, s=1.0, f=1, layer=None, u=None, team=4, speed=2.4, rise=0.0):
    """Hades in his golden chariot with four dark horses, his arm round Persephone, who flings an arm up; flowers
    fall. (x, y) = ground under the wheel hub. u=None: a still (phase 0.2); u=t: animated (galloping) as dynamic
    items returned instead of drawing into sk. rise lifts the whole group (for emerging from the chasm)."""
    L = sk.layer if (layer is None and sk is not None) else (layer or 50)
    H_ = hades('hold_her')
    P_ = persephone('lifted')
    if u is None:
        chariot(sk, x, y - rise * s, s, f, team, gold=True, phase=0.2, gait='gallop', horse_col=DARK, driver=H_,
                passenger=P_, layer=L, reins=True)
        return
    return chariot_dyn(u, x, (y - rise * s) if not callable(rise) else (lambda uu: y - rise(uu) * s), s, f, team, True, L,
                       speed, 'gallop', DARK, H_, P_)


# ======================================================================= frontal: Persephone enthroned (part 56)
def _head_front(F, cx, cy, r, expr='calm', lo=2, skin=SKIN, hair_col=(132, 92, 62), crown=True, lw=None):
    """a frontal head (r = half head height), hair parted in the middle and bound, the thin diadem"""
    lw = lw or max(1.6, r * 0.1)
    g = 'ground'
    H = lambda u, v: (cx + u * r, cy + v * r)
    face = smooth(H(0, -1.0), H(0.62, -0.86), H(0.80, -0.40), H(0.78, 0.10), H(0.62, 0.56), H(0.34, 0.84), H(0, 0.92),
                  H(-0.34, 0.84), H(-0.62, 0.56), H(-0.78, 0.10), H(-0.80, -0.40), H(-0.62, -0.86), H(0, -1.0))
    F.occ(face, g=g, lo=lo)
    F.s(face, w=lw, g=g, lo=lo)
    F.wash(face, skin, 0.36, g=g, lo=lo)
    # hair: a parted mass over the brow and the sides, ears half covered
    hair = smooth(H(0, -0.62), H(-0.36, -0.52), H(-0.70, -0.30), H(-0.84, 0.10), H(-0.98, 0.30), H(-1.02, -0.30),
                  H(-0.86, -0.86), H(-0.40, -1.14), H(0, -1.18), H(0.40, -1.14), H(0.86, -0.86), H(1.02, -0.30),
                  H(0.98, 0.30), H(0.84, 0.10), H(0.70, -0.30), H(0.36, -0.52), H(0, -0.62))
    F.occ(hair, g=g, lo=lo + 1)
    F.s(hair, w=lw, g=g, lo=lo + 1)
    F.wash(hair, hair_col, 0.62, g=g, lo=lo + 1)
    for sg in (-1, 1):
        for k in range(3):
            F.s(smooth(H(sg * 0.04, -0.66 - 0.12 * k), H(sg * (0.40 + 0.1 * k), -0.80 - 0.06 * k), H(sg * (0.86 - 0.04 * k), -0.30 + 0.1 * k)),
                w=lw * 0.42, a=0.55, g=g, lo=lo + 1)
    if crown:
        b = smooth(H(-0.90, -0.62), H(-0.5, -0.98), H(0, -1.08), H(0.5, -0.98), H(0.90, -0.62))
        t = smooth(H(-0.84, -0.76), H(-0.46, -1.16), H(0, -1.30), H(0.46, -1.16), H(0.84, -0.76))
        P = np.vstack([b, t[::-1]])
        F.occ(P, g=g, lo=lo + 2)
        F.s(b, w=lw * 0.8, g=g, lo=lo + 2)
        F.s(t, w=lw * 0.8, g=g, lo=lo + 2)
        F.wash(P, GOLDW, 0.85, g=g, lo=lo + 2)
        for u in (-0.5, 0.0, 0.5):
            F.s(seg(H(u, -1.0 - 0.08 * (1 - abs(u))), H(u, -1.12 - 0.14 * (1 - abs(u)))), w=lw * 0.45, g=g, lo=lo + 2)
    # features
    for sg in (-1, 1):
        ex = sg * 0.34
        lid = 0.04 if expr in ('down', 'grief') else 0.0
        F.s(smooth(H(ex - 0.17, -0.06 + lid), H(ex, -0.13 + lid), H(ex + 0.17, -0.06 + lid)), w=lw * 0.8, g=g, lo=lo)
        F.s(smooth(H(ex - 0.14, -0.02), H(ex, 0.01), H(ex + 0.14, -0.02)), w=lw * 0.45, a=0.7, g=g, lo=lo)
        if expr not in ('down', 'closed'):
            F.ink(ellpoly(*H(ex, -0.055 + lid * 0.5), r * 0.05, r * 0.055, 10), g=g, lo=lo, a=0.9)
        F.s(smooth(H(ex - 0.18, -0.26), H(ex, -0.31), H(ex + 0.18, -0.25)), w=lw * 0.6, g=g, lo=lo)
    F.s(smooth(H(0.06, -0.20), H(0.08, 0.10), H(0.12, 0.26), H(0.04, 0.32)), w=lw * 0.6, g=g, lo=lo)
    F.s(smooth(H(-0.10, 0.30), H(-0.04, 0.33)), w=lw * 0.5, a=0.7, g=g, lo=lo)
    my = 0.52
    F.s(smooth(H(-0.20, my), H(-0.06, my - 0.02), H(0, my - 0.005), H(0.06, my - 0.02), H(0.20, my)), w=lw * 0.6, g=g, lo=lo)
    F.s(smooth(H(-0.10, my + 0.09), H(0, my + 0.11), H(0.10, my + 0.09)), w=lw * 0.4, a=0.5, g=g, lo=lo)
    F.wash(smooth(H(-0.2, my), H(0, my - 0.04), H(0.2, my), H(0, my + 0.1), H(-0.2, my)), TERRA, 0.22, g=g, lo=lo)
    return H


def persephone_front(expr='calm', sceptre_=True, throne_=True):
    """Persephone enthroned, seen from the front: the queen below, diadem, sceptre in her right hand, the left on
    her lap, wine-dark mantle over her knees; on a frontal throne with a footstool. Feet at y=0, centre x=0,
    about 300 px tall (sceptre to -330). For the tilt from feet to face in part 56. Anchors 'head', 'hand_n'."""
    F = Fig()
    F.anchors = {}
    g = 'ground'
    col, col2, skin = (232, 204, 164), WINE, SKIN
    if throne_:
        for sg in (-1, 1):
            post = np.array([(sg * 62, 0), (sg * 62, -250), (sg * 76, -250), (sg * 76, 0)])
            F.occ(post, g=g, lo=-3)
            F.s(np.vstack([post, post[:1]]), w=2.4, g=g, lo=-3)
            F.wash(post, GOLDW, 0.45, g=g, lo=-3)
            F.s(arc(sg * 69, -258, 11, 9, 0, 360, 20), w=2.0, g=g, lo=-3)
            F.wash(ellpoly(sg * 69, -258, 11, 9, 16), GOLDW, 0.6, g=g, lo=-3)
            F.s(smooth((sg * 62, -14), (sg * 54, -4), (sg * 60, 0)), w=1.8, g=g, lo=-3)
        back = np.array([(-62, -96), (62, -96), (62, -232), (-62, -232)])
        F.occ(back, g=g, lo=-4)
        F.s(seg((-62, -232), (62, -232)), w=2.2, g=g, lo=-4)
        F.wash(back, WOOD, 0.45, g=g, lo=-4)
        for k in range(5):
            F.s(seg((-50 + 25 * k, -226), (-50 + 25 * k, -100)), w=1.0, a=0.4, g=g, lo=-4)
        seat = np.array([(-78, -96), (78, -96), (78, -84), (-78, -84)])
        F.occ(seat, g=g, lo=-2)
        F.s(np.vstack([seat, seat[:1]]), w=2.2, g=g, lo=-2)
        F.wash(seat, WOOD, 0.5, g=g, lo=-2)
        fs = np.array([(-58, 0), (-58, -14), (58, -14), (58, 0)])
        F.occ(fs, g=g, lo=-2)
        F.s(np.vstack([fs[:-1]]), w=2.0, g=g, lo=-2)
        F.wash(fs, WOOD, 0.45, g=g, lo=-2)
    # feet on the footstool
    for sg in (-1, 1):
        ft = smooth((sg * 8, -14), (sg * 6, -22), (sg * 14, -26), (sg * 22, -22), (sg * 22, -14))
        F.occ(np.vstack([ft, ft[:1]]), g=g, lo=0)
        F.s(ft, w=1.8, g=g, lo=0)
        F.wash(ft, skin, 0.4, g=g, lo=0)
    # skirt from the knees to the hem
    skirt = smooth((-34, -104), (-38, -60), (-42, -22), (-20, -18), (0, -20), (20, -18), (42, -22), (38, -60), (34, -104))
    F.occ(skirt, g=g, lo=0)
    F.s(skirt, w=2.4, g=g, lo=0)
    F.wash(skirt, col, 0.5, g=g, lo=0)
    for k in range(7):
        x0 = -28 + 9.3 * k
        F.s(smooth((x0 * 0.9, -96), (x0, -60), (x0 * 1.08, -24)), w=1.0, a=0.5, g=g, lo=0)
    # mantle over the knees
    lap = smooth((-46, -150), (-50, -110), (-46, -70), (-30, -60), (0, -66), (30, -60), (46, -70), (50, -110), (46, -150),
                 (0, -140), (-46, -150))
    F.occ(lap, g=g, lo=1)
    F.s(lap, w=2.6, g=g, lo=1)
    F.wash(lap, col2, 0.58, g=g, lo=1)
    for k in range(4):
        F.s(smooth((-40 + 6 * k, -136 + 8 * k), (0, -118 + 10 * k), (40 - 6 * k, -136 + 8 * k)), w=1.2, a=0.5, g=g, lo=1)
    F.s(smooth((-30, -104), (-26, -86), (-30, -66)), w=1.1, a=0.5, g=g, lo=1)
    F.s(smooth((30, -104), (26, -86), (30, -66)), w=1.1, a=0.5, g=g, lo=1)
    # torso
    torso = smooth((-26, -138), (-30, -180), (-40, -214), (-26, -226), (-10, -230), (10, -230), (26, -226), (40, -214),
                   (30, -180), (26, -138))
    F.occ(np.vstack([torso, torso[:1]]), g=g, lo=0)
    F.s(torso, w=2.4, g=g, lo=0)
    F.wash(torso, col, 0.5, g=g, lo=0)
    F.s(smooth((-12, -230), (0, -218), (12, -230)), w=1.4, g=g, lo=0)
    F.s(smooth((-28, -184), (0, -180), (28, -184)), w=1.8, g=g, lo=0)
    for k in range(4):
        F.s(smooth((-14 + 9 * k, -214), (-12 + 8 * k, -198), (-15 + 10 * k, -186)), w=1.0, a=0.45, g=g, lo=0)
    # neck
    nk = np.array([(-9, -252), (9, -252), (10, -228), (-10, -228)])
    F.occ(nk, g=g, lo=1)
    F.s(seg((-9, -250), (-10, -231)), w=1.8, g=g, lo=1)
    F.s(seg((9, -250), (10, -231)), w=1.8, g=g, lo=1)
    F.wash(nk, skin, 0.36, g=g, lo=1)
    _head_front(F, 0, -272, 24.5, expr, lo=2, skin=skin)
    F.anchors['head'] = (0, -272)
    # arms: right (viewer's left) holds the sceptre, left (viewer's right) rests on the lap
    # fix round 3: both upper arms hang close beside the body (elbows low and in, no 'chicken wing' out to the side);
    # the sceptre hand rests low and a little out, the other forearm slopes in to lie on the lap (elbows 140-165 deg)
    for sg, hand, elbow, kind in ((-1, (-58, -134), (-44, -174), 'grip'), (1, (14, -128), (44, -172), 'relaxed')):
        S = np.array([sg * 36, -222])
        E, Hh = np.array(elbow, float), np.array(hand, float)
        pts = [tuple(S), tuple((S + E) / 2), tuple(E), tuple((E + Hh) / 2), tuple(Hh)]
        A, B, O = _limb_outline(pts, [16, 14, 12, 10, 8])
        F.occ(O, g=g, lo=4)
        F.s(A, w=2.0, g=g, lo=4)
        F.s(B, w=2.0, g=g, lo=4)
        F.wash(O, skin, 0.4, g=g, lo=4)
        d = (E - S) / np.linalg.norm(E - S)
        nrm = np.array([-d[1], d[0]])
        c0 = S + d * 7
        sl = smooth(*[tuple(c0 + d * (14 * math.cos(a_)) + nrm * (10.5 * math.sin(a_))) for a_ in np.linspace(0, 2 * math.pi, 13)])
        F.occ(sl, g=g, lo=5)
        F.s(sl, w=1.8, g=g, lo=5)
        F.wash(sl, col, 0.5, g=g, lo=5)
        v = Hh - E
        grip = _hand(F, Hh, math.atan2(v[1], v[0]), kind, sc=0.85, lo=5, g=g, flip=1 if sg > 0 else -1)
        if sg < 0:
            F.anchors['hand_n'] = tuple(grip)
            if sceptre_:
                _sceptre(F, grip, -14, -330, lo=3, finial='flower')
    for p in F.parts:
        p['g'] = 'body'
    return F


# ======================================================================= black-figure frieze people with natural arms
def frieze_figure(sk, kind, x, y=None, s=1.0, f=1, fr=None, t0=None, k=1.0):
    """sets.frieze_figure with natural arms (fix round 3). The kit's frieze people 'venus', 'ceres', 'torchbearer',
    'jupiter' and 'proserpina_pick' had square elbows (a goalpost pair of torch arms, a forearm folded up level with
    the shoulder, a stub of forearm across the chest); they are drawn here with the same silhouette, head and
    incisions and open arms (every elbow 140-170 deg). Every other kind goes to sets.frieze_figure unchanged.
    Returns the same key points."""
    import sets as St
    if kind not in ('venus', 'ceres', 'torchbearer', 'jupiter', 'proserpina_pick'):
        return St.frieze_figure(sk, kind, x, y=y, s=s, f=f, fr=fr, t0=t0, k=k)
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

    def person(head_y=-262, hair='bun', stride=0.0, arms=()):
        # fix round 4 (build 10): the torso's flat, square-cornered top read at phone size as an upper arm held out
        # level, with the real arm below it as a hanging forearm; the shoulders now slope and round off, and each arm
        # leaves from the rounded shoulder, continuing its slope
        sh_b, sh_f = P(-15, head_y + 50), P(17, head_y + 50)
        waist = (P(-14, -150), P(16, -150))
        sk.inkfill(np.array([P(-17, head_y + 58), P(-14, head_y + 46), P(-8, head_y + 41), P(10, head_y + 40),
                             P(17, head_y + 43), P(21, head_y + 50), P(21, head_y + 58), waist[1], waist[0]]),
                   a=1.0, dur=0.3)
        sk.inkfill(np.array([waist[0], waist[1], P(34 + stride * 40, -4), P(-30 - stride * 30, -4)]), a=1.0, dur=0.3)
        for j in range(3):
            St._incise(sk, seg(P(-6 + j * 12, -140), P(-12 + j * 18 + stride * 10, -14)), w=1.8, L=L2)
        sk.inkfill(np.array([P(28 + stride * 40, -6), P(54 + stride * 40, -6), P(50 + stride * 40, 0),
                             P(26 + stride * 40, 0)]), a=1.0)
        St._limb(sk, [P(4, head_y + 22), P(4, head_y + 40)], 13 * sc)
        St._head(sk, *P(6, head_y), sc, f=f, beard=False, hair=hair, L2=L2, female=True)
        hands = []
        for sh, pts in arms:
            base_ = sh_f if sh == 'f' else sh_b
            Pl = [base_] + [P(*q) for q in pts]
            St._limb(sk, Pl, 11 * sc)
            hands.append(Pl[-1])
        St._incise(sk, seg(P(-12, head_y + 50), P(14, head_y + 48)), w=1.6, L=L2)
        return hands

    def torches(h, lean=0.0, ln=78):
        # each torch leans away from the body (the front one forward, the back one back), so the shaft never stands
        # straight up off the hand like a raised forearm
        for j, hand in enumerate(h):
            lj = lean if j == 0 else -lean
            top = (hand[0] + f * lj * sc, hand[1] - ln * sc)
            sk.add(np.array([(hand[0] - f * lj * 0.2 * sc, hand[1] + 14 * sc), top]), w=6 * sc, a=1.0, wob=0.05)
            out['torch' if j == 0 else 'torch2'] = (top[0], top[1] - 2 * sc)
        for tp in (out['torch'], out['torch2']):
            sk.redfill(St.flame_poly(tp[0], tp[1] + 4 * sc, 0.6 * sc), a=0.95)

    if kind == 'venus':
        # the instructing arm reaching forward and a little down in one long, nearly straight line from the rounded
        # shoulder (fix round 4: no level shoulder ledge above a dropping forearm); the other arm hangs at her side
        h = person(arms=(('f', [(56, -200), (98, -190)]), ('b', [(-16, -170), (-18, -132)])))
        out['hand'] = h[0]
        out['head'] = P(6, -262)
    elif kind in ('ceres', 'torchbearer'):
        # a torch in each hand as the painters drew it: the front arm reaching forward at chest height, the back arm
        # lowered behind her, both nearly straight (no 'goalpost' of level upper arms and upright forearms)
        # fix round 4 (build 10, shot 618): an arm out level at chest height with the torch upright off the hand still
        # read as a goalpost; both arms now hang long and straight, the front hand forward at the hip, the back hand
        # behind her, each torch leaning out so the flames burn beside her shoulders, clear of her head
        st_ = 0.5 if kind == 'ceres' else 0.3
        h = person(stride=st_, arms=(('f', [(40, -176), (62, -136)]), ('b', [(-34, -176), (-52, -138)])))
        torches(h, lean=16.0)
        out['head'] = P(6, -262)
    elif kind == 'proserpina_pick':
        # reaching up to the fruit; the other arm hangs straight down at her side (build 8: a forearm brought forward
        # to the hip read as a square elbow)
        h = person(hair='long', arms=(('f', [(40, -270), (60, -330)]), ('b', [(-14, -170), (-18, -132)])))
        out['hand'] = h[0]
    elif kind == 'jupiter':
        # enthroned: a block throne, the seated figure, the sceptre held forward at chest height with the arm open,
        # the other hand resting on the lap
        sk.inkfill(np.array([P(-60, -150), P(-40, -150), P(-40, 0), P(-60, 0)]), a=1.0)
        sk.inkfill(np.array([P(-70, -300), P(-50, -300), P(-46, -150), P(-66, -150)]), a=1.0)
        sk.inkfill(np.array([P(-60, -160), P(50, -160), P(50, -140), P(-60, -140)]), a=1.0)
        St._limb(sk, [P(40, -150), P(46, -4)], 10 * sc)
        sk.inkfill(np.array([P(-40, -270), P(-4, -272), P(10, -150), P(-46, -150)]), a=1.0)
        sk.inkfill(np.array([P(-46, -160), P(40, -160), P(60, -100), P(60, -6), P(30, -6), P(20, -110), P(-46, -130)]),
                   a=1.0)
        St._incise(sk, seg(P(-30, -150), P(50, -136)), w=1.8, L=L2)
        St._incise(sk, seg(P(40, -110), P(42, -12)), w=1.6, L=L2)
        St._limb(sk, [P(-20, -296), P(-20, -276)], 13 * sc)
        St._head(sk, *P(-14, -310), sc, f=f, beard=True, hair='bun', L2=L2, female=False)
        St._limb(sk, [P(-4, -260), P(24, -238), P(52, -222)], 11 * sc)
        sk.add(np.array([P(54, -340), P(56, -4)]), w=4 * sc, a=1.0, wob=0.05)
        sk.inkfill(ellpoly(*P(54, -346), 7 * sc, 9 * sc, 10), a=1.0)
        St._limb(sk, [P(-30, -250), P(-16, -200), P(16, -168)], 11 * sc)
        out['hand'] = P(52, -222)
        out['head'] = P(-14, -310)
    sk.on(Ls)
    return out
