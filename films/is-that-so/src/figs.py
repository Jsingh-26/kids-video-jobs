"""Characters for The Two Monks. Local coordinates: feet at y=0, up is negative y, facing +x.

A figure is a list of parts; it is bent (bow), its head tilted, then flipped/scaled/placed and
written into a Sketch in drawing order.
"""
import math
import numpy as np
from ink2 import (seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot, clip_below, clip_poly_below)

# wash colours (soft watercolour accents)
ROBE = (150, 146, 140)       # grey-black koromo, washed thin
KESA = (214, 150, 62)        # ochre-saffron stole: the one warm accent
SKIN = (240, 206, 170)
KIMONO = (212, 122, 138)     # muted rose
OBI = (86, 98, 150)          # indigo
WATER = (120, 160, 185)
MUD = (160, 130, 95)
GREEN = (120, 150, 110)
NIGHT = (70, 80, 120)
GOLD = (236, 196, 90)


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


def _bend(P, waist, ang, pivot):
    """bend everything above the waist forward by ang (radians), blending across the waist"""
    if abs(ang) < 1e-4:
        return P
    P = np.asarray(P, float)
    wgt = np.clip((waist + 18 - P[:, 1]) / 36.0, 0, 1)
    wgt = wgt * wgt * (3 - 2 * wgt)
    out = P.copy()
    for i in range(len(P)):
        if wgt[i] > 0:
            out[i] = rot(P[i:i + 1], pivot, ang * wgt[i])[0]
    return out


def place(sk, fig, x, y, s=1.0, f=1, bow=0.0, waist=-150, pivot=(8, -150), tilt=0.0, neck=(10, -258),
          water=None, wash=True, timed=True, wash_delay=0.0, occ_ramp=True):
    """write a figure into sketch sk at (x, y) feet, scale s, facing f (+1 right, -1 left)"""
    t_start = sk.t
    base = sk.layer
    deferred = []
    for p in fig.parts:
        P = p['P']
        if p['g'] == 'head' and tilt:
            P = rot(P, neck, tilt)
        if p['g'] != 'ground':
            P = _bend(P, waist, bow, np.array(pivot, float))
        P = np.stack([x + f * P[:, 0] * s, y + P[:, 1] * s], 1)
        L = base + p['lo']
        if p['k'] == 's':
            pieces = [P] if water is None else clip_below(P, water)
            for Q in pieces:
                sk.layer = L
                sk.add(Q, w=p['w'] * s ** 0.6, a=p['a'], speed=p['speed'])
        else:
            if water is not None:
                P = clip_poly_below(P, water)
                if P is None:
                    continue
            deferred.append((p, P, L))
    t_end = sk.t
    for p, P, L in deferred:
        if p['k'] == 'f':
            sk.items.append(('f', P, 1.0, L, t_start, max(0.05, (t_end - t_start) * 0.6) if occ_ramp else 0.01))
        elif p['k'] == 'k':
            sk.items.append(('k', P, p['a'], L, t_start + (t_end - t_start) * 0.5, 0.4))
        elif p['k'] == 'w' and wash:
            sk.items.append(('w', P, tuple(p['col']), p['a'], L, t_end + wash_delay, 0.8))
    sk.layer = base
    return t_end


# ------------------------------------------------------------------ pieces
def _sandal(F, x, lift=0.0, g='body'):
    y = -2 - lift
    F.s(poly((x - 16, y), (x + 20, y - 1)), w=2.4, g=g)
    F.s(arc(x + 18, y - 5, 6, 5, -60, 80), w=2.2, g=g)          # toe
    F.s(poly((x - 8, y - 2), (x + 6, y - 10), (x + 12, y - 2)), w=1.8, g=g)   # strap


