"""People, animals and props for The Loyal Mongoose (Panchatantra, Book 5). Local coords: feet at y=0, up is -y,
facing +x. Built on the Fig / place machinery of the earlier Wisdom Tales (figs.py, figs_mg.py).
Palette from the story plan: one strong indigo (her sari), the mongoose warm grey-brown, the cobra charcoal, the stain
dark umber (never red), the pot terracotta ochre (orange-yellow, never red). No red anywhere in this film."""
import math
import numpy as np
import figs
from figs import Fig, place, _face
from figs_mg import person, _hand, _foot, _headwear, ARM_HANDS, SKINS
from ink2 import seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot

# palette
SARI = (79, 111, 168)         # indigo blue
SARI2 = (60, 86, 140)         # the sari's border, a shade deeper
MONG = (165, 142, 111)        # warm grey-brown
MONG_D = (128, 108, 84)       # its darker ticks
UMBER = (74, 54, 40)          # the stain only
CHAR = (58, 58, 60)           # the cobra only
POT = (217, 160, 102)         # terracotta ochre, orange-yellow
WATERB = (185, 214, 226)      # spilled water
WALL = (234, 219, 184)        # mud wall cream
STRAW = (227, 211, 160)
NEEMG = (157, 176, 122)
WOOD = (185, 139, 90)         # cradle wood
CLOTH = (243, 234, 214)
SKY = (246, 233, 200)
DUSKB = (169, 182, 198)
LAMPG = (242, 196, 107)
SKIN_W = (204, 156, 116)      # her skin
SKIN_B = (226, 186, 150)      # the baby
OCHREH = (220, 196, 140)      # the husband's pale ochre
HAIR = (40, 36, 38)

# her arm poses (near arm unless named far_): hand positions in standing coords (shoulder at (12, -246)).
# Every arm bends with the elbow BELOW the shoulder-hand line (the elbow side is chosen as the lower of the two).
ARM_HANDS.update({
    'm_side': (30, -128),        # hanging loose at her side
    'm_pot': (44, -366),         # steadying the full pot on her head: hand above the shoulder, elbow lower, soft curve
    'm_potb': (-18, -366),       # the other hand on the pot's far side (far arm), elbow back and low
    'm_hip': (60, -146),         # arm round the empty pot (or the baby) on her hip, elbow low and close
    'm_babe': (52, -196),        # the baby held at chest height, elbow down and close
    'm_reach': (128, -110),      # reaching forward and down: long, nearly straight
    'm_down': (100, -60),        # reaching low to the floor (with a deep bow)
    'm_cradle': (118, -150),     # both hands on the cradle's edge: forward and down, elbows soft
    'm_open': (96, -150),        # empty open hands, low in front of her after the throw
    'm_swing': (10, -120),       # walking: the free arm swinging low
})
_SH = (12, -246)


def hand_at(xy):
    ARM_HANDS['_mo'] = tuple(xy)
    return '_mo'


def _arm(F, pose, skin, sh=_SH, lo=3, bangles=True, sleeve_col=SARI):
    """a bare arm with a short indigo blouse sleeve; the elbow on the lower side of the shoulder-hand line"""
    if pose is None:
        return
    hx, hy = ARM_HANDS[pose] if isinstance(pose, str) else pose
    hx, hy = hx + (sh[0] - _SH[0]), hy + (sh[1] - _SH[1])
    sx, sy = sh
    L1, L2 = 78.0, 74.0
    dx, dy = hx - sx, hy - sy
    d = max(1.0, math.hypot(dx, dy))
    d2 = min(d, L1 + L2 - 1)
    a = math.atan2(dy, dx)
    c = (L1 * L1 + d2 * d2 - L2 * L2) / (2 * L1 * d2)
    b = math.acos(max(-1, min(1, c)))
    e1 = (sx + L1 * math.cos(a + b), sy + L1 * math.sin(a + b))
    e2 = (sx + L1 * math.cos(a - b), sy + L1 * math.sin(a - b))
    ex, ey = e1 if e1[1] >= e2[1] else e2
    if d > L1 + L2 - 1:          # out of reach: the arm straight toward the hand
        ex, ey = sx + L1 * math.cos(a), sy + L1 * math.sin(a)
        hx, hy = sx + (L1 + L2 - 1) * math.cos(a), sy + (L1 + L2 - 1) * math.sin(a)
    w = 13.0

    def offs(p, q, k):
        v_ = np.array(q, float) - np.array(p, float)
        n = np.array([-v_[1], v_[0]]) / max(1e-6, np.linalg.norm(v_))
        return np.array(p) + n * k, np.array(q) + n * k

    a1, e1_ = offs((sx, sy), (ex, ey), w)
    a2, e2_ = offs((sx, sy), (ex, ey), -w)
    e3, h3 = offs((ex, ey), (hx, hy), w * 0.75)
    e4, h4 = offs((ex, ey), (hx, hy), -w * 0.75)
    up = smooth(tuple(a1), tuple((e1_ + e3) / 2), tuple(h3))
    lo_ = smooth(tuple(h4), tuple((e2_ + e4) / 2), tuple(a2))
    sl = np.vstack([up, lo_])
    F.occ(sl, lo=lo)
    F.s(up, w=2.5, lo=lo)
    F.s(lo_, w=2.5, lo=lo)
    F.wash(sl, skin, 0.42, lo=lo)
    # short blouse sleeve over the top of the upper arm
    m1 = np.array(a1) + (np.array(e1_) - np.array(a1)) * 0.32
    m2 = np.array(a2) + (np.array(e2_) - np.array(a2)) * 0.32
    S = np.array([a1, m1, m2, a2], float)
    F.occ(S, lo=lo)
    F.s(seg(m1, m2), w=2.0, lo=lo)
    F.wash(S, sleeve_col, 0.6, lo=lo)
    if bangles:                  # two thin bangles at the wrist
        u = np.array([hx - ex, hy - ey]) / max(1e-6, math.hypot(hx - ex, hy - ey))
        n = np.array([-u[1], u[0]])
        for k in (0.78, 0.86):
            p = np.array([ex, ey]) + (np.array([hx, hy]) - np.array([ex, ey])) * k
            F.s(np.array([p + n * w * 0.85, p - n * w * 0.85]), w=1.3, a=0.85, lo=lo)
    _hand(F, hx + 2, hy, skin, lo=lo)


