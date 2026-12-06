"""People and props for The Old Man Who Moved Mountains (Wisdom Tales, the Liezi). Local coords: feet at y=0, up is -y,
facing +x, built on figs_mg.person(). Arms are drawn here by arm2(): the elbow is always found on the LOWER side of the
shoulder-hand line (Jaspreet's Dec 4 rule: no square elbows), with hands given as (x, y) points.
The old man (indigo padded tunic, straw hat, white beard), his wife (soft plum, grey bun), the son (earth brown), the
grandson (ochre, placed at 0.8), the neighbour's little boy (bright red, two tufts, a gap in his teeth), the Wise Old Man
(pale jade robe, wide sleeves, round fan), the spirit of the mountain (small, round, moss green) and the giants
(seen from behind, blue-grey line). Props: baskets, hammer, hoe, ladle, fan."""
import math
import numpy as np
import figs
from figs import Fig, _face
from figs_mg import person, SKINS, _hand, _beard, _headwear
from ink2 import seg, arc, ell, ellpoly, smooth, poly, rot

INDIGO = (63, 94, 140)
PLUM = (154, 111, 138)
EARTH = (138, 100, 68)
OCHRE = (210, 154, 58)
RED = (200, 69, 47)
JADE = (169, 205, 184)
SLATE = (124, 135, 148)
MIST = (220, 227, 232)
MOSS = (126, 154, 91)
GIANT = (159, 176, 196)
GOLDH = (239, 207, 122)
WSKY = (217, 227, 236)
PEACH = (245, 198, 160)
SOFTB = (175, 195, 218)
STRAW = (230, 216, 176)
BLOSSOM = (231, 166, 180)
WICKER = (196, 160, 104)
WOOD = (150, 112, 72)
STONE = (150, 150, 150)
SKIN_O = (214, 172, 134)
SKIN_W = (222, 182, 148)
SKIN_S = (206, 160, 120)
SKIN_C = (228, 186, 146)
SKIN_J = (220, 184, 150)
TROUS = (120, 118, 112)

SH = (12, -246)          # shoulder


# ------------------------------------------------------------------ arms
def arm2(F, hand, col, skin, lo=3, sleeve_w=17, wide=False, prefer='low', grip=False, dx=0.0, dy=0.0, a_wash=0.5):
    """an arm from the shoulder to hand (x, y); the elbow sits below the shoulder-hand line (prefer='back': on the
    back side, for a hand on the hip). wide: a drooping wide sleeve under the forearm (the Wise Old Man)."""
    if hand is None:
        return
    sx, sy = SH[0] + dx, SH[1] + dy
    hx, hy = hand[0] + dx, hand[1] + dy
    L1, L2 = 78.0, 74.0
    ddx, ddy = hx - sx, hy - sy
    d = max(1.0, math.hypot(ddx, ddy))
    if d > L1 + L2 - 1:                       # out of reach: the hand stops at full stretch
        k = (L1 + L2 - 1) / d
        hx, hy = sx + ddx * k, sy + ddy * k
        ddx, ddy = hx - sx, hy - sy
        d = L1 + L2 - 1
    a = math.atan2(ddy, ddx)
    c = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    b = math.acos(max(-1, min(1, c)))
    cand = [(sx + L1 * math.cos(a + b), sy + L1 * math.sin(a + b)), (sx + L1 * math.cos(a - b), sy + L1 * math.sin(a - b))]
    if prefer == 'back':
        ex, ey = min(cand, key=lambda e: e[0])
    else:
        ex, ey = max(cand, key=lambda e: e[1] - 0.01 * e[0])
    w = sleeve_w

    def offs(p, q, k):
        v_ = np.array(q, float) - np.array(p, float)
        n = np.array([-v_[1], v_[0]]) / max(1e-6, np.linalg.norm(v_))
        return np.array(p) + n * k, np.array(q) + n * k

    a1, e1 = offs((sx, sy), (ex, ey), w)
    a2, e2 = offs((sx, sy), (ex, ey), -w)
    e3, h3 = offs((ex, ey), (hx, hy), w * 0.8)
    e4, h4 = offs((ex, ey), (hx, hy), -w * 0.8)
    up = smooth(tuple(a1), tuple((e1 + e3) / 2), tuple(h3))
    lo_ = smooth(tuple(h4), tuple((e2 + e4) / 2), tuple(a2))
    sl = np.vstack([up, lo_])
    if wide:          # a wide sleeve hangs from the forearm (always down, whatever the arm does)
        fx, fy = (ex + hx) / 2, (ey + hy) / 2
        lowest = max(ey, hy) + 46
        S = smooth((ex, ey + 6), (fx - 6, lowest), (hx - 4, lowest - 4), (hx + 2, hy + 10))
        P = np.vstack([S, [(hx, hy), (ex, ey)]])
        F.occ(P, lo=lo)
        F.s(S, w=2.4, lo=lo)
        F.wash(P, col, 0.5, lo=lo)
    F.occ(sl, lo=lo)
    F.s(up, w=2.6, lo=lo)
    F.s(lo_, w=2.6, lo=lo)
    F.s(seg(h3, h4), w=1.8, lo=lo)
    F.wash(sl, col, a_wash, lo=lo)
    _hand(F, hx + 2, hy, skin, grip=grip, lo=lo)
    return (hx, hy)


