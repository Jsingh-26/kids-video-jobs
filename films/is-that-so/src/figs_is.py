"""People and props for Is That So? (Wisdom Tales, a Zen story about Hakuin). Local coords: feet (or seat) at y=0, up
is -y, facing +x. Built on the Fig / place machinery of the earlier Wisdom Tales films (figs.py, figs_tp.py, figs_hh.py).

hakuin_seated / hakuin_standing: the same small straw-robed master as One Breath Apart (no broom, no sword here).
jp(): the villagers of the lane in plain robes (the young woman, her mother and father, neighbours, a boy, the fish
seller); jp_kneel(): the same people kneeling. bundle(): the baby, a persimmon blanket with a small round face.
Every arm is drawn with figs_hh._limb: one soft curve, the elbow below the shoulder-hand line (Jaspreet, Dec 4)."""
import math
import numpy as np
import figs
from figs import Fig, _face, _sandal
from figs_tp import seated, _shift
from figs_hh import _limb, _master_marks
from figs_mg import _beard
from ink2 import seg, poly, arc, ell, ellpoly, smooth, rot

# palette (plan section 5)
STRAW = (200, 190, 160)        # Hakuin's robe: never changes, in honour or disgrace
STRAW2 = (176, 160, 124)       # his plain stole, a shade darker (undyed)
SKIN_M = (226, 190, 152)       # the master
PERSIMMON = (232, 133, 58)     # the baby's blanket, and nothing else
PLUM = (138, 90, 120)          # the young woman
OCHRE = (217, 178, 106)        # neighbours who honour him; the offerings
SHUN = (185, 185, 180)         # the same neighbours with their backs turned
PINE = (94, 127, 90)
RIDGE = (188, 203, 214)
MOTHER = (125, 143, 107)       # dull green
FATHER = (111, 127, 142)       # blue-grey
LANTERN = (242, 196, 107)
FISHC = (150, 166, 180)        # the fish seller, pale blue-grey
SKINS = [(222, 180, 140), (214, 170, 128), (226, 186, 148), (206, 162, 122)]
HAIR = (34, 30, 32)

# hands for a standing figure (shoulder at (12, -246)); forearms low, elbows soft and down
HANDS = {
    'side': (24, -134), 'fold': (40, -158), 'chest': (72, -184), 'offer': (102, -170), 'demand': (78, -150),
    'point': (114, -146), 'ladle': (78, -186), 'wipe': (56, -182), 'apron': (32, -160), 'low': (64, -140),
    'reach': (104, -178), 'pole': (36, -270), 'raise': (78, -292), 'give': (108, -172), 'take': (64, -190),
    'cloth': (60, -170), 'stall': (66, -168), 'empty': (96, -176),
}
# hands for a kneeling figure (shoulder at (6, -184))
KHANDS = {'thighs': (62, -84), 'floor': (122, -6), 'ask': (84, -86), 'fold': (40, -100), 'bundle': (44, -142)}


def _robe(F, col, st=0.0, lift=(0.0, 0.0), gx=1.0, sash=None, apron=None, legs='sandal'):
    """a plain robe from the shoulders to the ankles (side view), split a little in a stride; sandals below"""
    hb, hf = -44 * gx - 10 * st, 46 * gx + 12 * st
    xb, xf = -10 - 22 * st, 16 + 22 * st
    _sandal(F, xb, lift[0])
    _sandal(F, xf, lift[1])
    F.s(seg((xb - 6, -4 - lift[0]), (xb - 4, -18)), w=2.2)
    F.s(seg((xf + 4, -4 - lift[1]), (xf + 2, -18)), w=2.2)
    back = smooth((-4, -254), (-26 * gx, -205), (-34 * gx, -120), (hb, -16))
    front = smooth((30, -248), (38 * gx, -196), (42 * gx, -110), (hf, -16))
    hem = smooth((hb, -16), ((hb + hf) / 2, -10), (hf, -16))
    robe = np.vstack([back, hem, front[::-1], [(14, -262)]])
    F.occ(robe)
    F.s(back, w=3.2)
    F.s(front, w=3.2)
    F.s(hem, w=3.0)
    F.s(smooth((-4, -140), (-8, -80), (-14 - 4 * st, -24)), w=1.5, a=0.7)
    F.s(smooth((18, -140), (22, -80), (26 + 6 * st, -22)), w=1.5, a=0.7)
    F.wash(np.vstack([back, hem, front[::-1]]), col, 0.55)
    # the crossed collar
    F.s(smooth((8, -262), (22, -236), (34, -212)), w=2.2)
    F.s(smooth((15, -264), (28, -240), (38, -222)), w=1.6, a=0.8)
    if apron:
        A = np.vstack([smooth((10, -168), (40 * gx, -164)), smooth((44 * gx, -164), (46 * gx, -90), (44 * gx, -40)),
                       smooth((44 * gx, -40), (24, -44), (6, -48))])
        F.occ(A, lo=1)
        F.s(A, w=1.8, lo=1)
        F.wash(A, apron, 0.55, lo=1)
    if sash:
        S = np.array([(-30 * gx, -176), (40 * gx, -178), (41 * gx, -152), (-31 * gx, -150)], float)
        F.occ(S, lo=1)
        F.s(seg(S[0], S[1]), w=2.2, lo=1)
        F.s(seg(S[3], S[2]), w=2.2, lo=1)
        F.wash(S, sash, 0.7, lo=1)


