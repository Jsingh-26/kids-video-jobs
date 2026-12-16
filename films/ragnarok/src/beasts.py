"""Myths in Ink, film 2 (Ragnarok): the NEW RIGS (plan 5b, "New rigs this film truly needs").

Owned by the beasts builder. Uses the engine (ink2), the palette (pal) and figs.Fig; every helper copied from cast.py
carries a beasts_ / _b prefix, so edits to cast.py never break this module.

CONVENTIONS (same as cast.py)
  Every rig builds a BFig (a figs.Fig) in side view facing +x, ground at y=0, up is -y, and stores named points in
  F.anchors (local coords). Write it into a Sketch with  put(sk, F, x, y, s=1, f=1, ang=0)  (f=-1 faces left,
  ang rotates the whole rig, + clockwise, about its local origin), or get dynamic items for one frame with
  items(F, x, y, s, f, layer, ang, t_rev, u). anchor(F, name, x, y, s, f, ang) maps an anchor to the frame.
  Layers: a rig placed at layer L uses L-4 .. L+4. Place rigs that overlap 10 layers apart.
  Inking order (put): the rig's paper (occluders) goes down with its first stroke, main contours first, fine lines
  after, washes bleed in from 40% of the inking time.
  silhouette(F, tone='ink'|'grey') turns any rig into a flat silhouette (scale strokes / incised lines optional).

PUBLIC API
  wolf     wolf(pose, phase, jaw, head, tail, kind, age, col, collar, chain_to, stain, fetter, detail) -> BFig
             poses: stand | walk | trot | lope | gallop | howl (sitting) | howl_stand | snarl | stalk | sit
             kind: wolf | garm (collar, chain, dark chest stain) | fenrir (dark, heavy) | cub (age 0.3-0.6)
             anchors: head, eye, nose, jaw_tip, jaw_hinge, chest, collar, back, tail_root, paw_ff..
           wolf_dyn(u, x, y, s, f, gait, speed, layer, ...) one running / walking wolf per frame
           fenrir_jaws(sk, x, ground_y, s, f, jaw, ...) the giant head framing: lower jaw on the earth, upper jaw
             against (and out of) the sky; furrow, foreleg with snapped fetter. anchors returned as a dict.
           fenrir_jaws_dyn(u, ..., jaw=fn) the jaw closing as the cut
           wolf_head(jaw, kind, head, ..., big=False|True, s_big) the head alone; big=True is the close-up (s 5-12,
             put(..., lw=2.2-3)): the same illustrator's head as Fenrir's (_bighead), with a ruff of long locks
           (fenrir_head / wolf_head(big=True) share _bighead: nose pad and nostril, black lips, a few teeth, brow
             ridge, glinting eye, reed-pen fur locks and broken hatching, ochre-umber washes)
  sleipnir sleipnir(phase, gait, leap, saddle, col, ...) -> BFig   gait: stand | walk | gallop | leap
             anchors: saddle (seat of a rider), cantle, rein (mouth ring), withers, stirrup
           sleipnir_dyn(u, x, y, s, f, gait, speed, layer) gallop cycle;  sleipnir_leap_dyn(u, x0, x1, y, ...)
  serpent  serpent_coils(sk, x0, x1, horizon_y, ...) humps on the sea's rim (silhouette, scale strokes)
           serpent_head(sk, x, y, s, f, mouth, vapour, u) the head rising, breathing stippled vapour
           serpent_body(spine, widths, ...) -> BFig (any path: knots, the Manx slab), serpent_swim(u, ...) dyn
           snake_hanging(sk, x, y, s, f, drop, u) the small snake over the bound figure (anchor fang)
  ship     longship(view='side'|'three_quarter', kind='plain'|'funeral'|'naglfar', ...) -> BFig
             anchors: helm (where a steersman stands), tiller, pyre_top, bow, stern, deck (crew points), waterline
           rollers(sk, x0, x1, y, ...) ; pyre(sk, x, y, w, h, fire, u) ; pyre_fire(u, ...) (ochre, never accent)
  tree     yggdrasil(sk, x, y, s, green=False, worlds=False, shiver=0, u=0) ; yggdrasil_dyn(u, ...)
             anchors (returned dict): crown, trunk_top, root_well, root_seat, root_far, worlds
           hoddmimir_wood(sk, x, y, w, h, ...) close trunks, green, a hollow for two figures (anchor hollow)
  bird     bird(kind='eagle'|'raven'|'nidhogg', pose, flap, ...) -> BFig
             eagle poses: glide | flap | stoop | strike | rise (with fish);  raven: perch | fly (silhouette);
             nidhogg: rise (winged silhouette with small limp shapes on the wings)
           bird_dyn(u, kind, path, ...) flight along a path
  sky      sun_disc(sk, x, y, r, drain, veil, ...) ; moon_disc(sk, ...) ; disc_driver(...) a small line driver;
           sun_drain(u, t0, dur) the 0..1 driver for the ochre draining to umber; ochre_level(...)
  props    hammer, horn, bowl, net, salmon, fetter, chain, playing_pieces, knife, nail_parings, shoe_sole,
           shoe_scraps, thick_shoe, balance, (all: fn(sk, x, y, s=1, f=1, ang=0, ...) desk-size free-standing)
           (fix round 1) sword(sk, x, y, s, f, ang, dotted=False) a Viking sword / its dotted outline (missing);
           scabbard_empty(sk, x, y, s, f, ang) the empty scabbard with the dotted hilt; thick_shoe now a turnshoe
           on a sole of stitched leather offcuts; shoe_layers(sk, cx, cy, s, t_upper, lands, layer) drop-in for
           ch4_thick_shoe (layer by layer); cobbler_trim(sk, x, y, s, knife=True) the knife trimming a toe-scrap
  FIX ROUND 1: every wolf (wolf(), wolf_dyn, silhouettes, cubs) carries _canid_head, the same illustrator's head
           as fenrir_head / wolf_head(big=True), thinned for body size; Sleipnir has a horse's head with bridle;
           the serpent head is heavy, plated, low, slit-eyed (serpent_rising neck_h default 150); yggdrasil() is
           an ASH (tall straight trunk, pinnate leaf sprays, well and Heimdall's seat at the roots, worlds on
           branches; frames whole at s 0.86 on set_tree('whole'); anchor bbox); Garm's stain a matted streak

COLOUR RULES: accent ink (sk.red, mistletoe green) appears here ONLY in the green Hoddmimir's-wood variant of the
tree. Fire is ochre / EMBER wash with ink line. No blood colour: Garm's chest stain is an umber (DARK) wash.
"""
import math
import numpy as np
from figs import Fig
from ink2 import (seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot, wave, Sketch, at_time, GLOW, HIC,
                  clip_below, clip_poly_below, hatch_lines)
from pal import (OCHRE, GOLDW, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, SKIN, SKIN2, SKIN3,
                 LINEN, FIRE, GREENW, EMBER, IRON, GOLDH)

TAU = 2 * math.pi
WOOD = (150, 112, 76)
WOLFC = (150, 140, 122)     # a wolf's grey-brown coat (a wash, multiplied into the paper)
HOUND = (118, 98, 80)       # Garm: a darker brown hound
FENR = (96, 82, 70)         # Fenrir: near-umber
HORSEG = (150, 146, 136)    # Sleipnir: grey
SALMON = (176, 150, 120)


# ======================================================================= the figure container and placement
class BFig(Fig):
    """figs.Fig plus accent-ink parts (k='r' line, k='q' fill) and anchors"""

    def __init__(self):
        super().__init__()
        self.anchors = {}

    def red(self, P, w=2.0, a=1.0, g='body', lo=0):
        self.parts.append(dict(k='r', P=np.asarray(P, float), w=w, a=a, g=g, lo=lo, speed=None))

    def redfill(self, P, a=1.0, g='body', lo=0):
        self.parts.append(dict(k='q', P=np.asarray(P, float), a=a, g=g, lo=lo))


def _xf(P, x, y, s, f, ang, piv=(0.0, 0.0)):
    P = np.asarray(P, float)
    if ang:
        P = rot(P.reshape(-1, 2), piv, ang).reshape(P.shape)
    return np.stack([x + f * P[..., 0] * s, y + P[..., 1] * s], -1)


def anchor(F, name, x, y, s=1.0, f=1, ang=0.0):
    """a named local anchor of F -> frame coords for a rig placed with put(sk, F, x, y, s, f, ang)"""
    return tuple(_xf(np.array(F.anchors[name], float), x, y, s, f, ang))


def put(sk, F, x, y, s=1.0, f=1, ang=0.0, wash=True, wash_from=0.4, speed=None, lw=None):
    """write a rig into sketch sk at (x, y), scale s, facing f (+1 right / -1 left), rotated by ang (radians, +
    clockwise, about the rig's local origin). The rig's paper (occluders) is down with its first stroke; main
    contours (a >= 0.75, w >= 1.6) are inked first, then the fine lines; washes bleed in from wash_from of the
    inking time. Line widths scale by s**0.6, or by lw if given (a giant seen huge keeps a pen-sized line).
    Returns the end time."""
    ws = s ** 0.6 if lw is None else lw
    t0 = sk.t
    base = sk.layer
    parts = [(p, _xf(p['P'], x, y, s, f, ang), base + p['lo']) for p in F.parts]
    main = [q for q in parts if q[0]['k'] in ('s', 'r') and q[0]['a'] >= 0.75 and q[0]['w'] >= 1.6]
    fine = [q for q in parts if q[0]['k'] in ('s', 'r') and not (q[0]['a'] >= 0.75 and q[0]['w'] >= 1.6)]
    for p, P, L in main + fine:
        sk.layer = L
        if p['k'] == 's':
            sk.add(P, w=p['w'] * ws, a=p['a'], speed=speed or p.get('speed'))
        else:
            sk.red(P, w=p['w'] * ws, a=p['a'], speed=speed)
    t1 = sk.t
    tw = t0 + (t1 - t0) * wash_from
    for p, P, L in parts:
        k = p['k']
        if k == 'f':
            sk.items.append(('f', P, 1.0, L, t0, 0.05))
        elif k == 'k':
            sk.items.append(('k', P, p['a'], L, t0 + (t1 - t0) * 0.3, 0.35))
        elif k == 'q':
            sk.items.append(('q', P, p['a'], L, t0 + (t1 - t0) * 0.3, 0.35))
        elif k == 'w' and wash:
            sk.items.append(('w', P, tuple(p['col']), p['a'], L, tw, max(0.5, t1 - tw)))
    sk.layer = base
    return t1


def items(F, x, y, s=1.0, f=1, layer=50, ang=0.0, t_rev=None, u=0.0, seed=7, lw=None):
    """dynamic items for one frame: the rig complete (t_rev=None) or revealed stroke by stroke from shot time t_rev"""
    sk = Sketch(seed)
    sk.on(layer)
    sk.at(t_rev if t_rev is not None else -100.0)
    put(sk, F, x, y, s, f, ang, lw=lw)
    return at_time(sk.items, u if t_rev is not None else 1e9)


def silhouette(F, tone='ink', scales=False, keep_lines=False, a=0.93, col=DARK):
    """a flat silhouette of any rig: its occluders become solid ink (tone='ink') or a dark wash with an ink edge
    (tone='grey', for far crews and distant beasts). scales=True keeps the fine lines as pale incisions cut
    through the ink (scale strokes on the serpent, feathers on a raven). Parts tagged g='sil_keep' survive."""
    G = BFig()
    G.anchors = dict(F.anchors)
    los = [p['lo'] for p in F.parts] or [0]
    top = max(los) + 1
    for p in F.parts:
        if p['k'] == 'f' and p['g'] == 'gape':
            continue                     # the open mouth stays open in a silhouette
        if p['k'] == 'f':
            if tone == 'ink':
                G.parts.append(dict(k='k', P=p['P'], a=a, g=p['g'], lo=p['lo']))
            else:
                G.parts.append(dict(k='w', P=p['P'], col=col, a=0.85, g=p['g'], lo=p['lo']))
                G.parts.append(dict(k='w', P=p['P'], col=UMBERW, a=0.5, g=p['g'], lo=p['lo']))
            G.parts.append(dict(k='f', P=p['P'], g=p['g'], lo=p['lo']))
        elif p['g'] == 'sil_keep' or (keep_lines and p['k'] == 's' and p['w'] >= 1.6):
            G.parts.append(dict(p))
    if scales:
        for p in F.parts:
            if p['k'] == 's' and p['w'] <= 1.5 and len(p['P']) > 2 and p['g'] != 'sil_keep':
                P = p['P']
                N = _normals(P)
                hw = 0.55 + 0.25 * p['w']
                rib = np.vstack([P + N * hw, (P - N * hw)[::-1]])
                G.parts.append(dict(k='f', P=rib, g=p['g'], lo=top))
                G.parts.append(dict(k='w', P=rib, col=STONE, a=0.55, g=p['g'], lo=top))
    if tone == 'grey':
        for p in F.parts:
            if p['k'] == 's' and p['a'] >= 0.75 and p['w'] >= 1.8:
                G.parts.append(dict(p, a=0.7))
    return G


# ======================================================================= geometry helpers (beasts_ copies of cast's)
_RES = [1.0]          # curve resolution multiplier (set > 1 when a rig is built to be seen huge)


def _sm(*pts):
    """smooth curve through pts, sampled finely enough for the current _RES"""
    P = np.asarray(pts, float)
    if len(P) < 3:
        return seg(P[0], P[-1], max(2, int(np.hypot(*(P[-1] - P[0])) * _RES[0] / 6) + 2))
    n = None
    if _RES[0] > 1.01:
        d = float(np.max(np.hypot(*np.diff(P, axis=0).T)))
        n = max(4, int(d * _RES[0] / 7) + 2)
    return smooth(*pts, n=n)


def beasts_resample(P, step=4.0):
    P = np.asarray(P, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    if d[-1] < 1e-6:
        return P
    n = max(3, int(d[-1] / step) + 1)
    s = np.linspace(0, d[-1], n)
    return np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], 1)


_resample = beasts_resample


def _normals(S):
    T = np.gradient(S, axis=0)
    L = np.hypot(T[:, 0], T[:, 1])[:, None] + 1e-9
    T = T / L
    return np.stack([-T[:, 1], T[:, 0]], 1)


def beasts_limb_outline(pts, widths, step=3.0):
    """a tube along a spine through pts with the given full widths at each point -> (side_a, side_b, closed poly)"""
    S = _sm(*pts)
    S = _resample(S, step)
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


def beasts_deloop(P):
    """remove the small loops a tight bend makes in an offset outline"""
    P = np.asarray(P, float)
    for _ in range(4):
        n = len(P)
        if n < 5:
            return P
        a0, a1 = P[:-1], P[1:]
        d = a1 - a0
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


_limb_outline = beasts_limb_outline
_deloop = beasts_deloop


def fur(P, amp=4.0, every=18.0, side=-1, seed=0, lean=0.7, jitter=0.4, start=0.0):
    """a contour with sparse fur: small pointed tufts along P every ~`every` px, sticking out to side (+1 / -1 of the
    path's normal) and leaning back along the path (lean > 0: against the drawing direction), like a brush flick.
    Between the tufts the line is the plain contour."""
    S = _resample(P, 1.5)
    n = len(S)
    if n < 6 or amp <= 0:
        return S
    T = np.gradient(S, axis=0)
    T = T / (np.hypot(T[:, 0], T[:, 1])[:, None] + 1e-9)
    N = np.stack([-T[:, 1], T[:, 0]], 1) * side
    rng = np.random.default_rng(seed)
    out = []
    pos = start * every + every * rng.uniform(0.3, 0.8)
    step = 1.5
    i = 0
    while i < n:
        if i * step >= pos and 2 < i < n - 3:
            a = amp * (0.55 + jitter * 1.5 * rng.uniform(0, 1))
            out.append(S[i - 1])
            out.append(S[i] + N[i] * a - T[i] * a * lean)
            k = min(n - 1, i + max(2, int(a * 0.9 / step)))
            out.append(S[k] - N[k] * 0.4)
            i = k + 1
            pos = i * step + every * rng.uniform(0.6, 1.4)
            continue
        out.append(S[i])
        i += 1
    return np.array(out)


def _cross_polylines(P, Q):
    """first crossing of polyline P with polyline Q -> (i, j, point) (segment indices) or None"""
    P, Q = np.asarray(P, float), np.asarray(Q, float)
    a0, a1 = P[:-1], P[1:]
    b0, b1 = Q[:-1], Q[1:]
    r = a1 - a0
    sq = b1 - b0
    for i in range(len(r)):
        den = r[i, 0] * sq[:, 1] - r[i, 1] * sq[:, 0]
        ok = np.abs(den) > 1e-9
        qp = b0 - a0[i]
        t = np.where(ok, (qp[:, 0] * sq[:, 1] - qp[:, 1] * sq[:, 0]) / np.where(ok, den, 1), -1)
        u = np.where(ok, (qp[:, 0] * r[i, 1] - qp[:, 1] * r[i, 0]) / np.where(ok, den, 1), -1)
        hit = ok & (t >= 0) & (t <= 1) & (u >= 0) & (u <= 1)
        if hit.any():
            j = int(np.argmax(hit))
            return i, j, a0[i] + r[i] * t[j]
    return None


def _dilate(P, d):
    """offset a closed polygon outward by d px (vertex normals; orientation detected)"""
    P = np.asarray(P, float)
    A = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    Q = np.vstack([P[-1:], P, P[:1]])
    T = Q[2:] - Q[:-2]
    T = T / (np.hypot(T[:, 0], T[:, 1])[:, None] + 1e-9)
    N = np.stack([T[:, 1], -T[:, 0]], 1) * (1 if A > 0 else -1)
    return P + N * d


def _hair_flicks(F, region_pts, n, ang, L, lo, seed, a=0.34, w=0.9, g='body'):
    """short hair strokes (an illustrator's fur shading) scattered along a path of region points, pointing at ang
    (radians, screen) with length ~L"""
    rng = np.random.default_rng(seed)
    R = _resample(np.asarray(region_pts, float), 3.0)
    for _ in range(n):
        c = R[rng.integers(0, len(R))] + rng.normal(0, 2.5, 2)
        an = ang + rng.normal(0, 0.18)
        l = L * rng.uniform(0.6, 1.2)
        d = np.array([math.cos(an), math.sin(an)])
        q = c + d * l
        m = (c + q) / 2 + np.array([-d[1], d[0]]) * l * 0.12
        F.s(_sm(tuple(c), tuple(m), tuple(q)), w=w, a=a * rng.uniform(0.7, 1.1), g=g, lo=lo)


def _d(a):
    """unit vector at angle a from straight down, + toward +x (forward)"""
    return np.array([math.sin(a), math.cos(a)])


def _paw(F, heel, toe_dir, L, wdt, lo, col, tone, lw, ground=False, claws=True):
    """a canine paw from the heel point along toe_dir (unit): a compact rounded foot with two knuckle bumps on top,
    a flat sole and short claws at the tip"""
    td = np.asarray(toe_dir, float)
    td = td / (np.hypot(*td) + 1e-9)
    nn = np.array([-td[1], td[0]])
    if nn[1] < 0:
        nn = -nn                                      # nn points to the sole (down-ish)
    h = np.asarray(heel, float)
    P = lambda a, b: tuple(h + td * L * a + nn * wdt * b)
    top = _sm(P(-0.05, -0.45), P(0.3, -0.62), P(0.55, -0.55), P(0.7, -0.62), P(0.88, -0.5), P(1.02, -0.12),
              P(1.0, 0.25))
    sole = _sm(P(1.0, 0.25), P(0.8, 0.5), P(0.45, 0.52), P(0.12, 0.5), P(-0.08, 0.2), P(-0.05, -0.45))
    O = np.vstack([top, sole[1:]])
    F.occ(O, g='ground', lo=lo)
    F.s(top, w=lw, g='ground', lo=lo)
    F.s(sole, w=lw * 0.9, g='ground', lo=lo)
    F.wash(O, col, 0.48 * tone, g='ground', lo=lo)
    F.s(_sm(P(0.62, -0.5), P(0.66, -0.1), P(0.62, 0.3)), w=0.8, a=0.5, g='ground', lo=lo)
    if claws:
        for b in (0.15, 0.35):
            q = np.array(P(1.0, b))
            F.s(seg(q, q + td * 3.6 + nn * 2.6, 3), w=1.0, a=0.85, g='ground', lo=lo)
    return O


def _leg_chain(F, S, angs, lens, wids, lo, col, tone, lw, y_in, paw_L, paw_w, plant, gaps=None, furry=0.0,
               seed=0, mark_joint=True, back_fur=0.0):
    """one canine / equine leg from S down through joints at absolute angles angs (from straight down, + forward):
    3 segments (upper, lower, foot). The outline starts at y_in (where the leg leaves the body), so no seam is drawn
    across the body. Returns (lowest point, joint points)."""
    S = np.asarray(S, float)
    J = [S]
    for a, L in zip(angs[:2], lens[:2]):
        J.append(J[-1] + _d(a) * L)
    d0 = _d(angs[0])
    d1 = _d(angs[1])
    pts = [tuple(S - d0 * 12), tuple(S + d0 * lens[0] * 0.35), tuple(S + d0 * lens[0] * 0.75), tuple(J[1]),
           tuple(J[1] + d1 * lens[1] * 0.4), tuple(J[2])]
    wid = [wids[0] * 1.2, wids[0] * 1.05, wids[0] * 0.72, wids[1] * 1.3, wids[1] * 0.95, wids[2]]
    A, B, _ = _limb_outline(pts, wid, step=2.5)
    A, B = _deloop(A), _deloop(B)
    O = np.vstack([A, B[::-1]])
    if y_in is None:
        y_in = -1e9
    flipy = np.array([1.0, -1.0])
    Ow = clip_poly_below(O * flipy, -(y_in - 2))
    Oo = clip_poly_below(O * flipy, -(y_in + 2))
    Ow = Ow * flipy if Ow is not None else O
    Oo = Oo * flipy if Oo is not None else O
    F.occ(Oo, g='ground', lo=lo)
    xr = []
    for si, side in enumerate((A, B)):
        keep = side[:, 1] > y_in
        if keep.any():
            i0 = int(np.argmax(keep))
            seg_ = side[i0:]
            # the back of the leg (side A for a leg running down) is feathered with a few tufts below the body
            if furry > 0 and si == 0 and len(seg_) > 12:
                k0, k1 = int(len(seg_) * 0.18), int(len(seg_) * 0.62)
                ff = fur(seg_[k0:k1], amp=furry, every=12, side=1, seed=seed + si, lean=-0.5)
                F.s(np.vstack([seg_[:k0], ff, seg_[k1:]]), w=lw, g='ground', lo=lo)
            else:
                F.s(seg_, w=lw, g='ground', lo=lo)
            xr.append(float(side[i0][0]))
    F.wash(Ow, col, 0.5 * tone, g='ground', lo=lo)
    if gaps is not None and len(xr) == 2:
        gaps.append((min(xr) + 1.0, max(xr) - 1.0))
    # the foot
    if plant:
        td = np.array([1.0, 0.08])
    else:
        td = _d(angs[2])
    heel = J[2] + d1 * 2
    Pw = _paw(F, heel, td, paw_L, paw_w, lo, col, tone, lw)
    if mark_joint:
        F.s(arc(J[1][0], J[1][1], 3.6, 3.2, 20, 160) if lo >= 0 else arc(J[1][0], J[1][1], 3.2, 3, 20, 160), w=0.9,
            a=0.45, g='ground', lo=lo)
    low = Pw[np.argmax(Pw[:, 1])]
    return low, J


def _split_line(F, idx, gaps, ymin_off=18):
    """cut a stored contour (F.parts[idx]) where legs grow out of it"""
    P = F.parts[idx]['P']
    keep = np.ones(len(P), bool)
    for (xa, xb) in gaps:
        keep &= ~((P[:, 0] > xa) & (P[:, 0] < xb) & (P[:, 1] > P[:, 1].min() + ymin_off))
    runs, cur = [], []
    for q, k_ in zip(P, keep):
        if k_:
            cur.append(q)
        elif cur:
            runs.append(np.array(cur)); cur = []
    if cur:
        runs.append(np.array(cur))
    base = F.parts[idx]
    F.parts[idx:idx + 1] = [dict(base, P=r_) for r_ in runs if len(r_) >= 2]


def _shift(F, dy=0.0, dx=0.0):
    for p in F.parts:
        p['P'] = p['P'] + np.array([dx, dy])
    for k, v in list(F.anchors.items()):
        if isinstance(v, tuple) and len(v) == 2:
            F.anchors[k] = (v[0] + dx, v[1] + dy)
        elif isinstance(v, list):
            F.anchors[k] = [(q[0] + dx, q[1] + dy) for q in v]


# ======================================================================= gaits (copied from cast._leg_pose)
def beasts_leg_pose(p, gait, fore):
    """(upper angle, flex) for one leg at cycle phase p (0..1). Angles from straight down, + forward."""
    p = p % 1.0
    if gait == 'stand':
        return (0.05 if fore else -0.12), 0.0
    if gait in ('gallop', 'lope'):
        st = 0.42 if gait == 'gallop' else 0.5
        amp = 1.0 if gait == 'gallop' else 0.8
        if p < st:
            a = (0.55 - 1.15 * (p / st)) * amp
            flex = 0.08 * math.sin(math.pi * p / st)
        else:
            q = (p - st) / (1 - st)
            a = (-0.60 + 1.15 * (0.5 - 0.5 * math.cos(math.pi * q))) * amp
            flex = (1.45 * math.sin(math.pi * min(1.0, q * 1.15)) if fore else 1.1 * math.sin(math.pi * q)) * (0.6 + 0.4 * amp)
        return a, flex
    st = 0.62 if gait != 'trot' else 0.5
    amp = {'walk': 0.30, 'plod': 0.24, 'trot': 0.38}.get(gait, 0.3)
    if p < st:
        a = amp - 2 * amp * (p / st)
        flex = 0.0
    else:
        q = (p - st) / (1 - st)
        a = -amp + 2 * amp * (0.5 - 0.5 * math.cos(math.pi * q))
        flex = (0.9 if fore else 0.7) * math.sin(math.pi * q) * (1.25 if gait == 'trot' else 1.0)
    return a, flex


# hind far, hind near, fore far, fore near
LEG_PHASE = {'gallop': (0.0, 0.11, 0.50, 0.61), 'lope': (0.0, 0.14, 0.42, 0.62), 'walk': (0.0, 0.5, 0.25, 0.75),
             'trot': (0.0, 0.5, 0.5, 0.0), 'plod': (0.0, 0.5, 0.25, 0.75), 'stand': (0, 0, 0, 0)}


# ======================================================================= THE WOLF
# a canine in side view facing +x, ground at y=0. At s=1 the shoulder stands ~160 px, nose to tail-root ~290 px.
W_TOP = [(-98, -146), (-84, -153), (-60, -154), (-30, -150), (0, -149), (30, -155), (52, -162), (66, -162),
         (80, -158)]
W_UNDER = [(98, -128), (103, -112), (94, -94), (72, -84), (42, -85), (14, -90), (-12, -100), (-32, -112),
           (-46, -113), (-56, -106), (-70, -101), (-88, -105), (-98, -117), (-103, -132), (-98, -146)]
W_HIP = (-76, -116)
W_NECKPIV = (92, -140)
W_HEAD0 = (124, -166)          # the head's local origin (skull centre) with the head level
W_FORE = ((64, -106), (71, -108))   # near / far elbow points
W_HIND = ((-80, -104), (-74, -106))  # near / far stifle points
SIT_TOP = [(-84, -16), (-87, -46), (-80, -82), (-62, -116), (-38, -144), (-12, -166), (10, -180), (26, -186)]
SIT_UNDER = [(58, -152), (66, -128), (63, -104), (48, -92), (28, -86), (12, -74), (14, -50), (9, -26), (-2, -9),
             (-36, -2), (-68, -4), (-84, -16)]
SIT_HEAD0 = (66, -200)
SIT_NECKPIV = (42, -172)
SIT_FORE = ((44, -104), (50, -106))
W_LO = dict(far=-4, tail=-3, near=-2, body=0, head=1, mouth=2, collar=1, fetter=7)
CANID_C = 0.054          # profile units of _bighead -> the small head's head-local px
CANID_J = (16.0, 9.0)    # the jaw hinge (lip corner) in head-local px


def _wolf_head(F, H, jaw, lo, col, tone, kind, hs, detail, furamp, ear_back=0.0, muzzle=1.0):
    """the head in head-local coords (skull centre at 0, muzzle along +x), mapped by H (local -> rig). jaw: opening
    angle in radians (0 shut .. ~1.1 gaping). Returns anchors."""
    lw = 2.3
    J = np.array([16.0, 9.0])

    def Jr(P):
        return rot(np.asarray(P, float), J, jaw)
    upper = _sm((-8, 4), (-7, -6), (2, -14), (14, -17), (26, -14.5), (34, -9), (46, -5), (57, -2), (63, 0.5))
    nose_tip = _sm((63, 0.5), (66.5, 3.5), (64, 7))
    ulip = _sm((64, 7), (58, 9.8), (46, 11.6), (34, 13.0), (23, 13.6))
    llip = _sm((23, 13.8), (38, 14.4), (52, 14.2), (58.5, 15.2))
    chin = _sm((58.5, 15.2), (57.5, 19.4), (48, 22), (34, 23.4), (20, 23.6), (9, 21.5))
    cheek = _sm((9, 21.5), (1, 18), (-5, 12), (-8, 4))
    skull = np.vstack([upper, nose_tip[1:], ulip[1:], [(16, 14)], [(9, 21.5)], cheek[1:]])
    jawpoly = np.vstack([Jr(llip), Jr(chin)[1:], [Jr([(9, 21.5)])[0]], [Jr([J])[0]], [Jr([(23, 13.8)])[0]]])
    def Hs(P):
        P = np.asarray(P, float)
        if muzzle != 1.0:
            # a cub's short muzzle and domed skull: everything ahead of the eye pulled back toward it
            x = P[..., 0]
            P = np.stack([np.where(x > 24, 24 + (x - 24) * muzzle, x),
                          P[..., 1] - np.where(x < 30, 4.0 * (1 - muzzle) * np.clip((30 - np.abs(x - 8)) / 30, 0, 1)
                                               * (P[..., 1] < 0), 0)], -1)
        return H(P * hs)
    lm = lo + 1
    # far ear (behind the head)
    fe = rot(_sm((0, -13), (-5, -27), (-7, -40), (-12, -25), (-16, -10)), (-6, -12), -ear_back)
    F.occ(Hs(np.vstack([fe, [(-4, 0)]])), g='head', lo=lo - 2)
    F.s(Hs(fe), w=1.9, g='head', lo=lo - 2)
    F.wash(Hs(np.vstack([fe, [(-4, 0)]])), col, 0.62 * tone, g='head', lo=lo - 2)
    F.occ(Hs(skull), g='head', lo=lo)
    F.occ(Hs(jawpoly), g='head', lo=lo)
    if jaw > 0.04:
        web = np.vstack([[(24, 13.2)], [(12, 17)], [(6, 21)], Jr([(9, 21.5)]), Jr([(16, 16)]), Jr([(24, 14.2)])])
        F.occ(Hs(web), g='head', lo=lo)
        F.wash(Hs(web), col, 0.45 * tone, g='head', lo=lo)
        F.s(Hs(_sm((22, 13.5), tuple(0.5 * (np.array([22, 13.5]) + Jr([(22, 14.5)])[0]) + np.array([-3.0, 1.0])),
                   tuple(Jr([(22, 14.5)])[0]))), w=1.4, g='head', lo=lo)
        mouth = np.vstack([ulip[::-1], Jr(llip)])
        F.ink(Hs(mouth), g='head', lo=lo, a=0.86)
        tg = np.vstack([Jr(_sm((26, 15.5), (40, 13.6), (52, 13.8))), Jr(_sm((52, 13.8), (40, 16.8), (26, 17.6)))])
        F.occ(Hs(tg), g='head', lo=lm)
        F.wash(Hs(tg), UMBERW, 0.55, g='head', lo=lm)
        F.s(Hs(Jr(_sm((27, 15.2), (40, 13.4), (52, 13.8)))), w=1.0, a=0.8, g='head', lo=lm)
        for T in ([(47.5, 11.3), (52.5, 10.8), (50.6, 18.8)], [(57.2, 9.9), (60.6, 8.9), (59.4, 12.6)],
                  [(41, 12.4), (44.5, 12.1), (43, 15.6)]):
            T = np.array(T)
            F.occ(Hs(T), g='head', lo=lm)
            F.s(Hs(np.vstack([T, T[:1]])), w=0.85, g='head', lo=lm)
        for T in ([(46.5, 14.4), (50.5, 14.2), (48.8, 7.6)], [(54.5, 14.6), (57.2, 14.9), (56.2, 11.4)]):
            T = Jr(np.array(T))
            F.occ(Hs(T), g='head', lo=lm)
            F.s(Hs(np.vstack([T, T[:1]])), w=0.85, g='head', lo=lm)
    F.s(Hs(upper), w=lw, g='head', lo=lo)
    F.s(Hs(nose_tip), w=lw, g='head', lo=lo)
    F.s(Hs(ulip), w=1.9, g='head', lo=lo)
    F.s(Hs(Jr(llip)), w=1.7, g='head', lo=lo)
    F.s(Hs(Jr(chin)), w=lw, g='head', lo=lo)
    F.s(Hs(fur(cheek, amp=furamp * 1.1, every=7, side=1, seed=3, lean=-0.6)), w=1.9, g='head', lo=lo)
    nose = np.array([(59, -1.5), (64.5, 0.5), (66.8, 3.6), (64.2, 7.2), (59.5, 6.4), (58, 2.5)])
    F.ink(Hs(nose), g='head', lo=lo, a=0.95)
    F.wash(Hs(skull), col, 0.5 * tone, g='head', lo=lo)
    F.wash(Hs(jawpoly), col, 0.42 * tone, g='head', lo=lo)
    ne = rot(_sm((10, -16), (6, -28), (1, -41), (-6, -27), (-9, -12)), (1, -13), -ear_back)
    ear_p = np.vstack([ne, [(2, -10)]])
    F.occ(Hs(ear_p), g='head', lo=lo)
    F.s(Hs(ne), w=2.0, g='head', lo=lo)
    F.wash(Hs(ear_p), col, 0.58 * tone, g='head', lo=lo)
    F.s(Hs(_sm((25.5, -6.5), (29.5, -9.6), (34.5, -8.2), (37.5, -5.2))), w=1.6, g='head', lo=lo)
    F.s(Hs(_sm((25.5, -6.5), (30.5, -4.6), (37.5, -5.2))), w=1.1, g='head', lo=lo)
    F.ink(Hs(ellpoly(32.2, -6.8, 2.2, 2.0, 10)), g='head', lo=lo, a=0.95)
    if detail:
        F.s(Hs(rot(_sm((4, -24), (1, -16), (-1, -11)), (1, -13), -ear_back)), w=0.9, a=0.5, g='head', lo=lo)
        F.s(Hs(_sm((22, -13), (28, -13.5), (34, -12))), w=1.0, a=0.55, g='head', lo=lo)
        F.s(Hs(_sm((37, -5), (40, -2), (42, 3))), w=0.9, a=0.45, g='head', lo=lo)
        F.s(Hs(_sm((35, -6), (46, -2.5), (57, 2.2))), w=0.9, a=0.38, g='head', lo=lo)
        F.s(Hs(_sm((12, -6), (16, 2), (22, 7))), w=0.9, a=0.4, g='head', lo=lo)
        for q in ((48, 7.6), (51, 8.4), (52.5, 6.4)):
            F.ink(Hs(ellpoly(q[0], q[1], 0.7, 0.7, 6)), g='head', lo=lo, a=0.6)
        cap = np.vstack([_sm((2, -13), (14, -16.5), (26, -14), (34, -8.5), (46, -4.5), (57, -1.5)),
                         _sm((54, 1.5), (40, -2.5), (28, -8), (16, -9), (4, -6))])
        F.wash(Hs(cap), UMBERW, 0.32 * tone, g='head', lo=lo)
        _hair_flicks(F, Hs([(-4, -4), (2, 8), (6, 16)]), 5, math.atan2(*(Hs([(0, 1)])[0] - Hs([(0, 0)])[0])[::-1]) + 0.6,
                     6 * hs, lo, 31, a=0.3, g='head')
    return dict(eye=tuple(Hs([(32, -7)])[0]), nose=tuple(Hs([(66, 4)])[0]), jaw_tip=tuple(Hs(Jr([(57, 17)]))[0]),
                jaw_hinge=tuple(Hs([J])[0]), head=tuple(Hs([(20, 0)])[0]), ear=tuple(Hs(rot([(1, -41)], (1, -13), -ear_back))[0]),
                upper_jaw_tip=tuple(Hs([(62, 8)])[0]))