def far(F, n0, dx=-14, dy=4):
    for p in F.parts[n0:]:
        p['P'] = p['P'] + np.array([dx, dy])
        if p['k'] == 'w':
            p['a'] *= 0.8


def arms(F, near, farh, col, skin, wide=False, prefer=('low', 'low'), sleeve_w=17):
    if farh is not None:
        n0 = len(F.parts)
        arm2(F, farh, col, skin, lo=-1, wide=wide, prefer=prefer[1], sleeve_w=sleeve_w)
        far(F, n0)
    if near is not None:
        arm2(F, near, col, skin, lo=3, wide=wide, prefer=prefer[0], sleeve_w=sleeve_w)


# ------------------------------------------------------------------ heads
def straw_hat(F, cx=10, cy=-298, lo=6):
    """a wide conical straw hat"""
    top = (cx + 6, cy - 64)
    L, R = (cx - 74, cy - 22), (cx + 92, cy - 22)
    P = np.vstack([smooth(L, (cx - 30, cy - 44), top), smooth(top, (cx + 50, cy - 44), R),
                   smooth(R, (cx + 10, cy - 14), L)])
    F.occ(P, g='head', lo=lo)
    F.s(smooth(L, (cx - 30, cy - 44), top, (cx + 50, cy - 44), R), w=2.6, g='head', lo=lo)
    F.s(smooth(R, (cx + 10, cy - 14), L), w=2.2, g='head', lo=lo)
    for k in range(4):
        x0 = cx - 50 + k * 34
        F.s(seg(top, (x0, cy - 22)), w=1.1, a=0.45, g='head', lo=lo)
    F.wash(P, STRAW, 0.85, g='head', lo=lo)
    F.s(smooth((cx - 4, cy - 24), (cx - 14, cy + 10), (cx - 8, cy + 30)), w=1.2, a=0.6, g='head', lo=lo)   # chin cord


def topknot(F, cx=10, cy=-298, rx=29, ry=33, col=(60, 56, 60), grey=False, lo=4):
    """hair over the top and back, a small knot on top"""
    P = smooth((cx + rx * 0.62, cy - ry * 0.9), (cx - rx * 0.1, cy - ry * 1.12), (cx - rx * 0.96, cy - ry * 0.5),
               (cx - rx * 0.9, cy + ry * 0.3), (cx - rx * 0.5, cy + ry * 0.05), (cx + rx * 0.2, cy - ry * 0.55),
               (cx + rx * 0.62, cy - ry * 0.9))
    F.occ(P, g='head', lo=lo)
    F.s(P, w=2.2, g='head', lo=lo)
    K = ellpoly(cx - rx * 0.2, cy - ry * 1.18, 10, 9, 18)
    F.occ(K, g='head', lo=lo)
    F.s(np.vstack([K, K[:1]]), w=2.0, g='head', lo=lo)
    if grey:
        F.wash(P, (196, 198, 204), 0.6, g='head', lo=lo)
        F.wash(K, (196, 198, 204), 0.6, g='head', lo=lo)
    else:
        F.ink(P, g='head', lo=lo, a=0.6)
        F.ink(K, g='head', lo=lo, a=0.6)
    F.s(arc(cx - rx * 0.12, cy + ry * 0.05, rx * 0.2, ry * 0.3, -100, 120), w=2.0, g='head', lo=lo + 1)   # ear on top


def bun(F, cx=10, cy=-298, rx=29, ry=33, lo=4):
    """grey hair drawn back to a bun at the back of the head"""
    P = smooth((cx + rx * 0.66, cy - ry * 0.86), (cx - rx * 0.1, cy - ry * 1.1), (cx - rx * 0.98, cy - ry * 0.46),
               (cx - rx * 0.86, cy + ry * 0.36), (cx - rx * 0.46, cy + ry * 0.1), (cx + rx * 0.2, cy - ry * 0.6),
               (cx + rx * 0.66, cy - ry * 0.86))
    F.occ(P, g='head', lo=lo)
    F.s(P, w=2.2, g='head', lo=lo)
    F.wash(P, (178, 180, 188), 0.6, g='head', lo=lo)
    K = ellpoly(cx - rx * 1.05, cy - ry * 0.35, 15, 14, 20)
    F.occ(K, g='head', lo=lo)
    F.s(np.vstack([K, K[:1]]), w=2.2, g='head', lo=lo)
    F.wash(K, (170, 172, 180), 0.7, g='head', lo=lo)
    F.s(seg((cx - rx * 1.1, cy - ry * 0.75), (cx - rx * 0.8, cy - ry * 0.1)), w=1.6, g='head', lo=lo)     # pin
    for k in range(3):
        F.s(smooth((cx + rx * (0.4 - 0.3 * k), cy - ry * 0.9), (cx - rx * (0.3 + 0.2 * k), cy - ry * 0.7),
                   (cx - rx * 0.9, cy - ry * 0.4)), w=1.1, a=0.5, g='head', lo=lo)
    F.s(arc(cx - rx * 0.12, cy + ry * 0.05, rx * 0.2, ry * 0.3, -100, 120), w=2.0, g='head', lo=lo + 1)