def _bun(F, cx=10, cy=-298, rx=29, ry=33, lo=5):
    """dark hair close to the head, parted, and a low bun at the nape"""
    g = 'head'
    P = smooth((cx + rx * 0.66, cy - ry * 0.86), (cx - rx * 0.1, cy - ry * 1.1), (cx - rx * 0.98, cy - ry * 0.5),
               (cx - rx * 1.02, cy + ry * 0.25), (cx - rx * 0.62, cy + ry * 0.15), (cx - rx * 0.2, cy - ry * 0.5),
               (cx + rx * 0.66, cy - ry * 0.86))
    F.occ(P, g=g, lo=lo)
    F.s(P, w=2.2, g=g, lo=lo)
    F.ink(P, g=g, lo=lo, a=0.62)
    B = ellpoly(cx - rx * 1.02, cy + ry * 0.32, 13, 11, 18)
    F.occ(B, g=g, lo=lo)
    F.s(np.vstack([B, B[:1]]), w=2.2, g=g, lo=lo)
    F.ink(B, g=g, lo=lo, a=0.7)


def pot_fig(F, cx, cy, s=1.0, lo=6, g='body', full=True):
    """the round clay water pot, mouth up, centred at (cx, cy) (body radius 30 s)"""
    r = 30 * s
    body = smooth((cx - 10 * s, cy - r * 0.95), (cx - r * 0.9, cy - r * 0.55), (cx - r * 1.02, cy + r * 0.2),
                  (cx - r * 0.7, cy + r * 0.85), (cx, cy + r * 1.02), (cx + r * 0.7, cy + r * 0.85),
                  (cx + r * 1.02, cy + r * 0.2), (cx + r * 0.9, cy - r * 0.55), (cx + 10 * s, cy - r * 0.95))
    neck = np.array([(cx - 10 * s, cy - r * 0.95), (cx - 13 * s, cy - r * 1.3), (cx + 13 * s, cy - r * 1.3),
                     (cx + 10 * s, cy - r * 0.95)])
    P = np.vstack([body, neck[::-1][1:3]])
    F.occ(P, g=g, lo=lo)
    F.s(body, w=2.6, g=g, lo=lo)
    F.s(neck, w=2.2, g=g, lo=lo)
    F.s(ell(cx, cy - r * 1.3, 13 * s, 3.5 * s), w=1.8, g=g, lo=lo)
    F.s(arc(cx, cy - r * 0.2, r * 0.92, r * 0.25, 20, 160, 16), w=1.2, a=0.5, g=g, lo=lo)
    F.wash(P, POT, 0.7, g=g, lo=lo)


def baby_in_arms(F, cx, cy, lo=4, ang=0.28):
    """the baby: a pale cloth roll with one small round head, asleep, held across the chest"""
    c = np.array([cx, cy])
    R = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
    P = (ellpoly(0, 0, 38, 19, 28)) @ R.T + c
    F.occ(P, lo=lo)
    F.s(np.vstack([P, P[:1]]), w=2.4, lo=lo)
    F.s(np.array([c + R @ np.array([-8, -15]), c + R @ np.array([-4, 16])]), w=1.3, a=0.6, lo=lo)
    F.wash(P, CLOTH, 0.75, lo=lo)
    h = c + R @ np.array([34, -10])
    H = ellpoly(h[0], h[1], 13, 12, 20)
    F.occ(H, lo=lo + 1)
    F.s(ell(h[0], h[1], 13, 12), w=2.0, lo=lo + 1)
    F.wash(H, SKIN_B, 0.45, lo=lo + 1)
    F.s(arc(h[0] + 4, h[1] + 1, 4, 2.5, 20, 160, 8), w=1.5, lo=lo + 1)          # closed eye
    F.s(smooth((h[0] - 6, h[1] - 12), (h[0] - 1, h[1] - 16), (h[0] + 2, h[1] - 12)), w=1.4, lo=lo + 1)   # curl


