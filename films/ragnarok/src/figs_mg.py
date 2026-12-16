"""People and props for The Last Journey to Maghar. Local coords: feet at y=0, up is -y, facing +x.
Built on the Fig / place machinery of the first Wisdom Tales film (figs.py)."""
import math
import numpy as np
import figs
from figs import Fig, place, _face
from ink2 import seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot, HIC

# palette
SKIN_K = (214, 170, 128)      # Kabir, warm and a touch pale with age
SKINS = [(205, 160, 120), (196, 148, 108), (214, 168, 126), (188, 140, 100)]
CREAM = (228, 214, 184)       # Kabir's rough cotton wrap
SHEET = (196, 208, 222)       # the white sheet: only a pale blue-grey shadow wash
GOLD = (236, 196, 90)
SAFF = (222, 150, 70)
MAROON = (170, 80, 80)
INDIGO = (96, 112, 160)
TEAL = (90, 150, 150)
OLIVE = (150, 156, 96)
ROSE = (210, 120, 130)
EARTH = (160, 130, 95)
OCHRE = (214, 178, 120)
WATER = (120, 160, 185)
GREEN = (120, 150, 110)
NEEM = (110, 150, 90)
MARI = (245, 150, 20)         # marigold
ROSEF = (222, 70, 95)         # rose petals
JASMINE = (250, 246, 226)


# ------------------------------------------------------------------ bodies
def _foot(F, x, lift=0.0, col=SKINS[0]):
    y = -2 - lift
    P = smooth((x - 12, y - 10), (x - 14, y), (x + 4, y + 1), (x + 22, y), (x + 24, y - 4), (x + 8, y - 8), (x - 2, y - 12))
    F.occ(P)
    F.s(P, w=2.2)
    F.wash(P, col, 0.4)


def _hand(F, x, y, col, sc=1.0, grip=False, g='body', lo=0):
    F.occ(ellpoly(x + 6 * sc, y, 11 * sc, 9 * sc), g=g, lo=lo)
    F.s(smooth((x - 4 * sc, y - 7 * sc), (x + 10 * sc, y - 9 * sc), (x + 17 * sc, y - 2 * sc), (x + 14 * sc, y + 7 * sc),
               (x - 2 * sc, y + 8 * sc)), w=2.2, g=g, lo=lo)
    F.s(arc(x + 8 * sc, y - 4 * sc, 5 * sc, 4 * sc, 200, 330), w=1.6, g=g, lo=lo)
    if not grip:
        F.s(seg((x + 6 * sc, y + 2 * sc), (x + 14 * sc, y + 2 * sc)), w=1.2, a=0.7, g=g, lo=lo)
    F.wash(ellpoly(x + 6 * sc, y, 10 * sc, 8 * sc), col, 0.45, g=g, lo=lo)


ARM_HANDS = {'side': (34, -130), 'chest': (34, -214), 'reach': (120, -172), 'stick': (66, -176), 'sheet': (44, -158),
             'raise': (70, -290), 'cup': (66, -170), 'namaste': (52, -210), 'lift': (84, -160), 'hold': (60, -150),
             'down': (80, -110)}


def _arm(F, pose, col, skin, lo=3, sleeve_w=17, bare=False):
    """near arm: shoulder at (10, -246), elbow found from the hand. A narrow cotton sleeve to the wrist."""
    if pose is None:
        return
    hx, hy = ARM_HANDS[pose]
    sx, sy = 12, -246
    # elbow: drop below the shoulder-hand line
    L1, L2 = 78.0, 74.0
    dx, dy = hx - sx, hy - sy
    d = max(1.0, math.hypot(dx, dy))
    d2 = min(d, L1 + L2 - 1)
    a = math.atan2(dy, dx)
    c = (L1 * L1 + d2 * d2 - L2 * L2) / (2 * L1 * d2)
    b = math.acos(max(-1, min(1, c)))
    bend = b if pose not in ('raise', 'sword_up') else -b
    ex, ey = sx + L1 * math.cos(a + bend), sy + L1 * math.sin(a + bend)
    # every arm bends with the elbow BELOW the shoulder-hand line, as a real arm hangs: an elbow lifted to shoulder
    # height with the forearm dropping square from it reads as a robot (Jaspreet, Dec 4: "right angle is not good").
    # 'reach' is a soft offering arm, hand at chest height, elbow open (about 120 degrees).
    if pose in ('raise', 'sword_up'):
        ex, ey = sx + L1 * math.cos(a + b), sy + L1 * math.sin(a + b)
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
    F.occ(sl, lo=lo)
    F.s(up, w=2.6, lo=lo)
    F.s(lo_, w=2.6, lo=lo)
    F.s(seg(h3, h4), w=1.8, lo=lo)
    F.wash(sl, skin if bare else col, 0.45 if bare else 0.5, lo=lo)
    _hand(F, hx + 2, hy, skin, grip=pose in ('stick', 'sheet', 'hold'), lo=lo)