def tufts(F, cx=10, cy=-298, rx=29, ry=33, lo=4):
    """short black hair with two small tufts (the little boy)"""
    P = smooth((cx + rx * 0.6, cy - ry * 0.88), (cx - rx * 0.1, cy - ry * 1.08), (cx - rx * 0.94, cy - ry * 0.5),
               (cx - rx * 0.9, cy + ry * 0.2), (cx - rx * 0.5, cy - ry * 0.05), (cx + rx * 0.2, cy - ry * 0.6),
               (cx + rx * 0.6, cy - ry * 0.88))
    F.occ(P, g='head', lo=lo)
    F.s(P, w=2.2, g='head', lo=lo)
    F.ink(P, g='head', lo=lo, a=0.6)
    for (tx, ty) in ((cx - rx * 0.55, cy - ry * 0.95), (cx + rx * 0.25, cy - ry * 1.12)):
        K = ellpoly(tx, ty - 8, 9, 10, 16)
        F.occ(K, g='head', lo=lo)
        F.s(np.vstack([K, K[:1]]), w=2.0, g='head', lo=lo)
        F.ink(K, g='head', lo=lo, a=0.6)
    F.s(arc(cx - rx * 0.12, cy + ry * 0.05, rx * 0.2, ry * 0.3, -100, 120), w=2.0, g='head', lo=lo + 1)


def scholar_cap(F, cx=10, cy=-298, rx=29, ry=33, lo=5):
    """neat black hair under a small dark cloth cap with a knot behind"""
    P = np.vstack([arc(cx, cy - ry * 0.5, rx * 0.95, ry * 0.62, 180, 360, 24),
                   smooth((cx + rx * 0.95, cy - ry * 0.5), (cx, cy - ry * 0.38), (cx - rx * 0.95, cy - ry * 0.5))])
    F.occ(P, g='head', lo=lo)
    F.s(P, w=2.4, g='head', lo=lo)
    F.ink(P, g='head', lo=lo, a=0.7)
    F.s(smooth((cx - rx * 0.9, cy - ry * 0.6), (cx - rx * 1.4, cy - ry * 0.3), (cx - rx * 1.5, cy + ry * 0.2)), w=2.0, g='head', lo=lo)
    F.s(smooth((cx - rx * 0.8, cy - ry * 0.5), (cx - rx * 1.2, cy - ry * 0.1), (cx - rx * 1.25, cy + ry * 0.35)), w=1.6, g='head', lo=lo)
    F.s(arc(cx - rx * 0.12, cy + ry * 0.05, rx * 0.2, ry * 0.3, -100, 120), w=2.0, g='head', lo=lo + 1)


def grin(F, cx=10, cy=-298, rx=29, ry=33, gap=True, lo=6):
    """an open grin with a row of teeth and one gap in it"""
    mx, my = cx + rx * 0.86, cy + ry * 0.5
    P = smooth((mx - rx * 0.36, my - ry * 0.06), (mx - rx * 0.1, my + ry * 0.2), (mx + rx * 0.22, my + ry * 0.04),
               (mx + rx * 0.24, my - ry * 0.08))
    top = smooth((mx + rx * 0.24, my - ry * 0.08), (mx - rx * 0.06, my - ry * 0.02), (mx - rx * 0.36, my - ry * 0.06))
    Q = np.vstack([P, top])
    F.occ(Q, g='head', lo=lo)
    F.s(P, w=2.2, g='head', lo=lo)
    F.s(top, w=1.6, g='head', lo=lo)
    F.ink(Q, g='head', lo=lo, a=0.45)
    tx0, tx1 = mx - rx * 0.28, mx + rx * 0.16
    tw = (tx1 - tx0) / 4
    for k in range(4):                     # four white teeth, one missing
        if gap and k == 2:
            continue
        T = np.array([(tx0 + k * tw + 0.8, my - ry * 0.04), (tx0 + (k + 1) * tw - 0.8, my - ry * 0.04),
                      (tx0 + (k + 1) * tw - 0.8, my + ry * 0.06), (tx0 + k * tw + 0.8, my + ry * 0.06)])
        F.occ(T, g='head', lo=lo + 1)
        F.s(np.vstack([T, T[:1]]), w=0.9, a=0.6, g='head', lo=lo + 1)
    F.s(arc(cx + rx * 0.55, cy + ry * 0.22, rx * 0.14, ry * 0.12, 200, 290), w=1.4, a=0.7, g='head', lo=lo)


def sandals(F, stride, lift):
    xb, xf = -8 - 20 * stride, 14 + 20 * stride
    for x, l in ((xb, lift[0]), (xf, lift[1])):
        y = -2 - l
        F.s(poly((x - 14, y + 1), (x + 24, y + 1)), w=2.2, lo=1)
        F.s(poly((x - 2, y - 8), (x + 8, y - 2), (x + 16, y - 6)), w=1.6, lo=1)


def shoes(F, stride, lift, col=(70, 70, 76)):
    xb, xf = -8 - 20 * stride, 14 + 20 * stride
    for x, l in ((xb, lift[0]), (xf, lift[1])):
        y = -2 - l
        P = smooth((x - 12, y - 11), (x - 14, y), (x + 4, y + 1), (x + 24, y), (x + 26, y - 5), (x + 8, y - 10), (x - 2, y - 13))
        F.occ(P, lo=1)
        F.s(P, w=2.2, lo=1)
        F.wash(P, col, 0.7, lo=1)