def _face(F, cx, cy, rx, ry, who, eyes, mouth, brow):
    """side-view head of a monk, facing +x"""
    g = 'head'
    F.occ(ellpoly(cx, cy, rx + 1, ry + 1), g=g)
    F.s(arc(cx, cy, rx, ry, 300, 98), w=3.2, g=g)                            # skull, top and back
    top = (cx + rx * math.cos(math.radians(300)), cy + ry * math.sin(math.radians(300)))
    jaw = (cx + rx * math.cos(math.radians(98)), cy + ry * math.sin(math.radians(98)))
    if who == 'ekido':
        prof = smooth(top, (cx + rx * 0.98, cy - ry * 0.55), (cx + rx * 1.06, cy - ry * 0.12), (cx + rx * 1.38, cy + ry * 0.12),
                      (cx + rx * 1.08, cy + ry * 0.26), (cx + rx * 1.08, cy + ry * 0.42), (cx + rx * 1.0, cy + ry * 0.6),
                      (cx + rx * 0.9, cy + ry * 0.86), (cx + rx * 0.5, cy + ry * 1.0), jaw)
    else:
        prof = smooth(top, (cx + rx * 1.0, cy - ry * 0.5), (cx + rx * 1.06, cy - ry * 0.1), (cx + rx * 1.3, cy + ry * 0.14),
                      (cx + rx * 1.08, cy + ry * 0.28), (cx + rx * 1.1, cy + ry * 0.44), (cx + rx * 1.04, cy + ry * 0.66),
                      (cx + rx * 0.84, cy + ry * 0.92), (cx + rx * 0.46, cy + ry * 1.02), jaw)
    F.s(prof, w=3.2, g=g)
    F.wash(np.vstack([arc(cx, cy, rx, ry, 300, 98), prof[::-1]]), SKIN, 0.35, g=g)
    # ear
    F.s(arc(cx - rx * 0.12, cy + ry * 0.05, rx * 0.2, ry * 0.3, -100, 120), w=2.2, g=g)
    F.s(arc(cx - rx * 0.1, cy + ry * 0.06, rx * 0.09, ry * 0.14, -80, 90), w=1.4, g=g)
    ex, ey = cx + rx * 0.68, cy - ry * 0.1
    if eyes == 'open':
        F.s(arc(ex, ey, rx * 0.12, ry * 0.08, 200, 340), w=2.0, g=g)
        F.s(ell(ex + rx * 0.02, ey + 1.5, 2.2, 2.4), w=3.0, g=g)
    elif eyes == 'wide':
        F.s(ell(ex, ey, rx * 0.1, ry * 0.11), w=2.0, g=g)
        F.s(ell(ex + 1.5, ey, 2.2, 2.4), w=3.0, g=g)
    elif eyes == 'down':
        F.s(arc(ex, ey - 2, rx * 0.13, ry * 0.07, 20, 160), w=2.2, g=g)
        F.s(seg((ex - rx * 0.1, ey + 3), (ex + rx * 0.12, ey + 4)), w=1.4, a=0.8, g=g)
    elif eyes == 'closed':
        F.s(arc(ex, ey, rx * 0.13, ry * 0.07, 10, 170), w=2.2, g=g)
    elif eyes == 'happy':
        F.s(arc(ex, ey + 2, rx * 0.13, ry * 0.1, 200, 340), w=2.4, g=g)
    bx, by = ex, ey - ry * 0.26
    if brow == 'soft':
        F.s(arc(bx, by + 6, rx * 0.2, 7, 225, 320), w=2.2, g=g)
    elif brow == 'stern':
        F.s(seg((bx - rx * 0.2, by - 3), (bx + rx * 0.2, by + 3)), w=2.6, g=g)
    elif brow == 'angry':
        F.s(seg((bx - rx * 0.22, by - 7), (bx + rx * 0.2, by + 5)), w=3.0, g=g)
        F.s(seg((cx + rx * 0.3, cy - ry * 0.55), (cx + rx * 0.45, cy - ry * 0.42)), w=1.6, a=0.7, g=g)
    elif brow == 'raised':
        F.s(arc(bx, by + 2, rx * 0.2, 8, 220, 320), w=2.2, g=g)
    mx, my = cx + rx * 0.92, cy + ry * 0.52
    if mouth == 'smile':
        F.s(arc(mx - rx * 0.18, my - ry * 0.12, rx * 0.2, ry * 0.12, 20, 120), w=2.2, g=g)
        F.s(arc(cx + rx * 0.55, cy + ry * 0.22, rx * 0.12, ry * 0.12, 200, 280), w=1.4, a=0.7, g=g)  # cheek
    elif mouth == 'flat':
        F.s(seg((mx - rx * 0.22, my), (mx + rx * 0.08, my)), w=2.0, g=g)
    elif mouth == 'frown':
        F.s(arc(mx - rx * 0.1, my + 5, rx * 0.16, 6, 200, 330), w=2.0, g=g)
    elif mouth == 'open':
        F.s(ell(mx - rx * 0.04, my + 2, rx * 0.11, ry * 0.12), w=2.4, g=g)
        F.ink(ellpoly(mx - rx * 0.04, my + 2, rx * 0.08, ry * 0.09), g=g, a=0.85)
    if who == 'ekido':
        F.s(arc(cx + rx * 0.58, cy + ry * 0.18, rx * 0.2, ry * 0.26, 110, 170), w=1.4, a=0.6, g=g)   # hollow cheek
    else:
        F.s(arc(cx + rx * 0.62, cy + ry * 0.9, rx * 0.22, ry * 0.12, 30, 150), w=1.4, a=0.55, g=g)  # soft chin