def _beard(F, cx, cy, rx, ry, kind, lo=2):
    g = 'head'
    if kind == 'white':
        P = smooth((cx + rx * 0.2, cy + ry * 0.55), (cx + rx * 0.62, cy + ry * 0.78), (cx + rx * 1.02, cy + ry * 0.62),
                   (cx + rx * 1.06, cy + ry * 1.3), (cx + rx * 0.82, cy + ry * 2.15), (cx + rx * 0.5, cy + ry * 2.6),
                   (cx + rx * 0.26, cy + ry * 1.9), (cx - rx * 0.1, cy + ry * 1.2), (cx - rx * 0.2, cy + ry * 0.6))
        F.occ(P, g=g, lo=lo)
        F.s(P, w=2.4, g=g, lo=lo)
        for k in range(4):
            x0 = cx + rx * (0.15 + 0.2 * k)
            F.s(smooth((x0, cy + ry * 1.0), (x0 + 3, cy + ry * 1.6), (x0 + 1, cy + ry * (2.0 + 0.1 * (k % 2)))), w=1.3, a=0.55, g=g, lo=lo)
        F.wash(P, (214, 220, 228), 0.35, g=g, lo=lo)
        # moustache
        F.s(smooth((cx + rx * 0.7, cy + ry * 0.4), (cx + rx * 1.0, cy + ry * 0.46), (cx + rx * 1.12, cy + ry * 0.58)), w=2.2, g=g, lo=lo)
    elif kind == 'short':
        P = smooth((cx + rx * 0.1, cy + ry * 0.5), (cx + rx * 0.6, cy + ry * 0.8), (cx + rx * 1.02, cy + ry * 0.66),
                   (cx + rx * 1.0, cy + ry * 1.05), (cx + rx * 0.66, cy + ry * 1.32), (cx + rx * 0.2, cy + ry * 1.1),
                   (cx - rx * 0.16, cy + ry * 0.6))
        F.occ(P, g=g, lo=lo)
        F.s(P, w=2.2, g=g, lo=lo)
        F.wash(P, (150, 150, 156), 0.4, g=g, lo=lo)
    elif kind == 'grey':
        P = smooth((cx + rx * 0.1, cy + ry * 0.5), (cx + rx * 0.6, cy + ry * 0.8), (cx + rx * 1.02, cy + ry * 0.66),
                   (cx + rx * 1.0, cy + ry * 1.2), (cx + rx * 0.66, cy + ry * 1.6), (cx + rx * 0.2, cy + ry * 1.3),
                   (cx - rx * 0.16, cy + ry * 0.6))
        F.occ(P, g=g, lo=lo)
        F.s(P, w=2.2, g=g, lo=lo)
        F.wash(P, (200, 204, 210), 0.4, g=g, lo=lo)


