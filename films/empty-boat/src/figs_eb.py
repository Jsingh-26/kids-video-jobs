"""People and props for The Empty Boat (Wisdom Tales): the old boatman (indigo jacket and trousers, wide cone straw
hat, short white beard), the boy (pale straw tunic, a small top-knot), the boats and the oil jars.
Figures: local coords, feet at y=0, up is -y, facing +x, built on figs_mg.person() (arms always bend elbow-down,
Jaspreet's Dec 4 rule). Boats and jars: item lists in world coordinates, so a boat and everything in it can rock
together about one pivot."""
import math
import numpy as np
from figs_mg import person, ARM_HANDS
from ink2 import seg, arc, ell, ellpoly, smooth, rot

INDIGO = (52, 80, 122)
MISTC = (201, 214, 220)
WOOD = (155, 107, 67)
GREYB = (163, 154, 140)
AMBER = (217, 164, 65)
APRICOT = (242, 178, 122)
STRAW = (230, 210, 154)
HATC = (226, 208, 160)
SKIN_O = (204, 160, 120)
SKIN_B = (214, 172, 130)

ARM_HANDS.update({
    'oar': (-22, -150),        # both hands on the long oar at waist height, behind the hip (sculling at the stern)
    'shout': (104, -196),      # forearm out in front, hand at chest height, elbow soft and down
    'gunwale': (70, -112),     # crouched, one hand down on the side of the boat
    'knee': (40, -120),        # seated, a hand resting on the knee
    'steady': (112, -140),     # reaching across, hand flat at hip height
    'paddle': (52, -150),      # the boy's hands on the short paddle across his knees
})


def _cone_hat(F, tip=-352, lo=6):
    P = np.array([(-40, -298), (10, tip), (62, -298), (10, -290)], float)
    F.occ(P, g='head', lo=lo)
    F.s(smooth((-40, -298), (10, tip), (62, -298)), w=2.4, g='head', lo=lo)
    F.s(smooth((-40, -298), (10, -291), (62, -298)), w=2.0, g='head', lo=lo)
    F.wash(P, HATC, 0.75, g='head', lo=lo)
    F.s(seg((10, tip + 6), (10, -300)), w=1.0, a=0.35, g='head', lo=lo + 1)


def boatman(arm='oar', far_arm=None, eyes='open', mouth='flat', brow='soft', hat=True, stride=0.0, lift=(0.0, 0.0)):
    """the old boatman, standing, facing +x: indigo jacket and loose trousers, cone straw hat, short white beard"""
    F = person(dress='kurta', col=INDIGO, col2=INDIGO, head=None, hcol=INDIGO, beard='white', skin=SKIN_O, stride=stride,
               lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow=brow, who='tanzan', girth=0.92, h=0.96,
               far_arm=far_arm or ('oar' if arm == 'oar' else None))
    if hat:
        _cone_hat(F)
    return F


def boy(arm='paddle', eyes='open', mouth='flat', brow='soft', look=None):
    """the boy, about twelve: pale straw tunic, bare head with a small top-knot. Drawn standing; in his boat the hull
    hides everything below the waist, so he reads as sitting low"""
    F = person(dress='kurta', col=STRAW, col2=STRAW, head=None, hcol=(60, 50, 44), beard=None, skin=SKIN_B, arm=arm,
               eyes=eyes, mouth=mouth, brow=brow, who='tanzan', girth=0.86, h=0.86, far_arm='paddle' if arm == 'paddle' else None)
    hy = -298
    # dark hair cap and the knot on top
    cap = np.array(arc(10, hy, 29, 31, 180, 360, 24).tolist() + [(39, hy + 4), (-19, hy + 4)])
    F.occ(cap, g='head', lo=4)
    F.s(arc(10, hy, 29, 31, 185, 355, 24), w=2.2, g='head', lo=4)
    F.wash(cap, (62, 52, 46), 0.85, g='head', lo=4)
    k = ellpoly(4, hy - 38, 10, 9, 20)
    F.occ(k, g='head', lo=5)
    F.s(ell(4, hy - 38, 10, 9), w=2.2, g='head', lo=5)
    F.wash(k, (62, 52, 46), 0.9, g='head', lo=5)
    return F


# ------------------------------------------------------------------ world-coordinate props (item lists)
def _rot(P, c, ang):
    if not ang:
        return P
    ca, sa = math.cos(ang), math.sin(ang)
    Q = np.asarray(P, float) - c
    return np.stack([c[0] + Q[:, 0] * ca - Q[:, 1] * sa, c[1] + Q[:, 0] * sa + Q[:, 1] * ca], 1)


def rock(items, c, ang):
    """rotate a list of items (s / w / f) about point c by ang radians"""
    if not ang:
        return items
    out = []
    for it in items:
        out.append((it[0], _rot(it[1], c, ang)) + tuple(it[2:]))
    return out