def monk(who='tanzan', stride=0.0, lift=(0.0, 0.0), eyes='open', mouth='flat', brow='soft', arms='clasp',
         staff=None, hem_sway=0.0, wet=False):
    """a Zen monk in side view, facing +x. arms: clasp | staff | side | gesture | point | carry | none"""
    F = Fig()
    lean = 4 if who == 'tanzan' else 0
    hx, hy = 8 + lean, -298
    rx, ry = (31, 32) if who == 'tanzan' else (28, 35)
    # silhouette occluder for the whole body
    st = stride
    hb, hf = -50 - 10 * st + hem_sway, 54 + 12 * st + hem_sway
    body = smooth((-6, -252), (-30, -200), (-38, -110), (hb, -12)).tolist() + \
        smooth((hf, -12), (44, -110), (40, -190), (30, -248)).tolist()
    F.occ(np.array(body + [(0, -262)]))
    # feet first (they sit under the hem)
    xb, xf = -10 - 22 * st, 16 + 22 * st
    _sandal(F, xb, lift[0])
    _sandal(F, xf, lift[1])
    F.s(seg((xb - 6, -4 - lift[0]), (xb - 4, -16)), w=2.2)      # ankles
    F.s(seg((xf + 4, -4 - lift[1]), (xf + 2, -16)), w=2.2)
    # robe: back, front, hem
    back = smooth((-4, -254), (-28, -205), (-36, -120), (hb, -14))
    front = smooth((30, -248), (40, -196), (44, -110), (hf, -14))
    hem = smooth((hb, -14), ((hb + hf) / 2, -8), (hf, -14))
    F.s(back, w=3.4)
    F.s(front, w=3.4)
    F.s(hem, w=3.2)
    # fold lines
    F.s(smooth((-6, -140), (-10, -80), (-18 - 4 * st, -22)), w=1.6, a=0.75)
    F.s(smooth((18, -140), (22, -80), (26 + 6 * st, -20)), w=1.6, a=0.75)
    F.s(smooth((4, -120), (6, -60), (4 + 3 * st, -24)), w=1.3, a=0.55)
    robe = np.vstack([back, hem, front[::-1]])
    F.wash(robe, ROBE, 0.55)
    if wet:
        for k in range(5):
            x = hb + 12 + k * (hf - hb - 24) / 4
            F.s(seg((x, -40), (x + 2, -18)), w=1.4, a=0.7)
            F.s(ell(x + 2, -4 + (k % 2) * 6, 2, 3), w=1.6, a=0.7)
    # waist cord
    F.s(smooth((-34, -152), (4, -146), (44, -150)), w=2.4)
    F.s(smooth((40, -150), (48, -132), (44, -112)), w=1.8)
    # kesa (stole) over the shoulder
    k1 = smooth((-12, -252), (10, -214), (36, -170), (46, -138))
    k2 = smooth((6, -258), (28, -222), (46, -186), (52, -150))
    kp = np.vstack([k1, k2[::-1]])
    F.occ(kp, lo=1)
    F.s(k1, w=2.8, lo=1)
    F.s(k2, w=2.8, lo=1)
    F.wash(kp, KESA, 0.62, lo=1)
    for t in (0.3, 0.55, 0.8):          # stitched panels of the kesa
        i1, i2 = int(len(k1) * t), int(len(k2) * t)
        F.s(seg(k1[i1], k2[i2]), w=1.4, a=0.7, lo=1)
    # collar
    F.s(smooth((8, -262), (24, -238), (34, -214)), w=2.2)
    F.s(smooth((16, -264), (30, -240), (38, -222)), w=1.6, a=0.8)
    # arm and big sleeve
    _arm(F, arms, staff)
    n0 = len(F.parts)
    F.s(seg((2, -268), (2, -254)), w=2.4, g='head')
    F.s(seg((24, -270), (26, -256)), w=2.4, g='head')
    _face(F, hx, hy, rx, ry, who, eyes, mouth, brow)
    for p in F.parts[n0:]:
        p['lo'] = 2
    return F