def _headwear(F, cx, cy, rx, ry, kind, col, lo=2):
    g = 'head'
    if kind == 'kcap':         # Kabir's cap: a soft, slightly tall rounded cap with a band
        P = np.vstack([smooth((cx - rx * 0.9, cy - ry * 0.42), (cx - rx * 0.86, cy - ry * 0.95), (cx - rx * 0.3, cy - ry * 1.32),
                              (cx + rx * 0.4, cy - ry * 1.3), (cx + rx * 0.92, cy - ry * 0.9), (cx + rx * 0.94, cy - ry * 0.42)),
                       smooth((cx + rx * 0.94, cy - ry * 0.42), (cx, cy - ry * 0.3), (cx - rx * 0.9, cy - ry * 0.42))])
        F.occ(P, g=g, lo=lo)
        F.s(P, w=2.4, g=g, lo=lo)
        F.s(smooth((cx - rx * 0.88, cy - ry * 0.58), (cx, cy - ry * 0.48), (cx + rx * 0.93, cy - ry * 0.56)), w=1.8, g=g, lo=lo)
        F.wash(P, (222, 200, 150), 0.6, g=g, lo=lo)
    if kind == 'cap':          # small plain round cap (topi)
        P = np.vstack([arc(cx + 2, cy - ry * 0.52, rx * 0.86, ry * 0.5, 180, 360, 24),
                       smooth((cx + rx * 0.88, cy - ry * 0.5), (cx, cy - ry * 0.4), (cx - rx * 0.84, cy - ry * 0.52))])
        F.occ(P, g=g, lo=lo)
        F.s(P, w=2.4, g=g, lo=lo)
        F.wash(P, col, 0.5, g=g, lo=lo)
        F.s(smooth((cx - rx * 0.84, cy - ry * 0.52), (cx, cy - ry * 0.44), (cx + rx * 0.88, cy - ry * 0.5)), w=1.6, g=g, lo=lo)
        if True:
            for k in range(3):
                F.s(arc(cx + 2, cy - ry * 0.52, rx * (0.3 + 0.18 * k), ry * 0.18, 200, 340, 10), w=1.2, a=0.5, g=g, lo=lo)
    elif kind == 'turban':
        P = smooth((cx - rx * 0.95, cy - ry * 0.2), (cx - rx * 1.05, cy - ry * 0.8), (cx - rx * 0.4, cy - ry * 1.25),
                   (cx + rx * 0.5, cy - ry * 1.22), (cx + rx * 1.05, cy - ry * 0.8), (cx + rx * 0.98, cy - ry * 0.4),
                   (cx + rx * 0.1, cy - ry * 0.42), (cx - rx * 0.95, cy - ry * 0.2))
        F.occ(P, g=g, lo=lo)
        F.s(P, w=2.4, g=g, lo=lo)
        for k in range(3):
            F.s(smooth((cx - rx * 0.9, cy - ry * (0.35 + 0.25 * k)), (cx, cy - ry * (0.55 + 0.25 * k)),
                       (cx + rx * 0.95, cy - ry * (0.5 + 0.22 * k))), w=1.3, a=0.6, g=g, lo=lo)
        F.wash(P, col, 0.55, g=g, lo=lo)
    elif kind == 'veil':       # dupatta over the head and down the back
        P = smooth((cx + rx * 0.62, cy - ry * 0.95), (cx - rx * 0.2, cy - ry * 1.22), (cx - rx * 1.12, cy - ry * 0.6),
                   (cx - rx * 1.3, cy + ry * 0.6), (cx - rx * 1.5, cy + ry * 2.6), (cx - rx * 0.6, cy + ry * 2.9),
                   (cx - rx * 0.66, cy + ry * 0.9), (cx - rx * 0.2, cy - ry * 0.2), (cx + rx * 0.4, cy - ry * 0.7),
                   (cx + rx * 0.62, cy - ry * 0.95))
        F.occ(P, g=g, lo=lo)
        F.s(P, w=2.4, g=g, lo=lo)
        F.wash(P, col, 0.55, g=g, lo=lo)
    elif kind == 'hair':
        P = smooth((cx + rx * 0.62, cy - ry * 0.9), (cx - rx * 0.1, cy - ry * 1.12), (cx - rx * 0.96, cy - ry * 0.5),
                   (cx - rx * 0.9, cy + ry * 0.2), (cx - rx * 0.5, cy - ry * 0.1), (cx + rx * 0.2, cy - ry * 0.6),
                   (cx + rx * 0.62, cy - ry * 0.9))
        F.occ(P, g=g, lo=lo)
        F.s(P, w=2.2, g=g, lo=lo)
        F.ink(P, g=g, lo=lo, a=0.55)


