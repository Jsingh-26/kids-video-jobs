"""People and props for Which Brother Would You Save? (Wisdom Tales: the Yaksha's questions, Mahabharata).
The five brothers are one figure kit (figs_mg.person): a plain knee-length forest tunic, bare arms, hair tied in a
topknot, bare feet, no crown or jewellery; told apart by colour, size and one prop each. The two mothers are the
woman kit in grey line only. Dharma is a tall, faceless standing outline in pale gold (a solid drawing: paper inside
the outline, then a gold wash, never a see-through overlay). Local coords: feet (or seat) at y=0, up is -y, facing +x.
Arms always bend elbow-down (Jaspreet's Dec 4 rule): every hand position is in ARM_HANDS and checked by stills."""
import math
import numpy as np
import figs
import figs_mg
import figs_tp
from figs import Fig
from figs_mg import person, ARM_HANDS, _headwear, _hand
from ink2 import seg, arc, ell, ellpoly, smooth

OCHRE = (217, 154, 43)      # Yudhishthira
RUST = (181, 83, 47)        # Bhima
REDBROWN = (168, 104, 62)   # Arjuna
GREEN = (111, 160, 96)      # Nakula and Sahadeva
LAKE = (142, 195, 193)
SKY_NOON = (244, 231, 181)
APRICOT = (242, 178, 122)
PEACH = (245, 198, 160)
DUSKBLUE = (175, 195, 218)
STRAW = (227, 211, 160)
OLIVE = (159, 162, 107)
CRANEG = (201, 206, 211)
CAP = (194, 69, 45)
PALEGOLD = (235, 211, 138)
GOLDLINE = (214, 168, 60)
SKIN_B = (196, 146, 104)
WOOD = (150, 112, 70)
GOURD = (206, 170, 96)

ARM_HANDS.update({
    'chest': (34, -214),       # Bhima's hand on the mace shaft at chest height, elbow down by the ribs
    'bow': (40, -150),         # Arjuna's bow held upright at his side, arm nearly straight
    'stick': (66, -176),       # Yudhishthira's staff
    'staffdown': (60, -150),   # his hand slid down the staff (shot 14): forearm eased lower
    'gourd': (78, -196),       # lifting the gourd to tip it (shot 3): forearm forward, elbow low
    'cup': (132, -100),        # kneeling: both hands cupped, reaching long and low to the water (seated coords +58)
    'cupup': (124, -124),      # the hands just above the water, stopped (shot 4, 7)
    'drink': (46, -262),       # cupped hands brought up to the chin, elbow down (seated coords +58)
    'knees': (70, -110),       # kneeling: hands resting on the knees
    'shoulder': (118, -140),   # kneeling: one hand laid lightly on a sleeper's shoulder, arm forward and down
    'namaste': (46, -206),     # joined palms at the chest, elbows low and close to the ribs
    'face': (44, -254),        # Bhima rubbing his face as he wakes (seated coords +58): hand to cheek, elbow down
    'low': (44, -120),         # Dharma's arms: low at the sides, palms a little open
    'sleep': (40, -300),       # lying: the arm folded up under the head
})

# bare arms for every brother (the forest tunic has no sleeves): the shared arm maker draws skin, not cloth
_ARM0 = figs_mg._arm


def _bare_arm(F, pose, col, skin, lo=3, sleeve_w=17, bare=False):
    return _ARM0(F, pose, col, skin, lo=lo, sleeve_w=13, bare=True)


figs_mg._arm = _bare_arm
figs_tp._arm = _bare_arm

# (tunic colour, scale, girth, beard, headband)
WHO = {
    'yud': (OCHRE, 1.0, 0.88, 'short', False),
    'bhima': (RUST, 1.2, 1.3, None, False),
    'arjuna': (REDBROWN, 1.0, 1.0, None, False),
    'nakula': (GREEN, 0.95, 0.92, None, True),
    'sahadeva': (GREEN, 0.95, 0.92, None, False),
}
SCALE = {k: v[1] for k, v in WHO.items()}


