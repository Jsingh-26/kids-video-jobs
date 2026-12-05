"""People and props for Where Love Is (Wisdom Tales, Tolstoy): Martin the cobbler (cream shirt, rust apron, bald with
white hair at the sides, short white beard), the old soldier (grey-green greatcoat, flat cap, grey moustache, patched
felt boots, a wooden snow shovel carried like the guard's spear), the young mother (faded blue, headscarf, the baby a
cloth bundle), the old apple seller (plum shawl, bent), the boy (straw jacket, a cap too big) and the boots seen through
the window. Figures: local coords, feet at y=0 (or the seat at y=0 for sitters), up is -y, facing +x, built on
figs_mg.person() and its _arm (arms always bend elbow-down, Jaspreet's Dec 4 rule). Props: world-coordinate items."""
import math
import numpy as np
import figs
from figs import Fig, _face
from figs_mg import person, ARM_HANDS, SKINS, _arm, _hand, _beard, _headwear
from ink2 import seg, arc, ell, ellpoly, smooth, poly

SHIRT = (232, 222, 200)
TROUS = (96, 88, 80)
APRON = (168, 100, 58)        # rust: Martin's colour key
COATB = (122, 90, 60)         # his old brown coat
GREAT = (125, 139, 116)       # the soldier's greatcoat
FELT = (150, 140, 124)        # felt boots
PATCH = (110, 98, 84)
BLUEF = (159, 180, 199)       # the mother's dress
SCARF = (120, 138, 156)
PLUM = (138, 59, 74)
DRESS_O = (112, 96, 92)       # the old woman's dark dress
STRAW = (230, 210, 154)
APPLE = (192, 57, 43)
SKIN_M = (214, 172, 132)      # Martin
SKIN_S = (204, 160, 124)      # soldier
SKIN_W = (226, 186, 150)      # mother
SKIN_O = (210, 168, 130)      # old woman
SKIN_B = (224, 180, 140)      # boy
BOOT = (70, 60, 54)
WOOD = (168, 124, 80)
LAMPG = (242, 196, 107)
SNOW = (201, 214, 220)

ARM_HANDS.update({
    'stitch': (92, -128),      # seated at the bench: hands low and forward, working a boot (shifted with the seat)
    'onknee': (66, -86),       # seated: hand resting on the knee
    'page': (96, -118),        # seated at the table: hand flat on the open book
    'knock': (112, -372),      # seated, reaching up to the high pane: long and nearly straight
    'latch': (104, -300),      # standing, hand up on the window latch
    'cup': (58, -206),         # holding a tea glass at chest height, elbow down
    'drink': (40, -238),       # the glass lifted to the mouth
    'pour': (110, -170),       # pouring from the kettle: arm forward and down, elbow soft
    'bundle': (50, -196),      # the baby held to the chest, elbow down and close
    'offerp': (96, -150),      # open palm held out low, forearm low
    'shoulderh': (92, -186),   # a hand laid on the boy's shoulder: forward and down
    'chesth': (40, -206),      # the open hand turned in toward his own chest
    'sleeve': (84, -150),      # her hand on the boy's sleeve, waist height, elbow down
    'basket': (40, -150),      # basket on the forearm
    'spear': (40, -180),       # the soldier's hand on the upright shovel
    'apple': (70, -170),       # an apple held out at chest height
    'appleup': (64, -196),     # the apple lifted a little, to chest height
    'behind': (-4, -114),      # the hand held low at his side, just behind the hip (arm nearly straight)
    'sack': (34, -250),        # hand at the shoulder steadying the sack: elbow down and forward
    'peg': (118, -300),        # reaching to the coat peg: long, nearly straight
    'coat': (94, -214),        # laying the coat round her shoulders: hands low, at her shoulder height
    'kettle': (70, -150),
    'cap': (78, -120),         # the cap held at the knee
    'loose': (30, -128),
})
TMP = '_t'


def hand_at(xy):
    """a pose for one exact hand position (to ease a forearm between two poses)"""
    ARM_HANDS[TMP] = tuple(xy)
    return TMP


def mix_hand(a, b, k):
    pa, pb = ARM_HANDS[a], ARM_HANDS[b]
    k = min(1.0, max(0.0, k))
    return hand_at((pa[0] + (pb[0] - pa[0]) * k, pa[1] + (pb[1] - pa[1]) * k))


def _shift(F, n0, dx, dy):
    for p in F.parts[n0:]:
        p['P'] = p['P'] + np.array([dx, dy], float)


