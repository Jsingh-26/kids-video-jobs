"""People and props for The Same Kind of People (Wisdom Tales). Local coords: seat or feet at y=0, up is -y,
facing +x. Built on the Fig / place machinery of the earlier Wisdom Tales films (figs.py, figs_mg.py)."""
import math
import numpy as np
import figs
from figs import Fig, place, _face
import figs_mg
figs_mg.ARM_HANDS['finger'] = (60, -262)
from figs_mg import person, _arm, _hand, _beard, _headwear, _foot, ARM_HANDS, SKINS, CREAM, EARTH, NEEM, OCHRE, SAFF
from ink2 import seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot

# palette
SKIN_OLD = (214, 172, 132)
SKIN_GIRL = (226, 178, 136)
OLDROBE = (232, 222, 196)     # the old man's undyed cotton
OLDSHAWL = (176, 150, 112)    # his brown shawl
GIRLDRESS = (226, 128, 96)    # coral
GIRLSCARF = (238, 196, 92)
T1COL = (128, 122, 118)       # first traveller: cool grey-brown
T1LEG = (170, 162, 150)
T2COL = (196, 112, 70)        # second traveller: warm rust
T2LEG = (232, 220, 196)
BREAD = (214, 160, 92)
STALL = (200, 160, 110)
AWN1 = (214, 96, 80)
AWN2 = (246, 238, 220)
BAKER = (236, 230, 214)
GATEW = (226, 196, 150)
ROOFC = (196, 120, 86)
DOME = (236, 220, 190)


def _shift(F, n0, dx, dy):
    for p in F.parts[n0:]:
        p['P'] = p['P'] + np.array([dx, dy], float)


def seated(col=OLDROBE, col2=OLDSHAWL, skin=SKIN_OLD, head='turban', hcol=(224, 196, 146), beard='white',
           eyes='open', mouth='flat', brow='soft', arm='knee', who='ekido', staff=False, s_body=1.0):
    """a man sitting cross-legged on the ground, side view facing +x. Seat at y=0, head centre about (10, -238).
    arm: knee | reach | raise | point | chest | lap"""
    F = Fig()
    # ---- crossed legs: a low mound of cloth, near knee forward, a bare foot tucked in front
    legs = smooth((-30, -70), (-62, -48), (-70, -14), (-44, 2), (40, 4), (118, 2), (136, -14), (128, -36), (96, -54),
                  (50, -66), (30, -74))
    F.occ(legs)
    F.s(smooth((-30, -70), (-62, -48), (-70, -14), (-44, 2)), w=3.0)
    F.s(smooth((-44, 2), (40, 4), (118, 2), (136, -14), (128, -36), (96, -54)), w=3.0)
    F.s(smooth((-34, -28), (30, -22), (108, -18)), w=1.5, a=0.55)
    F.s(smooth((10, -60), (24, -40), (30, -14)), w=1.3, a=0.45)
    F.wash(legs, col, 0.5)
    foot = smooth((58, -46), (80, -54), (102, -50), (110, -40), (92, -34), (68, -36), (58, -46))
    F.occ(foot, lo=1)
    F.s(foot, w=2.4, lo=1)
    F.wash(foot, skin, 0.42, lo=1)
    # ---- torso: a loose kurta, shoulders at about -190
    back = smooth((-6, -200), (-26, -176), (-32, -130), (-32, -90), (-30, -66))
    front = smooth((26, -196), (36, -170), (40, -130), (40, -96), (44, -66))
    torso = np.vstack([back, smooth((-30, -66), (8, -60), (44, -66)), front[::-1], [(12, -206)]])
    F.occ(torso)
    F.s(back, w=3.0)
    F.s(front, w=3.0)
    F.wash(np.vstack([back, front[::-1]]), col, 0.5)
    # shawl over the far shoulder and across the chest
    sh1 = smooth((-12, -204), (-28, -170), (-34, -118))
    sh2 = smooth((6, -208), (22, -170), (36, -128), (40, -104))
    shp = np.vstack([sh1, smooth((-34, -118), (0, -108), (40, -104)), sh2[::-1]])
    F.occ(shp, lo=1)
    F.s(sh1, w=2.4, lo=1)
    F.s(sh2, w=2.4, lo=1)
    F.s(smooth((-34, -118), (0, -108), (40, -104)), w=2.0, lo=1)
    F.wash(shp, col2, 0.55, lo=1)
    # ---- near arm (the shared arm maker, moved down to a seated shoulder)
    n0 = len(F.parts)
    pose = {'knee': 'down', 'reach': 'reach', 'raise': 'finger', 'point': 'stick', 'chest': 'chest', 'lap': 'hold'}.get(arm, arm)
    _arm(F, pose, col, skin, lo=3)
    _shift(F, n0, 0, 58)
    if arm == 'raise':      # one finger raised in front of his chin
        hx, hy = ARM_HANDS['finger']
        F.s(smooth((hx + 10, hy + 52), (hx + 12, hy + 36), (hx + 13, hy + 24)), w=3.4, lo=4)
        F.s(arc(hx + 13, hy + 24, 3, 3, 180, 360), w=2.4, lo=4)
    if staff:
        F.s(smooth((-80, 0), (-72, -150), (-60, -300)), w=3.2, lo=-2)
        F.s(arc(-54, -306, 9, 8, 180, 360), w=2.6, lo=-2)
    # ---- neck and head
    n0 = len(F.parts)
    F.s(seg((4, -210), (4, -196)), w=2.2, g='head')
    F.s(seg((24, -212), (26, -198)), w=2.2, g='head')
    figs.SKIN = skin
    hx, hy, rx, ry = 10, -240, 29, 33
    _face(F, hx, hy, rx, ry, who, eyes, mouth, brow)
    figs.SKIN = (240, 206, 170)
    if beard:
        _beard(F, hx, hy, rx, ry, beard)
    if head:
        _headwear(F, hx, hy, rx, ry, head, hcol)
    for p in F.parts[n0:]:
        p['lo'] = max(p['lo'], 2)
    return F