def _head(F, kind, cx, cy, rx, ry, eyes, mouth, brow, skin, lo=2):
    """a side-view head facing +x; kind: knot | bun | cloth | hair | boy"""
    n0 = len(F.parts)
    figs.SKIN = skin
    _face(F, cx, cy, rx, ry, 'tanzan', eyes, mouth, brow)
    figs.SKIN = (240, 206, 170)
    g = 'head'
    cap = np.vstack([arc(cx - 1, cy - 1, rx + 4, ry + 4, 288, 118, 30), arc(cx + 2, cy + 3, rx - 3, ry - 6, 118, 288, 30)[::-1]])
    if kind in ('knot', 'hair', 'boy'):
        F.occ(np.vstack([arc(cx - 1, cy - 1, rx + 4, ry + 4, 288, 118, 30), [(cx, cy)]]), g=g)
        F.ink(cap, g=g, a=0.9)
        F.s(arc(cx - 1, cy - 1, rx + 4, ry + 4, 288, 118, 30), w=2.4, g=g)
        if kind == 'knot':       # one low knot at the nape
            K = ellpoly(cx - rx - 4, cy + ry * 0.35, 12, 13)
            F.occ(K, g=g)
            F.ink(K, g=g, a=0.9)
            F.s(ell(cx - rx - 4, cy + ry * 0.35, 12, 13), w=2.2, g=g)
            F.s(seg((cx - rx + 6, cy + ry * 0.2), (cx - rx + 2, cy + ry * 0.5)), w=1.6, a=0.6, g=g)
        elif kind == 'hair':     # a small topknot
            K = np.array([(cx - 8, cy - ry - 2), (cx - 4, cy - ry - 16), (cx + 10, cy - ry - 16), (cx + 12, cy - ry - 2)])
            F.occ(K, g=g)
            F.ink(K, g=g, a=0.9)
            F.s(np.vstack([K, K[:1]]), w=2.0, g=g)
    elif kind in ('bun', 'cloth'):
        grey = (150, 150, 152) if kind == 'bun' else (160, 158, 156)
        F.occ(np.vstack([arc(cx - 1, cy - 1, rx + 4, ry + 4, 288, 118, 30), [(cx, cy)]]), g=g)
        F.wash(cap, grey, 0.7, g=g)
        F.s(arc(cx - 1, cy - 1, rx + 4, ry + 4, 288, 118, 30), w=2.4, g=g)
        for k in range(3):
            F.s(arc(cx - 2, cy + 2, rx - 2 + 2 * k, ry - 4 + 2 * k, 250 + 10 * k, 300 + 10 * k, 8), w=1.1, a=0.5, g=g)
        if kind == 'bun':        # a tight grey bun at the back of the crown
            K = ellpoly(cx - rx * 0.55, cy - ry * 0.95, 13, 11)
            F.occ(K, g=g)
            F.wash(K, grey, 0.8, g=g)
            F.s(ell(cx - rx * 0.55, cy - ry * 0.95, 13, 11), w=2.2, g=g)
        else:                    # a cloth tied round the head, knot at the back
            B = np.vstack([smooth((cx - rx * 1.0, cy - ry * 0.42), (cx, cy - ry * 0.62), (cx + rx * 0.92, cy - ry * 0.6)),
                           smooth((cx + rx * 0.9, cy - ry * 0.36), (cx, cy - ry * 0.38), (cx - rx * 1.02, cy - ry * 0.18))])
            F.occ(B, g=g)
            F.s(B, w=2.0, g=g)
            F.wash(B, (232, 226, 210), 0.8, g=g)
            T = np.array([(cx - rx * 1.0, cy - ry * 0.3), (cx - rx * 1.5, cy - ry * 0.12), (cx - rx * 1.4, cy + ry * 0.05),
                          (cx - rx * 1.0, cy - ry * 0.2)])
            F.s(T, w=1.8, g=g)
            F.wash(T, (232, 226, 210), 0.8, g=g)
            _beard(F, cx, cy, rx, ry, 'grey', lo=0)
    for p in F.parts[n0:]:
        p['lo'] = max(p['lo'], lo)


