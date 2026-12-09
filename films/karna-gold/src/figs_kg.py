"""People and props for Karna's Gold (Wisdom Tales: a folk tale told of the Mahabharata).
Krishna, Arjuna, Karna, the farmers and the travellers are one figure kit (figs_mg.person via figs_yk): a plain
knee-length tunic, bare arms, hair tied in a topknot, bare feet; told apart by colour, size and one prop each.
Arjuna is the Dec 21 Arjuna unchanged (red-brown, topknot, long bow). Karna: undyed paper-white tunic, a madder red
sash, two small gold dots at the ears, empty hands. Krishna: soft blue skin, a pale saffron-yellow lower garment and
shawl, one peacock feather, a flute tucked at the waist (never played). Villagers from the woman / man kits in muted
earth colours. Local coords: feet (or seat) at y=0, up is -y, facing +x.
Arms always bend elbow-down (Jaspreet's Dec 4 rule): every hand position is in ARM_HANDS and checked by stills."""
import math
import numpy as np
import figs
import figs_mg
import figs_tp
import figs_yk as Y
from figs import Fig
from figs_mg import person, ARM_HANDS, _hand
from ink2 import seg, arc, ell, ellpoly, smooth

REDBROWN = Y.REDBROWN                # Arjuna (as on Dec 21)
PAPERW = (236, 232, 222)             # Karna's undyed tunic: only a thin grey wash
MADDER = (181, 64, 47)               # Karna's sash
KBLUE = (143, 178, 214)              # Krishna's skin
KYELLOW = (241, 223, 160)            # Krishna's garment (paler than the gold)
KYELLOW2 = (236, 210, 140)           # his shawl, a touch deeper
GOLD = (227, 178, 60)                # the mountains and the lumps
GOLDHI = (243, 215, 122)
INDIGO = (111, 127, 163)
OLIVE = (159, 162, 107)
CLAY = (196, 138, 94)
GREYW = (217, 214, 207)
STRAW = (227, 211, 160)
SKIN_B = Y.SKIN_B
CLOTHW = (240, 232, 210)             # the cloth strips round Arjuna's palms (no marks, no red)
FEATHER = (60, 140, 150)
WOOD = (150, 112, 70)
IRON = (90, 88, 92)

ARM_HANDS.update({
    'chest': (34, -214),       # hand to his own chest, elbow down and close to the ribs
    'openout': (130, -160),    # "Why him?": the hand opens outward at waist height, arm mostly extended, soft bend
    'point': (156, -266),      # pointing at the hills: arm nearly straight, hand a little above shoulder height
    'pointdn': (148, -184),    # pointing forward and down (to the huts), nearly straight
    'shade': (56, -330),       # a hand shading the eyes: hand above the brow, elbow lower than the hand
    'call': (112, -350),       # calling / waving: the arm raised open and forward, hand above the head, elbow below it
    'greet': (112, -350),
    'balance': (118, -198),    # holding the balance level at chest height in front, arm forward, soft bend
    'judge': (104, -206),      # a pan of gold held at chest height
    'open': (128, -160),       # an open hand toward something low (the rock, the balance): forward and down, soft bend
    'offer': (138, -204),      # an open arm toward the hills at chest height, mostly extended
    'giftlow': (124, -150),    # both hands open low toward the two men, palms up at waist height
    'up': (150, -298),         # Karna's arm opening back and up toward the hills: nearly straight, hand above shoulder
    'hoe': (36, -212),         # the hoe on the shoulder: hand on the shaft at chest height, elbow down by the ribs
    'hoedown': (40, -140),     # the hoe slid down: shaft held loosely at the side
    'basket': (34, -352),      # steadying the flat basket on the head: hand above the head, elbow lower than the hand
    'scratch': (28, -336),     # the lazy man scratching his head
    'cloth': (104, -168),      # holding out a cloth in both hands, forward and low
    'bowl': (76, -176),        # the boy holding his bowl
    'palms': (120, -158),      # looking at his own open hands, low in front, arm long with a soft bend (round 2: (112, -174) made a square L)
    'spade': (86, -148),       # digging: near hand low on the handle, arm long and low
    'spadeup': (52, -196),     # digging: far hand higher on the handle
    'clasp': (42, -150),       # hands loosely together in front, low
    'namaste': (46, -206),     # joined palms at the chest, elbows low and close to the ribs
    'reach': (120, -172),
    'lean': (112, -190),       # leaning the bow against the tree
    'hang': (112, -330),        # hanging the quiver on the branch stub: hand just above the shoulder, elbow low
    'side': (34, -130),
    'lowopen': (66, -138),     # both arms low and a little forward, hands open and empty
    'sleep': (40, -300),
})


