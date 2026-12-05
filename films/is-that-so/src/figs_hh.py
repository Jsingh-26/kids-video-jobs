"""People for Heaven and Hell (Wisdom Tales, a Zen story). Local coords: feet (or seat) at y=0, up is -y,
facing +x. Built on the Fig / place machinery of the earlier Wisdom Tales films (figs.py, figs_mg.py, figs_tp.py).

master: Hakuin, an old Zen master (grey koromo, ochre kesa), seated on the temple veranda or standing.
samurai: a proud warrior in kimono and hakama with two swords; the long sword can be in its scabbard, half drawn,
raised overhead, or sliding home again (out = 0..1 along the scabbard line)."""
import math
import numpy as np
import figs
from figs import Fig, place, _face, _sandal
from figs_tp import seated, _shift
from ink2 import seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot

# palette
ROBE = (150, 146, 140)          # the master's grey-black koromo, washed thin
KESA = (214, 150, 62)           # his ochre stole
SKIN_M = (226, 190, 152)        # the master, old and pale
SKIN_S = (222, 176, 132)        # the samurai, weathered
S_KIMONO = (112, 92, 128)       # samurai kimono: dusk plum
S_HAKAMA = (70, 82, 120)        # hakama: deep indigo
S_OBI = (160, 72, 64)           # obi: dark red
SAYA = (40, 36, 40)             # black lacquer scabbard
TSUKA = (230, 224, 206)         # hilt wrap: pale silk
STEEL = (196, 206, 216)
HAIR = (30, 28, 32)

# the scabbard line: mouth at the front of the obi, running back and down
MOUTH = np.array([34.0, -150.0])
SDIR = np.array([-0.93, 0.36]) / math.hypot(0.93, 0.36)        # from the mouth toward the scabbard's end
BLADE, HILT, SAYA_L = 150.0, 50.0, 150.0


def _limb(F, sx, sy, hx, hy, col, skin, w=16, lo=3, L1=76.0, L2=62.0, up=None, grip=True, hand=True, sc=1.0,
          elbow=None):
    """an arm in a kimono sleeve from the shoulder (sx, sy) to the hand (hx, hy).
    The elbow comes from a two-bone fit; up=True bends it upward, elbow='back' puts it behind the body (a relaxed hand
    on the hilt). The sleeve is drawn as one soft curve through the elbow, never two straight pieces with a corner:
    stiff right-angle arms read as a robot (Jaspreet, Dec 4)."""
    dx, dy = hx - sx, hy - sy
    d = max(1.0, math.hypot(dx, dy))
    d2 = min(d, L1 + L2 - 1)
    a = math.atan2(dy, dx)
    c = (L1 * L1 + d2 * d2 - L2 * L2) / (2 * L1 * d2)
    b = math.acos(max(-1, min(1, c)))
    if elbow == 'back':     # the elbow behind the body (smaller x)
        b = b if math.cos(a + b) <= math.cos(a - b) else -b
    elif up is None:        # the natural elbow: whichever bend hangs lower
        b = b if math.sin(a + b) >= math.sin(a - b) else -b
    else:
        b = -b if up else b
    ex, ey = sx + L1 * math.cos(a + b), sy + L1 * math.sin(a + b)
    S, E, H = np.array([sx, sy], float), np.array([ex, ey], float), np.array([hx, hy], float)
    C = 2 * E - (S + H) / 2                        # a quadratic through the elbow at its middle: one soft arc
    t = np.linspace(0, 1, 26)[:, None]
    P = (1 - t) ** 2 * S + 2 * (1 - t) * t * C + t ** 2 * H
    D = 2 * (1 - t) * (C - S) + 2 * t * (H - C)
    N = np.stack([-D[:, 1], D[:, 0]], 1) / np.maximum(1e-6, np.linalg.norm(D, axis=1))[:, None]
    wd = (w * (1.0 - 0.22 * t[:, 0]) * (1.0 + 0.08 * np.sin(np.pi * t[:, 0])))[:, None]   # a soft sleeve, narrower at the cuff
    upl = P + N * wd
    lol = (P - N * wd)[::-1]
    sl = np.vstack([upl, lol])
    F.occ(sl, lo=lo)
    F.s(upl, w=2.6, lo=lo)
    F.s(lol, w=2.6, lo=lo)
    F.s(seg(upl[-1], lol[0]), w=1.8, lo=lo)
    F.wash(sl, col, 0.5, lo=lo)
    if hand:
        _fist(F, hx, hy, skin, lo=lo, grip=grip, sc=sc)
    return (ex, ey)