def _robe_skirt(F, col, stride, girth=1.0, hem=-14):
    hb, hf = -40 * girth - 8 * stride, 44 * girth + 10 * stride
    S = np.array([(hb, -74), (hf, -74), (hf + 8, hem), (hb - 8, hem)], float)
    F.occ(S, lo=0)
    F.s(smooth((hf, -74), (hf + 5, -40), (hf + 8, hem)), w=2.8)
    F.s(smooth((hb, -74), (hb - 5, -40), (hb - 8, hem)), w=2.8)
    F.s(smooth((hb - 8, hem), ((hb + hf) / 2, hem + 5), (hf + 8, hem)), w=2.6)
    F.s(seg((6, -70), (8 + 4 * stride, hem + 4)), w=1.2, a=0.5)
    F.wash(S, col, 0.5)


# ------------------------------------------------------------------ props in the hands (local coords)
def basket_parts(F, cx, cy, s=1.0, lo=2, stones=0, empty=False, tilt=0.0):
    """a round woven carrying basket, rim centred at (cx, cy), with two rope handles"""
    w, h = 44 * s, 44 * s
    rim = (cx, cy)
    body = smooth((cx - w, cy), (cx - w * 0.92, cy + h * 0.6), (cx - w * 0.5, cy + h), (cx + w * 0.5, cy + h),
                  (cx + w * 0.92, cy + h * 0.6), (cx + w, cy))
    top = ellpoly(cx, cy, w, 9 * s, 30)
    P = np.vstack([body, arc(cx, cy, w, 9 * s, 0, -180, 20)])
    if tilt:
        P = rot(P, rim, tilt); body = rot(body, rim, tilt); top = rot(top, rim, tilt)
    if stones:
        rng = np.random.default_rng(stones)
        for k in range(stones):
            sx_ = cx + rng.uniform(-w * 0.6, w * 0.6)
            sy_ = cy - rng.uniform(2, 12) * s
            Q = ellpoly(sx_, sy_, rng.uniform(9, 14) * s, rng.uniform(7, 10) * s, 12)
            if tilt:
                Q = rot(Q, rim, tilt)
            F.occ(Q, lo=lo)
            F.s(np.vstack([Q, Q[:1]]), w=1.8, lo=lo)
            F.wash(Q, STONE, 0.5, lo=lo)
    F.occ(P, lo=lo)
    F.s(body, w=2.4, lo=lo)
    F.s(np.vstack([top, top[:1]]), w=2.0, lo=lo)
    for k in range(3):        # weave
        yy = cy + h * (0.25 + 0.25 * k)
        L = smooth((cx - w * (0.95 - 0.12 * k), yy), (cx, yy + 4 * s), (cx + w * (0.95 - 0.12 * k), yy))
        F.s(rot(L, rim, tilt) if tilt else L, w=1.1, a=0.55, lo=lo)
    for k in range(5):
        x = cx - w * 0.6 + k * w * 0.3
        L = seg((x, cy + 6 * s), (x * 0.96 + cx * 0.04, cy + h * 0.9))
        F.s(rot(L, rim, tilt) if tilt else L, w=1.0, a=0.45, lo=lo)
    F.wash(P, WICKER, 0.6, lo=lo)
    for sgn in (-1, 1):       # rope handles
        L = arc(cx + sgn * w * 0.98, cy + 8 * s, 8 * s, 10 * s, 90 - 90 * sgn, 270 - 90 * sgn)
        F.s(rot(L, rim, tilt) if tilt else L, w=1.6, lo=lo)


def hammer_parts(F, hx, hy, ang, s=1.0, lo=4):
    """a stone hammer gripped at (hx, hy), handle pointing along ang (radians from +x), head at the far end"""
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([-d[1], d[0]])
    p0 = np.array([hx, hy]) - d * 16 * s
    p1 = np.array([hx, hy]) + d * 96 * s
    F.s(np.vstack([p0, p1]), w=3.6, lo=lo)
    head = np.array([p1 + n * 24 * s - d * 8 * s, p1 + n * 24 * s + d * 12 * s, p1 - n * 22 * s + d * 12 * s, p1 - n * 22 * s - d * 8 * s])
    F.occ(head, lo=lo)
    F.s(np.vstack([head, head[:1]]), w=2.4, lo=lo)
    F.wash(head, (120, 120, 126), 0.7, lo=lo)


def hoe_parts(F, hx, hy, ang, s=1.0, lo=4):
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([-d[1], d[0]])
    p0 = np.array([hx, hy]) - d * 30 * s
    p1 = np.array([hx, hy]) + d * 150 * s
    F.s(np.vstack([p0, p1]), w=3.2, lo=lo)
    bl = np.array([p1, p1 + n * 30 * s - d * 2 * s, p1 + n * 34 * s + d * 16 * s, p1 + d * 10 * s])
    F.occ(bl, lo=lo)
    F.s(np.vstack([bl, bl[:1]]), w=2.2, lo=lo)
    F.wash(bl, (130, 130, 136), 0.7, lo=lo)


