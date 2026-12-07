"""People and props for "Eat, My Coat!" (Wisdom Tales). Local coords: feet (standing) or seat (sitting) at y=0,
up is -y, facing +x. Built on the Fig / place machinery of the earlier Wisdom Tales films (figs.py, figs_mg.py).

Arms here take a hand POSITION (x, y) instead of a named pose, so a move eases the hand along a path and the elbow is
solved every frame. The elbow always bends DOWNWARD (below the shoulder-hand line): no elbow lifted to shoulder height
with the forearm hanging, no square L (Jaspreet, Dec 4 2026). Faces: surprise is eyes going wide (dots become open
circles) with brows jumping up and a small open O; never spirals, stars or sweat."""
import math
import numpy as np
import figs
from figs import Fig, place
from figs_mg import person, _hand, _foot, _headwear, SKINS
from figs_ag import _dark_beard
from ink2 import seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot

# palette (story plan section 5)
DUSTB = (179, 155, 122)        # the work cloak
DUSTP = (228, 216, 194)        # pale dust: his sleeves, the puff
INDIGO = (47, 74, 122)         # the fine coat
FUR = (243, 234, 216)          # its trim
SAFFG = (224, 169, 58)         # the host's robe
LANT = (244, 207, 122)         # lantern gold
SAGE = (143, 165, 138)         # the servant
SOUP = (224, 142, 60)          # warm orange lentil soup
DIMG = (207, 198, 184)         # the dim end of the hall
SHIRT = (238, 228, 206)        # Nasruddin's plain shirt under the coat
TURBW = (247, 244, 236)        # his big white turban
SKIN_N = (212, 168, 128)
SKIN_H = (206, 158, 116)
SKIN_S = (196, 148, 108)
GUESTS = [  # robe, head kind, head colour, beard, skin
    ((172, 170, 186), 'turban', (226, 222, 214), 'grey', SKINS[1]),     # grey-blue man
    ((178, 172, 120), 'veil', (196, 190, 150), None, SKINS[2]),         # olive woman
    ((214, 196, 160), 'turban', (236, 230, 216), 'white', SKINS[3]),    # sand old man
    ((196, 160, 164), 'turban', (232, 224, 212), 'short', SKINS[0]),    # grey-rose man
]


# ------------------------------------------------------------------ arms
def _ik(sh, hand, L1, L2):
    """elbow for a shoulder and hand: of the two solutions, the one BELOW the shoulder-hand line (larger y side);
    when the hand is above the shoulder the elbow still sits lower than the hand"""
    sx, sy = sh
    hx, hy = hand
    dx, dy = hx - sx, hy - sy
    d = max(1.0, math.hypot(dx, dy))
    if d > L1 + L2 - 0.5:                      # out of reach: stretch to a nearly straight arm toward the hand
        k = (L1 + L2 - 0.5) / d
        hx, hy = sx + dx * k, sy + dy * k
        dx, dy, d = hx - sx, hy - sy, L1 + L2 - 0.5
    a = math.atan2(dy, dx)
    c = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    b = math.acos(max(-1.0, min(1.0, c)))
    e1 = (sx + L1 * math.cos(a + b), sy + L1 * math.sin(a + b))
    e2 = (sx + L1 * math.cos(a - b), sy + L1 * math.sin(a - b))
    # side of the line: cross product sign; "below" = the elbow with the larger y relative to the line's midpoint
    mid = ((sx + hx) / 2, (sy + hy) / 2)
    e = e1 if e1[1] - mid[1] >= e2[1] - mid[1] else e2
    return e, (hx, hy)


def _band_poly(p, q, w0, w1):
    v = np.array(q, float) - np.array(p, float)
    n = np.array([-v[1], v[0]]) / max(1e-6, np.linalg.norm(v))
    return (np.array(p) + n * w0, np.array(q) + n * w1, np.array(q) - n * w1, np.array(p) - n * w0)