def _topknot(F, cx=10, cy=-298, rx=29, ry=33, lo=3):
    Y._topknot(F, cx, cy, rx, ry, band=False, lo=lo)


def _wraps(F, pose, far=False, lo=6):
    """pale cloth strips wound round the palm (shot 11 on): two bands over the hand, no marks, no red"""
    hx, hy = ARM_HANDS[pose]
    if far:
        hx, hy = hx - 14, hy + 4
    cx, cy = hx + 8, hy
    for k, dx in enumerate((-6, 6)):
        P = np.array([(cx + dx - 6, cy - 12), (cx + dx + 5, cy - 12), (cx + dx + 6, cy + 11), (cx + dx - 5, cy + 11)])
        F.occ(P, lo=lo)
        F.s(np.vstack([P, P[:1]]), w=1.4, a=0.85, lo=lo)
        F.wash(P, CLOTHW, 0.9, lo=lo)


def _sash(F, col, lo=2):
    """a cloth sash at the waist with one hanging end (Karna's madder red)"""
    band = np.vstack([smooth((-30, -160), (6, -152), (42, -158)), smooth((42, -142), (6, -136), (-30, -144))])
    F.occ(band, lo=lo)
    F.s(np.vstack([band, band[:1]]), w=1.8, lo=lo)
    F.wash(band, col, 0.8, lo=lo)
    end = np.array([(30, -142), (40, -143), (44, -100), (34, -98)])
    F.occ(end, lo=lo)
    F.s(np.vstack([end, end[:1]]), w=1.6, lo=lo)
    F.wash(end, col, 0.75, lo=lo)


def _earrings(F, lo=4):
    for (x, y) in ((7, -280),):
        P = ellpoly(x, y, 4.5, 4.5, 12)
        F.occ(P, g='head', lo=lo)
        F.s(ell(x, y, 4.5, 4.5), w=1.4, g='head', lo=lo)
        F.wash(P, GOLD, 1.0, g='head', lo=lo)


def _feather(F, lo=4):
    """one small peacock feather tucked in the topknot, leaning back: a slim vane with a green-blue eye at its tip"""
    g = 'head'
    F.s(smooth((-2, -334), (-14, -348), (-30, -356)), w=1.8, g=g, lo=lo)
    V = np.vstack([smooth((-12, -346), (-24, -360), (-40, -364), (-50, -358)), smooth((-50, -358), (-38, -350), (-22, -346), (-12, -346))])
    F.occ(V, g=g, lo=lo)
    F.s(np.vstack([V, V[:1]]), w=1.4, g=g, lo=lo)
    F.wash(V, (120, 170, 120), 0.75, g=g, lo=lo)
    P = ellpoly(-44, -358, 6, 4.5, 14)
    F.wash(P, FEATHER, 0.95, g=g, lo=lo + 1)
    F.wash(ellpoly(-44, -358, 2.6, 2.2, 10), (40, 70, 120), 0.95, g=g, lo=lo + 1)


def _flute(F, lo=2):
    """the flute tucked at the waist, slanting: never taken out"""
    F.s(seg((-8, -176), (40, -132)), w=3.2, lo=lo)
    F.s(seg((-6, -172), (38, -130)), w=1.0, a=0.5, lo=lo)
    for k in range(3):
        x, y = 8 + 9 * k, -162 + 8.2 * k
        F.s(ell(x, y, 1.6, 1.6), w=1.2, lo=lo)