def mother(arm='m_side', far_arm=None, eyes='open', mouth='flat', brow='soft', stride=0.0, lift=(0.0, 0.0),
           pot=None, baby=None):
    """the mother standing or walking. pot: None | 'head' | 'hip'. baby: None | 'chest' | 'hip'"""
    F = Fig()
    # far arm (behind the body)
    if far_arm:
        n0 = len(F.parts)
        _arm(F, far_arm, SKIN_W, sh=(-2, -242), lo=-1, bangles=True)
        for p in F.parts[n0:]:
            if p['k'] == 'w':
                p['a'] *= 0.8
    G = person('sari', SARI, None, None, SARI, None, SKIN_W, stride, lift, None, eyes, mouth, brow, who='tanzan',
               girth=0.86)
    F.parts += G.parts
    _bun(F)
    # the sari's end over her near shoulder, falling down the back
    P = smooth((-6, -262), (-26, -226), (-36, -170), (-40, -110), (-30, -104), (-20, -170), (-4, -230), (14, -258))
    F.occ(P, lo=1)
    F.s(P, w=2.2, lo=1)
    F.wash(P, SARI2, 0.55, lo=1)
    F.s(smooth((-38, -110), (-30, -104)), w=2.0, lo=1)
    if pot == 'hip':
        pot_fig(F, 50, -150, 0.9, lo=2)
    if baby == 'hip':
        baby_in_arms(F, 44, -170, lo=2, ang=-0.5)
    if baby == 'chest':
        baby_in_arms(F, 48, -200, lo=4)
    _arm(F, arm, SKIN_W, lo=5)
    if pot == 'head':
        pot_fig(F, 14, -362, 1.0, lo=7, g='body')
        # a soft ring of cloth under the pot
        F.s(ell(14, -333, 22, 5), w=1.6, lo=7)
    return F


# ------------------------------------------------------------------ seated and kneeling (seat at y=0, feet down at legh)
SEAT_NECK = (14, -206)
SEAT_KW = dict(waist=-40, pivot=(8, -40), neck=SEAT_NECK)
_SSH = (12, -188)


def _upper(F, arm, far_arm, eyes, mouth, brow, baby=None, ang=0.28):
    """torso, arms, head of a seated woman (shoulders at about -188, head centre (10, -240))"""
    back = smooth((-6, -200), (-24, -176), (-30, -130), (-30, -60), (-28, -20))
    front = smooth((24, -196), (32, -170), (36, -130), (34, -70), (40, -36))
    torso = np.vstack([back, smooth((-28, -20), (8, -30), (40, -36)), front[::-1], [(12, -206)]])
    if far_arm:
        n0 = len(F.parts)
        _arm(F, far_arm, SKIN_W, sh=(-2, -184), lo=-1)
        for p in F.parts[n0:]:
            if p['k'] == 'w':
                p['a'] *= 0.8
    F.occ(torso, lo=1)
    F.s(back, w=3.0, lo=1)
    F.s(front, w=3.0, lo=1)
    F.wash(np.vstack([back, front[::-1]]), SARI, 0.5, lo=1)
    P = smooth((-6, -204), (-24, -170), (-32, -110), (-34, -50), (-22, -46), (-16, -110), (-2, -170), (14, -200))
    F.occ(P, lo=2)
    F.s(P, w=2.2, lo=2)
    F.wash(P, SARI2, 0.55, lo=2)
    if baby == 'chest':
        baby_in_arms(F, 46, -140, lo=3, ang=ang)
    _arm(F, arm, SKIN_W, sh=_SSH, lo=4)
    n0 = len(F.parts)
    F.s(seg((4, -210), (4, -196)), w=2.2, g='head')
    F.s(seg((24, -212), (26, -198)), w=2.2, g='head')
    figs.SKIN = SKIN_W
    _face(F, 10, -240, 29, 33, 'tanzan', eyes, mouth, brow)
    figs.SKIN = (240, 206, 170)
    _bun(F, 10, -240)
    for p in F.parts[n0:]:
        p['lo'] = max(p['lo'], 5)


def mother_seated(arm='m_babe', far_arm=None, eyes='open', mouth='flat', brow='soft', legh=110, baby=None):
    """seated on a step: the sari falls over the knees to the ankles; bare feet on the ground at y=legh"""
    F = Fig()
    for dx, lo in ((-10, -1), (0, 0)):
        _foot(F, 74 + dx, 0, SKIN_W)
        for p in F.parts[-3:]:
            p['P'] = p['P'] + np.array([0, legh])
            p['lo'] = lo
    sk = smooth((-34, -40), (60, -42), (92, -26), (98, legh * 0.5), (100, legh - 8), (60, legh - 4), (40, legh * 0.4),
                (-30, 6))
    F.occ(sk, lo=1)
    F.s(smooth((-34, -40), (60, -42), (92, -26), (98, legh * 0.5), (100, legh - 8)), w=2.8, lo=1)
    F.s(smooth((100, legh - 8), (80, legh - 2), (60, legh - 4)), w=2.4, lo=1)
    for k in range(3):
        F.s(seg((62 + 10 * k, -20), (66 + 10 * k, legh - 12)), w=1.2, a=0.5, lo=1)
    F.wash(sk, SARI, 0.5, lo=1)
    _upper(F, arm, far_arm, eyes, mouth, brow, baby=baby)
    return F


KNEEL_UP = 64                    # the seat (on her heels) sits this far above the ground
KNEEL_KW = dict(waist=-40 - KNEEL_UP, pivot=(8, -40 - KNEEL_UP), neck=(14, -206 - KNEEL_UP))