def _topknot(F, cx=10, cy=-298, rx=29, ry=33, band=False, lo=3):
    """dark hair close to the head, tied in a small knot on top; a green headband for Nakula"""
    g = 'head'
    P = smooth((cx + rx * 0.66, cy - ry * 0.86), (cx - rx * 0.1, cy - ry * 1.1), (cx - rx * 0.96, cy - ry * 0.5),
               (cx - rx * 0.92, cy + ry * 0.24), (cx - rx * 0.46, cy - ry * 0.06), (cx + rx * 0.2, cy - ry * 0.56),
               (cx + rx * 0.66, cy - ry * 0.86))
    F.occ(P, g=g, lo=lo)
    F.s(P, w=2.2, g=g, lo=lo)
    F.ink(P, g=g, lo=lo, a=0.85)
    K = ellpoly(cx - rx * 0.12, cy - ry * 1.2, rx * 0.36, ry * 0.28, 20)
    F.occ(K, g=g, lo=lo)
    F.s(ell(cx - rx * 0.12, cy - ry * 1.2, rx * 0.36, ry * 0.28), w=2.2, g=g, lo=lo)
    F.ink(K, g=g, lo=lo, a=0.85)
    if band:
        B = np.vstack([smooth((cx - rx * 0.96, cy - ry * 0.42), (cx, cy - ry * 0.62), (cx + rx * 0.98, cy - ry * 0.5)),
                       smooth((cx + rx * 1.0, cy - ry * 0.32), (cx, cy - ry * 0.44), (cx - rx * 0.98, cy - ry * 0.24))])
        F.occ(B, g=g, lo=lo + 1)
        F.s(np.vstack([B, B[:1]]), w=1.8, g=g, lo=lo + 1)
        F.wash(B, GREEN, 0.9, g=g, lo=lo + 1)
        F.s(smooth((cx - rx * 0.96, cy - ry * 0.34), (cx - rx * 1.3, cy - ry * 0.1), (cx - rx * 1.5, cy + ry * 0.3)), w=1.8,
            g=g, lo=lo + 1)


def _beard_short(F, cx=10, cy=-298, rx=29, ry=33, lo=3):
    """Yudhishthira's short beard: a few strokes along the jaw"""
    g = 'head'
    for k in range(5):
        x0 = cx + rx * (0.1 + 0.2 * k)
        F.s(smooth((x0, cy + ry * 0.6), (x0 + 3, cy + ry * 0.95), (x0 + 1, cy + ry * 1.12)), w=1.6, a=0.8, g=g, lo=lo)
    F.s(smooth((cx + rx * 0.7, cy + ry * 0.4), (cx + rx * 1.0, cy + ry * 0.46), (cx + rx * 1.1, cy + ry * 0.56)), w=2.0, g=g, lo=lo)


def mace(F, hx, hy, lo=6):
    """a thick short club with a round head, resting on the shoulder: shaft from the hand up and back"""
    a = np.array([hx + 6, hy + 40], float)
    b = np.array([-34, -330], float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]])
    P = np.array([a + n * 7, b + n * 9, b - n * 9, a - n * 7])
    F.occ(P, lo=lo)
    F.s(np.vstack([P, P[:1]]), w=2.2, lo=lo)
    F.wash(P, WOOD, 0.7, lo=lo)
    c = b + d * 20
    H = ellpoly(c[0], c[1], 30, 30, 28)
    F.occ(H, lo=lo)
    F.s(ell(c[0], c[1], 30, 30), w=2.6, lo=lo)
    F.wash(H, (120, 100, 80), 0.75, lo=lo)
    for k in (-1, 1):
        F.s(arc(c[0], c[1], 30, 30, 200 + 40 * k, 260 + 40 * k, 8), w=1.4, a=0.6, lo=lo)
    _hand(F, hx + 2, hy, SKIN_B, grip=True, lo=lo + 1)


def bow(F, hx, hy, lo=6):
    """a long bow held upright at his side: one tall curve and a string line"""
    x = hx + 16
    top, bot = -330, -18
    C = smooth((x - 4, top), (x + 26, top + 70), (x + 34, hy), (x + 26, bot - 70), (x - 4, bot))
    F.s(C, w=3.0, lo=lo)
    F.s(seg((x - 4, top), (x - 4, bot)), w=1.2, a=0.75, lo=lo)
    F.s(arc(x - 4, top, 5, 5, 0, 360), w=1.6, lo=lo)
    F.s(arc(x - 4, bot, 5, 5, 0, 360), w=1.6, lo=lo)
    _hand(F, hx + 2, hy, SKIN_B, grip=True, lo=lo + 1)