OLD_NECK = (14, -206)


def old_man(eyes='open', mouth='flat', brow='soft', arm='knee'):
    return seated(eyes=eyes, mouth=mouth, brow=brow, arm=arm, staff=False)


def girl(eyes='open', mouth='flat', brow='soft', arm='knees', bread=False, look=0.0):
    """a girl of about eight sitting with her knees drawn up, side view facing +x. Seat at y=0.
    arm: knees | point | bread (holding half a loaf on her knees)"""
    F = Fig()
    skin = SKIN_GIRL
    # feet and shins up to the knees
    _foot(F, 78, 0.0, skin)
    shin = np.array([(70, -4), (92, -4), (88, -96), (66, -100)])
    F.occ(shin)
    F.s(seg((70, -4), (64, -98)), w=2.4)
    F.s(seg((92, -4), (88, -96)), w=2.4)
    F.wash(shin, GIRLDRESS, 0.5)
    # thigh from hip to knee, skirt over it
    thigh = smooth((-26, -6), (20, -18), (70, -92), (88, -104), (80, -118), (40, -104), (-20, -72), (-30, -40), (-26, -6))
    F.occ(thigh, lo=1)
    F.s(smooth((-26, -6), (20, -14), (60, -60), (88, -98)), w=2.8, lo=1)
    F.s(smooth((80, -118), (40, -104), (-6, -84)), w=2.8, lo=1)
    F.s(smooth((10, -40), (40, -60), (66, -88)), w=1.3, a=0.5, lo=1)
    F.wash(thigh, GIRLDRESS, 0.55, lo=1)
    # torso, leaning a little forward
    back = smooth((-10, -186), (-24, -160), (-30, -110), (-30, -60), (-26, -10))
    front = smooth((18, -184), (26, -160), (28, -120), (22, -90))
    torso = np.vstack([back, [(-20, -10), (20, -80)], front[::-1]])
    F.occ(torso)
    F.s(back, w=2.8)
    F.s(front, w=2.8)
    F.wash(np.vstack([back, front[::-1]]), GIRLDRESS, 0.55)
    # scarf (dupatta) round the neck, ends behind
    sc = smooth((-14, -184), (4, -176), (24, -182))
    F.s(sc, w=4.0, lo=2)
    F.wash(np.vstack([sc + (0, -4), (sc + (0, 6))[::-1]]), GIRLSCARF, 0.7, lo=2)
    F.s(smooth((-14, -182), (-30, -150), (-36, -112)), w=2.2, lo=-1)
    # arm
    if arm == 'point':
        up = smooth((4, -176), (26, -150), (60, -150), (104, -164))
        F.s(up, w=2.6, lo=3)
        F.s(up + (0, 12), w=2.6, lo=3)
        F.wash(np.vstack([up, (up + (0, 12))[::-1]]), skin, 0.45, lo=3)
        F.s(seg((104, -164), (124, -170)), w=2.6, lo=3)        # the pointing finger
        F.s(ell(104, -158, 7, 7), w=2.2, lo=3)
        F.wash(ellpoly(104, -158, 7, 7), skin, 0.45, lo=3)
    else:
        hx, hy = (78, -112) if arm != 'bread' else (92, -118)
        up = smooth((4, -176), (10, -140), (40, -118), (hx, hy))
        F.s(up, w=2.6, lo=3)
        F.s(smooth((14, -176), (22, -144), (46, -128), (hx, hy - 10)), w=2.6, lo=3)
        F.wash(np.vstack([up, smooth((14, -176), (22, -144), (46, -128), (hx, hy - 10))[::-1]]), skin, 0.45, lo=3)
        F.s(ell(hx + 4, hy - 4, 8, 7), w=2.2, lo=3)
        F.wash(ellpoly(hx + 4, hy - 4, 8, 7), skin, 0.45, lo=3)
    if bread:
        B = ellpoly(102, -130, 20, 14, 24)
        F.occ(B, lo=4)
        F.s(arc(102, -130, 20, 14, 120, 420), w=2.4, lo=4)
        F.s(seg((84, -126), (90, -142)), w=1.6, a=0.8, lo=4)    # the broken edge
        F.wash(B, BREAD, 0.7, lo=4)
    # head: round, a plait down the back, hair parted
    n0 = len(F.parts)
    hx, hy, rx, ry = 6, -222, 25, 28
    figs.SKIN = skin
    _face(F, hx, hy, rx, ry, 'tanzan', eyes, mouth, brow)
    figs.SKIN = (240, 206, 170)
    hair = smooth((hx + rx * 0.62, hy - ry * 0.92), (hx - rx * 0.1, hy - ry * 1.12), (hx - rx * 0.98, hy - ry * 0.5),
                  (hx - rx * 1.0, hy + ry * 0.4), (hx - rx * 0.5, hy + ry * 0.1), (hx - rx * 0.2, hy - ry * 0.3),
                  (hx + rx * 0.3, hy - ry * 0.62), (hx + rx * 0.62, hy - ry * 0.92))
    F.occ(hair)
    F.ink(hair, a=0.8)
    F.s(hair, w=2.0)
    pl = [(hx - rx * 0.9, hy + ry * 0.3 + k * 13) for k in range(5)]
    for k, (px, py) in enumerate(pl):
        F.s(ell(px - 2 * (k % 2), py, 7, 8), w=1.8, lo=-1)
        F.ink(ellpoly(px - 2 * (k % 2), py, 6, 7, 12), a=0.7, lo=-1)
    F.s(seg((pl[-1][0], pl[-1][1] + 8), (pl[-1][0] - 2, pl[-1][1] + 18)), w=1.6, lo=-1)
    F.wash(ellpoly(pl[-1][0], pl[-1][1] + 12, 4, 4), (220, 70, 80), 0.8, lo=-1)   # ribbon
    for p in F.parts[n0:]:
        p['lo'] = max(p['lo'], 2) if p['lo'] >= 0 else p['lo']
        p['g'] = 'head'
    return F