def person(dress='wrap', col=CREAM, col2=None, head='cap', hcol=CREAM, beard=None, skin=None, stride=0.0,
           lift=(0.0, 0.0), arm='side', eyes='open', mouth='flat', brow='soft', stick=False, sheet=False, who='tanzan',
           h=1.0, girth=1.0, far_arm=None):
    """an Indian villager or Kabir, side view facing +x. dress: wrap | dhoti | kurta | sari"""
    skin = skin or SKINS[0]
    F = Fig()
    st = stride
    gx = girth
    hem_y = -70 if dress in ('wrap', 'sari') else (-96 if dress == 'kurta' else -150)
    if dress == 'sari':
        hem_y = -10
    hb, hf = -40 * gx - 8 * st, 44 * gx + 10 * st
    # far arm first (behind the body)
    if far_arm:
        n0 = len(F.parts)
        _arm(F, far_arm, col, skin, lo=-1)
        for p in F.parts[n0:]:
            p['P'] = p['P'] + np.array([-14, 4])
            if p['k'] == 'w':
                p['a'] *= 0.8
    # legs and feet
    xb, xf = -8 - 20 * st, 14 + 20 * st
    _foot(F, xb, lift[0], skin)
    _foot(F, xf, lift[1], skin)
    if dress == 'sari':
        pass
    else:
        legcol = col2 if (dress == 'kurta' and col2) else (col2 or col)
        lt = hem_y + 6
        for (x, l) in ((xb, lift[0]), (xf, lift[1])):
            if dress == 'kurta':        # pyjama legs
                P = np.array([(x - 10, -10 - l), (x + 12, -10 - l), (x + 14 * gx, lt), (x - 14 * gx, lt)])
                F.occ(P)
                F.s(seg((x - 10, -10 - l), (x - 14 * gx, lt)), w=2.2)
                F.s(seg((x + 12, -10 - l), (x + 14 * gx, lt)), w=2.2)
                F.wash(P, legcol, 0.4)
            elif dress == 'dhoti':
                P = np.array([(x - 12, -26 - l), (x + 12, -26 - l), (x + 22 * gx, lt), (x - 20 * gx, lt)])
                F.occ(P)
                F.s(smooth((x - 12, -26 - l), (x - 18 * gx, (lt - 26) / 2), (x - 20 * gx, lt)), w=2.2)
                F.s(smooth((x + 12, -26 - l), (x + 20 * gx, (lt - 26) / 2), (x + 22 * gx, lt)), w=2.2)
                F.s(smooth((x - 12, -26 - l), (x, -22 - l), (x + 12, -26 - l)), w=2.0)
                F.s(seg((x + 2, -30 - l), (x + 4, lt + 20)), w=1.2, a=0.5)
                F.wash(P, legcol, 0.45)
                F.s(seg((x - 6, -4 - l), (x - 7, -26 - l)), w=2.0)
                F.s(seg((x + 6, -4 - l), (x + 7, -26 - l)), w=2.0)
            else:                       # shins under a wrap
                F.s(seg((x - 6, -4 - l), (x - 8, lt)), w=2.2)
                F.s(seg((x + 6, -4 - l), (x + 8, lt)), w=2.2)
                F.wash(np.array([(x - 6, -4 - l), (x + 6, -4 - l), (x + 8, lt), (x - 8, lt)]), skin, 0.4)
    # garment
    back = smooth((-4, -252), (-26 * gx, -206), (-32 * gx, -130), (hb, hem_y))
    front = smooth((28, -248), (38 * gx, -200), (42 * gx, -130), (hf, hem_y))
    hem = smooth((hb, hem_y), ((hb + hf) / 2, hem_y + 6), (hf, hem_y))
    body = np.vstack([back, hem, front[::-1], [(14, -262)]])
    F.occ(body)
    F.s(back, w=3.2)
    F.s(front, w=3.2)
    F.s(hem, w=2.8)
    F.s(smooth((-4, -150), (-8, -110), (-12 - 4 * st, hem_y + 8)), w=1.4, a=0.6)
    F.s(smooth((18, -150), (22, -110), (24 + 5 * st, hem_y + 8)), w=1.4, a=0.6)
    F.wash(np.vstack([back, hem, front[::-1]]), col, 0.5)
    if dress == 'kurta':
        F.s(seg((26, -244), (30, -196)), w=1.6, a=0.8)       # placket
        for k in range(3):
            F.s(ell(31, -236 + 14 * k, 2.2, 2.2), w=1.4)
    if dress == 'wrap':        # a loose fold across the chest
        F.s(smooth((-10, -246), (14, -206), (40, -170)), w=1.8, a=0.8)
    if dress == 'dhoti':       # shoulder cloth (angavastram)
        k1 = smooth((-12, -252), (8, -214), (30, -176), (40, -150))
        k2 = smooth((4, -258), (26, -222), (40, -190), (46, -160))
        kp = np.vstack([k1, k2[::-1]])
        F.occ(kp, lo=1)
        F.s(k1, w=2.4, lo=1)
        F.s(k2, w=2.4, lo=1)
        F.wash(kp, col2 or SAFF, 0.55, lo=1)
    if dress == 'sari':        # pleats and a pallu edge
        for k in range(4):
            x = 6 + k * 8
            F.s(seg((x, -120), (x + 4 + st * 3, -16)), w=1.3, a=0.6)
        F.s(smooth((-20, -250), (10, -210), (40, -168)), w=2.2)
        F.s(smooth((-14, -246), (14, -204), (42, -160)), w=1.4, a=0.7)
    # sheet under the arm
    n_arm = len(F.parts)
    if sheet:
        P = np.array([(2, -184), (64, -190), (68, -150), (6, -144)])
        F.occ(P, lo=2)
        F.s(np.vstack([P, P[:1]]), w=2.4, lo=2)
        F.s(seg((6, -170), (66, -174)), w=1.2, a=0.6, lo=2)
        F.s(seg((6, -158), (67, -162)), w=1.2, a=0.6, lo=2)
        F.wash(P, HIC, 1.0, lo=2)
        F.wash(np.array([(6, -158), (67, -162), (68, -150), (6, -144)]), SHEET, 0.35, lo=2)
    # near arm
    _arm(F, arm, col, skin, lo=3)
    if stick:
        hx, hy = ARM_HANDS[arm]
        sx = hx + 10
        F.s(smooth((sx - 2, hy - 54), (sx + 2, hy - 20), (sx + 10, -2)), w=3.0, lo=4)
        F.s(arc(sx - 4, hy - 56, 8, 6, 180, 360), w=2.6, lo=4)
    # neck and head
    n0 = len(F.parts)
    F.s(seg((4, -268), (4, -252)), w=2.2, g='head')
    F.s(seg((24, -270), (26, -254)), w=2.2, g='head')
    figs.SKIN = skin
    hx, hy, rx, ry = 10, -298, 29, 33
    _face(F, hx, hy, rx, ry, who, eyes, mouth, brow)
    figs.SKIN = (240, 206, 170)
    if beard:
        _beard(F, hx, hy, rx, ry, beard)
    if head:
        _headwear(F, hx, hy, rx, ry, head, hcol)
    for p in F.parts[n0:]:
        p['lo'] = max(p['lo'], 2)
    if h != 1.0:
        for p in F.parts:
            p['P'] = p['P'] * np.array([1.0, h])
    return F