def arm(F, sh, hand, col, skin, lo=3, w=16, wide=False, cuff=None, wet=0.0, patch=False, dust=False, L1=78.0, L2=74.0,
        grip=False, show_hand=True, hand_lo=None):
    """one arm from shoulder sh to hand (x, y). wide: the coat's wide sleeve, hanging below the forearm and ending in
    a fur cuff (cuff colour) that reaches past the hand, so the cuff can go in a bowl and the hand stays dry.
    wet 0..1: the orange soup stain climbing the cuff's lower edge."""
    (ex, ey), (hx, hy) = _ik(sh, hand, L1, L2)
    sx, sy = sh
    u = np.array([hx - ex, hy - ey], float)
    ul = max(1e-6, np.linalg.norm(u))
    u /= ul
    n = np.array([-u[1], u[0]])
    if n[1] < 0:            # n points to the lower side of the forearm
        n = -n
    # upper arm
    a1, e1, e2, a2 = _band_poly((sx, sy), (ex, ey), w, w * 0.92)
    if not wide:
        f1, h1, h2, f2 = _band_poly((ex, ey), (hx, hy), w * 0.92, w * 0.72)
        up = smooth(tuple(a1), tuple((e1 + f1) / 2), tuple(h1))
        lo_ = smooth(tuple(h2), tuple((e2 + f2) / 2), tuple(a2))
        sl = np.vstack([up, lo_])
        F.occ(sl, lo=lo)
        F.s(up, w=2.6, lo=lo)
        F.s(lo_, w=2.6, lo=lo)
        F.s(seg(h1, h2), w=1.8, lo=lo)
        F.wash(sl, col, 0.5, lo=lo)
        if dust:
            F.wash(sl, DUSTP, 0.35, lo=lo)
        if patch:        # a patch at the elbow
            c = np.array([ex, ey])
            P = np.array([c + (-12, -10), c + (12, -12), c + (13, 10), c + (-11, 11)])
            F.s(np.vstack([P, P[:1]]), w=1.4, a=0.8, lo=lo)
            F.wash(P, (150, 126, 96), 0.45, lo=lo)
            for k in range(3):
                F.s(seg(P[0] + (3 + 7 * k, 0), P[0] + (4 + 7 * k, 3)), w=1.0, a=0.6, lo=lo)
        if show_hand:
            _hand(F, hx + 2 * (1 if u[0] >= 0 else -1), hy, skin, grip=grip, lo=lo if hand_lo is None else hand_lo)
        return (ex, ey)
    # ---- the wide coat sleeve: forearm top edge to the wrist, the cuff opening past the hand, the lower edge hanging
    ext = 22.0
    hang = 34.0 * min(1.0, max(0.25, (0.95 - abs(u[1])) / 0.55))   # a hanging arm's sleeve falls as a tube
    top_w = w * 0.95
    wt = np.array([hx, hy]) - n * top_w * 0.8 + u * ext                 # top of the cuff opening, past the hand
    wb = np.array([hx, hy]) + n * (top_w + hang) + u * (ext - 8)        # bottom of the cuff opening, hanging lower
    et = np.array([ex, ey]) - n * w * 0.9
    eb = np.array([ex, ey]) + n * w * 1.1
    top = smooth(tuple(a1), tuple((e1 + et) / 2), tuple(et + u * 10), tuple(wt))
    bot = smooth(tuple(wb), tuple(eb + u * 30 + n * hang * 0.45), tuple(eb), tuple(a2))
    sl = np.vstack([top, bot])
    # the hand shows just past the cuff's upper part (drawn first, the cuff overlaps its wrist)
    if show_hand:
        _hand(F, hx + u[0] * (ext + 2), hy + u[1] * (ext + 2) - 2, skin, grip=grip, lo=lo)
    F.occ(sl, lo=lo + 1)
    F.s(top, w=2.6, lo=lo + 1)
    F.s(bot, w=2.6, lo=lo + 1)
    F.wash(sl, col, 0.62, lo=lo + 1)
    F.s(smooth(tuple(et + u * 8), tuple(et + u * 30 + n * 18), tuple(wb - u * 6 - n * 10)), w=1.3, a=0.5, lo=lo + 1)
    # fur cuff: a soft cream band along the opening, short strokes
    cw = 15.0
    c_out = smooth(tuple(wt), tuple((wt + wb) / 2 + u * 4), tuple(wb))
    c_in = smooth(tuple(wt - u * cw), tuple((wt + wb) / 2 + u * 4 - u * cw), tuple(wb - u * cw))
    C = np.vstack([c_out, c_in[::-1]])
    F.occ(C, lo=lo + 2)
    F.wash(C, cuff or FUR, 0.9, lo=lo + 2)
    F.s(c_out, w=2.0, lo=lo + 2)
    F.s(c_in, w=1.4, a=0.7, lo=lo + 2)
    for k in range(9):
        f = (k + 0.5) / 9
        p = wt + (wb - wt) * f + u * 2
        F.s(seg(p - u * 4, p - u * (cw - 2) + n * 2), w=1.0, a=0.45, lo=lo + 2)
    if wet > 0.01:        # the orange stain climbs from the bottom of the cuff
        k = min(1.0, wet)
        b0 = wb
        t0 = wb + (wt - wb) * (0.55 * k)
        S = np.array([b0 + u * 2, t0 + u * 2, t0 - u * (cw + 2), b0 - u * (cw + 2) + n * 2])
        F.wash(S, SOUP, 0.85, lo=lo + 2)
        if k > 0.5:
            S2 = np.array([b0 - u * cw, b0 - u * (cw + 26 * (k - 0.5)), b0 - u * (cw + 20 * (k - 0.5)) - n * 18, b0 - u * cw - n * 22])
            F.wash(S2, SOUP, 0.55, lo=lo + 1)
    return (ex, ey), tuple(wb), tuple(wt)