KIT = {   # kind: (robe colour, sash, apron, head, girth, height, skin)
    'young': (PLUM, (236, 226, 214), None, 'knot', 0.86, 0.94, SKINS[2]),
    'mother': (MOTHER, (210, 200, 176), (226, 222, 204), 'bun', 1.08, 0.88, SKINS[0]),
    'father': (FATHER, (90, 96, 104), None, 'cloth', 0.9, 1.0, SKINS[3]),
    'villager': (OCHRE, (150, 130, 96), None, 'hair', 1.0, 0.98, SKINS[1]),
    'villager2': (OCHRE, (150, 130, 96), None, 'bun', 1.0, 0.9, SKINS[0]),
    'boy': (OCHRE, (150, 130, 96), None, 'boy', 0.9, 0.66, SKINS[2]),
    'old': (OCHRE, (150, 130, 96), None, 'bun', 1.0, 0.86, SKINS[0]),
    'fish': (FISHC, (120, 130, 140), None, 'hair', 0.86, 0.98, SKINS[3]),
}


def jp(kind='villager', stride=0.0, lift=(0.0, 0.0), near='side', far=None, eyes='open', mouth='flat', brow='soft',
       col=None, grip=False, h=None):
    """a villager standing (or walking), side view facing +x. near / far: a HANDS name or an (x, y) hand point"""
    rc, sash, apron, head, gx, hh, skin = KIT[kind]
    col = col or rc
    F = Fig()
    if far is not None:
        n0 = len(F.parts)
        hx, hy = HANDS[far] if isinstance(far, str) else far
        _limb(F, 2, -246, hx - 10, hy + 2, col, skin, w=14, lo=-2, grip=grip, L1=74, L2=64)
        for p in F.parts[n0:]:
            if p['k'] == 'w':
                p['a'] *= 0.85
    _robe(F, col, stride, lift, gx, sash, apron)
    if near is not None:
        hx, hy = HANDS[near] if isinstance(near, str) else near
        _limb(F, 12, -244, hx, hy, col, skin, w=15, lo=3, grip=grip, L1=76, L2=64)
    F.s(seg((4, -268), (4, -252)), w=2.2, g='head', lo=2)
    F.s(seg((24, -270), (26, -254)), w=2.2, g='head', lo=2)
    _head(F, head, 10, -298, 28, 32, eyes, mouth, brow, skin)
    h = hh if h is None else h
    if h != 1.0:
        for p in F.parts:
            p['P'] = p['P'] * np.array([1.0 if kind != 'boy' else 0.8, h])
    return F


