"""People and props for Honi and the Carob Tree (Wisdom Tales, the Talmud, Taanit 23a). Local coords: feet (or knees,
or seat) on y=0, up is -y, facing +x. One body kit, man(), in four poses:
  stand  - upright, walking with stride/lift
  kneel  - on both knees, hips up (working in the earth, leaning forward with bow)
  heels  - kneeling and sitting back on the heels, upright
  sit    - sitting on the ground with the knees drawn up (Honi against the rock)
Arms are drawn by arm2(): the elbow is always on the LOWER side of the shoulder-hand line (Jaspreet's Dec 4 rule: no
square elbows), with each hand given as an (x, y) point in figure coordinates. The bow (lean of the upper body) and the
head tilt are applied here, before the arms are drawn, so a hand stays exactly where it is put (on the earth, the jar,
the beard) whatever the lean.
Characters: Honi (indigo cloak, plain head-cloth, short dark beard; after the sleep a long white beard and a paler cloak),
the old planter (straw tunic, olive sash, head-cloth, short white beard), the grandson (straw tunic, the same olive sash,
bare head, short dark beard, a basket on his forearm) and one small passer-by."""
import math
import numpy as np
import figs
from figs import Fig, _face, _bend
from figs_mg import _hand, _headwear
from ink2 import seg, arc, ell, ellpoly, smooth, poly, rot

# ---- palette (the plan's hex values)
STRAW = (233, 221, 184)        # road, dust, both tunics
SAND = (216, 201, 163)         # hills
WALLG = (185, 178, 162)        # wall, rock, marker stone
INDIGO = (63, 90, 138)         # Honi's cloak
INDIGO2 = (126, 147, 181)      # the paler cloak after the sleep
OLIVE = (124, 138, 74)         # the family's sash
LEAF = (94, 127, 78)           # carob leaves, the sapling, the shade
POD = (90, 58, 34)             # carob pods, the mattock handle
CLAY = (181, 103, 63)          # the water jar
RAIN = (159, 178, 194)
DUSK = (227, 185, 160)
THORN = (140, 148, 121)
TUNIC_H = (226, 220, 204)      # Honi's undyed tunic under the cloak
CLOTH_H = (214, 204, 178)      # Honi's head-cloth
CLOTH_O = (236, 230, 214)      # the old man's head-cloth
SKIN_H = (210, 166, 126)
SKIN_O = (196, 148, 104)       # sun-browned
SKIN_G = (204, 158, 116)
HAIR = (70, 60, 56)
BREAD = (214, 168, 104)
WICKER = (196, 160, 104)
PASSER = (176, 160, 140)

# pose: (upper-body drop, waist y) ; the standing kit's waist is at -150
DROP = {'stand': 0.0, 'kneel': 62.0, 'heels': 92.0, 'sit': 104.0}
SH0 = (12.0, -246.0)            # shoulder, standing
NECK0 = (12.0, -262.0)
HEAD0 = (10.0, -298.0, 29.0, 33.0)


def place_kw(pose):
    """the waist/pivot/neck to give figs.place: none needed (bow and tilt are done in the kit), kept for callers"""
    d = DROP[pose]
    return dict(waist=-150 + d, pivot=(8, -150 + d), neck=(12, -262 + d))


