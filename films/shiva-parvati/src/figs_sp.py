"""Characters for What Do You See? (Shiva and Parvati). Local coords: seat at y=0, up is negative y,
facing +x. Same Fig/place machinery as the earlier Wisdom Tales films."""
import math
import numpy as np
from ink2 import (seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot)

SKIN = (240, 206, 170)        # Parvati, warm
ASH = (170, 192, 214)         # Shiva, ash blue
HAIR_S = (96, 84, 76)
TIGER = (226, 168, 84)
SNAKE = (128, 150, 120)
GANGA = (120, 170, 214)
MOON = (238, 232, 200)
RUDRA = (150, 96, 70)
SARI = (214, 104, 128)        # rose
BORDER = (236, 164, 58)       # marigold / gold
BLOUSE = (226, 150, 60)
GOLD = (236, 196, 90)
JASMINE = (250, 248, 238)
MARIGOLD = (240, 150, 50)
RED = (200, 50, 60)


class Fig:
    def __init__(self):
        self.parts = []

    def s(self, P, w=3.2, a=1.0, g='body', lo=0, speed=None):
        self.parts.append(dict(k='s', P=np.asarray(P, float), w=w, a=a, g=g, lo=lo, speed=speed))

    def ink(self, P, g='body', lo=0, a=1.0):
        self.parts.append(dict(k='k', P=np.asarray(P, float), a=a, g=g, lo=lo))

    def occ(self, P, g='body', lo=0):
        self.parts.append(dict(k='f', P=np.asarray(P, float), g=g, lo=lo))

    def wash(self, P, col, a=0.4, g='body', lo=0):
        self.parts.append(dict(k='w', P=np.asarray(P, float), col=col, a=a, g=g, lo=lo))


def place(sk, fig, x, y, s=1.0, f=1, ang=0.0, pivot=(0, 0), wash=True, wash_delay=0.0, occ_ramp=True, head_rot=0.0,
          neck=(0, 0), only=None):
    """write a figure into sketch sk at (x, y), scale s, facing f (+1 right, -1 left). Parts in group 'head'
    are first turned by head_rot about neck. only: a set of groups to draw (None = all)."""
    t_start = sk.t
    base = sk.layer
    deferred = []
    pv = np.array(pivot, float)
    for p in fig.parts:
        if only is not None and p['g'] not in only:
            continue
        P = p['P']
        if p['g'] == 'head' and head_rot:
            P = rot(P, neck, head_rot)
        if ang:
            P = rot(P, pv, ang)
        P = np.stack([x + f * P[:, 0] * s, y + P[:, 1] * s], 1)
        L = base + p['lo']
        if p['k'] == 's':
            sk.layer = L
            sk.add(P, w=p['w'] * s ** 0.6, a=p['a'], speed=p['speed'])
        else:
            deferred.append((p, P, L))
    t_end = sk.t
    for p, P, L in deferred:
        if p['k'] == 'f':
            sk.items.append(('f', P, 1.0, L, t_start + (t_end - t_start) * 0.55 if occ_ramp else t_start, max(0.05, (t_end - t_start) * 0.5) if occ_ramp else 0.01))
        elif p['k'] == 'k':
            sk.items.append(('k', P, p['a'], L, t_start + (t_end - t_start) * 0.5, 0.4))
        elif p['k'] == 'w' and wash:
            sk.items.append(('w', P, tuple(p['col']), p['a'], L, t_end + wash_delay, 0.8))
    sk.layer = base
    return t_end


def closed(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])


# ------------------------------------------------------------------ faces (profile, facing +x)
def _profile(cx, cy, rx, ry, nose=1.22, a0=296, a1=98, soft=False):
    top = (cx + rx * math.cos(math.radians(a0)), cy + ry * math.sin(math.radians(a0)))
    jaw = (cx + rx * math.cos(math.radians(a1)), cy + ry * math.sin(math.radians(a1)))
    chin = 0.96 if soft else 1.02
    return smooth(top, (cx + rx * 1.0, cy - ry * 0.5), (cx + rx * 1.05, cy - ry * 0.1), (cx + rx * nose, cy + ry * 0.15),
                  (cx + rx * 1.06, cy + ry * 0.28), (cx + rx * 1.08, cy + ry * 0.42), (cx + rx * 1.02, cy + ry * 0.6),
                  (cx + rx * 0.84, cy + ry * 0.9), (cx + rx * 0.44, cy + ry * chin), jaw)