GIRL_NECK = (8, -194)


def traveller(which=1, stride=0.0, lift=(0.0, 0.0), eyes='open', mouth='flat', brow='soft', arm='side', far_arm=None, bread=None):
    """which 1: the scowling one, grey-brown, bundle on a stick over the shoulder.
    which 2: the smiling one, rust, a shoulder bag and a walking staff."""
    if which == 1:
        F = person('kurta', T1COL, T1LEG, 'turban', (150, 140, 130), 'short', SKINS[3], stride, lift, arm, eyes, mouth,
                   brow, False, False, who='ekido', girth=0.9, far_arm=far_arm)
        # bundle on a stick over the far shoulder (behind the body)
        st = smooth((-6, -250), (-60, -226), (-118, -200))
        F.s(st, w=3.0, lo=-2)
        bx, by = -126, -186
        B = smooth((bx - 26, by - 8), (bx - 20, by - 30), (bx + 4, by - 34), (bx + 22, by - 20), (bx + 20, by + 10),
                   (bx - 6, by + 20), (bx - 26, by + 10), (bx - 26, by - 8))
        F.occ(B, lo=-2)
        F.s(B, w=2.4, lo=-2)
        F.s(smooth((bx - 4, by - 36), (bx + 4, by - 48), (bx + 12, by - 40)), w=2.0, lo=-2)
        F.wash(B, (150, 140, 120), 0.6, lo=-2)
        return F
    F = person('dhoti', T2COL, T2LEG, 'turban', (232, 170, 80), 'short', SKINS[0], stride, lift, arm, eyes, mouth, brow,
               arm in ('stick',), False, who='tanzan', girth=1.0, far_arm=far_arm)
    # shoulder bag hanging at the hip on the far side
    strap = smooth((-4, -252), (-20, -200), (-34, -150))
    F.s(strap, w=2.2, lo=1)
    bag = smooth((-52, -152), (-14, -156), (-12, -112), (-30, -100), (-54, -112), (-52, -152))
    F.occ(bag, lo=1)
    F.s(bag, w=2.4, lo=1)
    F.s(seg((-52, -138), (-14, -140)), w=1.6, lo=1)
    F.wash(bag, (160, 120, 80), 0.6, lo=1)
    if bread:              # a round loaf (or half of one) in the near hand
        hx, hy = ARM_HANDS[arm]
        bx, by = hx + 14, hy - 16
        P = ellpoly(bx, by, 28, 20, 28) if bread == 'whole' else np.vstack([arc(bx, by, 28, 20, -90, 90, 16), [(bx - 2, by + 6), (bx + 3, by - 6)]])
        F.occ(P, lo=5)
        F.s(np.vstack([P, P[:1]]), w=2.4, lo=5)
        F.wash(P, BREAD, 0.75, lo=5)
        if bread == 'whole':
            F.s(arc(bx, by + 3, 14, 6, 200, 340), w=1.4, a=0.6, lo=5)
        _hand(F, hx + 2, hy, SKINS[0], grip=True, lo=6)
    return F