def kabir(stride=0.0, lift=(0.0, 0.0), arm='stick', eyes='open', mouth='smile', brow='soft', stick=True, sheet=False,
          far_arm=None):
    return person('wrap', CREAM, None, 'kcap', CREAM, 'white', SKIN_K, stride, lift, arm, eyes, mouth, brow, stick, sheet,
                  who='ekido', girth=0.92, far_arm=far_arm)


# crowd presets: (dress, col, col2, head, hcol, beard, skin index)
HINDU = [('dhoti', (236, 228, 210), SAFF, 'turban', (232, 170, 80), 'grey', 1),
         ('sari', (220, 120, 110), None, 'veil', (220, 120, 110), None, 0),
         ('dhoti', (236, 228, 210), MAROON, 'hair', None, 'short', 3),
         ('sari', (230, 180, 90), None, 'veil', (230, 180, 90), None, 2),
         ('dhoti', (236, 228, 210), (200, 150, 90), 'hair', None, None, 1)]
MUSLIM = [('kurta', (226, 230, 222), (210, 214, 206), 'cap', (240, 240, 236), 'grey', 2),
          ('kurta', (120, 160, 150), (226, 230, 222), 'veil', (120, 160, 150), None, 0),
          ('kurta', (150, 150, 190), (226, 230, 222), 'cap', (240, 240, 236), 'short', 3),
          ('kurta', (196, 160, 200), (226, 230, 222), 'veil', (196, 160, 200), None, 1),
          ('kurta', (200, 196, 170), (226, 230, 222), 'cap', (220, 220, 200), None, 2)]


def villager(group, i, **kw):
    d, c, c2, hd, hc, bd, sk_ = (HINDU if group == 'h' else MUSLIM)[i % 5]
    kw.setdefault('who', 'tanzan' if i % 2 == 0 else 'ekido')
    return person(d, c, c2, hd, hc, bd, SKINS[sk_], **kw)


# ------------------------------------------------------------------ props
def neem(sk, x, y, h=420, a=1.0, wash=0.55):
    s = h / 420
    tr1 = smooth((x - 18 * s, y), (x - 12 * s, y - 120 * s), (x - 22 * s, y - 230 * s), (x - 40 * s, y - 300 * s))
    tr2 = smooth((x + 18 * s, y), (x + 14 * s, y - 120 * s), (x + 22 * s, y - 220 * s), (x + 50 * s, y - 300 * s))
    sk.occ(np.vstack([tr1, tr2[::-1]]))
    sk.add(tr1, w=3.0, a=a)
    sk.add(tr2, w=3.0, a=a)
    sk.add(smooth((x - 4 * s, y - 40 * s), (x, y - 140 * s)), w=1.4, a=0.5 * a)
    sk.wash(np.vstack([tr1, tr2[::-1]]), EARTH, 0.45)
    sk.add(smooth((x - 20 * s, y - 230 * s), (x - 90 * s, y - 290 * s), (x - 140 * s, y - 300 * s)), w=2.4, a=a)
    sk.add(smooth((x + 20 * s, y - 220 * s), (x + 100 * s, y - 270 * s), (x + 160 * s, y - 280 * s)), w=2.4, a=a)
    rng = np.random.default_rng(int(x) % 997)
    blobs = [(-140, -330, 110, 70), (10, -390, 150, 90), (150, -320, 120, 70), (-60, -430, 110, 60), (90, -440, 100, 56)]
    for (bx, by, rx, ry) in blobs:
        cx, cy = x + bx * s, y + by * s
        n = 11
        P = []
        for k in range(n + 1):
            t = 2 * math.pi * k / n
            r = 1 + 0.12 * math.sin(3 * t + rng.uniform(0, 6))
            P.append((cx + rx * s * r * math.cos(t), cy + ry * s * r * math.sin(t)))
        P = smooth(*P)
        sk.occ(P)
        sk.add(P, w=2.2, a=a)
        sk.wash(P, NEEM, wash)
        for k in range(6):       # small leaf ticks
            px, py = cx + rng.uniform(-0.6, 0.6) * rx * s, cy + rng.uniform(-0.5, 0.5) * ry * s
            sk.add(arc(px, py, 7 * s, 4 * s, 200, 340, 8), w=1.2, a=0.55 * a, dur=0.03, adv=0.3)