def _fist(F, x, y, col, lo=3, grip=True, sc=1.0):
    P = ellpoly(x + 4 * sc, y, 12 * sc, 10 * sc)
    F.occ(P, lo=lo)
    F.s(smooth((x - 7 * sc, y - 8 * sc), (x + 8 * sc, y - 11 * sc), (x + 16 * sc, y - 3 * sc), (x + 14 * sc, y + 8 * sc),
               (x - 4 * sc, y + 9 * sc), (x - 8 * sc, y + 1 * sc)), w=2.2, lo=lo)
    if grip:
        for k in range(3):
            F.s(arc(x + 13 * sc, y - 5 * sc + k * 5 * sc, 3.2 * sc, 2.4 * sc, 270, 450), w=1.3, a=0.75, lo=lo)
    else:
        F.s(seg((x + 2 * sc, y + 2 * sc), (x + 13 * sc, y + 2 * sc)), w=1.2, a=0.7, lo=lo)
    F.wash(P, col, 0.45, lo=lo)


def _blade(F, base, dirv, length, lo, glint=0.0):
    """a katana blade from the guard (base) along dirv: a slim, slightly curved shape"""
    base = np.asarray(base, float)
    d = np.asarray(dirv, float) / max(1e-6, np.linalg.norm(dirv))
    n = np.array([-d[1], d[0]])
    curve = 7.0
    pts_a, pts_b = [], []
    for k in range(13):
        t = k / 12
        c = curve * math.sin(math.pi * t * 0.9) * t
        wd = 4.8 * (1 - 0.35 * t)
        p = base + d * length * t + n * c
        pts_a.append(p + n * wd)
        pts_b.append(p - n * wd * 0.7)
    tip = base + d * (length + 14) + n * (curve * 0.4)
    P = np.vstack([pts_a, [tip], pts_b[::-1]])
    F.occ(P, lo=lo)
    F.s(np.vstack([pts_a, [tip]]), w=2.0, lo=lo)
    F.s(np.vstack([pts_b, [tip]]), w=2.4, lo=lo)
    F.s(np.array([p - n * 0.8 for p in pts_a[1:]]), w=0.9, a=0.5, lo=lo)       # the temper line
    F.wash(P, STEEL, 0.55 + 0.35 * glint, lo=lo)


def _hilt(F, guard, dirv, lo, tsuba=True):
    """guard at `guard`, hilt running along -dirv (toward the hands); returns the far end of the hilt"""
    g = np.asarray(guard, float)
    d = np.asarray(dirv, float) / max(1e-6, np.linalg.norm(dirv))
    n = np.array([-d[1], d[0]])
    e = g - d * HILT
    P = np.array([g + n * 6, e + n * 5.5, e - n * 5.5, g - n * 6])
    F.occ(P, lo=lo)
    F.s(np.vstack([P, P[:1]]), w=2.2, lo=lo)
    F.wash(P, TSUKA, 0.7, lo=lo)
    for k in range(1, 6):                                        # the diamond wrap
        q = g - d * HILT * k / 6
        F.s(np.array([q + n * 5.5, q - d * 4 - n * 5.5]), w=1.2, a=0.7, lo=lo)
    F.s(np.array([e + n * 6.5, e - d * 3 + n * 6, e - d * 3 - n * 6, e - n * 6.5]), w=2.4, lo=lo)   # pommel cap
    if tsuba:
        T = ellpoly(g[0], g[1], 6, 14 if abs(d[0]) > 0.5 else 13, 20)
        T = (T - g) @ np.array([[d[0], d[1]], [-d[1], d[0]]]) * np.array([1.0, 1.0]) + g if False else T
        F.occ(ellpoly(g[0], g[1], 11, 11, 20), lo=lo)
        F.s(ell(g[0], g[1], 11, 11), w=2.2, lo=lo)
        F.ink(ellpoly(g[0], g[1], 9.5, 9.5, 20), lo=lo, a=0.85)
    return e