# who: (tunic colour, scale, girth, dress, col2, skin)
WHO = {
    'arjuna': (REDBROWN, 1.0, 1.0, 'wrap', None, SKIN_B),
    'karna': (PAPERW, 1.0, 1.0, 'wrap', None, SKIN_B),
    'krishna': (KYELLOW, 1.06, 0.96, 'dhoti', KYELLOW2, KBLUE),
    'farmer1': (INDIGO, 0.96, 1.02, 'wrap', None, (188, 140, 100)),
    'farmer2': (OLIVE, 0.97, 1.0, 'wrap', None, (205, 160, 120)),
    'trav1': ((176, 150, 120), 0.95, 0.98, 'wrap', None, (196, 148, 108)),
    'trav2': ((150, 140, 150), 0.97, 1.0, 'wrap', None, (214, 168, 126)),
}
SCALE = {k: v[1] for k, v in WHO.items()}


def hero(who, arm='side', far_arm=None, stride=0.0, lift=(0.0, 0.0), eyes='open', mouth='flat', brow='soft',
         prop=True, wrap=False, hoe=None, basket=False):
    """a standing man of the kit. arm/far_arm: ARM_HANDS poses. prop: Arjuna's bow when arm == 'bow'.
    wrap: cloth strips round both palms (Arjuna from shot 11). hoe: 'shoulder' | 'down' (the indigo farmer)."""
    col, _s, gx, dress, col2, skin = WHO[who]
    F = person(dress=dress, col=col, col2=col2, head=None, beard=None, skin=skin, stride=stride, lift=lift, arm=arm,
               eyes=eyes, mouth=mouth, brow=brow, stick=False, who='tanzan', girth=gx, far_arm=far_arm)
    if who == 'karna':
        _sash(F, MADDER)
        # the paper-white tunic: one thin grey line down the front fold
        F.s(smooth((24, -240), (30, -190), (34, -160)), w=1.2, a=0.5, lo=1)
    elif who == 'krishna':
        F.s(smooth((-30 * gx, -158), (6, -150), (40 * gx, -156)), w=2.0, a=0.8, lo=1)
        _flute(F)
    else:
        F.s(smooth((-30 * gx, -152), (6, -146), (40 * gx, -150)), w=2.0, a=0.8, lo=1)
    n0 = len(F.parts)
    _topknot(F)
    if who == 'karna':
        _earrings(F)
    if who == 'krishna':
        _feather(F)
    for p in F.parts[n0:]:
        p['lo'] = max(p['lo'], 2)
    if wrap:
        _wraps(F, arm)
        if far_arm:
            _wraps(F, far_arm, far=True, lo=-1)
    hx, hy = ARM_HANDS[arm]
    if prop and who == 'arjuna' and arm == 'bow':
        Y.bow(F, hx, hy)
    if hoe == 'shoulder':
        # the hoe over the shoulder: the shaft from the hand up and back over the shoulder, the blade behind
        a, b = np.array([hx + 22, hy + 22]), np.array([-74, -300])
        F.s(seg(a, b), w=3.0, lo=-2)
        P = np.array([(-70, -304), (-82, -300), (-88, -254), (-74, -252), (-68, -282)])
        F.occ(P, lo=-2)
        F.wash(P, IRON, 0.6, lo=-2)
        _hand(F, hx + 2, hy, skin, grip=True, lo=6)
    elif hoe == 'down':
        # the blade resting on the ground in front, the shaft held loosely at his side
        F.s(seg((hx + 12, hy - 50), (hx + 30, -6)), w=3.0, lo=5)
        P = np.array([(hx + 24, -8), (hx + 62, -6), (hx + 64, 0), (hx + 22, 0)])
        F.occ(P, lo=5)
        F.s(np.vstack([P, P[:1]]), w=2.0, lo=5)
        F.wash(P, IRON, 0.6, lo=5)
        _hand(F, hx + 2, hy, skin, grip=True, lo=6)
    if basket:
        # a flat round basket on the head
        P = np.vstack([smooth((-44, -338), (10, -352), (66, -338)), smooth((62, -326), (10, -320), (-40, -326))])
        F.occ(P, g='head', lo=5)
        F.s(np.vstack([P, P[:1]]), w=2.2, g='head', lo=5)
        for k in range(5):
            F.s(seg((-30 + 18 * k, -344 + (2 if k in (1, 2, 3) else 0)), (-26 + 18 * k, -324)), w=1.0, a=0.6,
                g='head', lo=5)
        F.wash(P, (200, 170, 110), 0.7, g='head', lo=5)
    return F