def _eyes(F, ex, ey, rx, ry, eyes, g='head', lash=False):
    if eyes == 'open':
        F.s(arc(ex, ey, rx * 0.15, ry * 0.08, 195, 345), w=2.2, g=g)
        F.s(arc(ex, ey + 1, rx * 0.14, ry * 0.06, 20, 160), w=1.3, a=0.7, g=g)
        F.s(ell(ex + 1.5, ey + 1.2, 2.4, 2.6), w=3.0, g=g)
        if lash:
            F.s(seg((ex + rx * 0.13, ey - 2), (ex + rx * 0.22, ey - 5)), w=1.4, g=g)
    elif eyes == 'half':
        F.s(arc(ex, ey + 1, rx * 0.15, ry * 0.07, 195, 345), w=2.2, g=g)
        F.s(seg((ex - rx * 0.13, ey + 1), (ex + rx * 0.13, ey + 2)), w=2.0, g=g)
        F.s(ell(ex + 1.5, ey + 3, 2.2, 1.6), w=2.6, g=g)
    elif eyes == 'closed':
        F.s(arc(ex, ey, rx * 0.15, ry * 0.07, 10, 170), w=2.2, g=g)
        if lash:
            F.s(seg((ex + rx * 0.12, ey + 2), (ex + rx * 0.2, ey + 5)), w=1.3, g=g)


def _mouth(F, cx, cy, rx, ry, mouth, g='head', lips=None):
    mx, my = cx + rx * 0.92, cy + ry * 0.52
    if mouth == 'smile':
        F.s(arc(mx - 4, my - 3, 7, 4.5, 20, 140), w=2.0, g=g)
        F.s(arc(cx + rx * 0.56, cy + ry * 0.3, rx * 0.12, ry * 0.1, 200, 280), w=1.1, a=0.35, g=g)
    elif mouth == 'faint':
        F.s(arc(mx - 4, my - 1.5, 7, 2.5, 25, 135), w=1.9, g=g)
    else:
        F.s(seg((mx - 6, my), (mx + 2, my)), w=1.9, g=g)
    if lips:
        F.wash(ellpoly(mx - 2, my + 1, 4.5, 2.8), lips, 0.55, g=g)


# ------------------------------------------------------------------ shared head pieces
def _hair_cap(F, cx, cy, rx, ry, g='head', a=0.88, back=125):
    """dark hair over the top and back of a profile head, hairline running behind the ear"""
    outer = arc(cx, cy, rx + 4, ry + 4, 300, back, 30)
    p_top = outer[0]
    p_back = outer[-1]
    line = smooth(p_back, (cx - rx * 0.46, cy + ry * 0.12), (cx - rx * 0.3, cy - ry * 0.34),
                  (cx + rx * 0.04, cy - ry * 0.7), (cx + rx * 0.34, cy - ry * 0.88), p_top)
    F.ink(np.vstack([outer, line]), g=g, a=a)
    F.s(outer, w=2.8, g=g)


def _head(F, cx, cy, rx, ry, col, nose=1.2, soft=False, ear=True):
    g = 'head'
    F.occ(ellpoly(cx, cy, rx + 3, ry + 3), g=g)
    prof = _profile(cx, cy, rx, ry, nose=nose, soft=soft)
    F.s(prof, w=3.0, g=g)
    F.wash(np.vstack([arc(cx, cy, rx, ry, 296, 98), prof[::-1]]), col, 0.42, g=g)
    if ear:
        F.s(arc(cx - rx * 0.12, cy + ry * 0.06, rx * 0.18, ry * 0.26, -100, 120), w=2.2, g=g)
        F.s(arc(cx - rx * 0.1, cy + ry * 0.07, rx * 0.08, ry * 0.12, -80, 90), w=1.3, g=g)


