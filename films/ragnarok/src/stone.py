"""Myths in Ink, film 2 (Ragnarok): the CARVED STONE device (plan 5a 'different telling', set S13).

Whenever the film shows a telling other than the main thread (the giant's poem, Saxo, the three narrators) or the
material evidence itself (Gosforth, Kirk Andreas), it is drawn as LOW RELIEF in grey-brown stone: figures are flat
raised shapes with an incised outline, lit by raking light from the upper left (a bright rim on their upper-left
edges, a soft shadow cast down-right onto the recessed field), lichen stipple, worn and chipped edges.
Real stones are simplified but never improved: no detail is drawn that the stone does not have.

Every panel function inks into an ink2.Sketch from t0 and is fully drawn by t0 + dur (slab, then the carving's
outline, then the light and shadow washes, then lichen). Coordinates are world px; (x, y) is the panel's centre unless
noted; s scales the whole panel. Pale memory insets (shots 097, 154): set stone.PALE[0] = 0.4-0.6 before drawing
(it multiplies every alpha of what follows) and back to 1.0 after.
Layers: the panel uses sk.layer + 0 .. + 0.45 (call sk.on(L) first; keep other drawings 1 layer away).

Public API (each returns a dict of anchors in world px: 'rect' (the slab's box) and named points)
  giants_hall(sk, x, y, s=1, t0, dur, surrender=False, stake=False, leaf=False)    shots 036, 111, 145 (+ inset 097)
  iron_wood(sk, x, y, s, t0, dur)                       shot 066: old giantess seated among bare trunks, wolf cubs
  three_narrators(sk, x, y, s, t0, dur, gap=40)         shot 055: rising woman | giant, hand on neck | three thrones
      (single panels: narrator_panel(sk, k, x, y, s, t0, dur), k = 0, 1, 2)
  saxo_panel(sk, x, y, s, t0, dur)                      shot 113: squarer, heavier: two armed men, a woman behind
  vidar_panel(sk, x, y, s, t0, dur)                     shot 099: foot in the lower jaw, hand forcing the upper
  gosforth_cross(sk, x, y_base, s, t0, dur, face='west', figure=True, ground=True)   shots 116, 147: the whole cross
      (4.42 m, three-stepped socle, round lower shaft with bark-like base, square tapering upper shaft with the face's
      carvings in miniature, ring-head with central boss); a plain standing person for scale (1.75 m)
  gosforth_panel(sk, which, x, y, s, t0, dur)           shots 117-119: 'loki' | 'heimdall' | 'vidar' | 'crucifixion'
  kirk_andreas(sk, face='A' | 'B', x, y, s, t0, dur)    shots 120-121: Thorwald's Cross, broken slate slab
  four_panels(sk, x, y, s, t0, dur, labels=True)        shot 122: Loki? Heimdall? Vidar? Odin? in a row
  Engine (for new panels): slab(...), raise_parts(...), incise(...), lichen(...), and the figure kit
      man(...), seated(...), wolf(...), beast_head(...), snake(...), bird(...), and props.
"""
import math
import numpy as np
import ink2
from ink2 import seg, poly, arc, ell, ellpoly, smooth, rot, HIC
from pal import STONE, UMBERW, DARK, OCHRE, TERRA, IRON, SKYW, OLIVE
import cards

PALE = [1.0]


# =================================================================== geometry helpers
def _A(P):
    return np.asarray(P, float)


def _close(P):
    P = _A(P)
    return np.vstack([P, P[:1]])


def _resample(P, step=3.0):
    return cards._resample(_A(P), step)


def capsule(p0, p1, r0, r1=None, n=8):
    """a limb: a tapered capsule from p0 (radius r0) to p1 (radius r1)"""
    r1 = r0 if r1 is None else r1
    p0, p1 = _A(p0), _A(p1)
    d = p1 - p0
    L = math.hypot(*d) + 1e-9
    a = math.degrees(math.atan2(d[1], d[0]))
    A = arc(p1[0], p1[1], r1, r1, a - 90, a + 90, n)
    B = arc(p0[0], p0[1], r0, r0, a + 90, a + 270, n)
    return np.vstack([A, B])


def ellp(cx, cy, rx, ry, n=26, ang=0.0):
    P = ellpoly(cx, cy, rx, ry, n)
    return rot(P, (cx, cy), ang) if ang else P


def tube(path, w0, w1=None, cap=True):
    """a band of varying width along a path (snake bodies, horns, cords)"""
    w1 = w0 if w1 is None else w1
    C = _resample(path, 4.0)
    N = cards._normals(C)
    w = np.linspace(w0, w1, len(C))[:, None] / 2
    return np.vstack([C + N * w, (C - N * w)[::-1]])


def ik_elbow(S, Hd, l1, l2, down=1):
    """elbow position for shoulder S and hand Hd (upper arm l1, forearm l2), bending downward (down=1) so the
    elbow sits below the line shoulder-hand: never a square raised elbow"""
    S, Hd = _A(S), _A(Hd)
    d = Hd - S
    L = math.hypot(*d)
    if L >= l1 + l2 - 1e-6:
        return S + d * l1 / (l1 + l2)
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    hh = math.sqrt(max(0.0, l1 * l1 - a * a))
    M = S + d * a / L
    n = np.array([-d[1], d[0]]) / L
    E1, E2 = M + n * hh, M - n * hh
    return E1 if (E1[1] - E2[1]) * down >= 0 else E2


def open_hand(S, Hd, l1, l2, min_deg=115.0, raised_only=True):
    """fix round 1 (the owner's rule: no square elbows): a hand raised above the shoulder (or any hand, with
    raised_only=False) is moved out along the shoulder-hand line until the elbow opens to at least min_deg (a lifted
    or reaching arm keeps a soft, open bend)"""
    S, Hd = _A(S), _A(Hd)
    if raised_only and Hd[1] >= S[1] - 0.05 * (l1 + l2):
        return Hd
    d = Hd - S
    L = math.hypot(*d)
    need = math.sqrt(l1 * l1 + l2 * l2 - 2 * l1 * l2 * math.cos(math.radians(min_deg)))
    if L >= need or L < 1e-6:
        return Hd
    return S + d / L * need


def rounded(P, n=2, k=0.22):
    """a closed polygon with its corners cut (Chaikin, n rounds): the carved figures' soft, worn shapes instead of
    hard blocks (fix round 1: the relief figures read as boxes)"""
    P = _A(P)
    for _ in range(n):
        Q = np.roll(P, -1, axis=0)
        P = np.stack([(1 - k) * P + k * Q, k * P + (1 - k) * Q], 1).reshape(-1, 2)
    return P


def _inside(pts, P):
    """vectorised point-in-polygon (even-odd)"""
    pts = _A(pts)
    P = _A(P)
    x, y = pts[:, 0], pts[:, 1]
    res = np.zeros(len(pts), bool)
    xj, yj = P[-1]
    for xi, yi in P:
        c = ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / ((yj - yi) + 1e-12) + xi)
        res ^= c
        xj, yj = xi, yi
    return res


# =================================================================== the relief engine
def _a(a):
    return a * PALE[0]


def slab(sk, outline, field=None, t0=None, dur=1.0, col=STONE, tint=None, border_w=None, seed=1, chips=6,
         line=2.6, field_depth=0.24):
    """the stone itself: an occluder (paper) and a stone wash inside `outline` (Nx2, the worn edge), the ink edge,
    a few chips; `field`: the recessed panel (Nx2) inside a raised border: darker, with its top and left inner edges
    in shadow (raking light from the upper left) and the border's outer upper-left edge lit. tint: an extra wash
    colour over the stone (e.g. TERRA for red sandstone, IRON for slate)."""
    T0 = cards._t(sk, t0)
    L = sk.layer
    rng = np.random.default_rng(seed)
    O = _A(outline)
    sk.occ(O, dur=0.2)
    sk.add(_close(O), w=line, a=_a(0.9), wob=0.5, dur=dur * 0.4)
    sk.wash(O, col, a=_a(0.62), dur=dur * 0.6, delay=dur * 0.3)
    if tint is not None:
        sk.wash(O, tint, a=_a(0.16), dur=dur * 0.6, delay=dur * 0.35)
    # a lit rim along the slab's upper-left edge
    c = O.mean(0)
    up = [i for i in range(len(O)) if (O[i, 0] - c[0]) * 0.6 + (O[i, 1] - c[1]) < 0]
    if len(up) > 2:
        R = O[up]
        Rin = R + (c - R) * 0.03
        sk.wash(np.vstack([R, Rin[::-1]]), HIC, a=_a(0.5), dur=dur * 0.5, delay=dur * 0.4)
    # chips: small notches on the edge
    for k in range(chips):
        i = rng.integers(0, len(O))
        p = O[i]
        dv = (c - p)
        dv = dv / (np.hypot(*dv) + 1e-9)
        nv = np.array([-dv[1], dv[0]])
        r = rng.uniform(6, 14)
        Q = [p - nv * r, p + dv * r * 0.7 + nv * rng.uniform(-3, 3), p + nv * r]
        sk.add(smooth(*Q), w=1.4, a=_a(0.75), wob=0.3, dur=0.06)
        sk.wash(np.array(Q), UMBERW, a=_a(0.25), dur=0.4, delay=dur * 0.4)
    if field is not None:
        F = _A(field)
        sk.on(L + 0.05)
        sk.wash(F, UMBERW, a=_a(field_depth), dur=dur * 0.6, delay=dur * 0.35)
        sk.add(_close(F), w=2.0, a=_a(0.85), wob=0.4, dur=dur * 0.3)
        # inner shadow along the field's top and left (the border stands up into the light)
        x0, y0 = F[:, 0].min(), F[:, 1].min()
        x1, y1 = F[:, 0].max(), F[:, 1].max()
        bw = border_w or 18
        sh = np.array([(x0, y0), (x1, y0), (x1 - 4, y0 + bw * 0.7), (x0 + bw * 0.7, y0 + bw * 0.7),
                       (x0 + bw * 0.7, y1 - 4), (x0, y1)], float)
        sk.wash(sh, DARK, a=_a(0.28), dur=dur * 0.6, delay=dur * 0.45)
        # the border's inner lower-right edge catches the light
        lit = np.array([(x1, y0 + 6), (x1 + bw * 0.5, y0 + 6), (x1 + bw * 0.5, y1 + bw * 0.5), (x0 + 6, y1 + bw * 0.5),
                        (x0 + 6, y1), (x1, y1)], float)
        sk.wash(lit, HIC, a=_a(0.35), dur=dur * 0.5, delay=dur * 0.45)
        sk.on(L)
    sk.t = T0 + dur
    return dict(rect=(O[:, 0].min(), O[:, 1].min(), O[:, 0].max(), O[:, 1].max()))