def mother_kneel(arm='m_babe', far_arm=None, eyes='open', mouth='flat', brow='soft', baby=None, mong=False):
    """kneeling, sitting back on her heels; the sari over the folded legs; feet at y=0 (the ground)"""
    F = Fig()
    sk = smooth((-44, -46), (40, -50), (92, -34), (110, -10), (104, 0), (-40, 0), (-50, -20), (-44, -46))
    F.occ(sk, lo=1)
    F.s(smooth((-44, -46), (40, -50), (92, -34), (110, -10), (104, 0)), w=2.8, lo=1)
    F.s(seg((-46, 0), (104, 0)), w=2.4, lo=1)
    F.s(smooth((-50, -20), (-56, -6), (-40, 0)), w=2.2, lo=1)
    F.wash(sk, SARI, 0.5, lo=1)
    _foot(F, -56, 0, SKIN_W)                  # the sole of one bare foot at the back
    n0 = len(F.parts)
    _upper(F, arm, far_arm, eyes, mouth, brow, baby=baby)
    for p in F.parts[n0:]:
        p['P'] = p['P'] + np.array([0, -KNEEL_UP + 46])
    if mong:                      # the curled mongoose gathered against her chest: only its back and tail tip show
        cx, cy = 52, -150 - KNEEL_UP + 46 + 8
        P = smooth((cx - 30, cy + 10), (cx - 26, cy - 16), (cx, cy - 26), (cx + 28, cy - 18), (cx + 34, cy + 4),
                   (cx + 16, cy + 16), (cx - 30, cy + 10))
        F.occ(P, lo=3)
        F.s(P, w=2.4, lo=3)
        for k in range(5):
            x = cx - 18 + 10 * k
            F.s(seg((x, cy - 14 + abs(k - 2) * 3), (x + 4, cy - 20 + abs(k - 2) * 3)), w=1.2, a=0.55, lo=3)
        F.wash(P, MONG, 0.6, lo=3)
        T = smooth((cx + 30, cy + 6), (cx + 46, cy + 20), (cx + 40, cy + 34), (cx + 26, cy + 38))
        F.s(T, w=2.2, lo=3)
        # her near arm comes round over it (drawn after, so it is in front)
        n1 = len(F.parts)
        _arm(F, (48, -168), SKIN_W, sh=_SSH, lo=4)
        for p in F.parts[n1:]:
            p['P'] = p['P'] + np.array([0, -KNEEL_UP + 46])
    return F


def mother_floor(arm='m_cradle', eyes='open', mouth='flat', brow='soft'):
    """sitting on the floor (kneeling back on her heels), one hand on the cradle's edge"""
    return mother_kneel(arm=arm, eyes=eyes, mouth=mouth, brow=brow)


def husband(stride=0.0, lift=(0.0, 0.0)):
    """the husband, far off: pale ochre dhoti and turban, a cloth bag on his shoulder, walking away"""
    F = person('dhoti', OCHREH, (236, 226, 204), 'turban', (236, 222, 186), 'short', SKINS[0], stride, lift, 'm_swing',
               'open', 'flat', 'soft', who='tanzan', girth=1.0)
    bag = smooth((-52, -200), (-14, -204), (-12, -160), (-30, -148), (-54, -160), (-52, -200))
    F.s(smooth((-4, -252), (-20, -230), (-34, -204)), w=2.2, lo=1)
    F.occ(bag, lo=1)
    F.s(bag, w=2.4, lo=1)
    F.wash(bag, (200, 176, 130), 0.6, lo=1)
    return F


# ------------------------------------------------------------------ the mongoose
def _ticks(F, pts, ang, L=7, a=0.55, lo=2, g='body', out=1.0):
    for (x, y) in pts:
        F.s(np.array([(x, y), (x + L * out * math.cos(ang), y + L * out * math.sin(ang))]), w=1.2, a=a, g=g, lo=lo)


def _ftube(F, C, w0, w1, lo=0, g='body', col=None, a=0.62, ticks=0, fur=1.0, tip_dark=True):
    """a tapering outlined tube along the centre line C (Fig coords): the tail, a leg"""
    C = np.asarray(C, float)
    d = np.gradient(C, axis=0)
    N = np.stack([-d[:, 1], d[:, 0]], 1)
    N /= np.maximum(1e-6, np.linalg.norm(N, axis=1))[:, None]
    wv = np.linspace(w0, w1, len(C))[:, None]
    A, B = C + N * wv, C - N * wv
    tip = smooth(tuple(A[-1]), tuple(C[-1] + d[-1] / max(1e-6, np.linalg.norm(d[-1])) * (w1 + 2)), tuple(B[-1]))
    P = np.vstack([A, tip, B[::-1]])
    F.occ(P, g=g, lo=lo)
    F.wash(P, col or MONG, a, g=g, lo=lo)
    F.s(np.vstack([A, tip]), w=2.2, g=g, lo=lo)
    F.s(B, w=2.2, g=g, lo=lo)
    if tip_dark:
        n = len(C)
        F.wash(np.vstack([A[int(n * 0.8):], tip, B[int(n * 0.8):][::-1]]), MONG_D, 0.45, g=g, lo=lo)
    for k in range(1, ticks + 1):
        i = int(len(C) * k / (ticks + 1))
        F.s(np.array([A[i], A[i] + N[i] * 5 * fur + d[i] / max(1e-6, np.linalg.norm(d[i])) * 4]), w=1.1, a=0.45, g=g, lo=lo)