# ------------------------------------------------------------------ Shiva, seated in lotus, facing +x
SHIVA_NECK = (21, -206)
SHIVA_HEAD = (22, -252)


def shiva(eyes='closed', mouth='flat', snake_up=0.0):
    """seat at y=0, crown about -298, top of the topknot about -330. eyes: closed | half | open"""
    F = Fig()
    # ---- crossed legs
    legs = smooth((-26, -76), (-60, -52), (-68, -16), (-40, 2), (50, 4), (128, 2), (148, -16), (140, -38), (104, -56), (52, -70), (36, -78))
    F.occ(legs)
    F.s(smooth((-26, -76), (-60, -52), (-68, -16), (-40, 2)), w=3.2)
    F.s(smooth((-40, 2), (50, 4), (128, 2), (148, -16), (140, -38), (104, -56)), w=3.2)
    F.s(smooth((-30, -30), (40, -22), (118, -18)), w=1.6, a=0.55)
    F.wash(legs, ASH, 0.42)
    foot = smooth((60, -52), (80, -62), (104, -58), (112, -46), (94, -40), (70, -42), (60, -52))
    F.occ(foot, lo=1)
    F.s(foot, w=2.6, lo=1)
    F.wash(foot, ASH, 0.42, lo=1)
    # tiger-skin wrap at the hips
    wrap = smooth((-26, -92), (-40, -62), (-30, -36), (20, -30), (70, -40), (84, -52), (54, -70), (40, -88), (-26, -92))
    F.occ(wrap, lo=1)
    F.s(wrap, w=2.8, lo=1)
    F.wash(wrap, TIGER, 0.62, lo=1)
    for (a, b) in [((-14, -86), (-10, -64)), ((8, -82), (12, -58)), ((30, -76), (34, -50)), ((52, -64), (56, -48)), ((-30, -62), (-22, -44))]:
        F.s(smooth(a, ((a[0] + b[0]) / 2 + 3, (a[1] + b[1]) / 2), b), w=3.2, a=0.8, lo=1)
    # ---- torso
    back = smooth((-4, -202), (-22, -186), (-28, -150), (-28, -116), (-26, -84))
    front = smooth((34, -200), (48, -186), (54, -160), (50, -134), (44, -110), (44, -84))
    top = smooth((-4, -202), (14, -207), (34, -200))
    torso = np.vstack([back[::-1], top, front])
    F.occ(torso)
    F.s(back, w=3.2)
    F.s(front, w=3.2)
    F.s(arc(44, -120, 4, 3.5, 0, 320), w=1.4, a=0.6)                        # navel
    F.wash(torso, ASH, 0.42)
    # matted locks falling behind the back
    for k, (x0, L) in enumerate([(-14, 150), (-24, 130), (-34, 104)]):
        P = np.array([(x0 - 0.12 * t + 5 * math.sin(t / 16 + k), -236 + k * 4 + t) for t in np.linspace(0, L, 26)])
        F.s(P, w=4.0 - k * 0.4, lo=-1)
    # rudraksha mala on the chest
    mala = smooth((34, -200), (46, -184), (52, -164), (50, -146))
    for i in np.linspace(0, len(mala) - 1, 7).astype(int):
        bx, by = mala[i]
        F.s(ell(bx, by, 3.8, 3.8), w=1.6, lo=2)
        F.wash(ellpoly(bx, by, 3.8, 3.8, 10), RUDRA, 0.8, lo=2)
    # ---- arm: down the side, forearm to the knee, hand in chin mudra
    up_b = smooth((-6, -194), (-4, -158), (4, -120))
    up_f = smooth((30, -190), (30, -158), (28, -128))
    fo_t = smooth((28, -128), (70, -98), (108, -72))
    fo_b = smooth((4, -120), (52, -86), (102, -56))
    cap = smooth((-6, -194), (12, -208), (30, -190))
    armP = np.vstack([cap, up_f, fo_t[1:], fo_b[::-1], up_b[::-1]])
    F.occ(armP, lo=3)
    F.s(cap, w=3.0, lo=3)
    F.s(np.vstack([up_f, fo_t[1:]]), w=3.0, lo=3)
    F.s(np.vstack([up_b, fo_b[1:]]), w=3.0, lo=3)
    F.wash(armP, ASH, 0.45, lo=3)
    F.s(arc(12, -166, 18, 5, 0, 180), w=2.2, lo=3)                          # armlet
    F.s(arc(12, -159, 18, 5, 0, 180), w=2.2, lo=3)
    F.wash(np.vstack([arc(12, -166, 18, 5, 0, 180), arc(12, -159, 18, 5, 180, 0)]), GOLD, 0.7, lo=3)
    hx, hy = 112, -64
    F.occ(ellpoly(hx, hy, 12, 10), lo=3)
    F.s(smooth((hx - 8, hy - 10), (hx + 6, hy - 11), (hx + 13, hy - 2), (hx + 7, hy + 8), (hx - 8, hy + 8)), w=2.4, lo=3)
    F.s(ell(hx + 13, hy - 10, 4.5, 4.5), w=1.8, lo=3)
    F.s(smooth((hx + 7, hy + 4), (hx + 22, hy + 8), (hx + 30, hy + 12)), w=1.8, lo=3)
    F.wash(ellpoly(hx, hy, 11, 9), ASH, 0.45, lo=3)
    # ---- neck and the snake coiled round it, its head raised in front of the chest
    F.s(seg((8, -216), (8, -200)), w=2.6, g='head')
    F.s(seg((32, -214), (34, -200)), w=2.6, g='head')
    F.wash(np.vstack([seg((8, -218), (8, -198)), seg((34, -198), (32, -218))]), ASH, 0.42, g='head')
    coil = smooth((2, -206), (18, -200), (36, -204), (48, -200))
    F.s(coil, w=5.2, lo=4)
    F.wash(np.vstack([coil + (0, -3), (coil + (0, 4))[::-1]]), SNAKE, 0.7, lo=4)
    hy0 = -184 - 8 * snake_up
    neck_s = smooth((48, -200), (62, -194), (76, hy0 + 4))
    F.s(neck_s, w=4.6, lo=4)
    F.s(neck_s + (0, 5), w=2.4, lo=4)
    F.wash(np.vstack([neck_s + (0, -2), (neck_s + (0, 6))[::-1]]), SNAKE, 0.75, lo=4)
    hood = smooth((76, hy0 + 6), (68, hy0 - 2), (68, hy0 - 14), (76, hy0 - 20), (84, hy0 - 14), (84, hy0 - 2), (76, hy0 + 6))
    F.occ(hood, lo=4)
    F.s(hood, w=2.0, lo=4)
    F.wash(hood, SNAKE, 0.7, lo=4)
    F.s(ell(79, hy0 - 12, 1.4, 1.4), w=2.2, lo=4)
    # ---- head
    cx, cy = SHIVA_HEAD
    rx, ry = 40, 44
    g = 'head'
    n0 = len(F.parts)
    # topknot of matted hair on the crown (drawn first so the head sits over its base)
    kx, ky = cx - 8, cy - ry - 8
    knot = ellpoly(kx, ky, 24, 22, 30)
    F.occ(knot, g=g)
    F.ink(knot, g=g, a=0.85)
    F.s(ell(kx, ky, 24, 22), w=2.8, g=g)
    _head(F, cx, cy, rx, ry, ASH, nose=1.2)
    _hair_cap(F, cx, cy, rx, ry)
    F.s(arc(kx, ky + 16, 22, 6, 15, 165), w=2.4, g=g)                         # band where the knot is tied
    F.wash(np.vstack([arc(kx, ky + 13, 22, 6, 15, 165), arc(kx, ky + 20, 22, 6, 165, 15)]), GOLD, 0.7, g=g)
    ex, ey = cx + rx * 0.68, cy - ry * 0.08
    _eyes(F, ex, ey, rx, ry, eyes, g=g)
    F.s(arc(ex, ey - ry * 0.24, rx * 0.2, 6, 220, 320), w=2.2, g=g)
    _mouth(F, cx, cy, rx, ry, mouth, g=g)
    # third eye: a closed vertical mark on the forehead
    tx, ty = cx + rx * 0.84, cy - ry * 0.5
    F.s(smooth((tx, ty - 6), (tx - 1.5, ty), (tx, ty + 6)), w=1.9, g=g)
    F.wash(ellpoly(tx, ty, 2.4, 6, 10), RED, 0.5, g=g)
    # crescent moon at the front of the knot
    mx, my = kx + 14, ky - 8
    moon = np.vstack([arc(mx, my, 11, 11, -80, 110, 16), arc(mx - 5, my + 1, 8, 9, 105, -75, 16)])
    F.occ(moon, g='moon')
    F.s(moon, w=2.0, g='moon')
    F.wash(moon, MOON, 0.95, g='moon')
    # Ganga, a small spring rising from the knot
    st = smooth((kx - 4, ky - 20), (kx - 6, ky - 36), (kx - 20, ky - 42), (kx - 32, ky - 32))
    F.s(st, w=1.8, g=g)
    F.wash(np.vstack([st + (-2, -2), (st + (4, 4))[::-1]]), GANGA, 0.95, g=g)
    for p in F.parts[n0:]:
        p['lo'] = 6
    for p in F.parts:
        if p['g'] == 'moon':
            p['lo'], p['g'] = 7, 'head'
    return F