def worn_rect(x0, y0, x1, y1, seed=1, amp=3.0, r=10, step=26):
    """a rectangle with a worn, slightly irregular edge and rounded corners (a slab outline)"""
    rng = np.random.default_rng(seed)
    P = cards._rrect(x0, y0, x1, y1, r, 5)[:-1]
    P = _resample(np.vstack([P, P[:1]]), step)[:-1]
    c = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    d = c - P
    d /= (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-9)
    P = P + d * rng.uniform(0, amp, len(P))[:, None]
    return smooth(*np.vstack([P, P[:2]]))[:-1]


def raise_parts(sk, parts, details=(), t0=None, dur=1.6, depth=1.0, line=2.2, col=STONE, surf=0.62, rim=0.45,
                shadow=0.42, inc=1.5, clip=None):
    """carve flat raised shapes: `parts` = list of polygons, or (polygon, group) pairs (overlapping parts of one
    group merge into one shape: only the outer outline is incised; a higher group lies in front, its whole outline
    incised over the lower ones: an arm across the body); clip = a rect every part is cut to (the panel's field); `details` = incised inner lines (Nx2 each). Raking light from the upper left: shadow cast
    down-right onto the field, a bright rim on each shape's upper-left edge, the surface a lighter stone.
    depth scales the shadow offset (1 = 6 px). Layers: shadow at L+0.1, the raised surface at L+0.2 (occluder: it
    hides the field and the field's lines under it), incisions at L+0.3."""
    T0 = cards._t(sk, t0)
    L = sk.layer
    gp = []
    for p in parts:
        if p is None:
            continue
        P, g = (p if isinstance(p, tuple) else (p, 0))
        P = _A(P)
        if clip is not None:
            P = cards._clip_poly_rect(P, clip)
        if P is not None and len(P) >= 3:
            gp.append((P, g))
    parts = [P for P, g in gp]
    off = np.array([6.0, 7.0]) * depth
    # the incised outline: each part's edge, except where it lies inside another part of its own group or of a group
    # in front of it (group ids: higher = nearer; arms in front of the body are their own group)
    runs = []
    for i, (P, g) in enumerate(gp):
        Q = _resample(_close(P), 3.0)
        keep = np.ones(len(Q), bool)
        for j, (Pj, gj) in enumerate(gp):
            if j != i and gj >= g:
                keep &= ~_inside(Q, Pj)
        for a_, b_ in cards._runs(keep):
            if b_ - a_ >= 3:
                runs.append(Q[a_:b_])
    if clip is not None:
        details = [q for D in details for q in cards._clip_line_rect(_A(D), clip) if len(D) >= 2]
    tot = sum(ink2.plen(R) for R in runs) or 1.0
    sk.on(L + 0.3)
    t = T0
    for R in runs:
        d = dur * 0.55 * ink2.plen(R) / tot
        sk.items.append(('s', sk.wobble(R, 0.35), line, _a(0.82), sk.layer, t, max(0.03, d)))
        t += d * 0.95
    t_in = T0 + dur * 0.5
    for D in details:
        D = _A(D)
        if len(D) < 2:
            continue
        sk.items.append(('s', sk.wobble(D, 0.3), inc, _a(0.72), sk.layer, t_in, max(0.04, dur * 0.06)))
        t_in += dur * 0.25 / max(1, len(details))
    sk.on(L + 0.1)
    for P in parts:
        sk.items.append(('w', P + off, tuple(DARK), _a(shadow), sk.layer, T0 + dur * 0.55, dur * 0.4))
    sk.on(L + 0.2)
    for P in parts:
        sk.items.append(('f', P, 1.0, sk.layer, T0 + dur * 0.5, 0.3))
        sk.items.append(('w', P, tuple(HIC), _a(rim), sk.layer, T0 + dur * 0.55, dur * 0.4))
        sk.items.append(('w', P + np.array([3.5, 3.5]) * depth, tuple(col), _a(surf), sk.layer, T0 + dur * 0.6,
                         dur * 0.4))
        sk.items.append(('w', P + np.array([3.5, 3.5]) * depth, tuple(UMBERW), _a(0.08), sk.layer, T0 + dur * 0.6,
                         dur * 0.4))
    sk.on(L)
    sk.t = T0 + dur
    return dict(parts=parts)


def lichen(sk, region, n=40, dots=160, seed=3, t0=None, dur=0.8):
    """lichen and weathering inside region (a rect x0, y0, x1, y1): small ochre and pale blots, fine ink stipple"""
    T0 = cards._t(sk, t0)
    L = sk.layer
    sk.on(L + 0.4)
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = region
    for k in range(n):
        cx, cy = rng.uniform(x0, x1), rng.uniform(y0, y1)
        r = rng.uniform(4, 13)
        P = cards._rpoly(cx, cy, r, r * rng.uniform(0.6, 1.0), rng, n=7, jit=0.35)
        col = OCHRE if k % 3 else SKYW
        sk.items.append(('w', P, tuple(col) if k % 3 else tuple(HIC), _a(0.45 if k % 3 else 0.5), sk.layer,
                         T0 + dur * rng.uniform(0.2, 0.8), dur * 0.4))
        if k % 4 == 0:
            for j in range(4):
                a = rng.uniform(0, 6.28)
                p = (cx + math.cos(a) * r * 1.1, cy + math.sin(a) * r * 1.1)
                sk.items.append(('s', np.array([p, (p[0] + 1.2, p[1] + 0.8)]), 1.6, _a(0.45), sk.layer,
                                 T0 + dur * 0.6, 0.05))
    for k in range(dots):
        p = (rng.uniform(x0, x1), rng.uniform(y0, y1))
        sk.items.append(('s', np.array([p, (p[0] + rng.uniform(0.6, 1.6), p[1] + rng.uniform(0.3, 1.2))]),
                         rng.uniform(1.0, 1.8), _a(rng.uniform(0.25, 0.5)), sk.layer, T0 + dur * rng.uniform(0, 0.9),
                         0.04))
    sk.on(L)
    sk.t = T0 + dur


# =================================================================== the figure kit (local coords; returns parts)
def _head(cx, cy, r, face=1, nose=True, beard=False):
    P = [ellp(cx, cy, r, r * 1.1, 24)]
    if nose:
        P.append(np.array([(cx + face * r * 0.7, cy - r * 0.25), (cx + face * r * 1.22, cy + r * 0.2),
                           (cx + face * r * 0.75, cy + r * 0.45)]))
    if beard:
        P.append(np.array([(cx + face * r * 0.75, cy + r * 0.45), (cx + face * r * 0.4, cy + r * 1.75),
                           (cx - face * r * 0.2, cy + r * 1.1), (cx - face * r * 0.3, cy + r * 0.6)]))
    return P