# ------------------------------------------------------------------ shared pieces
def _boot(F, x, lift=0.0, col=BOOT, top=-64, patch=False, lo=1, thin=False):
    """a boot over the foot and shin (thin: a low thin shoe)"""
    y = -2 - lift
    if thin:
        P = smooth((x - 12, y - 8), (x - 14, y), (x + 4, y + 1), (x + 22, y), (x + 24, y - 4), (x + 8, y - 9), (x - 2, y - 10))
        F.occ(P, lo=lo)
        F.s(P, w=2.0, lo=lo)
        F.wash(P, (120, 110, 104), 0.55, lo=lo)
        return
    P = np.array([(x - 12, y + top), (x + 12, y + top), (x + 13, y - 14), (x + 26, y - 8), (x + 27, y), (x - 14, y),
                  (x - 14, y - 16)], float)
    F.occ(P, lo=lo)
    F.s(smooth((x - 12, y + top), (x - 13, y - 30), (x - 14, y)), w=2.4, lo=lo)
    F.s(smooth((x + 12, y + top), (x + 13, y - 14), (x + 26, y - 8), (x + 27, y)), w=2.4, lo=lo)
    F.s(seg((x - 14, y), (x + 27, y)), w=2.4, lo=lo)
    F.s(seg((x - 12, y + top), (x + 12, y + top)), w=2.0, lo=lo)
    F.wash(P, col, 0.6, lo=lo)
    if patch:
        for (px, py) in ((x - 8, y - 46), (x + 2, y - 20)):
            Q = np.array([(px, py), (px + 14, py), (px + 14, py + 12), (px, py + 12)], float)
            F.s(np.vstack([Q, Q[:1]]), w=1.4, lo=lo)
            F.wash(Q, PATCH, 0.7, lo=lo)


def _scale(F, h):
    if h != 1.0:
        for p in F.parts:
            p['P'] = p['P'] * np.array([1.0, h])
    return F


def _feet_x(stride):
    return -8 - 20 * stride, 14 + 20 * stride


def _bald(F, cx=10, cy=-298, rx=29, ry=33, lo=4):
    """bald on top, white hair round the back and sides"""
    P = smooth((cx - rx * 0.30, cy - ry * 0.55), (cx - rx * 0.86, cy - ry * 0.42), (cx - rx * 1.08, cy + ry * 0.1),
               (cx - rx * 0.86, cy + ry * 0.62), (cx - rx * 0.46, cy + ry * 0.5), (cx - rx * 0.5, cy + ry * 0.05),
               (cx - rx * 0.3, cy - ry * 0.3), (cx - rx * 0.30, cy - ry * 0.55))
    F.occ(P, g='head', lo=lo)
    F.s(P, w=2.0, g='head', lo=lo)
    for k in range(3):
        F.s(smooth((cx - rx * (0.4 + 0.15 * k), cy - ry * 0.3), (cx - rx * (0.6 + 0.12 * k), cy + ry * 0.1),
                   (cx - rx * (0.55 + 0.1 * k), cy + ry * 0.45)), w=1.2, a=0.5, g='head', lo=lo)
    F.wash(P, (226, 228, 232), 0.5, g='head', lo=lo)
    # the ear sits over the hair
    F.s(arc(cx - rx * 0.12, cy + ry * 0.05, rx * 0.2, ry * 0.3, -100, 120), w=2.0, g='head', lo=lo + 1)


def _apron(F, top=-236, bot=-58, lo=1):
    P = np.array([(16, top), (40, top + 6), (48, -150), (56, bot), (34, bot + 6), (6, bot + 2), (4, -150)], float)
    F.occ(P, lo=lo)
    F.s(smooth((16, top), (40, top + 6), (48, -150), (56, bot)), w=2.4, lo=lo)
    F.s(smooth((56, bot), (30, bot + 6), (6, bot + 2)), w=2.2, lo=lo)
    F.s(smooth((6, bot + 2), (4, -150), (16, top)), w=1.8, a=0.7, lo=lo)
    F.s(smooth((16, top), (10, top - 12), (24, top - 14)), w=1.6, lo=lo)          # neck strap
    F.s(smooth((-26, -150), (-36, -140), (-30, -128)), w=1.6, lo=lo)              # the tie at the back
    F.wash(P, APRON, 0.62, lo=lo)


def _cap_flat(F, cx, cy, rx, ry, col, big=1.0, lo=5):
    """a flat cap with a short peak"""
    P = np.vstack([arc(cx - 2, cy - ry * 0.42, rx * 1.0 * big, ry * 0.55 * big, 180, 360, 24),
                   smooth((cx + rx * 1.0 * big, cy - ry * 0.4), (cx + rx * 1.5 * big, cy - ry * 0.3),
                          (cx + rx * 0.6, cy - ry * 0.28), (cx - rx * 1.0 * big, cy - ry * 0.4))])
    F.occ(P, g='head', lo=lo)
    F.s(P, w=2.4, g='head', lo=lo)
    F.s(smooth((cx - rx * 0.95 * big, cy - ry * 0.48), (cx, cy - ry * 0.38), (cx + rx * 0.98 * big, cy - ry * 0.44)),
        w=1.6, a=0.8, g='head', lo=lo)
    F.wash(P, col, 0.62, g='head', lo=lo)


def _moustache(F, cx=10, cy=-298, rx=29, ry=33, col=(190, 190, 196), lo=5):
    P = smooth((cx + rx * 0.6, cy + ry * 0.36), (cx + rx * 1.02, cy + ry * 0.3), (cx + rx * 1.2, cy + ry * 0.48),
               (cx + rx * 1.0, cy + ry * 0.58), (cx + rx * 0.66, cy + ry * 0.5), (cx + rx * 0.6, cy + ry * 0.36))
    F.occ(P, g='head', lo=lo)
    F.s(P, w=2.0, g='head', lo=lo)
    F.wash(P, col, 0.6, g='head', lo=lo)