def ladle_parts(F, hx, hy, ang, lo=4):
    d = np.array([math.cos(ang), math.sin(ang)])
    p1 = np.array([hx, hy]) + d * 70
    F.s(np.vstack([np.array([hx, hy]) - d * 10, p1]), w=2.6, lo=lo)
    B = ellpoly(p1[0] + d[0] * 12, p1[1] + d[1] * 12, 15, 11, 16)
    F.occ(B, lo=lo)
    F.s(np.vstack([B, B[:1]]), w=2.2, lo=lo)
    F.wash(B, WOOD, 0.6, lo=lo)


def fan_parts(F, hx, hy, ang=-1.3, lo=4):
    """a round paper fan on a short stick, held at (hx, hy)"""
    d = np.array([math.cos(ang), math.sin(ang)])
    c = np.array([hx, hy]) + d * 46
    F.s(np.vstack([np.array([hx, hy]) - d * 6, c - d * 12]), w=2.4, lo=lo)
    P = ellpoly(c[0], c[1], 26, 26, 30)
    F.occ(P, lo=lo)
    F.s(np.vstack([P, P[:1]]), w=2.2, lo=lo)
    for k in range(5):
        an = ang + (k - 2) * 0.45
        F.s(seg(c - d * 12, (c[0] + 24 * math.cos(an), c[1] + 24 * math.sin(an))), w=0.9, a=0.4, lo=lo)
    F.wash(P, (244, 238, 220), 0.9, lo=lo)
    F.wash(ellpoly(c[0] + 6, c[1] - 6, 9, 9, 12), (150, 180, 160), 0.6, lo=lo)


def bundle_stick(F, hx, hy, lo=4):
    """a bundle tied to a stick carried over the shoulder; the hand at (hx, hy)"""
    p0 = np.array([hx + 30, hy + 30])
    p1 = np.array([hx - 110, hy - 70])
    F.s(np.vstack([p0, p1]), w=3.0, lo=lo)
    B = ellpoly(p1[0] - 4, p1[1] + 22, 26, 22, 20)
    F.occ(B, lo=lo - 4)
    F.s(np.vstack([B, B[:1]]), w=2.2, lo=lo - 4)
    F.s(smooth((p1[0] - 8, p1[1] + 2), (p1[0], p1[1] - 6), (p1[0] + 8, p1[1] + 4)), w=1.6, lo=lo - 4)
    F.wash(B, (200, 180, 140), 0.6, lo=lo - 4)


def hat_in_hand(F, hx, hy, lo=4):
    top = (hx + 8, hy + 40)
    P = np.vstack([smooth((hx - 60, hy + 6), top, (hx + 70, hy + 4)), smooth((hx + 70, hy + 4), (hx + 4, hy - 4), (hx - 60, hy + 6))])
    F.occ(P, lo=lo)
    F.s(P, w=2.2, lo=lo)
    F.wash(P, STRAW, 0.85, lo=lo)


# ------------------------------------------------------------------ figures
# hand positions (relative to the figure, facing +x); all are reached with the elbow below the shoulder-hand line
H = {
    'side': (26, -112), 'carry': (70, -120), 'lift': (74, -118), 'chin': (46, -266), 'stick': (40, -214),
    'pointback': (-96, -372), 'pointfwd': (164, -238), 'open': (112, -162), 'palmup': (126, -300), 'give': (92, -116),
    'hip': (-16, -150), 'ladle': (96, -176), 'ladletip': (120, -190), 'hat': (36, -132), 'hammer_lo': (100, -150),
    'hammer_up': (64, -388), 'hammer_hit': (140, -200), 'hoe': (92, -170), 'fan_waist': (44, -158), 'fan_chest': (46, -212),
    'fan_point': (132, -214), 'fan_up': (116, -326), 'basket_low': (78, -124),
}


def hp(k):
    return H[k] if isinstance(k, str) else k


def oldman(arm='side', far_arm='side', eyes='open', mouth='flat', brow='soft', stride=0.0, lift=(0.0, 0.0), hat=True,
           basket=None, bundle=False, hat_hand=False, smile=False):
    """the Foolish Old Man: small, indigo padded tunic, grey trousers, straw sandals, long white beard, straw hat.
    basket: None | number of stones (0..) carried in both hands at the 'carry' hands"""
    F = person(dress='kurta', col=INDIGO, col2=(150, 150, 148), head=None, hcol=INDIGO, beard='white', skin=SKIN_O,
               stride=stride, lift=lift, arm=None, eyes=eyes, mouth='smile' if smile else mouth, brow=brow, who='ekido',
               girth=1.04)
    sandals(F, stride, lift)
    # padded tunic: a quilting line or two and a sash
    F.s(smooth((-30, -150), (6, -144), (44, -148)), w=2.2, lo=0)
    F.s(smooth((-26, -200), (4, -196), (40, -200)), w=1.2, a=0.5, lo=0)
    if hat:
        straw_hat(F)
    else:
        topknot(F, grey=True)
    if basket is not None:
        bx, by = hp(arm)
        basket_parts(F, bx - 6, by - 6, s=1.0, lo=2, stones=basket)
    arms(F, hp(arm), hp(far_arm) if far_arm else None, INDIGO, SKIN_O)
    if bundle:
        bundle_stick(F, *hp(arm), lo=4)
    if hat_hand:
        hat_in_hand(F, *hp(arm), lo=4)
    return _scale(F, 0.93)