def man(x, y, H, face=1, hand_f=None, hand_b=None, hat=False, hood=False, gown=False, beard=False, foot_f=None,
        cloak=False, tilt=0.0, z=0):
    """a standing figure (feet at y, height H, facing +1 right / -1 left). hand_f / hand_b: hand points (front and
    back arm; default hanging); elbows bend down (ik_elbow). hat: Odin's broad brim; hood: a headcloth (women);
    gown: a long dress to the ankles instead of tunic and legs; foot_f: the front foot lifted to this point.
    z: the figure's depth group (its back arm z - 1, its front arm z + 1; give overlapping figures groups 10 apart).
    Returns {'parts': [(poly, group)], 'details': [...], 'head': (x, y), 'hand_f', 'hand_b', 'shoulder_f', 'foot_f'}."""
    r = 0.066 * H
    hx, hy = x + face * 0.01 * H, y - H + r * 1.1
    ys, yh, yk = y - 0.80 * H, y - 0.47 * H, y - 0.27 * H
    parts, det = [], []
    parts += _head(hx, hy, r, face, beard=beard)
    parts.append(capsule((x, ys - 0.02 * H), (hx, hy + r * 0.6), 0.035 * H))
    # the shoulders slope and round over (fix round 1: a square-shouldered block read as a box)
    sh_line = [(x - 0.045 * H, ys - 0.012 * H), (x - 0.105 * H, ys + 0.012 * H), (x - 0.128 * H, ys + 0.055 * H),
               (x - 0.118 * H, ys + 0.15 * H)]
    sh_front = [(x + 0.118 * H, ys + 0.15 * H), (x + 0.128 * H, ys + 0.055 * H), (x + 0.105 * H, ys + 0.012 * H),
                (x + 0.045 * H, ys - 0.012 * H)]
    if gown:
        body = rounded(np.array(sh_line + [(x - 0.14 * H, yh), (x - 0.21 * H, y - 0.01 * H), (x + 0.21 * H, y - 0.01 * H),
                                           (x + 0.14 * H, yh)] + sh_front), 2, 0.2)
        parts.append(body)
        det.append(seg((x - 0.14 * H, yh + 0.02 * H), (x + 0.14 * H, yh + 0.02 * H)))
        det.append(smooth((x - 0.05 * H, ys + 0.1 * H), (x - 0.03 * H, yk), (x - 0.06 * H, y - 0.03 * H)))
    else:
        body = rounded(np.array(sh_line + [(x - 0.1 * H, yh), (x - 0.165 * H, yk), (x + 0.165 * H, yk),
                                           (x + 0.1 * H, yh)] + sh_front), 2, 0.2)
        parts.append(body)
        det.append(seg((x - 0.11 * H, yh), (x + 0.11 * H, yh)))
        ff = foot_f if foot_f is not None else (x + face * 0.09 * H, y - 0.02 * H)
        parts.append(capsule((x + face * 0.06 * H, yk - 0.02 * H), ff, 0.05 * H, 0.035 * H))
        parts.append(capsule((x - face * 0.05 * H, yk - 0.02 * H), (x - face * 0.06 * H, y - 0.02 * H), 0.05 * H,
                             0.035 * H))
        for fx, fy in (ff, (x - face * 0.06 * H, y - 0.02 * H)):
            parts.append(ellp(fx + face * 0.03 * H, fy, 0.055 * H, 0.025 * H, 14))
    if cloak:
        parts.append(rounded(np.array([(x - face * 0.08 * H, ys - 0.005 * H), (x - face * 0.15 * H, ys + 0.04 * H),
                                       (x - face * 0.21 * H, y - 0.33 * H), (x - face * 0.24 * H, y - 0.13 * H),
                                       (x - face * 0.06 * H, y - 0.2 * H)]), 2, 0.2))
    if hat:
        parts.append(ellp(hx, hy - r * 0.85, r * 1.9, r * 0.38, 22))
        parts.append(ellp(hx, hy - r * 1.15, r * 0.85, r * 0.55, 18))
    if hood:
        parts.append(rounded(np.array([(hx - face * r * 1.25, hy - r * 0.2), (hx - face * r * 0.6, hy - r * 1.25),
                                       (hx + face * r * 0.6, hy - r * 1.2), (hx + face * r * 0.55, hy - r * 0.4),
                                       (hx - face * r * 0.3, hy + r * 0.2), (hx - face * r * 0.6, hy + r * 1.4),
                                       (hx - face * r * 1.3, hy + r * 1.3)]), 2, 0.2))
    out = {}
    for nm, sx, hd, dflt in (('f', face, hand_f, (x + face * 0.15 * H, y - 0.47 * H)),
                             ('b', -face, hand_b, (x - face * 0.15 * H, y - 0.47 * H))):
        S = np.array((x + sx * 0.11 * H, ys + 0.03 * H))
        Hd = _A(hd if hd is not None else dflt)
        if nm == 'f' and abs(Hd[0] - x) > 0.16 * H:       # a hand held out in front: the elbow open, never square
            Hd = open_hand(S, Hd, 0.18 * H, 0.17 * H, 112.0, raised_only=False)
        else:
            Hd = open_hand(S, Hd, 0.18 * H, 0.17 * H)
        E = ik_elbow(S, Hd, 0.18 * H, 0.17 * H)
        ga = 1 if nm == 'f' else -1
        parts.append((capsule(S, E, 0.042 * H, 0.036 * H), ga))
        parts.append((capsule(E, Hd, 0.036 * H, 0.03 * H), ga))
        parts.append((ellp(Hd[0], Hd[1], 0.035 * H, 0.035 * H, 12), ga))
        out['hand_' + nm] = tuple(Hd)
        out['shoulder_' + nm] = tuple(S)
    det.append(seg((hx + face * r * 0.35, hy - r * 0.15), (hx + face * r * 0.65, hy - r * 0.12)))   # the eye
    parts = [(P[0], z + P[1]) if isinstance(P, tuple) else (P, z) for P in parts]
    return dict(parts=parts, details=det, head=(hx, hy), r=r, foot_f=foot_f, **out)


def seated(x, y, H, face=1, hand_f=None, hand_b=None, bench=True, hood=False, gown=False, beard=False, hat=False,
           big=False, z=0, kneel=False):
    """a seated figure: the seat's top at y (the hips), height-equivalent H, facing +1/-1. hand_f/hand_b as man().
    kneel=True: kneeling instead (knee on the ground in front, shin back along the ground; ground at y + 0.26 H).
    Returns {'parts', 'details', 'head', 'knee', 'hand_f', 'hand_b', 'lap'}."""
    r = 0.068 * H
    ys = y - 0.33 * H
    hx, hy = x + face * 0.02 * H, ys - 0.03 * H - r * 1.05
    parts, det = [], []
    parts += _head(hx, hy, r, face, beard=beard)
    parts.append(capsule((x, ys), (hx, hy + r * 0.6), 0.036 * H))
    parts.append(rounded(np.array([(x - 0.045 * H, ys - 0.012 * H), (x - 0.105 * H, ys + 0.012 * H),
                                   (x - 0.128 * H, ys + 0.055 * H), (x - 0.12 * H, ys + 0.16 * H),
                                   (x - 0.13 * H, y + 0.02 * H), (x + 0.13 * H, y + 0.0 * H),
                                   (x + 0.115 * H, ys + 0.16 * H), (x + 0.128 * H, ys + 0.055 * H),
                                   (x + 0.105 * H, ys + 0.012 * H), (x + 0.045 * H, ys - 0.012 * H)]), 2, 0.2))
    if kneel:
        knee = (x + face * 0.16 * H, y + 0.22 * H)
        foot = (x - face * 0.14 * H, y + 0.24 * H)
        bench = False
    else:
        knee = (x + face * 0.27 * H, y - 0.03 * H)
        foot = (x + face * 0.30 * H, y + 0.24 * H)
    parts.append(capsule((x, y - 0.04 * H), knee, 0.075 * H, 0.06 * H))
    parts.append(capsule(knee, foot, 0.055 * H, 0.04 * H))
    parts.append(ellp(foot[0] + face * 0.03 * H, foot[1] + 0.01 * H, 0.06 * H, 0.026 * H, 14))
    if gown:
        parts.append(np.array([(x - 0.1 * H, y - 0.05 * H), (knee[0], knee[1] - 0.05 * H),
                               (foot[0] + face * 0.07 * H, foot[1] + 0.02 * H), (x - face * 0.02 * H, foot[1] + 0.02 * H)]))
    if bench:
        bx0, bx1 = (x - 0.2 * H, x + 0.1 * H) if face > 0 else (x - 0.1 * H, x + 0.2 * H)
        parts.append(np.array([(bx0, y), (bx1, y), (bx1, y + 0.25 * H), (bx0, y + 0.25 * H)]))
        det.append(seg((bx0 + 0.02 * H, y + 0.06 * H), (bx1 - 0.02 * H, y + 0.06 * H)))
    if hood:
        parts.append(rounded(np.array([(hx - face * r * 1.25, hy - r * 0.2), (hx - face * r * 0.6, hy - r * 1.25),
                                       (hx + face * r * 0.6, hy - r * 1.2), (hx + face * r * 0.55, hy - r * 0.4),
                                       (hx - face * r * 0.3, hy + r * 0.2), (hx - face * r * 0.6, hy + r * 1.4),
                                       (hx - face * r * 1.3, hy + r * 1.3)]), 2, 0.2))
    if hat:
        parts.append(ellp(hx, hy - r * 0.85, r * 1.9, r * 0.38, 22))
        parts.append(ellp(hx, hy - r * 1.15, r * 0.85, r * 0.55, 18))
    out = {}
    for nm, sx, hd, dflt in (('f', face, hand_f, (knee[0] - face * 0.04 * H, knee[1] - 0.06 * H)),
                             ('b', -face, hand_b, (x + face * 0.1 * H, y - 0.07 * H))):
        S = np.array((x + sx * 0.11 * H, ys + 0.03 * H))
        Hd = _A(hd if hd is not None else dflt)
        if nm == 'f' and abs(Hd[0] - x) > 0.16 * H:       # a hand held out in front: the elbow open, never square
            Hd = open_hand(S, Hd, 0.18 * H, 0.17 * H, 112.0, raised_only=False)
        else:
            Hd = open_hand(S, Hd, 0.18 * H, 0.17 * H)
        E = ik_elbow(S, Hd, 0.18 * H, 0.17 * H)
        ga = 1 if nm == 'f' else -1
        parts.append((capsule(S, E, 0.042 * H, 0.036 * H), ga))
        parts.append((capsule(E, Hd, 0.036 * H, 0.03 * H), ga))
        parts.append((ellp(Hd[0], Hd[1], 0.035 * H, 0.035 * H, 12), ga))
        out['hand_' + nm] = tuple(Hd)
    det.append(seg((hx + face * r * 0.35, hy - r * 0.15), (hx + face * r * 0.65, hy - r * 0.12)))
    parts = [(P[0], z + P[1]) if isinstance(P, tuple) else (P, z) for P in parts]
    return dict(parts=parts, details=det, head=(hx, hy), r=r, knee=knee, foot=foot, **out)


def wolf(x, y, L, face=1, jaw=0.35, head_up=0.0, sit=False):
    """a wolf in profile, (x, y) = between the feet, body length L, facing +1/-1; jaw = how far the jaws open
    (radians); head_up tilts the head up. Returns {'parts', 'details', 'mouth': (x, y), 'head'}."""
    f = face
    parts, det = [], []
    bx, by = x, y - 0.42 * L
    parts.append(ellp(bx, by, 0.48 * L, 0.21 * L, 24))
    for dx in (-0.34, -0.2, 0.2, 0.34):
        parts.append(capsule((bx + f * dx * L, by + 0.05 * L), (bx + f * (dx + 0.03) * L, y - 0.03 * L), 0.08 * L,
                             0.05 * L))
    parts.append(tube(smooth((bx - f * 0.45 * L, by - 0.05 * L), (bx - f * 0.68 * L, by + 0.08 * L),
                             (bx - f * 0.8 * L, by + 0.28 * L)), 0.1 * L, 0.04 * L))
    nx, ny = bx + f * 0.5 * L, by - 0.12 * L
    parts.append(capsule((bx + f * 0.3 * L, by - 0.02 * L), (nx, ny), 0.16 * L, 0.13 * L))
    hx, hy = nx + f * 0.06 * L, ny - 0.04 * L
    parts.append(ellp(hx, hy, 0.13 * L, 0.11 * L, 18))
    a_up = -head_up - jaw / 2
    a_lo = -head_up + jaw / 2
    for a, w in ((a_up, 0.08), (a_lo, 0.06)):
        tip = (hx + f * math.cos(a) * 0.32 * L, hy + math.sin(a) * 0.32 * L)
        parts.append(capsule((hx + f * 0.04 * L, hy + (0.02 if a == a_lo else -0.02) * L), tip, w * L, 0.025 * L))
    parts.append(np.array([(hx - f * 0.06 * L, hy - 0.08 * L), (hx - f * 0.02 * L, hy - 0.24 * L),
                           (hx + f * 0.05 * L, hy - 0.07 * L)]))
    det.append(seg((hx + f * 0.04 * L, hy - 0.04 * L), (hx + f * 0.09 * L, hy - 0.045 * L)))
    mouth = (hx + f * math.cos(-head_up) * 0.3 * L, hy + math.sin(-head_up) * 0.3 * L)
    return dict(parts=parts, details=det, mouth=mouth, head=(hx, hy))