def _smile_up(F, cx=10, cy=-298, rx=29, ry=33, lo=6):
    """the moustache lifted in a smile: two small up-strokes at its ends"""
    F.s(arc(cx + rx * 1.14, cy + ry * 0.42, 5, 5, 200, 300), w=1.6, g='head', lo=lo)
    F.s(arc(cx + rx * 0.62, cy + ry * 0.24, rx * 0.12, ry * 0.1, 200, 280), w=1.3, a=0.6, g='head', lo=lo)


# ------------------------------------------------------------------ standing figures
def martin(arm='loose', far_arm=None, eyes='open', mouth='flat', brow='soft', stride=0.0, lift=(0.0, 0.0)):
    """Martin standing, facing +x: cream shirt, dark trousers, the rust apron, boots, bald, white hair, short beard"""
    F = person(dress='kurta', col=SHIRT, col2=TROUS, head=None, hcol=SHIRT, beard='grey', skin=SKIN_M, stride=stride,
               lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow=brow, who='tanzan', girth=0.96, h=1.0, far_arm=far_arm)
    xb, xf = _feet_x(stride)
    _boot(F, xb, lift[0], top=-40, lo=1)
    _boot(F, xf, lift[1], top=-40, lo=1)
    _apron(F)
    _bald(F)
    return _scale(F, 0.94)


def soldier(arm='spear', far_arm=None, eyes='open', mouth='flat', brow='soft', stride=0.0, lift=(0.0, 0.0),
            shovel=True, cap=True, smile=False):
    """the old soldier: tall, thin, a long grey-green greatcoat, a flat cap, a grey moustache, patched felt boots"""
    F = person(dress='wrap', col=GREAT, col2=None, head=None, hcol=GREAT, beard=None, skin=SKIN_S, stride=stride,
               lift=lift, arm=arm, eyes=eyes, mouth='flat' if smile else mouth, brow=brow, who='ekido', girth=0.9,
               h=1.0, far_arm=far_arm)
    # the coat runs on to mid-shin: lengthen the hem with a skirt panel
    hb, hf = -40 * 0.9 - 8 * stride, 44 * 0.9 + 10 * stride
    sk = np.array([(hb, -74), (hf, -74), (hf + 6, -36), (hb - 6, -36)], float)
    F.occ(sk, lo=0)
    F.s(seg(sk[1], sk[2]), w=2.8)
    F.s(seg(sk[0], sk[3]), w=2.8)
    F.s(seg(sk[2], sk[3]), w=2.6)
    F.wash(sk, GREAT, 0.5)
    # a row of buttons and a belt
    for k in range(4):
        F.s(ell(36, -232 + 26 * k, 2.2, 2.2), w=1.4, lo=1)
    F.s(seg((-30, -150), (42, -150)), w=2.2, lo=1)
    xb, xf = _feet_x(stride)
    _boot(F, xb, lift[0], col=FELT, top=-70, patch=True, lo=1)
    _boot(F, xf, lift[1], col=FELT, top=-70, patch=True, lo=1)
    hx, hy, rx, ry = 10, -298, 29, 33
    _moustache(F, hx, hy, rx, ry)
    if smile:
        _smile_up(F, hx, hy, rx, ry)
    if cap:
        _cap_flat(F, hx, hy, rx, ry, (96, 108, 92))
    else:
        P = smooth((hx - rx * 0.9, hy - ry * 0.3), (hx - rx * 0.4, hy - ry * 1.02), (hx + rx * 0.5, hy - ry * 0.96),
                   (hx + rx * 0.9, hy - ry * 0.5))
        F.s(P, w=2.0, g='head', lo=5)
        F.ink(np.vstack([P, [(hx, hy - ry * 0.6)]]), g='head', lo=5, a=0.35)
    if shovel:
        hx_, hy_ = ARM_HANDS[arm] if arm in ARM_HANDS else (40, -180)
        sx = 58
        F.s(seg((sx, -330), (sx + 2, -40)), w=3.2, lo=6)
        F.s(seg((sx - 6, -334), (sx + 8, -334)), w=2.6, lo=6)
        B = np.array([(sx - 34, -46), (sx + 36, -46), (sx + 38, 0), (sx - 36, 0)], float)
        F.occ(B, lo=6)
        F.s(np.vstack([B, B[:1]]), w=2.4, lo=6)
        F.wash(B, WOOD, 0.6, lo=6)
        F.wash(np.array([(sx - 36, -10), (sx + 38, -10), (sx + 38, 0), (sx - 36, 0)], float), (236, 242, 246), 0.6, lo=6)
    return _scale(F, 1.04)


