"""Characters for You Are My World (Ganesha and Kartikeya). Shiva and Parvati are the very figures of
What Do You See? (copied from films/shiva-parvati/src/figs_sp.py, unchanged). Local coords: seat or feet at y=0,
up is negative y, facing +x. Fig / place machinery from figs.py."""
import math
import numpy as np
import figs
from figs import Fig, place, _face
from figs_mg import person, _arm, _hand, _headwear, ARM_HANDS
# Jaspreet, Dec 4 2026: no stiff right-angle arms. 'reach' lifts the elbow level with the shoulder and drops the forearm;
# 'offer' keeps the elbow low and relaxed, the forearm rising gently to an open hand held forward.
ARM_HANDS.setdefault('offer', (112, -204))
from figs_tp import seated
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


# ================================================================== You Are My World: new characters
GSKIN = (204, 184, 180)      # Ganesha's body, a soft rosy grey
GHEAD = (176, 180, 192)      # his elephant head, soft grey
GEAR = (222, 182, 176)       # inside of the ear
YELLOW = (240, 196, 60)      # Ganesha's dhoti: his colour
KRED = (200, 64, 64)         # Kartikeya's dhoti: his colour
KSKIN = (226, 184, 142)
TEAL = (40, 150, 150)        # the peacock
PEABLUE = (50, 110, 170)
MANGO = (244, 184, 40)
MANGO2 = (236, 120, 40)
LEAFG = (110, 160, 80)
IVORY = (250, 244, 226)
MOUSEC = (160, 156, 160)
SAGE = (226, 140, 64)        # saffron


def mango_lines(x, y, s=1.0, ang=0.0, leaf=True):
    """the golden mango: a fat comma. returns (outline, body poly, leaf poly or None, stalk)"""
    P = np.array([(0, -30), (16, -28), (28, -14), (30, 6), (22, 24), (4, 32), (-14, 28), (-24, 14), (-22, -4),
                  (-14, -18), (-6, -28), (0, -30)], float)
    P = smooth(*[tuple(p) for p in P])
    st = np.array([(0, -30), (2, -40)], float)
    L = smooth((2, -38), (16, -50), (34, -48), (20, -38), (2, -38)) if leaf else None

    def tr(Q):
        if Q is None:
            return None
        Q = rot(Q * s, (0, 0), ang) if ang else Q * s
        return Q + np.array([x, y])
    return tr(P), tr(st), tr(L)


def mango_items(x, y, s=1.0, ang=0.0, L=60, a=1.0, glow=0.0):
    P, st, lf = mango_lines(x, y, s, ang)
    out = [('f', P, a, L), ('w', P, MANGO, 0.85 * a, L), ('s', P, 2.6 * s ** 0.5, a, L)]
    blush = P[3:7] * 0.6 + np.array([x, y]) * 0.4
    out.append(('w', np.vstack([blush, P[3:7][::-1]]), MANGO2, 0.45 * a, L))
    out.append(('s', st, 2.2 * s ** 0.5, a, L))
    out += [('f', lf, a, L), ('w', lf, LEAFG, 0.7 * a, L), ('s', lf, 2.0 * s ** 0.5, a, L)]
    if glow > 0:
        out.insert(0, ('w', ellpoly(x, y, 70 * s, 70 * s), (250, 222, 140), 0.35 * glow, L - 1))
    return out


def mango_fig(F, x, y, s=1.0, lo=6):
    P, st, lf = mango_lines(x, y, s)
    F.occ(P, lo=lo)
    F.s(P, w=2.4, lo=lo)
    F.wash(P, MANGO, 0.85, lo=lo)
    F.s(st, w=2.0, lo=lo)
    F.occ(lf, lo=lo)
    F.s(lf, w=1.8, lo=lo)
    F.wash(lf, LEAFG, 0.7, lo=lo)