def beast_head(x, y, s, ang=0.0, jaw=0.6, face=1, z=0):
    """a long-snouted beast head with open jaws (the beast heads of Gosforth, the wolf's head on stone), about
    260 * s long: (x, y) = the back of the skull; it points along `face` (+1 right / -1 left) turned by ang
    (radians, + = downward when facing right); jaw = the gape angle. Returns {'parts', 'details', 'upper' (upper
    jaw's tip), 'lower' (lower jaw's tip), 'gape' (the corner of the mouth), 'eye'}."""
    G = np.array([70.0, 0.0])

    def Rj(P, a):
        c, s_ = math.cos(a), math.sin(a)
        P = _A(P)
        return np.stack([G[0] + P[:, 0] * c - P[:, 1] * s_, G[1] + P[:, 0] * s_ + P[:, 1] * c], 1)

    def W(P):
        P = _A(P) * s
        P[:, 0] *= face
        return rot(P, (0, 0), ang * face) + (x, y)
    up = np.vstack([[(-46, 14), (-44, -40), (-14, -76), (40, -78)],
                    Rj([(40, -60), (120, -42), (160, -26), (166, -8), (150, 4), (20, 4)], -jaw / 2), [tuple(G)]])
    lo = np.vstack([Rj([(0, 0), (30, -2), (146, -2), (148, 10), (118, 28), (40, 36)], jaw / 2),
                    [(24, 54), (-26, 48), (-46, 14)]])
    ear = [(-4, -70), (-26, -116), (22, -72)]
    teeth_u = Rj([(40 + 14 * k + (7 if k % 2 else 0), 4 + (7 if k % 2 else 0)) for k in range(8)], -jaw / 2)
    teeth_l = Rj([(36 + 13 * k + (6 if k % 2 else 0), -2 - (6 if k % 2 else 0)) for k in range(8)], jaw / 2)
    eye = [(6, -42), (26, -44)]
    tip_u = Rj([(162, 2)], -jaw / 2)[0]
    tip_l = Rj([(144, 2)], jaw / 2)[0]
    return dict(parts=[(W(up), z), (W(lo), z), (W(ear), z)], details=[W(eye), W(teeth_u), W(teeth_l)],
                upper=tuple(W([tip_u])[0]), lower=tuple(W([tip_l])[0]), gape=tuple(W([G])[0]),
                eye=tuple(W([(20, -35)])[0]))


def snake(path, w=18, head=True):
    """a snake band along path (its head at the path's end)"""
    P = smooth(*path)
    parts = [tube(P, w, w * 0.6)]
    det = []
    if head:
        e, d = P[-1], P[-1] - P[-4]
        a = math.atan2(d[1], d[0])
        parts.append(ellp(e[0] + math.cos(a) * w * 0.4, e[1] + math.sin(a) * w * 0.4, w * 0.9, w * 0.62, 16,
                          ang=a))
        det.append(seg((e[0] + math.cos(a) * w * 0.5 - math.sin(a) * w * 0.2,
                        e[1] + math.sin(a) * w * 0.5 + math.cos(a) * w * 0.2),
                       (e[0] + math.cos(a) * w * 0.9 - math.sin(a) * w * 0.2,
                        e[1] + math.sin(a) * w * 0.9 + math.cos(a) * w * 0.2)))
    return dict(parts=parts, details=det, path=P)


def bird(x, y, s, face=1):
    """a perched bird (raven) in profile, (x, y) = its feet"""
    f = face
    body = ellp(x, y - 24 * s, 26 * s, 15 * s, 18, ang=-0.5 * f)
    headp = ellp(x + f * 20 * s, y - 44 * s, 11 * s, 10 * s, 14)
    beak = np.array([(x + f * 28 * s, y - 48 * s), (x + f * 46 * s, y - 42 * s), (x + f * 28 * s, y - 39 * s)])
    tail = np.array([(x - f * 16 * s, y - 16 * s), (x - f * 44 * s, y + 4 * s), (x - f * 36 * s, y + 10 * s),
                     (x - f * 8 * s, y - 8 * s)])
    leg = capsule((x, y - 12 * s), (x + f * 2 * s, y), 3 * s)
    return dict(parts=[body, headp, beak, tail, leg],
                details=[smooth((x - f * 14 * s, y - 30 * s), (x + f * 4 * s, y - 24 * s), (x + f * 16 * s, y - 32 * s))])


def spear(p0, p1, w=7):
    p0, p1 = _A(p0), _A(p1)
    d = (p1 - p0) / (np.hypot(*(p1 - p0)) + 1e-9)
    n = np.array([-d[1], d[0]])
    head = np.array([p1, p1 - d * 46 + n * 12, p1 - d * 54, p1 - d * 46 - n * 12])
    return [capsule(p0, p1 - d * 40, w / 2), head]


def sword(p_hilt, p_tip, w=12):
    p0, p1 = _A(p_hilt), _A(p_tip)
    d = (p1 - p0) / (np.hypot(*(p1 - p0)) + 1e-9)
    n = np.array([-d[1], d[0]])
    blade = np.array([p0 + n * w / 2, p1 - d * 14 + n * w / 2, p1, p1 - d * 14 - n * w / 2, p0 - n * w / 2])
    guard = capsule(p0 + n * 22, p0 - n * 22, 6)
    grip = capsule(p0, p0 - d * 34, 6, 5)
    pom = ellp(*(p0 - d * 40), 9, 9, 12)
    return [blade, guard, grip, pom]


# =================================================================== panels
def _begin(sk, t0):
    T0 = cards._t(sk, t0)
    return T0, len(sk.items), sk.layer


def _end(sk, i0, T0, dur, L):
    sk.on(L)
    cards._fit(sk, i0, T0, dur, stretch=False)


def _panel_slab(sk, x0, y0, x1, y1, T0, dur, seed=1, bw=26, tint=None, col=STONE, chips=6, amp=3.0):
    O = worn_rect(x0, y0, x1, y1, seed=seed, amp=amp)
    F = worn_rect(x0 + bw, y0 + bw, x1 - bw, y1 - bw, seed=seed + 7, amp=1.4, r=6)
    slab(sk, O, F, T0, dur, col=col, tint=tint, border_w=bw, seed=seed, chips=chips)
    return O, F


def _bb(F, pad=2):
    F = _A(F)
    return (F[:, 0].min() + pad, F[:, 1].min() + pad, F[:, 0].max() - pad, F[:, 1].max() - pad)


def _merge(*figs):
    parts, det = [], []
    for f in figs:
        if isinstance(f, dict):
            parts += f['parts']
            det += f.get('details', [])
        else:
            parts += list(f)
    return parts, det


def giants_hall(sk, x=960, y=540, s=1.0, t0=0.0, dur=4.0, surrender=False, stake=False, leaf=False, seed=11):
    """The giant's hall (Vafthrudnismal), a different telling cut in stone (shots 036, 111, 145): a large seated
    giant at the left on a bench and a standing wanderer in a broad hat with a staff at the right, heads close.
    surrender=True: the giant's hand lifts, open, beside his head (he has lost). stake=True: between them a small
    stake topped by a head shape (the wager). leaf=True: a small green leaf cut at the lower right (shot 145; the
    leaf is the accent green). Panel 1240 x 720 at s=1. Returns {'rect', 'giant_head', 'wanderer_head', 'leaf'}."""
    T0, i0, L = _begin(sk, t0)
    W_, H_ = 1240 * s, 720 * s
    x0, y0 = x - W_ / 2, y - H_ / 2
    _O, _F = _panel_slab(sk, x0, y0, x0 + W_, y0 + H_, T0, dur * 0.25, seed=seed)
    fl = y0 + H_ - 60 * s
    hand_f = (x - 10 * s, y - 225 * s) if surrender else (x - 60 * s, y - 10 * s)   # full build 5: a raised arm reaching up and out, not a square elbow
    g = seated(x - 300 * s, fl - 175 * s, 760 * s, face=1, hand_f=hand_f, beard=True)
    w = man(x + 190 * s, fl, 520 * s, face=-1, hat=True, beard=True, cloak=True,
            hand_f=(x + 100 * s, y - 20 * s), hand_b=(x + 260 * s, fl - 230 * s))
    parts, det = _merge(g, w)
    hf = w['hand_f']
    parts += spear((hf[0] + 6 * s, fl - 10 * s), (hf[0] - 4 * s, y - 260 * s), w=9 * s)[:1]
    if stake:
        sx = x + 20 * s
        parts.append(capsule((sx, fl), (sx, fl - 230 * s), 8 * s))
        parts += _head(sx, fl - 262 * s, 30 * s, face=1, nose=False)
    sk.on(L)
    raise_parts(sk, parts, det, T0 + dur * 0.25, dur * 0.55, depth=s, clip=_bb(_F))
    lichen(sk, (x0 + 20, y0 + 20, x0 + W_ - 20, y0 + H_ - 20), n=int(36 * s + 8), dots=int(140 * s + 40), seed=seed,
           t0=T0 + dur * 0.75, dur=dur * 0.2)
    out_leaf = None
    if leaf:
        sk.on(L + 0.45)
        sk.at(T0 + dur * 0.9)
        out_leaf = (x0 + W_ - 150 * s, y0 + H_ - 120 * s)
        cards.leaf_glyph(sk, *out_leaf, s=1.4 * s, ang=-0.6)
    _end(sk, i0, T0, dur, L)
    return dict(rect=(x0, y0, x0 + W_, y0 + H_), giant_head=g['head'], wanderer_head=w['head'], leaf=out_leaf)