def _canid_head(F, H, jaw, lo, col, tone, kind, hs, detail, ear_back=0.0, muzzle=1.0, glaze=0.45):
    """THE ONE WOLF HEAD at body size: the illustrator's head of Fenrir and wolf_head(big=True) (_bighead), scaled
    into the small head's head-local frame (hinge CANID_J, ~75 px nose to skull at hs=1) and thinned for a body-size
    rig (fewer fur locks, no fine fur fields), so every wolf in the film is the same canid: short deep muzzle, nose pad
    with nostril, black lip line, brow ridge, amber eye, tall ears, a cheek ruff in locks. jaw: the lower jaw's drop
    (radians); ear_back lays the ears back (gallop, howl); muzzle < 1 shortens it (cubs). Layers lo .. lo+5.
    Returns the anchors of _wolf_head."""
    c = CANID_C
    J = np.array(CANID_J)
    pen = 0.56
    G, info = _bighead(jaw_down=jaw, pen=pen, detail=0, col=col, tone=tone, neck=None, rib=1.05 / (c * 1.0) / 4.2 / pen * 2.3,
                       deep=True, glaze=glaze, lock_w=1.1, lite=(0.45 if detail else 0.7), glint=True,
                       seed=3 + (7 if kind == 'cub' else 0))

    def ears(P):
        P = np.asarray(P, float)
        if not ear_back:
            return P
        w_ = np.clip((-P[..., 1] - 470.0) / 160.0, 0, 1)[..., None]
        R_ = rot(P.reshape(-1, 2), (-250.0, -470.0), -ear_back).reshape(P.shape)
        return P * (1 - w_) + R_ * w_

    def Hs(P):
        P = J + ears(np.asarray(P, float)) * c
        if muzzle != 1.0:
            x = P[..., 0]
            P = np.stack([np.where(x > 24, 24 + (x - 24) * muzzle, x),
                          P[..., 1] - np.where(x < 30, 4.0 * (1 - muzzle) * np.clip((30 - np.abs(x - 8)) / 30, 0, 1)
                                               * (P[..., 1] < 0), 0)], -1)
        return H(P * hs * 1.12)
    for p_ in G.parts:
        F.parts.append(dict(p_, P=Hs(p_['P']), lo=lo + p_['lo']))
    one = lambda q: tuple(Hs(np.asarray(q, float).reshape(1, 2))[0])
    return dict(eye=one(info['eye']), nose=one(info['nose']), jaw_tip=one(info['lower_tip']),
                jaw_hinge=one((0.0, 0.0)), head=one((150.0, -200.0)), ear=one(info['ear']),
                upper_jaw_tip=one(info['upper_tip']))


def _wolf_tail(F, TR, tau, length, lo, col, tone, furamp, curl=0.12, sway=0.0, detail=1):
    """a bushy tail from the root TR: tau = angle from straight down toward the back (0 hangs, 1.4 straight back)"""
    Ls = np.array([0, 20, 44, 68, 86]) * length
    P = [np.asarray(TR, float)]
    for i in range(1, len(Ls)):
        a = tau + curl * i - 0.035 * i * i + sway * i * 0.08
        P.append(P[-1] + np.array([-math.sin(a), math.cos(a)]) * (Ls[i] - Ls[i - 1]))
    wid = np.array([12, 22, 26, 20, 4]) * (0.7 + 0.3 * length)
    A, B, O = _limb_outline([tuple(p) for p in P], wid, step=2.5)
    F.occ(O, g='body', lo=lo)
    F.s(fur(A, amp=furamp * 1.0, every=9, side=1, seed=11, lean=-1.3), w=1.9, g='body', lo=lo)
    F.s(fur(B, amp=furamp * 1.0, every=9, side=-1, seed=12, lean=-1.3), w=1.9, g='body', lo=lo)
    F.wash(O, col, 0.5 * tone, g='body', lo=lo)
    n = len(A)
    k0 = int(n * 0.7)
    F.wash(np.vstack([A[k0:], B[k0:][::-1]]), DARK, 0.45 * tone, g='body', lo=lo)
    if detail:
        S_ = _resample(np.array([tuple(p) for p in P]), 4)
        for i in range(2, len(S_) - 3, 3):
            d = S_[i + 2] - S_[i]
            d = d / (np.hypot(*d) + 1e-9)
            nrm = np.array([-d[1], d[0]])
            for sg in (-1, 1):
                c = S_[i] + nrm * sg * 3
                F.s(seg(c, c + d * 7 + nrm * sg * 2.5, 3), w=0.85, a=0.3, g='body', lo=lo)
    return P[-1]


def _wolf_pose(pose, phase):
    gait = pose if pose in ('walk', 'trot', 'lope', 'gallop') else None
    out = dict(pitch=0.0, drop=0.0, head=0.1, jaw=0.0, tail=0.32, bob=0.0, sit=False, sway=0.0, bend=0.0,
               ears=0.0)
    if gait:
        ph = LEG_PHASE[gait]
        legs = []
        for idx, fore in ((0, False), (1, False), (2, True), (3, True)):
            a, fl = beasts_leg_pose(phase + ph[idx], gait, fore)
            if fore:
                legs.append((a, a - fl * 1.05, fl < 0.22, fl))
            else:
                legs.append((a - 0.44, a + 0.06 + fl * 0.95, fl < 0.22, fl))
        out['legs'] = legs
        if gait in ('lope', 'gallop'):
            # the canine rotary gallop: gathered (p=0, all four legs bunched under an arched back) and extended
            # (p=0.5, fore legs reaching, hind legs stretched back, the back long and flat), two moments of flight
            k = 1.0 if gait == 'gallop' else 0.68
            legs = []
            for idx, fore in ((0, False), (1, False), (2, True), (3, True)):
                q = phase + (-0.06 if idx in (0, 2) else 0.0)
                c = math.cos(TAU * q)
                if fore:
                    a = 0.2 - 0.85 * k * c
                    fl = 1.3 * k * max(0.0, math.sin(TAU * (q + 0.15))) ** 1.2
                    legs.append((a, a - fl * 1.1, False, fl))
                else:
                    a = -0.15 + 0.85 * k * c
                    fl = 1.1 * k * max(0.0, math.sin(TAU * (q - 0.5))) ** 1.2
                    legs.append((a - 0.44, a + 0.06 + fl * 0.95, False, fl))
            out['legs'] = legs
            out['bend'] = 0.12 * k * math.cos(TAU * phase)
            out['bob'] = -5 * k * math.cos(2 * TAU * phase)
            out['head'] = 0.12 + 0.07 * math.sin(TAU * (phase + 0.3))
            out['tail'] = 1.3 + 0.08 * math.sin(TAU * phase)
            out['sway'] = math.sin(TAU * phase)
            out['ears'] = 0.35
        else:
            out['bob'] = -2 * math.sin(TAU * phase * 2)
            out['head'] = 0.22 if gait == 'walk' else 0.12
            out['tail'] = 0.42 if gait == 'walk' else 0.7
            out['sway'] = 0.4 * math.sin(TAU * phase)
        return out
    out['legs'] = [(-0.38, 0.1, True, 0), (-0.5, 0.04, True, 0), (0.07, 0.22, True, 0), (-0.03, 0.19, True, 0)]
    if pose == 'stand':
        pass
    elif pose == 'howl_stand':
        out.update(head=-1.05, jaw=0.34, tail=0.4)
        out['legs'] = [(-0.36, 0.1, True, 0), (-0.54, 0.0, True, 0), (0.12, 0.26, True, 0), (0.03, 0.22, True, 0)]
    elif pose in ('snarl', 'stalk'):
        out.update(head=0.34 if pose == 'snarl' else 0.46, jaw=0.22 if pose == 'snarl' else 0.0, tail=0.25, drop=10,
                   pitch=0.05)
        out['legs'] = [(-0.52, 0.2, True, 0), (-0.64, 0.12, True, 0), (0.26, 0.48, True, 0), (-0.12, 0.2, True, 0)]
    elif pose in ('howl', 'sit'):
        out.update(sit=True, head=(-1.15 if pose == 'howl' else -0.28), jaw=(0.36 if pose == 'howl' else 0.0),
                   tail=1.62)
        out['legs'] = [None, None, (0.08, 0.2, True, 0), (0.0, 0.16, True, 0)]
    else:
        raise ValueError('wolf pose: ' + pose)
    return out


def _wolf_sit_foot(F, T, legk, lo, col, tone, lw, far=False):
    """a sitting wolf's hind foot: the long metatarsus lying flat from the hock under the rump, and the paw"""
    dx = 12 if far else 0
    hock = T([(-50 + dx, -9)])[0]
    end = T([(2 + dx, -8)])[0]
    A, B, O = _limb_outline([tuple(hock + [-6, 0]), tuple(hock + [8, 1]), tuple(end)], [15, 13, 11], step=2.5)
    F.occ(O, g='ground', lo=lo)
    F.s(A, w=lw, g='ground', lo=lo)
    F.s(B, w=lw, g='ground', lo=lo)
    F.wash(O, col, 0.5 * tone, g='ground', lo=lo)
    Pw = _paw(F, end + [-2, 0], (1.0, 0.06), 18 * legk ** 0.5, 11, lo, col, tone, lw)
    return Pw[np.argmax(Pw[:, 1])]


def wolf(pose='stand', phase=0.0, jaw=None, head=None, tail=None, kind='wolf', age=1.0, col=None, collar=None,
         stain=None, fetter=None, detail=1, tone=1.0, ground=True):
    """THE WOLF: one quadruped rig, side view facing +x, ground at y=0 (shoulder ~160 px at s=1).
    pose: stand | walk | trot | lope | gallop (phase 0..1 through the stride) | howl (sitting, head up) |
          howl_stand | sit | snarl (head low, lips parted) | stalk (head low, mouth shut)
    jaw: mouth opening in radians (0 shut, 0.35 howl, 0.6 open, 1.0 gaping); head: head angle override (- raises);
    tail: tail angle override (0 hanging, 1.4 straight back).
    kind: wolf (grey-brown) | garm (dark hound: collar with a ring, dark umber chest stain; chain it with chain()) |
          fenrir (near-umber, shaggier) | cub (age 0.3-0.6: big head and ears, short legs and tail)
    collar / stain / fetter override the kind's defaults (fetter=True: an iron cuff on the near fore leg).
    detail=0 drops the fine lines (small or silhouette use). Anchors: head, eye, nose, jaw_tip, upper_jaw_tip,
    jaw_hinge, ear, chest, collar (the ring, for a chain), back, withers, tail_root, tail_tip, paw_fn, paw_hn,
    fetter."""
    F = BFig()
    P0 = _wolf_pose(pose, phase)
    jaw = P0['jaw'] if jaw is None else jaw
    hd = P0['head'] if head is None else head
    tau = P0['tail'] if tail is None else tail
    cub = kind == 'cub'
    if cub and age >= 1.0:
        age = 0.45
    ag = age if cub else 1.0
    col = col or {'wolf': WOLFC, 'garm': HOUND, 'fenrir': FENR, 'cub': WOLFC}[kind]
    furamp = {'wolf': 4.0, 'garm': 3.0, 'fenrir': 6.0, 'cub': 3.0}[kind]
    collar = (kind == 'garm') if collar is None else collar
    stain = (kind == 'garm') if stain is None else stain
    legk = 0.6 + 0.4 * ag
    hs = 1.0 + 0.55 * (1 - ag)
    lw = 2.4 if kind != 'fenrir' else 2.6
    pitch, drop, bob = P0['pitch'], P0['drop'], P0['bob']
    sit = P0['sit']
    lens_f = np.array([66.0, 26.0]) * legk
    lens_h = np.array([56.0, 46.0]) * legk
    bodyk = np.array([0.74, 0.95]) if cub else np.array([1.0, 1.0])

    bend = P0.get('bend', 0.0)

    def mkT(pitch, drop):
        def T(P):
            P = np.asarray(P, float)
            if cub:
                P = P * bodyk
            if bend:
                # arch the spine: the fore half turns down about the mid-back, the hind half the other way
                P = P.copy()
                wgt = np.clip(P[..., 0] / 60.0, -1, 1)
                for sgn in (1, -1):
                    m = (wgt * sgn) > 0
                    if np.any(m):
                        Q = P[m]
                        ww = np.abs(wgt[m])[:, None]
                        R_ = rot(Q, (0.0, -150.0), sgn * bend)
                        P[m] = Q * (1 - ww) + R_ * ww
            if pitch:
                P = rot(P, W_HIP, pitch)
            return P + np.array([0.0, drop + bob])
        return T
    if sit:
        pitch, drop = 0.0, 0.0
    T = mkT(pitch, drop)
    npiv = T([SIT_NECKPIV if sit else W_NECKPIV])[0]
    h0 = T([SIT_HEAD0 if sit else W_HEAD0])[0] + (np.array([-6.0, 6.0]) if cub else 0)

    def H(P):
        P = np.asarray(P, float)
        Q = rot(P, (0, 0), hd + pitch * 0.4) + h0
        return rot(Q, npiv, hd * 0.55 + pitch * 0.3)
    lows = []
    legs = list(P0['legs'])
    FORE = SIT_FORE if sit else W_FORE
    Sf_n, Sf_f = T([FORE[0]])[0], T([FORE[1]])[0]
    Sh_n, Sh_f = T([W_HIND[0]])[0], T([W_HIND[1]])[0]
    joints = {}
    for idx, (S, fore) in ((0, (Sh_f, False)), (2, (Sf_f, True))):
        if sit and not fore:
            lows.append(_wolf_sit_foot(F, T, legk, W_LO['far'], col, 0.78 * tone, 2.0, far=True))
            continue
        a1, a2, plant, fl = legs[idx]
        lows.append(_leg_chain(F, S, (a1 + pitch * 0.2 * (not sit), a2, a2 + 1.3), lens_f if fore else lens_h,
                               (24, 11, 10) if fore else (36, 12, 10), W_LO['far'], col, 0.78 * tone, 2.0, None,
                               (19 if fore else 18) * legk ** 0.5, 11 if fore else 10.5, plant,
                               furry=(0 if fore else furamp * 0.55), seed=idx, mark_joint=detail > 0)[0])
    TR = T([SIT_TOP[0] if sit else W_TOP[0]])[0] + np.array([5.0, (-4.0 if sit else 5.0)])
    tip = _wolf_tail(F, TR, tau - pitch * 0.6, 0.62 + 0.38 * ag, W_LO['tail'], col, tone, furamp,
                     sway=P0['sway'] * 0.6, detail=detail)
    for idx, (S, fore) in ((1, (Sh_n, False)), (3, (Sf_n, True))):
        if sit and not fore:
            continue
        a1, a2, plant, fl = legs[idx]
        low, Jn = _leg_chain(F, S, (a1 + pitch * 0.2 * (not sit), a2, a2 + 1.3), lens_f if fore else lens_h,
                             (25, 11.5, 10.5) if fore else (37, 12.5, 10.5), W_LO['near'], col, tone, lw, None,
                             (19 if fore else 18) * legk ** 0.5, 11.5 if fore else 11, plant,
                             furry=(0 if fore else furamp * 0.6), seed=20 + idx, mark_joint=detail > 0)
        lows.append(low)
        joints['fore' if fore else 'hind'] = Jn
    # ---------------- body and neck as one paper (it hides the tops of the legs: they grow out of it)
    top = T(_sm(*(SIT_TOP if sit else W_TOP)))
    under = T(_sm(*(SIT_UNDER if sit else W_UNDER)))
    hb = H(np.array([(-4.0, -12.0)]) * hs)[0]
    hf = H(np.array([(4.0, 21.0)]) * hs)[0]
    crest = _sm(tuple(top[-1]), tuple(0.5 * (top[-1] + hb) + np.array([-2.0, -4.0])), tuple(hb))
    throat = _sm(tuple(hf), tuple(0.5 * (hf + under[0]) + np.array([3.0, 3.0])), tuple(under[0]))
    head_in = H(np.array([(6, -6), (20, 0), (8, 14)]) * hs)
    body = np.vstack([under, top, crest[1:], head_in, throat])
    F.occ(body, g='body', lo=0)
    F.wash(_dilate(body, 1.5), col, 0.5 * tone, g='body', lo=0)
    k_w = int(len(top) * 0.6)
    F.s(np.vstack([top[:k_w], fur(top[k_w:], amp=furamp * 0.6, every=16, side=-1, seed=4)]), w=lw * 0.92, g='body',
        lo=0)
    F.s(fur(crest, amp=furamp * 0.9, every=12, side=-1, seed=5), w=lw, g='body', lo=0)
    F.s(fur(throat, amp=furamp * 1.5, every=10, side=-1, seed=6, lean=-0.7), w=lw, g='body', lo=0)
    i_tuck = int(np.argmin(np.hypot(*(under - T([(12, -74) if sit else (-48, -110)])[0]).T)))
    F.s(fur(under[:i_tuck], amp=furamp * 0.8, every=17, side=-1, seed=7, lean=-0.6), w=lw * 1.12, g='body', lo=0)
    F.s(fur(under[i_tuck:], amp=furamp * 1.0, every=13, side=-1, seed=8, lean=-0.6), w=lw * 1.12, g='body', lo=0)
    if detail and sit:
        F.s(T(_sm((-2, -170), (22, -140), (40, -108))), w=1.1, a=0.4, g='body', lo=0)        # shoulder blade
        F.s(T(_sm((-44, -98), (-14, -76), (-4, -48), (-12, -20))), w=1.4, a=0.7, g='body', lo=0)  # the folded thigh
        F.s(T(_sm((-56, -40), (-34, -62), (-20, -80))), w=0.9, a=0.3, g='body', lo=0)
        saddle = np.vstack([T(_sm((-84, -40), (-74, -84), (-50, -124), (-14, -160), (20, -178))),
                            T(_sm((14, -160), (-20, -138), (-48, -106), (-66, -72), (-72, -36)))])
        F.wash(saddle, DARK, 0.24 * tone, g='body', lo=0)
        _hair_flicks(F, T([(-82, -60), (-66, -104), (-30, -150), (6, -174)]), 12, -2.0, 7, 0, 41, a=0.3)
        _hair_flicks(F, T([(52, -150), (62, -130), (62, -108)]), 6, 2.0, 7, 0, 42, a=0.3)
        lows.append(_wolf_sit_foot(F, T, legk, W_LO['body'] + 1, col, tone, lw, far=False))
    if detail and not sit:
        F.s(T(_sm((44, -152), (56, -128), (64, -106))), w=1.1, a=0.4, g='body', lo=0)        # shoulder blade
        F.s(T(_sm((84, -120), (74, -104), (70, -92))), w=0.9, a=0.3, g='body', lo=0)         # upper arm
        F.s(T(_sm((30, -142), (34, -116), (30, -92))), w=0.8, a=0.22, g='body', lo=0)        # last rib
        F.s(T(_sm((-42, -140), (-60, -122), (-60, -100))), w=1.1, a=0.4, g='body', lo=0)     # thigh
        saddle = np.vstack([T(_sm((-92, -142), (-60, -148), (-20, -145), (20, -148), (62, -156), (88, -152))),
                            T(_sm((84, -144), (56, -136), (16, -128), (-24, -126), (-64, -132), (-92, -142)))])
        F.wash(saddle, DARK, 0.24 * tone, g='body', lo=0)
        pale = np.vstack([T(_sm((98, -110), (82, -90), (44, -88), (8, -94), (-30, -106))),
                          T(_sm((-30, -106), (10, -102), (56, -100), (98, -110)))])
        F.wash(pale, CREAMW, 0.35, g='body', lo=0)
        _hair_flicks(F, T([(-80, -146), (-30, -144), (20, -147), (60, -154)]), 14, math.pi + 0.35 + pitch,
                     7, 0, 41, a=0.3)
        _hair_flicks(F, T([(86, -146), (94, -126), (96, -112)]), 6, 2.0 + pitch, 7, 0, 42, a=0.3)
        _hair_flicks(F, T([(-90, -130), (-96, -112), (-90, -100)]), 5, 1.9 + pitch, 7, 0, 43, a=0.3)
    A = _canid_head(F, H, jaw, W_LO['head'], col, tone, kind, hs, detail,
                    ear_back=max(P0.get('ears', 0.0), min(0.8, -(hd + 0.4) * 0.9)),
                    muzzle=(0.62 + 0.38 * ag) if cub else 1.0)
    # ---------------- collar, stain, fetter
    ring = 0.5 * (crest[len(crest) // 2] + throat[len(throat) // 2])
    if collar:
        cA = crest[int(len(crest) * 0.35)]
        cB = throat[int(len(throat) * 0.62)]
        nrm = (cB - cA) / (np.hypot(*(cB - cA)) + 1e-9)
        tng = np.array([nrm[1], -nrm[0]])
        band = np.array([cA - nrm * 2 - tng * 5, cB + nrm * 2 - tng * 5, cB + nrm * 2 + tng * 5, cA - nrm * 2 + tng * 5])
        F.occ(band, g='head', lo=W_LO['collar'])
        F.s(np.vstack([band, band[:1]]), w=1.7, g='head', lo=W_LO['collar'])
        F.wash(band, IRON, 0.7, g='head', lo=W_LO['collar'])
        for t_ in (0.25, 0.5, 0.75):
            q = cA + (cB - cA) * t_
            F.ink(ellpoly(q[0], q[1], 1.3, 1.3, 6), g='head', lo=W_LO['collar'], a=0.8)
        rc = cB + nrm * 7
        F.s(ell(rc[0], rc[1], 5.0, 6.0), w=1.8, g='head', lo=W_LO['collar'])
        ring = rc + nrm * 5
    if stain:
        # a dark matted streak down the chest's front from the throat (no blot: a round mark reads as a nipple),
        # an umber wash with clumped, wet-looking locks along it
        spine = T(_sm(*([(56, -150), (62, -132), (60, -112), (52, -98)] if sit else
                        [(97, -126), (99, -112), (93, -98), (83, -89)])))
        N_ = _normals(spine)
        wv = np.interp(np.linspace(0, 1, len(spine)), [0, 0.3, 0.75, 1], [3.0, 7.0, 6.0, 1.5])[:, None]
        band = np.vstack([spine + N_ * wv, (spine - N_ * wv)[::-1]])
        F.wash(band, DARK, 0.62, g='body', lo=0)
        F.wash(_dilate(band, 2.5), UMBERW, 0.35, g='body', lo=0)
        rs = np.random.default_rng(17)
        for fr in np.linspace(0.12, 0.9, 6):
            i_ = int(fr * (len(spine) - 1))
            p_ = spine[i_] + N_[i_] * rs.uniform(-4, 4)
            d_ = spine[min(i_ + 3, len(spine) - 1)] - spine[max(i_ - 1, 0)]
            d_ = d_ / (np.hypot(*d_) + 1e-9)
            F.s(_sm(tuple(p_), tuple(p_ + d_ * 5 + N_[i_] * 1.5), tuple(p_ + d_ * 10)), w=1.3, a=0.8, g='body', lo=0)
    if fetter and 'fore' in joints:
        Jn = joints['fore']
        c = Jn[1] + (Jn[2] - Jn[1]) * 0.3
        dv = (Jn[2] - Jn[1]); dv = dv / (np.hypot(*dv) + 1e-9)
        nv = np.array([-dv[1], dv[0]])
        cuff = np.array([c - dv * 5 - nv * 9, c - dv * 5 + nv * 9, c + dv * 6 + nv * 9.5, c + dv * 6 - nv * 9.5])
        F.occ(cuff, g='ground', lo=W_LO['fetter'])
        F.s(np.vstack([cuff, cuff[:1]]), w=1.8, g='ground', lo=W_LO['fetter'])
        F.wash(cuff, IRON, 0.75, g='ground', lo=W_LO['fetter'])
        F.ink(ellpoly(c[0], c[1], 1.4, 1.4, 6), g='ground', lo=W_LO['fetter'], a=0.8)
        F.anchors['fetter'] = tuple(c + nv * 9)
    F.anchors.update(A)
    F.anchors.update(chest=tuple(T([(92, -98)])[0]), back=tuple(T([(0, -150)])[0]),
                     withers=tuple(T([(60, -161)])[0]), tail_root=tuple(TR), tail_tip=tuple(tip),
                     collar=tuple(ring))
    if 'fore' in joints:
        F.anchors['paw_fn'] = tuple(joints['fore'][2])
    if 'hind' in joints:
        F.anchors['paw_hn'] = tuple(joints['hind'][2])
    if ground:
        low = max(q[1] for q in lows)
        dy = -low
        if pose in ('gallop', 'lope') and low < 0:
            dy = min(-low, 12.0)
        _shift(F, dy)
    return F


def wolf_head(jaw=0.0, kind='wolf', head=0.0, detail=1, tone=1.0, age=1.0, ruff=True, big=False, s_big=9.0, col=None,
              glaze=1.0, eye=None):
    """the wolf's head alone, for close-ups and emblems (shot 003 'a wolf's open jaw', the timeline emblem, the
    wolf's head struck on the snow): head-local coords, the skull centre at the origin, muzzle toward +x, about
    75 px long at s=1. jaw opens the mouth (radians, the lower jaw drops); head tilts it (- raises the muzzle).
    ruff=True adds the shaggy neck behind. Anchors as wolf(): eye, nose, jaw_tip, upper_jaw_tip, jaw_hinge, ear.
      big=False: the clean small head (place with s 2-4).
      big=True:  THE CLOSE-UP (place with s 5-12, put(..., lw=2.2-3) for a pen-sized line): the illustrator's head
                 of fenrir_head (nose pad and nostril, black lips, a few teeth, brow ridge, glinting amber eye, reed-pen
                 fur and hatching, ochre-umber washes), with a ruff of long locks behind. tone 1.0 a warm umber coat,
                 1.4-1.8 near brown-black. Layers lo 0..5 (mouth inside lo 0: put anything in the mouth at lo 1).
                 s_big: the scale it will be placed at (sizes the swelling of lines and the fur locks); col overrides
                 the coat colour, glaze scales its ochre glaze (0.2: a cold brown-black, the thumbnail's jaw); eye
                 None = amber, or a wash colour (STONE: a pale, cold eye where the sun must be the only warm thing)."""
    F = BFig()
    H = lambda P: rot(np.asarray(P, float), (0, 0), head)
    if big:
        col = col or {'wolf': (150, 128, 104), 'garm': HOUND, 'fenrir': BH_COL, 'cub': (150, 128, 104)}[kind]
        J = np.array([16.0, 9.0])
        c = 0.054
        G, info = _bighead(jaw_down=jaw, pen=1 / 2.6, detail=detail, col=col, tone=tone,
                           neck='ruff' if ruff else None, rib=2.6 * 1.15 * (c * s_big / 1.145) ** 0.5 / (c * s_big),
                           deep=True, glaze=glaze, eye=eye)
        M = lambda P: H(J[None] + np.asarray(P, float).reshape(-1, 2) * c)
        for p_ in G.parts:
            F.parts.append(dict(p_, P=M(p_['P'])))
        F.anchors.update(eye=tuple(M(info['eye'])[0]), nose=tuple(M(info['nose'])[0]),
                         jaw_tip=tuple(M(info['lower_tip'])[0]), upper_jaw_tip=tuple(M(info['upper_tip'])[0]),
                         jaw_hinge=tuple(M([(0.0, 0.0)])[0]), head=tuple(M([(150.0, -200.0)])[0]),
                         ear=tuple(M(info['ear'])[0]), gape=tuple(M(info['gape'])[0]))
        return F
    col = {'wolf': WOLFC, 'garm': HOUND, 'fenrir': FENR, 'cub': WOLFC}[kind]
    furamp = {'wolf': 4.0, 'garm': 3.0, 'fenrir': 6.0, 'cub': 3.0}[kind]
    if ruff:
        crest = _sm((-2, -14), (-18, -12), (-32, -2), (-44, 16))
        throat = _sm((-30, 44), (-12, 38), (2, 28), (8, 22))
        nk = H(np.vstack([crest, [(-48, 30)], throat]))
        F.occ(nk, g='body', lo=0)
        F.wash(nk, col, 0.5 * tone, g='body', lo=0)
        F.s(fur(H(crest), amp=furamp * 0.8, every=11, side=1, seed=2, lean=-0.8), w=2.2, g='body', lo=0)
        F.s(fur(H(throat), amp=furamp * 1.2, every=9, side=1, seed=3, lean=-0.8), w=2.2, g='body', lo=0)
    A = _wolf_head(F, H, jaw, 1, col, tone, kind, 1.0, detail, furamp,
                   muzzle=(0.62 + 0.38 * age) if kind == 'cub' else 1.0)
    F.anchors.update(A)
    return F


def wolf_dyn(u, x, y, s=1.0, f=1, gait='lope', speed=1.6, layer=50, phase0=0.0, t_rev=None, sil=False, **kw):
    """a moving wolf as dynamic items at time u: gait walk | trot | lope | gallop, speed = strides per second.
    Any wolf() keyword passes through (kind, jaw, collar ...); x, y, s, jaw may be functions of u. sil=True draws it
    as a solid ink silhouette (the sun-wolf, the moon-wolf, far cubs); sil='grey' a dark wash silhouette."""
    V = lambda v: v(u) if callable(v) else v
    args = {k: V(v) for k, v in kw.items()}
    F = wolf(gait, (phase0 + u * speed) % 1.0, **args)
    if sil:
        F = silhouette(F, 'ink' if sil is True else sil)
    return items(F, V(x), V(y), V(s), f, layer, 0.0, t_rev, u)


# ======================================================================= FENRIR: the head too big for the frame
def _tooth(F, base_a, base_b, h, lean, lo, lw, curve=0.25, wash=CREAMW):
    """a conical tooth standing on the gum between base_a and base_b, tip at height h along the gum's outward
    normal, leaning by `lean` (fraction of h, + toward base_b's side); slightly curved like a canine"""
    a, b = np.asarray(base_a, float), np.asarray(base_b, float)
    m = (a + b) / 2
    t = (b - a) / (np.hypot(*(b - a)) + 1e-9)
    n = np.array([t[1], -t[0]])
    tip = m + n * h + t * h * lean
    side_a = _sm(tuple(a), tuple(a + (tip - a) * 0.5 + t * h * curve * 0.25), tuple(tip))
    side_b = _sm(tuple(tip), tuple(b + (tip - b) * 0.5 + t * h * curve * 0.12), tuple(b))
    O = np.vstack([side_a, side_b[1:]])
    F.occ(O, g='head', lo=lo)
    F.s(side_a, w=lw, g='head', lo=lo)
    F.s(side_b, w=lw, g='head', lo=lo)
    F.wash(O, wash, 0.5, g='head', lo=lo)
    # a shadow line along one flank (the enamel's turn)
    F.s(_sm(tuple(a + (b - a) * 0.3 + n * h * 0.1), tuple(a + (tip - a) * 0.6 + (b - a) * 0.18)), w=lw * 0.5, a=0.45,
        g='head', lo=lo)
    return tip


def _gum_line(P0, P1, bow, n=60):
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float)
    t = np.linspace(0, 1, n)
    C = P0[None] + (P1 - P0)[None] * t[:, None]
    d = P1 - P0
    nn = np.array([d[1], -d[0]]) / (np.hypot(*d) + 1e-9)
    C += nn[None] * (bow * np.sin(np.pi * t))[:, None]
    return C


# ======================================================================= THE BIG WOLF HEAD (close-ups, Fenrir)
# One illustrator's wolf head in profile, authored in "profile" coords: the mouth's hinge (lip corner) at the origin,
# muzzle toward +x, nose tip at x ~950, y down; the lower jaw's underside on y = 150 (Fenrir's head lies on it).
# fenrir_head() uses it at frame scale (x k); wolf_head(big=True) maps it into wolf_head's head-local coords.
_BH_GUM_LO = _gum_line((70.0, -34.0), (850.0, 42.0), -18.0)     # the lower lip edge (Fenrir's anchors stand on it)


def _pip(pts, poly):
    """points inside polygon (ray casting, vectorised)"""
    pts = np.asarray(pts, float).reshape(-1, 2)
    P = np.asarray(poly, float)
    x, y = pts[:, :1], pts[:, 1:]
    x1, y1 = P[None, :, 0], P[None, :, 1]
    x2, y2 = np.roll(P[:, 0], -1)[None], np.roll(P[:, 1], -1)[None]
    c = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / np.where(np.abs(y2 - y1) < 1e-12, 1e-12, y2 - y1) + x1)
    return (c.sum(1) % 2) == 1


def _arcpar(P, n=60):
    return _resample(np.asarray(P, float), max(1.0, plen_(P) / (n - 1)))


def plen_(P):
    P = np.asarray(P, float)
    return float(np.sum(np.hypot(*np.diff(P, axis=0).T)))


def _at(P, fr):
    """point at arc-length fraction fr of polyline P"""
    P = np.asarray(P, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    s = fr * d[-1]
    return np.array([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])])


def _sub(P, f0, f1, step=6.0):
    """the piece of polyline P between arc-length fractions f0..f1"""
    P = np.asarray(P, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    s = np.linspace(f0 * d[-1], f1 * d[-1], max(2, int((f1 - f0) * d[-1] / step) + 2))
    return np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], 1)


def _pen_line(F, P, w, a=1.0, lo=0, g='head', rng=None, breaks=1, taper=0.5, gap=0.035, rib=1.0):
    """a reed-pen contour: the line broken into runs (small gaps); each run is a thin drawn stroke (it inks on
    along its path) and a tapered ribbon that swells to width w in the middle (it fades in after)"""
    P = np.asarray(P, float)
    if len(P) < 2:
        return
    rng = rng if rng is not None else np.random.default_rng(len(P))
    cuts = np.sort(rng.uniform(0.15, 0.85, breaks)) if breaks else np.array([])
    edges = [0.0]
    for c in cuts:
        edges += [c - gap * rng.uniform(0.4, 1.0), c + gap * rng.uniform(0.2, 0.6)]
    edges.append(1.0)
    for i in range(0, len(edges), 2):
        f0, f1 = edges[i], edges[i + 1]
        if f1 - f0 < 0.02:
            continue
        run = _sub(P, f0, f1, 5.0)
        if _LITE[0]:
            F.s(run, w=w * 0.95, a=a, g=g, lo=lo)       # body size: a plain pen line (a ribbon would blur)
            continue
        F.s(run, w=w * taper * 0.8, a=a, g=g, lo=lo)
        Q = _ribbon(run, w * rib * rng.uniform(0.85, 1.1), t0=0.25, t1=0.3, lo_w=0.3)
        if Q is not None:
            F.ink(Q, g=g, lo=lo, a=a * 0.95)


def _fur_field(region, ang_fn, n, L, rng, curl=0.35, jit=0.22, group=2, spread=0.22):
    """reed-pen fur marks filling a region: clumps of `group` short curved strokes following the flow ang_fn(p)
    (radians); strokes whose end leaves the region are dropped. Returns a list of polylines."""
    region = np.asarray(region, float)
    lo_, hi_ = region.min(0), region.max(0)
    pts = rng.uniform(lo_, hi_, (n * 4, 2))
    pts = pts[_pip(pts, region)][:n]
    out = []
    for p in pts:
        a = ang_fn(p) + rng.normal(0, jit)
        l = L * rng.uniform(0.65, 1.3)
        d = np.array([math.cos(a), math.sin(a)])
        nr = np.array([-d[1], d[0]])
        c = rng.uniform(-curl, curl) * l
        for j in range(group):
            q = p + nr * (j - (group - 1) / 2) * spread * l + d * rng.uniform(-0.1, 0.1) * l
            lj = l * rng.uniform(0.75, 1.05)
            S = np.array([q, q + d * lj * 0.5 + nr * c * 0.55, q + d * lj + nr * c])
            if _pip(S[2:], region)[0] and _pip(S[:1], region)[0]:
                out.append(_sm(*[tuple(v) for v in S]))
    return out


def _ribbon(P, w, t0=0.3, t1=0.35, lo_w=0.18):
    """a reed-pen stroke as a filled ribbon: full width w in the middle, tapering to lo_w*w over the first t0 and
    last t1 of its length (draw with F.ink). P: polyline."""
    S = _resample(np.asarray(P, float), max(1.5, plen_(P) / 40.0))
    if len(S) < 3:
        return None
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(S, axis=0).T))])
    u = d / max(d[-1], 1e-9)
    prof = np.minimum(np.clip(u / max(t0, 1e-3), 0, 1), np.clip((1 - u) / max(t1, 1e-3), 0, 1))
    wv = w * (lo_w + (1 - lo_w) * np.sin(prof * math.pi / 2)) / 2
    N = _normals(S)
    return np.vstack([S + N * wv[:, None], (S - N * wv[:, None])[::-1]])


def _lock(b, tip, w, bend=0.18):
    """one fur lock as a tapered ink shape from its root b to its tip"""
    b, tip = np.asarray(b, float), np.asarray(tip, float)
    d = tip - b
    nr = np.array([-d[1], d[0]])
    m = b + d * 0.5 + nr * bend
    return _ribbon(_sm(tuple(b), tuple(m), tuple(tip)), w, t0=0.15, t1=0.75, lo_w=0.08)


_LITE = [0.0, 1.0]     # share of fur locks dropped (set by _bighead(lite=...) for the body-size head)


def _lock_row(F, P, out_sign, L, every, rng, w, lo, R, lean=0.6, inset=0.35, a=0.85, bend=0.16, skip=0.0, wav=0.0):
    """a row of tapered fur locks along P (rooted inside, sweeping out past P, leaning back toward P's start).
    skip drops that share of the locks at random; wav (px) lets the roots wander off the row (clumps)"""
    skip = max(skip, _LITE[0])
    S = _resample(np.asarray(P, float), every)
    N = _normals(S) * out_sign
    T = np.gradient(S, axis=0)
    T = T / (np.hypot(T[:, 0], T[:, 1])[:, None] + 1e-9)
    for i in range(len(S)):
        if skip and rng.uniform() < skip:
            continue
        l = L * rng.uniform(0.6, 1.15)
        b = S[i] - N[i] * (l * inset + rng.normal(0, wav)) + T[i] * rng.normal(0, every * 0.2)
        tip = S[i] + N[i] * l * rng.uniform(0.3, 0.65) - T[i] * l * lean
        if _LITE[0]:
            # body size: a lock is one tapered pen flick (an ink shape this small renders as a blot)
            d_ = tip - b
            m_ = b + d_ * 0.5 + np.array([-d_[1], d_[0]]) * bend * rng.uniform(-0.3, 1.0)
            F.s(R(_sm(tuple(b + d_ * 0.25), tuple(m_), tuple(tip))), w=_LITE[1], a=a * rng.uniform(0.75, 1.0),
                g='head', lo=lo)
            continue
        Q = _lock(b, tip, w * rng.uniform(0.7, 1.15), bend=bend * rng.uniform(-0.3, 1.0))
        if Q is not None:
            F.ink(R(Q), g='head', lo=lo, a=a * rng.uniform(0.8, 1.0))