def staff(F, hx, hy, lo=4):
    sx = hx + 8
    F.s(smooth((sx - 2, hy - 120), (sx + 2, hy - 40), (sx + 6, -2)), w=3.0, lo=lo)


def gourd_items(x, y, s=1.0, L=40, a=1.0, tip=0.0):
    """the water gourd: a small bottle shape on its cord (world coords; (x, y) is its neck). tip turns it mouth-down."""
    pts = [(-4, 0), (-6, 10), (-14, 20), (-16, 34), (-10, 46), (0, 50), (10, 46), (16, 34), (14, 20), (6, 10), (4, 0)]
    ang = math.pi * 0.85 * tip
    ca, sa = math.cos(ang), math.sin(ang)
    P = np.array([(x + s * (px * ca - py * sa), y + s * (px * sa + py * ca)) for px, py in pts])
    return [('f', P, a, L), ('w', P, GOURD, 0.75 * a, L), ('s', np.vstack([P, P[:1]]), 1.8, a, L + 1)]


def gourd(F, lo=1):
    """the gourd hanging on its cord at his hip, behind the arm"""
    F.s(smooth((2, -246), (-18, -200), (-30, -150)), w=1.2, a=0.8, lo=lo)
    pts = [(-4, 0), (-6, 10), (-14, 20), (-16, 34), (-10, 46), (0, 50), (10, 46), (16, 34), (14, 20), (6, 10), (4, 0)]
    P = np.array([(-30 + px * 0.9, -150 + py * 0.9) for px, py in pts])
    F.occ(P, lo=lo)
    F.s(np.vstack([P, P[:1]]), w=1.8, lo=lo)
    F.wash(P, GOURD, 0.75, lo=lo)


def brother(who, arm=None, stride=0.0, lift=(0.0, 0.0), eyes='open', mouth='flat', brow='soft', prop=True, far_arm=None):
    """a standing brother. Default arm and prop: Yudhishthira staff + gourd, Bhima mace on the shoulder, Arjuna bow at
    his side, the twins hands at the side."""
    col, _s, gx, beard, band = WHO[who]
    if arm is None:
        arm = {'yud': 'stick', 'bhima': 'chest', 'arjuna': 'bow'}.get(who, 'side')
    F = person(dress='wrap', col=col, col2=None, head=None, beard=None, skin=SKIN_B, stride=stride, lift=lift, arm=arm,
               eyes=eyes, mouth=mouth, brow=brow, stick=False, who='tanzan' if who != 'yud' else 'ekido', girth=gx,
               far_arm=far_arm)
    # a cloth belt: the tunic is tied at the waist
    F.s(smooth((-30 * gx, -152), (6, -146), (40 * gx, -150)), w=2.0, a=0.8, lo=1)
    n0 = len(F.parts)
    _topknot(F, band=band)
    if beard:
        _beard_short(F)
    for p in F.parts[n0:]:
        p['lo'] = max(p['lo'], 2)
    hx, hy = ARM_HANDS[arm]
    if prop and who == 'yud':
        gourd(F)
        if arm in ('stick', 'staffdown'):
            staff(F, hx, hy)
    if prop and who == 'bhima' and arm == 'chest':
        mace(F, hx, hy)
    if prop and who == 'arjuna' and arm == 'bow':
        bow(F, hx, hy)
    return F


def kneel(who, arm='knees', eyes='open', mouth='flat', brow='soft', gourd_=True):
    """kneeling at the water, sitting back on the heels (the seated kit's folded legs), arms per ARM_HANDS"""
    col, _s, gx, beard, band = WHO[who]
    F = figs_tp.seated(col=col, col2=col, skin=SKIN_B, head=None, beard=None, eyes=eyes, mouth=mouth, brow=brow, arm=arm,
                       who='tanzan' if who != 'yud' else 'ekido')
    n0 = len(F.parts)
    _topknot(F, cy=-240, band=band)
    if beard:
        _beard_short(F, cy=-240)
    for p in F.parts[n0:]:
        p['lo'] = max(p['lo'], 2)
    if who == 'yud' and gourd_:
        figs_tp._shift(F, len(F.parts), 0, 0)
        m = len(F.parts)
        gourd(F, lo=1)
        figs_tp._shift(F, m, 0, 58)
    return F