# ------------------------------------------------------------------ heads
def head(F, cx, cy, rx, ry, skin, eyes='open', mouth='flat', brow='soft', blush=0.0, lo=2, flip=False, nose=1.0):
    """a side-view head facing +x (or -x with flip about cx)."""
    g = 'head'
    n0 = len(F.parts)
    F.occ(ellpoly(cx, cy, rx + 1, ry + 1), g=g, lo=lo)
    F.s(arc(cx, cy, rx, ry, 300, 98), w=3.2, g=g, lo=lo)
    top = (cx + rx * math.cos(math.radians(300)), cy + ry * math.sin(math.radians(300)))
    jaw = (cx + rx * math.cos(math.radians(98)), cy + ry * math.sin(math.radians(98)))
    prof = smooth(top, (cx + rx * 1.0, cy - ry * 0.5), (cx + rx * 1.06, cy - ry * 0.1), (cx + rx * (1.06 + 0.26 * nose), cy + ry * 0.16),
                  (cx + rx * 1.08, cy + ry * 0.3), (cx + rx * 1.1, cy + ry * 0.44), (cx + rx * 1.04, cy + ry * 0.66),
                  (cx + rx * 0.84, cy + ry * 0.92), (cx + rx * 0.46, cy + ry * 1.02), jaw)
    F.s(prof, w=3.2, g=g, lo=lo)
    face = np.vstack([arc(cx, cy, rx, ry, 300, 98), prof[::-1]])
    F.wash(face, skin, 0.38, g=g, lo=lo)
    if blush > 0.01:     # warm red rising from the collar to the ears (the host's laugh)
        k = min(1.0, blush)
        yb = cy + ry * 1.1 - ry * 1.5 * k
        Q = np.array([(cx - rx * 0.5, cy + ry * 1.1), (cx + rx * 1.1, cy + ry * 1.1), (cx + rx * 1.1, yb), (cx - rx * 0.5, yb)])
        F.wash(Q, (226, 110, 96), 0.5 * k, g=g, lo=lo)
        F.wash(ellpoly(cx - rx * 0.1, cy + ry * 0.1, rx * 0.3, ry * 0.4), (226, 100, 90), 0.45 * k, g=g, lo=lo)
    # ear
    F.s(arc(cx - rx * 0.12, cy + ry * 0.05, rx * 0.2, ry * 0.3, -100, 120), w=2.2, g=g, lo=lo)
    F.s(arc(cx - rx * 0.1, cy + ry * 0.06, rx * 0.09, ry * 0.14, -80, 90), w=1.4, g=g, lo=lo)
    ex, ey = cx + rx * 0.66, cy - ry * 0.1
    if eyes == 'open':
        F.s(arc(ex, ey, rx * 0.12, ry * 0.08, 200, 340), w=2.0, g=g, lo=lo)
        F.s(ell(ex + rx * 0.02, ey + 1.5, 2.2, 2.4), w=3.0, g=g, lo=lo)
    elif eyes == 'wide':          # an open circle with a small pupil: big natural surprise
        F.occ(ellpoly(ex, ey - 1, rx * 0.19, ry * 0.18), g=g, lo=lo)
        F.wash(ellpoly(ex, ey - 1, rx * 0.18, ry * 0.17), (252, 250, 246), 0.9, g=g, lo=lo)
        F.s(ell(ex, ey - 1, rx * 0.19, ry * 0.18), w=2.2, g=g, lo=lo)
        F.ink(ellpoly(ex + rx * 0.05, ey - 1, 2.4, 2.6), g=g, lo=lo, a=1.0)
    elif eyes == 'look':          # the same eye, pupil at the front (looking along)
        F.s(arc(ex, ey, rx * 0.12, ry * 0.08, 200, 340), w=2.0, g=g, lo=lo)
        F.s(ell(ex + rx * 0.08, ey + 1.5, 2.2, 2.4), w=3.0, g=g, lo=lo)
    elif eyes == 'down':
        F.s(arc(ex, ey - 2, rx * 0.13, ry * 0.07, 20, 160), w=2.2, g=g, lo=lo)
        F.s(seg((ex - rx * 0.1, ey + 3), (ex + rx * 0.12, ey + 4)), w=1.4, a=0.8, g=g, lo=lo)
    elif eyes == 'closed':
        F.s(arc(ex, ey, rx * 0.13, ry * 0.07, 10, 170), w=2.2, g=g, lo=lo)
    elif eyes == 'happy':         # pressed to happy arcs (laughing)
        F.s(arc(ex, ey + 3, rx * 0.15, ry * 0.12, 200, 340), w=2.6, g=g, lo=lo)
    bx, by = ex, ey - ry * 0.26
    if brow == 'soft':
        F.s(arc(bx, by + 6, rx * 0.2, 7, 225, 320), w=2.2, g=g, lo=lo)
    elif brow == 'up':            # jumped high
        F.s(arc(bx, by - 6, rx * 0.22, 9, 215, 325), w=2.4, g=g, lo=lo)
    elif brow == 'flat':
        F.s(seg((bx - rx * 0.2, by + 2), (bx + rx * 0.2, by + 2)), w=2.4, g=g, lo=lo)
    elif brow == 'arch':          # one brow up, curious: a higher, tighter arc
        F.s(arc(bx + 1, by - 2, rx * 0.17, 10, 205, 330), w=2.4, g=g, lo=lo)
    elif brow == 'kind':
        F.s(arc(bx, by + 4, rx * 0.2, 6, 215, 300), w=2.0, g=g, lo=lo)
    mx, my = cx + rx * 0.92, cy + ry * 0.52
    if mouth == 'smile':
        F.s(arc(mx - rx * 0.18, my - ry * 0.12, rx * 0.2, ry * 0.12, 20, 120), w=2.2, g=g, lo=lo)
        F.s(arc(cx + rx * 0.55, cy + ry * 0.22, rx * 0.12, ry * 0.12, 200, 280), w=1.4, a=0.7, g=g, lo=lo)
    elif mouth == 'small':        # a small pleased smile
        F.s(arc(mx - rx * 0.12, my - ry * 0.08, rx * 0.13, ry * 0.08, 30, 120), w=2.0, g=g, lo=lo)
    elif mouth == 'flat':
        F.s(seg((mx - rx * 0.22, my), (mx + rx * 0.08, my)), w=2.0, g=g, lo=lo)
    elif mouth == 'O':            # a small open O
        F.s(ell(mx - rx * 0.06, my + 3, rx * 0.09, ry * 0.11), w=2.2, g=g, lo=lo)
        F.ink(ellpoly(mx - rx * 0.06, my + 3, rx * 0.05, ry * 0.07), g=g, lo=lo, a=0.85)
    elif mouth == 'open':
        F.s(ell(mx - rx * 0.04, my + 2, rx * 0.11, ry * 0.12), w=2.4, g=g, lo=lo)
        F.ink(ellpoly(mx - rx * 0.04, my + 2, rx * 0.08, ry * 0.09), g=g, lo=lo, a=0.85)
    elif mouth == 'laugh':        # a wide curved open laugh
        P = np.vstack([smooth((mx - rx * 0.34, my - ry * 0.06), (mx - rx * 0.06, my - ry * 0.02), (mx + rx * 0.14, my - ry * 0.1)),
                       smooth((mx + rx * 0.14, my - ry * 0.1), (mx + rx * 0.02, my + ry * 0.22), (mx - rx * 0.2, my + ry * 0.24),
                              (mx - rx * 0.34, my - ry * 0.06))])
        F.occ(P, g=g, lo=lo)
        F.s(P, w=2.4, g=g, lo=lo)
        F.wash(P, (150, 60, 60), 0.6, g=g, lo=lo)
        F.s(arc(cx + rx * 0.5, cy + ry * 0.26, rx * 0.14, ry * 0.12, 200, 290), w=1.4, a=0.7, g=g, lo=lo)
    elif mouth == 'talk':
        F.s(ell(mx - rx * 0.06, my + 1, rx * 0.1, ry * 0.06), w=2.2, g=g, lo=lo)
    if flip:
        for p in F.parts[n0:]:
            p['P'] = np.stack([2 * cx - p['P'][:, 0], p['P'][:, 1]], 1)
    return n0