def jp_kneel(kind='villager', near='thighs', far=None, eyes='open', mouth='flat', brow='soft', col=None):
    """kneeling (seiza), side view facing +x; knees at about x=80. Bow with place(bow=..., waist=-70, pivot=(0, -70))."""
    rc, sash, apron, head, gx, hh, skin = KIT[kind]
    col = col or rc
    F = Fig()
    if far is not None:
        n0 = len(F.parts)
        hx, hy = KHANDS[far] if isinstance(far, str) else far
        _limb(F, -4, -184, hx - 10, hy + 2, col, skin, w=13, lo=-2, L1=68, L2=64)
    leg = smooth((-56, -4), (-62, -40), (-36, -76), (12, -84), (58, -68), (84, -40), (82, -8), (40, -2), (-56, -4))
    F.occ(leg)
    F.s(smooth((-56, -4), (-62, -40), (-36, -76), (12, -84)), w=3.0)
    F.s(smooth((12, -84), (58, -68), (84, -40), (82, -8)), w=3.0)
    F.s(seg((-56, -3), (82, -6)), w=2.8)
    for x0 in (-26, 6, 36):
        F.s(smooth((x0, -76 + abs(x0) * 0.1), (x0 + 6, -44), (x0 + 8, -8)), w=1.3, a=0.55)
    F.wash(leg, col, 0.55)
    tb = smooth((-12, -192), (-30 * gx, -150), (-32 * gx, -110), (-28, -74))
    tf = smooth((22, -188), (32 * gx, -150), (34 * gx, -110), (30, -78))
    T = np.vstack([tb, tf[::-1], [(4, -198)]])
    F.occ(T)
    F.s(tb, w=3.0)
    F.s(tf, w=3.0)
    F.wash(np.vstack([tb, tf[::-1]]), col, 0.55)
    F.s(smooth((0, -198), (14, -172), (26, -148)), w=2.2)
    F.s(smooth((8, -200), (22, -176), (32, -152)), w=1.6, a=0.8)
    if sash:
        S = np.array([(-32 * gx, -112), (34 * gx, -114), (34 * gx, -90), (-30 * gx, -88)], float)
        F.occ(S, lo=1)
        F.s(seg(S[0], S[1]), w=2.2, lo=1)
        F.s(seg(S[3], S[2]), w=2.2, lo=1)
        F.wash(S, sash, 0.7, lo=1)
    if near is not None:
        hx, hy = KHANDS[near] if isinstance(near, str) else near
        _limb(F, 6, -184, hx, hy, col, skin, w=14, lo=6, grip=False, L1=70, L2=66)
    F.s(seg((-4, -206), (-4, -194)), w=2.2, g='head', lo=7)
    F.s(seg((18, -208), (20, -196)), w=2.2, g='head', lo=7)
    _head(F, head, 4, -236, 28, 32, eyes, mouth, brow, skin, lo=7)
    if hh < 0.95:
        for p in F.parts:
            p['P'] = p['P'] * np.array([1.0, 0.96])
    return F


K_NECK = (8, -204)
J_NECK = (12, -264)


# ------------------------------------------------------------------ the baby
def bundle(F, cx, cy, big=False, ang=0.0, lo=4, face=-1, hand_to=None, g='body', squeeze=0.0):
    """the baby: a fat oval of persimmon blanket with one fold line, a small round face at one end (face=-1: the face at
    the -x end), dot eyes and a dot mouth. big: the child a year on: rounder, a tuft of hair, one tiny hand free.
    hand_to: a point (fig coords) the tiny hand reaches to and holds (an eyebrow, a finger)."""
    rx, ry = (40, 25) if not big else (48, 31)
    c = np.array([cx, cy], float)
    R = lambda P: rot(np.asarray(P, float), (cx, cy), ang)
    O = R(ellpoly(cx, cy, rx, ry, 36))
    F.occ(O, g=g, lo=lo)
    F.s(np.vstack([O, O[:1]]), w=2.4, g=g, lo=lo)
    F.wash(O, PERSIMMON, 0.85, g=g, lo=lo)
    F.s(R(arc(cx + face * rx * 0.1, cy + ry * 0.2, rx * 0.55, ry * 0.5, 200 if face < 0 else -20, 300 if face < 0 else 80, 12)),
        w=1.5, a=0.75, g=g, lo=lo)
    fr = 14 if not big else 17
    fx, fy = cx + face * rx * 0.55, cy - ry * 0.42
    Fc = R(ellpoly(fx, fy, fr, fr * 0.95, 24))
    F.occ(Fc, g=g, lo=lo + 1)
    F.wash(Fc, (242, 206, 172), 0.8, g=g, lo=lo + 1)
    F.s(np.vstack([Fc, Fc[:1]]), w=1.8, g=g, lo=lo + 1)
    # the blanket's edge round the little face (a hood on the outer side)
    F.s(R(arc(fx, fy, fr + 6, fr + 6, 120 if face < 0 else -60, 260 if face < 0 else 60, 16)), w=2.0, g=g, lo=lo + 1)
    e = fr * 0.36
    for dx in (-e, e):
        F.ink(R(ellpoly(fx + dx, fy - fr * 0.1, 2.1, 2.4, 10)), g=g, lo=lo + 2)
    F.ink(R(ellpoly(fx, fy + fr * 0.45, 1.6, 1.5, 10)), g=g, lo=lo + 2)
    if big:
        F.s(R(smooth((fx - 3, fy - fr + 1), (fx, fy - fr - 7), (fx + 4, fy - fr - 3))), w=1.8, g=g, lo=lo + 2)
        F.s(R(smooth((fx + 2, fy - fr + 1), (fx + 6, fy - fr - 6))), w=1.6, g=g, lo=lo + 2)
        # one tiny hand free of the blanket
        base = R(np.array([[fx - face * fr * 1.3, fy + fr * 0.6]]))[0]
        tip = np.asarray(hand_to, float) if hand_to is not None else base + np.array([-face * 10.0, -14.0])
        F.s(np.array([base, (base + tip) / 2 + np.array([0, 3.0]), tip]), w=3.4, g=g, lo=lo + 2)
        F.wash(np.array([base + (0, -3), tip + (0, -3), tip + (0, 3), base + (0, 3)]), (240, 204, 170), 0.6, g=g, lo=lo + 2)
        k = 1.0 - 0.18 * squeeze
        for j in (-1, 0, 1):
            F.s(seg(tip + np.array([2.0 * j, -2.0]) * k, tip + np.array([2.4 * j + 1.5, -6.5]) * k + tip * (1 - k)),
                w=1.5, g=g, lo=lo + 3)
        F.wash(ellpoly(tip[0], tip[1] - 2, 5 * k, 4 * k, 10), (240, 204, 170), 0.7, g=g, lo=lo + 3)
        F.s(ell(tip[0], tip[1] - 2, 5 * k, 4 * k, 0, 10), w=1.4, g=g, lo=lo + 3)