def baker(eyes='down', mouth='flat', brow='soft', bow=0.0, arm='lift'):
    """the baker standing behind his counter (only the top half shows over it)"""
    return person('kurta', BAKER, BAKER, 'cap', (246, 242, 230), 'grey', SKINS[2], 0.0, (0.0, 0.0), arm, eyes, mouth,
                  brow, False, False, who='tanzan', girth=1.15)


# ------------------------------------------------------------------ props
def big_tree(sk, x, y, h=560, a=1.0, wash=0.55, col=(112, 152, 92), shade=True):
    """a wide old shade tree (banyan-like): thick trunk, a few hanging roots, a broad rounded canopy"""
    s = h / 560
    rng = np.random.default_rng(31)
    tr1 = smooth((x - 46 * s, y + 4), (x - 30 * s, y - 120 * s), (x - 40 * s, y - 250 * s), (x - 70 * s, y - 330 * s))
    tr2 = smooth((x + 46 * s, y + 4), (x + 30 * s, y - 120 * s), (x + 36 * s, y - 240 * s), (x + 80 * s, y - 330 * s))
    trunk = np.vstack([tr1, tr2[::-1]])
    sk.occ(trunk)
    sk.add(tr1, w=3.4, a=a)
    sk.add(tr2, w=3.4, a=a)
    for k in range(4):
        x0 = x - 24 * s + k * 16 * s
        sk.add(smooth((x0, y - 20 * s), (x0 + rng.uniform(-6, 6) * s, y - 120 * s), (x0 + rng.uniform(-8, 8) * s, y - 220 * s)),
               w=1.4, a=0.5 * a, dur=0.08, adv=0.4)
    sk.wash(trunk, (150, 118, 88), 0.5)
    # roots spreading on the ground
    for dx, L in ((-46, -70), (-30, -40), (46, 80), (30, 50)):
        sk.add(smooth((x + dx * s, y), (x + (dx + L * 0.5) * s, y + 6), (x + (dx + L) * s, y + 4)), w=2.4, a=a)
    # main boughs
    for (bx, by, ex, ey) in ((-40, -250, -230, -360), (-60, -310, -120, -430), (36, -240, 240, -350), (70, -310, 150, -440)):
        sk.add(smooth((x + bx * s, y + by * s), (x + (bx + ex) / 2 * s, y + (by + ey) / 2 * s - 20 * s), (x + ex * s, y + ey * s)),
               w=2.8, a=a)
    # hanging aerial roots
    for hx in (-200, -150, 180, 230):
        top = y - 330 * s
        sk.add(smooth((x + hx * s, top), (x + (hx + 4) * s, top + 90 * s), (x + (hx - 2) * s, top + 170 * s + rng.uniform(-20, 20) * s)),
               w=1.4, a=0.6 * a, dur=0.2, adv=0.5)
    # canopy: overlapping rounded lobes
    blobs = [(-40, -560, 130, 70), (110, -560, 110, 60), (-110, -470, 170, 110), (60, -480, 170, 110), (-250, -400, 140, 90),
             (220, -410, 150, 95), (-170, -330, 110, 60), (160, -330, 120, 60), (0, -370, 170, 80)]
    base = sk.layer
    for bi, (bx, by, rx, ry) in enumerate(blobs):
        sk.on(base + 1 + bi)
        cx, cy = x + bx * s, y + by * s
        n = 13
        P = []
        for k in range(n + 1):
            t = 2 * math.pi * k / n
            r = 1 + 0.1 * math.sin(3 * t + rng.uniform(0, 6)) + 0.05 * math.sin(7 * t)
            P.append((cx + rx * s * r * math.cos(t), cy + ry * s * r * math.sin(t)))
        P = smooth(*P)
        sk.occ(P)
        sk.add(P, w=2.2, a=a)
        sk.wash(P, col, wash)
        for k in range(7):
            px, py = cx + rng.uniform(-0.6, 0.6) * rx * s, cy + rng.uniform(-0.5, 0.5) * ry * s
            sk.add(arc(px, py, 8 * s, 5 * s, 200, 340, 8), w=1.2, a=0.5 * a, dur=0.03, adv=0.3)
    sk.on(base)