def _trunk(x, y_bot, y_top, w, rng):
    P = [(x - w / 2, y_bot), (x - w * 0.36, y_top), (x + w * 0.36, y_top), (x + w / 2, y_bot)]
    parts = [np.array(P)]
    for k in range(2):
        yy = y_top + (y_bot - y_top) * rng.uniform(0.15, 0.55)
        sgn = 1 if k % 2 else -1
        parts.append(capsule((x + sgn * w * 0.3, yy), (x + sgn * w * 1.4, yy - w * rng.uniform(0.9, 1.6)), w * 0.18,
                             w * 0.1))
    return parts


def iron_wood(sk, x=960, y=540, s=1.0, t0=0.0, dur=4.0, seed=12):
    """The Iron Wood (shot 066): an old giantess seated, hooded, among bare trunks, three wolf cubs at her knees.
    Panel 1240 x 720 at s=1. Returns {'rect', 'head', 'cubs': [(x, y)]}."""
    T0, i0, L = _begin(sk, t0)
    W_, H_ = 1240 * s, 720 * s
    x0, y0 = x - W_ / 2, y - H_ / 2
    _O, _F = _panel_slab(sk, x0, y0, x0 + W_, y0 + H_, T0, dur * 0.25, seed=seed)
    rng = np.random.default_rng(seed)
    fl = y0 + H_ - 60 * s
    parts, det = [], []
    for tx in (x0 + 110 * s, x0 + 240 * s, x0 + W_ - 120 * s, x0 + W_ - 260 * s, x + 380 * s):
        parts += _trunk(tx, fl, y0 + 60 * s, 46 * s, rng)
    gt = seated(x - 230 * s, fl - 160 * s, 620 * s, face=1, hood=True, gown=True,
                hand_f=(x - 70 * s, fl - 150 * s), hand_b=(x - 140 * s, fl - 220 * s))
    parts += gt['parts']
    det += gt['details']
    cubs = []
    for k, (cx, cy, sc, fc) in enumerate(((x + 30 * s, fl, 1.0, -1), (x + 175 * s, fl, 0.9, 1),
                                          (x + 290 * s, fl, 0.8, -1))):
        wv = wolf(cx, cy, 130 * s * sc, face=fc, jaw=0.2, head_up=0.35 if k == 1 else 0.0)
        parts += wv['parts']
        det += wv['details']
        cubs.append((cx, fl))
    raise_parts(sk, parts, det, T0 + dur * 0.25, dur * 0.55, depth=s, clip=_bb(_F))
    lichen(sk, (x0 + 20, y0 + 20, x0 + W_ - 20, y0 + H_ - 20), n=40, dots=160, seed=seed, t0=T0 + dur * 0.75,
           dur=dur * 0.2)
    _end(sk, i0, T0, dur, L)
    return dict(rect=(x0, y0, x0 + W_, y0 + H_), head=gt['head'], cubs=cubs)


def narrator_panel(sk, k, x=960, y=540, s=1.0, t0=0.0, dur=3.0, seed=None):
    """one of the three narrators (shot 055), a 520 x 720 panel at s=1:
    k=0 a woman rising from a mound (Voluspa's dead seeress), k=1 a giant with his hand on his own neck
    (Vafthrudnismal: he wagers his head), k=2 three figures seated on thrones set one above another (Gylfaginning)."""
    T0, i0, L = _begin(sk, t0)
    seed = 20 + k if seed is None else seed
    W_, H_ = 520 * s, 720 * s
    x0, y0 = x - W_ / 2, y - H_ / 2
    _O, _F = _panel_slab(sk, x0, y0, x0 + W_, y0 + H_, T0, dur * 0.3, seed=seed)
    fl = y0 + H_ - 50 * s
    parts, det = [], []
    if k == 0:
        mound = arc(x, fl, 210 * s, 120 * s, 180, 360, 30)
        parts.append((mound, 20))
        wmn = man(x, fl + 160 * s, 600 * s, face=1, hood=True, gown=True, hand_f=(x + 120 * s, fl - 120 * s),
                  hand_b=(x - 120 * s, fl - 120 * s))
        cut_y = fl - 90 * s
        for P, g in wmn['parts']:
            if P[:, 1].min() < cut_y:
                parts.append((np.vstack([q if q[1] < cut_y else (q[0], cut_y) for q in P]), g))
        det += [d for d in wmn['details'] if _A(d)[:, 1].max() < cut_y]
        det.append(smooth((x - 150 * s, fl - 40 * s), (x, fl - 62 * s), (x + 150 * s, fl - 40 * s)))
    elif k == 1:
        g = man(x, fl, 600 * s, face=1, beard=True, hand_f=None, hand_b=None)
        hx, hy = g['head']
        g = man(x, fl, 600 * s, face=1, beard=True, hand_f=(hx - 4 * s, hy + 62 * s))
        parts += g['parts']
        det += g['details']
    else:
        for j in range(3):
            ty = y0 + 40 * s + j * 205 * s
            tx = x + (j - 1) * 50 * s
            fig = seated(tx - 10 * s, ty + 130 * s, 260 * s, face=1, bench=False, z=10 * j)
            parts += fig['parts']
            det += fig['details']
            parts.append(np.array([(tx - 90 * s, ty + 40 * s), (tx - 60 * s, ty + 40 * s), (tx - 60 * s, ty + 140 * s),
                                   (tx + 60 * s, ty + 140 * s), (tx + 60 * s, ty + 190 * s),
                                   (tx - 90 * s, ty + 190 * s)]))
    raise_parts(sk, parts, det, T0 + dur * 0.3, dur * 0.5, depth=s, clip=_bb(_F))
    lichen(sk, (x0 + 15, y0 + 15, x0 + W_ - 15, y0 + H_ - 15), n=18, dots=70, seed=seed, t0=T0 + dur * 0.8,
           dur=dur * 0.18)
    _end(sk, i0, T0, dur, L)
    return dict(rect=(x0, y0, x0 + W_, y0 + H_))


def three_narrators(sk, x=960, y=540, s=1.0, t0=0.0, dur=5.0, gap=40):
    """shot 055: the three narrator panels side by side (each 520 x 720 at s=1); returns {'rects': [...]}"""
    T0 = cards._t(sk, t0)
    rects = []
    for k in range(3):
        cx = x + (k - 1) * (520 + gap) * s
        rects.append(narrator_panel(sk, k, cx, y, s, T0 + k * dur * 0.3, dur * 0.4)['rect'])
    sk.t = T0 + dur
    return dict(rects=rects)


def saxo_panel(sk, x=960, y=540, s=1.0, t0=0.0, dur=4.0, seed=31):
    """Saxo's telling (shot 113), in a squarer, heavier style (a broad flat border, blockier figures, deeper cut):
    two armed men face each other, a woman between and behind them; the left man holds a sword, the right a spear
    and a round shield. No sprig, no third man. Panel 1240 x 720 at s=1."""
    T0, i0, L = _begin(sk, t0)
    W_, H_ = 1240 * s, 720 * s
    x0, y0 = x - W_ / 2, y - H_ / 2
    _O, _F = _panel_slab(sk, x0, y0, x0 + W_, y0 + H_, T0, dur * 0.25, seed=seed, bw=44 * s, amp=1.5, chips=4)
    fl = y0 + H_ - 70 * s
    woman = man(x, fl - 40 * s, 480 * s, face=1, hood=True, gown=True, hand_f=(x + 50 * s, fl - 260 * s),
                hand_b=(x - 50 * s, fl - 250 * s))
    lm = man(x - 300 * s, fl, 560 * s, face=1, beard=True, hand_f=(x - 170 * s, fl - 330 * s),
             hand_b=(x - 360 * s, fl - 250 * s))
    rm = man(x + 300 * s, fl, 560 * s, face=-1, beard=True, hand_f=(x + 180 * s, fl - 290 * s),
             hand_b=(x + 420 * s, fl - 380 * s))
    parts, det = _merge(woman, lm, rm)
    hf = lm['hand_f']
    parts += sword(hf, (hf[0] + 40 * s, hf[1] - 230 * s), w=16 * s)
    hb = rm['hand_b']
    parts += spear((hb[0] + 4 * s, fl - 10 * s), (hb[0] - 10 * s, y0 + 70 * s), w=11 * s)
    sh = rm['hand_f']
    parts.append(ellp(sh[0] - 20 * s, sh[1] + 40 * s, 80 * s, 80 * s, 26))
    det.append(ell(sh[0] - 20 * s, sh[1] + 40 * s, 18 * s, 18 * s, 0, 10))
    raise_parts(sk, parts, det, T0 + dur * 0.25, dur * 0.55, depth=1.5 * s, line=2.8, inc=1.8, clip=_bb(_F))
    lichen(sk, (x0 + 20, y0 + 20, x0 + W_ - 20, y0 + H_ - 20), n=30, dots=120, seed=seed, t0=T0 + dur * 0.75,
           dur=dur * 0.2)
    _end(sk, i0, T0, dur, L)
    return dict(rect=(x0, y0, x0 + W_, y0 + H_))


def vidar_panel(sk, x=960, y=540, s=1.0, t0=0.0, dur=4.0, seed=41):
    """Vidar in stone (shot 099, Vafthrudnismal 53): a figure with one foot planted in a beast's lower jaw and one
    hand forcing the upper jaw open; the beast's head fills the right of the panel. Panel 860 x 900 at s=1."""
    T0, i0, L = _begin(sk, t0)
    W_, H_ = 860 * s, 900 * s
    x0, y0 = x - W_ / 2, y - H_ / 2
    _O, _F = _panel_slab(sk, x0, y0, x0 + W_, y0 + H_, T0, dur * 0.25, seed=seed)
    fl = y0 + H_ - 60 * s
    bh = beast_head(x + 230 * s, y + 20 * s, 1.75 * s, ang=0.1, jaw=1.0, face=-1)
    bh['parts'].append((capsule((x + 260 * s, y + 30 * s), (x0 + W_ + 40 * s, y - 10 * s), 95 * s, 120 * s), -1))
    up, lo = bh['upper'], bh['lower']
    v = man(x - 250 * s, fl, 600 * s, face=1, hand_f=(up[0] - 2 * s, up[1] + 6 * s),
            hand_b=(x - 360 * s, fl - 260 * s), foot_f=(lo[0] - 10 * s, lo[1] - 16 * s), z=10)
    parts, det = _merge(bh, v)
    raise_parts(sk, parts, det, T0 + dur * 0.25, dur * 0.55, depth=s, clip=_bb(_F))
    lichen(sk, (x0 + 20, y0 + 20, x0 + W_ - 20, y0 + H_ - 20), n=30, dots=110, seed=seed, t0=T0 + dur * 0.75,
           dur=dur * 0.2)
    _end(sk, i0, T0, dur, L)
    return dict(rect=(x0, y0, x0 + W_, y0 + H_), foot=v['foot_f'], hand=v['hand_f'])