def sitting(who, arm='knees', eyes='open', mouth='flat', brow='soft'):
    """sitting on the ground (shot 3, shot 20): the seated kit, hands on the knees"""
    return kneel(who, arm=arm, eyes=eyes, mouth=mouth, brow=brow)


def sleeper(who, eyes='closed'):
    """the sleeping pose (always the same): a standing figure laid down later by the film (rot), one arm folded up under
    the head, eyes two closed strokes, colour unchanged"""
    col, _s, gx, beard, band = WHO[who]
    F = person(dress='wrap', col=col, col2=None, head=None, beard=None, skin=SKIN_B, arm='side', eyes=eyes,
               mouth='flat', brow='soft', stick=False, who='tanzan' if who != 'yud' else 'ekido', girth=gx)
    F.s(smooth((-30 * gx, -152), (6, -146), (40 * gx, -150)), w=2.0, a=0.8, lo=1)
    n0 = len(F.parts)
    _topknot(F, band=band)
    for p in F.parts[n0:]:
        p['lo'] = max(p['lo'], 2)
    return F


# ------------------------------------------------------------------ the two mothers and the child (grey line only)
def woman(arm='side', child_hand=False):
    """the woman kit, standing: a long garment, hair in a bun (drawn in line only by the film)"""
    F = person(dress='sari', col=(200, 200, 200), col2=None, head=None, beard=None, skin=(220, 220, 220), arm=arm,
               eyes='open', mouth='flat', brow='soft', who='tanzan', girth=0.92)
    cx, cy, rx, ry = 10, -298, 29, 33
    P = smooth((cx + rx * 0.66, cy - ry * 0.86), (cx - rx * 0.1, cy - ry * 1.1), (cx - rx * 0.96, cy - ry * 0.5),
               (cx - rx * 0.92, cy + ry * 0.3), (cx - rx * 0.46, cy - ry * 0.06), (cx + rx * 0.2, cy - ry * 0.56),
               (cx + rx * 0.66, cy - ry * 0.86))
    F.s(P, w=2.2, g='head', lo=3)
    F.s(ell(cx - rx * 1.0, cy + ry * 0.1, rx * 0.36, ry * 0.32), w=2.2, g='head', lo=3)
    return F


def child():
    """a small child, holding the woman's hand (drawn in ochre line by the film)"""
    F = person(dress='wrap', col=OCHRE, col2=None, head=None, beard=None, skin=SKIN_B, arm='side', eyes='open',
               mouth='flat', brow='soft', who='tanzan', girth=0.9)
    _topknot(F)
    return F