def _mhead(F, hx, hy, eye='open', stain=False, yawn=False, ear_up=True, lo=4, s=1.0, line_only=False, a=1.0, g='head'):
    """the mongoose's head facing +x, (hx, hy) the back of the skull: a round crown, a long tapering snout, a small
    round ear, one bright dot eye"""
    X = lambda x, y: (hx + x * s, hy + y * s)
    if yawn:
        top = smooth(X(-14, 4), X(-12, -10), X(0, -16), X(16, -14), X(32, -8), X(46, -4))
        low = smooth(X(42, 10), X(30, 18), X(14, 20), X(0, 16), X(-14, 4))
        P = np.vstack([top, low])
    else:
        P = smooth(X(-14, 4), X(-12, -10), X(0, -16), X(16, -14), X(32, -7), X(46, -1), X(44, 3), X(30, 7), X(12, 12),
                   X(-6, 13), X(-14, 4))
    if not line_only:
        F.occ(P, g=g, lo=lo)
        F.wash(P, MONG, 0.62, g=g, lo=lo)
        F.wash(smooth(X(6, 10), X(24, 6), X(40, 2), X(28, 9), X(6, 10)), (212, 198, 174), 0.5, g=g, lo=lo)   # pale cheek
    F.s(P, w=2.4 if s < 2 else 3.0, a=a, g=g, lo=lo)
    F.s(ell(*X(46, -1), 2.6 * s, 2.4 * s), w=2.6, a=a, g=g, lo=lo)
    if not line_only:
        F.ink(ellpoly(*X(46, -1), 2.4 * s, 2.2 * s, 10), g=g, lo=lo, a=0.85 * a)
    if yawn:   # the open mouth: five small sharp ticks along the upper jaw
        F.s(smooth(X(44, 1), X(30, 0), X(14, 2), X(2, 6)), w=1.6, a=a, g=g, lo=lo)
        for k in range(5):
            x0, y0 = X(36 - 7 * k, 0.5 + 0.5 * k)
            F.s(poly((x0 - 2 * s, y0), (x0, y0 + 6 * s), (x0 + 2 * s, y0)), w=1.4, a=a, g=g, lo=lo)
        if not line_only:
            F.wash(np.vstack([smooth(X(42, 2), X(26, 2), X(6, 7)), smooth(X(6, 12), X(20, 16), X(36, 12))]),
                   (110, 92, 86), 0.5, g=g, lo=lo)
    # ear: a small round ear behind the crown
    E = arc(*X(-4, -14), 6.5 * s, 6 * s, 150, 390, 14)
    F.s(E, w=2.0, a=a, g=g, lo=lo)
    ex, ey = X(14, -5)
    if eye == 'open':
        F.s(ell(ex, ey, 3.0 * s, 3.0 * s), w=1.6, a=a, g=g, lo=lo)
        if not line_only:
            F.ink(ellpoly(ex + 0.3 * s, ey, 2.2 * s, 2.2 * s, 12), g=g, lo=lo, a=0.9 * a)
            F.wash(ellpoly(ex - 0.8 * s, ey - 0.9 * s, 0.8 * s, 0.8 * s, 8), (250, 248, 240), 1.0, g=g, lo=lo + 1)
    elif eye == 'closed':
        F.s(arc(ex, ey - 1 * s, 4.5 * s, 2.6 * s, 20, 160, 10), w=1.8, a=a, g=g, lo=lo)
    if stain and not line_only:
        # ONE small soft smudge of dark umber on the muzzle and chin: no drips, no streaks
        F.wash(ellpoly(*X(36, 5), 8 * s, 5.5 * s, 16), UMBER, 0.5, g=g, lo=lo)
        F.wash(ellpoly(*X(37, 5), 4.5 * s, 3.5 * s, 12), UMBER, 0.35, g=g, lo=lo)
    if not line_only:
        for dy in (-1, 3):
            F.s(seg(X(36, 1), X(50, dy - 1)), w=0.9, a=0.4, g=g, lo=lo)


def _leg(F, top, foot, w0=8, w1=5, lo=2, dk=1.0):
    C = smooth(top, ((top[0] + foot[0]) / 2 + 2, (top[1] + foot[1]) / 2), foot, n=10)
    _ftube(F, C, w0, w1, lo=lo, a=0.62 * dk, tip_dark=False)
    F.s(arc(foot[0] + 4, foot[1] - 2, 7, 3.5, 180, 360, 8), w=2.0, lo=lo)