def round_beard(F, cx, cy, rx, ry, lo=3, col=(222, 226, 232)):
    """Nasruddin's round white beard: full and round, not long"""
    g = 'head'
    P = smooth((cx + rx * 0.3, cy + ry * 0.5), (cx + rx * 0.7, cy + ry * 0.72), (cx + rx * 1.06, cy + ry * 0.6),
               (cx + rx * 1.16, cy + ry * 1.02), (cx + rx * 1.0, cy + ry * 1.5), (cx + rx * 0.62, cy + ry * 1.78),
               (cx + rx * 0.16, cy + ry * 1.6), (cx - rx * 0.16, cy + ry * 1.1), (cx - rx * 0.14, cy + ry * 0.6),
               (cx + rx * 0.3, cy + ry * 0.5))
    F.occ(P, g=g, lo=lo)
    F.s(P, w=2.4, g=g, lo=lo)
    F.wash(P, col, 0.4, g=g, lo=lo)
    for k in range(4):
        x0 = cx + rx * (0.1 + 0.22 * k)
        F.s(arc(x0, cy + ry * 1.2, rx * 0.16, ry * 0.22, 20, 160), w=1.2, a=0.5, g=g, lo=lo)
    F.s(smooth((cx + rx * 0.66, cy + ry * 0.42), (cx + rx * 1.0, cy + ry * 0.46), (cx + rx * 1.18, cy + ry * 0.62)), w=2.4,
        g=g, lo=lo)


def big_turban(F, cx, cy, rx, ry, col=TURBW, lo=4, size=1.22, jewel=None):
    """a big round wrapped turban (Nasruddin's is a little too large for him); jewel: a small coloured dot in front"""
    g = 'head'
    s = size
    P = smooth((cx - rx * 0.95 * s, cy - ry * 0.15), (cx - rx * 1.12 * s, cy - ry * 0.75 * s), (cx - rx * 0.55 * s, cy - ry * 1.4 * s),
               (cx + rx * 0.45 * s, cy - ry * 1.42 * s), (cx + rx * 1.1 * s, cy - ry * 0.9 * s), (cx + rx * 1.0, cy - ry * 0.32),
               (cx + rx * 0.1, cy - ry * 0.4), (cx - rx * 0.95 * s, cy - ry * 0.15))
    F.occ(P, g=g, lo=lo)
    F.s(P, w=2.6, g=g, lo=lo)
    for k in range(4):
        F.s(smooth((cx - rx * 0.95 * s, cy - ry * (0.3 + 0.24 * k) * s), (cx, cy - ry * (0.62 + 0.24 * k) * s),
                   (cx + rx * 1.0 * s, cy - ry * (0.5 + 0.2 * k) * s)), w=1.4, a=0.55, g=g, lo=lo)
    F.wash(P, col, 0.6, g=g, lo=lo)
    F.wash(P, (200, 196, 190), 0.12, g=g, lo=lo)
    if jewel:
        jx, jy = cx + rx * 0.82, cy - ry * 0.72 * s
        F.wash(ellpoly(jx, jy, 5, 6), jewel, 0.95, g=g, lo=lo)
        F.s(ell(jx, jy, 5, 6), w=1.6, g=g, lo=lo)


# ------------------------------------------------------------------ bodies
SH_STAND = (12, -246)
SH_SIT = (12, -188)
HEAD_STAND = (10, -298)
HEAD_SIT = (10, -240)


def _strip_head(F):
    F.parts = [p for p in F.parts if p['g'] != 'head']


def _neck(F, hy0):
    F.s(seg((4, hy0 + 30), (4, hy0 + 46)), w=2.2, g='head', lo=2)
    F.s(seg((24, hy0 + 28), (26, hy0 + 44)), w=2.2, g='head', lo=2)


def _long_coat(F, hem=-14, seated=False, cuffsleeve=None):
    """the fine coat over the body: indigo to the ankle, a fur band at the collar and down the front edge"""
    if seated:
        back = smooth((-6, -200), (-28, -176), (-36, -130), (-38, -80), (-40, -40))
        front = smooth((26, -196), (38, -170), (42, -130), (44, -96), (48, -60))
        body = np.vstack([back, smooth((-40, -40), (4, -30), (48, -60)), front[::-1], [(12, -208)]])
    else:
        back = smooth((-4, -254), (-28, -206), (-36, -130), (-46, -60), (-50, hem))
        front = smooth((28, -250), (40, -200), (44, -130), (52, -60), (58, hem))
        body = np.vstack([back, smooth((-50, hem), (4, hem + 6), (58, hem)), front[::-1], [(14, -264)]])
    F.occ(body, lo=1)
    F.s(back, w=3.2, lo=1)
    F.s(front, w=3.2, lo=1)
    F.wash(body, INDIGO, 0.62, lo=1)
    if not seated:
        F.s(smooth((-50, hem), (4, hem + 6), (58, hem)), w=2.8, lo=1)
        F.s(smooth((-10, -150), (-16, -80), (-22, hem + 6)), w=1.4, a=0.5, lo=1)
    # fur: collar and the front edge, short cream strokes
    fe = front if not seated else front
    if seated:
        band = smooth((24, -196), (34, -170), (38, -130), (40, -96), (44, -62))
    else:
        band = smooth((26, -250), (36, -200), (40, -130), (48, -60), (54, hem))
    B = np.vstack([band, (band + np.array([-14, 0]))[::-1]])
    F.occ(B, lo=2)
    F.wash(B, FUR, 0.95, lo=2)
    F.s(band + np.array([-14, 0]), w=1.4, a=0.7, lo=2)
    for k in range(0, len(band), 3):
        p = band[k]
        F.s(seg(p + (-2, 0), p + (-11, 3)), w=1.0, a=0.45, lo=2)
    yb = -208 if seated else -266
    col = smooth((-14, yb + 18), (-6, yb + 4), (12, yb), (30, yb + 6), (34, yb + 20), (14, yb + 26), (-8, yb + 28), (-14, yb + 18))
    F.occ(col, lo=2)
    F.wash(col, FUR, 0.95, lo=2)
    F.s(col, w=1.8, lo=2)
    for k in range(6):
        x = -8 + 7 * k
        F.s(seg((x, yb + 8), (x + 2, yb + 18)), w=1.0, a=0.45, lo=2)