def _hand(F, x, y, sc=1.0, g='body', grip=False):
    F.occ(ellpoly(x + 6 * sc, y, 11 * sc, 9 * sc), g=g)
    F.s(smooth((x - 4 * sc, y - 7 * sc), (x + 10 * sc, y - 9 * sc), (x + 17 * sc, y - 2 * sc), (x + 14 * sc, y + 7 * sc), (x - 2 * sc, y + 8 * sc)), w=2.2, g=g)
    F.s(arc(x + 8 * sc, y - 4 * sc, 5 * sc, 4 * sc, 200, 330), w=1.6, g=g)     # thumb
    if not grip:
        F.s(seg((x + 6 * sc, y + 2 * sc), (x + 14 * sc, y + 2 * sc)), w=1.2, a=0.7, g=g)
    F.wash(ellpoly(x + 6 * sc, y, 10 * sc, 8 * sc), SKIN, 0.35, g=g)


def _arm(F, arms, staff, lo=2):
    g = 'body'
    n0 = len(F.parts)
    if arms in ('clasp', 'staff', 'side', 'point', 'gesture'):
        if arms == 'clasp':
            hand = (52, -176)
        elif arms == 'staff':
            hand = (60, -184)
        elif arms == 'side':
            hand = (30, -128)
        elif arms == 'point':
            hand = (92, -214)
        else:
            hand = (78, -168)
        hx, hy = hand
        # sleeve: shoulder to wrist on top, a deep hanging bag below the forearm
        top = smooth((10, -250), (6, -214), (16, (hy - 214) / 2 + 2 - 8), (hx - 6, hy - 6))
        low = smooth((hx - 8, hy + 10), (hx - 14, hy + 46), ((hx - 14) * 0.55, hy + 66), (-4, hy + 52),
                     (-12, hy + 20), (-14, -212), (-4, -246))
        sl = np.vstack([top, low])
        F.occ(sl, g=g)
        F.s(top, w=3.0, g=g)
        F.s(low, w=3.0, g=g)
        F.s(smooth((hx - 10, hy - 8), (hx - 14, hy + 2), (hx - 10, hy + 12)), w=2.0, g=g)   # cuff
        F.s(smooth((2, hy - 16), (8, hy + 24), (14, hy + 50)), w=1.4, a=0.6, g=g)        # fold
        F.wash(sl, ROBE, 0.55, g=g)
        if arms == 'staff' or staff:
            sx = hx + 8
            F.s(seg((sx, -340), (sx + 6, 0)), w=3.4, g=g)
            F.s(seg((sx - 5, -344), (sx + 5, -338)), w=2.0, g=g)
            F.s(arc(sx + 1, -330, 9, 6, 0, 360), w=1.6, g=g)                              # ring at the top
            _hand(F, hx, hy, grip=True)
        elif arms == 'point':
            _hand(F, hx, hy)
            F.s(seg((hx + 14, hy - 4), (hx + 34, hy - 12)), w=2.4, g=g)                   # finger
        else:
            _hand(F, hx, hy)
            if arms == 'clasp':
                for k in range(7):                                                      # prayer beads
                    F.s(ell(hx + 2 + k * 2.5, hy + 12 + k * 4.2, 2.6, 2.6), w=1.6, g=g)
    for p in F.parts[n0:]:
        p['lo'] = lo