def shade_pool(sk, cx, y, rx, ry, col=(110, 130, 165), a=0.4, n=4):
    """the soft blue-grey pool of shade under the tree: nested ellipses, darkest in the middle"""
    for k in range(n):
        f = 1 - 0.18 * k
        sk.wash(ellpoly(cx, y, rx * f, ry * f, 48), col, a / n)


def town(sk, x, y, s=1.0, a=1.0, gate_col=GATEW, seed=4, warm=0.0):
    """a small walled town: a low wall with an arched gate at (x, y) (ground line), flat roofs and two domes behind"""
    rng = np.random.default_rng(seed)
    X = lambda px: x + px * s
    Y = lambda py: y + py * s
    # houses behind the wall
    blocks = [(-560, 210, 150, 'flat'), (-400, 260, 120, 'flat'), (-260, 240, 130, 'dome'), (-110, 300, 150, 'flat'),
              (60, 280, 120, 'flat'), (200, 330, 150, 'dome'), (360, 250, 130, 'flat'), (500, 220, 150, 'flat')]
    for (bx, bh, bw, kind) in blocks:
        P = np.array([(X(bx), Y(-120)), (X(bx), Y(-bh)), (X(bx + bw), Y(-bh)), (X(bx + bw), Y(-120))])
        sk.occ(P)
        sk.add(P, w=2.2 * s ** 0.5, a=a)
        sk.add(seg((X(bx - 6), Y(-bh)), (X(bx + bw + 6), Y(-bh))), w=2.4 * s ** 0.5, a=a)
        sk.wash(P, (236, 214, 176), 0.45)
        for wk in range(2):
            wx = bx + bw * (0.25 + 0.4 * wk)
            wy = -bh + 40
            win = np.array([(X(wx), Y(wy)), (X(wx + 18), Y(wy)), (X(wx + 18), Y(wy + 26)), (X(wx), Y(wy + 26))])
            sk.add(np.vstack([win, win[:1]]), w=1.6 * s ** 0.5, a=a, dur=0.08, adv=0.4)
        if kind == 'dome':
            cx = bx + bw / 2
            D = np.vstack([arc(X(cx), Y(-bh), bw * 0.42 * s, bw * 0.5 * s, 180, 360, 30)])
            sk.occ(np.vstack([D, [(X(cx + bw * 0.42), Y(-bh)), (X(cx - bw * 0.42), Y(-bh))]]))
            sk.add(D, w=2.2 * s ** 0.5, a=a)
            sk.add(seg((X(cx), Y(-bh - bw * 0.5)), (X(cx), Y(-bh - bw * 0.5 - 24))), w=1.8 * s ** 0.5, a=a)
            sk.wash(np.vstack([D, [(X(cx + bw * 0.42), Y(-bh)), (X(cx - bw * 0.42), Y(-bh))]]), DOME, 0.55)
    # the wall with crenels
    wall = np.array([(X(-620), Y(0)), (X(-620), Y(-150)), (X(680), Y(-150)), (X(680), Y(0))])
    sk.occ(wall)
    top = [(X(-620), Y(-150))]
    for k in range(26):
        x0 = -620 + k * 50
        top += [(X(x0), Y(-150)), (X(x0), Y(-170)), (X(x0 + 26), Y(-170)), (X(x0 + 26), Y(-150))]
    top += [(X(680), Y(-150))]
    sk.add(np.array(top), w=2.2 * s ** 0.5, a=a)
    sk.add(seg((X(-620), Y(0)), (X(680), Y(0))), w=2.2 * s ** 0.5, a=a)
    sk.wash(np.array([(X(-620), Y(0)), (X(-620), Y(-160)), (X(680), Y(-160)), (X(680), Y(0))]), gate_col, 0.5)
    # gate: a taller block with a pointed arch
    G = np.array([(X(-110), Y(0)), (X(-110), Y(-250)), (X(110), Y(-250)), (X(110), Y(0))])
    sk.occ(G)
    sk.add(G, w=2.8 * s ** 0.5, a=a)
    sk.add(seg((X(-122), Y(-250)), (X(122), Y(-250))), w=2.8 * s ** 0.5, a=a)
    for k in range(5):
        x0 = -110 + k * 46
        sk.add(np.array([(X(x0), Y(-250)), (X(x0), Y(-270)), (X(x0 + 26), Y(-270)), (X(x0 + 26), Y(-250))]), w=2.0 * s ** 0.5, a=a,
               dur=0.1, adv=0.4)
    sk.wash(G, gate_col, 0.6)
    arch = arch_poly(x, y, s)
    sk.add(arch, w=2.8 * s ** 0.5, a=a)
    return arch