def mongoose(pose='stand', eye='open', stain=False, tail=0.0, bristle=False, legs=0.0, breathe=0.0):
    """pose: stand | sit | curl | lie | run | crouch | yawn | look. Feet at y=0, facing +x. Standing it is about 56 px
    to the top of the back at s=1, about 150 px nose to rump, the tail as long again. legs: a walk/run phase; tail:
    lift of the tail tip (0 low, 1 up)."""
    F = Fig()
    fur = 1.7 if bristle else 1.0
    if pose in ('stand', 'run', 'crouch'):
        ln = {'stand': 1.0, 'run': 1.18, 'crouch': 1.05}[pose]
        lg = {'stand': 18, 'run': 16, 'crouch': 8}[pose]
        h = {'stand': 36, 'run': 30, 'crouch': 30}[pose] + breathe * 2
        by = -lg                                  # belly line
        # tail (behind everything): thick at the rump, tapering, as long as the body
        tb = (-50 * ln, by - h * 0.5)
        tw = 16 if bristle else 12
        T = smooth(tb, (-100 * ln, by - h * 0.35 + 6 - 8 * tail), (-140 * ln, by - h * 0.4 - 4 - 26 * tail),
                   (-176 * ln, by - h * 0.5 - 14 - 40 * tail), n=28)
        _ftube(F, T, tw, 1.0, lo=0, ticks=5, fur=fur)
        # far legs (behind the body, a shade darker)
        ph = legs
        amp = 20 if pose == 'run' else 9
        hips = (-40 * ln, by + 2)
        shs = (34 * ln, by + 2)
        for side, lo_, dk in ((0, 0, 0.8), (1, 2, 1.0)):
            for (x0, y0), off in ((hips, 0.0), (shs, math.pi)):
                sw = math.sin(ph + off + side * math.pi) * amp
                if pose == 'run':
                    sw += -16 if x0 < 0 else 16
                fx = x0 + 6 * side + sw
                _leg(F, (x0 + 6 * side, y0 - 8), (fx, -2), lo=lo_, dk=dk)
        body = smooth((-62 * ln, by - h * 0.3), (-56 * ln, by - h * 0.85), (-30 * ln, by - h * 1.02), (0, by - h * 1.0),
                      (30 * ln, by - h * 0.92), (52 * ln, by - h * 0.7), (62 * ln, by - h * 0.45), (54 * ln, by - h * 0.05),
                      (20 * ln, by + 3), (-30 * ln, by + 3), (-58 * ln, by - h * 0.05), (-62 * ln, by - h * 0.3))
        F.occ(body, lo=1)
        F.s(body, w=2.6, lo=1)
        F.wash(body, MONG, 0.62, lo=1)
        F.wash(smooth((-50 * ln, by - 4), (0, by + 1), (40 * ln, by - 6), (0, by - h * 0.3), (-50 * ln, by - 4)),
               (212, 198, 174), 0.35, lo=1)
        pts = [(-46 * ln + 15 * k, by - h * (0.88 + 0.12 * math.sin(k * 0.8 + 1.2)) - 1) for k in range(7)]
        _ticks(F, pts, -1.75, L=6 * fur, a=0.45 + 0.25 * bristle, lo=1)
        if bristle:
            _ticks(F, [(-56 * ln, by - h * 0.6), (-58 * ln, by - h * 0.4)], math.pi * 1.1, L=8, a=0.6, lo=1)
        _mhead(F, 56 * ln, by - h * 0.78 - (4 if pose == 'stand' else 0), eye=eye, stain=stain, lo=3)
        return F
    if pose in ('sit', 'yawn', 'look'):
        # tail behind, along the ground, curling forward round the feet
        T = smooth((-24, -12), (-60, -8), (-86, -6), (-90, 4) if False else (-80, 2), (-40, 4), (10, 2), (44, -6), n=30)
        _ftube(F, T, 11 if not bristle else 14, 1.0, lo=0, ticks=4, fur=fur)
        body = smooth((-28, 0), (-38, -30), (-34, -66), (-18, -92), (4, -100), (20, -90), (26, -60), (20, -24),
                      (8, 0), (-28, 0))
        F.occ(body, lo=1)
        F.s(body, w=2.6, lo=1)
        F.wash(body, MONG, 0.62, lo=1)
        F.wash(smooth((8, -90), (22, -70), (20, -36), (10, -12), (2, -40), (4, -80), (8, -90)), (212, 198, 174), 0.45, lo=1)
        _ticks(F, [(-34, -36 - 10 * k) for k in range(5)], math.pi * 1.06, L=6 * fur, a=0.5, lo=1)
        F.s(arc(-16, -22, 20, 20, 200, 320, 12), w=1.6, a=0.6, lo=1)        # haunch
        F.occ(ellpoly(4, -4, 14, 5, 12), lo=2)
        F.s(arc(4, -3, 14, 5, 180, 360, 10), w=2.2, lo=2)                  # hind foot
        F.wash(ellpoly(4, -4, 14, 5, 12), MONG, 0.6, lo=2)
        for dx, dk in ((-5, 0.8), (4, 1.0)):                               # front paws hanging at the chest
            _leg(F, (14 + dx, -78), (24 + dx, -52), w0=6, w1=4.5, lo=2, dk=dk)
        if pose == 'look':
            _mhead(F, -2, -112, eye=eye, stain=stain, lo=3)
        else:
            _mhead(F, -4, -108, eye=eye, stain=stain, yawn=pose == 'yawn', lo=3)
        return F
    if pose in ('curl', 'lie'):
        # curled on its side in a ring, nose to tail. curl: the nose tucked under the tail tip, eye a closed stroke.
        # lie: the same ring with the head up, chin on its front paws.
        R = smooth((-60, -4), (-66, -30), (-46, -54), (-8, -62), (30, -56), (56, -36), (62, -10), (48, -2), (-60, -4))
        ys = 1.0 if pose == 'curl' else 0.7     # lying stretched: a long low body, never a dome (read as an armadillo)
        R = R * np.array([1.08 if ys < 1 else 1.0, ys])
        F.occ(R, lo=1)
        F.s(R, w=2.6, lo=1)
        F.wash(R, MONG, 0.62 + 0.04 * breathe, lo=1)
        if ys == 1.0:
            F.s(smooth((-46, -38), (-10, -50), (30, -42)), w=1.4, a=0.45, lo=1)      # the fold of the curled back
        _ticks(F, [(-44 + 15 * k, (-58 + abs(k - 2.5) * 2.6) * ys) for k in range(7)], -1.7, L=6, a=0.45, lo=1)
        if pose == 'curl':
            # the head tucked down at the front, eye closed
            _mhead(F, 6, -24, eye='closed', stain=False, lo=2)
            # the tail wraps along the front and its tip lies over the nose
            T = smooth((-60, -14), (-50, -2), (-10, 2), (30, 0), (56, -8), (66, -20), (56, -30), n=30)
            _ftube(F, T, 9, 1.5, lo=3, ticks=4)
        else:
            T = smooth((-58, -12), (-84, -4), (-120, -4), (-150, -14), n=24)
            _ftube(F, T, 9, 1.0, lo=0, ticks=4)
            _leg(F, (30, -8), (62, -3), w0=6, w1=5, lo=2)
            _mhead(F, 46, -20 - 8 * tail, eye=eye, stain=stain, lo=3)
        return F
    raise ValueError(pose)