def standing(who, stride=0.0, lift=(0.0, 0.0), near=None, far=None, eyes='open', mouth='flat', brow='soft', blush=0.0,
             hflip=False, hoe=False, wet=0.0, cuff_in=None):
    """who: 'nas_work' | 'nas_coat' | 'host' | 'servant'. near/far: hand positions (x, y) or None (hanging)."""
    if who == 'nas_work':
        F = person(dress='wrap', col=DUSTB, col2=None, head=None, beard=None, skin=SKIN_N, stride=stride, lift=lift,
                   arm=None, far_arm=None, girth=0.95, who='tanzan')
    elif who == 'nas_coat':
        F = person(dress='wrap', col=SHIRT, col2=None, head=None, beard=None, skin=SKIN_N, stride=stride, lift=lift,
                   arm=None, far_arm=None, girth=0.95, who='tanzan')
        _long_coat(F)
    elif who == 'host':
        F = person(dress='kurta', col=SAFFG, col2=(232, 220, 196), head=None, beard=None, skin=SKIN_H, stride=stride,
                   lift=lift, arm=None, far_arm=None, girth=1.16, who='tanzan')
        _host_band(F)
    elif who == 'servant':
        F = person(dress='kurta', col=SAGE, col2=(214, 216, 200), head=None, beard=None, skin=SKIN_S, stride=stride,
                   lift=lift, arm=None, far_arm=None, girth=0.86, who='tanzan', h=1.0)
        S = np.array([(-26, -158), (34, -156), (35, -142), (-27, -144)], float)
        F.occ(S, lo=1)
        F.s(np.vstack([S, S[:1]]), w=2.0, lo=1)
        F.wash(S, (196, 176, 120), 0.7, lo=1)
    _strip_head(F)
    sh = SH_STAND
    nearh = near if near is not None else (30, -132)
    farh = far if far is not None else (24, -136)
    col, skin, wide = _cols(who)
    # far arm, behind the body
    n0 = len(F.parts)
    if who == 'nas_coat':
        arm(F, sh, farh, col, skin, lo=-2, wide=True)
    else:
        arm(F, sh, farh, col, skin, lo=-2, dust=(who == 'nas_work'))
    for p in F.parts[n0:]:
        p['P'] = p['P'] + np.array([-12, 3])
    # near arm
    if who == 'nas_coat':
        arm(F, sh, nearh, col, skin, lo=4, wide=True, wet=wet)
    elif who == 'servant':
        arm(F, sh, nearh, col, skin, lo=4)
        _cloth_over(F, sh, nearh)
    else:
        arm(F, sh, nearh, col, skin, lo=4, patch=(who == 'nas_work'), dust=(who == 'nas_work'))
    if hoe:
        _hoe(F, nearh)
    # head
    _neck(F, HEAD_STAND[1] - 30)
    _who_head(F, who, HEAD_STAND, eyes, mouth, brow, blush, hflip)
    return F


def _cols(who):
    return {'nas_work': (DUSTB, SKIN_N, False), 'nas_coat': (INDIGO, SKIN_N, True), 'nas_shirt': (SHIRT, SKIN_N, False),
            'host': (SAFFG, SKIN_H, False), 'servant': (SAGE, SKIN_S, False)}.get(who, ((180, 180, 180), SKINS[0], False))


def _host_band(F, seated=False):
    """the host's wide embroidered front band and its narrow fur edge at the collar"""
    if seated:
        band = smooth((22, -196), (32, -170), (36, -130), (38, -100), (40, -70))
        yb = -208
    else:
        band = smooth((24, -250), (34, -200), (38, -140), (40, -100))
        yb = -266
    B = np.vstack([band, (band + np.array([-16, 0]))[::-1]])
    F.occ(B, lo=2)
    F.wash(B, (196, 96, 60), 0.6, lo=2)
    F.s(band + np.array([-16, 0]), w=1.4, a=0.8, lo=2)
    F.s(band, w=1.6, a=0.9, lo=2)
    for k in range(1, len(band) - 1, 4):
        p = band[k] + np.array([-8, 0])
        F.s(ell(p[0], p[1], 3, 3), w=1.2, a=0.7, lo=2)
    col = smooth((-10, yb + 16), (0, yb + 6), (14, yb + 4), (28, yb + 10), (26, yb + 18), (10, yb + 20), (-10, yb + 16))
    F.occ(col, lo=3)
    F.wash(col, FUR, 0.95, lo=3)
    F.s(col, w=1.6, lo=3)
    for k in range(5):
        F.s(seg((-4 + 7 * k, yb + 8), (-3 + 7 * k, yb + 16)), w=0.9, a=0.45, lo=3)