def _ele_head(F, cx, cy, r=40, eyes='open', mouth='smile', trunk=0.0, lo=6):
    """Ganesha's elephant head in profile facing +x. trunk 0 hangs, 1 lifts and curls forward"""
    g = 'head'
    dome = smooth((cx - r * 0.95, cy + r * 0.2), (cx - r * 0.9, cy - r * 0.55), (cx - r * 0.4, cy - r * 1.0),
                  (cx + r * 0.05, cy - r * 1.08), (cx + r * 0.5, cy - r * 0.92), (cx + r * 0.82, cy - r * 0.5),
                  (cx + r * 0.95, cy - r * 0.05), (cx + r * 0.98, cy + r * 0.25))
    jaw = smooth((cx + r * 0.62, cy + r * 0.62), (cx + r * 0.3, cy + r * 0.86), (cx - r * 0.2, cy + r * 0.9),
                 (cx - r * 0.7, cy + r * 0.66), (cx - r * 0.95, cy + r * 0.2))
    # trunk: from the face down, an S with a curl; lifts with `trunk`
    t = trunk
    p0 = (cx + r * 0.98, cy + r * 0.25)
    pts_hang = [(cx + r * 1.12, cy + r * 0.75), (cx + r * 1.05, cy + r * 1.3), (cx + r * 1.2, cy + r * 1.75),
                (cx + r * 1.45, cy + r * 1.85)]
    pts_lift = [(cx + r * 1.4, cy + r * 0.5), (cx + r * 1.75, cy + r * 0.3), (cx + r * 1.95, cy - r * 0.05),
                (cx + r * 1.85, cy - r * 0.3)]
    pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(pts_hang, pts_lift)]
    outer = smooth(p0, *pts)
    # inner edge: offset toward the mouth side, tapering
    n = len(outer)
    d = np.gradient(outer, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    nrm /= np.maximum(1e-6, np.linalg.norm(nrm, axis=1))[:, None]
    wdt = np.linspace(r * 0.46, r * 0.2, n)[:, None]
    inner = outer - nrm * wdt
    trunkP = np.vstack([outer, inner[::-1]])
    headP = np.vstack([dome, smooth((cx + r * 0.98, cy + r * 0.25), (cx + r * 0.8, cy + r * 0.5), (cx + r * 0.62, cy + r * 0.62)), jaw[1:]])
    F.occ(headP, g=g, lo=lo)
    F.occ(trunkP, g=g, lo=lo)
    F.s(dome, w=3.0, g=g, lo=lo)
    F.s(jaw, w=2.6, g=g, lo=lo)
    F.s(outer, w=2.8, g=g, lo=lo)
    F.s(inner[2:], w=2.4, g=g, lo=lo)
    F.s(seg(outer[-1], inner[-1]), w=2.0, g=g, lo=lo)
    for k in range(4):                                         # trunk wrinkles
        i = int(n * (0.3 + 0.15 * k))
        F.s(seg(outer[i] - nrm[i] * 2, inner[i] + nrm[i] * 2), w=1.2, a=0.5, g=g, lo=lo)
    F.wash(headP, GHEAD, 0.45, g=g, lo=lo)
    F.wash(trunkP, GHEAD, 0.45, g=g, lo=lo)
    # mouth under the trunk and one short tusk
    mx, my = cx + r * 0.7, cy + r * 0.62
    if mouth == 'smile':
        F.s(arc(mx - 6, my - 6, 12, 8, 20, 150), w=2.0, g=g, lo=lo)
    elif mouth == 'open':
        F.s(ell(mx - 2, my, 7, 6), w=2.0, g=g, lo=lo)
        F.ink(ellpoly(mx - 2, my, 5, 4), g=g, lo=lo, a=0.8)
    else:
        F.s(seg((mx - 10, my), (mx + 2, my)), w=1.9, g=g, lo=lo)
    tusk = smooth((cx + r * 0.62, cy + r * 0.5), (cx + r * 0.86, cy + r * 0.8), (cx + r * 1.0, cy + r * 1.02),
                  (cx + r * 0.84, cy + r * 0.9), (cx + r * 0.55, cy + r * 0.66))
    F.occ(tusk, g=g, lo=lo + 1)
    F.s(tusk, w=2.0, g=g, lo=lo + 1)
    F.wash(tusk, IVORY, 0.9, g=g, lo=lo + 1)
    # eye
    ex, ey = cx + r * 0.5, cy - r * 0.18
    if eyes == 'open':
        F.s(arc(ex, ey, 7, 4, 195, 345), w=2.0, g=g, lo=lo)
        F.s(ell(ex + 1, ey + 1.5, 2.6, 2.8), w=3.0, g=g, lo=lo)
    elif eyes == 'closed':
        F.s(arc(ex, ey, 7, 4, 10, 170), w=2.2, g=g, lo=lo)
    elif eyes == 'down':
        F.s(arc(ex, ey - 1, 7, 4, 20, 160), w=2.2, g=g, lo=lo)
        F.s(ell(ex + 1, ey + 3, 2.2, 1.6), w=2.4, g=g, lo=lo)
    F.s(arc(ex, ey - 9, 9, 5, 220, 320), w=1.8, g=g, lo=lo)      # brow
    # tilak
    F.wash(ellpoly(cx + r * 0.62, cy - r * 0.62, 3, 7, 10), (200, 50, 60), 0.85, g=g, lo=lo)
    # the big ear, on top of the head (near side)
    ear = smooth((cx - r * 0.02, cy - r * 0.62), (cx - r * 0.55, cy - r * 0.95), (cx - r * 1.12, cy - r * 0.6),
                 (cx - r * 1.2, cy + r * 0.1), (cx - r * 0.95, cy + r * 0.72), (cx - r * 0.45, cy + r * 0.82),
                 (cx - r * 0.12, cy + r * 0.45), (cx + r * 0.02, cy - r * 0.05), (cx - r * 0.02, cy - r * 0.62))
    F.occ(ear, g=g, lo=lo + 2)
    F.s(ear, w=2.6, g=g, lo=lo + 2)
    F.wash(ear, GHEAD, 0.5, g=g, lo=lo + 2)
    inner_e = smooth((cx - r * 0.2, cy - r * 0.45), (cx - r * 0.75, cy - r * 0.6), (cx - r * 0.98, cy + r * 0.05),
                     (cx - r * 0.65, cy + r * 0.58), (cx - r * 0.25, cy + r * 0.4))
    F.s(inner_e, w=1.5, a=0.6, g=g, lo=lo + 2)
    F.wash(np.vstack([inner_e, inner_e[:1]]), GEAR, 0.4, g=g, lo=lo + 2)
    # small gold crown on the dome
    cr = np.array([(cx - r * 0.5, cy - r * 0.88), (cx - r * 0.4, cy - r * 1.32), (cx - r * 0.15, cy - r * 1.1),
                   (cx + r * 0.05, cy - r * 1.42), (cx + r * 0.22, cy - r * 1.1), (cx + r * 0.45, cy - r * 1.28),
                   (cx + r * 0.52, cy - r * 0.82)])
    crP = np.vstack([cr, smooth((cx + r * 0.52, cy - r * 0.82), (cx, cy - r * 1.02), (cx - r * 0.5, cy - r * 0.88))])
    F.occ(crP, g=g, lo=lo + 1)
    F.s(crP, w=2.2, g=g, lo=lo + 1)
    F.wash(crP, (236, 196, 90), 0.75, g=g, lo=lo + 1)


G_NECK = (22, -176)


def ganesha(pose='sit', stride=0.0, lift=(0.0, 0.0), eyes='open', mouth='smile', hands='belly', trunk=0.0, mango=False):
    """pose: sit (seat at y=0, head centre about (24, -196)) | stand (feet at 0, head about (24, -232)).
    hands: belly | namaste | cup (cupped forward, mango in them if mango=True)"""
    F = Fig()
    if pose == 'sit':
        dy = 0
        legs = smooth((-40, -52), (-74, -36), (-80, -10), (-50, 3), (40, 4), (104, 2), (120, -14), (110, -34), (78, -48), (30, -56))
        F.occ(legs)
        F.s(smooth((-40, -52), (-74, -36), (-80, -10), (-50, 3)), w=3.0)
        F.s(smooth((-50, 3), (40, 4), (104, 2), (120, -14), (110, -34), (78, -48)), w=3.0)
        F.s(smooth((-40, -24), (30, -18), (96, -16)), w=1.5, a=0.55)
        F.wash(legs, YELLOW, 0.6)
        foot = smooth((62, -36), (82, -44), (102, -40), (108, -30), (90, -26), (70, -28), (62, -36))
        F.occ(foot, lo=1)
        F.s(foot, w=2.4, lo=1)
        F.wash(foot, GSKIN, 0.45, lo=1)
        bcy = -96
    else:
        st = stride
        for (x, l) in ((-14 - 18 * st, lift[0]), (14 + 18 * st, lift[1])):
            P = np.array([(x - 16, -6 - l), (x + 16, -6 - l), (x + 24, -64), (x - 22, -64)])
            F.occ(P)
            F.s(smooth((x - 16, -6 - l), (x - 22, -36), (x - 22, -64)), w=2.4)
            F.s(smooth((x + 16, -6 - l), (x + 24, -36), (x + 24, -64)), w=2.4)
            F.wash(P, YELLOW, 0.6)
            ft = smooth((x - 12, -6 - l), (x - 4, -12 - l), (x + 20, -10 - l), (x + 24, -2 - l), (x - 12, 0 - l), (x - 12, -6 - l))
            F.occ(ft)
            F.s(ft, w=2.2)
            F.wash(ft, GSKIN, 0.45)
        hipP = smooth((-50, -60), (-40, -78), (60, -78), (66, -58), (0, -54), (-50, -60))
        F.occ(hipP)
        F.s(hipP, w=2.4)
        F.wash(hipP, YELLOW, 0.6)
        bcy = -128
    # shoulders and chest behind the belly
    chest = ellpoly(12, bcy - 34, 46, 40, 36)
    F.occ(chest)
    F.s(arc(12, bcy - 34, 46, 40, 150, 380, 36), w=3.0)
    F.wash(chest, GSKIN, 0.45)
    # the round belly
    belly = ellpoly(20, bcy, 58, 50, 40)
    F.occ(belly, lo=1)
    F.s(arc(20, bcy, 58, 50, -150, 160, 40), w=3.0, lo=1)
    F.s(arc(44, bcy + 8, 5, 4, 0, 300), w=1.4, a=0.6, lo=1)          # navel
    F.wash(belly, GSKIN, 0.45, lo=1)
    # sash at the waist
    sash = smooth((-36, bcy + 28), (14, bcy + 44), (70, bcy + 30), (70, bcy + 44), (14, bcy + 58), (-36, bcy + 42))
    F.occ(sash, lo=2)
    F.s(sash, w=2.0, lo=2)
    F.wash(sash, (220, 110, 60), 0.6, lo=2)
    # sacred thread across the chest
    F.s(smooth((-14, bcy - 64), (24, bcy - 22), (60, bcy + 18)), w=1.6, a=0.75, lo=2)
    sh = (-4, bcy - 52)
    if hands == 'belly':
        _limb(F, [sh, (-12, bcy - 6), (34, bcy + 14)], 13, GSKIN, lo=3)
        _hand(F, 34, bcy + 12, GSKIN, lo=3)
    elif hands == 'namaste':
        hx, hy = 76, bcy - 70
        _limb(F, [sh, (14, bcy - 10), (hx - 8, hy + 18)], 13, GSKIN, lo=3)
        palm = smooth((hx - 14, hy + 18), (hx - 8, hy - 8), (hx + 2, hy - 30), (hx + 10, hy - 8), (hx + 8, hy + 16), (hx - 14, hy + 18))
        F.occ(palm, lo=3)
        F.s(palm, w=2.2, lo=3)
        F.s(seg((hx + 1, hy - 26), (hx, hy + 12)), w=1.2, a=0.6, lo=3)
        F.wash(palm, GSKIN, 0.45, lo=3)
    else:   # cup
        hx, hy = 92, bcy - 22
        _limb(F, [sh, (16, bcy + 2), (hx - 18, hy + 6)], 13, GSKIN, lo=3)
        cupP = smooth((hx - 24, hy - 4), (hx - 6, hy + 14), (hx + 20, hy + 12), (hx + 30, hy - 6), (hx + 22, hy - 2), (hx - 24, hy - 4))
        if mango:
            mango_fig(F, hx + 4, hy - 24, 0.9, lo=3)
        F.occ(cupP, lo=4)
        F.s(cupP, w=2.2, lo=4)
        F.wash(cupP, GSKIN, 0.5, lo=4)
    hcx, hcy = 26, bcy - 92
    # neck stub and head
    _ele_head(F, hcx, hcy, 42, eyes=eyes, mouth=mouth, trunk=trunk, lo=6)
    return F


def _limb(F, pts, w, col, lo=3):
    P = smooth(*[tuple(p) for p in pts])
    d = np.gradient(P, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    nrm /= np.maximum(1e-6, np.linalg.norm(nrm, axis=1))[:, None]
    a, b = P + nrm * w, P - nrm * w
    F.occ(np.vstack([a, b[::-1]]), lo=lo)
    F.s(a, w=2.6, lo=lo)
    F.s(b, w=2.6, lo=lo)
    F.wash(np.vstack([a, b[::-1]]), col, 0.45, lo=lo)


def kartikeya(stride=0.0, lift=(0.0, 0.0), arm='side', eyes='open', mouth='flat', brow='soft', crown=True, spear=True,
              staff=False):
    """a slim youth standing or walking, facing +x, feet at y=0, head centre about (10, -298)"""
    F = person(dress='dhoti', col=KRED, col2=(226, 112, 96), head='hair', hcol=(40, 36, 36), beard=None, skin=KSKIN,
               stride=stride, lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow=brow, stick=staff, girth=0.86)
    _crest(F, crown, spear)
    return F


def _crest(F, crown, spear, cx=10, cy=-298, rx=29, ry=33):
    if crown:
        cr = np.array([(cx - rx * 0.8, cy - ry * 0.7), (cx - rx * 0.72, cy - ry * 1.5), (cx - rx * 0.3, cy - ry * 1.12),
                       (cx + rx * 0.05, cy - ry * 1.75), (cx + rx * 0.4, cy - ry * 1.12), (cx + rx * 0.82, cy - ry * 1.5),
                       (cx + rx * 0.86, cy - ry * 0.7)])
        crP = np.vstack([cr, smooth((cx + rx * 0.86, cy - ry * 0.7), (cx, cy - ry * 0.86), (cx - rx * 0.8, cy - ry * 0.7))])
        F.occ(crP, g='head', lo=5)
        F.s(crP, w=2.2, g='head', lo=5)
        F.wash(crP, (236, 196, 90), 0.8, g='head', lo=5)
        F.wash(ellpoly(cx + rx * 0.05, cy - ry * 1.05, 4, 4, 10), (200, 50, 60), 0.9, g='head', lo=5)
    if spear:
        F.s(seg((-60, -40), (60, -330)), w=2.8, lo=-2)
        tip = np.array([(60, -330), (52, -352), (66, -380), (74, -350), (68, -330), (60, -330)], float)
        F.occ(tip, lo=-2)
        F.s(tip, w=2.2, lo=-2)
        F.wash(tip, (200, 200, 210), 0.7, lo=-2)


def kartikeya_sit(eyes='open', mouth='flat', crown=True, arm='knee'):
    F = seated(col=KRED, col2=(226, 112, 96), skin=KSKIN, head='hair', hcol=(40, 36, 36), beard=None, eyes=eyes,
               mouth=mouth, brow='soft', arm=arm, who='tanzan')
    _crest(F, crown, False, 10, -240, 29, 33)
    return F


def peacock(fly=False, flap=0.0, fan=0.0):
    """facing +x, feet at y=0. fly: wings out, tail streaming back. flap -1..1 (wing up/down)"""
    F = Fig()
    by = -70
    if not fly:
        for x in (-6, 12):
            F.s(smooth((x, by + 20), (x + 2, by + 50), (x - 4, 0)), w=2.0, lo=-1)
            F.s(seg((x - 4, 0), (x + 12, 0)), w=1.6, lo=-1)
    # tail: long train behind, fanned up a little by `fan`
    tail_n = 7
    base = np.array([-36, by + 4])
    for k in range(tail_n):
        a = math.radians(180 + (-14 + k * 6) * (1 + 1.2 * fan) + (-12 if fly else 8))
        L = 220 + 20 * math.sin(k * 1.7)
        tipx, tipy = base[0] + L * math.cos(a), base[1] + L * math.sin(a) * (0.7 if not fly else 0.5)
        if not fly:
            tipy = min(tipy, -6)
        P = smooth(tuple(base), ((base[0] + tipx) / 2, (base[1] + tipy) / 2 + 6), (tipx, tipy))
        F.s(P, w=1.8, a=0.85, lo=-1)
        F.wash(np.vstack([P + (0, -5), (P + (0, 5))[::-1]]), TEAL, 0.35, lo=-1)
        F.s(ell(tipx, tipy, 9, 7), w=1.6, lo=-1)
        F.wash(ellpoly(tipx, tipy, 9, 7, 12), (60, 170, 120), 0.7, lo=-1)
        F.wash(ellpoly(tipx, tipy, 4, 3.5, 10), PEABLUE, 0.9, lo=-1)
    # body
    body = smooth((-44, by + 2), (-20, by - 22), (16, by - 26), (40, by - 14), (44, by + 6), (20, by + 22), (-20, by + 22), (-44, by + 2))
    F.occ(body)
    F.s(body, w=2.8)
    F.wash(body, PEABLUE, 0.55)
    # neck and head
    nk_o = smooth((28, by - 20), (40, by - 50), (44, by - 80), (52, by - 100))
    nk_i = smooth((42, by - 8), (56, by - 40), (58, by - 72), (62, by - 96))
    neckP = np.vstack([nk_o, nk_i[::-1]])
    F.occ(neckP, lo=1)
    F.s(nk_o, w=2.6, lo=1)
    F.s(nk_i, w=2.6, lo=1)
    F.wash(neckP, PEABLUE, 0.6, lo=1)
    hx, hy = 58, by - 104
    F.occ(ellpoly(hx, hy, 12, 10), lo=1)
    F.s(ell(hx, hy, 12, 10), w=2.4, lo=1)
    F.wash(ellpoly(hx, hy, 12, 10), PEABLUE, 0.6, lo=1)
    F.s(np.array([(hx + 10, hy - 3), (hx + 24, hy + 2), (hx + 10, hy + 5)]), w=2.0, lo=1)
    F.s(ell(hx + 3, hy - 2, 2, 2), w=2.4, lo=1)
    F.s(smooth((hx + 4, hy - 4), (hx + 9, hy + 0)), w=1.2, a=0.6, lo=1)
    for k in range(3):                                          # crest
        ex, ey = hx - 6 + k * 6, hy - 26 - (2 if k == 1 else 0)
        F.s(seg((hx - 2 + k * 3, hy - 9), (ex, ey)), w=1.2, lo=1)
        F.wash(ellpoly(ex, ey, 3, 3, 8), TEAL, 0.9, lo=1)
    # wing
    if fly:
        up = -1 if flap > 0 else 1
        k = abs(flap)
        wing = smooth((-10, by - 12), (10, by - 60 * k * (-up) - 20), (40, by - 90 * k * (-up) - 10), (70, by - 60 * k * (-up)),
                      (40, by - 18), (-10, by - 12))
        F.occ(wing, lo=2)
        F.s(wing, w=2.4, lo=2)
        F.wash(wing, (190, 150, 110), 0.55, lo=2)
    else:
        wing = smooth((-30, by - 4), (-4, by - 14), (24, by - 8), (10, by + 10), (-30, by + 6))
        F.s(wing, w=2.0, lo=2)
        F.wash(wing, (190, 150, 110), 0.55, lo=2)
    return F


def mouse(eyes='open'):
    """thumb-sized, facing +x, feet at y=0"""
    F = Fig()
    body = smooth((-26, -2), (-24, -18), (-6, -28), (14, -24), (26, -12), (30, -4), (-26, -2))
    F.occ(body)
    F.s(body, w=2.2)
    F.wash(body, MOUSEC, 0.55)
    F.s(ell(4, -30, 8, 8), w=2.0, lo=1)
    F.wash(ellpoly(4, -30, 8, 8, 12), (230, 180, 180), 0.55, lo=1)
    F.s(ell(25, -14, 1.6, 1.6), w=2.4, lo=1)
    F.s(seg((30, -6), (40, -10)), w=1.0, a=0.6, lo=1)
    F.s(seg((30, -6), (40, -4)), w=1.0, a=0.6, lo=1)
    F.s(smooth((-26, -4), (-44, -10), (-58, -2), (-70, -8)), w=1.6, lo=-1)
    return F


def sage(stride=0.0, lift=(0.0, 0.0), arm='offer', mango=True, eyes='open', mouth='smile'):
    F = person(dress='wrap', col=SAGE, head='hair', hcol=(70, 66, 64), beard='white', skin=(206, 160, 120),
               stride=stride, lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow='soft', girth=0.9)
    # topknot
    F.s(ell(0, -340, 12, 10), w=2.2, g='head', lo=3)
    F.ink(ellpoly(0, -340, 11, 9), g='head', lo=3, a=0.6)
    if mango and arm in ('reach', 'offer'):
        hx, hy = ARM_HANDS[arm]
        mango_fig(F, hx + 14, hy - 30, 0.9, lo=6)
    return F


def walker(who='shiva', stride=0.0, lift=(0.0, 0.0), arm='side', eyes='open', mouth='flat'):
    """Shiva and Parvati on foot, for the long walk south (small on screen)"""
    if who == 'shiva':
        F = person(dress='wrap', col=TIGER, head='hair', hcol=(60, 52, 48), beard=None, skin=ASH, stride=stride, lift=lift,
                   arm=arm, eyes=eyes, mouth=mouth)
        F.s(ell(-2, -342, 15, 13), w=2.4, g='head', lo=3)
        F.ink(ellpoly(-2, -342, 14, 12), g='head', lo=3, a=0.85)
        moon = np.vstack([arc(10, -352, 8, 8, -80, 110, 12), arc(6, -351, 6, 7, 105, -75, 12)])
        F.s(moon, w=1.6, g='head', lo=4)
        F.wash(moon, MOON, 0.95, g='head', lo=4)
    else:
        F = person(dress='sari', col=SARI, head='veil', hcol=SARI, beard=None, skin=SKIN, stride=stride, lift=lift,
                   arm=arm, eyes=eyes, mouth=mouth, who='woman')
    return F


def crown_items(x, y, s=1.0, L=60, a=1.0):
    cr = np.array([(-24, 0), (-21, -26), (-9, -14), (1, -32), (12, -14), (24, -26), (25, 0)], float) * s + (x, y)
    crP = np.vstack([cr, smooth((25 * s + x, y), (x, y + 6 * s), (-24 * s + x, y))])
    return [('f', crP, a, L), ('w', crP, (236, 196, 90), 0.8 * a, L), ('s', crP, 2.2, a, L),
            ('w', ellpoly(x + 1 * s, y - 14 * s, 4 * s, 4 * s, 10), (200, 50, 60), 0.9 * a, L)]


def feather_items(x, y, s=1.0, ang=0.0, L=60, a=1.0):
    P = smooth((0, 0), (8, -30), (6, -70), (0, -90), (-6, -70), (-8, -30), (0, 0)) * s
    eye = ellpoly(0, -72 * s, 8 * s, 10 * s, 12)
    sh = np.array([(0, 6), (0, -90)], float) * s
    if ang:
        P, eye, sh = rot(P, (0, 0), ang), rot(eye, (0, 0), ang), rot(sh, (0, 0), ang)
    P, eye, sh = P + (x, y), eye + (x, y), sh + (x, y)
    return [('w', P, TEAL, 0.45 * a, L), ('s', P, 1.6, 0.8 * a, L), ('s', sh, 1.4, a, L),
            ('w', eye, (60, 170, 120), 0.7 * a, L), ('s', eye, 1.4, a, L),
            ('w', ellpoly(0, 0, 3.5 * s, 4 * s, 8) + (rot(np.array([[0, -72 * s]]), (0, 0), ang)[0] if ang else (0, -72 * s)) + (x, y), PEABLUE, 0.9 * a, L)]