def mong_head_big(eye='open', stain=True, s=3.4):
    """head and shoulders for the close insert (shot 16): the head about 200 px long at s=3.4; centre near (0, 0)"""
    F = Fig()
    sh = smooth((-190, 180), (-170, 60), (-120, -10), (-50, -40), (10, -20), (60, 40), (90, 180))
    P = np.vstack([sh, [(90, 220), (-190, 220)]])
    F.occ(P, lo=0)
    F.s(sh, w=3.0, lo=0)
    F.wash(P, MONG, 0.6, lo=0)
    F.wash(smooth((10, -10), (60, 60), (70, 180), (20, 180), (0, 40), (10, -10)), (212, 198, 174), 0.4, lo=0)
    _ticks(F, [(-160 + 34 * k, 50 - 20 * k + 3 * k * k) for k in range(6)], -1.9, L=16, a=0.45, lo=0)
    _mhead(F, -60, -70, eye=eye, stain=stain, lo=2, s=s, g='body')
    return F


# ------------------------------------------------------------------ the cobra (item lists in world coordinates)
def tube(C, w0, w1, col=CHAR, L=30, a=1.0, wa=0.7, k=1.0):
    """a smooth tapering ink tube along the centre line C (the first fraction k of it)"""
    C = np.asarray(C, float)
    n = max(2, int(round(len(C) * min(1.0, k))))
    C = C[:n]
    if len(C) < 2:
        return []
    d = np.gradient(C, axis=0)
    N = np.stack([-d[:, 1], d[:, 0]], 1)
    N /= np.maximum(1e-6, np.linalg.norm(N, axis=1))[:, None]
    wv = np.linspace(w0, w1, len(C))[:, None]
    A, B = C + N * wv, C - N * wv
    P = np.vstack([A, B[::-1]])
    return [('f', P, a, L), ('w', P, col, wa * a, L), ('s', A, 2.6, a, L + 1), ('s', B, 2.6, a, L + 1)]