def _cloth_over(F, sh, hand):
    """the servant's folded white cloth over his near forearm"""
    (ex, ey), (hx, hy) = _ik(sh, hand, 78.0, 74.0)
    m = np.array([(ex * 0.45 + hx * 0.55), (ey * 0.45 + hy * 0.55)])
    P = np.array([m + (-10, -14), m + (12, -16), m + (16, 30), m + (6, 34), m + (-6, 26)])
    F.occ(P, lo=6)
    F.s(np.vstack([P, P[:1]]), w=1.8, lo=6)
    F.wash(P, (250, 248, 240), 0.8, lo=6)
    F.s(seg(m + (2, -12), m + (6, 30)), w=1.0, a=0.5, lo=6)


def _hoe(F, hand):
    """the hoe over his shoulder: the handle rests on the shoulder, the near hand steadies it in front"""
    hx, hy = hand
    p0 = np.array([hx + 20, hy - 22])
    sh = np.array([10, -252])
    d = (sh - p0) / np.linalg.norm(sh - p0)
    p1 = sh + d * 190
    F.s(seg(tuple(p0), tuple(p1)), w=3.2, lo=5)
    F.s(seg(tuple(p0 + (0, 4)), tuple(p1 + (0, 4))), w=1.4, a=0.6, lo=5)
    blade = np.array([p1, p1 + (-6, 34), p1 + (24, 40), p1 + (22, 8)])
    F.occ(blade, lo=5)
    F.s(np.vstack([blade, blade[:1]]), w=2.4, lo=5)
    F.wash(blade, (150, 150, 156), 0.7, lo=5)


def hoe_items(x, y, L=20, a=1.0):
    """the hoe leaning against a wall: handle up to the right, blade on the ground"""
    out = []
    p0 = np.array([x, y - 4])
    p1 = np.array([x + 70, y - 230])
    out.append(('s', seg(tuple(p0), tuple(p1)), 3.0, a, L))
    blade = np.array([p0 + (-26, 2), p0 + (-24, -26), p0 + (8, -24), p0 + (10, 2)])
    out.append(('w', blade, (150, 150, 156), 0.7 * a, L))
    out.append(('s', np.vstack([blade, blade[:1]]), 2.2, a, L))
    return out


def _who_head(F, who, hc, eyes, mouth, brow, blush, hflip):
    hx, hy = hc
    rx, ry = 29, 33
    if who.startswith('nas'):
        head(F, hx, hy, rx, ry, SKIN_N, eyes, mouth, brow, blush, lo=2, flip=hflip)
        n0 = len(F.parts)
        round_beard(F, hx, hy, rx, ry)
        big_turban(F, hx, hy, rx, ry)
        _flip(F, n0, hx, hflip)
    elif who == 'host':
        head(F, hx, hy, rx, ry, SKIN_H, eyes, mouth, brow, blush, lo=2, flip=hflip, nose=0.9)
        n0 = len(F.parts)
        _dark_beard(F, hx, hy, rx, ry, lo=3)
        big_turban(F, hx, hy, rx, ry, col=(244, 236, 220), size=1.0, jewel=(196, 52, 64))
        _flip(F, n0, hx, hflip)
    elif who == 'servant':
        head(F, hx, hy, rx * 0.95, ry, SKIN_S, eyes, mouth, brow, blush, lo=2, flip=hflip, nose=1.1)
        n0 = len(F.parts)
        _headwear(F, hx, hy, rx * 0.95, ry, 'cap', (112, 134, 104), lo=3)
        _flip(F, n0, hx, hflip)


def _flip(F, n0, cx, on):
    if not on:
        return
    for p in F.parts[n0:]:
        p['P'] = np.stack([2 * cx - p['P'][:, 0], p['P'][:, 1]], 1)


# ------------------------------------------------------------------ seated
def _legs_cross(F, col, skin):
    legs = smooth((-30, -70), (-62, -48), (-70, -14), (-44, 2), (40, 4), (118, 2), (136, -14), (128, -36), (96, -54),
                  (50, -66), (30, -74))
    F.occ(legs)
    F.s(smooth((-30, -70), (-62, -48), (-70, -14), (-44, 2)), w=3.0)
    F.s(smooth((-44, 2), (40, 4), (118, 2), (136, -14), (128, -36), (96, -54)), w=3.0)
    F.s(smooth((-34, -28), (30, -22), (108, -18)), w=1.5, a=0.55)
    F.wash(legs, col, 0.5)
    foot = smooth((58, -46), (80, -54), (102, -50), (110, -40), (92, -34), (68, -36), (58, -46))
    F.occ(foot, lo=1)
    F.s(foot, w=2.4, lo=1)
    F.wash(foot, skin, 0.42, lo=1)


def _legs_stool(F, col, skin, h=48):
    """sitting on a low stool (seat at y=0): thigh forward, shin down to the floor at y=h, a sandal"""
    th = np.vstack([smooth((-30, -60), (20, -64), (70, -52), (96, -30)), smooth((96, -30), (90, -4), (40, 2), (-30, 2))])
    F.occ(th)
    F.s(smooth((-30, -60), (20, -64), (70, -52), (96, -30)), w=3.0)
    F.s(smooth((96, -30), (90, -4), (40, 2), (-30, 2)), w=2.6)
    F.wash(th, col, 0.5)
    for (x, l) in ((70, 0), (52, 6)):
        F.s(seg((x + 10, -6), (x + 14, h - 6)), w=2.2, lo=-1 if l else 0)
        F.s(seg((x + 28, -10), (x + 28, h - 6)), w=2.2, lo=-1 if l else 0)
        F.wash(np.array([(x + 10, -6), (x + 28, -10), (x + 28, h - 6), (x + 14, h - 6)]), skin, 0.4, lo=-1 if l else 0)
        P = smooth((x + 6, h - 8), (x + 4, h), (x + 24, h + 1), (x + 42, h), (x + 44, h - 4), (x + 28, h - 8))
        F.occ(P, lo=-1 if l else 0)
        F.s(P, w=2.2, lo=-1 if l else 0)
        F.wash(P, skin, 0.4, lo=-1 if l else 0)