def hero_seated(who='arjuna', arm='knees', eyes='open', mouth='flat', brow='soft', wrap=False):
    """sitting cross-legged (on the flat rock): the seated kit with this man's colours and topknot"""
    col, _s, gx, dress, col2, skin = WHO[who]
    F = figs_tp.seated(col=col, col2=col, skin=skin, head=None, beard=None, eyes=eyes, mouth=mouth, brow=brow, arm=arm,
                       who='tanzan')
    n0 = len(F.parts)
    _topknot(F, cy=-240)
    for p in F.parts[n0:]:
        p['lo'] = max(p['lo'], 2)
    if wrap:
        n1 = len(F.parts)
        _wraps(F, arm)
        figs_tp._shift(F, n1, 0, 58)
    return F


# ------------------------------------------------------------------ villagers (muted earth colours)
def villager(kind, arm='side', far_arm=None, stride=0.0, lift=(0.0, 0.0), eyes='open', mouth='flat', brow='soft',
             stick=False):
    """widow | father | mother | boy | old | lazy | man1 | man2"""
    if kind == 'widow':
        F = person('sari', GREYW, None, 'veil', GREYW, None, (205, 160, 120), stride, lift, arm, eyes, mouth, brow,
                   who='tanzan', girth=0.9, far_arm=far_arm)
    elif kind == 'mother':
        F = person('sari', INDIGO, None, 'veil', INDIGO, None, (196, 148, 108), stride, lift, arm, eyes, mouth, brow,
                   who='tanzan', girth=0.94, far_arm=far_arm)
    elif kind == 'father':
        F = person('dhoti', (236, 228, 210), CLAY, 'hair', None, 'short', (188, 140, 100), stride, lift, arm, eyes,
                   mouth, brow, who='tanzan', far_arm=far_arm)
    elif kind == 'boy':
        F = person('wrap', CLAY, None, 'hair', None, None, (196, 148, 108), stride, lift, arm, eyes, mouth, brow,
                   who='tanzan', girth=0.9, far_arm=far_arm)
        F.parts = [dict(p) for p in F.parts]
        for p in F.parts:
            p['P'] = p['P'] * 0.62
    elif kind == 'old':
        F = person('dhoti', (226, 222, 210), GREYW, 'turban', (224, 214, 190), 'white', (214, 168, 126), stride, lift,
                   'stick', eyes, mouth, brow, stick=True, who='ekido', girth=0.9)
    elif kind == 'lazy':
        F = person('dhoti', (236, 228, 210), OLIVE, 'hair', None, None, (196, 148, 108), stride, lift, arm, eyes, mouth,
                   brow, who='tanzan', far_arm=far_arm)
    elif kind == 'man1':
        F = person('dhoti', (236, 228, 210), (150, 120, 90), 'turban', CLAY, 'short', (205, 160, 120), stride, lift,
                   arm, eyes, mouth, brow, who='ekido', far_arm=far_arm)
    else:
        F = person('sari', CLAY, None, 'veil', CLAY, None, (214, 168, 126), stride, lift, arm, eyes, mouth, brow,
                   who='tanzan', girth=0.92, far_arm=far_arm)
    return F