def hut(sk, x, y, w=300, h=170, a=1.0, door=True):
    """low mud hut with a thatched roof; returns door centre"""
    s = 1.0
    wall = np.array([(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 6, y - h), (x - w / 2 + 6, y - h)])
    sk.occ(wall)
    sk.add(np.vstack([wall, wall[:1]]), w=2.6, a=a)
    sk.wash(wall, (210, 170, 120), 0.5)
    roof = smooth((x - w / 2 - 40, y - h + 10), (x - w / 4, y - h - 60), (x, y - h - 96), (x + w / 4, y - h - 60),
                  (x + w / 2 + 40, y - h + 10))
    rp = np.vstack([roof, [(x + w / 2 + 40, y - h + 10), (x - w / 2 - 40, y - h + 10)]])
    sk.occ(rp)
    sk.add(roof, w=2.8, a=a)
    sk.add(seg((x - w / 2 - 40, y - h + 10), (x + w / 2 + 40, y - h + 10)), w=2.4, a=a)
    for k in range(13):
        xx = x - w / 2 - 20 + k * (w + 40) / 12
        top = np.interp(xx, roof[:, 0], roof[:, 1])
        sk.add(seg((xx, top + 6), (xx + 6, y - h + 8)), w=1.2, a=0.55 * a, dur=0.03, adv=0.3)
    sk.wash(rp, (200, 170, 100), 0.55)
    dc = (x + w * 0.14, y - 60)
    if door:
        D = np.array([(x + w * 0.14 - 36, y), (x + w * 0.14 - 36, y - 118), (x + w * 0.14 + 36, y - 118), (x + w * 0.14 + 36, y)])
        sk.add(D[[0, 1, 2, 3]], w=2.4, a=a)
        sk.wash(D, (90, 70, 60), 0.55)
    # a little window
    sk.add(np.vstack([np.array([(x - w * 0.3, y - 100), (x - w * 0.18, y - 100), (x - w * 0.18, y - 70), (x - w * 0.3, y - 70)]),
                      [(x - w * 0.3, y - 100)]]), w=2.0, a=a)
    return dc


def donkey(sk, x, y, s=1.0, f=1, a=1.0, head_down=True):
    """a small friendly donkey, grazing"""
    X = lambda px: x + f * px * s
    Y = lambda py: y + py * s
    body = smooth((X(-70), Y(-70)), (X(-40), Y(-96)), (X(30), Y(-98)), (X(64), Y(-80)), (X(70), Y(-56)),
                  (X(40), Y(-44)), (X(-40), Y(-44)), (X(-74), Y(-56)), (X(-70), Y(-70)))
    sk.occ(body)
    sk.add(body, w=2.4, a=a)
    sk.wash(body, (170, 165, 160), 0.5)
    for lx in (-56, -36, 34, 52):
        sk.add(seg((X(lx), Y(-48)), (X(lx + 2), Y(0))), w=2.4, a=a)
        sk.add(seg((X(lx + 10), Y(-48)), (X(lx + 10), Y(0))), w=2.0, a=a)
        sk.add(seg((X(lx - 1), Y(0)), (X(lx + 11), Y(0))), w=2.6, a=a)
    if head_down:
        neck = smooth((X(56), Y(-90)), (X(84), Y(-70)), (X(102), Y(-30)), (X(108), Y(-10)))
        head = smooth((X(96), Y(-40)), (X(122), Y(-30)), (X(130), Y(-6)), (X(112), Y(0)), (X(98), Y(-10)), (X(92), Y(-30)))
    else:
        neck = smooth((X(56), Y(-90)), (X(80), Y(-110)), (X(96), Y(-130)))
        head = smooth((X(86), Y(-140)), (X(126), Y(-120)), (X(134), Y(-100)), (X(114), Y(-94)), (X(92), Y(-110)))
    sk.add(neck, w=2.4, a=a)
    sk.add(neck + np.array([f * 18 * s, 6 * s]), w=2.2, a=a)
    sk.occ(head)
    sk.add(head, w=2.4, a=a)
    sk.wash(head, (170, 165, 160), 0.5)
    ex, ey = (X(108), Y(-28)) if head_down else (X(108), Y(-120))
    sk.add(ell(ex, ey, 2.6 * s, 2.6 * s), w=2.6, a=a)
    ear0 = (X(96), Y(-38)) if head_down else (X(92), Y(-136))
    sk.add(smooth(ear0, (ear0[0] - f * 10 * s, ear0[1] - 30 * s), (ear0[0] + f * 4 * s, ear0[1] - 8 * s)), w=2.2, a=a)
    sk.add(smooth((X(-70), Y(-70)), (X(-84), Y(-50)), (X(-82), Y(-26))), w=2.0, a=a)       # tail
    sk.add(smooth((X(40), Y(-96)), (X(46), Y(-98)), (X(70), Y(-88))), w=1.6, a=0.6 * a)     # mane


