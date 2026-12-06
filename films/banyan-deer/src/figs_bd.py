"""People and deer for The Banyan Deer (Wisdom Tales: Nigrodhamiga Jataka, no. 12).

The deer kit is one side-view deer in a few strokes, facing +x, hooves on y=0, up is -y: a body outline, a neck, a
small wedge head with one dot eye and one leaf-shaped ear, four thin legs with a single knee bend and a short tail tick.
Every deer in the film is this kit; only scale, wash, antlers and dots differ. Poses: standing, grazing (the standing
pose with the neck down), resting (legs folded under, body on the ground), walking (legs swinging about the hips),
running (one stretched pose, slid across). The deer never rear, fall or lie on their sides.
The human king is figs_ag.king in crimson; the cook is the person kit, stout, cream tunic and a long white apron, empty
handed; the two townsmen are the traveller kit. Arms bend elbow-down (Jaspreet's Dec 4 rule): hand positions live in
figs_mg.ARM_HANDS (named poses below) and every one is checked in stills."""
import math
import numpy as np
from figs import Fig
from figs_mg import person, ARM_HANDS, _hand
import figs_ag
import figs_tp
from ink2 import seg, arc, ell, ellpoly, smooth, rot

BANYAN_GOLD = (226, 177, 60)
BRANCH_GOLD = (232, 203, 110)
FAWN = (200, 155, 108)
TAN = (230, 211, 179)
CRIMSON = (150, 30, 42)
CRIMSON2 = (196, 96, 96)
CREAM = (236, 226, 204)
APRON_W = (250, 250, 246)
CLOTH = (214, 200, 170)
SKIN_C = (206, 160, 120)
LEAF = (94, 158, 85)

# hand positions (shoulder at about (12, -246); elbows always fall below the shoulder-hand line)
ARM_HANDS.update({
    'bowside': (26, -124),     # the bow held upright at his side, arm nearly straight
    'shade': (60, -318),       # hand at the brow shading the eyes: elbow low, in front of the chest
    'point': (150, -232),      # pointing: arm nearly straight, a little below shoulder height
    'settle': (96, -150),      # open hand lowered, palm down, at waist height
    'offer': (118, -160),      # open hand forward and low, waist height, elbow soft
    'heart': (32, -218),       # hand flat on his own chest, elbow low and close to the ribs
    'kneeoffer': (140, -176),  # (kneeling) hand out low toward the deer, arm long, below shoulder height
    'knee': (60, -120),        # (kneeling) hand resting on the raised knee
    'open': (92, -140),        # both hands opened outward and low (the breath out)
    'push': (138, -212),       # pushing the gate: arm long and nearly straight at chest height
    'hang': (18, -110),        # arms hanging long at the sides
    'apron': (46, -150),       # holding the apron up at the hip while running
    'swing': (-6, -118),       # the other arm swinging low behind
})


# ------------------------------------------------------------------ deer
def _pts(P, M):
    """apply a 2x3 affine (list of rows) to points"""
    P = np.asarray(P, float)
    return np.stack([M[0][0] * P[:, 0] + M[0][1] * P[:, 1] + M[0][2], M[1][0] * P[:, 0] + M[1][1] * P[:, 1] + M[1][2]], 1)


def _frame(ox, oy, ang):
    """head/leg frame: origin (ox, oy), local +x along angle ang (radians, 0 = +x, positive turns toward +y)"""
    c, s = math.cos(ang), math.sin(ang)
    return [[c, -s, ox], [s, c, oy]]


