"""People and props for Only a Guest (Wisdom Tales): King Ibrahim (teal robe, gold band, small crown), the traveller
(patched wool-brown cloak, cloth cap, white beard, staff), the keeper (Ibrahim twenty years on: grey, wool brown, a
faded scrap of the teal sash), the orchard owner (plum coat, soft turban) and the guards. Local coords: feet at y=0,
up is -y, facing +x; built on figs_mg.person() (arms always bend elbow-down, Jaspreet's Dec 4 rule)."""
import math
import numpy as np
import figs_ag as K
from figs_mg import person, ARM_HANDS, SKINS
from ink2 import seg, arc, ell, ellpoly, smooth

TEAL = (31, 122, 122)
TEAL_PALE = (127, 179, 176)
GOLDC = (217, 165, 32)
WOOL = (166, 138, 100)
NIGHT = (38, 51, 90)
SANDC = (230, 211, 168)
POM = (156, 43, 46)
LEAF = (127, 169, 112)
PLUM = (107, 63, 94)
LAMPW = (242, 196, 107)
NIGHTSHIRT = (226, 220, 204)
SKIN_I = K.SKIN_K
SKIN_T = (196, 156, 120)

ARM_HANDS.update({
    'palm': (78, -176),        # a small open hand, palm up, forearm low
    'sweep': (126, -200),      # the arm opened out to take in the hall: long, nearly straight, hand at chest height
    'crown': (52, -170),       # both hands low in front, holding the crown
    'pick': (96, -300),        # reaching up to a low branch: long and nearly straight
    'offer': (84, -160),       # both hands held out low, offering what is in them
    'hips': (30, -150),        # hand on the hip, elbow out and down
    'lamp': (82, -120),        # a small hand lamp held low
    'spear': (40, -180),       # the guard's hand on the upright spear
})


def recolor(F, frm, to):
    for p in F.parts:
        if p['k'] == 'w' and tuple(p['col']) == tuple(frm):
            p['col'] = to
    return F


def king(arm='side', far_arm=None, eyes='open', mouth='flat', brow='soft', crown=True, stride=0.0, lift=(0.0, 0.0),
         night=False):
    """King Ibrahim standing: teal robe with the gold band, teal sash, a small three-point crown (night: a plain pale
    nightshirt, no crown)"""
    F = K.king(stride=stride, lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow=brow, far_arm=far_arm,
               crown=crown and not night, robe=NIGHTSHIRT if night else TEAL)
    recolor(F, K.LAPIS2, NIGHTSHIRT if night else (24, 96, 96))
    _brow(F)
    return F


def king_seated(arm='knee', eyes='open', mouth='flat', brow='soft', crown=True, night=False):
    F = K.king_seated(eyes=eyes, mouth=mouth, brow=brow, arm=arm, crown=crown and not night)
    recolor(F, K.LAPIS, NIGHTSHIRT if night else TEAL)
    recolor(F, (96, 118, 176), NIGHTSHIRT if night else (24, 96, 96))
    _brow(F, cy=-238)
    return F


def _brow(F, cy=-298, lo=5):
    """the heavy single brow he is known by, in all three ages"""
    F.s(smooth((14, cy - 15), (27, cy - 19), (41, cy - 15)), w=3.8, g='head', lo=lo)


def traveller(arm='stick', stride=0.0, lift=(0.0, 0.0), dark=False, eyes='open', bundle=False, far_arm=None):
    """the old traveller: a patched wool-brown cloak, a cloth cap, a white beard, bare feet, a tall plain staff"""
    col = (86, 70, 58) if dark else WOOL
    F = person(dress='wrap', col=col, col2=None, head='cap', hcol=(214, 196, 160) if not dark else (70, 60, 52),
               beard='white', skin=SKIN_T if not dark else (90, 74, 62), stride=stride, lift=lift, arm=arm, eyes=eyes,
               mouth='flat', brow='soft', stick=arm == 'stick', who='ekido', girth=0.9, far_arm=far_arm)
    if not dark:
        for (x, y) in ((-22, -120), (14, -200), (24, -96)):
            P = np.array([(x, y), (x + 18, y), (x + 18, y + 16), (x, y + 16)], float)
            F.s(np.vstack([P, P[:1]]), w=1.4, a=0.8, lo=2)
            F.wash(P, (140, 112, 80), 0.6, lo=2)
    if bundle:
        P = ellpoly(80, -150, 22, 18, 24)
        F.occ(P, lo=6)
        F.s(ell(80, -150, 22, 18), w=2.0, lo=6)
        F.wash(P, (196, 176, 140), 0.7, lo=6)
    return F