def arch_poly(x, y, s=1.0):
    X = lambda px: x + px * s
    Y = lambda py: y + py * s
    return np.vstack([seg((X(-62), Y(0)), (X(-62), Y(-120))),
                      smooth((X(-62), Y(-120)), (X(-50), Y(-168)), (X(-20), Y(-196)), (X(0), Y(-206))),
                      smooth((X(0), Y(-206)), (X(20), Y(-196)), (X(50), Y(-168)), (X(62), Y(-120)))[1:],
                      seg((X(62), Y(-120)), (X(62), Y(0)))[1:]])


def stall(sk, x, y, s=1.0, a=1.0):
    """a bakery stall: counter, striped awning on two poles, round loaves stacked in baskets.
    (x, y): the middle of the counter's front edge at the ground"""
    X = lambda px: x + px * s
    Y = lambda py: y + py * s
    for px in (-300, 300):
        sk.add(seg((X(px), Y(0)), (X(px), Y(-430))), w=3.0, a=a)
    # awning: scalloped edge, stripes
    top = smooth((X(-330), Y(-430)), (X(0), Y(-470)), (X(330), Y(-430)))
    edge = []
    for k in range(13):
        x0 = -330 + k * 55
        edge.append(arc(X(x0 + 27.5), Y(-400), 27.5 * s, 18 * s, 180, 0, 10))
    edge = np.vstack(edge[::-1])
    awn = np.vstack([top, [(X(330), Y(-400))], edge, [(X(-330), Y(-400))]])
    sk.occ(awn)
    sk.add(top, w=2.6, a=a)
    sk.add(edge, w=2.2, a=a)
    sk.add(seg((X(-330), Y(-430)), (X(-330), Y(-400))), w=2.2, a=a)
    sk.add(seg((X(330), Y(-430)), (X(330), Y(-400))), w=2.2, a=a)
    sk.wash(awn, AWN2, 0.45)
    for k in range(6):
        x0 = -330 + k * 110
        S = np.array([(X(x0), Y(-432 - 30 * math.sin(math.pi * (x0 + 330) / 660))), (X(x0 + 55), Y(-436 - 30 * math.sin(math.pi * (x0 + 385) / 660))),
                      (X(x0 + 55), Y(-400)), (X(x0), Y(-400))])
        sk.wash(S, AWN1, 0.55)
    return awn