def wife(arm='ladle', far_arm='side', eyes='open', mouth='flat', brow='soft', stride=0.0, lift=(0.0, 0.0), ladle=True,
         ladle_ang=-0.9, basket=None, hip=False):
    F = person(dress='kurta', col=PLUM, col2=(110, 96, 110), head=None, hcol=PLUM, beard=None, skin=SKIN_W,
               stride=stride, lift=lift, arm=None, eyes=eyes, mouth=mouth, brow=brow, who='tanzan', girth=0.96)
    bun(F)
    F.s(smooth((-30, -150), (6, -144), (44, -148)), w=2.0, lo=0)
    if basket is not None:
        bx, by = hp(arm)
        basket_parts(F, bx - 6, by - 6, s=0.9, lo=2, stones=basket)
    arms(F, hp(arm), hp(far_arm) if far_arm else None, PLUM, SKIN_W,
         prefer=('back' if hip else 'low', 'back' if far_arm == 'hip' else 'low'))
    if ladle and basket is None:
        ladle_parts(F, *hp(arm), ladle_ang)
    return _scale(F, 0.9)


def worker(col, arm='side', far_arm='side', eyes='open', mouth='flat', brow='soft', stride=0.0, lift=(0.0, 0.0),
           tool=None, tool_ang=0.0, basket=None, young=False):
    """the son (earth brown) or the grandson (ochre, placed smaller): plain tunic, trousers, black hair in a knot"""
    F = person(dress='kurta', col=col, col2=(96, 90, 86), head=None, hcol=col, beard=None if young else 'short',
               skin=SKIN_S, stride=stride, lift=lift, arm=None, eyes=eyes, mouth=mouth, brow=brow,
               who='tanzan' if young else 'ekido', girth=0.98)
    sandals(F, stride, lift)
    F.s(smooth((-30, -150), (6, -144), (44, -148)), w=2.0, lo=0)
    topknot(F)
    if basket is not None:
        bx, by = hp(arm)
        basket_parts(F, bx - 6, by - 6, s=0.95, lo=2, stones=basket)
    arms(F, hp(arm), hp(far_arm) if far_arm else None, col, SKIN_S)
    if tool == 'hammer':
        hammer_parts(F, *hp(arm), tool_ang)
    elif tool == 'hoe':
        hoe_parts(F, *hp(arm), tool_ang)
    return F


def son(**kw):
    return worker(EARTH, **kw)


def grandson(**kw):
    return worker(OCHRE, young=True, **kw)


def child(arm='side', far_arm='side', eyes='open', mouth='grin', brow='soft', stride=0.0, lift=(0.0, 0.0), basket=None,
          basket_on_head=False):
    """the neighbour's little boy in bright red: placed at about half the old man's height; a big head for his size"""
    F = person(dress='kurta', col=RED, col2=(120, 84, 74), head=None, hcol=RED, beard=None, skin=SKIN_C,
               stride=stride, lift=lift, arm=None, eyes=eyes, mouth='none' if mouth == 'grin' else mouth, brow=brow,
               who='tanzan', girth=1.02)
    tufts(F)
    if mouth == 'grin':
        grin(F)
    if basket is not None:
        bx, by = hp(arm)
        basket_parts(F, bx - 6, by - 4, s=0.7, lo=2, stones=basket)
    arms(F, hp(arm), hp(far_arm) if far_arm else None, RED, SKIN_C)
    if basket_on_head:
        n0 = len(F.parts)
        basket_parts(F, 6, -316, s=0.78, lo=7, stones=0, tilt=math.pi)
        for p in F.parts[n0:]:
            p['g'] = 'head'
    # child proportions: the body shortens under a head kept nearly full size
    for p in F.parts:
        P = p['P']
        if p['g'] == 'head':
            p['P'] = P * np.array([1.0, 1.0]) + np.array([0, 72])
            p['P'] = (p['P'] - np.array([10, -226])) * 0.86 + np.array([10, -226])
        else:
            p['P'] = P * np.array([1.0, 0.72]) + np.array([0, 0])
    return F


def scholar(arm='fan_waist', far_arm='side', eyes='open', mouth='flat', brow='soft', stride=0.0, lift=(0.0, 0.0),
            fan_ang=-1.3, hem_lift=False):
    """the Wise Old Man: tall and upright, a long clean pale jade robe with wide sleeves, a neat short beard, a small
    dark cap, clean cloth shoes, a round paper fan"""
    F = person(dress='wrap', col=JADE, col2=None, head=None, hcol=JADE, beard='short', skin=SKIN_J, stride=stride,
               lift=lift, arm=None, eyes=eyes, mouth=mouth, brow=brow, who='ekido', girth=1.0)
    _robe_skirt(F, JADE, stride, hem=-30 if hem_lift else -14)
    shoes(F, stride, lift)
    F.s(smooth((-30, -160), (6, -154), (44, -158)), w=2.4, lo=0)          # sash
    F.s(smooth((-8, -248), (16, -206), (40, -176)), w=1.8, a=0.8, lo=0)    # robe crossing
    scholar_cap(F)
    arms(F, hp(arm), hp(far_arm) if far_arm else None, JADE, SKIN_J, wide=True, sleeve_w=19)
    if arm is not None and str(arm).startswith('fan') or isinstance(arm, tuple):
        fan_parts(F, *hp(arm), fan_ang)
    return _scale(F, 1.08)