def keeper(arm='side', stride=0.0, lift=(0.0, 0.0), eyes='open', mouth='flat', brow='soft', far_arm=None):
    """Ibrahim twenty years on: grey hair and beard, no crown, a plain knee-length wool-brown tunic, bare feet, and a
    faded scrap of the teal sash tied at the waist. The same heavy brow."""
    F = person(dress='kurta', col=WOOL, col2=(150, 126, 94), head='hair', hcol=(160, 158, 154), beard='grey',
               skin=SKIN_I, stride=stride, lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow=brow, who='tanzan',
               girth=0.9, far_arm=far_arm)
    S = np.array([(-28, -158), (38, -156), (39, -144), (-29, -146)], float)
    F.occ(S, lo=1)
    F.s(np.vstack([S, S[:1]]), w=1.8, lo=1)
    F.wash(S, TEAL_PALE, 0.85, lo=1)
    F.s(smooth((34, -148), (40, -128), (36, -112)), w=1.6, lo=1)
    _brow(F)
    return F


def owner(arm='side', stride=0.0, lift=(0.0, 0.0), eyes='open', mouth='flat', brow='soft', far_arm=None):
    """the orchard owner: round, a wide plum coat, a soft turban, a short tidy beard"""
    return person(dress='kurta', col=PLUM, col2=(128, 96, 116), head='turban', hcol=(232, 216, 184), beard='short',
                  skin=SKINS[2], stride=stride, lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow=brow, who='ekido',
                  girth=1.32, far_arm=far_arm)


def guard(turn=False):
    F = person(dress='kurta', col=(132, 118, 150), col2=(104, 92, 120), head='turban', hcol=(220, 210, 190), beard='short',
               skin=SKINS[1], arm='spear', eyes='open', mouth='flat', brow='soft', who='tanzan', girth=1.0)
    F.s(seg((56, -420), (60, 0)), w=2.6, lo=6)
    tip = np.array([(52, -420), (58, -460), (64, -420)], float)
    F.occ(tip, lo=6)
    F.s(np.vstack([tip, tip[:1]]), w=2.0, lo=6)
    F.wash(tip, (180, 186, 196), 0.8, lo=6)
    return F


# ------------------------------------------------------------------ world-coordinate props
def lantern_items(x, y, s=1.0, L=40, a=1.0, lit=1.0, chain=40):
    """a small hanging lamp: a box with a pointed cap on a short chain, with a dot of warm light"""
    out = [('s', np.array([(x, y - chain * s), (x, y - 26 * s)]), 1.6, a, L)]
    box = np.array([(x - 14 * s, y - 14 * s), (x + 14 * s, y - 14 * s), (x + 12 * s, y + 18 * s), (x - 12 * s, y + 18 * s)])
    cap = np.array([(x - 18 * s, y - 14 * s), (x, y - 30 * s), (x + 18 * s, y - 14 * s)])
    out += [('f', box, a, L), ('s', np.vstack([box, box[:1]]), 2.0, a, L + 1), ('f', cap, a, L),
            ('s', np.vstack([cap, cap[:1]]), 2.0, a, L + 1)]
    if lit > 0:
        out.append(('w', ellpoly(x, y + 2 * s, 7 * s, 9 * s, 16), (240, 160, 60), 0.95 * a * lit, L + 1))
        out.append(('w', ellpoly(x, y + 2 * s, 40 * s, 40 * s, 24), LAMPW, 0.25 * a * lit, L - 1))
    return out


def pomegranate(x, y, s=1.0, L=30, a=1.0, half=0):
    """a round dark-red fruit with a tiny crown-shaped tip; half=-1/+1: one cut half with pale seeds"""
    if half:
        P = np.vstack([arc(x, y, 16 * s, 16 * s, 90 - 90 * half, 270 - 90 * half, 18)])
        out = [('f', P, a, L), ('w', P, POM, 0.85 * a, L), ('s', np.vstack([P, P[:1]]), 1.8, a, L + 1)]
        for j in range(5):
            out.append(('s', ell(x + half * (4 + 3 * (j % 2)) * s, y - 8 * s + 4 * j * s, 2 * s, 2 * s), 1.0, a, L + 2))
        return out
    P = ellpoly(x, y, 16 * s, 16 * s, 24)
    tip = np.array([(x - 5 * s, y - 15 * s), (x - 4 * s, y - 23 * s), (x, y - 18 * s), (x + 4 * s, y - 23 * s), (x + 5 * s, y - 15 * s)])
    return [('f', P, a, L), ('w', P, POM, 0.85 * a, L), ('s', ell(x, y, 16 * s, 16 * s), 1.8, a, L + 1),
            ('s', tip, 1.6, a, L + 1)]


def crown_items(x, y, s=1.0, L=50, a=1.0, gold=1.0, k=1.0):
    """the crown on its own: a band with three points (gold wash, or line only)"""
    pts = [(-40, 0), (-44, -26), (-24, -12), (-12, -44), (0, -14), (14, -50), (26, -14), (40, -44), (48, -12), (50, 0)]
    P = np.array([(x + px * s, y + py * s) for px, py in pts])
    out = []
    if gold > 0.01:
        out += [('f', P, a, L), ('w', P, GOLDC, 0.85 * gold * a, L)]
    from ink2 import cut
    Q = cut(np.vstack([P, P[:1]]), k) if k < 1 else np.vstack([P, P[:1]])
    if len(Q) > 1:
        out.append(('s', Q, 2.4, a, L + 1))
    return out