def mother(arm='bundle', eyes='open', mouth='flat', coat=False, rock=0.0):
    """the young mother: faded blue dress, a headscarf, thin shoes, the baby a cloth bundle at her chest"""
    F = person(dress='sari', col=BLUEF, col2=None, head='veil', hcol=SCARF, beard=None, skin=SKIN_W, arm=arm,
               eyes=eyes, mouth=mouth, brow='soft', who='tanzan', girth=0.84, h=1.0)
    _boot(F, -8, 0, thin=True, lo=1)
    _boot(F, 14, 0, thin=True, lo=1)
    bx, by = ARM_HANDS[arm] if arm in ARM_HANDS else (50, -196)
    _bundle(F, bx + 4, by + 6, rock=rock, lo=4)
    if coat:
        _coat_cape(F, top=-246, bot=-150, lo=5, front=46)
        _bundle_head(F, bx + 4, by + 6, rock=rock, lo=6)
    return _scale(F, 0.9)


def _bundle(F, cx, cy, rock=0.0, lo=4):
    P = ellpoly(cx, cy, 38, 20, 28)
    a = 0.28 + rock
    c = np.array([cx, cy])
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    P = (P - c) @ R.T + c
    F.occ(P, lo=lo)
    F.s(np.vstack([P, P[:1]]), w=2.4, lo=lo)
    F.s(seg(c + R @ np.array([-10, -16]), c + R @ np.array([-6, 18])), w=1.3, a=0.6, lo=lo)
    F.wash(P, (236, 228, 212), 0.7, lo=lo)
    _bundle_head(F, cx, cy, rock, lo=lo + 1)


def _bundle_head(F, cx, cy, rock=0.0, lo=5):
    a = 0.28 + rock
    hx, hy = cx + 30 * math.cos(a) - 6, cy + 30 * math.sin(a) - 16
    P = ellpoly(hx, hy, 12, 12, 20)
    F.occ(P, lo=lo)
    F.s(ell(hx, hy, 12, 12), w=2.0, lo=lo)
    F.wash(P, (238, 200, 170), 0.45, lo=lo)


def _coat_cape(F, top=-212, bot=-110, lo=5, front=46):
    """Martin's brown coat laid round her shoulders: a collar, the shoulder line, sleeves hanging empty, an open front
    edge over the bundle"""
    mid = (top + bot) / 2
    P = smooth((-26, top + 6), (-40, top + 34), (-44, mid), (-40, bot), (-4, bot + 6), (front - 18, bot), (front - 4, mid + 10),
               (front, top + 40), (28, top - 2), (-26, top + 6))
    F.occ(P, lo=lo)
    F.s(P, w=2.6, lo=lo)
    F.s(smooth((-18, top + 2), (0, top - 10), (24, top - 4)), w=2.2, lo=lo)                       # collar
    F.s(smooth((front - 6, top + 36), (front - 14, mid + 6), (front - 20, bot + 2)), w=1.6, a=0.8, lo=lo)   # front edge
    F.s(smooth((-30, top + 30), (-34, mid + 10), (-30, bot - 4)), w=1.3, a=0.5, lo=lo)              # empty sleeve
    F.wash(P, COATB, 0.66, lo=lo)


def old_woman(arm='sleeve', far_arm=None, eyes='open', mouth='flat', brow='soft', stride=0.0, lift=(0.0, 0.0),
              basket=True):
    """the old apple seller: small, bent (place her with bow), plum shawl over head and shoulders, a dark dress"""
    F = person(dress='sari', col=DRESS_O, col2=None, head='veil', hcol=PLUM, beard=None, skin=SKIN_O, stride=stride,
               lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow=brow, who='ekido', girth=0.96, h=1.0, far_arm=far_arm)
    xb, xf = _feet_x(stride)
    _boot(F, xb, lift[0], top=-30, lo=1)
    _boot(F, xf, lift[1], top=-30, lo=1)
    # the shawl over the shoulders and down the back
    P = smooth((-28, -228), (-48, -196), (-52, -150), (-30, -138), (20, -150),
               (40, -196), (24, -232), (-28, -228))
    F.occ(P, lo=2)
    F.s(P, w=2.4, lo=2)
    for k in range(4):
        x = -40 + 18 * k
        F.s(seg((x, -140), (x - 2, -128)), w=1.4, lo=2)          # fringe
    F.wash(P, PLUM, 0.62, lo=2)
    if basket:
        bx, by = -6, -118
        B = np.vstack([arc(bx, by, 40, 24, 0, 180, 18), [(bx - 40, by)]])
        F.occ(B, lo=-2)
        F.s(np.vstack([B, B[:1]]), w=2.4, lo=-2)
        F.s(arc(bx, by, 40, 54, 180, 360, 20), w=2.2, lo=-2)                     # handle
        for k in range(4):
            F.s(seg((bx - 30 + 20 * k, by + 4), (bx - 26 + 20 * k, by + 20)), w=1.2, a=0.6, lo=-2)
        F.wash(B, (176, 140, 92), 0.6, lo=-2)
        for (ax, ay) in ((-24, -4), (-4, -10), (16, -5)):
            Q = ellpoly(bx + ax, by + ay, 11, 10, 16)
            F.occ(Q, lo=-3)
            F.s(ell(bx + ax, by + ay, 11, 10), w=1.8, lo=-3)
            F.wash(Q, APPLE, 0.8, lo=-3)
    return _scale(F, 0.94)   # placed a little smaller and bent (bow)