def _scale(F, h):
    if h != 1.0:
        for p in F.parts:
            p['P'] = p['P'] * h
    return F


def carrier_line(stride=0.0, lift=(0.0, 0.0), i=0):
    """one of the future carriers (shot 14): a plain worker with a basket, drawn as line only (no colour wash)"""
    F = worker((255, 255, 255), arm='carry', far_arm='carry', stride=stride, lift=lift, basket=1 + i % 2,
               young=bool(i % 2))
    F.parts = [p for p in F.parts if p['k'] != 'w' and p['k'] != 'k']
    for p in F.parts:
        if p['k'] == 's':
            p['a'] *= 0.55
            p['w'] *= 0.8
    return F


# ------------------------------------------------------------------ the spirit and the giants (world items)
def spirit_items(x, y, s=1.0, f=1, eyes='dot', arms_up=0.0, crawl=0.0, L=60, a=1.0, look=0.0, snake=True):
    """the spirit of the mountain: knee height, round, a pointed cap like a little peak with a pine tick, two big dot
    eyes, a light moss wash, a small curled snake at its wrist. (x, y) is its feet. eyes: 'dot' | 'wide'.
    arms_up 0..1 raises both hands above the shoulders (elbows lower than the hands). crawl 0..1 tips it forward."""
    out = []
    R = 34 * s
    cx, cy = x, y - R * 1.15
    ang = -0.9 * crawl * f

    def T(P):
        P = np.asarray(P, float)
        if ang:
            P = rot(P, (x, y - R * 0.5), ang)
        return P

    # feet
    for dxf in (-12, 12):
        Fp = T(ellpoly(x + dxf * s * f, y - 3 * s, 10 * s, 5 * s, 12))
        out += [('f', Fp, 1.0, L), ('s', np.vstack([Fp, Fp[:1]]), 2.0, a, L)]
    body = T(ellpoly(cx, cy, R, R * 1.05, 40))
    out += [('f', body, 1.0, L + 1), ('w', body, MOSS, 0.55, L + 1), ('s', np.vstack([body, body[:1]]), 2.6, a, L + 1)]
    # cap: a little peak
    cap = T(np.array([(cx - R * 0.78, cy - R * 0.62), (cx + 4 * s * f, cy - R * 1.95), (cx + R * 0.82, cy - R * 0.58)]))
    capP = np.vstack([cap, T(smooth((cx + R * 0.82, cy - R * 0.58), (cx, cy - R * 0.46), (cx - R * 0.78, cy - R * 0.62)))])
    out += [('f', capP, 1.0, L + 2), ('w', capP, (104, 128, 76), 0.7, L + 2), ('s', np.vstack([capP, capP[:1]]), 2.4, a, L + 2)]
    tip = cap[1]
    out.append(('s', np.array([(tip[0] - 7 * s, tip[1] + 16 * s), (tip[0], tip[1] + 5 * s), (tip[0] + 7 * s, tip[1] + 16 * s)]),
                1.6, a, L + 3))
    # eyes
    er = (5.2 if eyes == 'wide' else 3.6) * s
    for dxe in (-9, 11):
        ex, ey = cx + (dxe + 6 * look) * s * f, cy - R * 0.12
        E = T(ellpoly(ex, ey, er, er * 1.15, 14))
        if eyes == 'wide':
            Ew = T(ellpoly(ex, ey, er * 1.9, er * 2.0, 18))
            out += [('f', Ew, 1.0, L + 3), ('s', np.vstack([Ew, Ew[:1]]), 1.6, a, L + 3)]
        out.append(('k', E, a, L + 4))
        if eyes == 'wide':
            out.append(('s', T(arc(ex, ey - er * 3.2, er * 1.4, er * 0.8, 200, 340)), 1.6, a, L + 4))
    # a small mouth
    if eyes == 'wide':
        M = T(ellpoly(cx + 3 * s * f, cy + R * 0.42, 5 * s, 6 * s, 12))
        out.append(('s', np.vstack([M, M[:1]]), 1.6, a, L + 4))
    else:
        out.append(('s', T(arc(cx + 3 * s * f, cy + R * 0.3, 7 * s, 5 * s, 20, 160)), 1.6, a, L + 4))
    # arms: short; up = both hands above the shoulders, elbows lower than the hands
    for side in (-1, 1):
        shx, shy = cx + side * R * 0.86, cy + R * 0.05
        hx = shx + side * (14 + 6 * arms_up) * s
        hy = shy + (22 - 66 * arms_up) * s
        ex_ = shx + side * (16 + 4 * arms_up) * s
        ey_ = shy + (16 - 18 * arms_up) * s
        A = T(smooth((shx, shy), (ex_, ey_), (hx, hy)))
        out.append(('s', A, 2.2, a, L + 2))
        Hh = T(ellpoly(hx, hy, 5 * s, 5 * s, 10))
        out += [('f', Hh, 1.0, L + 3), ('w', Hh, MOSS, 0.6, L + 3), ('s', np.vstack([Hh, Hh[:1]]), 1.6, a, L + 3)]
        if snake and side == 1:
            Sn = T(np.vstack([arc(hx, hy + 8 * s, 8 * s, 4 * s, 200, 520, 30)]))
            out.append(('s', Sn, 1.6, a, L + 4))
            out.append(('k', T(ellpoly(hx + 7 * s, hy + 6 * s, 1.6 * s, 1.6 * s, 8)), a, L + 4))
    return out