# ------------------------------------------------------------------ the crane
def crane_items(x, y, s=1.0, f=-1, look=0.0, tilt=0.0, leg_up=False, head_up=0.0, L=40, a=1.0, k=1.0):
    """a simple line bird standing on (x, y): one long S-curve for neck and back, an oval body, a long straight beak,
    two thin stick legs, one dot eye, a soft grey wing and a small red cap. f=-1 faces left. look: head turned toward
    the viewer's side (0..1 narrows the head); tilt: head tilt (radians); head_up lifts the head. k: reveal fraction."""
    def P_(pts):
        return np.array([(x + f * px * s, y + py * s) for px, py in pts])

    out = []
    # legs
    leg1 = [(4, 0), (6, -60), (8, -118)]
    leg2 = [(22, 0), (20, -60), (16, -118)] if not leg_up else [(16, -86), (30, -96), (16, -118)]
    body = [tuple(p) for p in smooth((-62, -152), (-30, -128), (10, -116), (40, -124), (56, -146), (44, -170), (8, -180),
                                       (-30, -172), (-62, -152), n=40)]
    wing = [tuple(p) for p in smooth((-64, -152), (-30, -140), (12, -136), (36, -146), (38, -162), (10, -170), (-30, -165),
                                       (-64, -152), n=40)]
    hx, hy = 70, -250 - 14 * head_up
    neck = [(44, -164), (62, -182), (54, -206), (52, -226), (hx - 6, hy + 14), (hx, hy)]
    # head turned by tilt about its centre
    ca, sa = math.cos(tilt), math.sin(tilt)

    def hrot(px, py):
        qx, qy = px - hx, py - hy
        return (hx + qx * ca - qy * sa, hy + qx * sa + qy * ca)

    hd = [hrot(hx + 12 * math.cos(t), hy + 10 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18)]
    bl = 64 * (1 - 0.35 * look)
    beak = [hrot(hx + 8, hy - 3), hrot(hx + 8 + bl, hy + 4), hrot(hx + 8, hy + 5)]
    cap = [hrot(hx - 6 + 8 * math.cos(t), hy - 6 + 5 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 10)]
    eye = hrot(hx + 4, hy - 2)
    seq = [('s', leg1, 2.0), ('s', leg2, 2.0), ('f', body, 0), ('w', body, (236, 236, 232), 0.4), ('s', body, 2.6),
           ('f', wing, 0), ('w', wing, CRANEG, 0.75), ('s', wing[:6], 1.8), ('s', neck, 2.6), ('f', hd, 0),
           ('s', hd, 2.2), ('f', beak, 0), ('w', beak, (214, 190, 120), 0.6), ('s', beak, 2.0), ('w', cap, CAP, 0.9),
           ('k', ellpoly(eye[0], eye[1], 2.6, 2.6, 8), 1.0)]
    n = len(seq)
    for i, it in enumerate(seq):
        if i >= n * k:
            break
        if it[0] == 's':
            out.append(('s', P_(it[1]) if it[1] is not None else None, it[2], a, L + 1))
        elif it[0] == 'f':
            out.append(('f', P_(it[1]), a, L))
        elif it[0] == 'w':
            out.append(('w', P_(it[1]), it[2], it[3] * a, L))
        elif it[0] == 'k':
            out.append(('k', P_(it[1]), a, L + 2))
    return out


# ------------------------------------------------------------------ Dharma: a tall, faceless outline in pale gold
def dharma_items(x, y, s=1.0, k=1.0, wash=1.0, L=40, a=1.0):
    """drawn from the feet up (k = how much of the outline is drawn), then filled: paper inside (solid, nothing shows
    through), then a pale gold wash. No face, no crown, no weapon, no halo; arms low at the sides, palms a little open.
    The line is ink laid over a gold edge wash, so it reads as one solid pale-gold line drawing."""
    left = smooth((0, 0), (-74, 0), (-70, -140), (-62, -280), (-70, -360), (-58, -398), (-28, -414), (-18, -432),
                  (-28, -460), (-24, -494), (0, -512), n=90)
    right = np.array([(-px, py) for px, py in left])
    W_ = lambda Q: np.array([(x + px * s, y + py * s) for px, py in Q])
    body = np.vstack([left, right[::-1]])
    out = []
    if wash > 0:
        # paper inside the outline at full strength the moment it closes: never see-through, then the gold washes in
        out += [('f', W_(body), a, L), ('w', W_(body), PALEGOLD, 0.85 * wash * a, L),
                ('w', W_(body), GOLDLINE, 0.18 * wash * a, L)]
    from ink2 import cut
    for Q in (left, right):
        Qk = cut(W_(Q), min(1, k)) if k < 1 else W_(Q)
        if len(Qk) > 1:
            out.append(('s', Qk, 2.6, 0.62 * a, L + 2))
    if k >= 1:
        q = min(1.0, wash + 0.3)
        for sg in (-1, 1):
            A = smooth((sg * 56, -390), (sg * 78, -320), (sg * 84, -250), (sg * 84, -204))
            hand = smooth((sg * 84, -204), (sg * 96, -192), (sg * 92, -178), (sg * 80, -184))
            out.append(('s', W_(A), 2.2, 0.55 * a * q, L + 2))
            out.append(('s', W_(hand), 2.0, 0.55 * a * q, L + 2))
            out.append(('s', W_(smooth((sg * 18, -380), (sg * 22, -200), (sg * 28, -20))), 1.4, 0.25 * a * q, L + 2))
    return out


def _band(Q, r):
    Q = np.asarray(Q, float)
    d = np.gradient(Q, axis=0)
    d /= np.maximum(1e-6, np.linalg.norm(d, axis=1))[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    return np.vstack([Q + n * r, (Q - n * r)[::-1]])