def _band(C, w0, w1):
    """a narrow closed outline round a centre-line C, half width w0 at the start tapering to w1"""
    C = np.asarray(C, float)
    d = np.gradient(C, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    n /= np.maximum(1e-6, np.linalg.norm(n, axis=1))[:, None]
    w = np.linspace(w0, w1, len(C))[:, None]
    A, B = C + n * w, C - n * w
    return A, B[::-1], np.vstack([A, B[::-1], A[:1]])


LEG_FORE = (42, -122)
LEG_HIND = (-48, -126)


def _inside(P, poly):
    """points of P inside the closed polygon poly (ray casting)"""
    P = np.asarray(P, float); Q = np.asarray(poly, float)
    x, y = P[:, 0][:, None], P[:, 1][:, None]
    x0, y0 = Q[:-1, 0][None], Q[:-1, 1][None]
    x1, y1 = Q[1:, 0][None], Q[1:, 1][None]
    cond = (y0 > y) != (y1 > y)
    xi = x0 + (y - y0) * (x1 - x0) / np.where(np.abs(y1 - y0) < 1e-9, 1e-9, y1 - y0)
    return (np.sum(cond & (x < xi), axis=1) % 2) == 1


def _leg_line(kind, swing=0.0, lift=0.0):
    """centre-line of one leg from the hip down, standing on y=0 at swing 0. kind 'fore' or 'hind'.
    swing: radians about the hip (+ = foot forward). lift: 0..1 the foreleg held up off the ground (knee bent)."""
    if kind == 'fore':
        hx, hy = LEG_FORE
        knee, fet, hoof = (hx + 4, -58), (hx + 1, -13), (hx + 5, 0)
        if lift > 0:
            k = lift
            knee = (hx + 6 + 16 * k, -58 - 26 * k)
            low = (knee[0] - 26 * k + (1 - k) * (hx + 1 - knee[0]), knee[1] + 45 - 6 * k)
            fet, hoof = low, (low[0] - 4 * k + 4 * (1 - k), low[1] + 12)
    else:
        hx, hy = LEG_HIND
        knee, fet, hoof = (hx - 14, -56), (hx - 4, -12), (hx + 2, 0)
    C = smooth((hx, hy), ((hx + knee[0]) / 2 + (2 if kind == 'fore' else -8), (hy + knee[1]) / 2), knee, fet, hoof, n=24)
    if swing:
        C = rot(C, (hx, hy), -swing)
    return C


def _folded(kind):
    """centre-line of a leg folded under a resting deer: a short bent shape (fore: knee forward, cannon tucked back;
    hind: hock behind, cannon forward under the belly)"""
    if kind == 'fore':
        return smooth((40, -26), (66, -16), (76, -8), (62, -4), (46, -5), n=18)
    return smooth((-50, -30), (-76, -18), (-86, -8), (-68, -4), (-50, -4), n=18)


BODY = [(66, -146), (54, -172), (34, -180), (0, -175), (-44, -180), (-70, -168), (-78, -148), (-64, -126),
        (-34, -118), (8, -112), (42, -114), (60, -126), (66, -146)]


def deer(pose='stand', neck=0.0, block=0.0, head=0.0, look=0.0, ear=0.0, stride=0.0, lift=0.0, col=TAN, antlers=None,
         dots=False, belly=False, fawn=False, wa=0.62, line=2.4, eye='open'):
    """one deer, facing +x, hooves on y=0.
    pose: 'stand' | 'rest' (legs folded, body on the ground) | 'run' (stretched).
    neck: 0 = standing head up; 1 = grazing (head down to the grass); values between ease the neck; 'block' (use with
          pose 'rest'): neck stretched forward, chin flat at about y -66 of the ground, x about 172.
    head: extra head turn (radians, + = nose down); look: 0..1 the head turned back toward its own flank (shot 9);
    ear: ear angle offset; stride: walking swing (-1..1); lift: the near foreleg held up off the ground.
    antlers: None | 'banyan' | 'branch' | 'small'. dots: five paper dots on the flank. belly: a rounder belly line."""
    F = Fig()
    dy = 104 if pose == 'rest' else 0           # resting: the body lies on the ground
    # ---------------- legs (far pair behind the body, near pair in front)
    if pose == 'rest':
        legs_far, legs_near = [_folded('fore') + np.array([-16, 0])], [_folded('hind'), _folded('fore')]
    elif pose == 'run':
        legs_far = [_leg_line('hind', -0.75) + np.array([12, -4]), _leg_line('fore', 0.6) + np.array([-14, -4])]
        legs_near = [_leg_line('hind', -0.55), _leg_line('fore', 0.8)]
    else:
        a = 0.3 * stride
        legs_far = [_leg_line('hind', a) + np.array([12, 0]), _leg_line('fore', -a) + np.array([-14, 0])]
        legs_near = [_leg_line('hind', -a), _leg_line('fore', a, lift=lift)]
        if stride:
            def up(C, s_):          # the foot that swings forward lifts a little
                C = C.copy()
                C[:, 1] -= max(0.0, s_) * 28 * np.linspace(0, 1, len(C)) ** 2
                return C
            legs_far = [up(legs_far[0], a), up(legs_far[1], -a)]
            legs_near = [up(legs_near[0], -a), up(legs_near[1], a)]
    legcol = tuple(int(c * 0.93) for c in col)
    for C in legs_far:
        A, B, O = _band(C, 5.0, 3.2)
        F.occ(O, lo=0)
        F.wash(O, legcol, wa * 0.9, lo=0)
        F.s(A, w=line * 0.8, a=0.85, lo=0)
        F.s(B, w=line * 0.8, a=0.85, lo=0)
    # ---------------- body and neck: one silhouette ("one long curve for back and neck")
    bl = 8 if belly else 0
    bp = [(x, y + (bl if -60 < x < 50 and y > -125 else 0)) for x, y in BODY]
    body = smooth(*bp, n=120) + np.array([0, dy])
    if pose == 'run':
        body = rot(body, (0, -150), 0.05)
    base = np.array([40.0, -150.0 + dy])
    if neck == 'block':
        neck, block = 0.0, 1.0
    k = float(neck)
    psi = 0.5 + (2.55 - 0.5) * k              # neck angle from straight up, toward +x
    hang = 1.95 + (2.95 - 1.95) * k           # head direction, measured the same way
    Ln = 78 + 14 * k
    if look:
        psi = psi + (0.05 - psi) * look         # the neck straightens up...
        hang = hang + (-2.3 - hang) * look      # ...and the head turns back, nose toward the flank
    if block:                                   # stretched forward, chin flat on the stone (block=1)
        b = ss_(block)
        psi, hang, Ln = psi + (1.2 - psi) * b, hang + (1.68 - hang) * b, Ln + (80.0 - Ln) * b
    hang += head
    j = base + Ln * np.array([math.sin(psi), -math.cos(psi)])
    nb = smooth(tuple(base - (j - base) * 0.25), tuple(base + (j - base) * 0.5), tuple(j), n=30)
    A, B, O = _band(nb, 15.0, 10.5)
    keep = ~_inside(body, O)
    # rotate the body loop so the stretch under the neck comes last
    idx = np.where(~keep)[0]
    if len(idx):
        r = (idx[-1] + 1) % len(body)
        bodyr, keepr = np.roll(body, -r, axis=0), np.roll(keep, -r)
        arc_ = bodyr[keepr]
        Ao, Bo = A[~_inside(A, body)], B[~_inside(B, body)]
        if np.linalg.norm(arc_[-1] - Ao[0]) < np.linalg.norm(arc_[-1] - Bo[-1]):
            sil = np.vstack([arc_, Ao, Bo, arc_[:1]])
        else:
            sil = np.vstack([arc_, Bo[::-1], Ao[::-1], arc_[:1]])
    else:
        sil = body
    F.occ(sil, lo=1)
    F.wash(sil, col, wa, lo=1)
    F.s(sil, w=line, lo=1)
    # tail tick
    F.s(smooth((-70, -166 + dy), (-82, -160 + dy), (-86, -146 + dy)), w=line * 0.9, lo=1)
    if dots:
        for (x, y) in ((-44, -158), (-22, -150), (0, -160), (-36, -136), (16, -142)):
            F.occ(ellpoly(x, y + dy, 5.5, 4.5, 14), lo=2)
            F.s(ell(x, y + dy, 5.5, 4.5), w=0.9, a=0.35, lo=2)
    # ---------------- near legs: the band starts just above the belly line
    for C in legs_near:
        A2, B2, O2 = _band(C, 5.4, 3.4)
        ins = _inside(C, body)
        n0 = max(0, int(np.argmin(ins)) - 2) if ins.any() else 0
        F.occ(O2, lo=2)
        F.wash(O2, legcol, wa, lo=2)
        F.s(A2[n0:], w=line * 0.85, lo=2)
        F.s(B2[:len(B2) - n0], w=line * 0.85, lo=2)
    if pose != 'rest':
        for C in legs_far + legs_near:
            F.s(C[-4:], w=5.0, a=0.9, lo=2)
    # ---------------- head (group 'head'): origin at the neck top, +x toward the nose
    ha = hang - math.pi / 2
    M = _frame(j[0], j[1], ha)
    sk = 1.15 if fawn else 1.0
    Hd = np.array([(-8, -13), (14, -13), (34, -9), (50, -3), (55, 3), (49, 9), (28, 12), (6, 14), (-9, 9), (-12, -2),
                   (-8, -13)], float) * sk
    HP = _pts(smooth(*[tuple(p) for p in Hd], n=50), M)
    F.occ(HP, g='head', lo=4)
    F.wash(HP, col, wa, g='head', lo=4)
    F.s(HP, w=line, g='head', lo=4)
    ex, ey = _pts([(12 * sk, -4 * sk)], M)[0]
    if eye == 'closed':
        F.s(_pts(np.array([(7 * sk, -3 * sk), (16 * sk, -2 * sk)]), M), w=2.2, g='head', lo=5)
    else:
        F.s(ell(ex, ey, 2.6, 2.6), w=3.2, g='head', lo=5)
    F.s(_pts(smooth((52 * sk, -1 * sk), (55 * sk, 3 * sk), (51 * sk, 6 * sk), n=6), M), w=line * 1.2, g='head', lo=5)
    # the ear: one leaf shape back from the poll
    Me = _frame(*_pts([(-4 * sk, -11 * sk)], M)[0], ha - 2.5 + ear)
    eL = 30 * (1.35 if fawn else 1.0)
    EP = _pts(smooth((0, 0), (eL * 0.45, -8), (eL, -1), (eL * 0.5, 6), (0, 0), n=24), Me)
    F.occ(EP, g='head', lo=4)
    F.wash(EP, col, wa, g='head', lo=4)
    F.s(EP, w=line * 0.9, g='head', lo=4)
    # ---------------- antlers: upright on the skull at the standing head angle; they turn with the head
    if antlers:
        # the antlers follow the head only part of the way down, so a lowered head never points them at anyone
        ha0 = (1.95 if pose != 'rest' else 1.95) - math.pi / 2
        hae = ha0 + 0.35 * (ha - ha0) if f_ant_partial(neck, block) else ha
        Ma = _frame(*_pts([(-2, -12)], M)[0], hae - 0.35)
        for side, lo in ((-1, 3), (1, 5)):
            for P in _antler(antlers, side):
                F.s(_pts(P, Ma), w=line * (1.1 if antlers != 'small' else 0.9), a=0.95 if side > 0 else 0.75,
                    g='head', lo=lo)
    return F


def f_ant_partial(neck, block):
    return not block


def ss_(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _antler(kind, side):
    """antler strokes, upright (+x forward, -y up), origin on the skull. side +1 near, -1 far.
    banyan: wide, many-tined, spreading like a tree crown; branch: tall and narrow, each beam forking in two long tines;
    small: a short two-tine antler."""
    out = []
    if kind == 'banyan':
        f = 1 if side > 0 else -1
        beam = smooth((0, 0), (8 * f, -26), (26 * f, -56), (44 * f, -92), (54 * f, -124), n=40)
        out.append(beam)
        for i, t in enumerate((0.22, 0.36, 0.5, 0.64, 0.78, 0.92)):
            p = beam[int(t * (len(beam) - 1))]
            if i % 2 == 0:       # tines rising straight up, inside the crown
                q = p + np.array([-10 * f, -30 + 2 * i])
            else:                # tines reaching outward
                q = p + np.array([26 * f, -14])
            out.append(smooth(tuple(p), tuple((p + q) / 2 + np.array([2 * f, -3])), tuple(q), n=8))
    elif kind == 'branch':
        f = 1 if side > 0 else -1
        beam = smooth((0, 0), (4 * f, -50), (6 * f, -96), n=24)
        out.append(beam)
        top = beam[-1]
        out.append(smooth(tuple(top), tuple(top + np.array([-6, -28])), tuple(top + np.array([-12 + 4 * f, -58])), n=12))
        out.append(smooth(tuple(top), tuple(top + np.array([8, -26])), tuple(top + np.array([16 + 4 * f, -52])), n=12))
    elif kind == 'small':
        f = 1 if side > 0 else -1
        beam = smooth((0, 0), (2 * f - 2, -24), (3 * f, -46), n=12)
        out.append(beam)
        p = beam[len(beam) // 2]
        out.append(seg(tuple(p), tuple(p + np.array([12, -12]))))
    return out


def deer_kw(who):
    """colour, scale and antlers for each deer in the film"""
    return {'banyan': dict(col=BANYAN_GOLD, antlers='banyan', wa=0.7, s=1.25),
            'branch': dict(col=BRANCH_GOLD, antlers='branch', wa=0.68, s=1.25),
            'doe': dict(col=FAWN, dots=True, belly=True, wa=0.62, s=1.0),
            'fawn': dict(col=FAWN, dots=True, fawn=True, wa=0.62, s=0.36),
            'stag': dict(col=TAN, antlers='small', wa=0.6, s=1.0),
            'hind': dict(col=TAN, wa=0.6, s=1.0)}[who]


# ------------------------------------------------------------------ people
def _gold_sash(F):
    for p in F.parts:
        if p['k'] == 'w' and tuple(p['col']) == tuple(figs_ag.TURQ):
            p['col'] = (222, 178, 80)
        if p['k'] == 'w' and tuple(p['col']) == tuple(figs_ag.LAPIS2):
            p['col'] = (110, 96, 100)


def king(arm='side', far_arm=None, stride=0.0, lift=(0.0, 0.0), eyes='open', mouth='flat', bow_=False):
    """the human king in crimson, small crown, short beard. bow_: the bow held upright in the far hand at his side
    (shots 2, 5, 6), never bent or aimed"""
    F = figs_ag.king(stride=stride, lift=lift, arm=arm, far_arm=far_arm, eyes=eyes, mouth=mouth, robe=CRIMSON)
    _gold_sash(F)
    if bow_:
        bx, by = -40, -132
        P = smooth((bx + 4, by - 150), (bx - 14, by - 80), (bx - 20, by), (bx - 14, by + 80), (bx + 4, by + 118), n=40)
        F.parts.insert(0, dict(k='s', P=seg((bx + 4, by - 150), (bx + 4, by + 118)), w=1.0, a=0.7, g='body', lo=-3,
                               speed=None))
        F.parts.insert(0, dict(k='s', P=P, w=3.0, a=1.0, g='body', lo=-3, speed=None))
        n0 = len(F.parts)
        _hand(F, bx - 16, by, figs_ag.SKIN_K, grip=True, lo=-2)
    return F


def king_kneel(arm='kneeoffer', eyes='open', mouth='flat'):
    """the king down on one knee beside the block: the seated kit's torso and head over new legs (the back knee on
    the ground, the front knee raised, the robe over both), so his head sits low, level with the resting deer"""
    F = figs_tp.seated(col=CRIMSON, col2=CRIMSON2, skin=figs_ag.SKIN_K, head='hair', hcol=figs_ag.HAIR_K, beard=None,
                       eyes=eyes, mouth=mouth, brow='soft', arm=arm, who='tanzan')
    _gold_sash(F)
    rest = F.parts[9:]                      # drop the cross-legged mound and the tucked foot
    F.parts = []
    # back leg: knee on the ground behind, shin flat back, the sole of the foot turned up
    shin = smooth((-30, -2), (-70, -4), (-112, -6), n=16)
    A, B, O = _band(shin, 9, 7)
    F.occ(O)
    F.wash(O, CRIMSON, 0.45)
    F.s(A, w=2.4)
    F.s(B, w=2.4)
    F.s(smooth((-112, -14), (-122, -6), (-112, 2)), w=2.2)
    # front leg: thigh forward to the raised knee, shin straight down to the foot
    sh2 = smooth((86, -74), (90, -36), (92, -8), n=14)
    A, B, O = _band(sh2, 9, 8)
    F.occ(O)
    F.wash(O, CRIMSON, 0.45)
    F.s(A, w=2.4)
    F.s(B, w=2.4)
    foot = smooth((84, -8), (112, -8), (124, -2), (112, 2), (84, 2), (84, -8), n=20)
    F.occ(foot, lo=1)
    F.wash(foot, figs_ag.SKIN_K, 0.42, lo=1)
    F.s(foot, w=2.2, lo=1)
    # the robe over hips and thighs
    robe = smooth((-30, -90), (-46, -50), (-40, -6), (-14, -2), (10, -40), (40, -70), (92, -80), (100, -70), (60, -56),
                  (30, -60), (34, -80), (-30, -90), n=60)
    F.occ(robe, lo=1)
    F.wash(robe, CRIMSON, 0.55, lo=1)
    F.s(smooth((-30, -90), (-46, -50), (-40, -6), (-14, -2)), w=3.0, lo=1)
    F.s(smooth((30, -78), (60, -84), (92, -80), (100, -70)), w=3.0, lo=1)
    F.s(smooth((-14, -2), (10, -40), (40, -66), (98, -68)), w=2.0, a=0.6, lo=1)
    for p in rest:
        p['lo'] = p.get('lo', 0) + 1
    F.parts += rest
    hx, hy, rx, ry = 10, -240, 29, 33
    figs_ag._dark_beard(F, hx, hy, rx, ry, lo=4)
    figs_ag._crown(F, hx, hy, rx, ry, lo=5)
    return F


def cook(arm='hang', far_arm=None, stride=0.0, lift=(0.0, 0.0), eyes='open', mouth='flat', cloth=True):
    """the cook: stout, a plain cream tunic, a long clean white apron, a cloth over one shoulder; carries nothing"""
    F = person(dress='kurta', col=CREAM, col2=None, head='cap', hcol=CREAM, beard='grey', skin=SKIN_C, stride=stride,
               lift=lift, arm=arm, far_arm=far_arm, eyes=eyes, mouth=mouth, brow='soft', girth=1.22, who='tanzan')
    ap = smooth((-30, -200), (-34, -150), (-36, -60), (40, -58), (40, -150), (34, -200), (-30, -200), n=40)
    F.occ(ap, lo=2)
    F.wash(ap, APRON_W, 0.5, lo=2)
    F.s(ap, w=2.0, lo=2)
    F.s(seg((-28, -196), (32, -196)), w=1.6, a=0.7, lo=2)
    if cloth:
        cl = smooth((-14, -250), (6, -258), (20, -244), (18, -214), (8, -206), (2, -236), (-14, -250), n=30)
        F.occ(cl, lo=4)
        F.wash(cl, CLOTH, 0.6, lo=4)
        F.s(cl, w=1.8, lo=4)
    return F


TOWN = [((176, 150, 112), 'turban', (226, 214, 190)), ((150, 160, 130), 'cap', (236, 230, 214))]


def townsman(which=1, arm='push', far_arm='push', stride=0.0, lift=(0.0, 0.0)):
    """one of the two townsmen who shut the gate: a plain knee-length tunic, nothing carried"""
    col, head, hcol = TOWN[which - 1]
    return person(dress='kurta', col=col, col2=None, head=head, hcol=hcol, beard='short' if which == 1 else None,
                  skin=(196, 148, 108), stride=stride, lift=lift, arm=arm, far_arm=far_arm, who='ekido', girth=0.95)


# ------------------------------------------------------------------ props
def leaf_items(x, y, ang=0.0, s=1.0, L=60, a=1.0):
    """the one green banyan leaf: a pointed oval with a centre vein and a short stem"""
    c, s_ = math.cos(ang), math.sin(ang)
    P = smooth((-16, 0), (-6, -7), (8, -6), (18, 0), (8, 6), (-6, 7), (-16, 0), n=30) * s
    V = np.array([(-16, 0), (16, 0)], float) * s
    St = np.array([(-16, 0), (-23, 1)], float) * s
    T = lambda Q: np.stack([x + Q[:, 0] * c - Q[:, 1] * s_, y + Q[:, 0] * s_ + Q[:, 1] * c], 1)
    return [('f', T(P), a, L), ('w', T(P), LEAF, 0.9 * a, L), ('s', T(P), 1.8, a, L + 1), ('s', T(V), 1.0, 0.7 * a, L + 1),
            ('s', T(St), 1.6, a, L + 1)]