def _scabbard(F, lo, empty=False, short=False):
    """the scabbard pushed through the obi: from the mouth backward and down"""
    L = SAYA_L * (0.62 if short else 1.0)
    m = MOUTH + (np.array([-6.0, 10.0]) if short else 0)
    d = SDIR
    n = np.array([-d[1], d[0]])
    e = m + d * L
    P = np.array([m + n * 5, e + n * 4, e + d * 5, e - n * 4, m - n * 5])
    F.occ(P, lo=lo)
    F.s(P, w=2.4, lo=lo)
    F.s(seg(m + n * 5, m - n * 5), w=2.2, lo=lo)
    F.ink(P, lo=lo, a=0.6)
    F.wash(P, SAYA, 0.4, lo=lo)
    return m


def samurai(stride=0.0, lift=(0.0, 0.0), eyes='open', mouth='flat', brow='stern', arms='rest', out=0.0,
            glint=0.0, col=S_KIMONO, hakama=S_HAKAMA, hem_sway=0.0, flush=0.0, arm_col=None, tremor=0.0, swords=True):
    """a samurai standing, side view facing +x. arms:
    rest   - near hand resting on the hilt, the sword in its scabbard
    fist   - near hand clenched at his side
    grip   - near hand gripping the hilt, about to draw
    draw   - the sword out by `out` (0 in the scabbard .. 1 fully out), near hand on the hilt
    raise  - the sword held up over his head in both hands, blade pointing up and back
    sheathe- same as draw (use out going 1 -> 0)
    low    - the sword held low in front, point down (anger draining)
    side   - both arms hanging, sword sheathed (for a bow)
    flush: 0..1 red heat in the face (anger)"""
    F = Fig()
    st = stride
    skin = SKIN_S
    acol = arm_col or col
    # far arm first (behind everything) for the two-handed raise
    if arms == 'raise':
        _limb(F, 0, -244, 30 + 3.0 * tremor, -356 + 1.5 * tremor, acol, skin, w=15, lo=-3, up=False)
    elif arms == 'low':
        pass
    # ---- feet (tabi and sandals)
    xb, xf = -12 - 26 * st, 18 + 26 * st
    _sandal(F, xb, lift[0])
    _sandal(F, xf, lift[1])
    for x, l in ((xb, lift[0]), (xf, lift[1])):
        F.wash(np.array([(x - 12, -3 - l), (x + 16, -4 - l), (x + 12, -16 - l), (x - 8, -16 - l)]), (240, 238, 230), 0.6)
    # ---- hakama: wide pleated trousers from the obi to the ankles, split in a stride
    hb, hf = -58 - 14 * st + hem_sway, 62 + 16 * st + hem_sway
    back = smooth((-26, -150), (-40, -100), (-52, -50), (hb, -14))
    front = smooth((38, -150), (48, -100), (58, -50), (hf, -14))
    hem = smooth((hb, -14), ((hb + hf) / 2, -8), (hf, -14))
    hk = np.vstack([back, hem, front[::-1]])
    F.occ(hk)
    F.s(back, w=3.2)
    F.s(front, w=3.2)
    F.s(hem, w=3.0)
    for k, x0 in enumerate((-12, 2, 16, 28)):                     # pleats
        F.s(smooth((x0, -146), (x0 - 4 + 2 * k, -80), (x0 - 10 + 8 * k + 8 * st * (k - 1.5), -18)), w=1.5, a=0.7)
    if abs(st) > 0.15:                                            # the split between the legs
        F.s(smooth((6, -60), (6 + 4 * st, -36), (8 + 8 * st, -14)), w=1.8, a=0.8)
    F.wash(hk, hakama, 0.58)
    # ---- kimono torso
    tb = smooth((-6, -256), (-28, -214), (-30, -170), (-26, -148))
    tf = smooth((30, -250), (40, -210), (42, -170), (38, -148))
    torso = np.vstack([tb, smooth((-26, -148), (6, -144), (38, -148)), tf[::-1], [(12, -262)]])
    F.occ(torso)
    F.s(tb, w=3.2)
    F.s(tf, w=3.2)
    F.wash(np.vstack([tb, tf[::-1]]), col, 0.55)
    # crossed collar (white under-collar showing)
    c1 = smooth((6, -262), (20, -232), (34, -204))
    c2 = smooth((14, -264), (28, -236), (40, -212))
    F.s(c1, w=2.2)
    F.s(c2, w=1.8)
    F.wash(np.vstack([c1, c2[::-1]]), (246, 244, 236), 0.9)
    F.s(smooth((-4, -250), (-2, -230), (2, -214)), w=1.4, a=0.6)
    # family crest on the chest
    F.s(ell(-6, -222, 8, 8), w=1.6, a=0.85)
    F.s(seg((-12, -222), (0, -222)), w=1.2, a=0.8)
    F.s(seg((-6, -228), (-6, -216)), w=1.2, a=0.8)
    # obi
    ob = np.array([(-28, -168), (40, -170), (42, -146), (-28, -144)])
    F.occ(ob, lo=1)
    F.s(seg((-28, -168), (40, -170)), w=2.4, lo=1)
    F.s(seg((-28, -144), (42, -146)), w=2.4, lo=1)
    F.wash(ob, S_OBI, 0.6, lo=1)
    # ---- the swords at the hip: the short sword always sheathed, the long one by pose
    if not swords:
        arms = 'none' if arms == 'side' else arms
    if swords:
        _scabbard(F, 2, short=True)
    F_ = _hilt(F, MOUTH + np.array([-6.0, 10.0]) - SDIR * 2, SDIR, 2, tsuba=True) if False else None
    sm = MOUTH + np.array([-6.0, 10.0])
    if swords:
        _hilt_short(F, sm, 2)
    m = _scabbard(F, 3) if swords else MOUTH
    if arms in ('rest', 'fist', 'grip', 'side', 'chest'):
        e = _hilt(F, m - SDIR * 2, SDIR, 4)
    elif arms in ('draw', 'sheathe'):
        k = max(0.0, min(1.0, out))
        # the blade slides out along the scabbard line, then (past 0.85) swings up to point forward
        guard = m - SDIR * (2 + BLADE * k)
        dirv = SDIR.copy()
        if k > 0.85:
            q = (k - 0.85) / 0.15
            ang = q * math.radians(150)
            dirv = rot(np.array([SDIR]), (0, 0), ang)[0]
        if k > 0.02:
            vis = BLADE * k if k <= 0.85 else BLADE
            _blade(F, guard, dirv, vis if k <= 0.85 else BLADE, lo=4, glint=glint)
        e = _hilt(F, guard, dirv, 5)
    # ---- near arm (soft curves; the hand sits ON the hilt, the hilt running through the fist)
    hilt_at = lambda f: MOUTH - SDIR * (HILT * f) + np.array([-4.0, 0.0])
    if arms in ('rest', 'chest'):          # relaxed: hand resting on the hilt, elbow easy and a little back
        hand = hilt_at(0.62 if arms == 'rest' else 0.8)
        _limb(F, 12, -244, hand[0], hand[1], acol, skin, w=16, lo=6, grip=True, elbow='back')
    elif arms in ('side', 'none'):         # hanging, a slight natural bend
        _limb(F, 12, -244, 20, -110, acol, skin, w=16, lo=6, grip=False)
    elif arms == 'fist':
        _limb(F, 12, -244, 26, -112, acol, skin, w=16, lo=6, grip=True)
    elif arms == 'grip':                   # tight on the hilt near the guard, about to draw
        hand = hilt_at(0.38)
        _limb(F, 12, -244, hand[0], hand[1], acol, skin, w=16, lo=6, grip=True, elbow='back')
    elif arms in ('draw', 'sheathe'):
        k = max(0.0, min(1.0, out))
        guard = m - SDIR * (2 + BLADE * k)
        dirv = SDIR if k <= 0.85 else rot(np.array([SDIR]), (0, 0), (k - 0.85) / 0.15 * math.radians(150))[0]
        hand = guard - dirv / np.linalg.norm(dirv) * (HILT * 0.45) + np.array([-4.0, 0.0])
        _limb(F, 12, -244, hand[0], hand[1], acol, skin, w=16, lo=6, grip=True)
    elif arms == 'raise':
        g = np.array([34.0 + 3.0 * tremor, -372.0 + 1.5 * tremor])
        dirv = np.array([-0.42 + 0.02 * tremor, -1.0])
        _blade(F, g, dirv, BLADE, lo=-2, glint=glint)
        _hilt(F, g, dirv, 5)
        _limb(F, 12, -244, 36 + 3.0 * tremor, -350 + 1.5 * tremor, acol, skin, w=16, lo=6, up=False)
    elif arms == 'low':        # held at his side, the point down and a little back, toward the ground behind him
        g = np.array([30.0, -118.0])
        dirv = np.array([-0.22, 1.0])
        _blade(F, g, dirv, BLADE * 0.72, lo=4, glint=glint)
        _hilt(F, g, dirv, 5)
        hand = g - dirv / np.linalg.norm(dirv) * (HILT * 0.45) + np.array([-4.0, 0.0])
        _limb(F, 12, -244, hand[0], hand[1], acol, skin, w=16, lo=6)
    # ---- neck and head: shaved crown, topknot, dark hair at the back and sides
    n0 = len(F.parts)
    F.s(seg((2, -268), (2, -254)), w=2.4, g='head')
    F.s(seg((24, -270), (26, -256)), w=2.4, g='head')
    figs.SKIN = skin
    hx, hy, rx, ry = 10, -298, 29, 34
    _face(F, hx, hy, rx, ry, 'ekido', eyes, mouth, brow)
    figs.SKIN = (240, 206, 170)
    hair = np.vstack([arc(hx, hy, rx + 2, ry + 2, 150, 262, 30),
                      smooth((hx - rx * 0.28, hy - ry * 0.98), (hx - rx * 0.1, hy - ry * 0.4), (hx - rx * 0.5, hy + ry * 0.3),
                             (hx - rx * 0.9, hy + ry * 0.55))])
    F.occ(hair, g='head')
    F.ink(hair, g='head', a=0.8)
    F.s(arc(hx, hy, rx + 2, ry + 2, 150, 262, 30), w=2.4, g='head')
    # sideburn down in front of the ear
    F.s(smooth((hx + rx * 0.18, hy - ry * 0.25), (hx + rx * 0.2, hy + ry * 0.2)), w=3.0, g='head')
    # the topknot: a short folded tail lying forward along the shaved crown
    tk = smooth((hx - rx * 0.35, hy - ry * 1.02), (hx - rx * 0.05, hy - ry * 1.16), (hx + rx * 0.45, hy - ry * 1.16),
                (hx + rx * 0.62, hy - ry * 1.07))
    tk2 = tk + np.array([0, 8.0])
    TK = np.vstack([tk, tk2[::-1]])
    F.occ(TK, g='head')
    F.ink(TK, g='head', a=0.9)
    F.s(tk, w=2.2, g='head')
    F.s(seg((hx - rx * 0.32, hy - ry * 1.08), (hx - rx * 0.36, hy - ry * 0.94)), w=2.6, g='head')   # the tie
    # moustache
    F.s(smooth((hx + rx * 0.98, hy + ry * 0.38), (hx + rx * 0.8, hy + ry * 0.46), (hx + rx * 0.62, hy + ry * 0.5)), w=2.2, g='head')
    if flush > 0.01:
        F.wash(ellpoly(hx + rx * 0.62, hy + ry * 0.18, rx * 0.32, ry * 0.22), (220, 80, 60), 0.5 * flush, g='head')
        F.wash(ellpoly(hx + rx * 0.3, hy - ry * 0.4, rx * 0.5, ry * 0.3), (220, 90, 70), 0.3 * flush, g='head')
    for p in F.parts[n0:]:
        p['lo'] = max(p['lo'], 7)
    return F