def boy(arm='loose', far_arm=None, eyes='open', mouth='flat', brow='soft', stride=0.0, lift=(0.0, 0.0), cap=True,
        apple=None, sack=False):
    """the boy, about ten: straw jacket, dark trousers with a patched knee, a cap too big for him.
    apple: None | 'near' (in the near hand) | 'far' (in the far hand, held low behind him)"""
    F = person(dress='kurta', col=STRAW, col2=(110, 100, 92), head=None, hcol=STRAW, beard=None, skin=SKIN_B,
               stride=stride, lift=lift, arm=arm, eyes=eyes, mouth=mouth, brow=brow, who='tanzan', girth=0.84, h=1.0,
               far_arm=far_arm)
    xb, xf = _feet_x(stride)
    _boot(F, xb, lift[0], top=-34, lo=1)
    _boot(F, xf, lift[1], top=-34, lo=1)
    Q = np.array([(xf - 12, -70), (xf + 10, -70), (xf + 10, -56), (xf - 12, -56)], float)      # knee patch
    F.s(np.vstack([Q, Q[:1]]), w=1.3, lo=1)
    F.wash(Q, (150, 130, 100), 0.7, lo=1)
    hx, hy, rx, ry = 10, -298, 29, 33
    # short dark hair under the cap
    F.s(arc(hx - 4, hy, rx * 0.9, ry * 0.9, 150, 230), w=2.0, g='head', lo=4)
    if cap:
        _cap_flat(F, hx, hy - 2, rx, ry, (150, 140, 120), big=1.25, lo=5)
    if sack:
        S = smooth((-58, -246), (-40, -282), (0, -284), (36, -268), (40, -240), (10, -226), (-40, -228), (-58, -246))
        F.occ(S, lo=-2)
        F.s(S, w=2.4, lo=-2)
        F.s(smooth((-30, -276), (-20, -250), (-24, -232)), w=1.2, a=0.6, lo=-2)
        F.wash(S, (196, 170, 120), 0.65, lo=-2)
    if apple:
        pose = arm if apple == 'near' else far_arm
        ax, ay = ARM_HANDS[pose]
        if apple == 'far':
            ax, ay = ax - 14, ay + 4
        lo = 6 if apple == 'near' else -1
        Q = ellpoly(ax + 10, ay - 8, 11, 10, 16)
        F.occ(Q, lo=lo)
        F.s(ell(ax + 10, ay - 8, 11, 10), w=1.8, lo=lo)
        F.s(seg((ax + 10, ay - 18), (ax + 12, ay - 24)), w=1.4, lo=lo)
        F.wash(Q, APPLE, 0.85, lo=lo)
    return F            # placed smaller (s about 0.72 of the adults), never squashed