def seated(who, legs='cross', near=None, far=None, eyes='open', mouth='flat', brow='soft', blush=0.0, hflip=False,
           wet=0.0, guest=0, stool_h=48):
    """who: 'nas_work' | 'nas_coat' | 'nas_shirt' | 'host' | 'guest' (guest index picks the colours)"""
    F = Fig()
    if who == 'guest':
        col, hk, hcol, beard, skin = GUESTS[guest]
    else:
        col, skin, _w = _cols(who)
    gcol = SHIRT if who in ('nas_coat', 'nas_shirt') else col
    if legs == 'cross':
        _legs_cross(F, INDIGO if who == 'nas_coat' else (col if who != 'nas_shirt' else (200, 186, 160)), skin)
    else:
        _legs_stool(F, gcol, skin, stool_h)
    # torso
    back = smooth((-6, -200), (-26, -176), (-32, -130), (-32, -90), (-30, -60))
    front = smooth((26, -196), (36, -170), (40, -130), (40, -96), (44, -60))
    torso = np.vstack([back, smooth((-30, -60), (8, -54), (44, -60)), front[::-1], [(12, -206)]])
    F.occ(torso)
    F.s(back, w=3.0)
    F.s(front, w=3.0)
    F.wash(np.vstack([back, front[::-1]]), gcol, 0.5)
    if who == 'nas_work':
        F.wash(np.vstack([back, front[::-1]]), DUSTP, 0.2)
    if who == 'nas_coat':
        _long_coat(F, seated=True)
    if who == 'host':
        _host_band(F, seated=True)
    if who == 'nas_shirt':
        F.s(seg((26, -190), (30, -150)), w=1.4, a=0.7)
    sh = SH_SIT
    nearh = near if near is not None else (64, -112)
    farh = far if far is not None else (56, -116)
    acol = gcol if who != 'nas_coat' else INDIGO
    n0 = len(F.parts)
    arm(F, sh, farh, acol, skin, lo=-2, wide=(who == 'nas_coat'), dust=(who == 'nas_work'))
    for p in F.parts[n0:]:
        p['P'] = p['P'] + np.array([-12, 3])
    arm(F, sh, nearh, acol, skin, lo=4, wide=(who == 'nas_coat'), wet=wet, dust=(who == 'nas_work'),
        patch=(who == 'nas_work'))
    _neck(F, HEAD_SIT[1] - 30)
    if who == 'guest':
        hx, hy = HEAD_SIT
        head(F, hx, hy, 29, 33, skin, eyes, mouth, brow, blush, lo=2, flip=hflip)
        n1 = len(F.parts)
        if beard == 'white':
            round_beard(F, hx, hy, 29, 33)
        elif beard:
            _dark_beard(F, hx, hy, 29, 33, lo=3, grey=0.8 if beard == 'grey' else 0.3)
        if hk == 'veil':
            _headwear(F, hx, hy, 29, 33, 'veil', hcol, lo=3)
        else:
            big_turban(F, hx, hy, 29, 33, col=hcol, size=0.98)
        _flip(F, n1, hx, hflip)
    else:
        _who_head(F, 'nas' if who.startswith('nas') else who, HEAD_SIT, eyes, mouth, brow, blush, hflip)
    return F


# ------------------------------------------------------------------ props
def bowl_items(x, y, r=40, L=30, a=1.0, soup=True, steam=0.0, u=0.0, ripple=0.0, k=1.0):
    """a round bowl seen from the side, its rim at y; soup: the orange surface; steam 0..1; ripple 0..1 (one ring)"""
    out = []
    rim = ellpoly(x, y, r, r * 0.22, 36)
    body = np.vstack([arc(x, y, r, r * 0.22, 0, 180, 18), smooth((x - r, y), (x - r * 0.8, y + r * 0.55), (x - r * 0.3, y + r * 0.72))[::-1][:0],
                      ])
    cup = np.vstack([smooth((x - r, y), (x - r * 0.86, y + r * 0.5), (x - r * 0.4, y + r * 0.7), (x + r * 0.4, y + r * 0.7),
                            (x + r * 0.86, y + r * 0.5), (x + r, y))])
    out.append(('f', np.vstack([cup, arc(x, y, r, r * 0.22, 0, 180, 18)[::-1]]), 1.0 * k, L))
    out.append(('w', np.vstack([cup, arc(x, y, r, r * 0.22, 180, 360, 18)]), (226, 214, 190), 0.55 * a * k, L))
    if soup:
        out.append(('w', ellpoly(x, y, r * 0.92, r * 0.18, 30), SOUP, 0.9 * a * k, L))
    out.append(('s', cup, 2.4, a, L))
    out.append(('s', np.vstack([rim, rim[:1]]), 2.0, a, L))
    out.append(('s', smooth((x - r * 0.7, y + r * 0.35), (x, y + r * 0.42), (x + r * 0.7, y + r * 0.35)), 1.2, 0.5 * a, L))
    if steam > 0.01:
        for j, dx in enumerate((-r * 0.4, 0, r * 0.4)):
            ph = u * 1.4 + j * 1.7
            Q = smooth((x + dx, y - 10), (x + dx + 8 * math.sin(ph), y - 30), (x + dx - 6 * math.sin(ph + 1), y - 50),
                       (x + dx + 6 * math.sin(ph + 2), y - 70))
            out.append(('s', Q, 1.4, 0.55 * a * steam, L))
    if ripple > 0.01:
        rr = r * (0.2 + 0.7 * ripple)
        out.append(('s', ell(x, y, rr, rr * 0.2), 1.3, a * (1 - ripple), L))
    return out