def _hilt_short(F, m, lo):
    d = SDIR
    n = np.array([-d[1], d[0]])
    g = m - d * 2
    e = g - d * 34
    P = np.array([g + n * 5, e + n * 4.5, e - n * 4.5, g - n * 5])
    F.occ(P, lo=lo)
    F.s(np.vstack([P, P[:1]]), w=2.0, lo=lo)
    F.wash(P, TSUKA, 0.6, lo=lo)
    F.s(ell(g[0], g[1], 8, 8), w=1.8, lo=lo)


S_NECK = (14, -266)


def samurai_kneel(eyes='open', mouth='flat', brow='soft', hands='thighs', col=S_KIMONO, hakama=S_HAKAMA):
    """kneeling in seiza, side view facing +x; knees at about x=70, seat on the heels. hands: thighs | floor.
    Bow with place(bow=..., waist=-70, pivot=(0, -70))."""
    F = Fig()
    skin = SKIN_S
    # the folded legs under the hakama: a long low mound from the heels to the knees
    leg = smooth((-60, -4), (-66, -40), (-40, -78), (10, -88), (60, -70), (88, -40), (86, -8), (40, -2), (-60, -4))
    F.occ(leg)
    F.s(smooth((-60, -4), (-66, -40), (-40, -78), (10, -88)), w=3.0)
    F.s(smooth((10, -88), (60, -70), (88, -40), (86, -8)), w=3.0)
    F.s(seg((-60, -3), (86, -6)), w=2.8)
    for x0 in (-30, 0, 30, 56):
        F.s(smooth((x0, -80 + abs(x0) * 0.1), (x0 + 6, -44), (x0 + 8, -8)), w=1.4, a=0.6)
    F.wash(leg, hakama, 0.58)
    _sandal  # feet hidden under the hakama
    # torso
    tb = smooth((-14, -194), (-34, -150), (-36, -110), (-30, -76))
    tf = smooth((24, -190), (34, -150), (36, -110), (32, -80))
    F.occ(np.vstack([tb, tf[::-1], [(4, -200)]]))
    F.s(tb, w=3.2)
    F.s(tf, w=3.2)
    F.wash(np.vstack([tb, tf[::-1]]), col, 0.55)
    c1 = smooth((0, -200), (14, -172), (28, -146))
    c2 = smooth((8, -202), (22, -176), (34, -152))
    F.s(c1, w=2.2)
    F.s(c2, w=1.8)
    F.wash(np.vstack([c1, c2[::-1]]), (246, 244, 236), 0.9)
    ob = np.array([(-34, -110), (36, -112), (36, -88), (-32, -86)])
    F.occ(ob, lo=1)
    F.s(seg((-34, -110), (36, -112)), w=2.4, lo=1)
    F.s(seg((-32, -86), (36, -88)), w=2.4, lo=1)
    F.wash(ob, S_OBI, 0.6, lo=1)
    # the long sword laid on the floor beside him, sheathed (a samurai who bows sets his sword down)
    if hands == 'floor':
        hx, hy = 118, -8
    else:
        hx, hy = 62, -84
    _limb(F, 6, -184, hx, hy, col, skin, w=15, lo=6, grip=False, L1=70, L2=66)
    # head
    n0 = len(F.parts)
    F.s(seg((-4, -206), (-4, -194)), w=2.4, g='head')
    F.s(seg((18, -208), (20, -196)), w=2.4, g='head')
    figs.SKIN = skin
    hx, hy, rx, ry = 4, -236, 29, 34
    _face(F, hx, hy, rx, ry, 'ekido', eyes, mouth, brow)
    figs.SKIN = (240, 206, 170)
    hair = np.vstack([arc(hx, hy, rx + 2, ry + 2, 150, 262, 30),
                      smooth((hx - rx * 0.28, hy - ry * 0.98), (hx - rx * 0.1, hy - ry * 0.4), (hx - rx * 0.5, hy + ry * 0.3),
                             (hx - rx * 0.9, hy + ry * 0.55))])
    F.occ(hair, g='head')
    F.ink(hair, g='head', a=0.8)
    F.s(arc(hx, hy, rx + 2, ry + 2, 150, 262, 30), w=2.4, g='head')
    F.s(smooth((hx + rx * 0.18, hy - ry * 0.25), (hx + rx * 0.2, hy + ry * 0.2)), w=3.0, g='head')
    tk = smooth((hx - rx * 0.35, hy - ry * 1.02), (hx - rx * 0.05, hy - ry * 1.16), (hx + rx * 0.45, hy - ry * 1.16),
                (hx + rx * 0.62, hy - ry * 1.07))
    TK = np.vstack([tk, (tk + np.array([0, 8.0]))[::-1]])
    F.occ(TK, g='head')
    F.ink(TK, g='head', a=0.9)
    F.s(tk, w=2.2, g='head')
    F.s(smooth((hx + rx * 0.98, hy + ry * 0.38), (hx + rx * 0.8, hy + ry * 0.46), (hx + rx * 0.62, hy + ry * 0.5)), w=2.2, g='head')
    for p in F.parts[n0:]:
        p['lo'] = max(p['lo'], 7)
    return F