# ------------------------------------------------------------------ sitting figures (on a stool, chair or bench)
def sitter(col=SHIRT, col2=TROUS, skin=SKIN_M, arm='onknee', far_arm=None, eyes='open', mouth='flat', brow='soft',
           who='tanzan', kind='martin', lap=None, legh=150):
    """a figure sitting on a seat at y=0 (feet on the floor at y=legh), side view facing +x; shoulders at about -188,
    head centre (10, -240). kind: martin | soldier | mother"""
    F = Fig()
    lo_leg = 0
    skirt = kind == 'mother'
    # far leg, behind
    for dx, lo in ((-10, -1), (0, 0)):
        if not skirt:
            th = np.array([(-34 + dx, -34), (64 + dx, -38), (88 + dx, -26), (88 + dx, 4), (-30 + dx, 4)], float)
            F.occ(th, lo=lo)
            F.s(smooth((-34 + dx, -34), (64 + dx, -38), (88 + dx, -26)), w=2.8, lo=lo)
            F.s(seg((-30 + dx, 4), (70 + dx, 4)), w=2.6, lo=lo)
            F.wash(th, col2, 0.5, lo=lo)
        sh = np.array([(66 + dx, -10), (90 + dx, -12), (92 + dx, legh - 6), (68 + dx, legh - 6)], float)
        F.occ(sh, lo=lo)
        F.s(seg((66 + dx, -6), (68 + dx, legh - 6)), w=2.4, lo=lo)
        F.s(seg((90 + dx, -14), (92 + dx, legh - 6)), w=2.4, lo=lo)
        F.wash(sh, col2 if not skirt else (226, 186, 150), 0.5 if not skirt else 0.35, lo=lo)
        bt = legh
        if kind == 'soldier':
            Bk = np.array([(66 + dx, bt - 70), (92 + dx, bt - 70), (93 + dx, bt - 14), (110 + dx, bt - 8), (110 + dx, bt),
                           (64 + dx, bt)], float)
            col_b = FELT
        elif kind == 'mother':
            Bk = np.array([(66 + dx, bt - 10), (92 + dx, bt - 10), (110 + dx, bt - 4), (110 + dx, bt), (64 + dx, bt)], float)
            col_b = (120, 110, 104)
        else:
            Bk = np.array([(66 + dx, bt - 46), (92 + dx, bt - 46), (93 + dx, bt - 14), (110 + dx, bt - 8), (110 + dx, bt),
                           (64 + dx, bt)], float)
            col_b = BOOT
        F.occ(Bk, lo=lo)
        F.s(np.vstack([Bk, Bk[:1]]), w=2.2, lo=lo)
        F.wash(Bk, col_b, 0.6, lo=lo)
        if kind == 'soldier':
            Q = np.array([(70 + dx, bt - 50), (84 + dx, bt - 50), (84 + dx, bt - 38), (70 + dx, bt - 38)], float)
            F.s(np.vstack([Q, Q[:1]]), w=1.3, lo=lo)
            F.wash(Q, PATCH, 0.7, lo=lo)
    if skirt:     # a long skirt over the lap and down to mid-shin
        sk = smooth((-36, -40), (60, -40), (96, -24), (100, legh * 0.55), (60, legh * 0.6), (-34, 4))
        F.occ(sk, lo=1)
        F.s(smooth((-36, -40), (60, -40), (96, -24), (100, legh * 0.55)), w=2.8, lo=1)
        F.s(smooth((100, legh * 0.55), (80, legh * 0.6), (60, legh * 0.6)), w=2.4, lo=1)
        F.wash(sk, col, 0.5, lo=1)
    # torso
    back = smooth((-6, -200), (-26, -176), (-32, -130), (-32, -60), (-30, -20))
    front = smooth((26, -196), (36, -170), (40, -130), (38, -70), (42, -36))
    torso = np.vstack([back, smooth((-30, -20), (8, -30), (42, -36)), front[::-1], [(12, -206)]])
    F.occ(torso, lo=1)
    F.s(back, w=3.0, lo=1)
    F.s(front, w=3.0, lo=1)
    F.wash(np.vstack([back, front[::-1]]), col, 0.5, lo=1)
    if kind == 'martin':           # the apron: a bib on the chest and over the lap
        A = np.array([(16, -188), (38, -182), (44, -110), (46, -40), (92, -34), (96, -6), (20, -4), (6, -60), (4, -120)], float)
        F.occ(A, lo=2)
        F.s(np.vstack([A, A[:1]]), w=2.2, lo=2)
        F.s(smooth((16, -188), (10, -200), (22, -204)), w=1.6, lo=2)
        F.wash(A, APRON, 0.62, lo=2)
    if kind == 'soldier':          # coat skirt over the lap, buttons
        A = np.array([(-34, -40), (64, -42), (96, -30), (98, 8), (-30, 8)], float)
        F.occ(A, lo=1)
        F.s(smooth((64, -42), (96, -30), (98, 8)), w=2.6, lo=1)
        F.wash(A, col, 0.5, lo=1)
        for k in range(3):
            F.s(ell(34, -180 + 26 * k, 2.2, 2.2), w=1.4, lo=2)
    if lap == 'bundle':
        _bundle(F, 62, -54, rock=-0.3, lo=3)
    if lap == 'cap':
        P = np.vstack([arc(92, -40, 26, 12, 180, 360, 16), [(66, -40)]])
        F.occ(P, lo=3)
        F.s(np.vstack([P, P[:1]]), w=2.2, lo=3)
        F.wash(P, (96, 108, 92), 0.6, lo=3)
    # arms (the shared arm, moved down to a seated shoulder)
    if far_arm:
        n0 = len(F.parts)
        _arm(F, far_arm, col, skin, lo=-1)
        _shift(F, n0, -14, 62)
        for p in F.parts[n0:]:
            if p['k'] == 'w':
                p['a'] *= 0.8
    n0 = len(F.parts)
    _arm(F, arm, col, skin, lo=4)
    _shift(F, n0, 0, 58)
    # head
    n0 = len(F.parts)
    F.s(seg((4, -210), (4, -196)), w=2.2, g='head')
    F.s(seg((24, -212), (26, -198)), w=2.2, g='head')
    figs.SKIN = skin
    hx, hy, rx, ry = 10, -240, 29, 33
    _face(F, hx, hy, rx, ry, who, eyes, mouth, brow)
    figs.SKIN = (240, 206, 170)
    if kind == 'martin':
        _beard(F, hx, hy, rx, ry, 'grey')
        _bald(F, hx, hy, rx, ry)
    elif kind == 'soldier':
        _moustache(F, hx, hy, rx, ry)
        P = smooth((hx - rx * 0.9, hy - ry * 0.3), (hx - rx * 0.4, hy - ry * 1.02), (hx + rx * 0.5, hy - ry * 0.96),
                   (hx + rx * 0.9, hy - ry * 0.5))
        F.s(P, w=2.0, g='head', lo=5)
        F.ink(np.vstack([P, [(hx, hy - ry * 0.6)]]), g='head', lo=5, a=0.35)
    elif kind == 'mother':
        _headwear(F, hx, hy, rx, ry, 'veil', SCARF)
    for p in F.parts[n0:]:
        p['lo'] = max(p['lo'], 5)
    return F


SEAT_NECK = (14, -206)
SEAT_KW = dict(waist=-40, pivot=(8, -40), neck=SEAT_NECK)