def bundle_fig(big=False, ang=0.0, face=-1):
    F = Fig()
    bundle(F, 0, 0, big=big, ang=ang, face=face, lo=0)
    return F


# ------------------------------------------------------------------ the master
def hakuin_seated(near='lap', far=None, eyes='open', mouth='flat', brow='soft', baby=None, rock=0.0, smile=False,
                  hand_to=None, squeeze=0.0):
    """Hakuin sitting on the temple step, side view facing +x, seat at y=0. Straw robe, bald head, white brows.
    near: lap | cradle | reach | finger | (x, y). baby: None | 'small' | 'big' (in the crook of his arm)."""
    F = seated(col=STRAW, col2=STRAW2, skin=SKIN_M, head=None, beard=None, eyes=eyes, mouth=mouth, brow=brow, arm=None,
               who='tanzan')
    hands = {'lap': (60, -86), 'cradle': (88 + rock, -110), 'reach': (120, -128), 'finger': (76, -132)}
    if far is not None:
        hx, hy = hands[far] if isinstance(far, str) else far
        n0 = len(F.parts)
        _limb(F, 0, -190, hx - 8, hy + 2, STRAW, SKIN_M, w=15, lo=-2, L1=70, L2=62)
    if baby:
        big = baby == 'big'
        bundle(F, 50 + rock, -128 - (4 if big else 0), big=big, ang=-0.12, face=-1, lo=2, hand_to=hand_to, squeeze=squeeze)
    if near is not None:
        hx, hy = hands[near] if isinstance(near, str) else near
        _limb(F, 12, -188, hx, hy, STRAW, SKIN_M, w=16, lo=5 if baby and near == 'finger' else 3, L1=70, L2=62,
              grip=near != 'finger')
        if near == 'finger':          # one finger out, the child holding it
            F.s(seg((hx + 12, hy - 2), (hx + 26, hy - 6)), w=3.0, lo=6)
    _master_marks(F, 10, -240, 29, 33, brow)
    if smile:
        g = 'head'
        F.s(arc(10 + 29 * 0.55, -240 + 33 * 0.22, 29 * 0.13, 33 * 0.12, 200, 290), w=1.4, a=0.7, g=g)
        F.s(arc(10 + 29 * 0.75, -240 - 33 * 0.04, 29 * 0.18, 33 * 0.1, 30, 150), w=1.2, a=0.6, g=g)
    for p in F.parts:
        if p['g'] == 'head':
            p['lo'] = max(p['lo'], 7)
    return F


M_NECK = (14, -206)
BROW_PT = (10 + 29 * 0.68 - 4, -240 - 33 * 0.1 - 33 * 0.3 + 2)    # where the white brow stroke sits (seated)