def loom(sk, x, y, s=1.0, a=1.0, cloth=1.0, marigold=True):
    """a simple pit-loom frame seen from the side-front: posts, beam, warp threads, white cloth growing at the near beam"""
    X = lambda px: x + px * s
    Y = lambda py: y + py * s
    for px in (-170, 170):
        sk.add(seg((X(px), Y(0)), (X(px), Y(-260))), w=3.0, a=a)
    sk.add(seg((X(-190), Y(-260)), (X(190), Y(-260))), w=3.2, a=a)
    sk.add(seg((X(-170), Y(-210)), (X(170), Y(-210))), w=2.4, a=a)       # reed bar
    sk.wash(np.array([(X(-176), Y(-266)), (X(176), Y(-266)), (X(176), Y(-254)), (X(-176), Y(-254))]), EARTH, 0.5)
    for k in range(17):
        xx = -150 + k * 300 / 16
        sk.add(seg((X(xx), Y(-256)), (X(xx), Y(-110))), w=1.1, a=0.45 * a, dur=0.03, adv=0.25)
    # cloth roll on the front beam
    top = -110 - 60 * cloth
    C = np.array([(X(-150), Y(top)), (X(150), Y(top)), (X(156), Y(-96)), (X(-156), Y(-96))])
    sk.occ(C)
    sk.add(np.vstack([C, C[:1]]), w=2.2, a=a)
    sk.wash(C[[0, 1, 2]], SHEET, 0.18)
    sk.add(seg((X(-180), Y(-90)), (X(180), Y(-90))), w=3.2, a=a)
    if marigold:
        mx, my = X(-170), Y(-226)
        for k in range(8):
            t = 2 * math.pi * k / 8
            sk.add(ell(mx + 8 * s * math.cos(t), my + 8 * s * math.sin(t), 5 * s, 5 * s), w=1.3, dur=0.03, adv=0.3)
        sk.wash(ellpoly(mx, my, 14 * s, 14 * s), MARI, 0.85)


def marigold(sk, x, y, s=1.0, a=1.0):
    n = 14
    P = []
    for k in range(n * 2 + 1):
        t = math.pi * k / n
        r = 15 if k % 2 == 0 else 11.5
        P.append((x + r * s * math.cos(t), y + r * 0.82 * s * math.sin(t)))
    P = smooth(*P)
    sk.occ(P)
    sk.add(P, w=1.4, a=0.8 * a, dur=0.08, adv=0.5)
    sk.add(arc(x, y, 7 * s, 6 * s, 0, 360, 14), w=1.1, a=0.6 * a, dur=0.04, adv=0.3)
    sk.wash(P, MARI, 0.9)
    sk.wash(ellpoly(x, y, 6 * s, 5 * s), (220, 110, 10), 0.6)


def rose(sk, x, y, s=1.0, a=1.0):
    P = ellpoly(x, y, 13 * s, 11 * s, 24)
    sk.occ(P)
    sk.add(arc(x, y, 13 * s, 11 * s, 0, 360, 20), w=1.4, a=0.8 * a, dur=0.06, adv=0.4)
    t = np.linspace(0, 3.2 * math.pi, 30)
    rr = (1 - t / (3.6 * math.pi)) * 9 * s
    sk.add(np.stack([x + rr * np.cos(t), y + 0.85 * rr * np.sin(t)], 1), w=1.1, a=0.7 * a, dur=0.05, adv=0.3)
    sk.wash(P, ROSEF, 0.85)


def jasmine(sk, x, y, s=1.0, a=1.0, rot0=0.0):
    P = []
    for k in range(11):
        t = rot0 + math.pi * k / 5
        r = 12 if k % 2 == 0 else 4.5
        P.append((x + r * s * math.cos(t), y + r * s * math.sin(t)))
    P = smooth(*P)
    sk.occ(P)
    sk.add(P, w=1.2, a=0.75 * a, dur=0.06, adv=0.4)
    sk.wash(P, (244, 236, 200), 0.75)
    sk.wash(ellpoly(x, y, 2.6 * s, 2.6 * s), (220, 200, 90), 0.9)


def flower_heap(sk, cx, cy, rx, ry, rows=5, seed=5, s=1.0, a=1.0, t_each=None):
    """a mixed heap of marigold, rose and jasmine, drawn back row to front row; each row is its own layer so
    flowers in front cover the ones behind (washes never pile into mud). Returns the number of flowers."""
    rng = np.random.default_rng(seed)
    base = sk.layer
    n = 0
    for r in range(rows):
        fr = r / max(1, rows - 1)                 # 0 = top/back row, 1 = front row
        y = cy - ry * (1 - fr)
        half = rx * math.sqrt(max(0.05, 1 - (1 - fr) ** 2 * 0.85)) * (0.35 + 0.65 * fr) / 0.95
        step = 26 * s
        m = max(1, int(2 * half / step))
        sk.layer = base + r
        xs = np.linspace(cx - half, cx + half, m + 1) if m > 0 else [cx]
        for i, x in enumerate(xs):
            k = (i + r + rng.integers(0, 3)) % 3
            xx, yy = x + rng.uniform(-4, 4) * s, y + rng.uniform(-4, 4) * s
            sc = s * rng.uniform(0.9, 1.1)
            if k == 2:
                jasmine(sk, xx, yy, sc, a=a, rot0=rng.uniform(0, 1.2))
            elif k == 1:
                rose(sk, xx, yy, sc, a=a)
            else:
                marigold(sk, xx, yy, sc, a=a)
            n += 1
    sk.layer = base
    return n