# ------------------------------------------------------------------ the woman
def woman(eyes='open', mouth='flat', umbrella=True, look=0.0, hand='umbrella'):
    """young woman in a silk kimono, side view facing +x; feet at 0, head about 280 up"""
    F = Fig()
    g = 'body'
    body = [(-14, -232), (-24, -160), (-26, -10), (30, -10), (34, -150), (30, -224), (14, -236)]
    F.occ(np.array(body))
    # geta
    for x in (-12, 14):
        F.s(poly((x - 12, -10), (x + 14, -10), (x + 14, -4), (x - 12, -4), (x - 12, -10)), w=2.0)
        F.s(seg((x - 6, -4), (x - 6, 0)), w=2.0)
        F.s(seg((x + 8, -4), (x + 8, 0)), w=2.0)
    # kimono column
    back = smooth((-12, -226), (-22, -170), (-26, -90), (-26, -12))
    front = smooth((26, -222), (34, -186), (32, -110), (30, -12))
    hem = smooth((-26, -12), (2, -9), (30, -12))
    F.s(back, w=3.2)
    F.s(front, w=3.2)
    F.s(hem, w=3.0)
    F.s(smooth((30, -128), (14, -70), (6, -12)), w=1.8)           # overlap of the front panel
    kim = np.vstack([back, hem, front[::-1]])
    F.wash(kim, KIMONO, 0.45)
    # little flowers on the silk
    for (fx, fy) in ((-8, -60), (16, -96), (-14, -112), (10, -34), (20, -58)):
        for k in range(5):
            a = k * 72
            F.s(ell(fx + 4 * math.cos(math.radians(a)), fy + 4 * math.sin(math.radians(a)), 2.4, 2.4), w=1.2, a=0.75)
    # obi with its bow at the back
    F.s(smooth((-22, -182), (6, -178), (34, -182)), w=2.6)
    F.s(smooth((-24, -138), (6, -134), (34, -138)), w=2.6)
    F.s(seg((-22, -160), (34, -160)), w=1.4, a=0.6)
    bow_ = poly((-22, -184), (-44, -190), (-46, -140), (-24, -138), (-22, -184))
    F.occ(bow_)
    F.s(bow_, w=2.8)
    F.s(seg((-34, -186), (-35, -140)), w=1.4, a=0.7)
    F.wash(np.array([(-22, -182), (34, -182), (34, -138), (-24, -138)]), OBI, 0.55)
    F.wash(bow_, OBI, 0.42)
    # collar
    F.s(smooth((8, -238), (20, -214), (28, -196)), w=2.2)
    F.s(smooth((14, -240), (26, -216), (32, -200)), w=1.6, a=0.8)
    # long sleeve with the arm inside
    if hand == 'umbrella':
        hx, hy = 40, -150
    elif hand == 'chest':
        hx, hy = 30, -176
    else:
        hx, hy = 32, -150
    top = smooth((4, -226), (12, -196), (hx - 4, hy - 6))
    low = smooth((hx - 6, hy + 8), (hx - 16, -96), (0, -76), (-20, -84), (-18, -170), (-8, -218))
    sl = np.vstack([top, low])
    F.occ(sl)
    F.s(top, w=2.8)
    F.s(low, w=2.8)
    F.s(smooth((-6, -150), (-4, -96)), w=1.3, a=0.6)
    F.wash(sl, KIMONO, 0.5)
    for (fx, fy) in ((-4, -120), (10, -98)):
        for k in range(5):
            a = k * 72
            F.s(ell(fx + 4 * math.cos(math.radians(a)), fy + 4 * math.sin(math.radians(a)), 2.4, 2.4), w=1.2, a=0.75)
    if umbrella and hand == 'umbrella':
        u0, u1 = np.array([hx + 4, hy - 34]), np.array([hx + 22, -4])
        d = (u1 - u0) / np.linalg.norm(u1 - u0)
        n = np.array([-d[1], d[0]])
        mid = u0 + (u1 - u0) * 0.42
        sh = np.array([u0 + n * 4, mid + n * 11, u1 - d * 30 + n * 3, u1, u1 - d * 30 - n * 3, mid - n * 11, u0 - n * 4])
        F.occ(sh)
        F.s(smooth(*sh[:4]), w=2.4)
        F.s(smooth(*sh[3:]), w=2.4)
        for t in (0.3, 0.5, 0.7):
            F.s(seg(u0 + (u1 - u0) * (t - 0.12), u0 + (u1 - u0) * (t + 0.05) + n * 4), w=1.2, a=0.7)
        F.s(seg(u0 - d * 22, u0), w=2.4)                    # handle
        F.wash(sh, (190, 80, 70), 0.45)
    _hand(F, hx - 4, hy, sc=0.85, grip=(hand == 'umbrella'))
    # neck and head
    cx, cy, rx, ry = 6, -262, 24, 27
    F.s(seg((2, -238), (2, -228)), w=2.2, g='head')
    F.s(seg((16, -240), (18, -228)), w=2.2, g='head')
    _woman_head(F, cx, cy, rx, ry, eyes, mouth)
    return F


