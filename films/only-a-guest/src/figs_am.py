"""People and props for Angulimala (Wisdom Tales): the Buddha (a calm monk in a saffron robe, bare head, bare feet,
an alms bowl) and Angulimala (a big wild man of the forest, dark cloth, long tangled hair, a sword), later a monk too.
Local coords: feet at y=0, up is -y, facing +x. Built on the person() machinery of the earlier Wisdom Tales
(figs_mg.py: arms always bend elbow-down, Jaspreet's Dec 4 rule)."""
import math
import numpy as np
import figs_mg
from figs_mg import person, _hand, ARM_HANDS, SKINS
from ink2 import seg, poly, arc, ell, ellpoly, smooth, rot

SAFF_ROBE = (226, 142, 58)     # the Buddha's robe: deep saffron, the film's one warm constant
SAFF_ROBE2 = (240, 196, 124)   # Angulimala's robe after he becomes a monk: paler, newer saffron
SKIN_B = (206, 158, 116)       # the Buddha
SKIN_A = (176, 126, 90)        # Angulimala, sun-dark
BANDIT = (154, 74, 43)         # his rust-brown wrap and band (brown earth-red, never blood red)
BANDIT2 = (128, 70, 46)
HAIR_A = (40, 34, 34)
BOWL = (92, 66, 50)
STEEL = (196, 206, 216)

# extra arm poses (hand positions; the elbow is always found below the shoulder-hand line in figs_mg._arm)
ARM_HANDS.update({
    'bowl': (58, -164),         # both hands round the alms bowl at the waist
    'run_f': (66, -196),        # running, near arm swung forward, hand at chest height
    'run_b': (-34, -168),       # running, near arm swung back
    'sword_low': (64, -150),    # sword held low at his side, point forward and down
    'sword_up': (64, -318),     # sword lifted above the head
    'drop': (70, -128),         # hand open, low, as the sword falls
    'open': (96, -176),         # an open hand held out, palm up, elbow soft
    'touch': (60, -200),        # a hand laid on the other's shoulder (chest height)
})


def bowl_items(F, x, y, s=1.0, lo=6, col=BOWL, cracked=False):
    P = np.vstack([arc(x, y - 2 * s, 26 * s, 20 * s, 0, 180, 24), [(x - 26 * s, y - 2 * s)]])
    F.occ(P, lo=lo)
    F.s(P, w=2.4, lo=lo)
    F.s(arc(x, y - 2 * s, 26 * s, 5 * s, 180, 360, 20), w=1.8, lo=lo)
    F.wash(P, col, 0.7, lo=lo)
    if cracked:
        F.s(smooth((x + 6 * s, y - 2 * s), (x + 2 * s, y + 6 * s), (x + 8 * s, y + 12 * s), (x + 3 * s, y + 17 * s)), w=1.8, lo=lo + 1)


def _robe_drape(F, col, lo=1):
    """the monk's robe drawn as a long cloth over the left shoulder, falling in folds across the chest"""
    F.s(smooth((-18, -252), (6, -214), (30, -170), (44, -130)), w=2.2, a=0.85, lo=lo)
    F.s(smooth((-26, -200), (-6, -160), (10, -120)), w=1.6, a=0.6, lo=lo)
    F.s(smooth((-4, -110), (-2, -80), (-6, -50)), w=1.3, a=0.5, lo=lo)
    F.s(smooth((22, -104), (26, -76), (28, -44)), w=1.3, a=0.5, lo=lo)


def buddha(stride=0.0, lift=(0.0, 0.0), arm='bowl', eyes='open', mouth='smile', brow='soft', bowl=True, far_arm=None,
           col=SAFF_ROBE, skin=SKIN_B):
    """the Buddha, standing or walking, facing +x, feet at y=0, head centre about (10, -298): a plain shaven monk in
    a saffron robe to the ankles, bare feet, an alms bowl held at the waist (arm 'bowl'). No halo, no marks."""
    F = person(dress='wrap', col=col, col2=None, head=None, hcol=col, beard=None, skin=skin, stride=stride, lift=lift,
               arm=arm, eyes=eyes, mouth=mouth, brow=brow, who='tanzan', girth=0.98, far_arm=far_arm)
    _robe_drape(F, col)
    # the shaven head: a soft stubble wash over the crown
    F.wash(np.array(arc(10, -298, 27, 30, 190, 350, 20).tolist() + [(37, -300), (-17, -300)]), (120, 110, 104), 0.12,
           g='head', lo=3)
    if bowl and arm == 'bowl':
        hx, hy = ARM_HANDS['bowl']
        bowl_items(F, hx + 8, hy - 6, 1.0, lo=6)
    return F