def cobra_items(C, rear=0.0, hood=0.0, L=30, a=1.0, k=1.0, eye=True, tail_first=True):
    """C: centre line from the TAIL (first point) to the HEAD (last point). The last part rises when rear > 0 (already
    built into C by the caller), hood opens a plain leaf shape behind the head. One dot eye; no fangs, no tongue."""
    C = np.asarray(C, float)
    out = tube(C, 3.0, 15.0, L=L, a=a, k=k)
    n = max(2, int(round(len(C) * min(1.0, k))))
    hx, hy = C[n - 1]
    dx, dy = C[n - 1] - C[max(0, n - 4)]
    ang = math.atan2(dy, dx)
    if hood > 0.02 and k >= 0.999:
        # the hood: a plain leaf shape spread round the neck just below the head, in front of the neck line
        ys = C[:n, 1]
        j = int(np.argmin(np.abs(ys[n // 2:] - (hy + 52)))) + n // 2
        cx, cy = C[j]
        hw, hh = 12 + 20 * hood, 66
        H = smooth((cx, cy - hh * 0.75), (cx - hw * 0.8, cy - hh * 0.35), (cx - hw, cy + hh * 0.1),
                   (cx - hw * 0.6, cy + hh * 0.5), (cx, cy + hh * 0.62), (cx + hw * 0.6, cy + hh * 0.5),
                   (cx + hw, cy + hh * 0.1), (cx + hw * 0.8, cy - hh * 0.35), (cx, cy - hh * 0.75))
        out += [('f', H, a, L + 2), ('w', H, CHAR, 0.75 * a, L + 2), ('s', H, 2.6, a, L + 2)]
        out += [('s', smooth((cx - hw * 0.5, cy - hh * 0.1), (cx, cy + hh * 0.25), (cx + hw * 0.5, cy - hh * 0.1)), 1.3,
                 0.45 * a, L + 2)]
    if k > 0.6:
        Hd = ellpoly(hx, hy, 20, 13, 20)
        c, s_ = math.cos(ang), math.sin(ang)
        Hd = (Hd - (hx, hy)) @ np.array([[c, s_], [-s_, c]]) + (hx, hy)
        out += [('f', Hd, a, L + 2), ('w', Hd, CHAR, 0.75 * a, L + 2), ('s', np.vstack([Hd, Hd[:1]]), 2.6, a, L + 3)]
        if eye:
            ex, ey = hx + 4 * c - 5 * s_, hy + 4 * s_ + 5 * c - 4
            out += [('w', ellpoly(ex, ey, 3.2, 3.2, 10), (238, 232, 214), 0.95 * a, L + 3),
                    ('s', ell(ex, ey, 1.8, 1.8), 2.8, a, L + 4)]
    return out


def snake_line(x_tail, x_head, y, amp=16, ph=0.0, rise=0.0, n=64):
    """a centre line along the floor from x_tail to x_head with two soft bends. rise (0..1) lifts the front third:
    it curves smoothly up off the floor (fully upright at 1), and the head tips forward at the top."""
    sg = 1.0 if x_head >= x_tail else -1.0
    span = abs(x_head - x_tail)
    nb = int(n * 0.62)
    t = np.linspace(0, 1, nb)
    xs = x_tail + sg * span * 0.62 * t
    damp = 1 - 0.7 * min(1.0, rise * 1.5)
    ys = y - 9 + amp * np.sin(2 * math.pi * 1.0 * t + ph) * (0.35 + 0.65 * t) * np.where(t > 0.8, damp + (1 - damp) * (1 - (t - 0.8) / 0.2), 1.0)
    P = [np.stack([xs, ys], 1)]
    # the front third: integrate a direction that turns from along the floor to straight up over its first half
    Lf = span * 0.38
    m = n - nb
    ds = Lf / m
    x, yy = P[0][-1]
    ang0 = math.atan2(ys[-1] - ys[-2], (xs[-1] - xs[-2]))
    th_max = math.radians(90) * rise
    pts = []
    for i in range(1, m + 1):
        u = i / m
        th = th_max * min(1.0, u / 0.5) ** 1.2
        if u > 0.86:                             # the head tips forward again at the top
            th -= th_max * 0.55 * ((u - 0.86) / 0.14)
        d = ang0 * (1 - min(1.0, u * 3)) if sg > 0 else ang0
        x += sg * ds * math.cos(th)
        yy -= ds * math.sin(th)
        wob = (1 - min(1.0, rise * 1.5)) * amp * 0.6 * math.sin(2 * math.pi * (1.0 + 0.6 * u) + ph)
        pts.append((x, yy + wob))
    P.append(np.array(pts))
    return np.vstack(P)


def cobra_still(x0, x1, y, L=30, a=1.0):
    """lying still: a loose S on the floor, whole, hood closed"""
    xs = np.linspace(x0, x1, 60)
    t = np.linspace(0, 1, 60)
    ys = y - 9 + 14 * np.sin(2 * math.pi * t * 1.1 + 0.6)
    return cobra_items(np.stack([xs, ys], 1), L=L, a=a, eye=False)


# ------------------------------------------------------------------ props (item lists, world coordinates)
def pot_items(x, y, s=1.0, L=40, a=1.0):
    F = Fig()
    pot_fig(F, 0, -30 * 1.02, s, lo=0)
    return fig_items(F, x, y, L, a)


def fig_items(F, x, y, L, a=1.0, s=1.0, f=1):
    out = []
    for p in F.parts:
        P = np.stack([x + f * p['P'][:, 0] * s, y + p['P'][:, 1] * s], 1)
        if p['k'] == 's':
            out.append(('s', P, p['w'] * s ** 0.6, p['a'] * a, L + p['lo']))
        elif p['k'] == 'f':
            out.append(('f', P, a, L + p['lo']))
        elif p['k'] == 'w':
            out.append(('w', P, p['col'], p['a'] * a, L + p['lo']))
        elif p['k'] == 'k':
            out.append(('k', P, p['a'] * a, L + p['lo']))
    return out


def shards_items(x, y, u=1.0, L=40, a=1.0, seed=4):
    """five or six curved terracotta shards on the ground, rocking to stillness (u: seconds since the break)"""
    rng = np.random.default_rng(seed)
    out = []
    for k in range(6):
        cx = x + (k - 2.5) * 58 + rng.uniform(-14, 14)
        cy = y - 6 + rng.uniform(-8, 6)
        rock = 0.35 * math.exp(-u * 2.2) * math.sin(u * 9 + k)
        r = rng.uniform(22, 34)
        a0 = rng.uniform(180, 220) + math.degrees(rock)
        P = np.vstack([arc(cx, cy, r, r * 0.62, a0, a0 + 125, 14), arc(cx, cy + 7, r * 0.78, r * 0.4, a0 + 125, a0, 14)])
        out += [('f', P, a, L), ('w', P, POT, 0.72 * a, L), ('s', np.vstack([P, P[:1]]), 2.0, a, L + 1)]
    return out


def pool_items(x, y, k=1.0, L=3, a=1.0, wide=1.0):
    """pale blue water spreading across the ground (k 0..1)"""
    rx, ry = (60 + 220 * k) * wide, 10 + 26 * k
    out = []
    for j, f in enumerate((1.0, 0.8, 0.6)):
        out.append(('w', ellpoly(x + 10 * j, y + 4, rx * f, ry * f, 36), WATERB, 0.4 * a, L))
    out.append(('s', smooth((x - rx * 0.9, y + 2), (x - rx * 0.3, y + ry * 0.7), (x + rx * 0.6, y + ry * 0.6),
                            (x + rx * 0.95, y + 2)), 1.2, 0.35 * a, L))
    return out


def baby_cradle_items(x, y, L=36, a=1.0, fist=True):
    """the baby asleep in the cradle, seen from the side: cloth roll with a small round head at the left end; (x, y)
    is the middle of the roll"""
    F = Fig()
    P = ellpoly(0, 0, 46, 16, 28)
    F.occ(P, lo=0)
    F.s(np.vstack([P, P[:1]]), w=2.2, lo=0)
    F.s(smooth((-10, -14), (-4, 0), (-10, 14)), w=1.2, a=0.55, lo=0)
    F.wash(P, CLOTH, 0.8, lo=0)
    H = ellpoly(-52, -6, 15, 14, 20)
    F.occ(H, lo=1)
    F.s(ell(-52, -6, 15, 14), w=2.0, lo=1)
    F.wash(H, SKIN_B, 0.45, lo=1)
    F.s(arc(-58, -6, 4.5, 2.5, 20, 160, 8), w=1.6, lo=1)
    F.s(arc(-46, -6, 4.5, 2.5, 20, 160, 8), w=1.6, lo=1)
    F.s(smooth((-60, -19), (-54, -24), (-50, -19), (-53, -16)), w=1.4, lo=1)
    if fist:
        F.occ(ellpoly(-34, 2, 6, 5, 12), lo=2)
        F.s(ell(-34, 2, 6, 5), w=1.6, lo=2)
        F.wash(ellpoly(-34, 2, 6, 5, 12), SKIN_B, 0.5, lo=2)
    return fig_items(F, x, y, L, a)