def _woman_head(F, cx, cy, rx, ry, eyes, mouth):
    g = 'head'
    # hair: a dark rounded mass with a bun on top and a loop at the nape
    hair = np.vstack([arc(cx - 2, cy - 2, rx + 6, ry + 5, 290, 120)])
    bun = ellpoly(cx - 8, cy - ry - 12, 22, 14)
    loop = ellpoly(cx - rx - 2, cy + 8, 12, 16)
    F.occ(ellpoly(cx, cy, rx + 6, ry + 6), g=g)
    F.occ(bun, g=g)
    F.occ(loop, g=g)
    top = (cx + rx * math.cos(math.radians(292)), cy + ry * math.sin(math.radians(292)))
    jaw = (cx + rx * math.cos(math.radians(96)), cy + ry * math.sin(math.radians(96)))
    prof = smooth(top, (cx + rx * 0.98, cy - ry * 0.5), (cx + rx * 1.04, cy - ry * 0.1), (cx + rx * 1.2, cy + ry * 0.16),
                  (cx + rx * 1.04, cy + ry * 0.28), (cx + rx * 1.06, cy + ry * 0.42), (cx + rx * 1.0, cy + ry * 0.6),
                  (cx + rx * 0.82, cy + ry * 0.86), (cx + rx * 0.4, cy + ry * 0.98), jaw)
    F.s(prof, w=2.8, g=g)
    face = np.vstack([arc(cx, cy, rx, ry, 292, 96), prof[::-1]])
    F.wash(face, SKIN, 0.3, g=g)
    hairpoly = np.vstack([arc(cx - 1, cy - 1, rx + 5, ry + 5, 292, 125), arc(cx + 2, cy + 2, rx - 4, ry - 6, 125, 292)[::-1]])
    F.ink(hairpoly, g=g, a=0.92)
    F.s(arc(cx - 1, cy - 1, rx + 5, ry + 5, 292, 125), w=2.6, g=g)
    F.ink(bun, g=g, a=0.92)
    F.s(ell(cx - 8, cy - ry - 12, 22, 14), w=2.4, g=g)
    F.ink(loop, g=g, a=0.92)
    F.s(ell(cx - rx - 2, cy + 8, 12, 16), w=2.2, g=g)
    # comb (kanzashi) with a small hanging flower
    F.s(seg((cx - 4, cy - ry - 16), (cx + 14, cy - ry - 6)), w=2.4, g=g)
    F.s(ell(cx + 18, cy - ry - 5, 5, 5), w=1.8, g=g)
    F.wash(ellpoly(cx + 18, cy - ry - 5, 6, 6), GOLD, 0.7, g=g)
    ex, ey = cx + rx * 0.68, cy - ry * 0.06
    if eyes == 'open':
        F.s(arc(ex, ey, rx * 0.14, ry * 0.08, 195, 345), w=2.2, g=g)
        F.s(ell(ex + 1, ey + 1.5, 2.0, 2.2), w=2.8, g=g)
        F.s(seg((ex + rx * 0.12, ey - 2), (ex + rx * 0.2, ey - 5)), w=1.4, g=g)   # lash
    elif eyes == 'down':
        F.s(arc(ex, ey - 1, rx * 0.14, ry * 0.07, 15, 165), w=2.2, g=g)
        F.s(seg((ex + rx * 0.12, ey + 1), (ex + rx * 0.2, ey + 4)), w=1.4, g=g)
    elif eyes == 'closed':
        F.s(arc(ex, ey, rx * 0.14, ry * 0.07, 10, 170), w=2.2, g=g)
    F.s(arc(ex, ey - ry * 0.22, rx * 0.16, 5, 220, 320), w=1.6, g=g)                # brow
    mx, my = cx + rx * 0.9, cy + ry * 0.5
    if mouth == 'smile':
        F.s(arc(mx - 4, my - 3, 6, 4, 20, 140), w=2.0, g=g)
    else:
        F.s(seg((mx - 5, my), (mx + 2, my)), w=1.8, g=g)
    F.wash(ellpoly(mx - 2, my + 1, 4, 2.5), (200, 60, 70), 0.6, g=g)