K_NECK = (8, -204)


def laid_sword(F_or_sk=None):
    """not used directly: the film draws the sword on the boards with draw helpers"""
    return None


# ------------------------------------------------------------------ the master
def _master_marks(F, hx, hy, rx, ry, brow):
    """Hakuin's heavy brows and the lines of age"""
    g = 'head'
    ex, ey = hx + rx * 0.68, hy - ry * 0.1
    by = ey - ry * 0.3
    lift = {'raised': -5, 'soft': -2}.get(brow, 0)
    P = smooth((ex - rx * 0.36, by + 7 + lift), (ex - rx * 0.12, by - 3 + lift), (ex + rx * 0.14, by - 2 + lift), (ex + rx * 0.26, by + 4 + lift))
    F.s(P, w=5.0, a=0.42, g=g)                           # long white brows: a soft grey stroke
    for k in range(4):
        q = P[int(len(P) * (0.15 + 0.2 * k))]
        F.s(seg(q, q + np.array([-5 - 2 * k, 6 + k])), w=1.3, a=0.45, g=g)
    for k in range(3):                                  # forehead lines
        F.s(arc(hx + rx * 0.45, hy - ry * 0.62 + k * 6, rx * 0.3, 5, 200, 300), w=1.1, a=0.5, g=g)
    F.s(arc(hx + rx * 0.9, hy + ry * 0.12, rx * 0.22, ry * 0.3, 100, 200), w=1.2, a=0.5, g=g)   # nose-to-mouth line
    F.s(arc(ex + rx * 0.06, ey + 6, rx * 0.14, 4, 20, 160), w=1.0, a=0.5, g=g)                  # under-eye