def hakuin_standing(stride=0.0, lift=(0.0, 0.0), near='side', far=None, eyes='open', mouth='flat', brow='soft',
                    baby=None, jug=False, milk=False, cloth=False):
    """Hakuin standing or walking, facing +x. near/far: HANDS names or points. baby: 'small'|'big' held against his
    chest in both arms (near='chest', far='chest'); jug: a small jug in the near hand, held low."""
    old, oldk = figs.ROBE, figs.KESA
    figs.ROBE, figs.KESA = STRAW, STRAW2
    F = figs.monk('tanzan', stride=stride, lift=lift, eyes=eyes, mouth=mouth, brow=brow, arms='none')
    figs.ROBE, figs.KESA = old, oldk
    if far is not None:
        hx, hy = HANDS[far] if isinstance(far, str) else far
        _limb(F, 0, -248, hx - 10, hy + 2, STRAW, SKIN_M, w=17, lo=-2, L1=74, L2=64)
    if baby:
        big = baby == 'big'
        bx, by = (HANDS[near] if isinstance(near, str) else near)
        bundle(F, bx - 12, by - 20, big=big, ang=-0.2, face=-1, lo=7)
    if cloth:                 # a folded cloth laid over the forearm
        C = np.array([(30, -186), (74, -192), (78, -176), (34, -168)], float)
        F.occ(C, lo=7)
        F.s(np.vstack([C, C[:1]]), w=2.0, lo=7)
        F.s(seg((32, -178), (76, -184)), w=1.2, a=0.6, lo=7)
        F.wash(C, (238, 232, 216), 0.8, lo=7)
    if near is not None:
        hx, hy = HANDS[near] if isinstance(near, str) else near
        _limb(F, 12, -246, hx, hy, STRAW, SKIN_M, w=18, lo=6, L1=76, L2=64, grip=jug)
        if jug:
            jug_parts(F, hx + 6, hy + 26, lo=7, milk=milk)
    _master_marks(F, 8 + 4, -298, 31, 32, brow)
    for p in F.parts:
        if p['g'] == 'head':
            p['lo'] = max(p['lo'], 8)
    return F


H_NECK = (14, -266)


# ------------------------------------------------------------------ small props
def jug_parts(F, x, y, lo=7, milk=False, g='body'):
    """a small clay milk jug, hanging from the hand by its rim: pot shape, a spout tick; milk: a white wash at the lip"""
    P = smooth((x - 10, y - 22), (x - 14, y - 8), (x - 12, y + 10), (x, y + 16), (x + 12, y + 10), (x + 14, y - 8), (x + 10, y - 22))
    Q = np.vstack([P, [(x - 10, y - 22)]])
    F.occ(Q, g=g, lo=lo)
    F.s(P, w=2.0, g=g, lo=lo)
    F.s(seg((x - 11, y - 22), (x + 11, y - 22)), w=1.8, g=g, lo=lo)
    F.s(seg((x + 10, y - 22), (x + 17, y - 27)), w=1.8, g=g, lo=lo)
    F.wash(Q, (176, 120, 86), 0.65, g=g, lo=lo)
    if milk:
        F.wash(ellpoly(x, y - 21, 11, 4, 14), (252, 252, 250), 1.0, g=g, lo=lo + 1)
        F.s(ell(x, y - 21, 10, 3, 0, 14), w=1.0, a=0.6, g=g, lo=lo + 1)


def items_of(F, x, y, s=1.0, f=1, L=40):
    """a small Fig's parts as dyn items at (x, y), scale s, facing f"""
    out = []
    for p in F.parts:
        P = np.stack([x + f * p['P'][:, 0] * s, y + p['P'][:, 1] * s], 1)
        Lp = L + p['lo']
        if p['k'] == 's':
            out.append(('s', P, p['w'] * s ** 0.6, p['a'], Lp))
        elif p['k'] == 'w':
            out.append(('w', P, tuple(p['col']), p['a'], Lp))
        elif p['k'] == 'f':
            out.append(('f', P, 1.0, Lp))
        else:
            out.append(('k', P, p['a'], Lp))
    return out


def baby_items(x, y, s=1.0, big=False, ang=0.0, face=-1, L=40, f=1, hand_to=None):
    F = Fig()
    bundle(F, 0, 0, big=big, ang=ang, face=face, lo=0, hand_to=hand_to)
    return items_of(F, x, y, s, f, L)