# ------------------------------------------------------------------ arms
def arm2(F, sh, hand, col, skin, lo=3, sleeve_w=16, grip=False, a_wash=0.5, bare=False):
    """an arm from shoulder sh to hand (x, y); the elbow sits below the shoulder-hand line"""
    if hand is None:
        return None
    sx, sy = sh
    hx, hy = hand
    L1, L2 = 76.0, 72.0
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
    ex, ey = max(cand, key=lambda e: e[1] - 0.01 * e[0])
    w = sleeve_w

    def offs(p, q, k):
        v_ = np.array(q, float) - np.array(p, float)
        n = np.array([-v_[1], v_[0]]) / max(1e-6, np.linalg.norm(v_))
        return np.array(p) + n * k, np.array(q) + n * k

    a1, e1 = offs((sx, sy), (ex, ey), w)
    a2, e2 = offs((sx, sy), (ex, ey), -w)
    e3, h3 = offs((ex, ey), (hx, hy), w * 0.78)
    e4, h4 = offs((ex, ey), (hx, hy), -w * 0.78)
    up = smooth(tuple(a1), tuple((e1 + e3) / 2), tuple(h3))
    lo_ = smooth(tuple(h4), tuple((e2 + e4) / 2), tuple(a2))
    sl = np.vstack([up, lo_])
    F.occ(sl, lo=lo)
    F.s(up, w=2.6, lo=lo)
    F.s(lo_, w=2.6, lo=lo)
    if not bare:
        F.s(seg(h3, h4), w=1.8, lo=lo)
    F.wash(sl, col, a_wash, lo=lo)
    _hand(F, hx + 2, hy, skin, grip=grip, lo=lo)
    return (hx, hy)


# ------------------------------------------------------------------ heads, beards, head-cloths
def head_cloth(F, cx, cy, rx, ry, col, lo=2, band=True):
    """a plain cloth over the head, falling behind to the shoulders, with a cord round the brow"""
    g = 'head'
    P = smooth((cx + rx * 0.66, cy - ry * 0.92), (cx - rx * 0.1, cy - ry * 1.22), (cx - rx * 1.06, cy - ry * 0.62),
               (cx - rx * 1.26, cy + ry * 0.5), (cx - rx * 1.42, cy + ry * 1.9), (cx - rx * 0.5, cy + ry * 2.05),
               (cx - rx * 0.46, cy + ry * 0.7), (cx - rx * 0.1, cy - ry * 0.18), (cx + rx * 0.5, cy - ry * 0.56),
               (cx + rx * 0.66, cy - ry * 0.92))
    F.occ(P, g=g, lo=lo)
    F.s(P, w=2.4, g=g, lo=lo)
    F.s(smooth((cx - rx * 0.9, cy + ry * 0.6), (cx - rx * 1.0, cy + ry * 1.3), (cx - rx * 0.92, cy + ry * 1.9)), w=1.2,
        a=0.5, g=g, lo=lo)
    F.wash(P, col, 0.55, g=g, lo=lo)
    if band:
        F.s(smooth((cx + rx * 0.56, cy - ry * 0.7), (cx - rx * 0.2, cy - ry * 0.78), (cx - rx * 0.96, cy - ry * 0.4)), w=2.6,
            g=g, lo=lo)


def short_beard(F, cx, cy, rx, ry, col, lo=2):
    g = 'head'
    P = smooth((cx + rx * 0.66, cy + ry * 0.5), (cx + rx * 1.02, cy + ry * 0.6), (cx + rx * 1.04, cy + ry * 0.98),
               (cx + rx * 0.82, cy + ry * 1.34), (cx + rx * 0.46, cy + ry * 1.46), (cx + rx * 0.1, cy + ry * 1.2),
               (cx - rx * 0.16, cy + ry * 0.8), (cx - rx * 0.2, cy + ry * 0.34), (cx + rx * 0.08, cy + ry * 0.58),
               (cx + rx * 0.4, cy + ry * 0.72), (cx + rx * 0.66, cy + ry * 0.5))
    F.occ(P, g=g, lo=lo)
    F.s(P, w=2.2, g=g, lo=lo)
    F.wash(P, col, 0.6, g=g, lo=lo)
    for k in range(3):
        x0 = cx + rx * (0.2 + 0.22 * k)
        F.s(smooth((x0, cy + ry * 0.92), (x0 + 2, cy + ry * 1.12), (x0, cy + ry * 1.3)), w=1.1, a=0.45, g=g, lo=lo)
    F.s(smooth((cx + rx * 0.62, cy + ry * 0.4), (cx + rx * 0.96, cy + ry * 0.46), (cx + rx * 1.14, cy + ry * 0.62)),
        w=2.6 if col[0] < 150 else 2.2, g=g, lo=lo)