# ------------------------------------------------------------------ Parvati, seated (legs folded to one side), facing +x
PARV_NECK = (10, -214)
PARV_HEAD = (12, -258)


def parvati(eyes='open', mouth='smile', hand='lap', flowers=True, glow=True):
    """~300 tall seated. hand: lap | flower (palm raised forward holding a flower)."""
    F = Fig()
    # ---- folded legs under the sari (a soft mound going back), border along the hem
    skirt = smooth((-24, -86), (-70, -62), (-120, -30), (-128, -6), (-90, 2), (0, 4), (70, 2), (86, -14), (74, -40), (40, -66), (24, -86))
    F.occ(skirt)
    F.s(smooth((-24, -86), (-70, -62), (-120, -30), (-128, -6), (-90, 2)), w=3.0)
    F.s(smooth((-90, 2), (0, 4), (70, 2), (86, -14), (74, -40), (40, -66)), w=3.0)
    hem = smooth((-122, -10), (-60, -6), (10, -4), (76, -8))
    F.s(hem, w=2.0, a=0.9)
    F.wash(np.vstack([smooth((-126, -4), (-60, 0), (10, 2), (80, -4)), hem[::-1]]), BORDER, 0.75)
    for x in range(-110, 80, 18):                                            # border motif
        F.s(ell(x, -4, 3, 2.4), w=1.2, a=0.8)
    F.s(smooth((-60, -60), (-40, -30), (-30, -4)), w=1.5, a=0.6)             # folds
    F.s(smooth((-10, -78), (0, -40), (6, -6)), w=1.5, a=0.6)
    F.s(smooth((30, -70), (44, -38), (52, -8)), w=1.3, a=0.5)
    # toes peeking out with an anklet
    F.s(smooth((80, -6), (96, -6), (104, 0), (84, 2)), w=2.0)
    F.wash(ellpoly(92, -2, 11, 5, 12), SKIN, 0.4)
    F.s(arc(80, -6, 5, 4, 200, 340), w=1.6)
    F.wash(skirt, SARI, 0.52)
    # ---- torso: blouse + sari drape
    back = smooth((-2, -214), (-14, -190), (-20, -150), (-20, -110), (-24, -86))
    front = smooth((20, -210), (28, -186), (30, -164), (22, -136), (20, -112), (24, -86))
    torso = np.vstack([back, front[::-1]])
    F.occ(torso)
    F.s(back, w=3.0)
    F.s(front, w=3.0)
    F.wash(torso, SARI, 0.5)
    # pallu: from the waist up across the chest, over the shoulder, falling down the back
    pal_a = smooth((24, -100), (18, -140), (8, -180), (-4, -206), (-18, -200), (-40, -150), (-58, -96), (-66, -56))
    pal_b = smooth((-80, -62), (-64, -120), (-40, -176), (-24, -214), (-6, -218))
    F.s(pal_a, w=2.4, lo=1)
    F.s(pal_b, w=2.4, lo=1)
    F.s(smooth((-66, -56), (-74, -50), (-80, -62)), w=2.2, lo=1)
    for k in range(3):                                                       # pleats
        F.s(smooth((-44 - k * 6, -160 + k * 6), (-56 - k * 6, -110 + k * 6), (-64 - k * 4, -70)), w=1.3, a=0.55, lo=1)
    palP = np.vstack([pal_a, smooth((-66, -56), (-74, -50), (-80, -62)), pal_b[::-1][:1]])
    F.wash(np.vstack([pal_a, pal_b[::-1]]), SARI, 0.35, lo=1)
    F.wash(np.vstack([pal_a[:4], (pal_a[:4] + (-7, 2))[::-1]]), BORDER, 0.7, lo=1)
    F.s(pal_a[:5] + (-6, 2), w=1.4, a=0.8, lo=1)
    # blouse sleeve, upper arm
    sleeve = smooth((-2, -204), (-8, -186), (-6, -168), (12, -166), (16, -186), (10, -204))
    F.occ(sleeve, lo=2)
    F.s(sleeve, w=2.4, lo=2)
    F.wash(sleeve, BLOUSE, 0.6, lo=2)
    # ---- arm
    if hand == 'lap':
        arm = smooth((0, -168), (2, -140), (14, -112), (40, -98))
        F.s(arm, w=2.8, lo=3)
        F.s(smooth((12, -166), (16, -140), (26, -118), (44, -108)), w=2.8, lo=3)
        hx, hy = 48, -102
        F.occ(ellpoly(hx, hy, 12, 8), lo=3)
        F.s(smooth((hx - 8, hy - 8), (hx + 8, hy - 9), (hx + 15, hy - 2), (hx + 10, hy + 6), (hx - 6, hy + 6)), w=2.2, lo=3)
        F.wash(np.vstack([arm, smooth((44, -108), (26, -118), (16, -140), (12, -166))]), SKIN, 0.42, lo=3)
        F.wash(ellpoly(hx, hy, 11, 7, 12), SKIN, 0.42, lo=3)
        wx, wy = 32, -104
    else:
        upper = smooth((0, -168), (6, -146), (22, -134))
        fore = smooth((22, -134), (44, -150), (62, -172))
        F.s(upper, w=2.8, lo=3)
        F.s(smooth((12, -166), (16, -150), (26, -144)), w=2.8, lo=3)
        F.s(fore, w=2.8, lo=3)
        F.s(smooth((26, -144), (46, -160), (66, -180)), w=2.8, lo=3)
        hx, hy = 70, -184
        F.occ(ellpoly(hx, hy, 11, 12), lo=3)
        F.s(smooth((hx - 6, hy + 8), (hx - 10, hy - 4), (hx - 4, hy - 14), (hx + 6, hy - 14), (hx + 10, hy - 2), (hx + 6, hy + 8)), w=2.2, lo=3)
        F.wash(ellpoly(hx, hy, 10, 11, 12), SKIN, 0.42, lo=3)
        F.wash(np.vstack([upper, fore, smooth((66, -180), (46, -160), (26, -144), (16, -150), (12, -166))]), SKIN, 0.42, lo=3)
        # the flower in her palm
        fx, fy = hx + 2, hy - 22
        for k in range(6):
            a = math.radians(k * 60)
            pc = (fx + 9 * math.cos(a), fy + 9 * math.sin(a))
            F.s(ell(pc[0], pc[1], 6, 6), w=1.6, lo=4, g='flower')
            F.wash(ellpoly(pc[0], pc[1], 6, 6, 10), MARIGOLD, 0.75, lo=4, g='flower')
        F.s(ell(fx, fy, 4, 4), w=1.6, lo=4, g='flower')
        F.wash(ellpoly(fx, fy, 4, 4, 10), (200, 90, 40), 0.8, lo=4, g='flower')
        wx, wy = 56, -166
    for k in range(3):                                                       # bangles
        F.s(ell(wx + k * 3.2, wy - k * 1.5, 3.2, 8), w=1.8, lo=4)
    F.wash(ellpoly(wx + 3, wy - 1.5, 6, 8, 12), GOLD, 0.75, lo=4)
    # ---- necklace
    nk = smooth((4, -214), (14, -196), (24, -190))
    F.s(nk, w=2.0, lo=2)
    for i in range(0, len(nk), max(1, len(nk) // 5)):
        F.s(ell(nk[i][0], nk[i][1] + 3, 2.2, 2.6), w=1.4, lo=2)
    F.wash(np.vstack([nk, (nk + (0, 5))[::-1]]), GOLD, 0.8, lo=2)
    # ---- neck
    F.s(seg((0, -228), (0, -210)), w=2.4, g='head')
    F.s(seg((20, -230), (20, -212)), w=2.4, g='head')
    F.wash(np.vstack([seg((0, -230), (0, -208)), seg((20, -210), (20, -230))]), SKIN, 0.4, g='head')
    # ---- head
    cx, cy = PARV_HEAD
    rx, ry = 36, 40
    g = 'head'
    n0 = len(F.parts)
    bx, by = cx - rx - 2, cy + 12                                           # bun at the nape
    bun = ellpoly(bx, by, 18, 19, 24)
    F.occ(bun, g=g)
    F.ink(bun, g=g, a=0.9)
    F.s(ell(bx, by, 18, 19), w=2.4, g=g)
    if flowers:
        ring = arc(bx, by, 22, 23, 110, 320, 12)
        for i, (px, py) in enumerate(ring):
            F.occ(ellpoly(px, py, 4.6, 4.6, 10), g='hairflower')
            F.s(ell(px, py, 4.4, 4.4), w=1.3, g='hairflower')
            F.wash(ellpoly(px, py, 4.4, 4.4, 10), JASMINE if i % 3 else MARIGOLD, 0.9, g='hairflower')
    _head(F, cx, cy, rx, ry, SKIN, nose=1.14, soft=True)
    _hair_cap(F, cx, cy, rx, ry, a=0.9)
    if flowers:                                                             # one rose tucked above the ear
        qx, qy = cx - rx * 0.36, cy - ry * 0.74
        F.occ(ellpoly(qx, qy, 8, 8, 12), g='hairflower')
        F.s(ell(qx, qy, 7.5, 7.5), w=1.8, g='hairflower')
        F.s(arc(qx, qy, 3.6, 3.6, 0, 300), w=1.3, g='hairflower')
        F.wash(ellpoly(qx, qy, 7.5, 7.5, 12), SARI, 0.95, g='hairflower')
    # small jhumka below the ear
    jx, jy = cx - rx * 0.1, cy + ry * 0.4
    F.s(seg((jx, jy), (jx, jy + 6)), w=1.3, g=g)
    jh = np.vstack([arc(jx, jy + 11, 4.5, 4.5, 180, 360, 10), [(jx + 4.5, jy + 11), (jx - 4.5, jy + 11)]])
    F.s(jh, w=1.5, g=g)
    F.wash(jh, GOLD, 0.85, g=g)
    ex, ey = cx + rx * 0.68, cy - ry * 0.06
    _eyes(F, ex, ey, rx, ry, eyes, g=g, lash=True)
    F.s(arc(ex, ey - ry * 0.22, rx * 0.17, 5, 220, 320), w=1.7, g=g)
    _mouth(F, cx, cy, rx, ry, mouth, g=g, lips=(200, 70, 80))
    bix, biy = cx + rx * 0.95, cy - ry * 0.4                                # bindi
    F.wash(ellpoly(bix, biy, 2.8, 2.8, 10), RED, 0.95, g=g)
    F.s(ell(bix, biy, 2.4, 2.4), w=1.4, g=g)
    F.s(arc(cx + rx * 1.04, cy + ry * 0.24, 4, 4, 60, 300), w=1.2, g=g)      # nose ring
    for p in F.parts[n0:]:
        p['lo'] = 7 if p['g'] == 'hairflower' else 5
    return F