def cot(sk, x, y, w=420, a=1.0):
    """a low charpai, seen from the side"""
    sk.add(seg((x - w / 2, y - 60), (x + w / 2, y - 60)), w=3.0, a=a)
    sk.add(seg((x - w / 2, y - 48), (x + w / 2, y - 48)), w=2.4, a=a)
    for px in (x - w / 2 + 12, x + w / 2 - 12):
        sk.add(seg((px, y - 60), (px, y)), w=3.0, a=a)
    for k in range(14):
        xx = x - w / 2 + 16 + k * (w - 32) / 13
        sk.add(seg((xx, y - 60), (xx + 10, y - 48)), w=1.1, a=0.5, dur=0.03, adv=0.3)
    sk.wash(np.array([(x - w / 2, y - 62), (x + w / 2, y - 62), (x + w / 2, y - 46), (x - w / 2, y - 46)]), EARTH, 0.45)


def spire(sk, x, y, h=260, w=90, col=GOLD, a=1.0, wa=0.45, flag=True):
    """a north-Indian temple spire (shikhara) on a small base"""
    base = np.array([(x - w * 0.7, y), (x + w * 0.7, y), (x + w * 0.7, y - h * 0.18), (x - w * 0.7, y - h * 0.18)])
    sk.add(np.vstack([base, base[:1]]), w=2.2, a=a)
    top = y - h
    L = smooth((x - w * 0.55, y - h * 0.18), (x - w * 0.6, y - h * 0.5), (x - w * 0.35, y - h * 0.86), (x, top))
    R = smooth((x, top), (x + w * 0.35, y - h * 0.86), (x + w * 0.6, y - h * 0.5), (x + w * 0.55, y - h * 0.18))
    P = np.vstack([L, R])
    sk.occ(np.vstack([P, base[[1, 0]]]))
    sk.add(P, w=2.4, a=a)
    for k in range(1, 5):
        yy = y - h * (0.18 + 0.15 * k)
        xl = np.interp(yy, L[::-1, 1], L[::-1, 0])
        xr = np.interp(yy, R[:, 1], R[:, 0])
        sk.add(seg((xl + 2, yy), (xr - 2, yy)), w=1.2, a=0.55 * a, dur=0.04, adv=0.3)
    sk.add(ell(x, top - 8, 9 * w / 90, 6 * w / 90), w=1.8, a=a)
    if flag:
        sk.add(seg((x, top - 14), (x, top - 50)), w=1.6, a=a)
        fl = np.array([(x, top - 50), (x + 30 * w / 90, top - 42), (x, top - 34)])
        sk.add(np.vstack([fl, fl[:1]]), w=1.6, a=a)
        sk.wash(fl, SAFF, 0.8)
    sk.wash(np.vstack([P, base[[1, 0]]]), col, wa)


def dome_tomb(sk, x, y, w=200, h=220, a=1.0, wa=0.35):
    """a small white domed tomb (mazar) with an arched door"""
    hw = w / 2
    box = np.array([(x - hw, y), (x + hw, y), (x + hw, y - h * 0.5), (x - hw, y - h * 0.5)])
    dome = np.vstack([smooth((x - hw * 0.8, y - h * 0.5), (x - hw * 0.86, y - h * 0.72), (x - hw * 0.4, y - h * 0.94),
                             (x, y - h), (x + hw * 0.4, y - h * 0.94), (x + hw * 0.86, y - h * 0.72), (x + hw * 0.8, y - h * 0.5))])
    sk.occ(np.vstack([box, dome[::-1]]))
    sk.add(np.vstack([box, box[:1]]), w=2.4, a=a)
    sk.add(dome, w=2.4, a=a)
    sk.add(seg((x, y - h), (x, y - h - 30)), w=1.8, a=a)
    sk.add(arc(x, y - h - 36, 6, 6, 0, 360, 12), w=1.6, a=a)
    door = np.vstack([seg((x - 26, y), (x - 26, y - h * 0.3)), arc(x, y - h * 0.3, 26, 26, 180, 360, 14), seg((x + 26, y - h * 0.3), (x + 26, y))])
    sk.add(door, w=2.2, a=a)
    sk.wash(np.vstack([door, door[:1]]), (110, 120, 110), 0.5)
    sk.wash(np.vstack([box, dome[::-1]]), (226, 230, 220), wa)
    for dx in (-hw, hw):
        sk.add(seg((x + dx, y - h * 0.5), (x + dx, y - h * 0.62)), w=1.8, a=a)
        sk.add(ell(x + dx, y - h * 0.65, 6, 6), w=1.6, a=a)