def long_beard(F, cx, cy, rx, ry, tip, lo=5, g='body'):
    """Honi's beard after the sleep: long and white, from the jaw down the front of the chest to tip (x, y) - his belt,
    his knees, or the hand that holds its end up. A soft band, wide at the chin and narrowing to the end."""
    top_b = np.array((cx - rx * 0.15, cy + ry * 0.55))
    top_f = np.array((cx + rx * 1.05, cy + ry * 0.62))
    chin = np.array((cx + rx * 0.6, cy + ry * 1.1))
    tip = np.array(tip, float)
    mid = chin + (tip - chin) * 0.5 + np.array([8.0, 0.0])
    d = tip - chin
    n = np.array([-d[1], d[0]]) / max(1e-6, np.linalg.norm(d))
    if n[0] < 0:
        n = -n
    front = smooth(tuple(top_f), tuple(chin + n * 14 + np.array([6, 0])), tuple(mid + n * 13), tuple(tip + n * 4),
                   tuple(tip))
    back = smooth(tuple(tip), tuple(tip - n * 5), tuple(mid - n * 13), tuple(chin - n * 18), tuple(top_b))
    P = np.vstack([front, back])
    F.occ(P, g=g, lo=lo)
    F.s(front, w=2.3, g=g, lo=lo)
    F.s(back, w=2.3, g=g, lo=lo)
    F.wash(P, (226, 230, 236), 0.45, g=g, lo=lo)
    for k, f_ in enumerate((-0.45, 0.0, 0.45)):
        a_ = chin + n * (f_ * 12) + d * 0.08
        b_ = tip - d * 0.12 + n * (f_ * 4)
        F.s(smooth(tuple(a_), tuple((a_ + b_) / 2 + n * 3), tuple(b_)), w=1.1, a=0.45, g=g, lo=lo)
    F.s(smooth((cx + rx * 0.62, cy + ry * 0.4), (cx + rx * 0.96, cy + ry * 0.46), (cx + rx * 1.14, cy + ry * 0.62)),
        w=2.2, g=g, lo=lo)


def short_hair(F, cx, cy, rx, ry, lo=2):
    g = 'head'
    P = smooth((cx + rx * 0.6, cy - ry * 0.86), (cx - rx * 0.1, cy - ry * 1.1), (cx - rx * 0.96, cy - ry * 0.52),
               (cx - rx * 0.98, cy + ry * 0.12), (cx - rx * 0.56, cy - ry * 0.12), (cx + rx * 0.1, cy - ry * 0.56),
               (cx + rx * 0.6, cy - ry * 0.86))
    F.occ(P, g=g, lo=lo)
    F.s(P, w=2.2, g=g, lo=lo)
    F.wash(P, HAIR, 0.6, g=g, lo=lo)