def _big_tooth(F, gum, f0, f1, h, lean, lo, pen, out_sign=1, R=None, kind='cone'):
    """a tooth standing on the lip edge `gum` between arc fractions f0..f1, pointing along the normal (out_sign
    picks the side), tip leaning back by `lean` x h; kind cone (canine, incisor) | blade (carnassial, 3 cusps).
    R maps the result (the jaw's rotation)."""
    R = R or (lambda P: P)
    a, b = _at(gum, f0), _at(gum, f1)
    t = (b - a) / (np.hypot(*(b - a)) + 1e-9)
    n = np.array([t[1], -t[0]]) * out_sign
    if kind == 'blade':
        m1, m2 = a + (b - a) * 0.35, a + (b - a) * 0.72
        O = np.vstack([[a], [a + (m1 - a) * 0.5 + n * h * 0.45], [m1 + n * h * 0.25 + t * h * lean * 0.3],
                       [a + (b - a) * 0.55 + n * h * 1.0 + t * h * lean], [m2 + n * h * 0.3], [m2 + (b - m2) * 0.5 + n * h * 0.55],
                       [b]])
        O = _sm(*[tuple(v) for v in O])
        tip = a + (b - a) * 0.55 + n * h + t * h * lean
    else:
        tip = (a + b) / 2 + n * h + t * h * lean
        sa = _sm(tuple(a), tuple(a + (tip - a) * 0.55 + t * h * 0.07 + n * h * 0.04), tuple(tip))
        sb = _sm(tuple(tip), tuple(b + (tip - b) * 0.5 + t * h * 0.1), tuple(b))
        O = np.vstack([sa, sb[1:]])
    O = R(O)
    F.occ(O, g='head', lo=lo)
    F.wash(O, OCHRE, 0.2, g='head', lo=lo)
    sh = R(np.vstack([[a + (b - a) * 0.62], [(a + b) / 2 * 0.3 + tip * 0.7 + t * h * 0.04], [b]]))
    F.wash(sh, UMBERW, 0.35, g='head', lo=lo)
    F.s(O, w=1.5 * pen, a=0.95, g='head', lo=lo)
    if h > 60:
        F.s(R(_sm(tuple(a + (b - a) * 0.7 + n * h * 0.12), tuple((a + b) / 2 * 0.35 + tip * 0.65 + t * h * 0.06),
                  tuple(tip - n * h * 0.06))), w=0.9 * pen, a=0.5, g='head', lo=lo)
    return R(tip[None])[0]


def _hatch(poly_, ang, sp, rng, dash=70.0, gap=0.3, wob=2.0):
    """reed-pen hatching: parallel strokes broken into short dashes with small gaps and a little wobble"""
    out = []
    for q in hatch_lines(poly_, ang, sp, rng, shrink=0.3):
        a, b = q[0], q[1]
        L = float(np.hypot(*(b - a)))
        n = max(1, int(round(L / dash)))
        d = (b - a) / max(L, 1e-9)
        nr = np.array([-d[1], d[0]])
        for i in range(n):
            f0 = (i + rng.uniform(0, gap)) / n
            f1 = (i + 1 - rng.uniform(0, gap)) / n
            if f1 - f0 < 0.15 / n:
                continue
            p0 = a + (b - a) * f0 + nr * rng.normal(0, wob)
            p1 = a + (b - a) * f1 + nr * rng.normal(0, wob)
            out.append(np.array([p0, p1]))
    return out


def _toward(P, c, f):
    """polygon P shrunk toward point c by factor f"""
    c = np.asarray(c, float).reshape(1, 2)
    return c + (np.asarray(P, float) - c) * f


BH_COL = (132, 102, 76)     # the close-up wolf's coat: a warm umber (with an ochre glaze over it)


def _bighead(jaw_up=0.0, jaw_down=0.0, pen=1.0, detail=1, col=None, tone=1.0, neck='ground', seed=3, glint=True,
             rib=1.0, deep=False, glaze=1.0, eye=None, lock_w=None, lite=0.0):
    """the illustrator's wolf head in profile coords (see the note above). jaw_up turns the upper jaw and skull up
    about the hinge (Fenrir); jaw_down drops the lower jaw (an ordinary wolf). pen: width multiplier (a main
    contour is ~4.2 x pen px). neck: 'ground' (Fenrir's neck lying behind the jaws) | 'ruff' (a shaggy neck and
    ruff behind the head, for a head alone) | None. tone scales the coat washes (1.4: near brown-black).
    Layers lo 0 mouth inside, 1 tongue / neck / lip corner, 2 lower jaw, 3 upper jaw, 4 eye and nose, 5 glints.
    Returns (F, info): info holds profile-space points for anchors."""
    F = BFig()
    rng = np.random.default_rng(seed)
    col = col or BH_COL
    I = lambda P: np.asarray(P, float).reshape(-1, 2)

    def Wp(P):
        # the skull drawn forward over the muzzle's root (a wolf's muzzle, not a crocodile's): points above the lip
        # and behind the stop shift toward the nose; the lips and the hinge stay put
        P = I(P)
        sx = np.clip((560.0 - P[:, 0]) / 260.0, 0, 1)
        sy = np.clip((-P[:, 1] - 60.0) / 150.0, 0, 1)
        return np.stack([P[:, 0] + 140.0 * sx * sy, P[:, 1]], 1)
    Ru = (lambda P: rot(Wp(P), (0.0, 0.0), -jaw_up)) if jaw_up else Wp
    Rl = (lambda P: rot(I(P), (0.0, 0.0), jaw_down)) if jaw_down else I
    jaw = jaw_up + jaw_down
    W1, W2, W3 = 4.2 * pen, 2.6 * pen, 1.5 * pen      # main contour, secondary, fine
    rw = pen * rib if lock_w is None else lock_w       # filled shapes (locks, swells) scale with the geometry
    _LITE[0], _LITE[1] = lite, (lock_w or 1.0)         # body-size use: thin the fur locks (see _lock_row)
    g = 150.0
    ca = min(0.95, 0.5 * tone)
    # ------------------------------------------------------------------ profile geometry (closed mouth)
    gum_lo = _BH_GUM_LO
    ulip = _arcpar(_sm((60, -38), (200, -16), (380, 9), (520, 24), (620, 34), (700, 46), (760, 56), (812, 53),
                       (852, 40), (882, 24), (906, 12)), 60)
    nose = _sm((872, -96), (905, -105), (936, -90), (951, -57), (947, -20), (931, 1), (906, 7), (885, -5), (870, -30),
               (862, -62), (872, -96))
    mtop = _sm((872, -96), (790, -116), (680, -140), (560, -170), (462, -198), (392, -228), (356, -268), (334, -318),
               (306, -366), (250, -404), (160, -432), (50, -458), (-60, -478), (-150, -490))
    ear_f = _sm((-150, -490), (-196, -640), (-256, -800), (-296, -884))
    ear_b = _sm((-296, -884), (-340, -770), (-394, -610), (-446, -476))
    skull_b = _sm((-446, -476), (-520, -380), (-570, -220), (-560, -40), (-500, 100), (-430, g))
    jowl = _sm((-430, g), (-300, 140), (-170, 90), (-70, 30), (10, -22), (60, -38))
    upper = np.vstack([ulip, [(916, 6), (922, 2), (931, 1), (947, -20), (951, -57), (936, -90), (905, -105)],
                       mtop, ear_f[1:], ear_b[1:], skull_b[1:], jowl[1:-1]])
    chin = _sm((850, 42), (886, 52), (906, 76), (907, 106), (888, 136), (858, 150))
    if deep:
        under = _sm((858, 150), (640, 168), (360, 192), (80, 206), (-60, 196))
        back = _sm((-60, 196), (-92, 80), (-40, -12), (20, -30), (70, -34))
    else:
        under = _sm((858, 150), (600, 153), (300, 155), (-60, 157))
        back = _sm((-60, 157), (-82, 60), (-40, -12), (20, -30), (70, -34))
    lowjaw = np.vstack([gum_lo, chin[1:], under[1:], back[1:]])
    ex, ey = 205.0, -326.0
    # ------------------------------------------------------------------ the mouth inside (lo 0)
    if jaw > 0.02:
        GL, UL = Rl(gum_lo), Ru(ulip)
        pv = np.array([8.0, -26.0])
        fm = (GL[-1] + UL[-1]) / 2 * 0.86 + pv * 0.14
        front = _sm(tuple(GL[-1]), tuple(fm), tuple(UL[-1]))
        gape = np.vstack([GL, front[1:-1], UL[::-1], [pv]])
        F.occ(gape, g='gape', lo=0)      # (g='gape': a silhouette leaves the open mouth empty)
        # the roof of the mouth: a band inside the upper teeth, mid-brown with its ridges; the rest a dark void that
        # deepens toward the throat
        NU = _normals(UL)
        sg_ = 1.0 if np.sum(NU.mean(0) * (GL.mean(0) - UL.mean(0))) > 0 else -1.0
        wpal = np.interp(np.linspace(0, 1, len(UL)), [0, 0.2, 0.6, 1.0], [0, 46, 62, 30])
        PI = UL + NU * sg_ * wpal[:, None]
        pal = np.vstack([UL, PI[::-1]])
        void = np.vstack([GL, front[1:-1], PI[::-1], [pv]])
        F.wash(pal, UMBERW, 0.7, g='head', lo=0)
        F.wash(pal, DARK, 0.3, g='head', lo=0)
        F.wash(void, DARK, 0.9, g='head', lo=0)
        F.wash(void, UMBERW, 0.5, g='head', lo=0)
        # (washes of one colour on one layer do not add up: the later shape's alpha replaces the earlier where they
        # overlap, so a gradient is built from nested shapes of rising alpha)
        F.wash(_toward(void, pv, 0.7), DARK, 1.0, g='head', lo=0)
        vk = min(1.7, max(1.0, tone))          # a darker coat gets a darker mouth, so the gape still reads
        if vk > 1.0:
            F.ink(void, g='head', lo=0, a=0.3 * (vk - 1))
        for f_, a_ in ((0.55, 0.22), (0.38, 0.36), (0.22, 0.5)):
            F.ink(_toward(void, pv, f_), g='head', lo=0, a=min(0.85, a_ * vk))
        F.s(PI[8:-2], w=W3, a=0.55, g='head', lo=0)
        if detail:
            for fr in np.linspace(0.3, 0.86, 8):
                i_ = int(fr * (len(UL) - 1))
                a_, b_ = UL[i_] + NU[i_] * sg_ * 10, PI[i_] - NU[i_] * sg_ * 4
                t_ = UL[min(i_ + 2, len(UL) - 1)] - UL[max(i_ - 2, 0)]
                t_ = t_ / (np.hypot(*t_) + 1e-9)
                F.s(_sm(tuple(a_), tuple((a_ + b_) / 2 - t_ * 10), tuple(b_ - t_ * 4)), w=W3 * 0.9, a=0.5, g='head',
                    lo=0)
            # the far side's canines and lip edges, faint: depth
            for gum_, R_, f0, f1, h, sg in ((gum_lo, Rl, 0.845, 0.875, 84, 1), (ulip, Ru, 0.75, 0.78, 90, -1)):
                gg = gum_ + np.array([-38.0, -24.0 * sg])
                a_, b_ = _at(gg, f0), _at(gg, f1)
                t_ = (b_ - a_) / (np.hypot(*(b_ - a_)) + 1e-9)
                n_ = np.array([t_[1], -t_[0]]) * sg
                tp = (a_ + b_) / 2 + n_ * h * min(1.0, jaw / 0.4) - t_ * h * 0.15
                ft = R_(np.vstack([a_, (a_ + tp) / 2 + t_ * h * 0.04, tp, b_]))
                F.occ(ft, g='gape', lo=1)
                F.wash(ft, UMBERW, 0.75, g='head', lo=1)
                F.wash(ft, DARK, min(0.9, 0.5 * max(1.0, tone)), g='head', lo=1)
                F.s(ft, w=W3, a=0.5, g='head', lo=1)
        # the tongue lying in the lower jaw, its tip short of the canine
        tg = Rl(np.vstack([_sm((110, -44), (330, -40), (520, -18), (650, 2), (708, 2), (730, -10)),
                           _sm((730, -10), (722, 14), (640, 24), (480, 22), (300, 6), (110, -8))]))
        F.occ(tg, g='gape', lo=1)
        F.wash(tg, UMBERW, 0.55, g='head', lo=1)
        F.wash(tg, OCHRE, 0.4, g='head', lo=1)
        F.wash(Rl(np.vstack([_sm((150, -38), (400, -30), (620, -2)), _sm((620, 8), (400, -12), (150, -24))])), HIC, 0.3,
               g='head', lo=1)
        F.s(tg, w=W3 * 1.2, a=0.9, g='head', lo=1)
        F.s(Rl(_sm((170, -26), (420, -18), (650, 10))), w=W3 * 0.8, a=0.45, g='head', lo=1)
    # ------------------------------------------------------------------ the neck / ruff behind (lo 1)
    if neck == 'ground':
        top_n = _sm((-200, -330), (-470, -500), (-760, -520), (-960, -300), (-1000, g + 10))
        nk = np.vstack([[(40, -20)], top_n, [(0, g + 10)]])
        F.occ(nk, g='head', lo=1)
        F.wash(nk, col, ca * 1.1, g='head', lo=1)
        F.wash(nk, OCHRE, 0.25 * glaze, g='head', lo=1)
        _lock_row(F, top_n, -1, 110, 30, rng, 10 * rw, 1, I, lean=-0.55)
        if detail:
            for r_ in range(1, 4):
                row = top_n + np.array([60.0 + 30 * r_, 110.0 * r_])
                _lock_row(F, row, -1, 100, 44, rng, 7 * rw, 1, I, lean=-0.55, inset=0.2, a=0.55)
    elif neck == 'ruff':
        rtop = _sm((-430, -470), (-620, -420), (-800, -220), (-870, 60), (-800, 300))
        rbot = _sm((-800, 300), (-540, 340), (-280, 280), (-60, 180), (60, 120))
        rf = np.vstack([rtop, rbot[1:], [(60, -20), (-200, -320)]])
        F.occ(rf, g='head', lo=1)
        F.wash(rf, col, ca * 1.1, g='head', lo=1)
        F.wash(rf, OCHRE, 0.25 * glaze, g='head', lo=1)
        F.wash(np.vstack([rbot, _sm((60, 60), (-280, 200), (-560, 250), (-760, 220))]), DARK, 0.3, g='head', lo=1)
        for P_, ln in ((rtop, -1.0), (rbot[::-1], -1.0)):
            _lock_row(F, P_, -1, 130, 34, rng, 11 * rw, 1, I, lean=ln, inset=0.55, skip=0.1, wav=8)
        if detail:
            for r_ in range(1, 4):
                row = rtop + np.array([110.0 * r_, 40.0 * r_])
                _lock_row(F, row[:len(row) - r_ * 3], -1, 120, 44, rng, 8 * rw, 1, I, lean=-0.95, inset=0.3, a=0.6,
                          skip=0.2, wav=10)
    # the stretched lip at the mouth's corner, with its fold
    if jaw > 0.02:
        web = np.vstack([Rl(gum_lo[:7]), Rl([(20, -30)]), [(-14, -14)], Ru([(20, -30)]), Ru(ulip[:7])[::-1]])
        F.occ(web, g='head', lo=1)
        F.wash(web, col, ca, g='head', lo=1)
        F.wash(web, DARK, 0.35, g='head', lo=1)
        F.ink(np.vstack([Rl(gum_lo[:8]), [(-14, -14)], Ru(ulip[:8])[::-1]]), g='head', lo=1, a=0.7)
        c0 = (Rl(gum_lo[6:7])[0] + Ru(ulip[6:7])[0]) / 2
        F.s(_sm(tuple(c0), tuple(c0 * 0.5 + np.array([-16.0, -18.0])), (-30.0, -24.0)), w=W2, a=0.9, g='head', lo=1)
    # ------------------------------------------------------------------ the lower jaw (lo 2)
    LJ = Rl(lowjaw)
    F.occ(LJ, g='head', lo=2)
    F.wash(LJ, col, ca, g='head', lo=2)
    F.wash(LJ, OCHRE, 0.3 * glaze, g='head', lo=2)
    F.wash(Rl(np.vstack([_sm((880, 112), (600, 100), (300, 96), (-60, 92)), under[::-1]])), DARK, 0.38, g='head', lo=2)
    th = np.linspace(24, 9, len(gum_lo))[:, None] * np.array([[0.0, 1.0]])
    F.ink(Rl(np.vstack([gum_lo - th * 0.45, (gum_lo + th)[::-1]])), g='head', lo=2, a=0.86)
    _pen_line(F, Rl(gum_lo), W2, lo=2, rng=rng, rib=rib, breaks=1)
    _pen_line(F, Rl(chin), W1, lo=2, rng=rng, rib=rib, breaks=0)
    _pen_line(F, Rl(_sub(under, 0.0, 0.75)), W1 * 0.9, lo=2, rng=rng, rib=rib, breaks=2)
    _lock_row(F, _sub(chin, 0.4, 1.0), -1, 36, 15, rng, 5 * rw, 2, Rl, lean=-0.4)
    if deep:
        _lock_row(F, _sub(under, 0.08, 1.0), -1, 70, 26, rng, 7 * rw, 2, Rl, lean=-0.6, skip=0.15)
    if detail:
        lj_field = np.vstack([_sm((840, 74), (600, 62), (300, 46), (0, 26)), _sm((-40, 130), (300, 142), (600, 142),
                                                                             (860, 136))])
        for q in _fur_field(lj_field, lambda p: math.pi + 0.06, 40, 54, rng, curl=0.25):
            F.s(Rl(q), w=W3 * 0.9, a=0.5, g='head', lo=2)
        for q in _hatch(np.vstack([_sm((860, 104), (500, 100), (100, 94)), _sm((100, 150), (500, 152), (860, 146))]),
                        55, 12.0, rng, dash=40):
            F.s(Rl(q), w=W3 * 0.85, a=0.36, g='head', lo=2)
        for q in ((818, 78), (796, 90), (772, 82)):
            F.ink(Rl(ellpoly(q[0], q[1], 3.4, 3.0, 8)), g='head', lo=2, a=0.6)
    # lower teeth: two incisors, the canine, two premolars, the carnassial (a few, well placed: not a saw)
    tk = min(1.0, jaw / 0.35)
    if jaw > 0.04:
        for f0, f1, h, ln in ((0.27, 0.33, 52, 0.12), (0.32, 0.355, 34, 0.0), (0.62, 0.66, 32, 0.12), (0.855, 0.905, 128, -0.2), (0.94, 0.96, 28, 0.0),
                              (0.965, 0.986, 26, 0.05)):
            _big_tooth(F, gum_lo, f0, f1, h * (0.35 + 0.65 * tk), ln, 2, pen, out_sign=1, R=Rl)
    # ------------------------------------------------------------------ the upper jaw and skull (lo 3)
    U = Ru(upper)
    F.occ(U, g='head', lo=3)
    F.wash(U, col, ca, g='head', lo=3)
    F.wash(U, OCHRE, 0.32 * glaze, g='head', lo=3)
    top_plane = _sm((860, -92), (700, -134), (500, -186), (390, -230), (372, -212), (480, -170), (700, -112),
                    (850, -76))
    F.wash(Ru(top_plane), HIC, 0.24, g='head', lo=3)
    side_sh = np.vstack([ulip[6:54], _sm((850, 0), (820, -30), (620, -44), (400, -70), (220, -92), (110, -64))])
    sock = np.vstack([_sm((330, -330), (276, -380), (190, -398), (100, -392), (70, -360)),
                      _sm((70, -360), (130, -356), (200, -372), (262, -350), (330, -330))])
    cheek_sh = _sm((60, -60), (-60, -140), (-220, -230), (-420, -260), (-560, -150), (-540, 40), (-430, 140),
                   (-300, 130), (-170, 80), (-70, 22), (60, -60))
    ear_in = np.vstack([_sm((-190, -540), (-226, -660), (-276, -810)), _sm((-276, -810), (-322, -700), (-380, -520))])
    thu = np.linspace(20, 7, len(ulip))[:, None] * np.array([[0.0, -1.0]])
    F.ink(Ru(np.vstack([ulip, (ulip + thu)[::-1]])), g='head', lo=3, a=0.86)
    # contours: reed-pen, broken; the silhouette roughened by fur locks where the coat is long
    _pen_line(F, Ru(ulip), W2, lo=3, rng=rng, rib=rib, breaks=1)
    F.s(Ru(_sm((906, 12), (916, 6), (922, 2))), w=W2, g='head', lo=3)
    _pen_line(F, Ru(_sub(mtop, 0.0, 0.36)), W1, lo=3, rng=rng, rib=rib, breaks=1)
    _pen_line(F, Ru(_sub(mtop, 0.36, 0.62)), W1, lo=3, rng=rng, rib=rib, breaks=0)
    _pen_line(F, Ru(_sub(mtop, 0.62, 1.0)), W1 * 0.9, lo=3, rng=rng, rib=rib, breaks=1)
    _lock_row(F, _sub(mtop, 0.8, 1.0), -1, 50, 24, rng, 6 * rw, 3, Ru, lean=-0.9)
    _pen_line(F, Ru(ear_f), W1, lo=3, rng=rng, rib=rib, breaks=0)
    _pen_line(F, Ru(ear_b), W1 * 0.9, lo=3, rng=rng, rib=rib, breaks=1)
    _lock_row(F, _sub(ear_b, 0.35, 1.0), -1, 56, 26, rng, 7 * rw, 3, Ru, lean=-0.6)
    F.s(Ru(_sm((-190, -540), (-226, -660), (-276, -810))), w=W3, a=0.6, g='head', lo=3)
    _lock_row(F, _sm((-176, -520), (-214, -640), (-262, -790)), 1, 70, 22, rng, 6 * rw, 3, Ru, lean=0.35, inset=0.1,
              a=0.7)
    _lock_row(F, _sub(skull_b, 0.0, 0.92), -1, 110, 28, rng, 10 * rw, 3, Ru, lean=-0.65)
    _lock_row(F, _sub(jowl, 0.0, 0.8), -1, 110, 28, rng, 10 * rw, 3, Ru, lean=-0.6)
    # the stop, the brow ridge, the muzzle's plane break, the cheek's ruff in rows of locks
    F.s(Ru(_sm((392, -228), (364, -250), (344, -284))), w=W3, a=0.6, g='head', lo=3)
    _pen_line(F, Ru(_sm((326, -350), (276, -388), (190, -410), (100, -404))), W2, a=0.95, lo=3, rng=rng, rib=rib, breaks=0)
    F.s(Ru(_sm((360, -232), (580, -150), (830, -82))), w=W3, a=0.45, g='head', lo=3)
    rows = (_sm((170, -262), (60, -246), (-80, -272), (-240, -326), (-380, -388)),
            _sm((130, -170), (10, -150), (-130, -180), (-290, -236), (-440, -300)),
            _sm((80, -92), (-30, -62), (-170, -82), (-330, -134), (-490, -196)),
            _sm((-10, -10), (-120, 30), (-260, 24), (-410, -20), (-530, -80)))
    for i, row in enumerate(rows):
        if lite and i in (0, 3):
            continue                     # body size: two rows of the cheek ruff are enough
        sw = np.sin(np.linspace(0, math.pi, len(row)))[:, None] * np.array([[-30.0, 64.0]])
        F.wash(Ru(np.vstack([row, (row + sw)[::-1]])), DARK, 0.3 * (1 - 0.6 * bool(lite)), g='head', lo=3)
        _lock_row(F, row, 1, 96 + 12 * i, 26, rng, 8 * rw, 3, Ru, lean=-0.5, inset=0.12, a=0.72, skip=0.2,
                  wav=7)
    F.wash(Ru(sock), DARK, 0.28, g='head', lo=3)
    F.wash(Ru(side_sh), DARK, 0.36, g='head', lo=3)
    F.wash(Ru(ear_in), DARK, 0.48, g='head', lo=3)
    if detail:
        for row_, (y0, n0) in enumerate(((-60, 5), (-38, 6), (-16, 5))):
            for i in range(n0):
                x_ = 712 + i * 26 + row_ * 8
                F.ink(Ru(ellpoly(x_, y0 + rng.normal(0, 2), 3.2, 3.0, 8)), g='head', lo=3, a=0.6)
        regions = (
            (np.vstack([_sub(mtop, 0.02, 0.34), _sm((380, -232), (580, -150), (840, -80))]), lambda p: math.pi + 0.32,
             36, 40),
            (np.array([(340, -300), (300, -366), (160, -432), (-60, -478), (-150, -490), (-260, -420), (-120, -380),
                       (60, -410), (200, -398), (300, -340)]), lambda p: math.pi + 0.22, 30, 50),
            (np.vstack([ulip[12:54] + np.array([0, -26.0]), _sm((830, -40), (600, -72), (300, -100), (140, -110))]),
             lambda p: math.pi + 0.22, 14, 44),
        )
        for reg, fn, n_, L_ in regions:
            for q in _fur_field(reg, fn, n_, L_, rng):
                F.s(Ru(q), w=W3 * 0.9, a=0.5, g='head', lo=3)
        for x_ in np.arange(180.0, 840.0, 30.0):
            t_ = (x_ - 180) / 660.0
            ytop = -90 + 70 * t_ + rng.normal(0, 6)
            yb = np.interp(x_, ulip[:, 0], ulip[:, 1]) - 20 + 4 * t_
            if yb - ytop < 30:
                continue
            P_ = _sm((x_ - 2, ytop), (x_ + 10 + 6 * t_, (ytop + yb) / 2), (x_ + 2, yb))
            F.s(Ru(P_), w=W3 * 0.8, a=0.4 * rng.uniform(0.7, 1.0), g='head', lo=3)
        for q in _hatch(cheek_sh, 48, 15.0, rng, dash=55):
            F.s(Ru(q), w=W3 * 0.85, a=0.3, g='head', lo=3)
        for q in _hatch(sock, 125, 10.0, rng, dash=40):
            F.s(Ru(q), w=W3 * 0.8, a=0.36, g='head', lo=3)
        for q in _hatch(ear_in, 70, 12.0, rng, dash=50):
            F.s(Ru(q), w=W3 * 0.8, a=0.45, g='head', lo=3)
    # upper teeth (on the upper lip's edge, pointing into the gape)
    if jaw > 0.04:
        for f0, f1, h, ln in ((0.29, 0.35, 56, -0.12), (0.345, 0.38, 34, 0.0), (0.61, 0.645, 34, -0.1), (0.765, 0.825, 150, -0.24), (0.905, 0.93, 32, 0.0),
                              (0.935, 0.957, 32, 0.02), (0.962, 0.985, 30, 0.05)):
            _big_tooth(F, ulip, f0, f1, h * (0.35 + 0.65 * tk), ln, 3, pen, out_sign=-1, R=Ru)
    else:
        # mouth shut: the canine's tip shows below the hanging lip
        _big_tooth(F, ulip, 0.77, 0.81, 34, -0.2, 3, pen, out_sign=-1, R=Ru)
    # ------------------------------------------------------------------ nose, eye (lo 4) and glints (lo 5)
    F.ink(Ru(nose), g='head', lo=4, a=0.92)
    F.s(Ru(nose), w=W2, a=1.0, g='head', lo=4)
    nhl = np.vstack([_sm((882, -92), (906, -99), (930, -87)), _sm((926, -79), (904, -87), (886, -83))])
    F.occ(Ru(nhl), g='head', lo=5)
    F.wash(Ru(nhl), UMBERW, 0.4, g='head', lo=5)
    # the nostril: a dark comma
    F.ink(Ru(np.vstack([_sm((934, -60), (928, -42), (912, -32), (898, -32)), _sm((900, -40), (920, -48), (930, -62))])),
          g='head', lo=5, a=1.0)
    if detail:
        for i, (dy, dx) in enumerate(((-36, 130), (-18, 160), (0, 140))):
            p0 = np.array([846.0, dy])
            F.s(Ru(_sm(tuple(p0), tuple(p0 + (dx * 0.55, -12 - 4 * i)), tuple(p0 + (dx, -4 + 7 * i)))), w=W3 * 0.6,
                a=0.5, g='head', lo=4)
    eye_u = _sm((140, -350), (178, -372), (228, -362), (268, -306))
    eye_l = _sm((140, -350), (188, -322), (234, -306), (268, -306))
    eyep = np.vstack([eye_u, eye_l[::-1][1:]])
    F.occ(Ru(eyep), g='head', lo=4)
    if eye is None:
        F.wash(Ru(eyep), OCHRE, 0.8, g='head', lo=4)
        F.wash(Ru(eyep), EMBER, 0.28, g='head', lo=4)
    else:
        F.wash(Ru(eyep), eye, 0.6, g='head', lo=4)
    F.ink(Ru(ellpoly(ex + 2, ey - 6, 12, 13, 18)), g='head', lo=4, a=0.95)
    F.wash(Ru(np.vstack([eye_u, (eye_u + np.array([0.0, 14.0]))[::-1]])), DARK, 0.55, g='head', lo=4)
    F.ink(Ru(np.vstack([eye_u, (eye_u + np.array([0.0, 6.0]))[::-1]])), g='head', lo=4, a=0.9)
    F.s(Ru(eye_u), w=W2 * 1.15, g='head', lo=4)
    F.s(Ru(eye_l), w=W3 * 1.1, a=0.85, g='head', lo=4)
    F.s(Ru(_sm((268, -306), (292, -298), (320, -276))), w=W3, a=0.7, g='head', lo=4)    # the tear line
    F.s(Ru(_sm((140, -350), (116, -352), (92, -346))), w=W3, a=0.6, g='head', lo=4)
    if glint:
        hl = ellpoly(ex - 8, ey - 15, 6.0, 5.5, 10)
        F.occ(Ru(hl), g='head', lo=5)
        F.wash(Ru(hl), HIC, 0.5, g='head', lo=5)
    info = dict(eye=Ru([(ex, ey - 6)])[0], nose=Ru([(935, -50)])[0], upper_tip=Ru([(906, 12)])[0],
                lower_tip=Rl([(900, 70)])[0], ear=Ru([(-296, -884)])[0], gum_lo=Rl(gum_lo), ulip=Ru(ulip),
                gape=(Ru([(520, 24)])[0] + Rl([(520, 26)])[0]) / 2)
    _LITE[0] = 0.0
    return F, info


def fenrir_head(jaw=0.9, k=1.0, detail=1):
    """Fenrir's head as a close-up drawn at frame scale (k=1: the lower jaw is ~900 px long), the hinge of the
    jaws (the lip corner) at the local origin, muzzle toward +x. The LOWER jaw lies flat on the earth (its underside
    on y = 150k); the upper jaw and the skull turn up about the hinge by `jaw` radians (0 = mouth shut, the head
    lying on its chin; 0.9 = wide open, the upper jaw rising out of the top of a 1080 frame). Drawn as an
    illustrator's wolf head (_bighead): nose pad and nostril, black lips, a few teeth (incisors, the canines, two
    premolars, the carnassial), brow ridge and a glinting amber eye, fur in reed-pen marks and hatched shadow,
    ochre-umber washes. Line widths are frame px (place with put(..., lw=1.0), as fenrir_jaws does).
    Layers: the mouth's dark inside lo 0 (put anything being swallowed at lo 1), the lower jaw lo 2, the upper jaw
    and skull lo 3, eye / nose lo 4-5. Anchors: jaw_tip, upper_jaw_tip, nose, eye, hinge, gape (centre of the
    open mouth), lower_jaw (points along the lower lip's edge, where a foot can stand), ground."""
    G, info = _bighead(jaw_up=jaw, pen=k ** 0.4, detail=detail, neck='ground')
    F = BFig()
    L1 = 880.0 * k
    g = 150.0 * k
    gcut = g + 3 * k
    for p_ in G.parts:
        P_ = p_['P'] * k
        if p_['k'] in ('s', 'r'):
            for Q in clip_below(P_, gcut):
                F.parts.append(dict(p_, P=Q))
        else:
            Q = clip_poly_below(P_, gcut)
            if Q is not None:
                F.parts.append(dict(p_, P=Q))
    R = lambda P: rot(np.asarray(P, float), (0.0, 0.0), -jaw)
    gum_lo = _BH_GUM_LO * k

    def gl(fr):
        return gum_lo[min(59, max(0, int(fr * 59)))]
    lj = [tuple(gl(fr) + np.array([0, -6 * k])) for fr in (0.8, 0.76, 0.6, 0.55)]
    F.anchors.update(jaw_tip=(L1 + 4 * k, 60 * k), upper_jaw_tip=tuple(R([(L1 + 20 * k, 28 * k)])[0]),
                     nose=tuple(info['nose'] * k), eye=tuple(info['eye'] * k), hinge=(0.0, 0.0),
                     gape=tuple(R([(L1 * 0.55, -20 * k)])[0] * 0.5 + np.array([L1 * 0.55, -20 * k]) * 0.5),
                     lower_jaw=lj, ground=(0.0, g))
    return F


def fenrir_jaws(sk, x, ground_y, f=-1, jaw=0.9, k=None, layer=None, furrow=True, detail=1, top_y=-60.0):
    """THE FRAMING (shots 070, 087, 096, 101): Fenrir's head too big for the frame. The lower jaw lies on the
    earth at ground_y with its chin tip at x; the upper jaw rises out of the top of the frame (jaw 0.9 at k=1).
    f=-1: the muzzle points left (the hinge and eye at the right edge). jaw=0 shuts the mouth (fenrir_jaws_dyn:
    the jaw closing is the cut). furrow ploughs the earth behind the jaw with clods thrown ahead of the chin.
    Layers base .. base+5: put anything inside the mouth at base+1 so the closing jaw covers it.
    k=None sizes the head so that, wide open (jaw 0.9), the upper jaw's tip passes top_y (off the top of the
    frame); the size does not change as the jaw closes. Returns the anchors in frame coords."""
    if k is None:
        tip_y = rot(np.array([[900.0, 28.0]]), (0.0, 0.0), -0.9)[0][1] - 150.0    # fenrir_head's upper_jaw_tip
        k = (ground_y - top_y) / max(200.0, -tip_y)
    F = fenrir_head(jaw, k, detail)
    tip = np.array(F.anchors['jaw_tip'])
    hx = x - f * tip[0]
    hy = ground_y - 120.0 * k
    base = sk.layer if layer is None else layer
    if furrow:
        sk.on(base + 5)
        _fenrir_furrow(sk, x, ground_y, f, k, hx)
    sk.on(base)
    put(sk, F, hx, hy, 1.0, f, lw=1.0)
    sk.on(base)
    out = {}
    for kk, v in F.anchors.items():
        if isinstance(v, list):
            out[kk] = [tuple(_xf(np.array(q), hx, hy, 1.0, f, 0)) for q in v]
        else:
            out[kk] = tuple(_xf(np.array(v), hx, hy, 1.0, f, 0))
    return out