def martin_seated(arm='onknee', far_arm=None, eyes='open', mouth='flat', brow='soft', legh=150, lap=None):
    return sitter(SHIRT, TROUS, SKIN_M, arm, far_arm, eyes, mouth, brow, 'tanzan', 'martin', lap, legh)


def soldier_seated(arm='cup', far_arm=None, eyes='open', mouth='flat', smile=False, legh=150, lap='cap'):
    F = sitter(GREAT, GREAT, SKIN_S, arm, far_arm, eyes, 'flat' if smile else mouth, 'soft', 'ekido', 'soldier', lap, legh)
    if smile:
        _smile_up(F, 10, -240, 29, 33, lo=7)
    return F


def mother_seated(arm='onknee', far_arm=None, eyes='open', mouth='flat', legh=150, coat=False, lap='bundle'):
    F = sitter(BLUEF, BLUEF, SKIN_W, arm, far_arm, eyes, mouth, 'soft', 'tanzan', 'mother', lap, legh)
    if coat:
        _coat_cape(F, top=-200, bot=-96, lo=6, front=46)
        if lap == 'bundle':
            _bundle_head(F, 62, -54, rock=-0.3, lo=7)
    return F


# ------------------------------------------------------------------ world props (item lists)
def glass_items(x, y, s=1.0, tea=True, L=60, a=1.0):
    """a tea glass, tea amber in it"""
    P = np.array([(x - 9 * s, y - 24 * s), (x + 9 * s, y - 24 * s), (x + 7 * s, y), (x - 7 * s, y)], float)
    out = [('f', P, a, L), ('s', np.vstack([P, P[:1]]), 1.8, a, L + 1)]
    if tea:
        out.append(('w', np.array([(x - 8 * s, y - 16 * s), (x + 8 * s, y - 16 * s), (x + 7 * s, y), (x - 7 * s, y)]),
                    (214, 140, 60), 0.75 * a, L))
    return out


def steam_items(u, x, y, n=3, L=60, a=0.6, h=60):
    out = []
    for k in range(n):
        ph = u * 1.4 + k * 2.1
        xx = x + (k - 1) * 10
        Q = smooth((xx, y), (xx + 6 * math.sin(ph), y - h * 0.35), (xx - 6 * math.sin(ph + 1), y - h * 0.7),
                   (xx + 4 * math.sin(ph + 2), y - h))
        out.append(('s', Q, 1.3, a, L))
    return out


def apple_items(x, y, s=1.0, L=60, a=1.0):
    Q = ellpoly(x, y, 11 * s, 10 * s, 16)
    return [('f', Q, a, L), ('w', Q, APPLE, 0.85 * a, L), ('s', ell(x, y, 11 * s, 10 * s), 1.8, a, L + 1),
            ('s', seg((x, y - 10 * s), (x + 2 * s, y - 16 * s)), 1.4, a, L + 1)]


def sack_items(x, y, s=1.0, L=40, a=1.0):
    S = smooth((x - 40 * s, y), (x - 46 * s, y - 40 * s), (x - 30 * s, y - 70 * s), (x - 8 * s, y - 82 * s),
               (x + 6 * s, y - 70 * s), (x + 30 * s, y - 60 * s), (x + 42 * s, y - 30 * s), (x + 40 * s, y))
    P = np.vstack([S, [(x - 40 * s, y)]])
    return [('f', P, a, L), ('w', P, (196, 170, 120), 0.62 * a, L), ('s', P, 2.4, a, L + 1),
            ('s', smooth((x - 16 * s, y - 70 * s), (x - 6 * s, y - 60 * s), (x + 2 * s, y - 74 * s)), 1.6, a, L + 1)]