# =================================================================== Gosforth
def _cable_frame(sk, x0, y0, x1, y1, w=16, step=16):
    """a cable (rope) moulding as a raised frame: a band with slanting strokes"""
    parts, det = [], []
    for (a, b) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        parts.append(capsule(a, b, w / 2))
        a, b = _A(a), _A(b)
        L = math.hypot(*(b - a))
        d = (b - a) / L
        n = np.array([-d[1], d[0]])
        for k in range(1, int(L / step)):
            c = a + d * k * step
            det.append(np.array([c - n * w * 0.45 - d * 5, c + n * w * 0.45 + d * 5]))
    return parts, det


def gosforth_parts(which, x, y, s=1.0):
    """the carving of one Gosforth panel as (parts, details), laid out in a 600 x 860 * s box centred on (x, y)
    (used by gosforth_panel and, in miniature, on the whole cross). which: 'loki' | 'heimdall' | 'vidar' |
    'crucifixion' | 'beasts' | 'rider'."""
    W_, H_ = 600 * s, 860 * s
    x0, y0 = x - W_ / 2, y - H_ / 2
    fl = y0 + H_ - 50 * s
    parts, det = [], []
    if which == 'loki':
        # the bound figure lying along the foot of the panel, head at the left, cords at limbs and neck
        by = fl - 60 * s
        parts.append(np.array([(x - 40 * s, by - 34 * s), (x + 170 * s, by - 26 * s), (x + 250 * s, by - 6 * s),
                               (x + 250 * s, by + 22 * s), (x + 170 * s, by + 30 * s), (x - 40 * s, by + 34 * s)]))
        parts += _head(x - 85 * s, by - 6 * s, 42 * s, face=-1)
        parts.append(capsule((x - 60 * s, by - 2 * s), (x - 30 * s, by - 2 * s), 22 * s))
        for bx in (x + 30 * s, x + 120 * s, x + 210 * s):
            det.append(seg((bx, by - 32 * s), (bx - 6 * s, by + 32 * s)))
            det.append(seg((bx + 11 * s, by - 32 * s), (bx + 5 * s, by + 32 * s)))
        det.append(smooth((x - 42 * s, by - 32 * s), (x - 48 * s, by), (x - 42 * s, by + 30 * s)))
        # the kneeling woman at the left, holding the bowl out over his face
        wmn = seated(x - 190 * s, fl - 240 * s, 470 * s, face=1, hood=True, gown=True, kneel=True, z=10,
                     hand_f=(x - 60 * s, fl - 310 * s), hand_b=(x - 90 * s, fl - 300 * s))
        parts += wmn['parts']
        det += wmn['details']
        hb = wmn['hand_f']
        parts.append((arc(hb[0] + 18 * s, hb[1] - 18 * s, 54 * s, 30 * s, 0, 180, 16), 12))
        # the snake above, its body coiling down from the upper right, head over the bowl
        sn = snake([(x + 200 * s, y0 + 90 * s), (x + 40 * s, y0 + 170 * s), (x + 190 * s, y0 + 290 * s),
                    (x + 60 * s, y0 + 380 * s), (x + 120 * s, y0 + 470 * s), (hb[0] + 30 * s, hb[1] - 90 * s)],
                   w=28 * s)
        parts += [(P, 5) for P in sn['parts']]
        det += sn['details']
    elif which == 'heimdall':
        for k, fc in enumerate((1, -1)):
            bh = beast_head(x - fc * 190 * s, y0 + 110 * s, 0.75 * s, ang=0.55, jaw=0.9, face=fc)
            parts += bh['parts']
            det += bh['details']
        hm = man(x, fl, 560 * s, face=1, beard=True, hand_f=(x + 120 * s, fl - 330 * s),
                 hand_b=(x - 120 * s, fl - 330 * s))
        parts += hm['parts']
        det += hm['details']
        # the staff held across, and the horn in the front hand
        parts.append(capsule((x - 240 * s, fl - 330 * s), (x + 250 * s, fl - 330 * s), 7 * s))
        hf = hm['hand_f']
        horn = smooth((hf[0], hf[1]), (hf[0] + 50 * s, hf[1] - 40 * s), (hf[0] + 80 * s, hf[1] - 120 * s),
                      (hf[0] + 60 * s, hf[1] - 180 * s))
        parts.append(tube(horn, 30 * s, 9 * s))
    elif which == 'vidar':
        bh = beast_head(x + 150 * s, y0 + 140 * s, 0.95 * s, ang=1.05, jaw=0.8, face=-1)
        parts += bh['parts']
        det += bh['details']
        parts.append((tube(smooth((x + 250 * s, y0 + 30 * s), (x + 200 * s, y0 + 70 * s), (x + 160 * s, y0 + 140 * s)),
                           74 * s, 64 * s), 0))
        up, lo = bh['upper'], bh['lower']
        v = man(x - 110 * s, fl, 470 * s, face=1, hand_f=(up[0] - 10 * s, up[1] + 30 * s),
                hand_b=(x - 210 * s, fl - 230 * s), foot_f=(lo[0] - 6 * s, lo[1] - 6 * s), z=10)
        parts += v['parts']
        det += v['details']
        hf = v['hand_f']
        parts.append(capsule((hf[0] - 20 * s, hf[1] + 60 * s), (up[0], up[1] + 4 * s), 7 * s))
    elif which == 'beasts':
        for k, fc in enumerate((1, -1)):
            bh = beast_head(x - fc * 150 * s, y - 120 * s, 1.0 * s, ang=0.7, jaw=0.8, face=fc)
            parts += bh['parts']
            det += bh['details']
            parts.append((tube(smooth((x - fc * 260 * s, y + 380 * s), (x - fc * 120 * s, y + 120 * s),
                                      (x - fc * 170 * s, y - 100 * s)), 50 * s, 40 * s), 0))
    elif which == 'rider':
        # an upside-down horseman holding a spear: a horse and rider turned head over heels
        hx, hy = x, y
        horse = [ellp(hx, hy, 170 * s, 70 * s, 24)]
        for dx in (-120, -70, 80, 130):
            horse.append(capsule((hx + dx * s, hy - 30 * s), (hx + (dx + 10) * s, hy - 210 * s), 20 * s, 14 * s))
        horse.append(capsule((hx + 140 * s, hy + 10 * s), (hx + 230 * s, hy + 110 * s), 40 * s, 30 * s))
        horse.append(capsule((hx + 230 * s, hy + 110 * s), (hx + 300 * s, hy + 120 * s), 32 * s, 22 * s))
        horse.append(tube(smooth((hx - 160 * s, hy), (hx - 230 * s, hy + 40 * s), (hx - 250 * s, hy + 120 * s)),
                          30 * s, 12 * s))
        parts += horse
        rd = man(x, y + 330 * s, 300 * s, face=1)
        for P, g in rd['parts']:
            parts.append((np.stack([P[:, 0], 2 * (y + 60 * s) - P[:, 1]], 1), 5))
        parts += [(P, 6) for P in spear((x - 220 * s, y + 200 * s), (x + 240 * s, y + 260 * s), w=10 * s)]
    else:
        # the Crucifixion inside a cable moulding: the figure with arms out; below, a spear-bearer and a woman with
        # a long knotted plait; two small beasts at the base
        cp, cd = _cable_frame(None, x0 + 50 * s, y0 + 50 * s, x0 + W_ - 50 * s, y0 + H_ - 50 * s, w=22 * s,
                              step=18 * s)
        parts += cp
        det += cd
        cx, cy = x, y0 + 270 * s
        parts += _head(cx, cy - 120 * s, 38 * s, face=1, nose=False)
        parts.append(np.array([(cx - 56 * s, cy - 76 * s), (cx + 56 * s, cy - 76 * s), (cx + 44 * s, cy + 130 * s),
                               (cx + 62 * s, cy + 220 * s), (cx - 62 * s, cy + 220 * s), (cx - 44 * s, cy + 130 * s)]))
        parts.append(capsule((cx - 190 * s, cy - 62 * s), (cx + 190 * s, cy - 62 * s), 22 * s))
        for sx in (-1, 1):
            parts.append(ellp(cx + sx * 196 * s, cy - 62 * s, 24 * s, 24 * s, 12))
        det.append(seg((cx - 40 * s, cy + 130 * s), (cx + 40 * s, cy + 130 * s)))
        gl = y0 + H_ - 130 * s
        sp_ = man(x - 140 * s, gl, 270 * s, face=1, hand_f=(x - 90 * s, gl - 170 * s), z=10)
        parts += sp_['parts']
        det += sp_['details']
        parts += [(P, 12) for P in spear((x - 110 * s, gl - 110 * s), (x - 30 * s, cy + 40 * s), w=7 * s)]
        wm = man(x + 150 * s, gl, 260 * s, face=-1, gown=True, hand_f=(x + 100 * s, gl - 160 * s), z=20)
        parts += wm['parts']
        det += wm['details']
        hx, hy = wm['head']
        det.append(smooth((hx + 16 * s, hy), (hx + 28 * s, hy + 50 * s), (hx + 20 * s, hy + 100 * s),
                          (hx + 30 * s, hy + 140 * s)))
        for sx in (-1, 1):
            wv = wolf(x + sx * 150 * s, y0 + H_ - 80 * s, 90 * s, face=-sx, jaw=0.3)
            parts += wv['parts']
    return parts, det