def _clip_y(P, lev):
    """the part of polygon P with y >= lev (Sutherland-Hodgman against one half-plane)"""
    P = np.asarray(P, float)
    out = []
    n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        ia, ib = a[1] >= lev, b[1] >= lev
        if ia:
            out.append(a)
        if ia != ib:
            t = (lev - a[1]) / (b[1] - a[1])
            out.append(a + (b - a) * t)
    return np.array(out) if len(out) >= 3 else None


def giant_items(x, y, s=1.0, bend=0.0, reach=0.0, step=0.0, L=30, a=0.6, k=1.0, wa=0.3):
    """a giant seen from behind (no face): broad back, topknot, bare feet, line only in blue-grey with a faint wash.
    (x, y) feet centre. bend 0..1 leans the back forward (seen from behind: the head drops a little).
    reach 0..1 brings both hands back over the shoulders (elbows low, pointing down). k: draw-in fraction from the feet up."""
    out = []
    S = s

    def P(*pts):
        return np.array([(x + px * S, y + py * S) for (px, py) in pts], float)

    drop = 40 * bend
    # legs and bare feet (a slow step lifts one foot a little)
    lf = 18 * max(0, math.sin(step)) ; rf = 18 * max(0, -math.sin(step))
    legs = [smooth(*[(x + px * S, y + py * S) for px, py in ((-70, -lf), (-80, -240), (-90, -470))]),
            smooth(*[(x + px * S, y + py * S) for px, py in ((-20, -lf), (-14, -240), (-6, -470))]),
            smooth(*[(x + px * S, y + py * S) for px, py in ((20, -rf), (14, -240), (6, -470))]),
            smooth(*[(x + px * S, y + py * S) for px, py in ((70, -rf), (80, -240), (90, -470))])]
    feet = [P((-90, -lf), (-20, -lf)), P((20, -rf), (90, -rf))]
    # trousers to the knee, a wrapped waist, a broad back, shoulders, neck and the back of the head with a topknot
    back = smooth(*[(x + px * S, y + py * S) for px, py in ((-110, -470), (-150, -640), (-170, -860 + drop), (-120, -960 + drop),
                                                             (-40, -990 + drop))])
    back2 = smooth(*[(x + px * S, y + py * S) for px, py in ((110, -470), (150, -640), (170, -860 + drop), (120, -960 + drop),
                                                              (40, -990 + drop))])
    sash = P((-112, -480), (0, -470), (112, -480))
    head = np.array([(x + 52 * S * math.cos(t), y + (-1040 + drop * 1.4) * S + 60 * S * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)])
    knot = np.array([(x + 18 * S * math.cos(t), y + (-1112 + drop * 1.4) * S + 16 * S * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24)])
    spine = P((0, -940 + drop), (0, -700), (4, -490))
    torso = np.vstack([back, back2[::-1]])
    lines = []
    lines += [(f_, 2.6) for f_ in feet] + [(l_, 2.6) for l_ in legs]
    lines += [(sash, 2.4), (back, 3.0), (back2, 3.0), (spine, 1.4)]
    lines += [(np.vstack([head, head[:1]]), 2.6), (np.vstack([knot, knot[:1]]), 2.2)]
    # arms: hanging (reach 0) or back over the shoulders to hold a load (reach 1); elbows always low
    for side in (-1, 1):
        sh = (x + side * 150 * S, y + (-900 + drop) * S)
        if reach < 0.5:
            el = (x + side * 200 * S, y + (-700 + drop) * S)
            hd = (x + side * 210 * S, y + (-520 + drop) * S)
        else:
            el = (x + side * 230 * S, y + (-820 + drop) * S)
            hd = (x + side * 120 * S, y + (-1050 + drop) * S)
        lines.append((smooth(sh, el, hd), 3.0))
        lines.append((np.array([(hd[0] + 16 * S * math.cos(t), hd[1] + 14 * S * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16)]), 2.2))
    # draw-in from the feet up: each line appears once the draw has reached its lowest point; paper fills (occluders)
    # and the faint wash follow the same level, so the giant is never see-through
    ytop, ybot = y - 1130 * S, y
    lev = ybot - (ybot - ytop) * k
    legP = [np.vstack([legs[0], legs[1][::-1]]), np.vstack([legs[2], legs[3][::-1]])]
    for Q in legP + [torso]:
        C = _clip_y(Q, lev)
        if C is not None:
            out.append(('f', C, 1.0, L))
            out.append(('w', C, GIANT, wa, L))
    if lev < y + (-1040 + drop * 1.4) * S + 60 * S:
        out.append(('f', head, 1.0, L + 1))
        out.append(('w', head, (120, 128, 140), wa, L + 1))
    for Q, w in lines:
        Q = np.asarray(Q, float)
        if Q[:, 1].max() >= lev:
            vis = Q if Q[:, 1].min() >= lev else Q[Q[:, 1] >= lev]
            if len(vis) > 1:
                out.append(('s', vis, w * max(0.6, S ** 0.3), a, L + 2))
    return out