# ------------------------------------------------------------------ Tanzan carrying her
def _her_back(F, lo=-1, a=1.0, dotted=False):
    """the parts of the woman that sit behind the carrier (torso, far sleeve, head)"""
    back = smooth((-26, -300), (-60, -268), (-74, -214), (-64, -176))
    F.s(back, w=3.0, lo=lo, a=a)
    tor = np.vstack([back, [(-18, -176), (-12, -296)]])
    F.occ(tor, lo=lo)
    F.wash(tor, KIMONO, 0.45, lo=lo)
    F.s(smooth((-64, -176), (-40, -170), (-16, -172)), w=2.4, lo=lo, a=a)
    far = np.vstack([smooth((-62, -262), (-92, -226), (-98, -176), (-80, -160)), smooth((-62, -170), (-58, -220))])
    F.s(far, w=2.6, lo=lo, a=a)
    F.wash(far, KIMONO, 0.45, lo=lo)
    sub = Fig()
    _woman_head(sub, 0, 0, 22, 25, 'down', 'flat')
    for p in sub.parts:
        q = dict(p)
        q['P'] = rot(p['P'], (0, 0), 0.12) + np.array([-36, -342])
        q['lo'] = lo
        q['g'] = 'body'
        F.parts.append(q)
    F.s(seg((-34, -316), (-30, -300)), w=2.2, lo=lo)
    F.s(seg((-16, -318), (-14, -302)), w=2.2, lo=lo)