VSCALE = {'widow': 0.94, 'mother': 0.95, 'father': 1.0, 'boy': 1.0, 'old': 0.95, 'lazy': 1.0, 'man1': 0.98, 'man2': 0.94}


# ------------------------------------------------------------------ props (world items)
def gold_lump(x, y, r=9, L=40, a=1.0, seed=0):
    rng = np.random.default_rng(seed)
    P = ellpoly(x, y, r * rng.uniform(0.95, 1.25), r * rng.uniform(0.7, 0.9), 14)
    return [('f', P, a, L), ('w', P, GOLD, 0.95 * a, L), ('s', np.vstack([P, P[:1]]), 1.6, a, L + 1),
            ('w', ellpoly(x - r * 0.3, y - r * 0.25, r * 0.4, r * 0.25, 8), GOLDHI, 0.9 * a, L + 1)]


def balance_items(hx, hy, s=1.0, tilt=0.0, left=(), right=(), L=60, a=1.0, held=True):
    """a hand balance hanging from a hand at (hx, hy): a short loop, a beam, two small pans on cords.
    tilt > 0 drops the left pan. left/right: lists of 'g' (gold lump) or 'w' (dark weight) in the pans."""
    out = []
    top = np.array([hx, hy + 10 * s])
    if held:
        out.append(('s', np.array([(hx, hy + 2 * s), top]), 1.6 * s ** 0.5, a, L))
    half = 62 * s
    ca, sa = math.cos(tilt), math.sin(tilt)
    pl = top + np.array([-half * ca, half * sa])
    pr = top + np.array([half * ca, -half * sa])
    out.append(('s', np.array([pl, pr]), 3.0 * s ** 0.5, a, L))
    out.append(('s', ell(top[0], top[1], 3.5 * s, 3.5 * s), 1.6, a, L))
    for pi, (p, content) in enumerate(((pl, left), (pr, right))):
        py = p[1] + 54 * s
        out.append(('s', np.array([p, (p[0] - 22 * s, py)]), 1.2, a, L))
        out.append(('s', np.array([p, (p[0] + 22 * s, py)]), 1.2, a, L))
        pan = np.vstack([arc(p[0], py, 26 * s, 9 * s, 0, 180, 16), [(p[0] - 26 * s, py)]])
        # contents first (inside the pan), then the pan in front
        for j, c in enumerate(content):
            cx = p[0] + (-9 + 9 * (j % 3)) * s
            cy = py - 4 * s - 6 * s * (j // 3)
            if c == 'g':
                out += gold_lump(cx, cy, r=6 * s, L=L, a=a, seed=7 * j + pi)
            else:
                W_ = np.array([(cx - 6 * s, cy + 4 * s), (cx + 6 * s, cy + 4 * s), (cx + 4 * s, cy - 6 * s),
                               (cx - 4 * s, cy - 6 * s)])
                out += [('f', W_, a, L), ('w', W_, IRON, 0.85 * a, L), ('s', np.vstack([W_, W_[:1]]), 1.4, a, L + 1)]
        out += [('f', pan, a, L + 2), ('w', pan, (170, 150, 110), 0.6 * a, L + 2),
                ('s', np.vstack([pan, pan[:1]]), 2.0 * s ** 0.5, a, L + 2)]
    return out


def balance_lying(x, y, s=1.0, L=40, a=1.0, gold=2):
    """the balance laid on the ground: the beam flat, the pans resting, two lumps still in the left pan"""
    out = []
    out.append(('s', np.array([(x - 62 * s, y - 14 * s), (x + 62 * s, y - 14 * s)]), 3.0 * s ** 0.5, a, L))
    for k, px in enumerate((x - 62 * s, x + 62 * s)):
        if k == 0:
            for j in range(gold):
                out += gold_lump(px - 6 * s + 12 * s * j, y - 8 * s, r=6 * s, L=L, a=a, seed=3 + j)
        pan = np.vstack([arc(px, y - 4 * s, 26 * s, 7 * s, 0, 180, 16), [(px - 26 * s, y - 4 * s)]])
        out += [('f', pan, a, L + 2), ('w', pan, (170, 150, 110), 0.6 * a, L + 2),
                ('s', np.vstack([pan, pan[:1]]), 2.0 * s ** 0.5, a, L + 2)]
        out.append(('s', np.array([(px, y - 4 * s), (px + (10 if k == 0 else -10) * s, y - 14 * s)]), 1.2, a, L))
    return out


def spade_items(hand, tip, s=1.0, L=58, a=1.0):
    """a spade from the hands (top of the handle) to the blade tip"""
    h, t = np.array(hand, float), np.array(tip, float)
    d = (t - h) / max(1e-6, np.linalg.norm(t - h))
    n = np.array([-d[1], d[0]])
    top = h - d * 26 * s
    bb = t - d * 46 * s
    out = [('s', np.array([top, bb]), 3.4 * s ** 0.5, a, L),
           ('s', np.array([top - n * 12 * s, top + n * 12 * s]), 2.6 * s ** 0.5, a, L)]
    B = np.array([bb + n * 17 * s, bb - n * 17 * s, t - n * 13 * s, t + n * 2 * s, t + n * 13 * s])
    out += [('f', B, a, L), ('w', B, IRON, 0.55 * a, L), ('s', np.vstack([B, B[:1]]), 2.0 * s ** 0.5, a, L + 1)]
    return out


def bow_leaning(x, y, s=1.0, L=30, a=1.0):
    """Arjuna's bow leaned against a trunk: the foot on the ground at (x, y), leaning right onto the bark"""
    top = (x + 40 * s, y - 300 * s)
    C = smooth((x, y), (x - 14 * s, y - 120 * s), (x + 4 * s, y - 230 * s), top)
    return [('s', C, 3.0 * s ** 0.5, a, L), ('s', np.array([(x, y), top]), 1.2, 0.75 * a, L),
            ('s', ell(top[0], top[1], 5 * s, 5 * s), 1.4, a, L)]


def quiver_items(x, y, s=1.0, L=30, a=1.0):
    """the quiver hanging by its strap from a branch stub at (x, y)"""
    P = np.array([(x - 12 * s, y + 40 * s), (x + 12 * s, y + 40 * s), (x + 16 * s, y + 170 * s), (x - 8 * s, y + 170 * s)])
    out = [('s', smooth((x, y), (x - 6 * s, y + 20 * s), (x - 10 * s, y + 42 * s)), 1.4, a, L),
           ('f', P, a, L), ('w', P, (150, 104, 70), 0.6 * a, L), ('s', np.vstack([P, P[:1]]), 2.0, a, L + 1)]
    for k in range(4):
        out.append(('s', np.array([(x - 6 * s + 6 * s * k, y + 42 * s), (x - 14 * s + 7 * s * k, y + 8 * s)]), 1.4, a,
                    L + 1))
    return out


def cloth_items(x, y, s=1.0, col=GREYW, L=50, a=1.0):
    """a small cloth held open: a shallow hammock between two hands at (x +- 22, y)"""
    P = np.vstack([smooth((x - 26 * s, y), (x, y + 18 * s), (x + 26 * s, y)), [(x + 26 * s, y - 4 * s), (x - 26 * s, y - 4 * s)]])
    return [('f', P, a, L), ('w', P, col, 0.7 * a, L), ('s', np.vstack([P, P[:1]]), 1.6, a, L + 1)]


def bowl_items(x, y, s=1.0, L=50, a=1.0, lumps=0):
    out = []
    for j in range(lumps):
        out += gold_lump(x - 10 * s + 6 * s * j, y - 4 * s, r=5 * s, L=L, a=a, seed=11 + j)
    P = np.vstack([arc(x, y - 4 * s, 20 * s, 14 * s, 0, 180, 14), [(x - 20 * s, y - 4 * s)]])
    out += [('f', P, a, L + 2), ('w', P, (170, 120, 80), 0.7 * a, L + 2), ('s', np.vstack([P, P[:1]]), 1.8, a, L + 2)]
    return out