def jug_items(x, y, s=1.0, L=40, milk=False):
    F = Fig()
    jug_parts(F, 0, 0, lo=0, milk=milk)
    return items_of(F, x, y, s, 1, L)


def radish_items(x, y, s=1.0, L=40):
    """a bundle of three radishes, leaves to the left"""
    out = []
    for j in range(3):
        cx, cy = x + 10 * j * s, y - 10 * s - 3 * j * s
        P = rot(ellpoly(cx, cy, 20 * s, 8 * s, 18), (cx, cy), 0.15 * (j - 1))
        out += [('f', P, 1.0, L), ('w', P, (246, 240, 232), 0.9, L), ('s', np.vstack([P, P[:1]]), 1.6, 1.0, L + 1)]
        tip = (cx + 20 * s, cy + 2 * s)
        out.append(('s', np.array([tip, (tip[0] + 10 * s, tip[1] + 3 * s)]), 1.2, 1.0, L + 1))
        for k in range(2):
            Lf = smooth((cx - 18 * s, cy), (cx - 34 * s, cy - (12 + 6 * k) * s), (cx - 46 * s, cy - (8 + 10 * k) * s))
            out.append(('s', Lf, 1.4, 1.0, L + 1))
            out.append(('w', np.vstack([Lf, Lf[::-1] + (0, 4 * s)]), PINE, 0.7, L))
    return out


def rice_items(x, y, s=1.0, L=40):
    B = np.vstack([arc(x, y - 14 * s, 22 * s, 16 * s, 0, 180, 16)])
    R = np.vstack([arc(x, y - 14 * s, 20 * s, 10 * s, 180, 360, 14)])
    return [('f', np.vstack([B, R]), 1.0, L), ('w', B, (150, 110, 80), 0.7, L), ('w', R, (250, 248, 240), 0.95, L),
            ('s', np.vstack([B, B[:1]]), 1.8, 1.0, L + 1), ('s', R, 1.4, 1.0, L + 1),
            ('s', seg((x - 8 * s, y), (x + 8 * s, y)), 1.8, 1.0, L + 1)]


def bowl_items(x, y, s=1.0, L=40, col=(150, 110, 80)):
    B = np.vstack([arc(x, y - 12 * s, 20 * s, 14 * s, 0, 180, 16)])
    return [('f', B, 1.0, L), ('w', B, col, 0.6, L), ('s', np.vstack([B, B[:1]]), 1.8, 1.0, L + 1),
            ('s', seg((x - 7 * s, y + 2 * s), (x + 7 * s, y + 2 * s)), 1.8, 1.0, L + 1)]


def sandals_items(x, y, s=1.0, L=40):
    out = []
    for dx in (0, 34):
        P = ellpoly(x + dx * s, y - 4 * s, 15 * s, 5 * s, 16)
        out += [('f', P, 1.0, L), ('w', P, (196, 168, 110), 0.7, L), ('s', np.vstack([P, P[:1]]), 1.6, 1.0, L + 1),
                ('s', smooth((x + (dx - 6) * s, y - 6 * s), (x + dx * s, y - 12 * s), (x + (dx + 6) * s, y - 6 * s)), 1.4, 1.0, L + 1)]
    return out


def needle_items(x, y, ang, s=1.0, L=30, a=1.0):
    d = np.array([math.cos(ang), math.sin(ang)]) * 14 * s
    return [('s', np.array([(x, y), (x + d[0], y + d[1])]), 1.3, 0.8 * a, L),
            ('s', np.array([(x + 2, y + 1), (x + 2 + d[0] * 0.9, y + 1 + d[1] * 1.1)]), 1.1, 0.7 * a, L)]


def ticks(x, y, d=1, n=3, s=1.0, a=1.0, L=60, k=1.0):
    """short sound ticks in front of a mouth, flying toward d (+1 right)"""
    out = []
    for j in range(n):
        ang = (j - (n - 1) / 2) * 0.32
        r0 = (14 + 30 * k) * s
        r1 = r0 + 18 * s
        p0 = (x + d * r0 * math.cos(ang), y + r0 * math.sin(ang))
        p1 = (x + d * r1 * math.cos(ang), y + r1 * math.sin(ang))
        out.append(('s', np.array([p0, p1]), 2.2 * s ** 0.5, a, L))
    return out