def carry(stride=0.0, lift=(0.0, 0.0), eyes='open', mouth='smile'):
    """Tanzan with the woman riding on his back, facing +x. Her torso and head sit behind him
    (lo -1); her near arm and leg are in front of his body (lo 3), his arm in front of all (lo 4)."""
    F = Fig()
    _her_back(F)
    M = monk('tanzan', stride=stride, lift=lift, eyes=eyes, mouth=mouth, arms='none')
    F.parts.extend(M.parts)
    n0 = len(F.parts)
    # her near arm over his shoulder, with the long sleeve hanging
    arm = np.vstack([smooth((-22, -302), (4, -286), (30, -262)), smooth((30, -244), (6, -262), (-16, -282))])
    F.occ(arm)
    F.s(arm, w=2.8)
    F.wash(arm, KIMONO, 0.5)
    hang = np.vstack([smooth((0, -272), (-6, -222), (10, -208), (22, -228), (20, -252))])
    F.occ(hang)
    F.s(hang, w=2.4)
    F.wash(hang, KIMONO, 0.5)
    _hand(F, 30, -254, sc=0.8)
    # her near leg: thigh across his hip, shin hanging in front
    leg = np.vstack([smooth((-58, -190), (-10, -184), (34, -180)), smooth((42, -170), (46, -128), (40, -96)),
                     [(22, -96)], smooth((24, -140), (6, -156), (-58, -162))])
    F.occ(leg)
    F.s(smooth((-58, -190), (-10, -184), (34, -180), (42, -170), (46, -128), (40, -96)), w=3.0)
    F.s(smooth((22, -96), (24, -140), (6, -156), (-40, -162)), w=2.6)
    F.s(seg((22, -96), (40, -96)), w=2.6)
    F.wash(leg, KIMONO, 0.5)
    F.s(poly((20, -92), (44, -92), (44, -86), (20, -86), (20, -92)), w=1.8)
    for p in F.parts[n0:]:
        p['lo'] = 3
    n1 = len(F.parts)
    # his arm hooks back under her knee
    top = smooth((10, -250), (2, -214), (10, -186), (30, -178))
    low = smooth((30, -160), (14, -126), (-6, -128), (-14, -170), (-12, -214), (-4, -246))
    sl = np.vstack([top, low])
    F.occ(sl)
    F.s(top, w=3.0)
    F.s(low, w=3.0)
    F.wash(sl, ROBE, 0.55)
    _hand(F, 30, -170, sc=0.9, grip=True)
    for p in F.parts[n1:]:
        p['lo'] = 4
    return F


# ------------------------------------------------------------------ the ghost of her, on Ekido's back
def ghost_outline():
    """dotted outline of the woman riding on a back (monk frame), for Ekido's burden"""
    pts = [smooth((-26, -300), (-60, -268), (-74, -214), (-64, -176), (-16, -172)),
           smooth((-62, -262), (-92, -226), (-98, -176), (-80, -160), (-62, -170)),
           smooth((-22, -302), (4, -286), (30, -262), (30, -244), (6, -262)),
           smooth((-58, -190), (-10, -184), (34, -180), (42, -170), (46, -128), (40, -96), (22, -96), (24, -140)),
           arc(-36, -342, 25, 28, 0, 360),
           ell(-44, -376, 20, 13, 0, 0)]
    out = []
    for P in pts:
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        for s0 in np.arange(0, d[-1] - 4, 15):
            k = int(np.searchsorted(d, s0))
            k2 = int(np.searchsorted(d, s0 + 7))
            k2 = min(k2, len(P) - 1)
            if k2 > k:
                out.append(P[k:k2 + 1])
            else:
                out.append(np.array([P[k], P[k] + 0.01]))
    return out