def gosforth_panel(sk, which='loki', x=960, y=540, s=1.0, t0=0.0, dur=4.0, seed=None):
    """Gosforth Cross panels drawn as worn relief, simplified but not improved (Historic England list entry 1012643):
      'loki'        (west face, foot): a bound figure lying, a snake above him, a kneeling woman holding out a bowl
      'heimdall'    (west face): a man holding a horn, with a staff held across, beast heads above
      'vidar'       (east face, top): a beast head hanging down, a figure with a staff at its jaw, foot on the
                    lower jaw (forcing the jaws)
      'crucifixion' (east face): a figure with arms out within a cable-moulded frame; below, a spear-bearer and a
                    woman with a long knotted plait
    Each a 600 x 860 panel at s=1 (red sandstone: stone with a faint terracotta tint)."""
    T0, i0, L = _begin(sk, t0)
    seed = {'loki': 51, 'heimdall': 52, 'vidar': 53, 'crucifixion': 54}[which] if seed is None else seed
    W_, H_ = 600 * s, 860 * s
    x0, y0 = x - W_ / 2, y - H_ / 2
    _O, _F = _panel_slab(sk, x0, y0, x0 + W_, y0 + H_, T0, dur * 0.25, seed=seed, tint=TERRA, bw=30 * s, amp=4.5, chips=9)
    parts, det = gosforth_parts(which, x, y, s)
    raise_parts(sk, parts, det, T0 + dur * 0.25, dur * 0.55, depth=s * 0.9, line=2.4, clip=_bb(_F))
    lichen(sk, (x0 + 18, y0 + 18, x0 + W_ - 18, y0 + H_ - 18), n=28, dots=120, seed=seed, t0=T0 + dur * 0.75,
           dur=dur * 0.2)
    _end(sk, i0, T0, dur, L)
    return dict(rect=(x0, y0, x0 + W_, y0 + H_))


def _person(sk, x, y, H, a=0.9):
    """a plain modern standing person in ink outline (the scale figure beside the cross: 1.75 m)"""
    r = 0.065 * H
    hx, hy = x, y - H + r
    P = smooth((x - 0.02 * H, hy + r), (x - 0.13 * H, y - 0.80 * H), (x - 0.15 * H, y - 0.55 * H),
               (x - 0.14 * H, y - 0.40 * H), (x - 0.08 * H, y - 0.38 * H), (x - 0.08 * H, y), (x - 0.01 * H, y),
               (x, y - 0.42 * H), (x + 0.01 * H, y), (x + 0.08 * H, y), (x + 0.08 * H, y - 0.38 * H),
               (x + 0.14 * H, y - 0.40 * H), (x + 0.15 * H, y - 0.55 * H), (x + 0.13 * H, y - 0.80 * H),
               (x + 0.02 * H, hy + r))
    sk.occ(np.vstack([P, ellpoly(hx, hy, r, r * 1.1, 16)]), dur=0.2)
    sk.add(ell(hx, hy, r, r * 1.1, 200, 10), w=2.0, a=a, wob=0.15, dur=0.15)
    sk.add(P, w=2.0, a=a, wob=0.2, dur=0.3)
    sk.wash(P, UMBERW, a=0.25, dur=0.4)