def master_seated(eyes='open', mouth='flat', brow='soft', arm='knee'):
    """Hakuin sitting cross-legged on the veranda boards, side view facing +x. Seat at y=0.
    arm: knee | raise (one finger up) | reach | chest | lap"""
    F = seated(col=ROBE, col2=KESA, skin=SKIN_M, head=None, beard=None, eyes=eyes, mouth=mouth, brow=brow, arm=arm,
               who='tanzan')
    _master_marks(F, 10, -240, 29, 33, brow)
    for p in F.parts[-12:]:
        p['lo'] = max(p['lo'], 2)
    return F


M_NECK = (14, -206)


def master_standing(stride=0.0, lift=(0.0, 0.0), eyes='open', mouth='flat', brow='soft', arms='clasp'):
    F = figs.monk('tanzan', stride=stride, lift=lift, eyes=eyes, mouth=mouth, brow=brow, arms=arms)
    _master_marks(F, 12, -298, 31, 32, brow)
    for p in F.parts[-12:]:
        p['lo'] = max(p['lo'], 2)
    return F


STRAW = (178, 172, 160)         # the master's plain grey robe: never changes (round 2: pale straw on pale sand read as see-through)
BROOM = (176, 150, 96)


def _broom(F, top, foot, lo, bristle_dir=1.0):
    """a bamboo broom: a long handle from top to foot, a fan of bristles splaying from the foot along the ground"""
    top, foot = np.asarray(top, float), np.asarray(foot, float)
    F.s(seg(top, foot), w=3.0, lo=lo)
    F.s(seg(top + (3, 0), foot + (3, 0)), w=1.2, a=0.5, lo=lo)
    d = (foot - top) / np.linalg.norm(foot - top)
    tie = foot - d * 8
    F.s(seg(tie + (-6, 0), tie + (6, 0)), w=2.4, lo=lo)
    fan = []
    for k in range(9):
        ang = math.radians(-35 + k * 8.5)
        dd = rot(np.array([d]), (0, 0), ang)[0]
        L = 62 + 8 * math.sin(k)
        e = foot + dd * L
        e[1] = min(e[1], -1.0)
        F.s(seg(foot, e), w=1.4, a=0.85, lo=lo)
        fan.append(e)
    P = np.vstack([[foot], fan])
    F.wash(P, BROOM, 0.45, lo=lo)