def hull(x, y, L=460, d=1, s=1.0, col=WOOD, layer=60, a=1.0, back=True, front=True, k=1.0):
    """a long shallow river boat on water line y, centre x, bow toward d (+1 right). back = the far inner side
    (behind what sits in it), front = the near side that hides legs and jar bottoms."""
    h = L / 2 * s
    y = y + 20 * s          # sits IN the water: the water line crosses the hull about a third of the way up
    out = []
    bow = (x + d * (h + 18 * s), y - 50 * s)
    stern_t = (x - d * h, y - 36 * s)
    stern_b = (x - d * (h - 8 * s), y + 8 * s)
    keel = smooth(stern_b, (x - d * h * 0.4, y + 16 * s), (x + d * h * 0.4, y + 14 * s), (x + d * (h - 20 * s), y + 2 * s), bow)
    gun = smooth(stern_t, (x - d * h * 0.3, y - 30 * s), (x + d * h * 0.4, y - 32 * s), (x + d * (h - 30 * s), y - 38 * s), bow)
    side = np.vstack([gun, keel[::-1], [stern_t]])
    if back:
        inner = smooth((x - d * (h - 10 * s), y - 40 * s), (x, y - 44 * s), (x + d * (h - 40 * s), y - 46 * s), (bow[0] - d * 10 * s, bow[1] - 2 * s))
        out.append(('s', inner, 1.8 * s ** 0.5, 0.75 * a * min(1, k), layer - 20))
    if front:
        out += [('f', side, a * min(1, k * 2), layer), ('w', side, col, 0.72 * a * k, layer),
                ('s', gun, 2.8 * s ** 0.5, a, layer + 1), ('s', keel, 2.6 * s ** 0.5, a, layer + 1),
                ('s', np.array([stern_t, stern_b]), 2.6 * s ** 0.5, a, layer + 1)]
        # plank seam
        out.append(('s', smooth((x - d * (h - 14 * s), y - 12 * s), (x, y - 10 * s), (x + d * (h - 40 * s), y - 18 * s)), 1.3 * s ** 0.5, 0.45 * a, layer + 1))
    return out


def jar(x, y, s=1.0, layer=50, a=1.0, tipped=False, d=1, cap=True):
    """a fat oil jar standing on (x, y) bottom; tipped: lying on its side, mouth toward d"""
    body = ellpoly(0, -30 * s, 22 * s, 28 * s, 30)
    neck = np.array([(-8 * s, -56 * s), (8 * s, -56 * s), (9 * s, -66 * s), (-9 * s, -66 * s)])
    capP = np.vstack([arc(0, -66 * s, 12 * s, 9 * s, 180, 360, 14), [(12 * s, -66 * s)]])
    parts = [('f', body), ('w', body, (196, 170, 140), 0.7), ('s', ell(0, -30 * s, 22 * s, 28 * s)),
             ('f', neck), ('s', np.vstack([neck, neck[:1]]))]
    if cap:
        parts += [('f', capP), ('w', capP, AMBER, 0.9), ('s', capP), ('s', seg((-11 * s, -62 * s), (11 * s, -62 * s)))]
    out = []
    ang = d * math.pi / 2 if tipped else 0.0
    for p in parts:
        P = _rot(p[1], np.array([0.0, -24 * s if tipped else 0.0]), ang) + np.array([x, y - (4 * s if tipped else 0)])
        if p[0] == 'f':
            out.append(('f', P, a, layer))
        elif p[0] == 'w':
            out.append(('w', P, p[2], p[3] * a, layer))
        else:
            out.append(('s', P, 2.2 * s ** 0.5, a, layer + 1))
    return out


def jars(x, y, s=1.0, layer=50, tipped_mid=False, gap=52, lean=0.0, caps=(True, True, True), fallen=None):
    """three jars in a row amidships; lean (radians) tips them together for a moment (the knock)"""
    out = []
    for i, dx in enumerate((-gap, 0, gap)):
        if i == 1 and tipped_mid:
            out += jar(x + dx * s, y, s, layer, tipped=True, d=1, cap=False)
            continue
        J = jar(x + dx * s, y, s, layer, cap=caps[i])
        out += rock(J, np.array([x + dx * s, y]), lean * (1 if i != 1 else -1))
    return out


def rope(x, y, s=1.0, d=1, layer=62, a=1.0, sway=0.0, taut_to=None):
    """the broken rope from a bow at (x, y): a loose line into the water ending in three frayed ticks"""
    if taut_to is not None:
        return [('s', np.array([(x, y), taut_to]), 2.0, a, layer)]
    P = smooth((x, y), (x + d * 24 * s, y + 26 * s), (x + d * (34 + sway) * s, y + 58 * s), (x + d * (30 + sway) * s, y + 74 * s))
    out = [('s', P, 2.0, a, layer)]
    ex, ey = P[-1]
    for j in (-1, 0, 1):
        out.append(('s', np.array([(ex, ey), (ex + 6 * j * s, ey + 9 * s)]), 1.4, a * 0.8, layer))
    return out


def oar(hx, hy, s=1.0, d=1, ang=0.0, layer=58, a=1.0, wy=None):
    """the long sculling oar: from the hands at (hx, hy) back past the stern into the water; ang sways it"""
    th = math.radians(26 + ang)
    L = 330 * s
    tip = (hx - d * L * math.cos(th), hy + L * math.sin(th))
    out = [('s', np.array([(hx, hy), tip]), 3.2 * s ** 0.5, a, layer)]
    # the blade, just under the water line
    bx, by = tip
    blade = np.array([(bx, by - 6 * s), (bx - d * 46 * s, by + 2 * s), (bx - d * 44 * s, by + 14 * s), (bx + 2 * d * s, by + 6 * s)])
    out += [('f', blade, a, layer), ('w', blade, WOOD, 0.6 * a, layer), ('s', np.vstack([blade, blade[:1]]), 2.0, a, layer + 1)]
    return out