def boots_items(x, gy, s=1.0, kind='polished', phase=0.0, walking=True, f=1, L=12, a=1.0, knee=None, stop=False):
    """a pair of legs from the knee down, walking (phase in steps) along the ground line gy, facing f.
    kind: polished | child | felt | thin | worn | heavy"""
    col = {'polished': (40, 36, 40), 'child': (120, 84, 60), 'felt': FELT, 'thin': (120, 110, 104), 'worn': (92, 78, 66),
           'heavy': (76, 64, 56)}[kind]
    trous = {'polished': (70, 70, 84), 'child': (140, 120, 96), 'felt': GREAT, 'thin': BLUEF, 'worn': (100, 96, 90),
             'heavy': (96, 88, 80)}[kind]
    H = (190 if kind != 'child' else 120) * s if knee is None else knee
    out = []
    for leg in (0, 1):
        p = phase * math.pi + leg * math.pi
        sw = math.sin(p) if walking and not stop else (0.32 if leg == 0 else -0.32)
        lift = max(0.0, math.cos(p)) * 14 * s if walking and not stop else 0.0
        fx = x + f * sw * 34 * s
        kx = x + f * sw * 10 * s
        ky = gy - H
        top = 60 * s if kind not in ('thin',) else 10 * s
        Lb = L + (2 if leg == 1 else 0)
        # shin: trouser or skirt from the knee to the boot top
        sh = np.array([(kx - 18 * s, ky), (kx + 18 * s, ky), (fx + 15 * s, gy - lift - top), (fx - 15 * s, gy - lift - top)])
        if kind == 'thin':        # a thin dress hem, bare shin, a low shoe
            hem = np.array([(kx - 26 * s, ky), (kx + 26 * s, ky), (kx + 30 * s, ky + 50 * s), (kx - 28 * s, ky + 50 * s)])
            if leg == 0:
                out += [('f', hem, a, Lb + 1), ('w', hem, trous, 0.55 * a, Lb + 1),
                        ('s', np.vstack([hem, hem[:1]]), 2.0, a, Lb + 2)]
            sh = np.array([(kx - 8 * s, ky + 40 * s), (kx + 8 * s, ky + 40 * s), (fx + 7 * s, gy - lift - 8 * s),
                           (fx - 7 * s, gy - lift - 8 * s)])
            out += [('f', sh, a, Lb), ('w', sh, (226, 186, 150), 0.4 * a, Lb), ('s', seg(sh[0], sh[3]), 1.8, a, Lb),
                    ('s', seg(sh[1], sh[2]), 1.8, a, Lb)]
            shoe = np.array([(fx - 10 * s, gy - lift - 10 * s), (fx + 10 * s, gy - lift - 10 * s),
                             (fx + f * 24 * s + (0 if f > 0 else 0), gy - lift - 3 * s), (fx + f * 24 * s, gy - lift),
                             (fx - f * 12 * s, gy - lift)])
            out += [('f', shoe, a, Lb), ('w', shoe, col, 0.6 * a, Lb), ('s', np.vstack([shoe, shoe[:1]]), 1.8, a, Lb)]
            continue
        out += [('f', sh, a, Lb), ('w', sh, trous, 0.5 * a, Lb), ('s', seg(sh[0], sh[3]), 2.2, a, Lb),
                ('s', seg(sh[1], sh[2]), 2.2, a, Lb)]
        b = np.array([(fx - 16 * s, gy - lift - top), (fx + 16 * s, gy - lift - top), (fx + 17 * s, gy - lift - 16 * s),
                      (fx + f * 30 * s + 0, gy - lift - 8 * s), (fx + f * 31 * s, gy - lift), (fx - f * 15 * s, gy - lift)])
        if f < 0:
            b = np.array([(fx + 16 * s, gy - lift - top), (fx - 16 * s, gy - lift - top), (fx - 17 * s, gy - lift - 16 * s),
                          (fx - 30 * s, gy - lift - 8 * s), (fx - 31 * s, gy - lift), (fx + 15 * s, gy - lift)])
        out += [('f', b, a, Lb), ('w', b, col, (0.85 if kind == 'polished' else 0.62) * a, Lb),
                ('s', np.vstack([b, b[:1]]), 2.2, a, Lb + 1)]
        if kind == 'polished':
            out.append(('s', seg((fx - 4 * s, gy - lift - top + 10 * s), (fx - 2 * s, gy - lift - 20 * s)), 1.4, 0.5 * a, Lb + 1))
        if kind == 'felt':
            for (px, py) in ((fx - 8 * s, gy - lift - top + 10 * s), (fx + 2 * s, gy - lift - 28 * s)):
                Q = np.array([(px, py), (px + 13 * s, py), (px + 13 * s, py + 11 * s), (px, py + 11 * s)])
                out += [('w', Q, PATCH, 0.75 * a, Lb + 1), ('s', np.vstack([Q, Q[:1]]), 1.3, a, Lb + 1)]
        if kind == 'worn':
            out.append(('s', smooth((fx - 6 * s, gy - lift - top + 20 * s), (fx + 2 * s, gy - lift - top + 30 * s),
                                    (fx - 2 * s, gy - lift - 26 * s)), 1.2, 0.6 * a, Lb + 1))
    return out


def shovel_blade_items(x, gy, s=1.0, L=14, a=1.0, upright=False):
    """the flat wooden blade of a snow shovel on the snow (upright: resting on its edge, the handle going up)"""
    if upright:
        B = np.array([(x - 34 * s, gy - 46 * s), (x + 34 * s, gy - 46 * s), (x + 36 * s, gy), (x - 36 * s, gy)])
        out = [('s', seg((x, gy - 46 * s), (x + 2 * s, gy - 260 * s)), 3.0, a, L)]
    else:
        B = np.array([(x - 40 * s, gy - 30 * s), (x + 36 * s, gy - 34 * s), (x + 40 * s, gy), (x - 44 * s, gy)])
        out = [('s', seg((x + 30 * s, gy - 32 * s), (x + 150 * s, gy - 230 * s)), 3.0, a, L)]
    out += [('f', B, a, L), ('w', B, WOOD, 0.6 * a, L), ('s', np.vstack([B, B[:1]]), 2.2, a, L + 1)]
    return out


def snow_heap_items(x, gy, w, h, L=11, a=1.0):
    P = smooth((x - w, gy), (x - w * 0.5, gy - h * 0.8), (x, gy - h), (x + w * 0.6, gy - h * 0.6), (x + w, gy))
    Q = np.vstack([P, [(x - w, gy)]])
    return [('f', Q, a, L), ('w', Q, SNOW, 0.35 * a, L), ('s', P, 1.8, a, L)]