def gosforth_cross(sk, x=960, y_base=1000, s=1.0, t0=0.0, dur=5.0, face='west', figure=True, ground=True, seed=61):
    """The Gosforth Cross whole (shots 116, 147): a tall slender red-sandstone cross, 4.42 m, drawn simplified but
    faithful: a three-stepped socle; the shaft round in its lower part (about 0.32 m thick, a bark-like pattern at
    its foot, two roll bands where it turns square); the upper shaft square and tapering, carved on the face shown
    (face='west': beast heads, Heimdall with horn and staff, an upside-down rider, the bound Loki and Sigyn at its
    foot; face='east': beast heads with a figure at a jaw, the Crucifixion within a cable frame); a small ring-head
    with a central boss. Scale: 1 m = 190 * s px; the whole cross about 840 px tall at s=1; y_base = ground line.
    figure: a plain standing person (1.75 m) to the right for scale. Returns {'top', 'base', 'panels': {name: (x0,
    y0, x1, y1)}, 'head': (x, y), 'm': px per metre}."""
    T0, i0, L = _begin(sk, t0)
    m = 190 * s
    yb = y_base
    if ground:
        sk.add(smooth((x - 700 * s, yb + 4), (x - 200 * s, yb - 2), (x + 300 * s, yb + 3), (x + 760 * s, yb)), w=3.4,
               a=0.9, wob=0.6, dur=dur * 0.1)
        rng = np.random.default_rng(seed)
        for k in range(26):
            gx = x + rng.uniform(-680, 720) * s
            sk.add(seg((gx, yb + 2), (gx + rng.uniform(-6, 6), yb - rng.uniform(8, 22))), w=1.3, a=0.6, wob=0.1,
                   dur=0.03)
        gw = smooth((x - 760 * s, yb + 2), (x - 300 * s, yb - 1), (x + 300 * s, yb + 3), (x + 800 * s, yb + 1),
                    (x + 700 * s, yb + 50), (x + 200 * s, yb + 75), (x - 400 * s, yb + 70), (x - 760 * s, yb + 40))
        sk.wash(gw, OLIVE, a=0.18, dur=0.6)
    # the socle: three steps
    parts, det = [], []
    sh = 0.13 * m
    for k, wdt in enumerate((1.45, 1.12, 0.80)):
        ya = yb - (k + 1) * sh
        parts.append(np.array([(x - wdt * m / 2, ya), (x + wdt * m / 2, ya), (x + wdt * m / 2, ya + sh),
                               (x - wdt * m / 2, ya + sh)]))
    y_shaft0 = yb - 3 * sh
    h_round = 1.45 * m
    h_sq = 2.05 * m
    r0, r1 = 0.17 * m, 0.155 * m
    y_r1 = y_shaft0 - h_round
    parts.append(np.array([(x - r0, y_shaft0), (x - r1, y_r1), (x + r1, y_r1), (x + r0, y_shaft0)]))
    # bark-like pattern at the foot, two roll bands at the change to square
    for k in range(7):
        u = (k + 0.5) / 7 * 2 - 1
        xx = x + u * r0 * 0.92
        det.append(smooth((xx, y_shaft0 - 4), (xx + 3 * s, y_shaft0 - 0.2 * m), (xx - 2 * s, y_shaft0 - 0.42 * m)))
    for yy in (y_r1 + 0.05 * m, y_r1 + 0.13 * m):
        det.append(smooth((x - r1, yy - 3), (x, yy + 5), (x + r1, yy - 3)))
    # the square upper shaft: its lower edge drops in a curve over the round part
    w0, w1 = 0.30 * m, 0.22 * m
    y_top = y_r1 - h_sq
    sqp = np.vstack([[(x - w0 / 2, y_r1 + 0.02 * m)], smooth((x - w0 / 2, y_r1 + 0.02 * m), (x, y_r1 + 0.16 * m),
                                                              (x + w0 / 2, y_r1 + 0.02 * m)),
                     [(x + w1 / 2, y_top), (x - w1 / 2, y_top)]])
    parts.append(sqp)
    # the panel on the face shown, in miniature (simplified marks of its carvings)
    pw0, pw1 = w0 - 0.06 * m, w1 - 0.05 * m
    py0, py1 = y_top + 0.05 * m, y_r1 - 0.05 * m
    det.append(np.array([(x - pw1 / 2, py0), (x + pw1 / 2, py0), (x + pw0 / 2, py1), (x - pw0 / 2, py1),
                         (x - pw1 / 2, py0)]))
    panels = {}
    hh = py1 - py0
    if face == 'west':
        seq = [('beasts', 0.0, 0.14), ('heimdall', 0.14, 0.45), ('rider', 0.45, 0.68), ('loki', 0.68, 1.0)]
    else:
        seq = [('beasts', 0.0, 0.14), ('vidar', 0.14, 0.38), ('crucifixion', 0.38, 1.0)]
    mini_parts, mini_det = [], []
    for nm, a_, b_ in seq:
        ya, yb_ = py0 + hh * a_, py0 + hh * b_
        panels[nm] = (x - pw0 / 2, ya, x + pw0 / 2, yb_)
        u = ((ya + yb_) / 2 - py0) / hh
        wloc = pw1 + (pw0 - pw1) * u
        sc = min(wloc * 0.92 / 600, (yb_ - ya) * 0.95 / 860)
        mp, md = gosforth_parts(nm, x, (ya + yb_) / 2, sc)
        mini_parts += [(P if not isinstance(P, tuple) else P[0], 50 + (P[1] if isinstance(P, tuple) else 0))
                       for P in mp]
        mini_det += md
        det.append(seg((x - wloc / 2 + 2, yb_), (x + wloc / 2 - 2, yb_)))
    # the head: a small ring-head with four short arms and a central boss
    hy = y_top - 0.26 * m
    R_ = 0.30 * m
    arm_w = 0.17 * m
    head = [np.array([(x - arm_w / 2, y_top + 0.02 * m), (x + arm_w / 2, y_top + 0.02 * m), (x + arm_w * 0.6, hy + R_),
                      (x - arm_w * 0.6, hy + R_)])]
    for ang in (0, 90, 180, 270):
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        n_ = np.array([-s_, c])
        p0 = np.array([x, hy]) + np.array([c, s_]) * 0.0
        p1 = np.array([x, hy]) + np.array([c, s_]) * R_ * (1.05 if ang != 90 else 1.0)
        a_end = arm_w * 0.62
        head.append(np.array([p0 + n_ * arm_w * 0.42, p1 + n_ * a_end, p1 - n_ * a_end, p0 - n_ * arm_w * 0.42]))
    ring = tube(arc(x, hy, R_ * 0.72, R_ * 0.72, 0, 360, 48), 0.05 * m)
    parts += head
    parts.append(ring[: len(ring) // 2])
    det.append(ell(x, hy, R_ * 0.72 + 0.025 * m, R_ * 0.72 + 0.025 * m, 0, 6))
    det.append(ell(x, hy, R_ * 0.72 - 0.025 * m, R_ * 0.72 - 0.025 * m, 0, 6))
    parts.append(ellp(x, hy, 0.06 * m, 0.06 * m, 16))
    det.append(ell(x, hy, 0.03 * m, 0.03 * m, 0, 6))
    sk.on(L)
    sk.at(T0 + dur * 0.1)
    raise_parts(sk, parts, det, T0 + dur * 0.1, dur * 0.55, depth=0.7 * s, line=2.6, surf=0.55, rim=0.5,
                shadow=0.0, inc=1.3)
    sk.on(L + 0.5)
    raise_parts(sk, mini_parts, mini_det, T0 + dur * 0.45, dur * 0.35, depth=0.22 * s, line=1.1, surf=0.5, rim=0.35,
                shadow=0.35, inc=0.8, clip=(x - pw1 / 2, py0, x + pw1 / 2, py1))
    # sandstone colour and the round shaft's shading (light from the upper left: the right side darker)
    sk.on(L + 0.25)
    for P in parts:
        sk.items.append(('w', P, tuple(TERRA), _a(0.16), sk.layer, T0 + dur * 0.6, dur * 0.3))
    sk.items.append(('w', np.array([(x + r1 * 0.25, y_r1), (x + r1, y_r1), (x + r0, y_shaft0),
                                    (x + r0 * 0.25, y_shaft0)]), tuple(DARK), _a(0.25), sk.layer, T0 + dur * 0.65,
                     dur * 0.3))
    sk.items.append(('w', np.array([(x + w0 * 0.3, y_r1), (x + w0 / 2, y_r1), (x + w1 / 2, y_top),
                                    (x + w1 * 0.3, y_top)]), tuple(DARK), _a(0.15), sk.layer, T0 + dur * 0.65,
                     dur * 0.3))
    sk.on(L)
    lichen(sk, (x - r0, y_top, x + r0, y_shaft0), n=16, dots=60, seed=seed, t0=T0 + dur * 0.75, dur=dur * 0.15)
    if figure:
        sk.on(L + 0.5)
        sk.at(T0 + dur * 0.85)
        _person(sk, x + 1.05 * m, yb, 1.75 * m)
    _end(sk, i0, T0, dur, L)
    return dict(top=(x, hy - R_), base=(x, yb), panels=panels, head=(x, hy), m=m)


# =================================================================== Kirk Andreas (Thorwald's Cross)
def _ring_chain(x, y0, y1, w):
    """a simple ring-chain run down the cross-shaft (as incised lines): linked rings with a lozenge between"""
    det = []
    step = w * 1.1
    n = int((y1 - y0) / step)
    for k in range(n):
        cy = y0 + (k + 0.5) * step
        det.append(ell(x, cy, w * 0.34, w * 0.34, 0, 10))
        det.append(np.array([(x - w * 0.42, cy + step * 0.5), (x, cy + step * 0.2), (x + w * 0.42, cy + step * 0.5),
                             (x, cy + step * 0.8), (x - w * 0.42, cy + step * 0.5)]))
    return det


def kirk_andreas(sk, face='A', x=960, y=540, s=1.0, t0=0.0, dur=4.0, seed=71):
    """Thorwald's Cross, Kirk Andreas, Isle of Man (shots 120, 121): a broken slab of grey slate, its top edge
    broken off; the lower arm of the carved cross runs up its middle (a raised shaft with ring-chain), figures
    beside it. face='A': a man with a spear pointed down, a bird at his shoulder, his foot in the open mouth of a
    wolf below (usually read as Odin and Fenrir). face='B': a figure holding a cross and a book, treading on a
    knotted serpent. Panel about 900 x 920 at s=1. Returns {'rect', 'foot', 'bird', 'shaft_x'}."""
    T0, i0, L = _begin(sk, t0)
    W_, H_ = 900 * s, 920 * s
    x0, y0 = x - W_ / 2, y - H_ / 2
    rng = np.random.default_rng(seed + (0 if face == 'A' else 1))
    # the broken outline: straight sides and bottom, a jagged top
    top = [(x0 + W_, y0 + 120 * s)]
    for k in range(1, 9):
        top.append((x0 + W_ - k * W_ / 9, y0 + rng.uniform(20, 160) * s))
    top.append((x0, y0 + 90 * s))
    O = np.vstack([[(x0, y0 + H_), (x0 + W_, y0 + H_)], top])
    O = cards._resample(np.vstack([O, O[:1]]), 20.0)[:-1]
    O = O + rng.normal(0, 1.5, O.shape)
    slab(sk, O, None, T0, dur * 0.25, col=STONE, tint=IRON, seed=seed, chips=10)
    sk.on(L)
    parts, det = [], []
    sx = x - 40 * s if face == 'A' else x + 40 * s
    sw = 130 * s
    yt = y0 + 170 * s
    shaft = np.array([(sx - sw / 2, yt), (sx + sw / 2, yt), (sx + sw / 2, y0 + H_ - 40 * s), (sx - sw / 2, y0 + H_ - 40 * s)])
    parts.append(shaft)
    det += _ring_chain(sx, yt + 20 * s, y0 + H_ - 60 * s, sw * 0.8)
    fl = y0 + H_ - 60 * s
    out = {}
    if face == 'A':
        fx = sx + 260 * s
        wv = wolf(fx + 40 * s, fl, 300 * s, face=-1, jaw=0.9, head_up=0.9)
        mo = wv['mouth']
        od = man(fx + 10 * s, fl - 230 * s, 500 * s, face=-1, beard=True, foot_f=(mo[0] + 6 * s, mo[1] - 6 * s),
                 hand_f=(fx - 90 * s, fl - 470 * s), hand_b=(fx + 80 * s, fl - 520 * s))
        parts += wv['parts'] + od['parts']
        det += wv['details'] + od['details']
        hf = od['hand_f']
        parts += spear((hf[0] + 30 * s, hf[1] - 200 * s), (mo[0] - 60 * s, mo[1] + 20 * s), w=9 * s)
        sh = od['shoulder_b']
        b = bird(sh[0] + 4 * s, sh[1] - 4 * s, 1.5 * s, face=-1)
        parts += b['parts']
        det += b['details']
        out = dict(foot=od['foot_f'], bird=(sh[0], sh[1] - 40 * s))
    else:
        fx = sx - 260 * s
        sn = snake([(fx - 190 * s, fl - 20 * s), (fx - 90 * s, fl - 110 * s), (fx + 10 * s, fl - 30 * s),
                    (fx - 60 * s, fl + 10 * s), (fx - 140 * s, fl - 70 * s), (fx + 40 * s, fl - 120 * s),
                    (fx + 150 * s, fl - 60 * s), (fx + 170 * s, fl + 0 * s)], w=30 * s)
        parts += sn['parts']
        det += sn['details']
        fg = man(fx, fl - 100 * s, 520 * s, face=1, gown=True, hand_f=(fx + 110 * s, fl - 420 * s),
                 hand_b=(fx - 120 * s, fl - 380 * s))
        parts += fg['parts']
        det += fg['details']
        hf = fg['hand_f']
        parts.append(capsule((hf[0], hf[1] + 70 * s), (hf[0], hf[1] - 220 * s), 8 * s))
        parts.append(capsule((hf[0] - 45 * s, hf[1] - 160 * s), (hf[0] + 45 * s, hf[1] - 160 * s), 8 * s))
        hb = fg['hand_b']
        parts.append(np.array([(hb[0] - 44 * s, hb[1] - 60 * s), (hb[0] + 20 * s, hb[1] - 66 * s),
                               (hb[0] + 26 * s, hb[1] + 20 * s), (hb[0] - 38 * s, hb[1] + 26 * s)]))
        det.append(seg((hb[0] - 34 * s, hb[1] - 50 * s), (hb[0] - 28 * s, hb[1] + 14 * s)))
        out = dict(foot=(fx, fl - 100 * s), bird=None)
    raise_parts(sk, parts, det, T0 + dur * 0.25, dur * 0.55, depth=0.8 * s, col=IRON, surf=0.35)
    lichen(sk, (x0 + 20, y0 + 120 * s, x0 + W_ - 20, y0 + H_ - 20), n=34, dots=130, seed=seed, t0=T0 + dur * 0.75,
           dur=dur * 0.2)
    _end(sk, i0, T0, dur, L)
    return dict(rect=(x0, y0, x0 + W_, y0 + H_), shaft_x=sx, **out)


def four_panels(sk, x=960, y=500, s=0.42, t0=0.0, dur=5.0, labels=True, gap=36):
    """shot 122: the three Gosforth panels (Loki, Heimdall, Vidar) and Kirk Andreas face A side by side, with names
    lettered under them in lighter line, each with a question mark (no inscription names them).
    Returns {'rects': [...], 'label_y'}."""
    T0 = cards._t(sk, t0)
    L = sk.layer
    ws = [600, 600, 600, 900]
    tot = sum(ws) * s + gap * 3
    xa = x - tot / 2
    rects = []
    for k, (wd, nm) in enumerate(zip(ws, ('loki', 'heimdall', 'vidar', 'A'))):
        cx = xa + wd * s / 2
        sk.on(L)
        if nm == 'A':
            r = kirk_andreas(sk, 'A', cx, y, s * 0.935, T0 + k * dur * 0.15, dur * 0.4)['rect']
        else:
            r = gosforth_panel(sk, nm, cx, y, s, T0 + k * dur * 0.15, dur * 0.4)['rect']
        rects.append(r)
        xa += wd * s + gap
    ly = max(r[3] for r in rects) + 64
    if labels:
        sk.on(L + 1)
        for k, (r, nm) in enumerate(zip(rects, ('Loki?', 'Heimdall?', 'Vidar?', 'Odin?'))):
            sk.at(T0 + dur * (0.75 + 0.05 * k))
            cards._text(sk, nm, (r[0] + r[2]) / 2, ly, size=48, font='serif_i', a=0.6)
    sk.on(L)
    sk.t = T0 + dur
    return dict(rects=rects, label_y=ly)