def _wild_hair(F, cx, cy, rx, ry, lo=3):
    """long tangled hair to the shoulders, a few loose strands"""
    g = 'head'
    P = smooth((cx + rx * 0.7, cy - ry * 0.85), (cx - rx * 0.1, cy - ry * 1.18), (cx - rx * 1.0, cy - ry * 0.7),
               (cx - rx * 1.3, cy + ry * 0.2), (cx - rx * 1.5, cy + ry * 1.3), (cx - rx * 1.2, cy + ry * 1.9),
               (cx - rx * 0.9, cy + ry * 1.4), (cx - rx * 0.7, cy + ry * 0.6), (cx - rx * 0.36, cy + ry * 0.1),
               (cx - rx * 0.2, cy - ry * 0.3), (cx + rx * 0.3, cy - ry * 0.55), (cx + rx * 0.7, cy - ry * 0.85))
    F.occ(P, g=g, lo=lo)
    F.s(P, w=2.4, g=g, lo=lo)
    F.ink(P, g=g, lo=lo, a=0.9)
    for k in range(4):
        x0 = cx - rx * (0.6 + 0.2 * k)
        F.s(smooth((x0, cy - ry * 0.4), (x0 - rx * 0.3, cy + ry * 0.6), (x0 - rx * 0.4, cy + ry * (1.4 + 0.15 * k))),
            w=1.3, a=0.7, g=g, lo=lo + 1)


def _sword(F, hx, hy, ang, length=150, lo=7, glint=0.0):
    """a plain curved sword held at the hand (hx, hy), blade pointing at angle ang (radians, 0 = +x)"""
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([-d[1], d[0]])
    base = np.array([hx + 8, hy]) + d * 10
    tip = base + d * length + n * length * 0.12
    mid = base + d * length * 0.55 + n * length * 0.05
    edge = smooth(tuple(base + n * 5), tuple(mid + n * 6), tuple(tip))
    back = smooth(tuple(tip), tuple(mid - n * 4), tuple(base - n * 4))
    P = np.vstack([edge, back])
    F.occ(P, lo=lo)
    F.s(P, w=2.2, lo=lo)
    F.wash(P, STEEL, 0.7, lo=lo)
    # guard and grip
    F.s(seg(tuple(base + n * 12), tuple(base - n * 12)), w=3.0, lo=lo + 1)
    F.s(seg(tuple(base - d * 4), tuple(base - d * 24)), w=4.4, lo=lo - 1)
    if glint > 0:
        g = base + d * length * 0.7
        r = 14 * glint
        F.s(seg((g[0] - r, g[1]), (g[0] + r, g[1])), w=1.6, lo=lo + 2)
        F.s(seg((g[0], g[1] - r), (g[0], g[1] + r)), w=1.6, lo=lo + 2)


def bandit(stride=0.0, lift=(0.0, 0.0), arm='sword_low', eyes='open', mouth='flat', brow='stern', sword=True,
           far_arm=None, glint=0.0, monk=False, sword_ang=None):
    """Angulimala: tall and heavy, bare arms, dark cloth from waist to knee and a cloth over one shoulder, long wild
    hair and a short dark beard, a sword in the near hand. monk=True: shaven, in a saffron robe, no sword."""
    if monk:
        F = person(dress='wrap', col=SAFF_ROBE2, col2=None, head=None, hcol=SAFF_ROBE2, beard=None, skin=SKIN_A,
                   stride=stride, lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow='soft', who='tanzan', girth=1.14,
                   h=1.06, far_arm=far_arm)
        _robe_drape(F, SAFF_ROBE2)
        # the same heavy brow he had as a bandit, so he is known at once
        F.s(smooth((16, -298 * 1.06 - 14), (28, -298 * 1.06 - 18), (40, -298 * 1.06 - 14)), w=3.6, g='head', lo=4)
        F.wash(np.array(arc(10, -298, 27, 30, 190, 350, 20).tolist() + [(37, -300), (-17, -300)]), (90, 80, 76), 0.18,
               g='head', lo=3)
        return F
    F = person(dress='wrap', col=BANDIT, col2=None, head=None, hcol=HAIR_A, beard=None, skin=SKIN_A,
               stride=stride, lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow=brow, who='tanzan', girth=1.12, h=1.06,
               far_arm=far_arm)
    # a dark cloth over the far shoulder, crossing the chest
    S = np.array([(-20, -258), (2, -262), (40, -168), (24, -160)], float) * np.array([1, 1.06])
    F.occ(S, lo=1)
    F.s(np.vstack([S, S[:1]]), w=2.0, lo=1)
    F.wash(S, BANDIT2, 0.8, lo=1)
    hx, hy, rx, ry = 10, -298 * 1.06, 29, 33
    F.s(smooth((16, hy - 14), (28, hy - 18), (40, hy - 14)), w=3.6, g='head', lo=4)
    from figs_ag import _dark_beard
    n0 = len(F.parts)
    _dark_beard(F, hx, hy, rx, ry, lo=3)
    for p_ in F.parts[n0:]:
        if p_['k'] == 'w':
            p_['col'], p_['a'] = (52, 44, 44), 0.85
    _wild_hair(F, hx, hy, rx, ry)
    if sword and arm in ('sword_low', 'sword_up', 'run_f', 'run_b', 'side', 'reach'):
        ax, ay = ARM_HANDS[arm]
        ay *= 1.06
        ang = {'sword_low': math.radians(30), 'sword_up': math.radians(-150), 'run_f': math.radians(-20),
               'run_b': math.radians(150), 'side': math.radians(100), 'reach': math.radians(10)}[arm]
        if sword_ang is not None:
            ang = math.radians(sword_ang)
        _sword(F, ax, ay, ang, glint=glint)
    return F