# ------------------------------------------------------------------ the body
def _band(P, w0, w1):
    P = np.asarray(P, float)
    d = np.gradient(P, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    n /= np.maximum(1e-6, np.linalg.norm(n, axis=1))[:, None]
    ww = np.linspace(w0, w1, len(P))[:, None]
    A, B = P + n * ww, P - n * ww
    return A, B, np.vstack([A, B[::-1]])


def _legs(F, pose, col, skin, stride, lift, girth):
    """legs and the tunic's skirt for a pose (drawn first, behind the arms)"""
    g = girth
    if pose == 'stand':
        st = stride
        hem = -66
        xb, xf = -8 - 20 * st, 14 + 20 * st
        for x, l in ((xb, lift[0]), (xf, lift[1])):
            # bare shin under the tunic, a sandal
            P = np.array([(x - 6, -4 - l), (x + 7, -4 - l), (x + 9, hem + 6), (x - 8, hem + 6)])
            F.occ(P)
            F.s(seg((x - 6, -4 - l), (x - 8, hem + 6)), w=2.2)
            F.s(seg((x + 7, -4 - l), (x + 9, hem + 6)), w=2.2)
            F.wash(P, skin, 0.42)
            ft = smooth((x - 10, -12 - l), (x - 12, -2 - l), (x + 6, -1 - l), (x + 22, -2 - l), (x + 23, -6 - l),
                        (x + 8, -10 - l), (x - 2, -13 - l))
            F.occ(ft)
            F.s(ft, w=2.0)
            F.wash(ft, skin, 0.4)
            F.s(poly((x - 12, -1 - l), (x + 24, -1 - l)), w=2.2, lo=1)
            F.s(poly((x - 2, -9 - l), (x + 8, -3 - l), (x + 16, -7 - l)), w=1.4, lo=1)
        hb, hf = -40 * g - 8 * st, 46 * g + 10 * st
        back = smooth((-32 * g, -150), (-38 * g, -110), (hb, hem))
        front = smooth((42 * g, -150), (46 * g, -110), (hf, hem))
        hemL = smooth((hb, hem), ((hb + hf) / 2, hem + 6), (hf, hem))
        sk = np.vstack([back, hemL, front[::-1]])
        F.occ(sk)
        F.s(back, w=3.0)
        F.s(front, w=3.0)
        F.s(hemL, w=2.6)
        F.s(smooth((-6, -146), (-10, -110), (-12 - 4 * st, hem + 8)), w=1.3, a=0.55)
        F.s(smooth((20, -146), (24, -110), (26 + 5 * st, hem + 8)), w=1.3, a=0.55)
        F.wash(sk, col, 0.5)
        return
    w = -150 + DROP[pose]
    if pose == 'kneel':
        # shins flat on the ground behind, soles up; thighs down to the knees in front
        shin = smooth((44, -8), (-10, -9), (-62, -8), n=14)
        A, B, O = _band(shin, 9, 7)
        F.occ(O, lo=-1)
        F.wash(O, skin, 0.42, lo=-1)
        F.s(A, w=2.2, lo=-1)
        F.s(B, w=2.2, lo=-1)
        F.s(smooth((-62, -18), (-80, -12), (-84, -4), (-62, 0)), w=2.0, lo=-1)            # sole
        F.s(poly((-82, -2), (-60, 1)), w=2.0, lo=-1)
        back = smooth((-32 * g, w), (-40 * g, w + 34), (-34 * g, -24), (-22, -6))
        bottom = smooth((-22, -6), (20, -4), (60, -4))
        front = smooth((60, -4), (64, -24), (50 * g, w + 30), (42 * g, w))
    elif pose == 'heels':
        F.s(smooth((-56, -12), (-74, -8), (-78, -2), (-56, 0)), w=2.0, lo=-1)            # soles under him
        F.s(poly((-76, -1), (-52, 1)), w=2.0, lo=-1)
        back = smooth((-32 * g, w), (-46 * g, w + 30), (-52 * g, -18), (-40, -4))
        bottom = smooth((-40, -4), (20, -2), (70, -4))
        front = smooth((70, -4), (74, -26), (54 * g, w + 16), (42 * g, w))
    else:   # sit: knees up, shins down to bare feet in front
        kx, ky = 82, -104
        sh = smooth((kx + 8, ky + 6), (kx + 18, ky + 50), (kx + 26, -14), n=14)
        A, B, O = _band(sh, 10, 8)
        F.occ(O, lo=-1)
        F.wash(O, skin, 0.42, lo=-1)
        F.s(A, w=2.2, lo=-1)
        F.s(B, w=2.2, lo=-1)
        ft = smooth((kx + 14, -16), (kx + 16, -2), (kx + 34, -1), (kx + 50, -2), (kx + 50, -7), (kx + 34, -12),
                    (kx + 22, -18))
        F.occ(ft, lo=-1)
        F.s(ft, w=2.0, lo=-1)
        F.wash(ft, skin, 0.4, lo=-1)
        F.s(poly((kx + 12, -1), (kx + 52, -1)), w=2.0, lo=-1)
        back = smooth((-32 * g, w), (-40 * g, w + 26), (-36 * g, -12), (-20, -2))
        bottom = smooth((-20, -2), (30, -4), (kx - 4, ky + 30), (kx + 12, ky + 8))
        front = smooth((kx + 12, ky + 8), (kx + 4, ky - 10), (kx - 30, ky + 14), (44 * g, w + 6), (42 * g, w))
    sk = np.vstack([back, bottom, front])
    F.occ(sk)
    F.s(back, w=3.0)
    F.s(bottom, w=2.6)
    F.s(front, w=3.0)
    F.wash(sk, col, 0.5)
    if pose == 'sit':
        F.s(smooth((-10, w + 10), (30, -40), (70, -84)), w=1.3, a=0.5)


def man(who='honi', pose='stand', stride=0.0, lift=(0.0, 0.0), near=None, far=None, eyes='open', mouth='flat',
        brow='soft', bow=0.0, tilt=0.0, staff=None, loaf=None, pod=None, basket=None, jar=None, seed_in=None,
        beard_tip=None, old=False, girth=1.0, grip=None):
    """near / far: hand points (x, y) in figure coordinates, or None for no arm drawn (hidden).
    bow: lean of the upper body (radians, + forward); tilt: the head (+ nods down, - goes back).
    staff: 'near' | 'far' - a staff from that hand to the ground. loaf / pod / seed_in: 'near' | 'far' - held in that hand.
    basket: 'far' - a round basket hanging on the far forearm. jar: (x, y) - the clay jar held in both hands at that point.
    beard_tip: where Honi's long white beard ends (after the sleep); old=True gives the long beard and the paler cloak."""
    drop = DROP[pose]
    if who == 'honi':
        tunic, sleeve, skin = TUNIC_H, (INDIGO2 if old else INDIGO), SKIN_H
    elif who == 'planter':
        tunic, sleeve, skin = STRAW, STRAW, SKIN_O
    elif who == 'grandson':
        tunic, sleeve, skin = STRAW, STRAW, SKIN_G
    else:
        tunic, sleeve, skin = PASSER, PASSER, SKIN_H
    F = Fig()
    pivot = np.array((8.0, -150.0 + drop))
    waist = -150.0 + drop

    def bend(P):
        P = np.asarray(P, float)
        return _bend(P, waist, bow, pivot) if abs(bow) > 1e-4 else P

    # ---- Honi's cloak: a long back panel behind everything (it shows past his back), then the shoulder cape later
    if who == 'honi':
        n0 = len(F.parts)
        if pose == 'stand':
            P = smooth((-2, -256), (-34, -230), (-52, -150), (-60 - 6 * stride, -84), (-30, -78), (0, -150))
        elif pose == 'sit':
            P = smooth((-2, -256 + drop), (-34, -230 + drop), (-48, -150 + drop), (-58, -4), (-20, -2), (0, -150 + drop))
        else:
            P = smooth((-2, -256 + drop), (-34, -230 + drop), (-50, -150 + drop), (-66, -8), (-30, -4), (0, -150 + drop))
        F.occ(P, lo=-3)
        F.s(P[:len(P) * 4 // 5], w=2.6, lo=-3)
        F.wash(P, sleeve, 0.55, lo=-3)
        F.s(smooth((-30, -200 + drop), (-40, -150 + drop), (-44, -110 + drop * 0.6)), w=1.2, a=0.5, lo=-3)
        for p in F.parts[n0:]:
            if pose != 'stand':
                p['P'] = np.asarray(p['P'], float)
            p['P'] = bend(p['P'])
    # ---- legs and skirt (not bent)
    _legs(F, pose, tunic, skin, stride, lift, girth)
    # ---- torso (bent with the bow)
    n_up = len(F.parts)
    back = smooth((-4, -252), (-26 * girth, -206), (-32 * girth, -150))
    front = smooth((28, -248), (38 * girth, -200), (42 * girth, -150))
    back = back + [0, drop]
    front = front + [0, drop]
    body = np.vstack([back, front[::-1], [(14, -262 + drop)]])
    F.occ(body)
    F.s(back, w=3.0)
    F.s(front, w=3.0)
    F.wash(np.vstack([back, front[::-1]]), tunic, 0.5)
    F.s(smooth((-10, -246 + drop), (14, -210 + drop), (38, -176 + drop)), w=1.6, a=0.7)       # the tunic's fold
    # sash (the olive family sash, or Honi's plain belt with the bread bag)
    sy = -150 + drop
    sash = np.array([(-33 * girth, sy - 12), (43 * girth, sy - 12), (43 * girth, sy + 4), (-33 * girth, sy + 4)])
    if who in ('planter', 'grandson'):
        F.occ(sash, lo=0)
        F.s(smooth((-33 * girth, sy - 12), (6, sy - 15), (43 * girth, sy - 12)), w=2.2)
        F.s(smooth((-33 * girth, sy + 4), (6, sy + 1), (43 * girth, sy + 4)), w=2.2)
        F.wash(sash, OLIVE, 0.85)
        F.s(smooth((40, sy - 2), (48, sy + 20), (44, sy + 40)), w=2.0)             # the knot's falling end
        F.s(smooth((46, sy - 2), (56, sy + 18), (54, sy + 36)), w=2.0)
        F.wash(np.array([(40, sy - 2), (46, sy - 2), (56, sy + 18), (54, sy + 36), (44, sy + 40), (48, sy + 20)]), OLIVE,
               0.85)
    else:
        F.s(smooth((-33 * girth, sy - 6), (6, sy - 9), (43 * girth, sy - 6)), w=2.4)
        if who == 'honi':        # the small cloth bag at his belt
            bag = smooth((-6, sy - 4), (-14, sy + 18), (-4, sy + 34), (14, sy + 30), (18, sy + 10), (12, sy - 4))
            F.occ(bag, lo=1)
            F.s(bag, w=2.0, lo=1)
            F.wash(bag, (196, 176, 140), 0.6, lo=1)
    if who == 'honi':            # the cloak over both shoulders, open at the front
        cape = smooth((-6, -258 + drop), (-30, -236 + drop), (-38, -196 + drop), (-10, -186 + drop), (20, -196 + drop),
                      (34, -232 + drop), (26, -252 + drop), (12, -262 + drop))
        F.occ(cape, lo=1)
        F.s(cape, w=2.4, lo=1)
        F.wash(cape, sleeve, 0.6, lo=1)
        F.s(smooth((30, -236 + drop), (40, -190 + drop), (44, -150 + drop)), w=2.0, lo=1)       # the open front edge
    for p in F.parts[n_up:]:
        p['P'] = bend(p['P'])
    # ---- neck and head (bent, then tilted about the neck)
    n_h = len(F.parts)
    cx, cy, rx, ry = HEAD0[0], HEAD0[1] + drop, HEAD0[2], HEAD0[3]
    F.s(seg((4, -268 + drop), (4, -252 + drop)), w=2.2, g='head')
    F.s(seg((24, -270 + drop), (26, -254 + drop)), w=2.2, g='head')
    figs.SKIN = skin
    _face(F, cx, cy, rx, ry, 'ekido' if who == 'planter' else 'tanzan', eyes, mouth, brow)
    figs.SKIN = (240, 206, 170)
    if who == 'honi':
        if not old:
            short_beard(F, cx, cy, rx, ry, HAIR)
        head_cloth(F, cx, cy, rx, ry, CLOTH_H)
    elif who == 'planter':
        short_beard(F, cx, cy, rx, ry, (232, 232, 236))
        head_cloth(F, cx, cy, rx, ry, CLOTH_O)
    elif who == 'grandson':
        short_beard(F, cx, cy, rx, ry, HAIR)
        short_hair(F, cx, cy, rx, ry)
    else:
        head_cloth(F, cx, cy, rx, ry, (200, 190, 170))
    neck = bend([(12.0, -262.0 + drop)])[0]
    for p in F.parts[n_h:]:
        p['lo'] = max(p['lo'], 2)
        P = bend(p['P'])
        if abs(tilt) > 1e-4:
            P = rot(P, neck, tilt)
        p['P'] = P
        p['g'] = 'body'
    sh = bend([(SH0[0], SH0[1] + drop)])[0]
    chin_c = bend([(cx, cy)])[0]
    if abs(tilt) > 1e-4:
        chin_c = rot(np.array([chin_c]), neck, tilt)[0]
    # ---- the far arm (behind the body), then props in the far hand
    if far is not None:
        n0 = len(F.parts)
        arm2(F, (sh[0] - 14, sh[1] + 4), far, sleeve, skin, lo=-1, grip=grip in ('far', 'both'), a_wash=0.4)
        if staff == 'far':
            staff_parts(F, far, lo=-2)
        if loaf == 'far':
            loaf_parts(F, far, lo=-1)
        if pod == 'far':
            pod_parts(F, far, lo=-1)
        if basket == 'far':
            basket_parts(F, far[0] - 2, far[1] - 18, s=0.78, lo=-1)
    # ---- Honi's long white beard (after the sleep): over the body, under the near arm
    if old and who == 'honi':
        n0 = len(F.parts)
        # the head's centre after bow and tilt: the beard starts at the jaw there
        long_beard(F, chin_c[0], chin_c[1], rx, ry, beard_tip if beard_tip is not None else (40, -150 + drop), lo=2)
        head_cloth_again = None
    # ---- the near arm and what it holds
    if near is not None:
        arm2(F, sh, near, sleeve, skin, lo=3, grip=grip in ('near', 'both'))
        if staff == 'near':
            staff_parts(F, near, lo=4)
        if loaf == 'near':
            loaf_parts(F, near, lo=4)
        if pod == 'near':
            pod_parts(F, near, lo=4)
        if seed_in == 'near':
            F.wash(ellpoly(near[0] + 10, near[1] + 6, 4, 3, 8), POD, 1.0, lo=4)
    if jar is not None:
        jar_parts(F, jar[0], jar[1], lo=4)
    return F


# ------------------------------------------------------------------ props (in figure coordinates)
def staff_parts(F, hand, lo=4):
    hx, hy = hand
    F.s(smooth((hx + 8, hy - 62), (hx + 10, hy - 20), (hx + 14, hy + 40), (hx + 18, -2)), w=3.2, lo=lo)
    F.s(arc(hx + 6, hy - 64, 6, 5, 180, 360), w=2.4, lo=lo)


def loaf_parts(F, hand, lo=4):
    hx, hy = hand
    P = ellpoly(hx + 12, hy - 8, 17, 12, 24)
    F.occ(P, lo=lo)
    F.s(np.vstack([P, P[:1]]), w=2.2, lo=lo)
    F.s(arc(hx + 12, hy - 10, 10, 5, 200, 340, 10), w=1.2, a=0.6, lo=lo)
    F.wash(P, BREAD, 0.7, lo=lo)
    _hand(F, hx + 2, hy, SKIN_H, grip=True, lo=lo)


def pod_parts(F, hand, lo=4, ang=-0.6):
    hx, hy = hand
    P = smooth((hx + 8, hy - 2), (hx + 26, hy - 18), (hx + 42, hy - 40))
    P = rot(P, (hx + 8, hy - 2), ang + 0.6)
    F.s(P, w=5.0, lo=lo)
    F.s(P, w=2.0, a=0.4, lo=lo)


def jar_parts(F, x, y, lo=4, tip=0.0):
    """the round clay water jar, its mouth at (x, y) (tip: radians, + pours forward)"""
    body = np.vstack([smooth((x - 10, y), (x - 12, y + 8), (x - 30, y + 22), (x - 32, y + 46), (x - 18, y + 62),
                             (x + 18, y + 62), (x + 32, y + 46), (x + 30, y + 22), (x + 12, y + 8), (x + 10, y))])
    if tip:
        body = rot(body, (x, y + 30), tip)
    F.occ(body, lo=lo)
    F.s(body, w=2.4, lo=lo)
    F.wash(body, CLAY, 0.6, lo=lo)
    top = rot(np.array([(x - 11, y), (x + 11, y)]), (x, y + 30), tip) if tip else np.array([(x - 11, y), (x + 11, y)])
    F.s(top, w=2.6, lo=lo)
    band = smooth((x - 28, y + 24), (x, y + 28), (x + 28, y + 24))
    F.s(rot(band, (x, y + 30), tip) if tip else band, w=1.2, a=0.6, lo=lo)


def basket_parts(F, cx, cy, s=1.0, lo=2, pods=3):
    """a round woven basket hanging on a forearm, rim centred at (cx, cy), a few pods showing"""
    w, h = 44 * s, 42 * s
    body = smooth((cx - w, cy), (cx - w * 0.92, cy + h * 0.6), (cx - w * 0.5, cy + h), (cx + w * 0.5, cy + h),
                  (cx + w * 0.92, cy + h * 0.6), (cx + w, cy))
    top = ellpoly(cx, cy, w, 9 * s, 30)
    P = np.vstack([body, arc(cx, cy, w, 9 * s, 0, -180, 20)])
    rng = np.random.default_rng(5)
    for k in range(pods):
        x0 = cx - w * 0.6 + k * w * 0.5 + rng.uniform(-4, 4)
        F.s(smooth((x0, cy + 2), (x0 + 8, cy - 14 * s), (x0 + 20, cy - 18 * s)), w=4.4, lo=lo)
    F.occ(P, lo=lo)
    F.s(body, w=2.4, lo=lo)
    F.s(np.vstack([top, top[:1]]), w=2.0, lo=lo)
    for k in range(3):
        yy = cy + h * (0.25 + 0.25 * k)
        F.s(smooth((cx - w * (0.95 - 0.12 * k), yy), (cx, yy + 4 * s), (cx + w * (0.95 - 0.12 * k), yy)), w=1.1, a=0.55,
            lo=lo)
    for k in range(5):
        x = cx - w * 0.6 + k * w * 0.3
        F.s(seg((x, cy + 6 * s), (x * 0.96 + cx * 0.04, cy + h * 0.9)), w=1.0, a=0.45, lo=lo)
    F.wash(P, WICKER, 0.6, lo=lo)
    F.s(arc(cx, cy - 4, w * 0.8, 30 * s, 180, 360, 20), w=1.8, lo=lo)       # the handle over the forearm


# ------------------------------------------------------------------ named hand points (figure coordinates)
# standing: shoulder (12, -246); kneel: (12, -184); heels: (12, -154); sit: (12, -142)
H = {
    'side': (30, -118), 'staff': (40, -128), 'staff_lean': (60, -150), 'point_down': (150, -150),
    'palm_waist': (98, -150), 'palm_tip': (128, -138), 'palm_chest': (128, -196), 'trunk': (142, -196),
    'pick_up': (104, -332), 'basket': (52, -142), 'offer': (126, -190), 'mouth': (48, -262), 'beard_hold': (64, -196),
    'thorn_push': (150, -170),
}