def master(pose='sweep', sweep=0.0, eyes='open', mouth='flat', brow='soft', stride=0.0):
    """Hakuin standing with his bamboo broom, side view facing +x (feet at 0).
    pose: sweep (sweep 0..1 moves the broom foot along the ground) | hold (broom upright in both hands, leaning on it)
          | point (lower hand on the broom, near hand lifted, one finger out) | still (as hold, hands lower)"""
    old = figs.ROBE
    figs.ROBE = STRAW
    F = figs.monk('tanzan', stride=stride, eyes=eyes, mouth=mouth, brow=brow, arms='none')
    figs.ROBE = old
    skin = SKIN_M
    if pose == 'sweep':
        fx = 140 + 60 * sweep
        top, foot = (fx - 150, -262), (fx, -22)
        hands = [(0.36, -3), (0.58, 6)]
    elif pose == 'point':
        top, foot = (60, -300), (92, -24)
        hands = [(0.56, -3)]
    elif pose == 'still':
        top, foot = (80, -300), (94, -24)
        hands = [(0.48, -3), (0.62, 6)]
    else:                                   # hold: both hands up the handle, leaning a little on it
        top, foot = (74, -300), (96, -24)
        hands = [(0.48, -3), (0.6, 6)]
    top, foot = np.array(top, float), np.array(foot, float)
    _broom(F, top, foot, lo=3)
    for j, (t, lo) in enumerate(hands):
        h = top + (foot - top) * t
        sh = (2, -246) if lo < 0 else (14, -244)
        _limb(F, sh[0], sh[1], h[0] - 6, h[1], STRAW, skin, w=19 if lo > 0 else 17, lo=lo, grip=True, L1=72, L2=60)
    if pose == 'point':
        hx, hy = 122, -258                 # the near hand lifted easily in front, one finger up
        _limb(F, 14, -244, hx, hy, STRAW, skin, w=19, lo=6, grip=True, L1=72, L2=60)
        F.s(seg((hx + 12, hy - 8), (hx + 18, hy - 30)), w=2.6, lo=6)
    _master_marks(F, 12, -298, 31, 32, brow)
    for p in F.parts[-14:]:
        p['lo'] = max(p['lo'], 2)
    # the kesa stays ochre; tone down the robe wash so the straw reads pale
    return F


MASTER_NECK = (14, -266)


def samurai_lying(eyes='open', mouth='flat', brow='soft'):
    """the samurai on his back on a sleeping mat, head to the left, for the night insert (feet at +x)"""
    F = samurai(arms='side', eyes=eyes, mouth=mouth, brow=brow, swords=False)
    for p in F.parts:
        P = p['P']
        p['P'] = np.stack([P[:, 1], -P[:, 0] - 60.0], 1)
        p['g'] = 'body'
    return F