def spoon_items(x, y, ang=0.0, L=32, a=1.0, s=1.0):
    """a small spoon: bowl at (x, y), handle at ang (radians, 0 = handle to the right)"""
    c, s_ = math.cos(ang), math.sin(ang)
    P = ellpoly(0, 0, 10 * s, 6 * s, 16)
    H_ = np.array([(8 * s, 0), (46 * s, -4 * s)])
    R = np.array([[c, -s_], [s_, c]])
    P = P @ R.T + (x, y)
    H_ = H_ @ R.T + (x, y)
    return [('f', P, 1.0, L), ('w', P, (200, 196, 190), 0.6 * a, L), ('s', np.vstack([P, P[:1]]), 1.6, a, L),
            ('s', H_, 2.2, a, L)]


def coat_on_cushion(x, y, L=30, a=1.0, wet=1.0, sleeve_to=None):
    """the coat sitting up by itself on a cushion, like a guest with nobody in it: broad shoulders at a seated man's
    height, a stand-up fur collar round an EMPTY dark neck opening, the fur front edge down the middle, the far sleeve
    hanging with its cuff on the cushion, the near sleeve reaching forward and down with its cuff in the first bowl
    (sleeve_to: the cuff's place). Drawn bigger and higher than a folded coat so it reads at once in the wide pan."""
    out = []
    DARK = (30, 44, 78)
    top = y - 214                       # shoulder line (a seated man's shoulders are at about y - 200)
    # the body: square-ish shoulders, falling straight to the cushion, a little wider at the hem
    back = smooth((x - 8, top - 4), (x - 40, top + 6), (x - 50, top + 40), (x - 50, y - 90), (x - 56, y - 6))
    front = smooth((x + 24, top - 4), (x + 52, top + 8), (x + 60, top + 44), (x + 58, y - 90), (x + 64, y - 6))
    body = np.vstack([back, smooth((x - 56, y - 6), (x + 4, y), (x + 64, y - 6)), front[::-1]])
    out += [('f', body, 1.0, L + 1), ('w', body, INDIGO, 0.64 * a, L + 1), ('s', back, 3.0, a, L + 1),
            ('s', front, 3.0, a, L + 1), ('s', smooth((x - 56, y - 6), (x + 4, y), (x + 64, y - 6)), 2.6, a, L + 1)]
    # fold shadow and the fur front edge down the middle
    out.append(('s', smooth((x - 24, top + 60), (x - 28, y - 60), (x - 30, y - 10)), 1.3, 0.45 * a, L + 1))
    band = smooth((x + 6, top + 6), (x + 10, top + 80), (x + 12, y - 80), (x + 14, y - 6))
    B = np.vstack([band, (band + (16, 0))[::-1]])
    out += [('f', B, 1.0, L + 2), ('w', B, FUR, 0.95 * a, L + 2), ('s', band, 1.4, 0.75 * a, L + 2),
            ('s', band + (16, 0), 1.4, 0.75 * a, L + 2)]
    for k in range(1, len(band), 3):
        p = band[k]
        out.append(('s', seg(p + (3, -2), p + (12, 3)), 1.0, 0.45 * a, L + 2))
    # the stand-up fur collar: a thick ring round an EMPTY neck (dark inside) - nobody is in this coat
    cx, cy = x + 8, top - 2
    outer = ellpoly(cx, cy, 44, 20, 40)
    inner = ellpoly(cx, cy - 2, 28, 11, 32)
    out += [('f', outer, 1.0, L + 3), ('w', outer, FUR, 0.97 * a, L + 3), ('s', np.vstack([outer, outer[:1]]), 2.2, a, L + 3)]
    out += [('w', inner, DARK, 0.9 * a, L + 4), ('s', np.vstack([inner, inner[:1]]), 1.8, a, L + 4)]
    for k in range(10):
        ang = math.pi * (0.1 + 0.8 * k / 9)
        p = np.array([cx + 36 * math.cos(ang), cy + 16 * math.sin(ang)])
        out.append(('s', seg(p + (0, -3), p + (2, 3)), 1.0, 0.45 * a, L + 4))
    # the other sleeve hangs at its side, its fur cuff resting on the table top in front of the coat
    def tube(sh, hd, w0, w1, lay, wetk=0.0):
        sh = np.array(sh, float); hd = np.array(hd, float)
        d = hd - sh
        dn = d / (np.hypot(*d) + 1e-9)
        n = np.array([-dn[1], dn[0]])
        upper = smooth(sh + n * w0, (sh + hd) / 2 + n * (w0 + w1) / 2, hd + n * w1)
        lower = smooth(hd - n * w1, (sh + hd) / 2 - n * (w0 + w1) / 2, sh - n * w0)
        S = np.vstack([upper, lower])
        res = [('f', S, 1.0, lay), ('w', S, INDIGO, 0.64 * a, lay), ('s', upper, 2.6, a, lay), ('s', lower, 2.6, a, lay)]
        C = np.array([hd + n * (w1 + 4) - dn * 4, hd + n * (w1 + 6) + dn * 26, hd - n * (w1 + 6) + dn * 26,
                      hd - n * (w1 + 4) - dn * 4])
        res += [('f', C, 1.0, lay + 1), ('w', C, FUR, 0.95 * a, lay + 1), ('s', np.vstack([C, C[:1]]), 1.8, a, lay + 1)]
        if wetk > 0:
            W = np.array([C[1] * 0.5 + C[0] * 0.5, C[1], C[2], C[3] * 0.5 + C[2] * 0.5])
            res.append(('w', W, SOUP, 0.85 * wetk * a, lay + 1))
        return res
    out += tube((x + 50, top + 26), (x + 64, y - 150), 20, 18, L + 5)
    if sleeve_to is not None:
        sx, sy = sleeve_to
        # the dipped sleeve: from the shoulder nearer the bowl, forward and DOWN, nearly straight, cuff in the soup
        out += tube((x - 40, top + 28), (sx + 4, sy - 20), 20, 18, L + 7, wetk=wet)
    return out