def _fenrir_furrow(sk, x, gy, f, k, hx):
    """the earth the jaw ploughs: soil heaped in lumps against the chin and along the front of the jaw (low
    toward the hinge), broken-line tops, hatched shady sides, clods and dust thrown ahead of the chin"""
    rng = np.random.default_rng(5)
    pen = k ** 0.4
    # mounds: (position along the jaw 0 = chin .. 1 = hinge, height, half-width), front ones tallest
    mounds = [(-0.03, 64, 0.05), (0.06, 34, 0.06), (0.15, 24, 0.07), (0.26, 18, 0.06), (0.37, 14, 0.07),
              (0.5, 10, 0.06), (0.63, 9, 0.07), (0.78, 7, 0.06), (0.92, 6, 0.06)]
    L = abs(hx - x)
    for c, h, wd in mounds:
        h = h * k * rng.uniform(0.85, 1.15)
        cx = x + f * (24 * k) + (hx - x) * c
        hw = wd * L
        n = 24
        t = np.linspace(-1, 1, n)
        top = np.stack([cx + f * t * hw, gy + 12 * k - h * (1 - t ** 2) ** 0.8 * (1 + 0.12 * np.sin(t * 7 + c * 9))
                        + rng.normal(0, 1.2 * k, n)], 1)
        P = np.vstack([top, [(cx - f * hw, gy + 16 * k), (cx + f * hw, gy + 16 * k)][::-1]])
        sk.occ(P)
        sk.wash(P, UMBERW, 0.55)
        sk.wash(np.vstack([top[n // 2:], [(top[-1][0], gy + 16 * k)]]), DARK, 0.3)
        j = rng.integers(6, 12)
        sk.add(top[:j + 4], w=3.2 * pen)
        sk.add(top[j + 6:], w=2.6 * pen, a=0.9)
        for i in range(n // 2 + 1, n - 2, 2):
            q = top[i]
            sk.add(seg(q + np.array([0, 3 * k]), q + np.array([f * 5 * k, (8 + h / k * 0.4) * k])), w=1.4 * pen, a=0.5)
    for i in range(14):
        cx = x + f * rng.uniform(-60, 200) * k
        cy = gy - rng.uniform(-4, 90) * k
        r = rng.uniform(6, 18) * k
        P = ellpoly(cx, cy, r, r * 0.72, 11)
        P = P + rng.normal(0, 1.6 * k, P.shape)
        sk.occ(P)
        sk.add(np.vstack([P, P[:1]]), w=2.0 * pen)
        sk.wash(P, UMBERW, 0.6)
    for i in range(16):
        c = np.array([x + f * rng.uniform(-40, 160) * k, gy - rng.uniform(0, 70) * k])
        d = np.array([f * rng.uniform(16, 44), -rng.uniform(4, 30)]) * k
        sk.add(seg(c, c + d, 3), w=1.6 * pen, a=0.5)


def fenrir_jaws_dyn(u, x, ground_y, f=-1, jaw=0.9, k=None, layer=50, furrow=True, t_rev=None, detail=1):
    """dynamic items of fenrir_jaws at time u; jaw may be a function of u (e.g. closing from 0.9 to 0 over 0.5 s:
    the jaw closing is the cut, nothing is drawn inside)"""
    j = jaw(u) if callable(jaw) else jaw
    sk = Sketch(7)
    sk.on(layer)
    sk.at(t_rev if t_rev is not None else -100.0)
    fenrir_jaws(sk, x, ground_y, f, j, k, layer, furrow, detail)
    return at_time(sk.items, u if t_rev is not None else 1e9)


def foreleg(sk, x, y, s=1.0, f=1, fetter=True, chain_to=None, kind='fenrir', layer=None, lw=None, stride=0.0):
    """a single huge fore leg and paw (Fenrir's, standing at ground y, paw toes at +x*f) with an iron cuff and a
    snapped chain trailing to chain_to (frame point) ending in an open link. Returns the cuff point."""
    F = BFig()
    col = {'fenrir': FENR, 'wolf': WOLFC, 'garm': HOUND}[kind]
    low, J = _leg_chain(F, (0, -100), (stride, stride + 0.2, 1.4), (66, 26), (30, 13, 12), 0, col, 1.0, 2.6, None,
                        21, 13, True, furry=0, seed=3)
    _shift(F, -low[1])
    c = (J[1] + (J[2] - J[1]) * 0.3) + np.array([0, -low[1]])
    base = sk.layer if layer is None else layer
    sk.on(base)
    put(sk, F, x, y, s, f, lw=lw)
    cf = _xf(c, x, y, s, f, 0)
    if fetter:
        dv = np.array([math.sin(stride + 0.2), math.cos(stride + 0.2)])
        nv = np.array([-dv[1], dv[0]])
        cuff = np.array([c - dv * 6 - nv * 9, c - dv * 6 + nv * 9, c + dv * 7 + nv * 9.8, c + dv * 7 - nv * 9.8])
        Cf = _xf(cuff, x, y, s, f, 0)
        sk.on(base + 1)
        sk.occ(Cf)
        sk.add(np.vstack([Cf, Cf[:1]]), w=2.0 * (s ** 0.6 if lw is None else lw))
        sk.wash(Cf, IRON, 0.75)
        for t_ in (0.3, 0.7):
            q = _xf(c - dv * 6 + (dv * 13) * t_ + nv * 9.4 * f, x, y, s, f, 0)
        if chain_to is not None:
            chain(sk, cf + np.array([0, 4 * s]), chain_to, link=13 * s ** 0.8, sag=0.25, open_end=True)
        sk.on(base)
    return tuple(cf)


# ======================================================================= CHAIN, FETTER (also props)
def chain(sk, p0, p1, link=18.0, sag=0.2, open_end=False, open_at=None, w=None, col=IRON, a=1.0, ground_y=None):
    """a chain from p0 to p1 hanging in a sagging curve (sag x span below the chord, 0 = taut), drawn link by link:
    links alternate face-on (an oval ring) and edge-on (a short bar with a ring's thickness). open_end=True draws
    the last link sprung open (a C with a gap: the snapped fetter); open_at=k opens link k instead (Garm's chain:
    'one link is drawn open'). ground_y: links below it rest along the ground. Returns the list of link centres."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    span = np.hypot(*(p1 - p0))
    n = max(2, int(span / (link * 0.78)))
    t = np.linspace(0, 1, 200)
    C = p0[None] + (p1 - p0)[None] * t[:, None]
    C[:, 1] += sag * span * 4 * t * (1 - t)
    if ground_y is not None:
        C[:, 1] = np.minimum(C[:, 1], ground_y)
    C = _resample(C, 1.0)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))])
    step = d[-1] / n
    lw = w or max(1.4, link * 0.11)
    cents = []
    for k in range(n):
        s0 = (k + 0.5) * step
        i = min(len(C) - 2, int(np.searchsorted(d, s0)))
        c = C[i]
        tg = C[min(len(C) - 1, i + 2)] - C[max(0, i - 2)]
        ang = math.atan2(tg[1], tg[0])
        cents.append(tuple(c))
        L_, Wd = link * 0.62, link * 0.36
        is_open = (open_end and k == n - 1) or (open_at is not None and k == open_at)
        if k % 2 == 0 or is_open:
            if is_open:
                A_ = arc(0, 0, L_, Wd, 40, 320, 24)
                A_ = rot(A_, (0, 0), ang) + c
                sk.add(A_, w=lw * 1.1, a=a)
                ends = [A_[0], A_[-1]]
                for e in ends:
                    sk.add(seg(e, e + (c - e) * 0.08, 2), w=lw * 1.1, a=a)
            else:
                O = rot(ellpoly(0, 0, L_, Wd, 22), (0, 0), ang) + c
                I = rot(ellpoly(0, 0, L_ * 0.6, Wd * 0.38, 18), (0, 0), ang) + c
                sk.occ(O)
                sk.add(np.vstack([O, O[:1]]), w=lw, a=a)
                sk.add(np.vstack([I, I[:1]]), w=lw * 0.7, a=a * 0.85)
                sk.wash(O, col, 0.6)
        else:
            O = rot(np.array([(-L_, -Wd * 0.28), (L_, -Wd * 0.28), (L_ + Wd * 0.2, 0), (L_, Wd * 0.28),
                              (-L_, Wd * 0.28), (-L_ - Wd * 0.2, 0)]), (0, 0), ang) + c
            sk.occ(O)
            sk.add(np.vstack([O, O[:1]]), w=lw, a=a)
            sk.wash(O, col, 0.75)
    return cents


# ======================================================================= SLEIPNIR: the eight-legged horse
# film 1's horse (cast.horse) rebuilt here: same body, same leg geometry, with a second set of four legs half a
# stride behind the first. Side view facing +x, ground y=0, about 300 px nose to tail at s=1, withers ~200 px.
QUAD_H = dict(bc=(0, -150), brx=104, bry=40, fs=(78, -146), hs=(-74, -146), up=(62, 58), lo=(52, 52), pas=18,
              wid=(28, 13, 10), hoof=11)


def _hoof_leg(F, sh, a, flex, Q, fore, col, lo, tone=1.0, lw=2.2, plant=False, detail=1):
    """one horse leg from the shoulder / hip point (beasts copy of cast._quad_leg, without the clip: the body's
    paper hides the top). Returns the lowest point of the hoof."""
    L1, L2 = (Q['up'][0], Q['lo'][0]) if fore else (Q['up'][1], Q['lo'][1])
    if not fore:
        a1 = a - 0.32
        a2 = a + 0.28 + flex
    else:
        a1 = a
        a2 = a - flex
    d1 = _d(a1)
    d2 = _d(a2)
    S = np.asarray(sh, float)
    K = S + d1 * L1
    Fk = K + d2 * L2
    a3 = a2 - (0.5 if fore else 0.45) - 0.4 * flex
    d3 = _d(a3)
    P = Fk + d3 * Q['pas']
    w0, w1, w2 = Q['wid']
    pts = [tuple(S - d1 * 22), tuple(S + d1 * L1 * 0.3), tuple(S + d1 * L1 * 0.72), tuple(K), tuple(K + d2 * L2 * 0.25),
           tuple(K + d2 * L2 * 0.7), tuple(Fk), tuple(P)]
    wid = [w0 * 1.3, w0 * 1.1, w0 * 0.74, w1 * 1.38, w1 * 0.98, w1 * 0.92, w1 * 1.28, w2 * 0.98]
    A, B, _ = _limb_outline(pts, wid, step=2.5)
    A, B = _deloop(A), _deloop(B)
    O = np.vstack([A, B[::-1]])
    F.occ(O, g='ground', lo=lo)
    F.s(A, w=lw, g='ground', lo=lo)
    F.s(B, w=lw, g='ground', lo=lo)
    F.wash(O, col, 0.5 * tone, g='ground', lo=lo)
    hd = d3
    if plant:
        v = d3 * 0.3 + np.array([0.0, 1.0]) * 0.7
        hd = v / np.hypot(*v)
    hn = np.array([-hd[1], hd[0]])
    if hn[0] < 0:
        hn = -hn
    h = Q['hoof']
    top0, top1 = P - hn * h * 0.42, P + hn * h * 0.42
    bot0, bot1 = P - hn * h * 0.5 + hd * h * 0.95, P + hn * h * 0.86 + hd * h * 0.95
    hoof = np.array([top0, top1, bot1, bot0])
    F.occ(hoof, g='ground', lo=lo)
    F.s(np.vstack([hoof, hoof[:1]]), w=lw, g='ground', lo=lo)
    F.wash(hoof, DARK, 0.55 * tone, g='ground', lo=lo)
    if detail:
        F.s(arc(K[0], K[1], 4.5, 4.5, 0, 180) if fore else arc(K[0] - 2, K[1], 5, 4, 180, 330), w=1.0, a=0.45,
            g='ground', lo=lo)
        F.s(arc(Fk[0], Fk[1], 3.5, 3.0, 300, 420), w=0.9, a=0.4, g='ground', lo=lo)
        # feathering at the fetlock
        F.s(seg(Fk + hn * -3, Fk + hn * -7 + hd * 6, 3), w=0.9, a=0.45, g='ground', lo=lo)
    return max((bot0, bot1), key=lambda q: q[1])


def _sleipnir_body(F, R, NR, col, phase, mp, gait, tone, saddle, detail):
    lw = 2.4
    hc = np.array([146.0, -256.0])
    NRb = NR
    NR = lambda P: NRb((np.asarray(P, float) - hc) * 1.2 + hc)
    top = [(-112, -160), (-96, -186), (-62, -188), (-20, -178), (24, -180), (62, -190)]
    chest = [(106, -152), (106, -126), (80, -112)]
    belly = [(80, -112), (30, -104), (-30, -108), (-76, -116), (-104, -126), (-114, -146), (-112, -160)]
    crest = NRb(_sm((58, -188), (90, -224), (116, -258), (134, -278)))
    # THE HEAD: a horse's skull in profile (flat forehead, long straight nasal line, the soft muzzle with its
    # nostril and lips, a deep round jowl, the eye high and set back), head-local (u along the head poll -> lip,
    # v toward the jaw side) in fractions of the head length
    P0 = np.array([139.0, -282.0])
    d_ = np.array([0.644, 0.765])
    n_ = np.array([-d_[1], d_[0]])
    HL = 100.0

    def HH(*uv):
        return np.array([P0 + d_ * HL * u + n_ * HL * v for u, v in uv])
    face = HH((0.0, 0.0), (0.13, -0.045), (0.3, -0.035), (0.55, -0.005), (0.78, 0.035), (0.9, 0.06), (0.975, 0.1),
              (1.0, 0.16), (0.985, 0.215), (0.95, 0.235))
    lips = HH((0.95, 0.235), (0.9, 0.245), (0.93, 0.27), (0.925, 0.305), (0.87, 0.315), (0.8, 0.295))
    under = HH((0.8, 0.295), (0.66, 0.29), (0.53, 0.31), (0.45, 0.37), (0.37, 0.405), (0.28, 0.39), (0.21, 0.33))
    jowl_end = under[-1]
    head = NR(_sm(*[tuple(q) for q in np.vstack([face, lips[1:], under[1:]])]))
    je = (jowl_end - hc) * 1.2 + hc
    throat = NRb(_sm(tuple(je), tuple(je + (-1.0, 22.0)), (116, -184), (106, -152)))
    head = np.vstack([crest[-1:], head, throat[:1]])
    body = np.vstack([R(_sm(*belly)), R(_sm(*top)), crest, head[1:], throat[1:], R(_sm(*chest))])
    F.occ(body, g='ground', lo=0)
    F.wash(_dilate(body, 1.5), col, 0.5 * tone, g='ground', lo=0)
    F.s(R(_sm(*top)), w=lw, g='ground', lo=0)
    F.s(R(_sm(*chest, *belly[1:])), w=lw * 1.1, g='ground', lo=0)
    F.s(crest, w=lw, g='ground', lo=0)
    F.s(head, w=lw, g='ground', lo=0)
    F.s(throat, w=lw, g='ground', lo=0)
    # the cheekbone's crest and the round of the jaw; the muzzle's soft shadow; the lip line
    F.s(NR(_sm(*[tuple(q) for q in HH((0.4, 0.12), (0.47, 0.2), (0.49, 0.29), (0.43, 0.36), (0.33, 0.38))])), w=1.5,
        a=0.75, g='ground', lo=0)
    F.s(NR(_sm(*[tuple(q) for q in HH((0.9, 0.245), (0.83, 0.255), (0.78, 0.25))])), w=1.3, a=0.9, g='ground', lo=0)
    F.wash(NR(_sm(*[tuple(q) for q in HH((0.76, 0.06), (0.93, 0.075), (0.99, 0.16), (0.93, 0.29), (0.8, 0.28),
                                           (0.74, 0.17), (0.76, 0.06))])), DARK,
           0.22 * tone, g='ground', lo=0)
    F.wash(NR(_sm(*[tuple(q) for q in HH((0.3, 0.26), (0.46, 0.27), (0.45, 0.36), (0.32, 0.38), (0.24, 0.33),
                                           (0.3, 0.26))])), DARK, 0.16 * tone, g='ground',
           lo=0)
    if detail:
        F.s(R(_sm((70, -176), (58, -148), (66, -124))), w=1.2, a=0.45, g='ground', lo=0)
        F.s(R(_sm((-50, -176), (-74, -150), (-66, -124))), w=1.2, a=0.45, g='ground', lo=0)
        F.s(NR(_sm(*[tuple(q) for q in HH((0.36, 0.06), (0.55, 0.1), (0.72, 0.14))])), w=0.9, a=0.35, g='ground',
            lo=0)                                                       # the long nasal bone's side
        F.s(R(_sm((10, -176), (14, -140), (8, -110))), w=0.9, a=0.25, g='ground', lo=0)
        # dapples on the grey: a few soft rings of darker wash
        rng = np.random.default_rng(4)
        for i in range(9):
            c = R([(rng.uniform(-90, 60), rng.uniform(-170, -122))])[0]
            F.wash(ellpoly(c[0], c[1], 7, 6, 10), DARK, 0.12 * tone, g='ground', lo=0)
        F.wash(np.vstack([R(_sm((-104, -128), (-60, -112), (0, -106), (60, -112))),
                          R(_sm((60, -122), (0, -118), (-60, -124), (-104, -136)))]), DARK, 0.18 * tone, g='ground', lo=0)
    # the eye: an almond under a heavy upper lid, high and well back, with the bony orbit above it
    ec = HH((0.27, 0.1))[0]
    eu = NR(_sm(*[tuple(q) for q in HH((0.22, 0.105), (0.255, 0.075), (0.3, 0.09), (0.32, 0.115))]))
    el = NR(_sm(*[tuple(q) for q in HH((0.22, 0.105), (0.26, 0.125), (0.3, 0.13), (0.32, 0.115))]))
    eyep = np.vstack([eu, el[::-1][1:]])
    F.ink(eyep, g='ground', lo=0, a=0.88)
    F.s(eu, w=1.6, g='ground', lo=0)
    F.s(NR(_sm(*[tuple(q) for q in HH((0.2, 0.08), (0.26, 0.045), (0.33, 0.07))])), w=1.0, a=0.55, g='ground', lo=0)
    hl = NR(HH((0.285, 0.095)))[0]
    F.occ(ellpoly(hl[0], hl[1], 1.1, 1.0, 8), g='ground', lo=0)
    F.wash(ellpoly(hl[0], hl[1], 1.1, 1.0, 8), HIC, 0.6, g='ground', lo=0)
    # the nostril: an open comma flaring back from the muzzle, and the chin
    F.s(NR(_sm(*[tuple(q) for q in HH((0.935, 0.085), (0.9, 0.1), (0.895, 0.14), (0.93, 0.15), (0.955, 0.125))])),
        w=1.5, g='ground', lo=0)
    F.ink(NR(_sm(*[tuple(q) for q in HH((0.93, 0.095), (0.905, 0.112), (0.902, 0.135), (0.92, 0.14), (0.93, 0.12),
                                         (0.93, 0.095))])), g='ground', lo=0, a=0.8)
    F.s(NR(_sm(*[tuple(q) for q in HH((0.86, 0.315), (0.84, 0.285), (0.86, 0.265))])), w=1.0, a=0.6, g='ground', lo=0)
    # ears: pricked, at the poll, with the far ear behind; a forelock falling on the forehead
    ear = NR(HH((-0.04, -0.005), (-0.1, -0.16), (-0.08, -0.27), (-0.01, -0.17), (0.07, -0.03)))
    F.occ(ear, g='ground', lo=0)
    F.s(_sm(*[tuple(q) for q in ear]), w=1.8, g='ground', lo=0)
    F.wash(ear, col, 0.55 * tone, g='ground', lo=0)
    F.s(NR(_sm(*[tuple(q) for q in HH((0.0, -0.04), (-0.05, -0.15), (-0.06, -0.22))])), w=0.9, a=0.5, g='ground', lo=0)
    far = NR(HH((-0.1, 0.02), (-0.17, -0.12), (-0.16, -0.22), (-0.08, -0.1)))
    F.occ(far, g='ground', lo=-1)
    F.s(_sm(*[tuple(q) for q in far]), w=1.5, g='ground', lo=-1)
    F.wash(far, col, 0.7 * tone, g='ground', lo=-1)
    for k_ in range(4):
        a_ = HH((0.02 + 0.02 * k_, -0.02))[0]
        b_ = HH((0.12 + 0.03 * k_, 0.03 + 0.02 * k_))[0]
        F.s(NR(_sm(tuple(a_), tuple((a_ + b_) / 2 + d_ * 3 - n_ * 3), tuple(b_))), w=1.1, a=0.8, g='ground', lo=1)
    # mane: strands streaming back, rippling with the stride
    C = _resample(crest, 8)
    for i in range(1, len(C)):
        p = C[i]
        L = 26 + 6 * math.sin(i * 1.7)
        wv = math.sin(TAU * mp * (1 if gait == 'gallop' else 0.5) + i * 0.8) * 6
        q = p + np.array([-L * 0.8, -L * 0.45 + wv])
        m = (p + q) / 2 + np.array([0, -6 + wv * 0.5])
        F.s(_sm(tuple(p), tuple(m), tuple(q)), w=1.6, g='ground', lo=0)
    # tail
    tr = R([(-110, -168)])[0]
    sw = math.sin(TAU * mp + 1.0) * (14 if gait in ('gallop', 'leap') else 5)
    lift = 40 if gait in ('gallop', 'leap') else 0
    tail_a = _sm(tuple(tr), tuple(tr + [-30, -8 - lift * 0.3]), tuple(tr + [-58, 26 - lift * 0.8 + sw]),
                 tuple(tr + [-72, 70 - lift + sw * 1.4]))
    tail_b = _sm(tuple(tr + [-72, 70 - lift + sw * 1.4]), tuple(tr + [-50, 52 - lift * 0.6 + sw]),
                 tuple(tr + [-30, 22 - lift * 0.2]), tuple(tr + [-4, 10]))
    T = np.vstack([tail_a, tail_b[1:]])
    F.occ(T, g='ground', lo=-6)
    F.s(T, w=1.8, g='ground', lo=-6)
    F.wash(T, col, 0.6 * tone, g='ground', lo=-6)
    for k in range(3):
        F.s(_sm(tuple(tr + [-10 - 6 * k, 2]), tuple(tr + [-40 - 4 * k, 24 - lift * 0.5 + sw]),
                tuple(tr + [-60 + 4 * k, 60 - lift * 0.9 + sw * 1.3])), w=1.0, a=0.5, g='ground', lo=-6)
    # the bridle: headstall behind the ears, browband, cheekpiece down to the bit ring at the lip corner, noseband
    # and throatlatch (leather straps: a darker double line); the reins leave from the ring
    def strap(*uv, w=2.2):
        P_ = NR(_sm(*[tuple(q) for q in HH(*uv)]))
        F.s(P_, w=w, a=0.95, g='ground', lo=1)
    strap((0.05, -0.035), (0.07, 0.12), (0.1, 0.24), (0.2, 0.33))           # headstall over the poll to the throat
    strap((0.06, -0.02), (0.16, -0.035), w=1.8)                              # browband
    strap((0.07, 0.21), (0.45, 0.215), (0.86, 0.235))                        # cheekpiece to the bit
    strap((0.7, 0.015), (0.69, 0.16), (0.68, 0.3))                           # noseband
    mouth = NR(HH((0.875, 0.24)))[0]
    F.occ(ellpoly(mouth[0], mouth[1], 3.6, 3.6, 12), g='ground', lo=1)
    F.s(ell(mouth[0], mouth[1], 3.6, 3.6), w=1.5, g='ground', lo=1)
    F.anchors['rein'] = tuple(mouth)
    F.anchors['withers'] = tuple(R([(60, -190)])[0])
    F.anchors['saddle'] = tuple(R([(14, -186)])[0])
    F.anchors['rein_hand'] = tuple(R([(70, -214)])[0])
    F.anchors['stirrup'] = tuple(R([(10, -120)])[0])
    F.anchors['head'] = tuple(NR(HH((0.45, 0.2)))[0])
    if saddle:
        # a plain Viking-age saddle: a cloth with a scalloped edge, a low pommel and cantle, the girth and a stirrup
        cloth = R(np.vstack([_sm((-34, -184), (-8, -181), (24, -181), (42, -187)),
                             _sm((42, -187), (40, -168), (32, -154)),
                             _sm((32, -154), (4, -148), (-24, -152)),
                             _sm((-24, -152), (-34, -166), (-34, -184))]))
        F.occ(cloth, g='ground', lo=1)
        F.wash(cloth, UMBERW, 0.55 * tone, g='ground', lo=1)
        F.s(np.vstack([cloth, cloth[:1]]), w=1.6, g='ground', lo=1)
        for x_ in (-18, -4, 10, 24):
            q = R([(x_, -152)])[0]
            F.s(arc(q[0], q[1], 4, 2.5, 0, 180), w=1.0, a=0.7, g='ground', lo=1)
        F.s(R(_sm((-28, -160), (4, -156), (34, -160))), w=0.9, a=0.55, g='ground', lo=1)
        seat = R(_sm((-30, -186), (-26, -200), (-14, -194), (10, -190), (30, -194), (40, -206), (44, -190)))
        F.s(seat, w=2.0, g='ground', lo=1)
        st = R([(2, -132)])[0]
        F.s(R(_sm((4, -186), (3, -160), (2, -134))), w=1.1, a=0.8, g='ground', lo=1)
        F.s(np.vstack([st + [-7, 0], st + [-5, 8], st + [5, 8], st + [7, 0]]), w=1.6, g='ground', lo=1)
        F.anchors['saddle'] = tuple(R([(6, -194)])[0])
        F.anchors['cantle'] = tuple(R([(-26, -200)])[0])
        F.anchors['stirrup'] = tuple(st + [0, 6])


def _leap_legs(q):
    """(a, flex) for the four leg positions (hind far, hind near, fore far, fore near) at leap progress q 0..1"""
    def mix(A, B, t):
        return tuple(a + (b - a) * t for a, b in zip(A, B))
    take = [(-0.75, 0.1), (-0.7, 0.05), (0.6, 1.6), (0.7, 1.7)]
    tuck = [(0.45, 1.25), (0.5, 1.35), (0.95, 2.1), (1.0, 2.2)]
    land = [(0.1, 1.0), (0.2, 0.9), (0.35, 0.05), (0.15, 0.0)]
    if q < 0.5:
        t = 0.5 - 0.5 * math.cos(math.pi * q / 0.5)
        return [mix(a, b, t) for a, b in zip(take, tuck)]
    t = 0.5 - 0.5 * math.cos(math.pi * (q - 0.5) / 0.5)
    return [mix(a, b, t) for a, b in zip(tuck, land)]


def sleipnir(phase=0.0, gait='stand', leap=0.5, col=None, saddle=True, tone=1.0, detail=1, ground=True,
             spread=0.5, head_up=0.0, stance=0):
    """SLEIPNIR, Odin's eight-legged grey: film 1's horse with a second set of four legs half a stride behind the
    first (the two legs of each pair fan apart, so all eight read). Side view facing +x, ground y=0.
    gait: stand | walk | gallop (phase 0..1) | leap (leap = progress 0..1 through a jump: take-off, all eight legs
    tucked at 0.5, landing). spread: phase offset of the second set (0.5 = half a stride). saddle: a plain
    Viking-age saddle and stirrup. Anchors: saddle (where a rider's seat sits), cantle, stirrup, rein (bit ring),
    rein_hand (where a rider's rein hand goes), withers, head."""
    Q = QUAD_H
    F = BFig()
    col = col or HORSEG
    mp = phase
    bob, pitch, nod = 0.0, 0.0, 0.0
    if gait == 'gallop':
        bob = -9 * math.sin(TAU * (phase + 0.1))
        pitch = 0.06 * math.sin(TAU * (phase + 0.35))
        nod = 0.10 * math.sin(TAU * (phase + 0.6))
    elif gait == 'walk':
        bob = -2.5 * math.sin(TAU * phase * 2)
    elif gait == 'leap':
        pitch = -0.32 * (1 - leap) + 0.26 * leap
        nod = -0.1 + 0.25 * leap
        mp = leap
    nod -= head_up
    ph = {'gallop': (0.0, 0.11, 0.50, 0.61), 'walk': (0.0, 0.5, 0.25, 0.75)}.get(gait, (0, 0, 0, 0))
    R = lambda P: rot(np.asarray(P, float) + [0, bob], (0, Q['bc'][1] + bob), pitch)
    neck_pivot = np.array([86, -170])
    NR = lambda P: R(rot(np.asarray(P, float), neck_pivot, nod))
    fs = R([Q['fs']])[0]
    hs = R([Q['hs']])[0]
    plant = gait in ('stand', 'walk')
    stances = [[(-0.06, 0.12), (0.10, 0.55), (-0.06, 0.04), (0.16, 0.06)],
               [(-0.26, 0.06), (0.06, 0.14), (0.34, 1.05), (-0.04, 0.08)]]

    def pose(idx, fore, second):
        if gait == 'stand':
            a, fl = stances[stance % 2][idx]
            if second:
                a += (-0.2 if fore else 0.22)
                fl = fl * 0.6 + (0.25 if fore else 0.1)
            return a, fl
        if gait == 'leap':
            a, fl = _leap_legs(leap)[idx]
            if second:
                a += (-0.18 if fore else 0.16)
                fl *= 0.92
            return a, fl
        return beasts_leg_pose(phase + ph[idx] + (spread if second else 0.0), 'gallop' if gait == 'gallop' else 'walk', fore)
    lows = []
    # far legs (second set behind the first), the tail, then the near legs (second set behind the first)
    order = ((-5, (0, False, hs, True), (2, True, fs, True)), (-4, (0, False, hs, False), (2, True, fs, False)),
             (-2, (1, False, hs, True), (3, True, fs, True)), (-1, (1, False, hs, False), (3, True, fs, False)))
    for lo, *legs in order:
        far = lo <= -4
        for idx, fore, sh, second in legs:
            a, fl = pose(idx, fore, second)
            dx = (-9 if fore else 9) if second else 0
            off = np.array([6, -4]) if far else np.array([0, 0])
            tn = (0.72 if far else 1.0) * (0.9 if second else 1.0) * tone
            lows.append(_hoof_leg(F, sh + off + np.array([dx, 0]), a, fl, Q, fore, col, lo, tn, 2.0 if far else 2.3,
                                  plant=plant and fl < 0.3, detail=detail))
    _sleipnir_body(F, R, NR, col, phase, mp, gait, tone, saddle, detail)
    if ground:
        low = max(q[1] for q in lows)
        dy = -low
        if gait == 'gallop' and low < 0:
            dy = min(-low, 14.0)
        if gait == 'leap':
            dy = -low
        _shift(F, dy)
    return F


def sleipnir_dyn(u, x, y, s=1.0, f=1, gait='gallop', speed=2.0, layer=50, phase0=0.0, t_rev=None, sil=False, **kw):
    """Sleipnir moving, as dynamic items at time u (speed strides per second). x, y, s may be functions of u.
    sil=True: a solid ink silhouette (small and far away)."""
    V = lambda v: v(u) if callable(v) else v
    F = sleipnir((phase0 + u * speed) % 1.0, gait, **{k: V(v) for k, v in kw.items()})
    if sil:
        F = silhouette(F, 'ink' if sil is True else sil)
    return items(F, V(x), V(y), V(s), f, layer, 0.0, t_rev, u)


def sleipnir_leap_dyn(u, x0, x1, y, t0=0.0, dur=1.6, height=260.0, s=1.0, f=1, layer=50, gate_h=None, **kw):
    """Sleipnir clearing a gate: from x0 (take-off) to x1 (landing) on ground y over dur seconds starting at t0,
    rising `height` px at the top of the arc, all eight legs tucked at the top. Before t0 / after t0+dur it
    gallops in / out. Returns dynamic items."""
    q = (u - t0) / dur
    if q <= 0:
        return sleipnir_dyn(u, x0 + f * (u - t0) * 420 * s, y, s, f, 'gallop', layer=layer, **kw)
    if q >= 1:
        return sleipnir_dyn(u, x1 + f * (u - t0 - dur) * 420 * s, y, s, f, 'gallop', layer=layer, **kw)
    xx = x0 + (x1 - x0) * q
    yy = y - height * 4 * q * (1 - q)
    F = sleipnir(0.0, 'leap', leap=q, **kw)
    return items(F, xx, yy, s, f, layer, 0.0, None, u)


# ======================================================================= THE SERPENT
SERPC = (128, 112, 92)       # the serpent's hide: a cold umber-grey (never green)


def serpent_body(spine, widths, lo=0, col=SERPC, tone=1.0, scales=True, belly=True, lw=2.4, detail=1, seed=0,
                 F=None, cap_tail=True):
    """a serpent's body along any spine (Nx2 points, head end LAST) with full widths at evenly spaced stations
    (any length list, interpolated). Draws the paper, both edges, a wash, a dorsal line and rows of small scale
    arcs (and belly scutes along side B if belly=True). Returns the BFig (pass F to add to an existing one)."""
    F = F or BFig()
    S = _resample(np.asarray(spine, float), 3.0)
    n = len(S)
    wv = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(widths)), np.asarray(widths, float)) / 2
    N = _normals(S)
    A = S + N * wv[:, None]
    Bs = S - N * wv[:, None]
    A, Bs = _deloop(A), _deloop(Bs)
    O = np.vstack([A, Bs[::-1]])
    F.occ(O, g='body', lo=lo)
    F.s(A, w=lw, g='body', lo=lo)
    F.s(Bs, w=lw, g='body', lo=lo)
    if cap_tail:
        F.s(np.vstack([A[:1], Bs[:1]]), w=lw * 0.8, g='body', lo=lo)
    F.wash(O, col, 0.55 * tone, g='body', lo=lo)
    F.wash(np.vstack([A, (S + N * wv[:, None] * 0.2)[::-1]]), DARK, 0.35 * tone, g='body', lo=lo)
    if not detail:
        return F
    F.s(S + N * wv[:, None] * 0.45, w=1.0, a=0.4, g='body', lo=lo)
    if scales:
        rng = np.random.default_rng(seed)
        step = max(3, int(np.median(wv) * 0.55 / 3.0))
        for i in range(step, n - step, step):
            for fr in (0.72, 0.28, -0.15):
                if rng.uniform() < 0.25:
                    continue
                c = S[i] + N[i] * wv[i] * fr
                t = S[min(n - 1, i + 1)] - S[max(0, i - 1)]
                t = t / (np.hypot(*t) + 1e-9)
                r = wv[i] * 0.2
                ang = math.degrees(math.atan2(t[1], t[0]))
                P = arc(0, 0, r, r * 0.8, 90, 270, 8)
                P = rot(P, (0, 0), math.radians(ang)) + c
                F.s(P, w=0.9, a=0.55, g='body', lo=lo)
    if belly:
        step = max(2, int(np.median(wv) * 0.42 / 3.0))
        for i in range(step, n - step, step):
            q0 = Bs[i]
            q1 = S[i] - N[i] * wv[i] * 0.55
            F.s(seg(q0, q1, 2), w=0.9, a=0.5, g='body', lo=lo)
        F.wash(np.vstack([Bs, (S - N * wv[:, None] * 0.55)[::-1]]), CREAMW, 0.35, g='body', lo=lo)
    return F


def _serpent_head(F, H, mouth, lo, col, tone, lw=2.4, detail=1):
    """the great serpent's head in head-local coords (neck join at 0, snout toward +x), mapped by H. mouth: jaw
    opening in radians. A heavy, low, wedge-shaped head (a sea-beast's, not a garden snake's): broad flat crown
    plated with large scutes, a heavy brow plate hooding a small slit-pupilled eye, a square snout with the nostril
    on top, lip scales along both jaws, a deep lower jaw with throat folds, recurved fangs. Returns anchors."""
    J = np.array([20.0, 9.0])
    Jr = lambda P: rot(np.asarray(P, float), J, mouth)
    top = _sm((-4, -27), (10, -34), (30, -37), (52, -35), (74, -29), (94, -22), (110, -15))
    tip = _sm((110, -15), (116, -9), (116.5, -2), (112, 3))
    uj = _sm((112, 3), (92, 6), (66, 7.5), (40, 8.5), (20, 8))
    lj = _sm((20, 9), (44, 11), (70, 12), (96, 12), (106, 13))
    chin = _sm((106, 13), (106, 19), (92, 23), (66, 27), (38, 30), (12, 31), (-6, 27))
    back = _sm((-6, 27), (-14, 6), (-13, -14), (-4, -27))
    skull = np.vstack([top, tip[1:], uj[1:], [(8, 15)], [(-6, 27)], back[1:]])
    jawp = np.vstack([Jr(lj), Jr(chin)[1:], [Jr([J])[0]]])
    F.occ(H(skull), g='head', lo=lo)
    F.occ(H(jawp), g='head', lo=lo)
    if mouth > 0.04:
        inside = np.vstack([uj[::-1], Jr(lj)])
        F.ink(H(inside), g='head', lo=lo, a=0.9)
        # recurved fangs in the upper jaw (two long, a row of small), small teeth along the lower jaw
        for fx, L_ in ((99, 15), (89, 10)):
            y0 = float(np.interp(fx, uj[::-1, 0], uj[::-1, 1]))
            T = _sm((fx - 2.6, y0 - 0.5), (fx - 1.0, y0 + L_ * 0.6), (fx + 1.6, y0 + L_), (fx + 1.4, y0 + L_ * 0.5),
                    (fx + 2.6, y0 - 0.5))
            F.occ(H(T), g='head', lo=lo + 1)
            F.wash(H(T), CREAMW, 0.4, g='head', lo=lo + 1)
            F.s(H(T), w=0.9, g='head', lo=lo + 1)
        for fx in ():
            y0 = float(np.interp(fx, lj[:, 0], lj[:, 1]))
            T = Jr(np.array([(fx - 2, y0 + 0.5), (fx + 0.6, y0 - 4.5), (fx + 2, y0 + 0.5)]))
            F.occ(H(T), g='head', lo=lo + 1)
            F.s(H(np.vstack([T, T[:1]])), w=0.8, g='head', lo=lo + 1)
    F.s(H(top), w=lw, g='head', lo=lo)
    F.s(H(tip), w=lw, g='head', lo=lo)
    F.s(H(uj), w=1.9, g='head', lo=lo)
    F.s(H(Jr(lj)), w=1.7, g='head', lo=lo)
    F.s(H(Jr(chin)), w=lw, g='head', lo=lo)
    F.s(H(back), w=lw * 0.8, g='head', lo=lo)
    F.wash(H(skull), col, 0.6 * tone, g='head', lo=lo)
    F.wash(H(jawp), col, 0.45 * tone, g='head', lo=lo)
    F.wash(H(np.vstack([top, (top + np.array([0, 12]))[::-1]])), DARK, 0.4 * tone, g='head', lo=lo)
    F.wash(H(Jr(np.vstack([_sm((20, 20), (60, 21), (100, 17)), _sm((100, 15), (60, 26), (20, 29))]))), CREAMW, 0.3,
           g='head', lo=lo)
    # the heavy brow plate hooding a small eye (a slit pupil, no round cartoon eye), the shadow under the plate
    brow = _sm((36, -26), (46, -30.5), (60, -29.5), (70, -24))
    F.s(H(brow), w=lw * 1.05, g='head', lo=lo + 1)
    F.wash(H(np.vstack([brow, _sm((70, -22), (60, -22), (46, -22.5), (36, -24.5))])), DARK, 0.3, g='head', lo=lo + 1)
    eye = np.vstack([_sm((46, -21), (52, -24.5), (59, -23)), _sm((59, -23), (53, -19.5), (46, -21))])
    F.occ(H(eye), g='head', lo=lo + 1)
    F.wash(H(eye), STONE, 0.7, g='head', lo=lo + 1)
    F.s(H(np.vstack([eye, eye[:1]])), w=1.1, g='head', lo=lo + 1)
    F.ink(H(np.array([(52.6, -24.2), (53.4, -22), (52.6, -19.8), (51.8, -22)])), g='head', lo=lo + 1, a=0.95)
    # the nostril on top of the square snout
    F.ink(H(ellpoly(107, -11, 2.4, 1.5, 10)), g='head', lo=lo, a=0.85)
    F.s(H(_sm((101, -15), (107, -15), (112, -12))), w=1.0, a=0.7, g='head', lo=lo)
    if detail:
        # crown scutes: large plates, then smaller overlapping scales down the cheek; lip scales on both jaws
        for P in (_sm((14, -34), (18, -24), (16, -13)), _sm((30, -37), (32, -29)), _sm((76, -28), (80, -20)),
                  _sm((90, -23), (92, -15)), _sm((22, -24), (34, -26)), _sm((80, -20), (96, -16)),
                  _sm((-2, -16), (10, -14), (18, -12))):
            F.s(H(P), w=1.0, a=0.6, g='head', lo=lo)
        rng = np.random.default_rng(7)
        for yy, x0_, x1_ in ((-10, 2, 86), (-4, 6, 96), (2, 4, 30)):
            for xx in np.arange(x0_ + (3 if yy == -4 else 0), x1_, 6.0):
                c = (xx + rng.uniform(-0.8, 0.8), yy + rng.uniform(-0.8, 0.8))
                F.s(H(arc(c[0], c[1], 2.4, 2.0, 100, 260, 6)), w=0.7, a=0.35, g='head', lo=lo)
        for xx in np.arange(28, 108, 6.5):
            y0 = float(np.interp(xx, uj[::-1, 0], uj[::-1, 1]))
            F.s(H(seg((xx, y0 - 0.5), (xx - 0.8, y0 - 4.5), 2)), w=0.8, a=0.55, g='head', lo=lo)
        for xx in np.arange(28, 100, 6.5):
            y0 = float(np.interp(xx, lj[:, 0], lj[:, 1]))
            F.s(H(Jr(seg((xx, y0 + 0.5), (xx - 0.8, y0 + 4.5), 2))), w=0.8, a=0.5, g='head', lo=lo)
        for k_ in range(3):
            F.s(H(Jr(_sm((8 + 10 * k_, 26 + 2 * k_), (22 + 10 * k_, 22), (34 + 12 * k_, 26)))), w=0.9, a=0.45,
                g='head', lo=lo)
    return dict(mouth=tuple(H([(106, 7)])[0]), eye=tuple(H([(52, -22)])[0]), head=tuple(H([(44, -6)])[0]),
                snout=tuple(H([(116, -6)])[0]), fang=tuple(H([(100.6, 21)])[0]))


def serpent_rising(mouth=0.38, curl=0.0, col=SERPC, tone=1.0, detail=1, neck_h=150.0):
    """the Midgard Serpent's head and neck rising out of the sea (local origin = where the neck leaves the water,
    waterline y=0, the head turned to +x). mouth: jaw opening (0 shut, 0.6 open). curl: sway of the neck
    (-1..1). Anchors: mouth (where vapour starts), eye, snout, head, water_back, water_front."""
    F = BFig()
    k_ = neck_h / 360.0
    sp = [(-60, 40), (-40, -60 * k_), (-40 + 40 * curl, -170 * k_), (10 + 30 * curl, -260 * k_),
          (60, -neck_h * 0.9), (110, -neck_h)]
    S = _sm(*sp)
    serpent_body(S, [112, 108, 100, 92, 84, 76], lo=0, col=col, tone=tone, detail=detail, seed=3, cap_tail=False, F=F)
    end = S[-1]
    tg = S[-1] - S[-6]
    ang = math.atan2(tg[1], tg[0])
    hang = ang * 0.12 + 0.12           # the head held low and level, heavy, looking ahead (not a rearing cobra)

    def H(P):
        return rot(np.asarray(P, float) * 1.95, (0, 0), hang) + end + rot([(-28, 4)], (0, 0), hang)[0]
    A = _serpent_head(F, H, mouth, 1, col, tone, lw=2.8, detail=detail)
    F.anchors.update(A)
    F.anchors['water_back'] = (-80.0, 0.0)
    F.anchors['water_front'] = (40.0, 0.0)
    return F


def serpent_head(sk, x, y, s=1.0, f=1, mouth=0.38, vapour=True, u=0.0, curl=0.0, layer=None, water=True,
                 vapour_n=90, detail=1):
    """shot 073: the serpent's head rising from the water at (x, y = the waterline), mouth open, breathing dark
    stippled vapour upward (vapour drifts and spreads with time u: call it per frame for motion). The neck is
    cut at the water (water=True draws a few ripple strokes round it). Returns anchors in frame coords."""
    F = serpent_rising(mouth, curl, detail=detail)
    base = sk.layer if layer is None else layer
    sk.on(base)
    # clip the neck at the waterline: everything below y=0 locally is hidden
    G = BFig()
    G.anchors = F.anchors
    for p in F.parts:
        P = p['P']
        if p['k'] == 's':
            for Q in clip_below(P, 0.0):
                G.parts.append(dict(p, P=Q))
        else:
            Q = clip_poly_below(P, 0.0)
            if Q is not None:
                G.parts.append(dict(p, P=Q))
    put(sk, G, x, y, s, f)
    out = {k: anchor(F, k, x, y, s, f) for k in F.anchors}
    if water:
        sk.on(base + 6)
        for i, (dx, L) in enumerate(((-120, 70), (-60, 120), (60, 110), (140, 60))):
            xx = x + f * dx * s
            sk.add(np.stack([np.linspace(xx - L * s / 2, xx + L * s / 2, 12), y + (6 + 4 * i % 3) * s +
                             1.5 * np.sin(np.linspace(0, 6, 12))], 1), w=1.6, a=0.7)
    if vapour:
        sk.on(base + 7)
        vapour_items(sk, out['mouth'], u, s, f, n=vapour_n)
    sk.on(base)
    return out


def vapour_items(sk, p0, u, s=1.0, f=1, n=170, rise=460.0, seed=9):
    """dark stippled vapour (poison breath) rising from p0 in a widening plume: dense ink stipple near the mouth
    thinning as it rises, a few wisps and soft umber washes, drifting upward with time u (period ~4 s)"""
    rng = np.random.default_rng(seed)
    p0 = np.asarray(p0, float)
    for i in range(n):
        ph = ((rng.uniform() ** 1.6) + u / 4.0) % 1.0
        h = ph * rise * s
        spread = (6 + 120 * ph ** 0.9) * s
        x = p0[0] + f * (14 + 70 * ph) * s + rng.normal(0, 0.55) * spread + 14 * s * ph * math.sin(u * 0.9 + i)
        y = p0[1] - h + rng.normal(0, 6) * s
        r = (0.9 + 1.8 * rng.uniform()) * s ** 0.5 * (1.15 - 0.55 * ph)
        a = 0.9 * (1 - ph) ** 0.8
        sk.inkfill(ellpoly(x, y, r, r, 6), a=a, dur=0.01)
    for j in range(6):
        ph = (j / 6 + u / 5.0) % 1.0
        c = p0 + np.array([f * (24 + 60 * ph) * s, -ph * rise * s * 0.85])
        L = (24 + 70 * ph) * s
        P = wave(c[0] - L, c[0] + L, c[1], 4 * s, 46 * s, phase=u + j, step=5)
        sk.add(P, w=1.1, a=0.5 * (1 - ph), dur=0.01)
    for j in range(4):
        ph = (j + 0.5) / 4
        c = p0 + np.array([f * (24 + 60 * ph) * s, -ph * rise * s * 0.8])
        R_ = (20 + 70 * ph) * s
        sk.wash(ellpoly(c[0], c[1], R_, R_ * 0.75, 16), DARK, 0.07 * (1 - ph * 0.6), dur=0.01)


def serpent_coils(sk, x0, x1, horizon_y, n=3, height=120.0, thick=46.0, s=1.0, phase=0.0, sil=True, layer=None,
                  far=0.0, seed=4):
    """shot 072 / 088: the serpent's coils showing above the sea's rim between x0 and x1 at horizon_y: n humps (the
    first big and near, the others smaller and farther when far > 0), each a silhouette of solid ink with a few
    pale scale strokes cut through it and wake strokes where it enters the water. phase (0..1) slides the humps
    along (call per frame for the undulation). Returns the list of hump tops."""
    base = sk.layer if layer is None else layer
    rng = np.random.default_rng(seed)
    tops = []
    span = (x1 - x0) / n
    for k in range(n):
        sc = (1.0 - far * k / max(1, n - 1) * 0.6) * s
        c = x0 + span * (k + 0.5) + span * 0.25 * math.sin(TAU * (phase + k * 0.37))
        hw = span * 0.24 * (0.8 + 0.4 * rng.uniform()) * (sc / s)
        hh = height * sc * (0.75 + 0.25 * math.cos(TAU * (phase + k * 0.21)))
        th = thick * sc
        t = np.linspace(0, 1, 40)
        ang_ = np.pi * t
        sp = np.stack([c - hw * np.cos(ang_) * (1 + 0.2 * np.sin(ang_)),
                       horizon_y + th * 0.6 - (hh + th * 0.6) * np.sin(ang_) ** 1.1], 1)
        sp[:, 0] += hw * 0.12 * np.sin(np.pi * t) * (1 if k % 2 else -1)
        G = serpent_body(sp, [th * 1.05, th, th * 0.95, th], lo=0, detail=1, seed=seed + k, belly=False,
                         cap_tail=False)
        if sil:
            G = silhouette(G, 'ink', scales=True)
        H = BFig()
        for p in G.parts:
            P = p['P']
            if p['k'] in ('s', 'r'):
                for Q in clip_below(P, horizon_y):
                    H.parts.append(dict(p, P=Q))
            else:
                Q = clip_poly_below(P, horizon_y)
                if Q is not None:
                    H.parts.append(dict(p, P=Q))
        sk.on(base + 10 * k)
        put(sk, H, 0, 0, 1.0, 1, lw=s ** 0.6 if sc > 0.5 else sc)
        # the sea parting at both ends of the hump
        for e in (c - hw, c + hw):
            for j in range(3):
                L = (30 + 18 * j) * sc
                yy = horizon_y + (3 + 5 * j) * sc
                sk.add(seg((e - L * 0.5, yy), (e + L * 0.5, yy), 6), w=1.6 * sc ** 0.5, a=0.75 - 0.15 * j)
        tops.append((c, horizon_y - hh - th * 0.5))
    sk.on(base)
    return tops


def serpent_swim(u, x0, x1, horizon_y, n=3, speed=0.06, layer=50, **kw):
    """the coils as dynamic items at time u: the humps slide and swell (speed = cycles per second)"""
    sk = Sketch(5)
    sk.on(layer)
    sk.at(-100)
    serpent_coils(sk, x0, x1, horizon_y, n, phase=u * speed, layer=layer, **kw)
    return at_time(sk.items, 1e9)


def snake_hanging(drop=0.0, mouth=0.25, sway=0.0, col=(118, 108, 92), detail=1):
    """the small snake hung over the bound figure (shots 051-053, the Gosforth panel): its body coils round a spur
    of rock at the local origin, then hangs down in an S, head pointing down. drop 0..1: a drop swells at the fang
    (at 1 it is full and about to fall: the caller drops it). sway (-1..1) swings the hanging body. About 230 px
    long at s=1. Anchors: fang (where the drop hangs), drop (centre of the drop), head, spur."""
    F = BFig()
    # the coil round the spur: two turns seen as overlapping loops
    loop = np.array([(26 * math.cos(t) + 2.5 * t, 11 * math.sin(t) - 4) for t in np.linspace(-0.6, 1.5 * TAU + 1.6, 44)])
    hang = _sm((loop[-1][0], loop[-1][1]), (loop[-1][0] + 10 + 8 * sway, 40), (loop[-1][0] - 18 + 20 * sway, 100),
               (loop[-1][0] + 12 + 26 * sway, 160), (loop[-1][0] + 4 + 30 * sway, 196))
    sp = np.vstack([loop, hang[1:]])
    widths = [6, 12, 14, 15, 15, 15, 14, 13, 12, 11]
    serpent_body(sp, widths, lo=0, col=col, detail=detail, seed=8, belly=False, F=F)
    end = sp[-1]
    tg = sp[-1] - sp[-4]
    ang = math.atan2(tg[1], tg[0])

    def H(P):
        return rot(np.asarray(P, float) * 0.42, (0, 0), ang) + end + rot([(-5, 0)], (0, 0), ang)[0]
    A = _serpent_head(F, H, mouth, 1, col, 1.0, lw=1.8, detail=detail)
    fang = np.array(A['fang'])
    if drop > 0.02:
        r = 3.0 + 6.0 * drop
        dp = np.array([(0, 0), (r * 0.6, r * 0.9), (r, r * 1.9), (0, r * 2.7), (-r, r * 1.9), (-r * 0.6, r * 0.9)])
        D = _sm(*[tuple(q) for q in dp], (0, 0)) + fang
        F.occ(D, g='head', lo=3)
        F.s(D, w=1.2, g='head', lo=3)
        F.wash(D, STONE, 0.35, g='head', lo=3)
        F.anchors['drop'] = tuple(fang + [0, r * 1.7])
    F.anchors.update(A)
    F.anchors['spur'] = (0.0, 0.0)
    return F


def serpent_knot(w=300.0, h=180.0, thick=26.0, col=STONE, detail=1):
    """a knotted serpent (the Kirk Andreas slab, face B; a carved-stone treatment: use silhouette or a relief
    wash): a figure-eight body crossing itself, head at the right end. Returns a BFig, origin at the knot's
    centre."""
    F = BFig()
    t = np.linspace(0.15, TAU + 0.9, 160)
    sp = np.stack([w / 2 * np.sin(t), h / 2 * np.sin(2 * t) * 0.9], 1)
    serpent_body(sp[:90], [thick * 0.4, thick, thick, thick], lo=0, col=col, detail=detail, seed=12, belly=False, F=F)
    serpent_body(sp[86:], [thick, thick, thick, thick * 0.9], lo=2, col=col, detail=detail, seed=13, belly=False,
                 cap_tail=False, F=F)
    end = sp[-1]
    tg = sp[-1] - sp[-4]
    ang = math.atan2(tg[1], tg[0])
    H = lambda P: rot(np.asarray(P, float) * 0.5, (0, 0), ang) + end
    _serpent_head(F, H, 0.0, 3, col, 1.0, detail=detail)
    return F


# ======================================================================= THE SHIP: a clinker-built longship
SHIPW = (140, 108, 76)       # tarred oak
SHIPD = (84, 70, 60)         # Naglfar's dark hull


def _hull_pt(t, v, side, L, B, D):
    """3D point on the hull: t -1 (stern) .. +1 (bow), v 0 (keel) .. 1 (gunwale), side +1 near / -1 far.
    Returns (x, y, z): x along the ship, y down (screen), z toward the viewer."""
    at = abs(t)
    sheer = -(D + 0.55 * D * at ** 3.0)                     # the gunwale sweeps up to both ends
    keel = -(0.95 * D * max(0.0, at - 0.55) ** 2 / 0.2025)   # the keel rises into the stems
    b = B * max(0.0, 1 - at ** 2.4) ** 0.75
    x = L * 0.5 * t * 0.9
    y = keel + (sheer - keel) * v
    z = side * b * math.sin(v * math.pi / 2) ** 0.7
    return np.array([x, y, z])


def _proj(P, yaw, pitch):
    """3D (x, y, z) -> screen (X, Y): turn the ship by yaw about the vertical (bow toward the viewer for yaw > 0),
    then look down on it by pitch"""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    xr = x * math.cos(yaw) - z * math.sin(yaw)
    zr = x * math.sin(yaw) + z * math.cos(yaw)
    Y = y * math.cos(pitch) + zr * math.sin(pitch)
    return np.stack([xr, Y], -1), zr


def _stem(L, D, bow, n=30):
    """the stem (bow) or stern post: rising from the keel's end through the gunwale's end in a sweep and curling
    back over at the top (3D, z=0)"""
    sg = 1 if bow else -1
    pts = [(0.36, -0.3), (0.42, -0.85), (0.455, -1.5), (0.49, -2.05), (0.515, -2.45), (0.505, -2.68), (0.48, -2.62),
           (0.478, -2.48)]
    P = _sm(*[(x * L * sg, y * D) for x, y in pts])
    return np.stack([P[:, 0], P[:, 1], np.zeros(len(P))], 1)


def longship(view='side', kind='plain', L=640.0, B=70.0, D=78.0, oars=False, mast=False, shields=False, tone=1.0,
             detail=1, nstrakes=8, yaw=None, pitch=None, steering=True):
    """THE LONGSHIP, clinker-built (overlapping strakes running into high stem and stern posts that curl over),
    drawn from a 3D hull so both views agree. view: side (bow to +x) | three_quarter (bow toward the viewer, the
    deck and the thwarts seen from above). kind: plain | funeral (Balder's: no mast, a pyre amidships: add it with
    pyre() at anchor pyre_top) | naglfar (dark hull, every strake a row of overlapping pale crescents: nail
    parings). The steering oar hangs on the near (starboard) quarter. Local origin: midships at the waterline-ish
    (keel bottom at y=0 midships). Anchors: helm (deck point where a steersman stands), tiller, pyre_top (deck
    midships), bow, stern, deck (a list of crew points along the deck), mast."""
    F = BFig()
    if yaw is None:
        yaw = 0.0 if view == 'side' else 0.55
    if pitch is None:
        pitch = 0.0 if view == 'side' else 0.42
    tq = view != 'side'
    hull_col = SHIPD if kind == 'naglfar' else SHIPW
    lw = 2.6
    ts = np.linspace(-1, 1, 90)
    proj = lambda P: _proj(np.asarray(P, float), yaw, pitch)[0]

    def curve(v, side):
        return np.array([_hull_pt(t, v, side, L, B, D) for t in ts])
    gun_n = curve(1.0, 1)
    gun_f = curve(1.0, -1)
    keel = curve(0.0, 1)
    stem_b = _stem(L, D, True)
    stem_s = _stem(L, D, False)
    # the near hull's outline on screen: gunwale over the top, the lowest point of each section underneath
    vs = np.linspace(0, 1, 14)
    low = []
    for t in ts:
        Ps = proj(np.array([_hull_pt(t, v, 1, L, B, D) for v in vs]))
        low.append(Ps[np.argmax(Ps[:, 1])])
    low = np.array(low)
    G = proj(gun_n)
    hull = np.vstack([G, proj(stem_b[3:])[::-1] if False else G[-1:], low[::-1]])
    # ---- the far side and the inside (three-quarter only): far gunwale, inner planking, thwarts, deck
    if tq:
        Gf = proj(gun_f)
        inner = np.vstack([G, Gf[::-1]])
        F.occ(inner, g='body', lo=0)
        F.wash(inner, hull_col, 0.5 * tone, g='body', lo=0)
        F.wash(inner, DARK, 0.25, g='body', lo=0)
        F.s(Gf, w=lw, g='body', lo=0)
        for k in range(1, nstrakes):
            v = k / nstrakes
            F.s(proj(curve(v, -1))[8:-8], w=1.0, a=0.4, g='body', lo=0)
        # the floor along the keel and the thwarts (cross-beams) from side to side
        F.s(proj(curve(0.18, 1))[10:-10] * 0.5 + proj(curve(0.18, -1))[10:-10] * 0.5, w=1.2, a=0.5, g='body', lo=0)
        for t in np.linspace(-0.62, 0.62, 9):
            a_ = proj(_hull_pt(t, 0.72, 1, L, B, D))
            b_ = proj(_hull_pt(t, 0.72, -1, L, B, D))
            n_ = np.array([0, 4.0])
            beam = np.array([a_, b_, b_ + n_, a_ + n_])
            F.occ(beam, g='body', lo=1)
            F.s(np.vstack([beam, beam[:1]]), w=1.2, g='body', lo=1)
            F.wash(beam, hull_col, 0.6, g='body', lo=1)
    # ---- the near hull
    F.occ(hull, g='body', lo=2)
    F.wash(hull, hull_col, 0.55 * tone, g='body', lo=2)
    F.s(G, w=lw, g='body', lo=2)
    F.s(low, w=lw, g='body', lo=2)
    if kind == 'naglfar':
        _naglfar_strakes(F, ts, L, B, D, proj, nstrakes, tone)
    else:
        for k in range(1, nstrakes):
            v = k / nstrakes
            C = proj(curve(v, 1))
            F.s(C, w=1.3, a=0.8, g='body', lo=2)
            if detail:
                F.s(C + np.array([0, 2.4]), w=0.8, a=0.3, g='body', lo=2)       # the lap's shadow
        if detail:
            # rivet heads along the strakes, the wash darker below the waterline
            for k in range(1, nstrakes, 2):
                C = proj(curve(k / nstrakes, 1))
                for i in range(6, len(C) - 6, 5):
                    F.ink(ellpoly(C[i][0], C[i][1] + 1.2, 0.9, 0.9, 5), g='body', lo=2, a=0.6)
            wl = proj(curve(0.3, 1))
            F.wash(np.vstack([wl, low[::-1]]), DARK, 0.3 * tone, g='body', lo=2)
    # stems: the posts with their curl
    for st in (stem_b, stem_s):
        S = proj(st)
        Sp = S[::3]
        A, Bb, O = _limb_outline([tuple(q) for q in Sp], list(np.linspace(22, 6, len(Sp)) * D / 78.0), step=2.0)
        F.occ(O, g='body', lo=3)
        F.wash(O, hull_col, 0.65 * tone, g='body', lo=3)
        F.s(A, w=2.2, g='body', lo=3)
        F.s(Bb, w=2.2, g='body', lo=3)
    # oar ports along the top strake, shields on the rail, a mast
    if oars and detail:
        C = proj(curve(0.9, 1))
        for i in range(14, len(C) - 14, 6):
            F.s(ell(C[i][0], C[i][1], 2.4, 2.0), w=1.0, a=0.8, g='body', lo=2)
    if shields:
        for i in range(16, len(G) - 16, 6):
            c = G[i] + np.array([0, 4])
            F.occ(ellpoly(c[0], c[1], 9, 9, 16), g='body', lo=3)
            F.s(ell(c[0], c[1], 9, 9), w=1.4, g='body', lo=3)
            F.ink(ellpoly(c[0], c[1], 2, 2, 6), g='body', lo=3, a=0.9)
            F.wash(ellpoly(c[0], c[1], 9, 9, 16), OCHRE if i % 12 else UMBERW, 0.45, g='body', lo=3)
    mast_top = None
    if mast:
        m0 = proj(_hull_pt(0.05, 0.2, 0, L, B, D) * np.array([1, 1, 0]))
        mast_top = m0 + np.array([0, -3.2 * D])
        F.s(seg(m0, mast_top, 20), w=3.0, g='body', lo=1)
        ya = np.array([math.cos(yaw), math.sin(yaw) * math.sin(pitch)]) * L * 0.2
        y0_, y1_ = mast_top + [0, 10] - ya, mast_top + [0, 10] + ya
        F.s(seg(y0_, y1_, 20), w=2.4, g='body', lo=1)
        # the sail furled on the yard: a lumpy roll
        roll = np.vstack([_sm(tuple(y0_ + [4, -2]), tuple((y0_ + y1_) / 2 + [0, -5]), tuple(y1_ + [-4, -2])),
                          _sm(tuple(y1_ + [-4, 7]), tuple((y0_ + y1_) / 2 + [0, 12]), tuple(y0_ + [4, 7]))])
        F.occ(roll, g='body', lo=1)
        F.s(np.vstack([roll, roll[:1]]), w=1.6, g='body', lo=1)
        F.wash(roll, LINEN, 0.6, g='body', lo=1)
        for fr in (0.25, 0.5, 0.75):
            q = y0_ + (y1_ - y0_) * fr
            F.s(seg(q + [0, -3], q + [3, 9], 3), w=1.0, a=0.6, g='body', lo=1)
    # the steering oar on the near quarter, near the stern
    helm = proj(_hull_pt(-0.72, 1.0, 0.2, L, B, D))
    if steering:
        piv = proj(_hull_pt(-0.82, 0.85, 1.1, L, B, D))
        blade_top = piv + np.array([-0.02 * L, 0.6 * D])
        blade_bot = piv + np.array([-0.06 * L, 1.35 * D])
        shaft = np.vstack([seg(piv + [0.01 * L, -0.35 * D], blade_top, 10)])
        F.s(shaft, w=3.0, g='body', lo=4)
        bl = np.array([blade_top + [-6, 0], blade_top + [8, 0], blade_bot + [10, 0], blade_bot + [-14, -4]])
        F.occ(bl, g='body', lo=4)
        F.s(np.vstack([bl, bl[:1]]), w=1.8, g='body', lo=4)
        F.wash(bl, hull_col, 0.6, g='body', lo=4)
        tiller = piv + np.array([0.01 * L, -0.35 * D])
        tend = tiller + np.array([0.045 * L, 0.12 * D])
        F.s(_sm(tuple(tiller), tuple((tiller + tend) / 2 + [0, -2]), tuple(tend)), w=2.4, g='body', lo=4)
        F.anchors['tiller'] = tuple(tend)
    F.anchors['helm'] = tuple(helm)
    F.anchors['pyre_top'] = tuple(proj(_hull_pt(0.0, 0.75, 0, L, B, D) * np.array([1, 1, 0])))
    F.anchors['bow'] = tuple(proj(stem_b[-4]))
    F.anchors['stern'] = tuple(proj(stem_s[-4]))
    F.anchors['deck'] = [tuple(proj(_hull_pt(t, 0.8, 0, L, B, D) * np.array([1, 1, 0]))) for t in
                         np.linspace(-0.6, 0.6, 9)]
    F.anchors['waterline'] = tuple(proj(_hull_pt(0, 0.3, 1, L, B, D)))
    if mast_top is not None:
        F.anchors['mast'] = tuple(mast_top)
    return F


def _crescent(c, ang, r, th=0.38):
    """a nail-paring crescent centred at c, its back turned by ang, radius r"""
    outer = arc(0, 0, r, r * 0.7, 200, 340, 12)
    inner = arc(0, r * 0.7 * th, r * 0.82, r * 0.7 * (1 - th) * 0.9, 340, 200, 12)
    P = np.vstack([outer, inner])
    return rot(P, (0, 0), ang) + np.asarray(c, float)


def _naglfar_strakes(F, ts, L, B, D, proj, nstrakes, tone):
    """Naglfar: each strake is a row of overlapping pale crescents (nail parings), drawn tip to tip"""
    rng = np.random.default_rng(13)
    F.wash(np.vstack([proj([_hull_pt(t, 1.0, 1, L, B, D) for t in ts]),
                      proj([_hull_pt(t, 0.0, 1, L, B, D) for t in ts])[::-1]]), DARK, 0.45 * tone, g='body', lo=2)
    for k in range(nstrakes):
        v = (k + 0.55) / nstrakes
        C = proj(np.array([_hull_pt(t, v, 1, L, B, D) for t in np.linspace(-0.92, 0.92, 160)]))
        C = _resample(C, 1.0)
        dd = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))])
        r = 0.42 * D / nstrakes * 2.2
        pos = r * 0.5
        while pos < dd[-1] - r * 0.5:
            i = int(np.searchsorted(dd, pos))
            i = min(i, len(C) - 2)
            tg = C[i + 1] - C[i]
            ang = math.atan2(tg[1], tg[0]) + rng.normal(0, 0.12)
            P = _crescent(C[i] + rng.normal(0, 0.6, 2), ang, r * rng.uniform(0.85, 1.1), th=0.22)
            F.occ(P, g='body', lo=2 + (1 if rng.uniform() < 0.5 else 0))
            F.wash(P, CREAMW, 0.5, g='body', lo=3)
            F.wash(P, HIC, 0.45, g='body', lo=3)
            F.s(np.vstack([P, P[:1]]), w=0.8, a=0.7, g='body', lo=3)
            pos += r * rng.uniform(1.0, 1.35)
        F.s(proj(np.array([_hull_pt(t, k / nstrakes, 1, L, B, D) for t in ts])), w=1.1, a=0.7, g='body', lo=3)


def rollers(sk, x0, x1, y, n=7, r=13.0, s=1.0):
    """log rollers laid across the beach under a ship's keel (end-on: rings with the grain), from x0 to x1 with
    their tops at y"""
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        c = (x, y + r * s)
        P = ellpoly(c[0], c[1], r * s, r * s, 18)
        sk.occ(P)
        sk.add(np.vstack([P, P[:1]]), w=2.0)
        sk.wash(P, WOOD, 0.55)
        sk.add(ell(c[0], c[1], r * s * 0.55, r * s * 0.5), w=0.9, a=0.5)
        sk.add(seg((c[0] - r * s * 1.4, y + 2 * r * s), (c[0] + r * s * 1.4, y + 2 * r * s), 4), w=1.2, a=0.5)


def pyre(sk, x, y, w=220.0, h=110.0, s=1.0, rows=6, seed=3, layer=None):
    """a pyre of cut logs stacked crosswise (alternate rows: log ends seen as rings, then logs lying lengthwise),
    base centred at (x, y). Returns the top centre (where the bier lies)."""
    rng = np.random.default_rng(seed)
    base = sk.layer if layer is None else layer
    W_, H_ = w * s, h * s
    rh = H_ / rows
    for r in range(rows):
        sk.on(base + r)
        yy = y - rh * (r + 0.5)
        ww = W_ * (1 - 0.06 * r)
        if r % 2 == 0:
            n = max(3, int(ww / (rh * 1.05)))
            for i in range(n):
                cx = x - ww / 2 + ww * (i + 0.5) / n + rng.normal(0, 1.2)
                rr = rh * 0.5 * rng.uniform(0.88, 1.0)
                P = ellpoly(cx, yy, rr, rr, 14)
                sk.occ(P)
                sk.add(np.vstack([P, P[:1]]), w=1.6)
                sk.wash(P, WOOD, 0.5)
                sk.add(ell(cx, yy, rr * 0.45, rr * 0.45), w=0.8, a=0.45)
        else:
            for j in range(2):
                y0 = yy - rh * 0.5 + j * rh * 0.5
                P = np.array([(x - ww / 2, y0), (x + ww / 2, y0), (x + ww / 2, y0 + rh * 0.48), (x - ww / 2, y0 + rh * 0.48)])
                P = P + rng.normal(0, 0.8, P.shape)
                sk.occ(P)
                sk.add(np.vstack([P, P[:1]]), w=1.6)
                sk.wash(P, WOOD, 0.55)
                sk.add(seg((x - ww / 2 + 8, y0 + rh * 0.24), (x + ww / 2 - 30, y0 + rh * 0.24 + rng.normal(0, 1)), 8),
                       w=0.8, a=0.35)
    sk.on(base)
    return (x, y - H_)


def pyre_fire(u, x, y, w=220.0, h=180.0, s=1.0, layer=60, light=0.85, seed=2, n=9):
    """the pyre burning, as dynamic items at time u: ochre and umber-orange washes, tongues of flame drawn with a
    loose ink stroke up one side (an illustrator's flame, not an outline), sparks, and a GLOW that lifts the night.
    (x, y) = the centre of the fire's base (the pyre top). NEVER accent ink: fire is ochre / umber in this film."""
    out = []
    rng = np.random.default_rng(seed)
    W_, H_ = w * s, h * s
    out.append(('w', ellpoly(x, y - H_ * 0.45, W_ * 1.15, H_ * 1.05, 28), GLOW, light, layer))
    out.append(('w', ellpoly(x, y - H_ * 0.32, W_ * 0.6, H_ * 0.48, 24), FIRE, 0.38, layer))
    out.append(('w', ellpoly(x, y - H_ * 0.18, W_ * 0.4, H_ * 0.26, 20), EMBER, 0.35, layer))
    for k in range(n):
        c = (k - (n - 1) / 2) / max(1, (n - 1) / 2)
        hk = rng.uniform(0.55, 1.0)
        hh = H_ * hk * (0.6 + 0.4 * (1 - abs(c)) ** 1.1) * (0.85 + 0.15 * math.sin(u * 5.1 + k * 1.7))
        ww = W_ * rng.uniform(0.07, 0.11) * (1 - 0.35 * abs(c))
        bx = x + c * W_ * 0.42 + rng.normal(0, W_ * 0.02)
        P = _flame_tongue(u, bx, y, hh, ww, seed * 7 + k)
        out.append(('w', P, FIRE, 0.5, layer + 1))
        out.append(('w', P[: len(P) // 2], EMBER, 0.22, layer + 1))
        side = P[: len(P) // 2] if k % 2 else P[len(P) // 2:][::-1]
        out.append(('s', side[2:], 1.4 * max(0.6, s ** 0.5), 0.75, layer + 1))
        if k % 2 == 0:
            Q = _flame_tongue(u, bx, y + 3, hh * 0.42, ww * 0.42, seed * 7 + k + 30)
            out.append(('w', Q, (248, 224, 170), 0.7, layer + 2))
    for i in range(16):
        ph = (rng.uniform() + u * 0.35) % 1.0
        px = x + rng.normal(0, W_ * 0.25) + 18 * s * math.sin(u * 2 + i)
        py = y - H_ * (0.6 + 1.2 * ph)
        out.append(('s', seg((px, py), (px + 2, py - 6 * s), 2), 1.2, 0.8 * (1 - ph), layer + 2))
    return out


def _flame_tongue(u, x, y, h, w, seed):
    ph = seed * 1.7
    t = np.linspace(0, 1, 22)
    sway = (math.sin(u * 7.3 + ph) * 0.18 + math.sin(u * 13.1 + ph * 2) * 0.08) * h
    hh = h * (1 + 0.12 * math.sin(u * 9.7 + ph))
    wid = w * (1 - t) ** 0.85 * (0.75 + 0.6 * np.sin(np.pi * np.minimum(1, t * 1.6)))
    cx = x + sway * t ** 1.8 + 0.12 * h * math.sin(seed) * t ** 2.5
    cy = y - hh * t
    return np.vstack([np.stack([cx - wid, cy], 1), np.stack([cx + wid, cy], 1)[::-1]])


# ======================================================================= YGGDRASIL: the ash, set-sized
BARK = (150, 126, 100)


def _scallop(c, rx, ry, rng, n=None, depth=0.16):
    """a loose scalloped outline (a mass of leaves) round c: bumps of varying size"""
    n = n or max(9, int((rx + ry) / 9))
    ang = np.sort(rng.uniform(0, TAU, n))
    pts = []
    for i in range(n):
        a0, a1 = ang[i], ang[(i + 1) % n] + (TAU if i == n - 1 else 0)
        am = (a0 + a1) / 2
        rr = 1 + depth * rng.uniform(0.4, 1.0)
        for t in np.linspace(0, 1, 5)[:-1]:
            a = a0 + (a1 - a0) * t
            bump = 1 + (rr - 1) * math.sin(math.pi * t)
            pts.append((c[0] + rx * math.cos(a) * bump, c[1] + ry * math.sin(a) * bump))
    P = np.array(pts)
    return np.vstack([P, P[:1]])


def _tree_struct(seed, H, W, levels=4):
    """the branch skeleton of a great ash: four main limbs leaving the top of the trunk at different points, each
    dividing in two with children turned outward so limbs rarely cross. -> (segments (p0, mid, p1, width, level,
    limb index), tip points, fork)"""
    rng = np.random.default_rng(seed)
    segs = []
    tips = []
    tw = H * 0.1
    fork = np.array([0.0, -H * 0.4])

    def grow(p, ang, L, w, lev, limb):
        q = p + np.array([math.sin(ang), -math.cos(ang)]) * L
        bend = rng.uniform(-0.1, 0.1) - 0.06 * math.copysign(1, ang)
        mid = (p + q) / 2 + np.array([math.cos(ang), math.sin(ang)]) * L * bend
        segs.append((p, mid, q, w, lev, limb))
        if lev >= levels:
            tips.append(q)
            return
        sp = 0.42 - 0.05 * lev
        out = 0.12 * math.copysign(1, ang) if abs(ang) > 0.1 else 0.0
        for sg in (-1, 1):
            a = ang + sg * sp + out + rng.normal(0, 0.06)
            a = max(-1.45, min(1.45, a))
            grow(q, a, L * rng.uniform(0.62, 0.74), w * 0.64, lev + 1, limb)
    for i, (dx, a, L, w) in enumerate(((-0.6, -0.95, 0.24, 0.62), (-0.2, -0.3, 0.27, 0.72), (0.25, 0.28, 0.27, 0.7),
                                       (0.62, 0.92, 0.23, 0.6))):
        grow(np.array([dx * tw, -H * 0.37]), a + rng.normal(0, 0.04), H * L, tw * w * 1.1, 1, i)
    return segs, tips, fork


def _shiver(P, amp, u, H):
    if amp <= 0:
        return P
    P = np.asarray(P, float)
    k = np.clip(-P[..., 1] / H, 0, 1.2) ** 2
    dx = amp * k * np.sin(u * 23.0 + P[..., 0] * 0.013 + P[..., 1] * 0.009)
    dy = amp * 0.5 * k * np.cos(u * 19.0 + P[..., 0] * 0.011)
    return P + np.stack([dx, dy], -1)


def _pinnate(b, d, L, n, droop, rng, lw_frac=0.3, wid=0.09):
    """one ash leaf (pinnate): a rachis from b along unit direction d, curving down by droop (radians over its
    length), with n pairs of narrow leaflets and a terminal one. Returns (outline polygon of the whole leaf, rachis)"""
    m = 26
    ts = np.linspace(0, 1, m)
    ang0 = math.atan2(d[1], d[0])
    sgn = 1.0 if d[0] >= 0 else -1.0
    angs = ang0 + sgn * droop * ts ** 1.6
    steps = np.stack([np.cos(angs), np.sin(angs)], 1) * (L / (m - 1))
    R_ = b + np.vstack([[0, 0], np.cumsum(steps[:-1], 0)])

    def at(t):
        i = min(m - 2, int(t * (m - 1)))
        f = t * (m - 1) - i
        p = R_[i] * (1 - f) + R_[i + 1] * f
        q = R_[i + 1] - R_[i]
        q = q / (np.hypot(*q) + 1e-9)
        return p, q
    ll = L * lw_frac
    ww = L * wid
    sides = {1: [], -1: []}
    for sg in (1, -1):
        for k in range(n):
            t = 0.22 + 0.7 * k / max(1, n - 1) * (1 - 0.12) + rng.uniform(-0.02, 0.02)
            p, q = at(min(0.96, t))
            nr = np.array([-q[1], q[0]]) * sg
            a = 0.95 + rng.uniform(-0.12, 0.12)
            dd = q * math.cos(a) + nr * math.sin(a)
            dn = np.array([-dd[1], dd[0]])
            l_ = ll * (0.8 + 0.25 * math.sin(math.pi * (k + 1) / (n + 1))) * rng.uniform(0.9, 1.08)
            tip = p + dd * l_
            sides[sg].append([p - q * ww * 0.25, p + dd * l_ * 0.45 - dn * ww * 0.5 * sg, tip,
                              p + dd * l_ * 0.5 + dn * ww * 0.5 * sg, p + q * ww * 0.45])
    pe, qe = at(1.0)
    ne = np.array([-qe[1], qe[0]])
    term = [pe - qe * ww * 0.2 + ne * ww * 0.3, pe + qe * ll * 0.45 + ne * ww * 0.5, pe + qe * ll * 0.95,
            pe + qe * ll * 0.45 - ne * ww * 0.5, pe - qe * ww * 0.2 - ne * ww * 0.3]
    out = [R_[0]]
    for lf in sides[1]:
        out += lf
    out += term
    for lf in sides[-1][::-1]:
        out += lf[::-1]
    out.append(R_[0])
    return np.array(out), R_


def yggdrasil(green=False, worlds=False, shiver=0.0, u=0.0, H=1000.0, seed=21, detail=1, falling=0, roots=True,
              well_seat=True):
    """YGGDRASIL, THE ASH, as a BFig (origin at the foot of the trunk on the ground; the whole tree, crown included,
    stands within ~0.96H above the ground and ~1.0H wide, so it frames whole at s 0.86 in 1080 with the base at
    y ~944: set_tree('whole')). A tall, straight, grey ash trunk (diamond-ridged bark) carrying ascending, upswept
    branches in an open dome; the foliage is the ash's pinnate leaves, hanging in sprays at the branch ends over a
    light leaf haze (no round oak masses). Three great roots: one right to Mimir's well (a stone-ringed pool at
    its end), one left toward Hel, one forward to Heimdall's seat (a stone seat beside it) (well_seat=False leaves
    the well and seat out). worlds=True: small worlds among the branches (a disc of land with hills and a hall on
    four branch forks). shiver (px) with time u: the drawing trembles, more toward the top (shot 083); `falling`
    leaflets drift down. green=True: the green variant (p60 on): GREENW leaf washes and a few leaves in accent ink;
    otherwise the leaves are olive-grey, never green.
    Anchors: crown, trunk_top, root_well, root_seat, root_far, worlds (list), well, seat, bbox (x0, y0, x1, y1)."""
    F = BFig()
    rng = np.random.default_rng(seed)
    S = lambda P: _shiver(P, shiver, u, H)
    lw = 4.2
    leafc = GREENW if green else OLIVE
    tw = H * 0.072                     # trunk half-width at breast height
    top_y = -H * 0.81                  # the leader's top
    # ---------------- skeleton: a straight leader; branches in near-opposite pairs, ascending and upswept
    branches = []                      # (pts (4,), widths (4,), level, lo)
    tips = []                          # (point, outward direction)
    forks = []

    def bend_pts(p, ang, L, up):
        """a branch from p leaving at ang (from vertical, + right), curving upward by `up` toward its tip"""
        pts = [p]
        a = ang
        for k in range(3):
            a = a - math.copysign(up, ang) / 3
            pts.append(pts[-1] + np.array([math.sin(a), -math.cos(a)]) * L / 3)
        return [np.asarray(q, float) for q in pts]
    lev1 = ((0.5, 1.08, 0.4, 0.66), (0.53, -1.1, 0.39, 0.64), (0.6, 0.9, 0.34, 0.56), (0.63, -0.94, 0.33, 0.54),
            (0.69, 0.72, 0.27, 0.46), (0.71, -0.76, 0.26, 0.44), (0.75, 0.52, 0.17, 0.34), (0.77, -0.56, 0.16, 0.32))
    for i, (hf, ang, Lf, wf) in enumerate(lev1):
        p = np.array([0.0, -H * hf])           # rooted on the leader's axis, drawn behind it: a clean junction
        pts = bend_pts(p, ang + rng.normal(0, 0.04), H * Lf, 0.55)
        w0 = tw * wf
        branches.append((pts, [w0 * 1.25, w0, w0 * 0.72, w0 * 0.42], 1, -3 + (i % 2)))
        for fr in (0.45, 0.72):
            k_ = fr * 3
            ia = min(2, int(k_))
            q0 = pts[ia] + (pts[ia + 1] - pts[ia]) * (k_ - ia)
            tips.append((q0 + np.array([0.0, w0 * 0.3]), np.array([math.copysign(0.5, ang), 0.85])))
        forks.append(pts[1])
        # secondary branches from the upper side, upswept; and the end sprig
        for j, (fr, da, L2) in enumerate(((0.38, -0.5, 0.42), (0.66, 0.05, 0.36), (0.9, 0.45, 0.26))):
            k_ = fr * 3
            ia = min(2, int(k_))
            q0 = pts[ia] + (pts[ia + 1] - pts[ia]) * (k_ - ia)
            a2 = ang * (0.55 + 0.25 * j) + math.copysign(da, ang) + rng.normal(0, 0.06)
            p2 = bend_pts(q0, a2, H * Lf * L2, 0.4)
            branches.append((p2, [w0 * 0.42, w0 * 0.32, w0 * 0.22, w0 * 0.1], 2, -4))
            d_ = p2[-1] - p2[-2]
            tips.append((p2[-1], d_ / (np.hypot(*d_) + 1e-9)))
        d_ = pts[-1] - pts[-2]
        tips.append((pts[-1], d_ / (np.hypot(*d_) + 1e-9)))
    lead = [np.array([0.0, -H * 0.5]), np.array([tw * 0.04, -H * 0.62]), np.array([-tw * 0.04, -H * 0.74]),
            np.array([0.0, top_y])]
    branches.append((lead, [tw * 1.24, tw * 0.9, tw * 0.55, tw * 0.12], 0, -1))
    tips.append((lead[-1], np.array([0.0, -1.0])))
    for a_ in (-0.35, 0.35):
        p2 = bend_pts(lead[2], a_, H * 0.1, 0.2)
        branches.append((p2, [tw * 0.18, tw * 0.13, tw * 0.09, tw * 0.04], 2, -4))
        tips.append((p2[-1], (p2[-1] - p2[-2]) / (np.hypot(*(p2[-1] - p2[-2])) + 1e-9)))
    # the crown kept within the frame: everything above the trunk's top pressed down (the dome lower and broader)
    def comp(p):
        p = np.asarray(p, float)
        return np.array([p[0] * 1.14, p[1] if p[1] > -H * 0.5 else -H * 0.5 + (p[1] + H * 0.5) * 0.8]) \
            if p[1] < -H * 0.5 else p
    branches = [([comp(q) for q in pts], wd, lev, lo) for (pts, wd, lev, lo) in branches]
    tips = [(comp(p), d) for (p, d) in tips]
    # ---------------- the leaf haze behind (soft, wavy-edged washes: the crown's body, no outline)
    for (c, rx, ry, a) in (((0, -H * 0.7), H * 0.46, H * 0.18, 0.16), ((-H * 0.26, -H * 0.66), H * 0.2, H * 0.12, 0.14),
                           ((H * 0.26, -H * 0.67), H * 0.2, H * 0.12, 0.14), ((0, -H * 0.84), H * 0.2, H * 0.08, 0.14)):
        P = S(_scallop(np.array(c), rx, ry, rng, n=26, depth=0.08))
        F.wash(P, leafc, a * (1.6 if green else 1.0), g='body', lo=-6)
    # ---------------- limbs: paper, bark wash, both sides inked (the main limbs over the leader where they cross)
    for pts, wd, lev, lo in branches:
        A, Bb, O = _limb_outline([tuple(q) for q in pts], wd, step=3.0)
        A, Bb, O = S(A), S(Bb), S(O)
        F.occ(O, g='body', lo=lo)
        F.wash(O, BARK, 0.5, g='body', lo=lo)
        ww = lw * (0.85 if lev <= 1 else 0.55)
        F.s(A, w=ww, g='body', lo=lo)
        F.s(Bb, w=ww, g='body', lo=lo)
        F.wash(np.vstack([Bb, (Bb * 0.62 + A * 0.38)[::-1]]), DARK, 0.2, g='body', lo=lo)
        if detail and lev <= 1:
            mid = S(np.array([q * 0.5 + r_ * 0.5 for q, r_ in zip(A[::6], Bb[::6])]))
            if len(mid) > 3:
                F.s(mid[1:-1], w=0.9, a=0.35, g='body', lo=lo)
    # ---------------- the trunk: tall and straight, flaring into the roots, grey ash bark in diamond ridges
    left = _sm((-tw * 2.3, 0.0), (-tw * 1.35, -H * 0.045), (-tw * 1.04, -H * 0.12), (-tw * 0.92, -H * 0.3),
               (-tw * 0.7, -H * 0.46), (-tw * 0.62, -H * 0.505))
    right = _sm((tw * 0.62, -H * 0.505), (tw * 0.7, -H * 0.46), (tw * 0.92, -H * 0.3), (tw * 1.05, -H * 0.12),
                (tw * 1.4, -H * 0.045), (tw * 2.4, 0.0))
    tro = np.vstack([left, right, [(tw * 1.2, H * 0.035), (-tw * 1.2, H * 0.035)]])
    F.occ(S(tro), g='body', lo=-1)
    F.wash(S(_dilate(tro, 1.0)), BARK, 0.5, g='body', lo=-1)
    F.wash(S(tro), STONE, 0.25, g='body', lo=-1)
    F.wash(S(np.vstack([left, _sm((-tw * 0.4, -H * 0.5), (-tw * 0.5, -H * 0.3), (-tw * 0.6, -H * 0.1),
                                    (-tw * 1.5, 0.0))])), DARK, 0.26, g='body', lo=-1)
    F.s(S(left), w=lw * 1.1, g='body', lo=-1)
    F.s(S(right), w=lw * 1.1, g='body', lo=-1)
    if detail:
        # the ash's bark: long shallow ridges that meet and part in diamonds
        for i in range(7):
            x0 = (-0.75 + 0.25 * i) * tw
            ys = np.linspace(-H * 0.03, -H * 0.48, 22)
            xs = x0 + tw * 0.09 * np.sin(ys / (H * 0.022) + i * 1.3) * (1 if i % 2 else -1)
            xs = xs * (1 - 0.3 * (-ys / (H * 0.44)))
            P = np.stack([xs, ys], 1)
            for k0 in range(0, 22, 7):
                F.s(S(P[k0:k0 + 6]), w=1.1, a=0.45, g='body', lo=-1)
    # ---------------- leaves: pinnate sprays clustered at the twig ends, hanging; a few along the limbs
    sprays = []
    for (p, d) in tips:
        n_s = 3 if detail else 2
        for k in range(n_s):
            a = math.atan2(d[1], d[0]) + rng.uniform(-1.1, 1.1)
            dd = np.array([math.cos(a), math.sin(a)])
            if dd[1] < -0.2:
                dd = dd * np.array([1.0, 0.4])
                dd = dd / np.hypot(*dd)
            b = p + rng.normal(0, H * 0.012, 2)
            sprays.append((b, dd, H * rng.uniform(0.07, 0.095), rng.uniform(0.5, 1.0)))
    order = rng.permutation(len(sprays))
    for idx, si in enumerate(order):
        b, dd, L, dr = sprays[si]
        P, R_ = _pinnate(b, dd, L, 4, dr, rng)
        P, R_ = S(P), S(R_)
        lo = 2 if idx % 3 else 1
        F.occ(P, g='body', lo=lo)
        F.wash(P, leafc, (0.5 if green else 0.42) * (1.25 if idx % 2 else 1.0), g='body', lo=lo)
        acc = green and idx % 4 == 0
        (F.red if acc else F.s)(P, w=0.9, a=0.8 if acc else 0.62, g='body', lo=lo)
    # ---------------- three roots, the well and the seat
    anchors = {}
    if roots:
        for name, pts, w0 in (('root_far', [(-tw * 1.4, -H * 0.03), (-tw * 3.2, H * 0.0), (-tw * 4.8, H * 0.04),
                                            (-tw * 6.0, H * 0.1)], tw * 0.85),
                              ('root_well', [(tw * 1.5, -H * 0.03), (tw * 3.2, H * 0.0), (tw * 4.8, H * 0.02),
                                             (tw * 5.8, H * 0.05)], tw * 0.8),
                              ('root_seat', [(tw * 0.15, -H * 0.03), (tw * 0.9, H * 0.04), (tw * 1.6, H * 0.09),
                                             (tw * 2.2, H * 0.13)], tw * 0.8)):
            A, Bb, O = _limb_outline(pts, [w0, w0 * 0.75, w0 * 0.5, w0 * 0.22], step=3.0)
            lo = 0 if name == 'root_seat' else -5
            F.occ(S(O), g='body', lo=lo)
            F.wash(S(O), BARK, 0.55, g='body', lo=lo)
            F.s(S(A), w=lw, g='body', lo=lo)
            F.s(S(Bb), w=lw, g='body', lo=lo)
            F.s(S(np.vstack([A[-1:], Bb[-1:]])), w=lw * 0.7, g='body', lo=lo)
            if detail:
                F.s(S(_sm(*pts[1:])) + np.array([0, -w0 * 0.12]), w=1.0, a=0.4, g='body', lo=lo)
            anchors[name] = tuple(S(np.array([pts[-1]]))[0])
        if well_seat:
            # Mimir's well at the right root's end: a round of stones about dark water
            wx, wy = anchors['root_well'][0] + tw * 1.6, H * 0.06
            rx, ry = tw * 1.5, tw * 0.42
            water = ellpoly(wx, wy, rx, ry, 30)
            F.occ(water, g='body', lo=1)
            F.wash(water, DARK, 0.85, g='body', lo=1)
            F.ink(ellpoly(wx, wy, rx * 0.8, ry * 0.6, 24), g='body', lo=1, a=0.35)
            F.s(np.vstack([water, water[:1]]), w=2.0, g='body', lo=1)
            for t_ in np.linspace(0, TAU, 14, endpoint=False):
                px, py = wx + math.cos(t_) * (rx + 7), wy + math.sin(t_) * (ry + 4)
                st_ = ellpoly(px, py + 3, tw * 0.22, tw * 0.12, 10)
                lo_s = 2 if math.sin(t_) > -0.2 else 0
                F.occ(st_, g='body', lo=lo_s)
                F.wash(st_, STONE, 0.45, g='body', lo=lo_s)
                F.s(np.vstack([st_, st_[:1]]), w=1.4, g='body', lo=lo_s)
            anchors['well'] = (wx, wy)
            # Heimdall's seat by the near root: a squared stone block with a low back
            sx, sy = anchors['root_seat'][0] + tw * 1.4, H * 0.13
            seat = np.array([(sx - tw * 0.7, sy), (sx - tw * 0.7, sy - tw * 0.75), (sx - tw * 0.55, sy - tw * 1.45),
                             (sx - tw * 0.3, sy - tw * 1.45), (sx - tw * 0.3, sy - tw * 0.75), (sx + tw * 0.75, sy - tw * 0.75),
                             (sx + tw * 0.75, sy)])
            F.occ(seat, g='body', lo=1)
            F.wash(seat, STONE, 0.5, g='body', lo=1)
            F.wash(np.array([(sx + tw * 0.2, sy), (sx + tw * 0.2, sy - tw * 0.75), (sx + tw * 0.75, sy - tw * 0.75),
                             (sx + tw * 0.75, sy)]), DARK, 0.2, g='body', lo=1)
            F.s(np.vstack([seat, seat[:1]]), w=2.2, g='body', lo=1)
            F.s(np.array([(sx - tw * 0.3, sy - tw * 0.75), (sx - tw * 0.7, sy - tw * 0.75)]), w=1.2, a=0.6, g='body', lo=1)
            anchors['seat'] = (sx, sy - tw * 0.75)
    # ---------------- small worlds among the branches: discs of land with hills and a hall, on branch forks
    wl = []
    if worlds:
        for k, (bi, fr, r) in enumerate(((0, 0.55, 0.065), (1, 0.6, 0.06), (2, 0.92, 0.05), (3, 0.9, 0.05),
                                         (6, 0.95, 0.042))):
            pts = branches[[i for i, b_ in enumerate(branches) if b_[2] == 1][bi]][0]
            k_ = fr * 3
            ia = min(2, int(k_))
            c = pts[ia] + (pts[ia + 1] - pts[ia]) * (k_ - ia)
            r = H * r
            c = c + np.array([0.0, -r * 0.3])
            disc = S(ellpoly(c[0], c[1], r, r * 0.36, 26))
            F.occ(disc, g='body', lo=4)
            F.wash(disc, SAGE if not green else GREENW, 0.5, g='body', lo=4)
            F.wash(S(np.vstack([ellpoly(c[0], c[1], r, r * 0.36, 26)[13:], [(c[0] - r, c[1] + r * 0.05)]])), DARK, 0.2,
                   g='body', lo=4)
            F.s(np.vstack([disc, disc[:1]]), w=1.4, g='body', lo=4)
            hill = S(np.array([(c[0] - r * 0.8, c[1] - r * 0.05), (c[0] - r * 0.5, c[1] - r * 0.38),
                               (c[0] - r * 0.25, c[1] - r * 0.12), (c[0] - r * 0.05, c[1] - r * 0.22)]))
            F.s(_sm(*[tuple(q) for q in hill]), w=1.1, a=0.8, g='body', lo=4)
            hall = S(np.array([(c[0] + r * 0.08, c[1] + r * 0.02), (c[0] + r * 0.08, c[1] - r * 0.2),
                               (c[0] + r * 0.3, c[1] - r * 0.42), (c[0] + r * 0.62, c[1] - r * 0.2),
                               (c[0] + r * 0.62, c[1] + r * 0.02)]))
            F.occ(hall, g='body', lo=4)
            F.wash(hall, UMBERW, 0.45, g='body', lo=4)
            F.s(hall, w=1.2, g='body', lo=4)
            wl.append(tuple(S(c[None])[0]))
    # ---------------- falling leaflets
    for i in range(falling):
        r_ = np.random.default_rng(seed * 100 + i)
        ph = (r_.uniform() + u * 0.18) % 1.0
        x0 = r_.uniform(-0.5, 0.5) * H
        y = -H * 0.62 + ph * H * 0.66
        x = x0 + H * 0.03 * math.sin(u * 2.2 + i)
        ang = u * 3 + i
        P = rot(ellpoly(0, 0, H * 0.009, H * 0.0028, 8), (0, 0), ang) + np.array([x, y])
        F.wash(P, leafc, 0.6, g='body', lo=4)
        F.s(np.vstack([P, P[:1]]), w=0.8, a=0.8 * (1 - ph * 0.5), g='body', lo=4)
    allp = np.vstack([p_['P'].reshape(-1, 2) for p_ in F.parts if p_['k'] in ('f', 's')])
    anchors.update(crown=(0.0, -H * 0.7), trunk_top=(0.0, -H * 0.4), worlds=wl,
                   bbox=(float(allp[:, 0].min()), float(allp[:, 1].min()), float(allp[:, 0].max()),
                         float(allp[:, 1].max())))
    F.anchors = anchors
    return F


def yggdrasil_dyn(u, x, y, s=1.0, shiver=6.0, layer=40, falling=10, t_rev=None, **kw):
    """the tree trembling (shot 083): rebuilt each frame with the shiver and falling leaves at time u"""
    F = yggdrasil(shiver=shiver, u=u, falling=falling, **kw)
    return items(F, x, y, s, 1, layer, 0.0, t_rev, u)


def hoddmimir_wood(sk, x, y, w=900.0, h=620.0, n=13, green=True, seed=31, layer=None, hollow_w=200.0):
    """Hoddmimir's wood (shot 132): a wood of close trunks, ground at y, centred on x, w wide, the canopy h high,
    with a hollow in the middle where two small figures crouch (anchor 'hollow' = the hollow's floor centre).
    green=True: the canopy is the green wash with a few leaves in accent ink (the risen-earth green, p60 on).
    Returns anchors."""
    rng = np.random.default_rng(seed)
    base = sk.layer if layer is None else layer
    leafc = GREENW if green else OLIVE
    xs = np.linspace(x - w / 2, x + w / 2, n)
    # canopy masses behind
    sk.on(base)
    for i in range(16):
        c = np.array([x + rng.uniform(-0.55, 0.55) * w, y - h + rng.uniform(-0.12, 0.18) * h])
        P = _scallop(c, w * rng.uniform(0.08, 0.13), h * rng.uniform(0.08, 0.13), rng)
        sk.occ(P)
        sk.wash(P, leafc, 0.4)
        sk.add(P, w=1.6, a=0.8)
        if green and i % 3 == 0:
            q = c + rng.normal(0, 8, 2)
            sk.red(seg(q, q + np.array([rng.uniform(-14, 14), -18]), 3), w=1.2)
    # trunks: a back rank (thin, paler) and a front rank, each trunk bending a little and forking near the top
    for rank in (0, 1):
        xs_r = np.linspace(x - w / 2, x + w / 2, n + rank * 3)
        for i, xx in enumerate(xs_r):
            xx = xx + rng.uniform(-0.3, 0.3) * w / n
            if abs(xx - x) < hollow_w * (0.5 if rank else 0.35):
                continue
            lean = (0.1 * np.sign(xx - x) if abs(xx - x) < hollow_w * 0.9 else rng.normal(0, 0.03))
            tw = rng.uniform(26, 44) * (1.0 if rank else 0.62)
            top = y - h * rng.uniform(0.86, 1.02)
            yy = np.linspace(y, top, 14)
            cx = xx + (y - yy) * lean + 6 * np.sin((y - yy) / h * 3 + i)
            wid = tw * np.linspace(1.0, 0.62, 14)
            wid[0] *= 1.6
            wid[1] *= 1.2
            L = np.stack([cx - wid / 2, yy], 1)
            R_ = np.stack([cx + wid / 2, yy], 1)
            O = np.vstack([L, R_[::-1]])
            sk.on(base + 2 + rank * 2 + (i % 2))
            sk.occ(O)
            sk.wash(O, BARK, 0.5 if rank else 0.32)
            if not rank:
                sk.wash(O, SKYW, 0.3)
            sk.add(L, w=2.6 if rank else 1.6, a=1.0 if rank else 0.7)
            sk.add(R_, w=2.6 if rank else 1.6, a=1.0 if rank else 0.7)
            if rank:
                sk.wash(np.vstack([L, (L + np.array([tw * 0.3, 0]))[::-1]]), DARK, 0.22)
                for k in range(3):
                    j = rng.integers(2, 11)
                    c = R_[j] if k % 2 else L[j]
                    d = np.array([12 if k % 2 else -12, -16])
                    sk.add(_sm(tuple(c), tuple(c + d * 0.6 + [0, -2]), tuple(c + d * 1.3)), w=1.6)
                for k in range(3):
                    j = rng.integers(1, 12)
                    sk.add(seg((cx[j] + wid[j] * 0.15, yy[j]), (cx[j] + wid[j] * 0.2, yy[j] - h * 0.05), 3), w=1.0,
                           a=0.5)
    # undergrowth along the foot
    sk.on(base + 6)
    for i in range(22):
        q = np.array([x + rng.uniform(-0.55, 0.55) * w, y + rng.uniform(-2, 4)])
        if abs(q[0] - x) < hollow_w * 0.35:
            continue
        for k in range(3):
            ang = -math.pi / 2 + rng.uniform(-0.6, 0.6)
            sk.add(_sm(tuple(q), tuple(q + np.array([math.cos(ang), math.sin(ang)]) * 14 + [rng.uniform(-3, 3), 0]),
                       tuple(q + np.array([math.cos(ang), math.sin(ang)]) * 26)), w=1.2, a=0.7)
    # front canopy fringe
    sk.on(base + 7)
    for i in range(9):
        c = np.array([x + (i - 4) / 4 * w * 0.55, y - h * 0.98 + rng.normal(0, 14)])
        P = _scallop(c, w * 0.07, h * 0.06, rng)
        sk.occ(P)
        sk.wash(P, leafc, 0.45)
        sk.add(P, w=1.6, a=0.85)
    sk.on(base + 1)
    sk.add(np.stack([np.linspace(x - w / 2 - 40, x + w / 2 + 40, 40), y + 2 + np.random.default_rng(3).normal(0, 1.5, 40)], 1),
           w=2.6)
    if green:
        for i in range(12):
            q = np.array([x + rng.uniform(-0.5, 0.5) * w, y + rng.uniform(-4, 4)])
            sk.add(seg(q, q + np.array([rng.uniform(-4, 4), -rng.uniform(8, 16)]), 3), w=1.0, a=0.6)
    sk.on(base)
    return dict(hollow=(x, y), canopy=(x, y - h))


# ======================================================================= THE BIRD: eagle, raven, Nidhogg
EAGLEB = (120, 92, 66)       # the sea eagle's brown
RAVEN = (70, 60, 54)


def _wing(F, sh, ang, Lw, lo, col, tone, lw, kind='eagle', fold=0.0, fs=1.0, back=None, detail=1):
    """one wing from the shoulder sh, its long axis at screen angle ang (radians from +x; -pi/2 straight up),
    Lw long, seen with fore-shortening fs (0..1). fold 0 spread .. 1 folded back along the body.
    kind eagle (broad, six slotted primaries: the 'fingers') | raven (narrower, four fingers) | bat (the dragon's:
    arm, three finger spars and a scalloped membrane). Returns the tip point."""
    sh = np.asarray(sh, float)
    d = np.array([math.cos(ang), math.sin(ang)])
    bk = np.array([-1.0, 0.15]) if back is None else np.asarray(back, float)
    bk = bk / np.hypot(*bk)
    # folding pulls the hand back toward the body line
    d = d * (1 - fold) + bk * fold
    d = d / (np.hypot(*d) + 1e-9)
    L = Lw * fs * (1 - 0.45 * fold)
    if kind == 'bat':
        wrist = sh + d * L * 0.4 + np.array([d[1], -d[0]]) * L * 0.04 * (1 if bk[0] < 0 else -1)
        arm = _sm(tuple(sh), tuple(sh + d * L * 0.2 + np.array([d[1], -d[0]]) * L * 0.05), tuple(wrist))
        # the fingers fan from the wrist, turning from the wing's axis toward the back
        cr = d[0] * bk[1] - d[1] * bk[0]
        sgn = 1 if cr > 0 else -1
        tips = []
        for k_, (fa, fl) in enumerate(((0.15, 0.72), (0.75, 0.7), (1.35, 0.6), (1.95, 0.46))):
            dd = rot([d], (0, 0), sgn * fa)[0]
            tips.append(wrist + dd * L * fl)
        root_back = sh + bk * L * 0.42
        mem = [tuple(wrist), tuple(tips[0])]
        for i, t in enumerate(tips):
            nxt = tips[i + 1] if i + 1 < len(tips) else root_back
            mid = (t + nxt) / 2 + (wrist - (t + nxt) / 2) * (0.2 if i + 1 < len(tips) else 0.1)
            mem += [tuple(mid), tuple(nxt)]
        edge = np.vstack([_sm(*mem[1 + 2 * i: 4 + 2 * i]) for i in range(len(tips))])
        O = np.vstack([[sh], [wrist], edge, [sh + bk * L * 0.2]])
        F.occ(O, g='body', lo=lo)
        F.wash(O, col, 0.6 * tone, g='body', lo=lo)
        F.s(edge, w=lw * 0.8, g='body', lo=lo)
        F.s(arm, w=lw * 1.3, g='body', lo=lo)
        for t in tips:
            F.s(_sm(tuple(wrist), tuple((wrist + t) / 2 + (t - wrist)[::-1] * np.array([1, -1]) * 0.03), tuple(t)),
                w=lw * 0.8, g='body', lo=lo)
            F.s(seg(t, t + (t - wrist) / (np.hypot(*(t - wrist)) + 1e-9) * L * 0.05, 3), w=lw * 0.7, g='body', lo=lo)
        F.anchors['wing_edge'] = [tuple(q) for q in tips] + [tuple(root_back)]
        F.anchors['wing_edge_pts'] = [tuple(q) for q in edge[::6]]
        return tips[0]
    nprim = 6 if kind == 'eagle' else 4
    chord = (0.36 if kind == 'eagle' else 0.3) * Lw * (1 - 0.3 * fold)
    us = np.linspace(0, 1, 24)
    lead = np.array([sh + d * L * u + np.array([d[1], -d[0]]) * L * 0.05 * math.sin(math.pi * min(1, u / 0.5))
                     for u in us])
    cu = np.array([chord * (0.9 + 0.2 * math.sin(math.pi * min(1, u / 0.45))) * (1 if u < 0.5 else (1 - (u - 0.5) * 0.9))
                   for u in us])
    trail = lead + bk[None] * cu[:, None]
    # the arm and the secondaries: a scalloped trailing edge
    k_w = int(len(us) * 0.55)
    sec = []
    for i in range(k_w, -1, -1):
        sec.append(trail[i])
        if i % 2 == 0 and i > 0:
            sec.append(trail[i] + bk * chord * 0.05 + d * L * 0.012)
    sec = np.array(sec)
    # primaries: fingers fanning from the hand
    fingers = []
    hand0 = lead[k_w]
    for j in range(nprim):
        fr = j / max(1, nprim - 1)
        base = lead[k_w + int((len(us) - 1 - k_w) * (0.25 + 0.75 * fr))] + bk * chord * (0.42 - 0.2 * fr)
        fd = d * (0.65 + 0.35 * fr) + bk * (0.55 - 0.5 * fr)
        fd = fd / (np.hypot(*fd) + 1e-9)
        fl = L * (0.24 + 0.12 * fr) * (1 - 0.5 * fold)
        tip = base + fd * fl
        nrm = np.array([-fd[1], fd[0]])
        wdt = chord * 0.09
        P = np.vstack([_sm(tuple(base + nrm * wdt), tuple(base + fd * fl * 0.6 + nrm * wdt * 0.9), tuple(tip)),
                       _sm(tuple(tip), tuple(base + fd * fl * 0.6 - nrm * wdt * 0.9), tuple(base - nrm * wdt))[1:]])
        fingers.append(P)
    covert = np.vstack([lead[:k_w + 1], lead[k_w:][:: max(1, (len(us) - k_w) // 4)], sec[::-1]])
    O = np.vstack([lead, [trail[-1]], sec])
    # draw primaries behind the hand
    for P in fingers[::-1]:
        F.occ(P, g='body', lo=lo)
        F.wash(P, col, 0.62 * tone, g='body', lo=lo)
        F.wash(P, DARK, 0.25 * tone, g='body', lo=lo)
        F.s(P, w=lw * 0.6, g='body', lo=lo)
    F.occ(O, g='body', lo=lo)
    F.wash(O, col, 0.58 * tone, g='body', lo=lo)
    F.s(lead, w=lw, g='body', lo=lo)
    F.s(sec, w=lw * 0.75, g='body', lo=lo)
    if detail:
        # covert rows: two curved lines across the wing, feather ticks along them
        for fr in (0.35, 0.62):
            row = lead[:k_w + 3] + bk[None] * (cu[:k_w + 3] * fr)[:, None]
            F.s(row, w=0.9, a=0.5, g='body', lo=lo)
            for i in range(1, len(row) - 1, 2):
                F.s(seg(row[i], row[i] + bk * chord * 0.12 + d * L * 0.01, 2), w=0.8, a=0.45, g='body', lo=lo)
        F.wash(np.vstack([lead[:k_w + 1], (lead[:k_w + 1] + bk[None] * (cu[:k_w + 1] * 0.3)[:, None])[::-1]]), DARK,
               0.2 * tone, g='body', lo=lo)
    return lead[-1]


def _talons(F, ankle, ang, L, lo, open_=1.0, lw=1.8, col=OCHRE):
    """a raptor's foot: the bare tarsus from the feathered leg, three forward toes and the hind toe, curved claws"""
    ankle = np.asarray(ankle, float)
    d = np.array([math.cos(ang), math.sin(ang)])
    foot = ankle + d * L
    F.s(seg(ankle, foot, 4), w=lw * 1.6, g='body', lo=lo)
    F.wash(np.vstack([ankle + [-2, 0], foot + [-2, 0], foot + [2, 0], ankle + [2, 0]]), col, 0.5, g='body', lo=lo)
    for k, a in enumerate((-0.9, -0.35, 0.2, 2.7)):
        aa = ang + a * (0.4 + 0.6 * open_)
        td = np.array([math.cos(aa), math.sin(aa)])
        t1 = foot + td * L * (0.42 if k < 3 else 0.3)
        nrm = np.array([-td[1], td[0]])
        claw = _sm(tuple(t1), tuple(t1 + td * L * 0.12 + nrm * L * 0.05), tuple(t1 + td * L * 0.1 + nrm * L * 0.16))
        F.s(seg(foot, t1, 3), w=lw, g='body', lo=lo)
        F.s(claw, w=lw * 0.9, g='body', lo=lo)
    return foot


def bird(kind='eagle', pose='glide', flap=0.0, tone=1.0, detail=1, fish=None, n_dead=7, seed=4):
    """THE BIRD: one rig, side view facing +x, origin at the body's centre.
    kind eagle (the white-tailed sea eagle that fishes under the falls: brown body, pale head and wedge tail, a
         line drawing) | raven (Odin's raven: use silhouette(); pose perch | fly) | nidhogg (the winged dragon
         rising at the end of the poem: a silhouette with small limp shapes hanging along its wings; pose rise)
    pose (eagle): glide (wings raised in a shallow V) | flap (flap = phase 0..1 of a wing beat) | stoop (diving,
         wings tucked back: place it with ang ~ +1.0) | strike (wings flung up, talons thrown forward) |
         rise (downstroke, climbing, with a fish in the talons: fish=True)
    Span at s=1: eagle ~330 px, raven ~200, nidhogg ~520. Anchors: beak, eye, talons, fish, tail, wing_tip,
    dead (nidhogg: the hanging shapes)."""
    F = BFig()
    if kind == 'nidhogg':
        return _nidhogg(F, flap, tone, detail, n_dead, seed)
    rv = kind == 'raven'
    col = RAVEN if rv else EAGLEB
    k = 0.62 if rv else 1.0
    lw = 2.2
    # wing angles (near, far) and fold by pose
    if pose == 'flap':
        c = math.cos(TAU * flap)
        an, af, fold = -1.75 + 1.25 * (1 - c) / 2 + 0.0, -1.6 + 1.0 * (1 - c) / 2, 0.15 * max(0, math.sin(TAU * flap))
    elif pose == 'glide':
        an, af, fold = -1.95, -1.65, 0.0
    elif pose == 'stoop':
        an, af, fold = -2.75, -2.6, 0.72
    elif pose == 'strike':
        an, af, fold = -1.95, -1.75, 0.1
    elif pose == 'rise':
        an, af, fold = 1.95, 1.75, 0.12
    elif pose == 'perch':
        an, af, fold = -2.9, -2.85, 0.95
    elif pose == 'fly':
        c = math.cos(TAU * flap)
        an, af, fold = -1.8 + 1.2 * (1 - c) / 2, -1.7 + 0.9 * (1 - c) / 2, 0.1
    else:
        raise ValueError('bird pose: ' + pose)
    Lw = 150 * k
    sh = np.array([8.0, -10.0]) * k
    bkv = np.array([-1.0, 0.35]) if pose in ('strike', 'perch') else np.array([-1.0, 0.12])
    # far wing behind the body
    _wing(F, sh + np.array([-4, -4]) * k, af, Lw, -2, col, 0.75 * tone, lw * 0.9, 'raven' if rv else 'eagle', fold,
          fs=0.78, back=bkv, detail=detail)
    # tail: a wedge (eagle short and pale; raven long and wedge-shaped)
    tl = (46 if not rv else 62) * k
    spread = 14 * k if pose in ('strike', 'rise', 'glide') else 7 * k
    tdir = np.array([-1.0, 0.18 if pose != 'strike' else 0.55])
    tdir = tdir / np.hypot(*tdir)
    tb = np.array([-30.0, 2.0]) * k
    nrm = np.array([-tdir[1], tdir[0]])
    tail = np.array([tb + nrm * 8 * k, tb + tdir * tl + nrm * spread, tb + tdir * (tl + (6 if rv else 3) * k),
                     tb + tdir * tl - nrm * spread, tb - nrm * 8 * k])
    tail = _sm(*[tuple(q) for q in tail])
    F.occ(tail, g='body', lo=-1)
    F.wash(tail, CREAMW if not rv else col, 0.55 * tone, g='body', lo=-1)
    F.s(tail, w=lw, g='body', lo=-1)
    if detail:
        for j in (-0.5, 0.0, 0.5):
            F.s(seg(tb, tb + tdir * tl * 0.95 + nrm * spread * j, 4), w=0.8, a=0.45, g='body', lo=-1)
    # legs: hanging back in flight, thrown forward to strike, down to perch
    if pose in ('strike', 'rise'):
        leg_ang = {'strike': 0.15, 'rise': 1.45}[pose]
        thigh = np.array([0.0, 8.0]) * k
        ank = thigh + np.array([math.cos(leg_ang), math.sin(leg_ang)]) * 26 * k
        A_, B_, O_ = _limb_outline([tuple(thigh), tuple((thigh + ank) / 2), tuple(ank)], [16 * k, 12 * k, 7 * k])
        F.occ(O_, g='body', lo=0)
        F.wash(O_, col, 0.55 * tone, g='body', lo=0)
        F.s(fur(A_, 2 * k, 6, 1, seed=3), w=1.4, g='body', lo=0)
        F.s(fur(B_, 2 * k, 6, -1, seed=4), w=1.4, g='body', lo=0)
        foot = _talons(F, ank, leg_ang, 16 * k, 1, open_=1.0 if pose == 'strike' else 0.3, col=OCHRE if not rv else DARK)
        F.anchors['talons'] = tuple(foot)
    else:
        F.anchors['talons'] = tuple(np.array([-14.0, 10.0]) * k)
    # body: a long teardrop, the chest full, tapering to the tail
    top = _sm((-34 * k, -2 * k), (-14 * k, -14 * k), (14 * k, -17 * k), (34 * k, -12 * k))
    under = _sm((36 * k, 6 * k), (18 * k, 16 * k), (-10 * k, 14 * k), (-34 * k, 6 * k))
    neckt = _sm((34 * k, -12 * k), (44 * k, -16 * k), (50 * k, -14 * k))
    neckb = _sm((50 * k, -2 * k), (44 * k, 2 * k), (36 * k, 6 * k))
    body = np.vstack([top, neckt[1:], neckb, under[1:]])
    F.occ(body, g='body', lo=0)
    F.wash(body, col, 0.6 * tone, g='body', lo=0)
    F.s(top, w=lw, g='body', lo=0)
    F.s(under, w=lw, g='body', lo=0)
    if detail:
        _hair_flicks(F, [(-20 * k, 0), (10 * k, 2 * k), (28 * k, 4 * k)], 7, 2.6, 5 * k, 0, 7, a=0.35)
    # head: pale on the eagle, hooked beak
    hc = np.array([54.0, -11.0]) * k
    head = _sm(tuple(hc + np.array([-12, -3]) * k), tuple(hc + np.array([-6, -13]) * k), tuple(hc + np.array([6, -13]) * k),
               tuple(hc + np.array([14, -6]) * k), tuple(hc + np.array([13, 7]) * k), tuple(hc + np.array([0, 12]) * k),
               tuple(hc + np.array([-12, 7]) * k))
    F.occ(head, g='body', lo=1)
    F.wash(head, CREAMW if not rv else col, 0.55 * tone, g='body', lo=1)
    F.s(head[:int(len(head) * 0.55)], w=lw, g='body', lo=1)
    bl = 17 * k if not rv else 16 * k
    b0 = hc + np.array([11, -7]) * k
    if rv:
        beak = _sm(tuple(b0), tuple(b0 + np.array([bl * 0.6, -1 * k])), tuple(b0 + np.array([bl, 3 * k])),
                   tuple(b0 + np.array([bl * 0.85, 7 * k])), tuple(b0 + np.array([bl * 0.5, 6 * k])),
                   tuple(b0 + np.array([0, 8 * k])))
    else:
        # a deep hooked bill: the upper mandible curving down over the lower to a sharp hook
        beak = _sm(tuple(b0), tuple(b0 + np.array([bl * 0.5, -2.5 * k])), tuple(b0 + np.array([bl * 0.9, 0.5 * k])),
                   tuple(b0 + np.array([bl * 1.02, 6 * k])), tuple(b0 + np.array([bl * 0.88, 10 * k])),
                   tuple(b0 + np.array([bl * 0.84, 6.5 * k])), tuple(b0 + np.array([bl * 0.5, 8.5 * k])),
                   tuple(b0 + np.array([0, 10 * k])))
    F.occ(beak, g='body', lo=2)
    F.wash(beak, OCHRE if not rv else DARK, 0.6, g='body', lo=2)
    F.s(beak, w=lw * 0.9, g='body', lo=2)
    F.s(_sm(tuple(b0 + np.array([2, 5.5]) * k), tuple(b0 + np.array([bl * 0.5, 6 * k])), tuple(b0 + np.array([bl * 0.82, 6.2 * k]))),
        w=0.9, g='body', lo=2)
    e = hc + np.array([4, -3]) * k
    F.ink(ellpoly(e[0], e[1], 1.8 * k, 1.8 * k, 8), g='body', lo=2, a=0.95)
    F.s(seg(e + np.array([-4, -3.5]) * k, e + np.array([3, -3]) * k, 3), w=1.4, g='body', lo=2)   # the brow
    # near wing in front
    tip = _wing(F, sh, an, Lw, 3, col, tone, lw, 'raven' if rv else 'eagle', fold, fs=1.0, back=bkv, detail=detail)
    if pose == 'perch':
        # a perched raven is a heavier shape: fatten the folded body (shaggy throat, full breast), then tip it up
        sq = np.array([1.0, 1.55])

        def _pr(P):
            return rot(np.asarray(P, float).reshape(-1, 2) * sq, (0, 0), -0.5)
        for p in F.parts:
            p['P'] = _pr(p['P'])
        F.anchors = {k_: tuple(_pr([v])[0]) if isinstance(v, tuple) else v for k_, v in F.anchors.items()}
        b0, e, tb = _pr([b0])[0], _pr([e])[0], _pr([tb])[0]
        tdir = _pr([tdir])[0]
        tdir = tdir / np.hypot(*tdir)
        # throat hackles: a few spiky ink flicks under the bill
        hc2 = _pr([hc + np.array([2.0, 10.0]) * k])[0]
        for j in range(4):
            q0 = hc2 + np.array([-4.0 * j, 2.0 * j]) * k
            F.ink(np.array([q0 + np.array([-3, 0]) * k, q0 + np.array([3, 0]) * k, q0 + np.array([-1, 7]) * k]),
                  g='body', lo=1, a=0.9)
        for dx in (-4, 4):
            a_ = np.array([dx * k, 14 * k])
            ft_ = a_ + np.array([2 * k, 18 * k])
            F.s(seg(a_, ft_, 4), w=2.4, g='sil_keep', lo=1)
            for tx in (-6, 0, 8):
                F.s(seg(ft_, ft_ + np.array([tx, 4]) * k, 3), w=1.8, g='sil_keep', lo=1)
        F.anchors['talons'] = (0.0, 32.0 * k)
    if fish:
        ft = np.array(F.anchors['talons'])
        G = salmon_fig(L=90 * k, bend=0.25)
        for p in G.parts:
            P = rot(p['P'], (0, 0), 1.35) + ft + np.array([4, 14]) * k
            F.parts.append(dict(p, P=P, lo=p['lo'] + 1))
        F.anchors['fish'] = tuple(ft + np.array([4, 30]) * k)
    F.anchors.update(beak=tuple(b0 + np.array([bl, 3 * k])), eye=tuple(e), tail=tuple(tb + tdir * tl),
                     wing_tip=tuple(tip))
    return F


def _nidhogg(F, flap, tone, detail, n_dead, seed):
    """the winged dragon rising: a heavy body, a short strong neck and head, two bat wings with finger spars, a
    long tail; small limp shapes (the dead) hanging along its wings. A silhouette rig (shot 160)."""
    col = DARK
    lw = 2.4
    c = math.cos(TAU * flap)
    an = -1.85 - 1.3 * (1 - c) / 2
    af = -1.7 - 1.1 * (1 - c) / 2
    sh = np.array([10.0, -24.0])
    _wing(F, sh + [-16, -8], af, 300, -2, col, 0.8 * tone, lw, 'bat', 0.0, fs=0.82, back=(-0.5, 1.0))
    far_edge = F.anchors.get('wing_edge_pts', [])
    spine = _sm((-330, 30), (-240, 4), (-150, 20), (-70, 14), (0, -4), (50, -30), (84, -64), (110, -86))
    serpent_body(spine, [4, 12, 26, 54, 70, 56, 42, 36], lo=0, col=col, tone=tone, scales=False, belly=False,
                 detail=0, F=F)
    end = spine[-1]
    tg = spine[-1] - spine[-4]
    ang = math.atan2(tg[1], tg[0]) + 0.75
    H = lambda P: rot(np.asarray(P, float) * 0.85, (0, 0), ang) + end + rot([(-10, 0)], (0, 0), ang)[0]
    _serpent_head(F, H, 0.3, 4, col, tone, detail=0)
    for t in (0.66, 0.76, 0.86):
        q = spine[int(len(spine) * t)]
        F.s(seg(q + [0, -14], q + [-18, -40], 3), w=3.0, g='body', lo=1)
    for x_, k_ in ((-40, 0), (30, 1)):
        P = _sm((x_, 20), (x_ + 10, 58), (x_ + 34, 70))
        F.s(P, w=6.0, g='body', lo=0)
        for dx in (-6, 0, 6):
            F.s(seg(P[-1], P[-1] + [8 + dx, 8], 2), w=2.0, g='body', lo=0)
    tip = _wing(F, sh, an, 330, 2, col, tone, lw, 'bat', 0.0, fs=1.0, back=(-0.5, 1.0))
    edge = F.anchors.get('wing_edge_pts', [])
    rng = np.random.default_rng(seed)
    pool = [np.asarray(q) for q in edge[len(edge) // 3:-1]] + [np.asarray(q) for q in far_edge[len(far_edge) // 2:-2]]
    idx = rng.choice(len(pool), size=min(n_dead, len(pool)), replace=False)
    dead = []
    for i in sorted(idx):
        p = pool[i]
        L = rng.uniform(20, 30)
        cord = rng.uniform(5, 10)
        top = p + np.array([rng.uniform(-2, 2), cord])
        F.s(seg(p, top, 3), w=1.2, g='sil_keep', lo=3)
        bodyp = _sm(tuple(top + [-3, 0]), tuple(top + [3, 0]), tuple(top + [4.5, L * 0.6]), tuple(top + [2, L]),
                    tuple(top + [-2, L]), tuple(top + [-4.5, L * 0.6]), tuple(top + [-3, 0]))
        F.occ(bodyp, g='body', lo=3)
        F.ink(bodyp, g='sil_keep', lo=3, a=0.85)
        F.ink(ellpoly(top[0] + 1, top[1] + L + 4.5, 3.6, 3.8, 10), g='sil_keep', lo=3, a=0.85)
        F.occ(ellpoly(top[0] + 1, top[1] + L + 4.5, 3.6, 3.8, 10), g='body', lo=3)
        dead.append(tuple(top + [0, L]))
    F.anchors.update(dead=dead, wing_tip=tuple(tip), head=tuple(H([(40, -6)])[0]))
    return F


def bird_dyn(u, kind='eagle', path=None, t0=0.0, dur=4.0, s=1.0, f=1, layer=60, flap_rate=1.6, pose='flap', ang=0.0,
             t_rev=None, **kw):
    """a bird flying along path (list of frame points, or a function u -> (x, y, ang)) from t0 over dur seconds,
    beating its wings flap_rate times a second (pose 'flap' / 'fly'; 'glide' holds). Returns dynamic items."""
    q = max(0.0, min(1.0, (u - t0) / dur))
    if callable(path):
        x, y, a = path(u)
    else:
        P = _resample(np.asarray(path, float), 2.0)
        i = int(q * (len(P) - 1))
        x, y = P[i]
        a = ang
    F = bird(kind, pose, flap=(u * flap_rate) % 1.0, **kw)
    if kind in ('raven', 'nidhogg'):
        F = silhouette(F)
    return items(F, x, y, s, f, layer, a, t_rev, u)


# ======================================================================= SUN-DISC, MOON-DISC and their driver
def _smooth01(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def sun_drain(u, t0, dur=1.2):
    """the driver for the ochre draining out (shot 063): 0 before t0, eased to 1 at t0 + dur"""
    return _smooth01((u - t0) / max(1e-6, dur))


def sun_return(u, t0, dur=2.0):
    """the ochre coming back (shot 137): 1 (drained) before t0, eased to 0 at t0 + dur"""
    return 1.0 - _smooth01((u - t0) / max(1e-6, dur))


def _mix(c0, c1, t):
    return tuple(a + (b - a) * t for a, b in zip(c0, c1))


def sky_ochre_items(drain, layer=1, a=0.16):
    """a frame-wide ochre wash whose strength falls with drain (0 full .. 1 gone): the whole paper loses its warmth
    when the wolf takes the sun. Dynamic items (put on a low layer, under the set)."""
    if drain >= 0.999:
        return []
    P = np.array([(-200, -200), (2120, -200), (2120, 1280), (-200, 1280)], float)
    return [('w', P, OCHRE, a * (1 - drain), layer)]


def sun_disc(sk, x, y, r=90.0, drain=0.0, veil=0.0, glow=True, spiral=True, seed=5):
    """the sun as a wash disc (ochre; drain 0..1 turns it to umber and takes its light away). A thin, broken ink
    rim and a faint spiral (the Trundholm disc's engraving, very light). veil 0..1 (shot 150, 536 CE) lays
    horizontal grey-brown strokes over it until only a dim ring is left. Writes into sk at its layer."""
    rng = np.random.default_rng(seed)
    col = _mix(OCHRE, UMBERW, drain)
    disc = ellpoly(x, y, r, r, 48)
    if glow and drain < 0.98:
        sk.glow(ellpoly(x, y, r * 2.2, r * 2.2, 40), a=0.85 * (1 - drain) * (1 - 0.8 * veil))
    sk.occ(disc)
    sk.wash(disc, col, 0.62 * (1 - 0.75 * veil))
    sk.wash(ellpoly(x - r * 0.15, y - r * 0.15, r * 0.6, r * 0.6, 30), GOLDH, 0.25 * (1 - drain) * (1 - veil))
    # the rim: three arcs with small gaps (a reed pen going round)
    a0 = rng.uniform(0, 360)
    for k in range(3):
        sk.add(arc(x, y, r, r, a0 + k * 120 + 6, a0 + k * 120 + 116, 30), w=1.8, a=0.9)
    if spiral and veil < 0.5:
        t = np.linspace(0, 3.2 * math.pi, 120)
        rr = r * 0.12 + r * 0.62 * t / t[-1]
        sk.add(np.stack([x + rr * np.cos(t), y + rr * np.sin(t)], 1), w=1.0, a=0.18 * (1 - drain * 0.5))
    if veil > 0:
        n = int(6 + 26 * veil)
        for i in range(n):
            yy = y - r * 1.4 + 2.8 * r * (i + 0.5) / n + rng.normal(0, 2)
            L = r * rng.uniform(1.4, 2.6)
            x0 = x - L / 2 + rng.normal(0, r * 0.3)
            sk.add(np.stack([np.linspace(x0, x0 + L, 16), yy + rng.normal(0, 0.8, 16)], 1), w=2.2, a=0.35 + 0.4 * veil)
            sk.wash(np.array([(x0, yy - 4), (x0 + L, yy - 4), (x0 + L, yy + 4), (x0, yy + 4)]), STONE, 0.2 * veil)
    return dict(centre=(x, y), r=r, grip=(x - r * 0.98, y + r * 0.15), top=(x, y - r))


def moon_disc(sk, x, y, r=60.0, glow=True, phase=0.0, seed=7):
    """the moon: a pale wash disc with faint shadowed seas and a thin rim; phase 0 full .. 0.5 a thin crescent
    (the lit side to the right). Writes into sk."""
    rng = np.random.default_rng(seed)
    disc = ellpoly(x, y, r, r, 40)
    if glow:
        sk.glow(ellpoly(x, y, r * 1.8, r * 1.8, 36), a=0.6)
    sk.occ(disc)
    sk.wash(disc, CREAMW, 0.6)
    sk.wash(disc, HIC, 0.3)
    for k in range(4):
        c = (x + rng.uniform(-0.45, 0.45) * r, y + rng.uniform(-0.45, 0.45) * r)
        sk.wash(ellpoly(c[0], c[1], r * rng.uniform(0.15, 0.3), r * rng.uniform(0.12, 0.25), 16), STONE, 0.35)
    if phase > 0:
        sh = np.vstack([arc(x, y, r, r, 90, 270, 30), arc(x + r * (1 - 4 * phase) * 0 - r * (1 - 2 * phase) * 0, y,
                                                         r * abs(1 - 4 * phase), r, 270, 90, 30)])
        sk.wash(sh, UMBERW, 0.55)
    sk.add(arc(x, y, r, r, 10, 350, 40), w=1.5, a=0.85)
    return dict(centre=(x, y), r=r, grip=(x - r * 0.98, y + r * 0.1))


def disc_driver(sk, x, y, s=1.0, f=1, kind='sun', reins_to=None, u=0.0, lean=0.25):
    """a small figure in line driving a disc across the sky: the sun (a woman in a long dress with a headcloth) or
    her daughter (kind='daughter': smaller, hair loose under a band). (x, y) = her feet; she leans forward and
    holds reins out to reins_to (the disc's grip anchor). The cast's woman rig can replace her for close shots.
    Returns dict(hands=...)."""
    F = BFig()
    k = 1.0 if kind == 'sun' else 0.82
    lw = 2.2
    pv = np.array([0.0, 0.0])
    R = lambda P: rot(np.asarray(P, float) * k, pv, lean)
    flow = math.sin(u * 2.2) * 4
    dress = R(_sm((-22, 0), (-30 + flow, -40), (-22, -90), (-12, -120), (4, -124), (14, -110), (18, -70), (26, -30),
                  (30, 0)))
    hem = R(_sm((30, 0), (4, 6), (-22, 0)))
    D = np.vstack([dress, hem[1:]])
    F.occ(D, g='body', lo=0)
    F.wash(D, LINEN if kind == 'sun' else CREAMW, 0.55, g='body', lo=0)
    F.s(dress, w=lw, g='body', lo=0)
    F.s(hem, w=lw * 0.8, g='body', lo=0)
    # apron dress over it with the two oval brooches
    ap = R(_sm((-12, -112), (-16, -60), (-12, -10), (20, -10), (18, -64), (10, -112)))
    F.s(ap, w=1.1, a=0.75, g='body', lo=0)
    F.wash(np.vstack([ap, ap[:1]]), OCHRE if kind == 'sun' else SAGE, 0.3, g='body', lo=0)
    for bx in (-6, 8):
        q = R([(bx, -106)])[0]
        F.s(ell(q[0], q[1], 3.2 * k, 2.4 * k), w=1.1, g='body', lo=1)
    for fx in (-10, 0, 10, 18):
        F.s(R(_sm((fx, -60), (fx + 2, -30), (fx + 1, -4))), w=0.8, a=0.4, g='body', lo=0)
    # head with headcloth (the sun) or a band (the daughter)
    hc = R([(4, -138)])[0]
    hr = 11 * k
    head = ellpoly(hc[0], hc[1], hr * 0.9, hr, 20)
    F.occ(head, g='head', lo=1)
    F.wash(head, SKIN, 0.4, g='head', lo=1)
    F.s(arc(hc[0], hc[1], hr * 0.9, hr, -60, 120, 16), w=1.6, g='head', lo=1)
    nose = hc + np.array([hr * 0.85, hr * 0.05])
    F.s(np.array([hc + [hr * 0.8, -hr * 0.3], nose + [2, 2], hc + [hr * 0.7, hr * 0.25]]), w=1.2, g='head', lo=1)
    F.ink(ellpoly(hc[0] + hr * 0.45, hc[1] - hr * 0.12, 1.2, 1.2, 6), g='head', lo=1)
    if kind == 'sun':
        cloth = np.vstack([arc(hc[0], hc[1], hr * 1.15, hr * 1.2, 170, 330, 16),
                           R(_sm((10, -150), (-14, -136), (-20, -112), (-6, -116)))])
        F.occ(cloth, g='head', lo=2)
        F.wash(cloth, LINEN, 0.6, g='head', lo=2)
        F.s(cloth, w=1.6, g='head', lo=2)
    else:
        F.s(arc(hc[0], hc[1], hr * 1.02, hr * 1.05, 180, 320, 12), w=2.0, g='head', lo=2)
        hair = R(_sm((-4, -146), (-16, -128), (-22 + flow, -104)))
        F.s(hair, w=1.4, g='head', lo=2)
        F.s(hair + np.array([4, 2]), w=1.1, a=0.7, g='head', lo=2)
    # arms forward and down to the reins (elbows soft, hands at chest height)
    sh_ = R([(8, -112)])[0]
    hands = R([(52, -96)])[0]
    elb = R([(28, -96)])[0] + np.array([0, 6 * k])
    arm = _sm(tuple(sh_), tuple(elb), tuple(hands))
    A, B, O = _limb_outline([tuple(sh_), tuple(elb), tuple(hands)], [9 * k, 7 * k, 5.5 * k])
    F.occ(O, g='body', lo=3)
    F.wash(O, LINEN if kind == 'sun' else CREAMW, 0.5, g='body', lo=3)
    F.s(A, w=1.6, g='body', lo=3)
    F.s(B, w=1.6, g='body', lo=3)
    F.occ(ellpoly(hands[0], hands[1], 4 * k, 3.5 * k, 10), g='body', lo=3)
    F.s(ell(hands[0], hands[1], 4 * k, 3.5 * k), w=1.4, g='body', lo=3)
    base = sk.layer
    put(sk, F, x, y, s, f)
    hw = _xf(hands, x, y, s, f, 0)
    if reins_to is not None:
        sk.on(base + 4)
        rt = np.asarray(reins_to, float)
        mid = (hw + rt) / 2 + np.array([0, 10 * s])
        sk.add(_sm(tuple(hw), tuple(mid), tuple(rt)), w=1.4)
        sk.add(_sm(tuple(hw + [0, 3]), tuple(mid + [0, 5]), tuple(rt + [0, 4])), w=1.1, a=0.7)
        sk.on(base)
    return dict(hands=tuple(hw))


def sun_and_driver(sk, x, y, r=90.0, s=1.0, f=1, drain=0.0, kind='sun', u=0.0, layer=None):
    """shot 062 / 136 / 137: the disc and its driver together: the disc centred at (x, y), the driver behind it
    (f=1: she runs left to right with the disc ahead of her). Returns anchors (disc centre, grip, driver hands)."""
    base = sk.layer if layer is None else layer
    sk.on(base)
    d = sun_disc(sk, x, y, r, drain) if kind != 'moon' else moon_disc(sk, x, y, r)
    sk.on(base + 6)
    fx = x - f * (r * 1.05 + 60 * s)
    fy = y + r * 0.55 + 40 * s
    dd = disc_driver(sk, fx, fy, s, f, 'daughter' if kind == 'daughter' else 'sun',
                     reins_to=(x - f * r * 0.95, y + r * 0.1), u=u)
    sk.on(base)
    d.update(dd)
    return d


# ======================================================================= PROPS (desk-size, free-standing)
def _prop(sk, F, x, y, s, f, ang, layer):
    if layer is not None:
        sk.on(layer)
    put(sk, F, x, y, s, f, ang)
    return {k: anchor(F, k, x, y, s, f, ang) for k, v in F.anchors.items() if isinstance(v, tuple)}


def hammer_fig(detail=1):
    """Thor's hammer as the Viking-age pendants show it: a short haft (with a wrapped grip and a ring at its end)
    and a heavy head whose two ends flare. Origin at the bottom of the head where the haft enters; head up.
    About 120 px wide at s=1. Anchors: grip, head, ring."""
    F = BFig()
    head = np.vstack([_sm((-58, -64), (-20, -60), (0, -61), (20, -60), (58, -64)),
                      _sm((58, -64), (62, -38), (58, -14)),
                      _sm((58, -14), (40, -22), (18, -18), (9, -4)),
                      [(-9, -4)],
                      _sm((-9, -4), (-18, -18), (-40, -22), (-58, -14)),
                      _sm((-58, -14), (-62, -38), (-58, -64))])
    haft = np.array([(-8, -6), (8, -6), (7, 58), (-7, 58)])
    F.occ(haft, g='body', lo=0)
    F.wash(haft, WOOD, 0.6, g='body', lo=0)
    F.s(np.vstack([haft, haft[:1]]), w=2.0, g='body', lo=0)
    for yy in range(14, 56, 6):
        F.s(seg((-7.5, yy), (7.5, yy + 4), 3), w=1.1, a=0.8, g='body', lo=0)
    F.s(ell(0, 66, 7, 7), w=2.2, g='body', lo=0)
    F.occ(head, g='body', lo=1)
    F.wash(head, IRON, 0.7, g='body', lo=1)
    F.s(head, w=2.6, g='body', lo=1)
    if detail:
        inner = _sm((-48, -56), (0, -54), (48, -56))
        F.s(inner, w=1.0, a=0.6, g='body', lo=1)
        for xx in range(-44, 48, 8):
            F.ink(ellpoly(xx, -50 + 0.002 * xx * xx, 1.3, 1.3, 6), g='body', lo=1, a=0.8)
        F.s(np.array([(-12, -44), (0, -26), (12, -44), (-12, -44)]), w=1.2, a=0.8, g='body', lo=1)
        F.wash(np.vstack([_sm((-58, -14), (-40, -22), (-18, -18)), _sm((-18, -26), (-40, -30), (-58, -26))]), DARK,
               0.3, g='body', lo=1)
    F.anchors.update(grip=(0.0, 36.0), head=(0.0, -38.0), ring=(0.0, 66.0))
    return F


def hammer(sk, x, y, s=1.0, f=1, ang=0.0, layer=None):
    """Thor's hammer at (x, y) = where the haft meets the head; ang turns it (+ clockwise). Returns anchors."""
    return _prop(sk, hammer_fig(), x, y, s, f, ang, layer)


def horn_fig(L=300.0, detail=1):
    """Heimdall's horn (Gjallarhorn): a long curved ox-horn, mouthpiece at the local origin, bell at the far end,
    bound with three metal bands. Anchors: mouth (mouthpiece), bell (centre of the bell), grip, sling."""
    F = BFig()
    t = np.linspace(0, 1, 40)
    sp = np.stack([t * L, -L * 0.22 * np.sin(t * math.pi * 0.85) - L * 0.05 * t], 1)
    wid = 5 + 42 * t ** 1.6
    N = _normals(sp)
    A = sp + N * wid[:, None] / 2
    B = sp - N * wid[:, None] / 2
    O = np.vstack([A, B[::-1]])
    F.occ(O, g='body', lo=0)
    F.wash(O, CREAMW, 0.6, g='body', lo=0)
    F.wash(O, OCHRE, 0.25, g='body', lo=0)
    F.s(A, w=2.2, g='body', lo=0)
    F.s(B, w=2.2, g='body', lo=0)
    F.wash(np.vstack([B, (sp - N * wid[:, None] * 0.1)[::-1]]), UMBERW, 0.3, g='body', lo=0)
    end = sp[-1]
    nrm = N[-1]
    bell = np.array([end + nrm * wid[-1] / 2 * 1.08, end - nrm * wid[-1] / 2 * 1.08])
    tg = (sp[-1] - sp[-2]) / np.hypot(*(sp[-1] - sp[-2]))
    rim = np.vstack([_sm(tuple(bell[0]), tuple(end + tg * 7), tuple(bell[1])),
                     _sm(tuple(bell[1]), tuple(end - tg * 5), tuple(bell[0]))])
    F.occ(rim, g='body', lo=1)
    F.wash(rim, DARK, 0.6, g='body', lo=1)
    F.s(rim, w=2.0, g='body', lo=1)
    for fr in (0.06, 0.45, 0.93):
        i = int(fr * 39)
        band = np.array([sp[i] + N[i] * wid[i] * 0.56, sp[min(39, i + 2)] + N[min(39, i + 2)] * wid[min(39, i + 2)] * 0.56,
                         sp[min(39, i + 2)] - N[min(39, i + 2)] * wid[min(39, i + 2)] * 0.56,
                         sp[i] - N[i] * wid[i] * 0.56])
        F.occ(band, g='body', lo=1)
        F.wash(band, GOLDH, 0.7, g='body', lo=1)
        F.s(np.vstack([band, band[:1]]), w=1.5, g='body', lo=1)
    if detail:
        for fr in np.linspace(0.15, 0.85, 8):
            i = int(fr * 39)
            F.s(_sm(tuple(sp[i] + N[i] * wid[i] * 0.5), tuple(sp[i] + tg * 3), tuple(sp[i] - N[i] * wid[i] * 0.5)), w=0.8,
                a=0.4, g='body', lo=0)
    F.anchors.update(mouth=(0.0, 0.0), bell=tuple(end), grip=tuple(sp[14]), sling=tuple(sp[30]))
    return F


def horn(sk, x, y, s=1.0, f=1, ang=0.0, L=300.0, layer=None):
    """Heimdall's horn with its mouthpiece at (x, y). Returns anchors."""
    return _prop(sk, horn_fig(L), x, y, s, f, ang, layer)


def bowl_fig(full=0.6, drop=False, detail=1):
    """Sigyn's bowl: a turned wooden bowl seen a little from above (rim ellipse, rounded body, a foot), with
    liquid in it to `full` (0..1). drop=True hangs a drop just above it. Origin at the bowl's foot. ~150 px wide.
    Anchors: rim (centre of the rim), lip_l, lip_r, drop."""
    F = BFig()
    rx, ry, dp = 72.0, 16.0, 46.0
    rim_c = np.array([0.0, -dp - 6])
    body = np.vstack([arc(rim_c[0], rim_c[1], rx, ry, 180, 360, 30),
                      _sm((rx, rim_c[1]), (rx * 0.82, -14), (rx * 0.4, -2), (0, 0), (-rx * 0.4, -2), (-rx * 0.82, -14),
                          (-rx, rim_c[1]))])
    F.occ(body, g='body', lo=0)
    F.wash(body, WOOD, 0.6, g='body', lo=0)
    F.s(_sm((rx, rim_c[1]), (rx * 0.82, -14), (rx * 0.4, -2), (0, 0), (-rx * 0.4, -2), (-rx * 0.82, -14),
            (-rx, rim_c[1])), w=2.3, g='body', lo=0)
    F.s(ell(rim_c[0], rim_c[1], rx, ry), w=2.0, g='body', lo=0)
    F.s(ell(rim_c[0], rim_c[1], rx * 0.9, ry * 0.75), w=1.0, a=0.6, g='body', lo=0)
    if full > 0:
        lv = rim_c[1] + ry * 0.2 + (1 - full) * 14
        liq = ellpoly(0, lv, rx * (0.86 - 0.18 * (1 - full)), ry * 0.6, 30)
        F.wash(liq, STONE, 0.45, g='body', lo=0)
        F.s(np.vstack([liq, liq[:1]]), w=0.9, a=0.5, g='body', lo=0)
    F.s(_sm((-rx * 0.3, -4), (0, 6), (rx * 0.3, -4)), w=1.6, g='body', lo=0)
    if detail:
        for xx in (-40, -16, 12, 36):
            F.s(_sm((xx, rim_c[1] + ry + 2), (xx * 0.9, -24), (xx * 0.6, -6)), w=0.8, a=0.4, g='body', lo=0)
        F.wash(np.vstack([_sm((rx, rim_c[1]), (rx * 0.82, -14), (rx * 0.4, -2)),
                          _sm((rx * 0.3, -10), (rx * 0.6, -24), (rx * 0.85, rim_c[1] + 6))]), DARK, 0.25, g='body', lo=0)
    dpt = (0.0, rim_c[1] - 40)
    if drop:
        D = _sm((0, -8), (4, -2), (5, 4), (0, 8), (-5, 4), (-4, -2), (0, -8)) + np.array(dpt)
        F.occ(D, g='body', lo=1)
        F.wash(D, STONE, 0.4, g='body', lo=1)
        F.s(D, w=1.2, g='body', lo=1)
    F.anchors.update(rim=tuple(rim_c), lip_l=(-rx, rim_c[1]), lip_r=(rx, rim_c[1]), drop=dpt)
    return F


def bowl(sk, x, y, s=1.0, f=1, ang=0.0, full=0.6, drop=False, layer=None):
    """Sigyn's bowl standing on (x, y), tipped by ang. Returns anchors."""
    return _prop(sk, bowl_fig(full, drop), x, y, s, f, ang, layer)


def salmon_fig(L=160.0, bend=0.0, detail=1):
    """a salmon in side view facing +x, origin at the body's centre, L long: a hooked jaw, the gill cover, the
    dorsal fin, the small adipose fin, a forked tail, paired fins, a scatter of x-shaped spots on the back and the
    lateral line. bend (-1..1) curves the body (the leap). Anchors: head, tail, mouth."""
    F = BFig()
    def Bd(P):
        P = np.asarray(P, float)
        if bend:
            yb = bend * 0.18 * L * ((P[..., 0] / (L / 2)) ** 2)
            P = P + np.stack([np.zeros_like(yb), yb], -1)
        return P
    h = L * 0.13
    top = _sm((-0.5 * L, -0.03 * L), (-0.3 * L, -0.08 * L), (0.0, -h), (0.25 * L, -0.1 * L), (0.42 * L, -0.05 * L),
              (0.5 * L, 0.0))
    bot = _sm((0.5 * L, 0.0), (0.44 * L, 0.05 * L), (0.2 * L, 0.1 * L), (-0.1 * L, 0.09 * L), (-0.35 * L, 0.05 * L),
              (-0.5 * L, 0.02 * L))
    body = Bd(np.vstack([top, bot[1:]]))
    tail = Bd(np.array([(-0.48 * L, -0.03 * L), (-0.68 * L, -0.14 * L), (-0.62 * L, 0.0), (-0.68 * L, 0.13 * L),
                        (-0.48 * L, 0.03 * L)]))
    tail = _sm(*[tuple(q) for q in tail])
    F.occ(tail, g='body', lo=0)
    F.wash(tail, SALMON, 0.5, g='body', lo=0)
    F.s(tail, w=1.6, g='body', lo=0)
    F.occ(body, g='body', lo=1)
    F.wash(body, SALMON, 0.45, g='body', lo=1)
    F.wash(Bd(np.vstack([top, (top + np.array([0, h * 0.9]))[::-1]])), UMBERW, 0.35, g='body', lo=1)
    F.s(Bd(top), w=2.0, g='body', lo=1)
    F.s(Bd(bot), w=2.0, g='body', lo=1)
    for P in (((-0.05 * L, -0.12 * L), (0.02 * L, -0.22 * L), (0.12 * L, -0.11 * L)),       # dorsal
              ((-0.33 * L, -0.07 * L), (-0.3 * L, -0.12 * L), (-0.26 * L, -0.075 * L)),     # adipose
              ((-0.25 * L, 0.06 * L), (-0.3 * L, 0.13 * L), (-0.18 * L, 0.08 * L)),          # anal
              ((0.05 * L, 0.1 * L), (0.0, 0.17 * L), (0.12 * L, 0.1 * L)),                   # pelvic
              ((0.3 * L, 0.04 * L), (0.22 * L, 0.11 * L), (0.33 * L, 0.06 * L))):            # pectoral
        Q = Bd(_sm(*P))
        F.occ(np.vstack([Q, Q[:1]]), g='body', lo=2)
        F.wash(np.vstack([Q, Q[:1]]), SALMON, 0.55, g='body', lo=2)
        F.s(Q, w=1.4, g='body', lo=2)
    F.s(Bd(_sm((0.32 * L, -0.08 * L), (0.29 * L, 0.0), (0.33 * L, 0.07 * L))), w=1.5, g='body', lo=2)   # gill cover
    F.s(Bd(_sm((0.5 * L, 0.0), (0.44 * L, 0.012 * L), (0.38 * L, 0.02 * L))), w=1.3, g='body', lo=2)    # mouth line
    e = Bd(np.array([(0.42 * L, -0.03 * L)]))[0]
    F.ink(ellpoly(e[0], e[1], L * 0.012, L * 0.012, 8), g='body', lo=2, a=0.95)
    F.s(ell(e[0], e[1], L * 0.02, L * 0.02), w=0.9, g='body', lo=2)
    if detail:
        F.s(Bd(_sm((0.3 * L, -0.01 * L), (0.0, 0.0), (-0.45 * L, 0.0))), w=0.8, a=0.4, g='body', lo=2)
        rng = np.random.default_rng(3)
        for i in range(12):
            q = Bd(np.array([(rng.uniform(-0.4, 0.3) * L, rng.uniform(-0.09, -0.03) * L)]))[0]
            r = L * 0.008
            F.s(seg(q - r, q + r, 2), w=0.9, a=0.7, g='body', lo=2)
            F.s(seg(q + [r, -r], q + [-r, r], 2), w=0.9, a=0.7, g='body', lo=2)
        for x_ in np.linspace(-0.4, 0.25, 9):
            q = Bd(np.array([(x_ * L, 0.03 * L)]))[0]
            F.s(arc(q[0], q[1], L * 0.012, L * 0.01, 90, 270, 5), w=0.7, a=0.35, g='body', lo=2)
    F.anchors.update(head=tuple(Bd(np.array([(0.4 * L, 0.0)]))[0]), tail=tuple(Bd(np.array([(-0.62 * L, 0.0)]))[0]),
                     mouth=tuple(Bd(np.array([(0.5 * L, 0.0)]))[0]))
    return F


def salmon(sk, x, y, s=1.0, f=1, ang=0.0, L=160.0, bend=0.0, layer=None):
    """the salmon (it holds under the fall, leaps, is caught). Returns anchors."""
    return _prop(sk, salmon_fig(L, bend), x, y, s, f, ang, layer)


def net(sk, x0, y0, x1, y1, depth=160.0, sag=0.3, mesh=22.0, floats=True, sinkers=True, w=1.1, belly=0.0):
    """a fishing net hanging from a head-rope between (x0, y0) and (x1, y1), `depth` deep, its foot-rope sagging
    (sag x depth) and bellying forward (belly px, the sweep through the pool): diamond mesh in fine ink, floats on
    the head-rope, stone sinkers on the foot-rope. Returns the foot-rope points."""
    n = max(4, int(math.hypot(x1 - x0, y1 - y0) / mesh))
    m = max(3, int(depth / mesh))
    U = np.linspace(0, 1, n + 1)
    V = np.linspace(0, 1, m + 1)

    def pt(u, v):
        x = x0 + (x1 - x0) * u + belly * v * math.sin(math.pi * u)
        y = y0 + (y1 - y0) * u + depth * v * (1 + sag * math.sin(math.pi * u))
        return (x, y)
    head = np.array([pt(u, 0) for u in np.linspace(0, 1, 60)])
    foot = np.array([pt(u, 1) for u in np.linspace(0, 1, 60)])
    sk.add(head, w=2.2)
    sk.add(foot, w=1.8)
    # the mesh: two families of diagonals
    for k in range(-m, n + 1):
        P = []
        for j in range(m + 1):
            u = (k + j) / n
            if 0 <= u <= 1:
                P.append(pt(u, j / m))
        if len(P) > 1:
            sk.add(_sm(*P) if len(P) > 2 else np.array(P), w=w, a=0.8)
        Q = []
        for j in range(m + 1):
            u = (k + (m - j)) / n
            if 0 <= u <= 1:
                Q.append(pt(u, j / m))
        if len(Q) > 1:
            sk.add(_sm(*Q) if len(Q) > 2 else np.array(Q), w=w, a=0.8)
    if floats:
        for u in np.linspace(0.05, 0.95, max(3, n // 2)):
            c = pt(u, 0)
            P = ellpoly(c[0], c[1], 7, 4.5, 12)
            sk.occ(P)
            sk.add(np.vstack([P, P[:1]]), w=1.4)
            sk.wash(P, WOOD, 0.6)
    if sinkers:
        for u in np.linspace(0.08, 0.92, max(3, n // 2)):
            c = pt(u, 1)
            P = ellpoly(c[0], c[1] + 5, 6, 5, 10)
            sk.occ(P)
            sk.add(np.vstack([P, P[:1]]), w=1.4)
            sk.wash(P, STONE, 0.6)
    return foot


def fetter_fig(open_=True, detail=1):
    """the fetter: a broad iron cuff, hinged, sprung open (open_=True) or shut, with a ring for the chain. Origin at
    the cuff's centre, ~90 px across. Anchors: ring."""
    F = BFig()
    a0, a1 = (35, 325) if open_ else (0, 360)
    outer = arc(0, 0, 40, 32, a0, a1, 40)
    inner = arc(0, 0, 28, 21, a1, a0, 40)
    band = np.vstack([outer, inner])
    F.occ(band, g='body', lo=0)
    F.wash(band, IRON, 0.75, g='body', lo=0)
    F.s(outer, w=2.4, g='body', lo=0)
    F.s(inner, w=2.0, g='body', lo=0)
    if open_:
        for a in (a0, a1):
            r = math.radians(a)
            F.s(seg((40 * math.cos(r), 32 * math.sin(r)), (28 * math.cos(r), 21 * math.sin(r)), 3), w=2.2, g='body', lo=0)
    F.s(arc(0, 0, 34, 26.5, a0 + 8, a1 - 8, 30), w=0.9, a=0.45, g='body', lo=0)
    hinge = (-40.0, 0.0)
    F.occ(ellpoly(hinge[0], hinge[1], 6, 9, 12), g='body', lo=1)
    F.s(ell(hinge[0], hinge[1], 6, 9), w=1.8, g='body', lo=1)
    F.ink(ellpoly(hinge[0], hinge[1], 2, 2, 6), g='body', lo=1)
    ring = (0.0, 40.0)
    F.s(ell(ring[0], ring[1] + 4, 7, 8), w=2.2, g='body', lo=1)
    if detail:
        for a in range(a0 + 20, a1 - 10, 40):
            r = math.radians(a)
            F.ink(ellpoly(34 * math.cos(r), 26.5 * math.sin(r), 1.5, 1.5, 6), g='body', lo=0, a=0.85)
    F.anchors.update(ring=(0.0, 50.0))
    return F


def fetter(sk, x, y, s=1.0, f=1, ang=0.0, open_=True, chain_to=None, link=18.0, layer=None, open_link=None):
    """the fetter sprung open with its chain trailing to chain_to, the last link drawn open (or open_link=k).
    Returns anchors."""
    A = _prop(sk, fetter_fig(open_), x, y, s, f, ang, layer)
    if chain_to is not None:
        chain(sk, A['ring'], chain_to, link=link * s, sag=0.15, open_end=open_link is None, open_at=open_link)
    return A


def piece_fig(king=False, tipped=False):
    """one gold playing piece (hnefatafl): a domed man, or the king with a knob; tipped=True lying on its side.
    Origin at the base centre, ~28 px across. Anchors: top."""
    F = BFig()
    if king:
        P = np.vstack([[(-14, 0), (-14, -4)], arc(0, -4, 13, 16, 180, 360, 20)[1:-1], [(14, -4), (14, 0)]])
        knob = ellpoly(0, -24, 5, 5.5, 14)
    else:
        P = np.vstack([[(-14, 0), (-14, -4)], arc(0, -4, 14, 16, 180, 360, 20)[1:-1], [(14, -4), (14, 0)]])
        knob = None
    O = np.vstack([P, _sm((14, 0), (0, 3.5), (-14, 0))[1:]])
    if tipped:
        O = rot(O, (14, 0), 1.45)
        P = rot(P, (14, 0), 1.45)
    F.occ(O, g='body', lo=0)
    F.wash(O, GOLDH, 0.7, g='body', lo=0)
    F.s(np.vstack([O, O[:1]]), w=1.6, g='body', lo=0)
    hl = rot(_sm((-8, -9), (-6, -14), (-2, -16)), (14, 0), 1.45 if tipped else 0)
    F.s(hl, w=1.0, a=0.35, g='body', lo=0)
    F.s(rot(_sm((-14, -4), (0, -1), (14, -4)), (14, 0), 1.45 if tipped else 0), w=1.0, a=0.6, g='body', lo=0)
    if knob is not None:
        K = rot(knob, (14, 0), 1.45 if tipped else 0)
        F.occ(K, g='body', lo=1)
        F.wash(K, GOLDH, 0.7, g='body', lo=1)
        F.s(np.vstack([K, K[:1]]), w=1.5, g='body', lo=1)
    F.wash(rot(np.array([(4, -2), (13, -2), (14, -10), (8, -16)]), (14, 0), 1.45 if tipped else 0), UMBERW, 0.35,
           g='body', lo=0)
    F.anchors['top'] = (0.0, -30.0 if king else -20.0)
    return F


def playing_pieces(sk, x, y, n=6, s=1.0, spread=150.0, king=True, seed=3, tipped=(2,), layer=None):
    """the golden playing pieces lying in the grass (shot 129): n pieces scattered about (x, y), one of them the
    king, a few tipped over. Returns the list of piece positions."""
    rng = np.random.default_rng(seed)
    out = []
    base = sk.layer if layer is None else layer
    for i in range(n):
        px = x + rng.uniform(-0.5, 0.5) * spread * s
        py = y + rng.uniform(-0.15, 0.15) * spread * s
        sk.on(base + int((py - y) + 100))
        put(sk, piece_fig(king and i == 0, i in tipped), px, py, s, 1)
        out.append((px, py))
    sk.on(base)
    return out


def knife_fig(detail=1):
    """a small Norse knife (a short seax): straight back, the edge curving up to the point, a bolster and a wooden
    handle. Origin at the point of balance; blade toward +x, ~170 px long. Anchors: point, edge (mid edge), grip."""
    F = BFig()
    blade = np.vstack([_sm((0, -6), (40, -7), (70, -6), (88, -2)), _sm((88, -2), (74, 4), (46, 7), (0, 7))])
    F.occ(blade, g='body', lo=0)
    F.wash(blade, IRON, 0.55, g='body', lo=0)
    F.wash(blade, HIC, 0.2, g='body', lo=0)
    F.s(np.vstack([blade, blade[:1]]), w=1.8, g='body', lo=0)
    F.s(_sm((4, -2), (50, -2.5), (80, -1)), w=0.8, a=0.5, g='body', lo=0)
    bol = np.array([(-6, -8), (0, -8), (0, 9), (-6, 9)])
    F.occ(bol, g='body', lo=0)
    F.wash(bol, GOLDH, 0.55, g='body', lo=0)
    F.s(np.vstack([bol, bol[:1]]), w=1.5, g='body', lo=0)
    hd = _sm((-6, -7), (-40, -8), (-72, -6), (-78, 0), (-72, 7), (-40, 8), (-6, 8))
    F.occ(hd, g='body', lo=0)
    F.wash(hd, WOOD, 0.6, g='body', lo=0)
    F.s(hd, w=1.8, g='body', lo=0)
    if detail:
        for yy in (-3, 1, 4):
            F.s(_sm((-10, yy), (-40, yy + 0.6), (-70, yy)), w=0.7, a=0.4, g='body', lo=0)
    F.anchors.update(point=(88.0, -2.0), edge=(50.0, 7.0), grip=(-40.0, 0.0))
    return F


def knife(sk, x, y, s=1.0, f=1, ang=0.0, layer=None):
    """the knife (it trims the nails; the cobbler's knife trims the shoe). Returns anchors."""
    return _prop(sk, knife_fig(), x, y, s, f, ang, layer)


def nail_parings(sk, x, y, n=5, s=1.0, spread=90.0, seed=4, r=9.0):
    """a few pale crescent nail parings scattered about (x, y) (shot 075). Returns their centres."""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        c = np.array([x + rng.uniform(-0.5, 0.5) * spread * s, y + rng.uniform(-0.3, 0.3) * spread * s])
        P = _crescent(c, rng.uniform(0, TAU), r * s * rng.uniform(0.8, 1.15))
        sk.occ(P)
        sk.wash(P, CREAMW, 0.6)
        sk.add(np.vstack([P, P[:1]]), w=1.0, a=0.85)
        out.append(tuple(c))
    return out


def shoe_sole_fig(trimmed=False, detail=1):
    """a turnshoe sole (top view, toe to +x, ~220 px long) with its stitch holes; trimmed=True shows the toe-piece
    and heel-piece already cut away (the scraps: see shoe_scraps). Anchors: toe, heel, cut_toe, cut_heel."""
    F = BFig()
    t = 22 if trimmed else 0
    out = _sm((-104 + t, 0), (-98 + t, -22), (-76, -30), (-40, -26), (0, -27), (44, -37), (80, -33), (104 - t, -18),
              (116 - t, 2), (104 - t, 20), (80, 30), (44, 32), (0, 20), (-40, 22), (-76, 30), (-98 + t, 22),
              (-104 + t, 0))
    F.occ(out, g='body', lo=0)
    F.wash(out, UMBERW, 0.55, g='body', lo=0)
    F.s(out, w=2.0, g='body', lo=0)
    if detail:
        inner = (out - np.mean(out, axis=0)) * 0.9 + np.mean(out, axis=0)
        R = _resample(inner, 7)
        for q in R:
            F.ink(ellpoly(q[0], q[1], 0.9, 0.9, 5), g='body', lo=0, a=0.8)
    F.anchors.update(toe=(110.0 - t, 0.0), heel=(-100.0 + t, 0.0), cut_toe=(100.0 - t, 0.0), cut_heel=(-92.0 + t, 0.0))
    return F


def shoe_sole(sk, x, y, s=1.0, f=1, ang=0.0, trimmed=False, layer=None):
    """the shoe sole on the table. Returns anchors."""
    return _prop(sk, shoe_sole_fig(trimmed), x, y, s, f, ang, layer)


def shoe_scraps(sk, x, y, s=1.0, n=2, seed=6, spread=60.0):
    """the leather scraps trimmed from toe and heel (crescent offcuts), scattered about (x, y). Returns centres."""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        c = np.array([x + rng.uniform(-0.5, 0.5) * spread * s, y + rng.uniform(-0.4, 0.4) * spread * s])
        r = (26 if i % 2 == 0 else 22) * s
        P = _crescent(c, rng.uniform(0, TAU), r, th=0.55)
        sk.occ(P)
        sk.wash(P, UMBERW, 0.6)
        sk.add(np.vstack([P, P[:1]]), w=1.5)
        out.append(tuple(c))
    return out


def _dash_outline(F, P, dash=9.0, gap=7.0, w=1.8, a=0.9, lo=0, closed=True):
    """a dotted (dashed) outline of P: the shape of a thing that is not there"""
    P = np.asarray(P, float)
    if closed:
        P = np.vstack([P, P[:1]])
    R = _resample(P, 1.5)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(R, axis=0).T))])
    t = 0.0
    while t < d[-1]:
        m = (d >= t) & (d <= t + dash)
        if m.sum() >= 2:
            F.s(R[m], w=w, a=a, g='body', lo=lo)
        t += dash + gap


def sword_fig(dotted=False, L=360.0, detail=1):
    """A VIKING SWORD lying flat, point to +x (shot 091, the duels card): a straight double-edged blade with its
    fuller, a short straight cross-guard, a cord-wrapped grip and a three-lobed pommel; ~L px long (the hilt at
    x < 0, the guard at x = 0). dotted=True: the same sword as a dotted outline only (the sword Freyr gave away: the
    shape of what is missing). Anchors: hilt (the grip's middle), guard, tip, pommel."""
    F = BFig()
    bl = L * 0.76
    blade = _sm((0, -12.5), (bl * 0.5, -11.5), (bl * 0.9, -9.5), (bl, 0), (bl * 0.9, 9.5), (bl * 0.5, 11.5), (0, 12.5))
    guard = np.array([(-7, -36), (1, -38), (2, 38), (-7, 36)])
    guard = _sm(*[tuple(q) for q in guard], (-9, 0), (-7, -36))
    grip = np.array([(-62, -8), (-8, -9.5), (-8, 9.5), (-62, 8)])
    base = np.array([(-70, -22), (-62, -23), (-62, 23), (-70, 22)])
    lobes = np.vstack([arc(-74, -14, 9, 9, 90, 270, 10), arc(-78, 0, 9, 8, 90, 270, 10), arc(-74, 14, 9, 9, 90, 270, 10)])
    lobes = np.vstack([[(-70, -22)], lobes, [(-70, 22)]])
    parts = ((blade, IRON, 0.5), (guard, GOLDH, 0.45), (grip, UMBERW, 0.6), (base, GOLDH, 0.45), (lobes, GOLDH, 0.5))
    if dotted:
        for P, _, _ in parts:
            _dash_outline(F, P)
        _dash_outline(F, np.array([(10.0, 0.0), (bl * 0.72, 0.0)]), dash=7, gap=8, w=1.2, a=0.6, closed=False)
    else:
        for P, col, wa in parts:
            F.occ(P, g='body', lo=0)
            F.wash(P, col, wa, g='body', lo=0)
            F.s(np.vstack([P, P[:1]]), w=1.9, g='body', lo=0)
        # the fuller and the edge's bright bevel; the grip's cord wrapping
        F.s(seg((12, -1.6), (bl * 0.7, -1.2), 12), w=1.0, a=0.6, g='body', lo=0)
        F.s(seg((12, 1.6), (bl * 0.7, 1.2), 12), w=1.0, a=0.6, g='body', lo=0)
        F.wash(np.vstack([_sm((4, -11.5), (bl * 0.5, -10.5), (bl * 0.9, -8.6)), _sm((bl * 0.9, -6), (bl * 0.5, -7),
                                                                                (4, -8))]), HIC, 0.5, g='body', lo=0)
        if detail:
            for xx in np.arange(-58, -10, 7.0):
                F.s(seg((xx, -8.5), (xx + 5, 8.5), 2), w=1.0, a=0.6, g='body', lo=0)
            for yy in (-14, 0, 14):
                F.s(arc(-76 + (2 if yy else -2), yy, 4, 4, 100, 260, 6), w=0.9, a=0.5, g='body', lo=0)
    F.anchors.update(hilt=(-35.0, 0.0), guard=(0.0, 0.0), tip=(bl, 0.0), pommel=(-80.0, 0.0))
    return F


def sword(sk, x, y, s=1.0, f=1, ang=0.0, dotted=False, L=360.0, layer=None):
    """the sword lying at (x, y) = the guard's centre, point toward f; dotted=True the dotted outline of a missing
    sword. Returns anchors (hilt, guard, tip, pommel)."""
    return _prop(sk, sword_fig(dotted, L), x, y, s, f, ang, layer)


def scabbard_empty_fig(L=420.0):
    """an EMPTY SCABBARD lying flat, mouth at the left (x = 0), chape to +x: wood and leather, tapering, a bronze
    throat-band and an openwork chape, a belt strap with its buckle through the suspension loop; out of its dark,
    empty mouth stands the dotted outline of the hilt that should be there (the sword he gave away). Anchors: mouth,
    chape, hilt (where the dotted grip is)."""
    F = BFig()
    w0, w1 = 30.0, 20.0
    top = _sm((0, -w0 / 2), (L * 0.5, -w0 * 0.45), (L * 0.92, -w1 / 2), (L, -3))
    bot = _sm((L, 3), (L * 0.92, w1 / 2), (L * 0.5, w0 * 0.45), (0, w0 / 2))
    body = np.vstack([top, _sm((L, -3), (L + 9, 0), (L, 3))[1:-1], bot])
    F.occ(body, g='body', lo=0)
    F.wash(body, UMBERW, 0.6, g='body', lo=0)
    F.wash(np.vstack([top, (top + np.array([0, 7.0]))[::-1]]), HIC, 0.25, g='body', lo=0)
    F.s(np.vstack([body, body[:1]]), w=2.2, g='body', lo=0)
    F.s(_sm((8, 2), (L * 0.5, 1.5), (L * 0.9, 1)), w=1.0, a=0.45, g='body', lo=0)     # the seam of the leather
    # the empty mouth, dark
    F.ink(ellpoly(1.5, 0, 4.5, w0 / 2 - 1.5, 14), g='body', lo=1, a=0.9)
    for (x0_, x1_, wv) in ((2, 26, w0), (L - 70, L + 2, w1)):
        k_ = np.array([(x0_, -wv / 2 - 3), (x1_, -wv / 2 - 2), (x1_, wv / 2 + 2), (x0_, wv / 2 + 3)])
        F.occ(k_, g='body', lo=1)
        F.wash(k_, GOLDH, 0.5, g='body', lo=1)
        F.s(np.vstack([k_, k_[:1]]), w=1.6, g='body', lo=1)
    for c in (L - 52, L - 30):
        F.s(ell(c, 0, 6, 5), w=1.1, a=0.75, g='body', lo=1)                         # the chape's openwork
    # the belt strap through the suspension loop, running off diagonally
    strap = np.vstack([seg((L * 0.2 - 40, -w0 / 2 - 90), (L * 0.2 + 30, w0 / 2 + 60), 2),
                       seg((L * 0.2 + 46, w0 / 2 + 60), (L * 0.2 - 24, -w0 / 2 - 90), 2)])
    F.occ(strap, g='body', lo=2)
    F.wash(strap, UMBERW, 0.7, g='body', lo=2)
    F.s(np.vstack([strap, strap[:1]]), w=1.5, g='body', lo=2)
    for k_ in range(3):
        q = np.array([L * 0.2 - 30 + k_ * 22, -w0 / 2 - 76 + k_ * 50])
        F.s(seg(q, q + (14, 0), 2), w=0.9, a=0.6, g='body', lo=2)
    # the dotted hilt standing out of the mouth
    G = sword_fig(dotted=True, L=380.0)
    for p_ in G.parts:
        F.parts.append(dict(p_, P=p_['P'] + np.array([-4.0, 0.0]), lo=4))
    F.parts = [p_ for p_ in F.parts if not (p_['lo'] == 4 and p_['P'][:, 0].min() > 6)]   # only the hilt shows
    F.anchors.update(mouth=(0.0, 0.0), chape=(L, 0.0), hilt=(-40.0, 0.0))
    return F


def scabbard_empty(sk, x, y, s=1.0, f=1, ang=0.0, L=420.0, layer=None):
    """the empty scabbard lying at (x, y) = its mouth, with the dotted hilt of the missing sword. Returns anchors."""
    return _prop(sk, scabbard_empty_fig(L), x, y, s, f, ang, layer)


def _offcut_sole(x0, x1, ytop, ybot, n, seed=5):
    """a thick sole built of leather OFFCUTS, side view: n layers from ytop (under the upper) down to ybot (the
    ground), each layer two or three toe- and heel-pieces (crescents and wedges, rounded at the sole's ends) laid
    end to end with ragged overhangs. Returns ([(polygon, tone, layer index)], stitch polylines)."""
    rng = np.random.default_rng(seed)
    hh = (ybot - ytop) / n
    pieces, stitches = [], []
    tones = ((UMBERW, 0.5), (OCHRE, 0.4), (UMBERW, 0.65), (TERRA, 0.35), (UMBERW, 0.42), (OCHRE, 0.5))
    for k in range(n):
        ya, yb = ytop + k * hh, ytop + (k + 1) * hh
        o0, o1 = rng.uniform(-6, 5), rng.uniform(-5, 7)
        xa, xb = x0 + o0 + k * 1.5, x1 + o1 - k * 2.0
        m = 2 if rng.random() < 0.5 else 3
        cuts = np.sort(rng.uniform(0.25, 0.75, m - 1)) if m == 2 else np.array([0.3, 0.64]) + rng.uniform(-0.05, 0.05, 2)
        edges = [xa] + [xa + (xb - xa) * c for c in cuts] + [xb]
        for j in range(m):
            l, r = edges[j], edges[j + 1]
            sl = rng.uniform(-6, 6)                      # the joints are cut on the slant
            top = np.stack([np.linspace(l + 1.5, r - 1.5, 8), ya + 0.6 + rng.normal(0, 0.6, 8)], 1)
            bot = np.stack([np.linspace(r - 1.5 - sl, l + 1.5 + sl, 8), yb - 0.6 + rng.normal(0, 0.6, 8)], 1)
            P = [top, bot]
            if j == m - 1:                               # the toe end: a rounded crescent edge
                P.insert(1, arc(r - hh * 0.4, (ya + yb) / 2, hh * 0.55, (yb - ya) / 2, -80, 80, 8))
            if j == 0:
                P.append(arc(l + hh * 0.4, (ya + yb) / 2, hh * 0.55, (yb - ya) / 2, 100, 260, 8))
            poly_ = np.vstack(P)
            col, a_ = tones[(k * 3 + j) % len(tones)]
            pieces.append((poly_, col, a_ * rng.uniform(0.85, 1.15), k))
        # a running stitch along the layer's middle
        ym = (ya + yb) / 2 + rng.uniform(-1, 1)
        for xx in np.arange(xa + 10, xb - 10, 11.0):
            stitches.append((np.array([(xx, ym), (xx + 6, ym + 0.4)]), k))
    # thread binding the layers: short vertical stitches across each seam at a few places
    for xx in np.linspace(x0 + 30, x1 - 30, 5):
        for k in range(1, n):
            y_ = ytop + k * hh
            stitches.append((np.array([(xx + rng.uniform(-3, 3), y_ - hh * 0.3), (xx + rng.uniform(-2, 2), y_ + hh * 0.3)]),
                             k))
    return pieces, stitches


def _turnshoe_upper(x0, x1, ys, h):
    """a plain Viking-age turnshoe's upper, side view (heel at x0, toe at x1), standing on y = ys, h tall: the low
    ankle with its toggle strap"""
    L = x1 - x0
    up = _sm((x0 + 4, ys), (x0 - L * 0.03, ys - h * 0.4), (x0 - L * 0.01, ys - h * 0.78), (x0 + L * 0.05, ys - h * 0.86),
             (x0 + L * 0.17, ys - h * 0.78), (x0 + L * 0.29, ys - h * 0.98), (x0 + L * 0.36, ys - h * 0.92),
             (x0 + L * 0.55, ys - h * 0.64), (x0 + L * 0.78, ys - h * 0.4), (x1 - L * 0.04, ys - h * 0.26),
             (x1 + L * 0.01, ys - h * 0.12), (x1 - 2, ys))
    return up


def _turnshoe_inside(L, x0, ys, h):
    """the dark inside of the empty shoe seen through its opening"""
    return np.vstack([_sm((x0 + L * 0.05, ys - h * 0.86), (x0 + L * 0.17, ys - h * 0.78), (x0 + L * 0.29, ys - h * 0.98)),
                      _sm((x0 + L * 0.27, ys - h * 0.86), (x0 + L * 0.16, ys - h * 0.68), (x0 + L * 0.07, ys - h * 0.76))])


def _turnshoe_marks(L, x0, ys, h):
    """the turnshoe's seam and toggle strap as polylines (no round 'eye': a toggle bar across the instep)"""
    return [_sm((x0 + L * 0.06, ys - h * 0.12), (x0 + L * 0.45, ys - h * 0.1), (x0 + L * 0.95, ys - h * 0.08)),
            _sm((x0 + L * 0.3, ys - h * 0.96), (x0 + L * 0.33, ys - h * 0.6), (x0 + L * 0.3, ys - h * 0.3)),
            seg((x0 + L * 0.2, ys - h * 0.56), (x0 + L * 0.4, ys - h * 0.62), 3),
            seg((x0 + L * 0.38, ys - h * 0.7), (x0 + L * 0.42, ys - h * 0.54), 3)]


def thick_shoe_fig(layers=7, ghost=False):
    """Vidar's shoe, side view, toe to +x: a plain leather turnshoe on a very thick sole BUILT OF OFFCUTS: toe- and
    heel-pieces (crescents and wedges, in different leathers) laid end to end in layers, ragged at the edges, held
    with running stitches and binding thread. ghost=True: dotted outline only (the scraps gathering into it).
    ~240 px long. Anchors: sole (centre of the bottom, where it stands), toe, ankle."""
    F = BFig()
    th = 9.0 * layers
    up = _turnshoe_upper(-104, 124, -th, 60)
    if ghost:
        _dash_outline(F, up, closed=False)
        _dash_outline(F, np.array([(-104, -th), (124, -th), (124, 0), (-104, 0)]))
        F.anchors.update(sole=(0.0, 0.0), toe=(124.0, -th), ankle=(-80.0, -th - 60))
        return F
    Pu = np.vstack([up, [(-100, -th)]])
    F.occ(Pu, g='body', lo=1)
    F.wash(Pu, UMBERW, 0.55, g='body', lo=1)
    F.s(up, w=2.2, g='body', lo=1)
    F.wash(_turnshoe_inside(228.0, -104.0, -th, 60.0), DARK, 0.6, g='body', lo=1)
    for P in _turnshoe_marks(228.0, -104.0, -th, 60.0):
        F.s(P, w=1.2, a=0.7, g='body', lo=1)
    pieces, stitches = _offcut_sole(-106, 126, -th, 0, layers)
    for P, col, a_, k in pieces:
        F.occ(P, g='body', lo=0)
        F.wash(P, col, a_, g='body', lo=0)
        F.s(np.vstack([P, P[:1]]), w=1.5, g='body', lo=0)
    for P, k in stitches:
        F.s(P, w=1.0, a=0.75, g='body', lo=0)
    F.anchors.update(sole=(0.0, 0.0), toe=(124.0, -th), ankle=(-80.0, -th - 60))
    return F


def shoe_layers(sk, cx, cy, s, t_upper, lands, layer=30):
    """Vidar's shoe built up as the narration names it (drop-in for ch4_thick_shoe, same arguments): the turnshoe's
    upper inked at t_upper with a dotted guide where the sole will be, then the sole of offcuts one layer at each
    time in lands (from just under the upper down to the ground at cy), each layer's pieces landing together with
    their stitches. Spans x cx-180s .. cx+200s, the sole cy-150s .. cy. Returns anchors (top, sole, toe)."""
    L0 = sk.layer
    sk.on(layer)
    n = max(1, len(lands))
    x0, x1 = cx - 180 * s, cx + 200 * s
    ys = cy - 150 * s
    up = _turnshoe_upper(x0 + 8 * s, x1 - 8 * s, ys, 118 * s)
    sk.at(t_upper)
    Pu = np.vstack([up, [(x0 + 10 * s, ys)]])
    sk.occ(Pu)
    sk.add(up, w=2.6)
    sk.wash(_turnshoe_inside(x1 - x0 - 16 * s, x0 + 8 * s, ys, 118 * s), DARK, 0.6)
    for P in _turnshoe_marks(x1 - x0 - 16 * s, x0 + 8 * s, ys, 118 * s):
        sk.add(P, w=1.4, a=0.75)
    sk.wash(Pu, UMBERW, 0.45)
    sk.at(t_upper + 0.4)
    for q in _dashed_np(np.array([(x0, ys), (x0, cy), (x1, cy), (x1, ys)]), 9 * s, 8 * s):
        sk.add(q, w=1.2, a=0.45, wob=0.05, dur=0.04, adv=0.2)
    pieces, stitches = _offcut_sole(x0, x1, ys, cy, n, seed=9)
    for k, tk in enumerate(lands):
        sk.at(tk)
        for P, col, a_, kk in pieces:
            if kk == k:
                sk.occ(P, dur=0.05)
                sk.add(np.vstack([P, P[:1]]), w=1.7, dur=0.18)
                sk.wash(P, col, a_, dur=0.3)
        sk.at(tk + 0.2)
        for P, kk in stitches:
            if kk == k:
                sk.add(P, w=1.1, a=0.8, dur=0.03, adv=0.1)
    sk.on(L0)
    return dict(top=(cx, ys - 130 * s), sole=(cx, cy), toe=(x1, ys))


def _dashed_np(P, dash, gap):
    R = _resample(np.asarray(P, float), 1.5)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(R, axis=0).T))])
    out, t = [], 0.0
    while t < d[-1]:
        m = (d >= t) & (d <= t + dash)
        if m.sum() >= 2:
            out.append(R[m])
        t += dash + gap
    return out


def cobbler_trim(sk, x, y, s=1.0, ang=0.0, layer=None, knife=True):
    """the cobbler at work (shot 100): a leather sole seen from above at (x, y), its toe-piece being cut away: the
    knife's blade lies across the toe on the cut line, the crescent scrap curling up off the edge, a second scrap
    (the heel-piece) already lying by it, stitch holes round the sole. Returns anchors (sole, scrap, knife_tip)."""
    L0 = sk.layer
    if layer is not None:
        sk.on(layer)
    c = np.array([x, y], float)
    X = lambda P: rot(np.asarray(P, float) * s, (0, 0), ang) + c
    sole = _sm((-200, 0), (-190, -40), (-140, -58), (-60, -50), (20, -54), (100, -70), (160, -60), (196, -30),
               (206, 0), (196, 34), (160, 58), (100, 62), (20, 40), (-60, 42), (-140, 56), (-190, 40), (-200, 0))
    cutx = 150.0
    body = sole[sole[:, 0] < cutx]
    sk.occ(X(body))
    sk.add(X(np.vstack([body, body[:1]])), w=2.2)
    sk.wash(X(body), UMBERW, 0.5)
    for q in _resample(_toward(body, body.mean(0), 0.9), 14.0):
        sk.inkfill(X(ellpoly(q[0], q[1], 1.6, 1.6, 6)), a=0.8, dur=0.02)
    # the toe scrap cut off past the line, nudged away, one corner curling up (its pale flesh side showing)
    toe = sole[sole[:, 0] >= cutx]
    toe = np.vstack([[(cutx, float(np.interp(cutx, body[:len(body) // 2, 0], body[:len(body) // 2, 1])))], toe,
                     [(cutx, float(np.interp(cutx, body[len(body) // 2:, 0][::-1], body[len(body) // 2:, 1][::-1])))]])
    toe = rot(toe, (cutx, 0), -0.14) + np.array([58.0, -10.0])
    sk.occ(X(toe))
    sk.add(X(np.vstack([toe, toe[:1]])), w=1.9)
    sk.wash(X(toe), UMBERW, 0.55)
    tc = toe[np.argmin(toe[:, 1])]
    curl = np.array([tc + (-4, 4), tc + (8, -10), tc + (16, -4), tc + (6, 8)])
    sk.occ(X(curl))
    sk.wash(X(curl), CREAMW, 0.7)
    sk.add(X(_sm(*[tuple(q) for q in curl])), w=1.4)
    # the knife lying along the cut, its edge on the line, the handle running off below the sole
    blade = np.array([(cutx + 2, -70), (cutx + 6, 40), (cutx + 26, 40), (cutx + 22, -40)])
    hd = np.vstack([[(cutx + 6, 40)], [(cutx + 26, 40)], arc(cutx + 18, 150, 13, 18, 0, 180, 10), [(cutx + 5, 150)]])
    if knife:
        for P, col, wa in ((blade, IRON, 0.5), (hd, UMBERW, 0.6)):
            sk.occ(X(P))
            sk.add(X(np.vstack([P, P[:1]])), w=1.8)
            sk.wash(X(P), col, wa)
        sk.add(X(seg((cutx + 9, -44), (cutx + 12, 34), 6)), w=1.0, a=0.5)
        for yy in (80, 120):
            sk.inkfill(X(ellpoly(cutx + 16, yy, 3.0, 3.0, 8)), a=0.85, dur=0.02)
    else:
        sk.add(X(seg((cutx + 3, -60), (cutx + 6, 50), 8)), w=1.2, a=0.6)          # the fresh cut edge
    # the heel-piece trimmed earlier, lying by
    hp = _crescent(np.array([-250.0, 70.0]), 2.6, 34, th=0.5)
    sk.occ(X(hp))
    sk.add(X(np.vstack([hp, hp[:1]])), w=1.6)
    sk.wash(X(hp), UMBERW, 0.55)
    sk.layer = L0
    return dict(sole=tuple(X([(0, 0)])[0]), scrap=tuple(X([(cutx + 50, -10)])[0]), knife_tip=tuple(X([(cutx + 2, -70)])[0]),
                heel=tuple(X([(-250, 70)])[0]))


def thick_shoe(sk, x, y, s=1.0, f=1, ang=0.0, layers=7, ghost=False, layer=None):
    """Vidar's very thick shoe standing at (x, y). Returns anchors."""
    return _prop(sk, thick_shoe_fig(layers, ghost), x, y, s, f, ang, layer)


def balance_fig(tilt=0.0, tear=True, detail=1):
    """the balance (shot 041): a hand-held beam balance hanging from a ring, the beam (~240 px) on a pivot, two
    shallow pans on three cords each; one pan holds a single tear-drop, the other is empty. tilt (radians, +
    lowers the right pan). Origin at the top ring. Anchors: pan_l, pan_r, tear, ring."""
    F = BFig()
    piv = np.array([0.0, 40.0])
    F.s(ell(0, 0, 8, 8), w=2.0, g='body', lo=1)
    F.s(seg((0, 8), piv - [0, 10], 6), w=1.8, g='body', lo=1)
    tri = np.array([piv + [-7, -12], piv + [7, -12], piv + [0, 4]])
    F.occ(tri, g='body', lo=2)
    F.s(np.vstack([tri, tri[:1]]), w=1.6, g='body', lo=2)
    F.wash(tri, GOLDH, 0.6, g='body', lo=2)
    ends = rot(np.array([(-120.0, 40.0), (120.0, 40.0)]), piv, tilt)
    beam = np.vstack([rot(_sm((-120, 37), (0, 35), (120, 37)), piv, tilt), rot(_sm((120, 43), (0, 45), (-120, 43)), piv, tilt)])
    F.occ(beam, g='body', lo=1)
    F.wash(beam, GOLDH, 0.6, g='body', lo=1)
    F.s(np.vstack([beam, beam[:1]]), w=1.8, g='body', lo=1)
    pans = []
    for e in ends:
        for k in (-1, 1):
            F.s(ell(e[0] + k * 0.0, e[1], 2.5, 2.5), w=1.2, g='body', lo=1)
        pc = e + np.array([0, 120])
        for dx in (-34, 0, 34):
            F.s(seg(e, pc + [dx, -6], 10), w=1.0, a=0.85, g='body', lo=0)
        pan = np.vstack([arc(pc[0], pc[1] - 6, 40, 8, 180, 360, 20), _sm((40 + pc[0], pc[1] - 6), (pc[0], pc[1] + 12),
                                                                          (pc[0] - 40, pc[1] - 6))])
        F.occ(pan, g='body', lo=2)
        F.wash(pan, GOLDH, 0.55, g='body', lo=2)
        F.s(np.vstack([pan, pan[:1]]), w=1.8, g='body', lo=2)
        F.s(ell(pc[0], pc[1] - 6, 40, 8), w=1.3, g='body', lo=2)
        pans.append(pc)
    tp = pans[0] + np.array([0, -12])
    if tear:
        D = _sm((0, -14), (5, -5), (6, 2), (0, 7), (-6, 2), (-5, -5), (0, -14)) + tp
        F.occ(D, g='body', lo=3)
        F.wash(D, STONE, 0.35, g='body', lo=3)
        F.wash(D, HIC, 0.4, g='body', lo=3)
        F.s(D, w=1.4, g='body', lo=3)
    F.anchors.update(pan_l=tuple(pans[0]), pan_r=tuple(pans[1]), tear=tuple(tp), ring=(0.0, 0.0))
    return F


def balance(sk, x, y, s=1.0, f=1, ang=0.0, tilt=0.0, tear=True, layer=None):
    """the balance hanging from (x, y). Returns anchors."""
    return _prop(sk, balance_fig(tilt, tear), x, y, s, f, ang, layer)