def counter(sk, x, y, s=1.0, a=1.0, loaves=True):
    X = lambda px: x + px * s
    Y = lambda py: y + py * s
    C = np.array([(X(-280), Y(0)), (X(-280), Y(-150)), (X(280), Y(-150)), (X(280), Y(0))])
    sk.occ(C)
    sk.add(np.vstack([C, C[:1]]), w=2.8, a=a)
    sk.add(seg((X(-296), Y(-150)), (X(296), Y(-150))), w=3.0, a=a)
    for k in range(6):
        sk.add(seg((X(-280 + k * 112), Y(-150)), (X(-280 + k * 112), Y(0))), w=1.2, a=0.45 * a, dur=0.06, adv=0.4)
    sk.wash(C, STALL, 0.55)
    if loaves:
        # baskets with loaves on the counter
        for bx in (-200, 150):
            bk = smooth((X(bx - 70), Y(-150)), (X(bx - 60), Y(-190)), (X(bx + 60), Y(-190)), (X(bx + 70), Y(-150)))
            sk.add(bk, w=2.2, a=a)
            sk.wash(np.vstack([bk, [(X(bx - 70), Y(-150))]]), (180, 140, 90), 0.5)
            for (lx, ly) in ((-36, -200), (0, -204), (36, -200), (-18, -226), (18, -226)):
                L = ellpoly(X(bx + lx), Y(ly), 22 * s, 15 * s, 22)
                sk.occ(L)
                sk.add(np.vstack([L, L[:1]]), w=2.0, a=a, dur=0.08, adv=0.5)
                sk.add(arc(X(bx + lx), Y(ly + 2), 12 * s, 6 * s, 200, 340, 8), w=1.2, a=0.6 * a, dur=0.04, adv=0.3)
                sk.wash(L, BREAD, 0.65)


def loaf_lines(x, y, s=1.0, ang=0.0, half=0):
    """a round loaf; half=+1/-1 draws only the right/left half with a broken edge"""
    if half == 0:
        P = ell(x, y, 30 * s, 22 * s)
    else:
        a0, a1 = (-90, 90) if half > 0 else (90, 270)
        P = np.vstack([arc(x, y, 30 * s, 22 * s, a0, a1, 24),
                       smooth((x, y + 22 * s * (1 if half > 0 else -1)), (x + 4 * s * half, y + 6 * s), (x - 3 * s * half, y - 8 * s),
                              (x, y - 22 * s * (1 if half > 0 else -1)))])
    return rot(P, (x, y), ang)


def head_bust(x, y, s=1.0, mood='plain', col=(200, 190, 170), f=1, seed=0):
    """a small head-and-shoulders, for the queue and the thought pictures"""
    lines = []
    lines.append(ell(x, y, 16 * s, 18 * s))
    sh = smooth((x - 30 * s, y + 52 * s), (x - 24 * s, y + 26 * s), (x, y + 20 * s), (x + 24 * s, y + 26 * s), (x + 30 * s, y + 52 * s))
    lines.append(sh)
    ex = 6 * s * f
    if mood == 'sharp':        # narrowed eyes glancing sideways, a hard mouth
        lines.append(seg((x - 9 * s + ex * 0.3, y - 4 * s), (x - 1 * s + ex * 0.3, y - 2 * s)))
        lines.append(seg((x + 3 * s + ex * 0.3, y - 2 * s), (x + 11 * s + ex * 0.3, y - 4 * s)))
        lines.append(seg((x - 6 * s, y + 9 * s), (x + 6 * s, y + 8 * s)))
        lines.append(seg((x - 10 * s, y - 10 * s), (x - 2 * s, y - 7 * s)))
        lines.append(seg((x + 2 * s, y - 7 * s), (x + 10 * s, y - 10 * s)))
    elif mood == 'kind':
        lines.append(arc(x - 5 * s, y - 2 * s, 4 * s, 3 * s, 200, 340, 8))
        lines.append(arc(x + 6 * s, y - 2 * s, 4 * s, 3 * s, 200, 340, 8))
        lines.append(arc(x, y + 5 * s, 7 * s, 5 * s, 20, 160, 10))
    else:
        lines.append(ell(x - 5 * s, y - 2 * s, 1.5 * s, 1.5 * s))
        lines.append(ell(x + 6 * s, y - 2 * s, 1.5 * s, 1.5 * s))
    return lines, np.vstack([ellpoly(x, y, 16 * s, 18 * s), sh[::-1]])
