"""Lost Worlds film 2 (The Bronze Age Collapse): FILE 3, second half (voice parts p44-p54). No chapter card: the
first shot starts at TM.ps(44) - 0.25 (the film's mid-point re-hook, and the start of the one YouTube Short: the ox-cart
corner is framed to read in the centre third of the frame).

Shots (every time from TM; cuts on sentence ends):
  4401 p44  the Medinet Habu reliefs, wide; a lamp beam crosses the land battle to the bottom corner; push in on the
            ox-carts; exhibit tag F swings on at 'corner'
  4402 p44  ('Among the warriors') the ox-cart corner drawn close (match cut): solid wheels, oxen, women and children
            ringed in verdigris as they are named
  4501 p45  a lone Sea People warrior runs light across empty ground, the camera tracking him
  4502 p45  ('This is not only') a whole community on the road: ox-carts with families, walkers, a warrior or two
  4601 p46  the board: suspect card 1 (the prow); a second small card pinned over it: a solid cart wheel, AND VICTIM?
  4602 p46  ('And it raises') the map: a dotted path leaves the Aegean, wanders across the sea and ends in a question mark
  4701 p47  a papyrus unrolls (Papyrus Harris I); the quoted line letters below; three strongholds, prisoners file in
  4801 p48  map of the southern Canaan coast: new pottery, a cooking jug on a hearth, a house plan; five cities ring
  4802 p48  ('Most scholars') name card PELESET / the Philistines of the Bible
  4901 p49  the Ashkelon house plan inks itself; 2019, ancient DNA of ten people; ASHKELON
  4902 p49  ('Four of them') pushed in on the room: four small marks under the floor ringed one by one; tag H
  5001 p50  four bars (the infants): a share of new ancestry, wide error whiskers, SOUTHERN EUROPE; a 'before' bar
  5002 p50  ('Within about two centuries') bars along a timeline, the new share thinning to nothing
  5101 p51  a house at Ashkelon: a family walks up to its door and stops; smoke, lamp light; pull back to the town
  5201 p52  the five names on the cork; PELESET boxed in verdigris: PLACED
  5202 p52  ('The Sherden') SHERDEN / SHEKELESH and SARDINIA? / SICILY?, two-way arrows: from there, or to there
  5301 p53  the board: the first threads (madder, suspect one): Ugarit solid, Egypt solid, Pylos dotted
  5302 p53  ('Mycenae and Tiryns') close on the two pins: an empty dotted ring, 'no direct evidence'
  5401 p54  a thread end swings toward Hattusa, far inland, and falls short; 'far from the sea'
  5402 p54  ('The strangers') pull back to the whole board; a question slip by Hattusa

Helpers built here (the kit had no equivalent): ch3b_land (a plain landscape strip), ch3b_papyrus_items (the
unrolling papyrus), ch3b_fort, ch3b_pot / ch3b_jug / ch3b_houseplan (small map icons), ch3b_isle (rough island outline).
"""
import math
import numpy as np
import ink2
from ink2 import Sketch, seg, arc, ell, ellpoly, poly, quad, bez
import myth
from myth import Shot, env, ss, drift
import board as B
import sets_ba as SB
import cast_ba as CB
from pal import OCHRE, TERRA, STONE, UMBERW, LINEN, SAGE, WOOD, BRICK, PLASTER, DARK, SKYW, SEA, GOLDW

ALL = B.SCENES + ('egypt',)
WALL_SEED = 101


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _pre(sk, i0=0):
    myth.predrawn(sk, i0)


def ch3b_keys(keys):
    return lambda u: env(u, keys)


def ch3b_ring(sk, x, y, rx, ry, t, w=4.0, dur=0.45, L=None):
    if L is not None:
        sk.on(L)
    sk.at(t)
    sk.red(ell(x, y, rx, ry, start=215, over=22), w=w, dur=dur, wob=0.8)


# ------------------------------------------------------------------ helpers
def ch3b_land(sk, x0, x1, gy, L=0, hills=True, seed=3):
    """a plain landscape strip (already drawn): sky wash, far hills, the ground line, a dry ground wash, scrub"""
    rng = np.random.default_rng(seed)
    sk.on(L)
    sk.wash(_rect(x0, -200, x1, gy - 10), SKYW, a=0.22, dur=0.1)
    if hills:
        xs = np.linspace(x0, x1, 60)
        hy = gy - 120 - 60 * np.sin(xs / 420.0 + 1.3) - 30 * np.sin(xs / 170.0)
        H_ = np.stack([xs, hy], 1)
        sk.on(L + 1)
        sk.wash(np.vstack([H_, [(x1, gy), (x0, gy)]]), SAGE, a=0.28, dur=0.1)
        sk.add(H_, w=1.8, a=0.45, dur=0.1)
    sk.on(L + 2)
    sk.wash(_rect(x0, gy - 6, x1, 1400), OCHRE, a=0.30, dur=0.1)
    xs = np.linspace(x0, x1, 80)
    sk.add(np.stack([xs, gy + 3 * np.sin(xs / 90.0)], 1), w=2.6, a=0.85, dur=0.1)
    for x in np.arange(x0 + 40, x1, 170):
        x = x + rng.uniform(-60, 60)
        y = gy + rng.uniform(30, 220)
        if rng.random() < 0.5:   # a stone
            sk.add(arc(x, y, 14, 7, 180, 360), w=1.8, a=0.6, dur=0.1)
            sk.add(seg((x - 14, y), (x + 14, y)), w=1.4, a=0.4, dur=0.1)
        else:                    # a tuft of dry grass
            for k in range(4):
                a_ = -90 + (k - 1.5) * 22
                sk.add(quad((x, y), (x + 6 * math.cos(math.radians(a_)), y - 10),
                            (x + 18 * math.cos(math.radians(a_)), y + 22 * math.sin(math.radians(a_)))),
                       w=1.5, a=0.55, dur=0.1)


def ch3b_fort(sk, x, y, s=1.0, a=0.9):
    """a small walled stronghold (front view): a wall, two towers with crenels, a gate; foot centre at (x, y)"""
    w, h = 150 * s, 70 * s
    tw, th = 40 * s, 105 * s
    sk.occ(_rect(x - w / 2, y - h, x + w / 2, y))
    for cx in (x - w / 2, x + w / 2):
        sk.occ(_rect(cx - tw / 2, y - th - 9 * s, cx + tw / 2, y))
    sk.wash(_rect(x - w / 2, y - h, x + w / 2, y), STONE, a=0.35)
    for cx in (x - w / 2, x + w / 2):
        sk.wash(_rect(cx - tw / 2, y - th, cx + tw / 2, y), STONE, a=0.45)
    sk.add(poly((x - w / 2 + tw / 2, y - h), (x + w / 2 - tw / 2, y - h)), w=2.4, a=a)
    for cx in (x - w / 2, x + w / 2):
        P = [(cx - tw / 2, y), (cx - tw / 2, y - th)]
        n = 3
        for i in range(n):
            xa = cx - tw / 2 + tw * i / n
            P += [(xa, y - th), (xa, y - th - 9 * s), (xa + tw / n * 0.55, y - th - 9 * s), (xa + tw / n * 0.55, y - th)]
        P += [(cx + tw / 2, y - th), (cx + tw / 2, y)]
        sk.add(poly(*P), w=2.4, a=a)
    sk.add(np.vstack([seg((x - 16 * s, y), (x - 16 * s, y - 34 * s)), arc(x, y - 34 * s, 16 * s, 16 * s, 180, 360),
                      seg((x + 16 * s, y - 34 * s), (x + 16 * s, y))]), w=2.2, a=a)
    sk.inkfill(np.vstack([[(x - 16 * s, y), (x - 16 * s, y - 34 * s)], arc(x, y - 34 * s, 16 * s, 16 * s, 180, 360),
                          [(x + 16 * s, y)]]), a=0.75)
    sk.add(seg((x - w / 2 - 30 * s, y), (x + w / 2 + 30 * s, y)), w=2.0, a=0.7)


def ch3b_pot(sk, x, y, s=1.0):
    """a bell-shaped bowl with two horizontal handles and a painted spiral (the new pottery); foot at (x, y)"""
    rim = 34 * s
    L_ = np.vstack([quad((x - rim, y - 52 * s), (x - 30 * s, y - 6 * s), (x - 12 * s, y)),
                    seg((x - 12 * s, y), (x + 12 * s, y)),
                    quad((x + 12 * s, y), (x + 30 * s, y - 6 * s), (x + rim, y - 52 * s))])
    sk.wash(L_, TERRA, a=0.45)
    sk.add(L_, w=2.2, a=0.95)
    sk.add(ell(x, y - 52 * s, rim, 6 * s), w=2.0, a=0.9)
    for f in (-1, 1):
        sk.add(arc(x + f * 36 * s, y - 38 * s, 9 * s, 5 * s, 0, 360), w=1.8, a=0.9)
    sp = np.array([(x + 10 * s * (k / 20) * math.cos(k * 0.75), y - 26 * s + 7 * s * (k / 20) * math.sin(k * 0.75))
                   for k in range(21)])
    sk.red(sp, w=2.0, a=0.9)
    sk.add(seg((x - 28 * s, y - 40 * s), (x + 28 * s, y - 40 * s)), w=1.6, a=0.7)


def ch3b_jug(sk, x, y, s=1.0):
    """a one-handled cooking jug over a round hearth; foot at (x, y)"""
    sk.add(ell(x, y + 4 * s, 40 * s, 10 * s), w=2.0, a=0.8)
    sk.wash(ellpoly(x, y + 4 * s, 40 * s, 10 * s), OCHRE, a=0.5)
    B_ = np.vstack([arc(x, y - 22 * s, 24 * s, 22 * s, 120, 420)])
    sk.wash(ellpoly(x, y - 22 * s, 24 * s, 22 * s), TERRA, a=0.5)
    sk.add(B_, w=2.2, a=0.95)
    sk.add(poly((x - 9 * s, y - 42 * s), (x - 7 * s, y - 56 * s), (x + 7 * s, y - 56 * s), (x + 9 * s, y - 42 * s)),
           w=2.0, a=0.95)
    sk.add(bez((x + 7 * s, y - 52 * s), (x + 30 * s, y - 56 * s), (x + 34 * s, y - 34 * s), (x + 22 * s, y - 28 * s)),
           w=2.0, a=0.95)
    for k in (-1, 0, 1):
        sk.add(bez((x + k * 9 * s, y - 62 * s), (x + k * 9 * s - 6 * s, y - 72 * s), (x + k * 9 * s + 6 * s, y - 80 * s),
                   (x + k * 9 * s, y - 90 * s)), w=1.4, a=0.5)


def ch3b_houseplan(sk, x, y, s=1.0):
    """a tiny house plan: walls as double lines, a hearth circle, a doorway; centre (x, y)"""
    w, h = 64 * s, 46 * s
    sk.add(poly((x - w / 2 + 14 * s, y + h / 2), (x - w / 2, y + h / 2), (x - w / 2, y - h / 2), (x + w / 2, y - h / 2),
                (x + w / 2, y + h / 2), (x - w / 2 + 28 * s, y + h / 2)), w=3.6, a=0.95)
    sk.add(seg((x + 6 * s, y - h / 2), (x + 6 * s, y + 6 * s)), w=3.0, a=0.95)
    sk.add(ell(x - 12 * s, y, 7 * s, 7 * s), w=1.8, a=0.9)
    sk.wash(_rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), STONE, a=0.3)


def ch3b_isle(pts, x, y, s):
    """rough island outline from (lon, lat) points, centred at (x, y), s px per degree"""
    P = np.array(pts, float)
    c = P.mean(0)
    Q = np.stack([(P[:, 0] - c[0]) * s * math.cos(math.radians(c[1])), -(P[:, 1] - c[1]) * s], 1) + (x, y)
    return np.vstack([Q, Q[:1]])


SARDINIA = [(8.4, 41.2), (9.2, 41.25), (9.8, 40.9), (9.65, 40.0), (9.6, 39.2), (9.0, 39.0), (8.4, 38.9), (8.4, 39.7),
            (8.5, 40.5), (8.15, 40.6)]
SICILY = [(12.4, 38.1), (13.3, 38.2), (14.0, 38.0), (15.1, 38.15), (15.65, 38.25), (15.1, 37.3), (15.3, 37.0),
          (15.1, 36.65), (14.3, 36.8), (12.9, 37.55), (12.4, 37.8)]


# ------------------------------------------------------------------ papyrus (dynamic)
PAP = (150, 1780, 150, 420)     # x0, x1, y0, y1 of the unrolled sheet


def _pap_signs(seed=5):
    rng = np.random.default_rng(seed)
    x0, x1, y0, y1 = PAP
    out = []
    for r in range(5):
        y = y0 + 52 + r * 50
        x = x1 - 60
        while x > x0 + 50:
            n = rng.integers(1, 4)
            w = rng.uniform(16, 34)
            k = rng.integers(0, 4)
            if k == 0:
                P = bez((x, y + 8), (x - w * 0.3, y - 16), (x - w * 0.7, y + 14), (x - w, y - 4))
            elif k == 1:
                P = np.vstack([seg((x, y - 12), (x - 4, y + 12)), seg((x - 4, y + 12), (x - w, y + 8))])
            elif k == 2:
                P = arc(x - w / 2, y, w / 2, 10, 200, 520)
            else:
                P = quad((x, y + 10), (x - w / 2, y - 22), (x - w, y + 10))
            out.append((x - w, P))
            x -= w + rng.uniform(6, 14) + (26 if n == 1 and rng.random() < 0.2 else 0)
    return out


PAP_SIGNS = None


def ch3b_papyrus_items(k, L=20):
    """the papyrus at unroll fraction k (0..1): the open sheet from the left edge to the roll, which rides right"""
    global PAP_SIGNS
    if PAP_SIGNS is None:
        PAP_SIGNS = _pap_signs()
    x0, x1, y0, y1 = PAP
    xe = x0 + 40 + (x1 - x0 - 40) * k
    its = []
    sheet = _rect(x0, y0, xe, y1)
    its.append(('w', sheet + (6, 10), DARK, 0.18, L))
    its.append(('f', sheet, 1.0, L + 0.1))
    its.append(('w', sheet, (226, 204, 150), 0.62, L + 0.2))
    its.append(('s', seg((x0, y0), (xe, y0)), 2.0, 0.8, L + 0.3))
    its.append(('s', seg((x0, y1), (xe, y1)), 2.0, 0.8, L + 0.3))
    its.append(('s', seg((x0, y0), (x0, y1)), 2.0, 0.8, L + 0.3))
    for j, yy in enumerate(np.arange(y0 + 14, y1 - 6, 22)):     # fibres
        its.append(('s', seg((x0 + 8, yy), (xe - 6, yy + (j % 3) - 1)), 0.9, 0.18, L + 0.3))
    for xa, P in PAP_SIGNS:
        if P[:, 0].max() < xe - 24:
            its.append(('s', P, 2.2, 0.85, L + 0.4))
    # the roll
    rr = 34
    R = _rect(xe - rr * 0.5, y0 - 10, xe + rr * 1.5, y1 + 10)
    its.append(('f', R, 1.0, L + 0.6))
    its.append(('w', R, (205, 178, 120), 0.7, L + 0.65))
    its.append(('s', seg((xe - rr * 0.5, y0 - 10), (xe - rr * 0.5, y1 + 10)), 2.2, 0.9, L + 0.7))
    its.append(('s', seg((xe + rr * 1.5, y0 - 10), (xe + rr * 1.5, y1 + 10)), 2.2, 0.9, L + 0.7))
    its.append(('s', arc(xe + rr * 0.5, y0 - 10, rr, 9, 0, 360), 2.0, 0.9, L + 0.7))
    its.append(('s', arc(xe + rr * 0.5, y1 + 10, rr, 9, 0, 180), 2.0, 0.9, L + 0.7))
    ph = (xe / 25.0) % 1.0
    for q in (0.2, 0.55, 0.85):
        xx = xe - rr * 0.5 + 2 * rr * ((q + ph) % 1.0)
        its.append(('s', seg((xx, y0 - 6), (xx, y1 + 6)), 1.0, 0.3, L + 0.7))
    return its


# ------------------------------------------------------------------ shots
def shots(TM):
    S_ = []
    T = lambda k, ph: TM.w(k, ph) - 0.25

    # 4401 ---------------------------------------------------------------- the land battle, wide -> the corner
    t4401, t4402 = TM.ps(44) - 0.25, T(44, 'Among the warriors')

    def d4401(S):
        sk = S.sk
        sk.cork = False
        an = SB.set_thebes_wall(sk, 'reliefs', pre=True, seed=WALL_SEED)
        ox, oy = an['oxcart']
        tc = S.t(TM.w(44, 'corner'))
        B.tag(sk, 'F', ox + 150, oy - 130, t0=tc + 0.1, ang=0.10, s=0.55)
        za, xa, ya = an['cam_oxcart']
        t_lamp = S.t(TM.w(44, 'land battle'))
        S.cam = ch3b_keys([(0.0, (1.02, 960, 560)), (t_lamp, (1.08, 940, 600)), (tc - 0.3, (1.6, 1300, 720)),
                           (S.dur - 0.2, (za, xa, ya))])

        def dyn(u):
            # the lamp beam: a warm pool of light that travels along the land battle to the corner
            k = env(u, [(0.0, 0.0), (t_lamp, 0.12), (tc + 0.6, 1.0)])
            x = 250 + (1600 - 250) * k
            y = 800 - 10 * math.sin(k * 3)
            a = 0.45 * min(1.0, u / 0.6)
            return [('w', ellpoly(x, y, 300, 170), ink2.HIC, a, 95), ('w', ellpoly(x, y, 170, 105), ink2.HIC, a, 95.1)]
        S.dyn = dyn
        S.night = 0.12
    S_.append(B.BoardShot(t4401, d4401, '4401 re-hook: the land battle, the corner', seed=4401))

    # 4402 ---------------------------------------------------------------- the ox-carts close
    t4501 = TM.ps(45) - 0.25

    def d4402(S):
        sk = S.sk
        an = SB.set_thebes_wall(sk, 'oxcarts', pre=True, seed=WALL_SEED)
        sk.cork = False
        # exhibit tag F stays where it hung at the end of 4401 (the 'oxcarts' layout is cam_oxcart's view at z 1)
        B.tag(sk, 'F', 1506, 176, pre=True, ang=0.10, s=1.43)
        S.cam = drift(1.0, (960, 540), 1.22, (1010, 520), S.dur)
        for (x, y, rx, ry, ph) in OXC_RINGS:
            ch3b_ring(sk, x, y, rx, ry, S.t(TM.w(44, ph)) + 0.05, w=5.0, L=95)
        S.night = 0.12
    S_.append(B.BoardShot(t4402, d4402, '4402 ox-carts, solid wheels, women and children', seed=4402))

    # 4501 ---------------------------------------------------------------- a raider travels light
    t4502 = T(45, 'This is not only')

    def d4501(S):
        sk = S.sk
        GY = 880
        ch3b_land(sk, -600, 4600, GY, seed=11)
        _pre(sk)
        sp = 260.0
        x0 = 300.0
        S.cam = lambda u: (1.35, 900 + sp * u * 0.8, 700)
        S.dyn = lambda u: CB.walk_items('sea_warrior', u, x0, GY, 1.0, 1, speed=sp, L=30, run=True)
    S_.append(Shot(t4501, d4501, '4501 a raider travels light', seed=4501))

    # 4502 ---------------------------------------------------------------- a whole community on the road
    t4601 = TM.ps(46) - 0.25

    def d4502(S):
        sk = S.sk
        GY = 820
        ch3b_land(sk, -900, 4200, GY, seed=12)
        _pre(sk)
        S.cam = drift(1.45, (880, 680), 1.52, (1080, 690), S.dur)

        def dyn(u):
            its = []
            its += CB.family_cart_items(u, 1200, GY + 10, 0.62, 1, L=34, speed=34)
            its += CB.family_cart_items(u, 300, GY + 30, 0.66, 1, L=36, speed=34)
            its += CB.column_items(u, 660, GY + 18, 0.5, 1, gap=95, speed=34, L=35, seed=3, n=3)
            its += CB.walk_items('sea_warrior', u, 1780, GY + 24, 0.52, 1, speed=34, L=35, phase0=0.3)
            its += CB.walk_items('sea_old', u, -120, GY + 36, 0.54, 1, speed=34, L=37, phase0=0.6)
            its += CB.walk_items('sea_horned', u, -380, GY + 30, 0.52, 1, speed=34, L=37, phase0=0.1)
            return its
        S.dyn = dyn
    S_.append(Shot(t4502, d4502, '4502 a whole community on the road', seed=4502))

    # 4601 ---------------------------------------------------------------- suspect ... and victim?
    t4602 = T(46, 'And it raises')

    def d4601(S):
        sk = S.sk
        B.board(sk, 0, 4, pre=True, pins=ALL, cards=(1,), ground='stone')
        B.tag(sk, 'F', 300, 520, pre=True, ang=0.08)
        _pre(sk)
        tv = S.t(TM.w(46, 'may also be'))
        # a second small card pinned over the corner of card 1: a solid cart wheel
        cx, cy, ang = 158, 630, -0.06
        w2, h2 = 200, 220
        Q = np.array([(-w2 / 2, -h2 / 2), (w2 / 2, -h2 / 2), (w2 / 2, h2 / 2), (-w2 / 2, h2 / 2)])
        R = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
        P = Q @ R.T + (cx, cy)
        sk.on(8)
        B.add_paper(sk, P, tv, 0.25, L=8.0, off=(6, 9))
        sk.on(8.3)
        sk.at(tv + 0.25)
        wx, wy, r = cx, cy - 22, 56
        sk.wash(ellpoly(wx, wy, r, r), WOOD, a=0.45, dur=0.3)
        sk.add(ell(wx, wy, r, r), w=3.0, a=0.95, dur=0.4)
        sk.add(ell(wx, wy, 12, 12), w=2.4, a=0.95, dur=0.15)
        for dx in (-24, 24):    # the planks of a solid wheel
            hh = math.sqrt(r * r - dx * dx)
            sk.add(seg((wx + dx, wy - hh), (wx + dx, wy + hh)), w=1.8, a=0.8, dur=0.12)
        sk.at(tv + 1.0)
        sk.text('AND VICTIM?', cx + 2, cy + 76, size=22, font='serif', dur=0.25, track=3)
        B._pin_sprite(sk, cx + 2, cy - h2 / 2 + 18, tv + 0.05, s=0.8)
        S.cam = ch3b_keys([(0.0, (2.15, 300, 330)), (tv - 0.2, (2.2, 280, 440)), (S.dur, (2.3, 240, 560))])
    S_.append(B.BoardShot(t4601, d4601, '4601 suspect ... and victim?', seed=4601))

    # 4602 ---------------------------------------------------------------- where did they settle?
    t4701 = TM.ps(47) - 0.25

    def d4602(S):
        sk = S.sk
        B.board(sk, 0, 4, pre=True, pins=ALL, cards=(1,), ground='stone')
        B.tag(sk, 'F', 300, 520, pre=True, ang=0.08)
        _pre(sk)
        tq = S.t(TM.w(46, 'if these people'))
        p = [B.PROJ(25.6, 37.2), B.PROJ(27.5, 35.0), B.PROJ(30.0, 34.6), B.PROJ(31.3, 35.9), B.PROJ(33.2, 34.1),
             B.PROJ(33.4, 33.2)]
        P = np.vstack([bez(p[0], p[1], p[2], p[3]), bez(p[3], (p[3][0] + 60, p[3][1] + 20), p[4], p[5])[1:]])
        # dotted: short dashes
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        sk.on(12)
        tt = tq
        tot = S.t(TM.w(46, 'where did')) - tq
        for s0 in np.arange(0, d[-1], 24):
            m = (d >= s0) & (d <= s0 + 14)
            if m.sum() >= 2:
                sk.at(tq + tot * s0 / d[-1])
                sk.add(P[m], w=4.4, a=0.9, dur=0.08, wob=0.2)
        sk.at(S.t(TM.w(46, 'settle')) - 0.15)
        qx, qy = p[5][0] + 6, p[5][1] + 34
        sk.text('?', qx, qy, size=110, font='serif', dur=0.25, red=True)
        S.cam = ch3b_keys([(0.0, (1.45, 780, 470)), (tq, (1.5, 800, 480)), (S.dur, (1.75, 1000, 600))])
    S_.append(B.BoardShot(t4602, d4602, '4602 where did they settle?', seed=4602))

    # 4701 ---------------------------------------------------------------- the papyrus
    t4801 = TM.ps(48) - 0.25

    def d4701(S):
        sk = S.sk
        SB.set_ground(sk, 'paper', pre=True)
        _pre(sk)
        t_un0, t_un1 = 0.3, S.t(TM.we(47, 'north')) + 0.2
        tq = S.t(TM.w(47, 'I slew'))
        sk.on(40)
        sk.at(tq - 0.05)
        sk.text('\u201cI slew the Denyen in their isles\u201d', 960, 520, size=66, font='serif_i',
                dur=S.t(TM.we(47, 'isles')) - tq)
        sk.at(S.t(TM.we(47, 'isles')) + 0.1)
        sk.text('Papyrus Harris I, in J. H. Breasted, Ancient Records of Egypt IV \u00a7403 (1906)', 1680, 600,
                size=30, font='serif', anchor='rm', dur=0.4)
        sk.on(41)
        sk.at(S.t(TM.we(47, 'isles')) + 0.2)
        sk.red(seg((1250, 628), (1680, 628)), w=2.4, dur=0.3)
        ts = S.t(TM.w(47, 'settled in'))
        sk.on(36)
        for i, fx_ in enumerate((560, 960, 1360)):
            sk.at(ts + 0.25 * i)
            ch3b_fort(sk, fx_, 900, 1.25)
        tb = S.t(TM.w(47, 'bound to'))
        S.cam = ch3b_keys([(0.0, (1.12, 800, 300)), (t_un1, (1.12, 1100, 300)), (tq + 0.3, (1.05, 960, 470)),
                           (ts, (1.0, 960, 560)), (S.dur, (1.1, 960, 640))])

        def dyn(u):
            k = env(u, [(t_un0, 0.1), (t_un1, 1.0)])
            its = ch3b_papyrus_items(k, L=20)
            if u > ts - 1.2:   # a column of prisoners walks in from the left toward the strongholds
                for n in range(4):
                    x = -60 - n * 72 + 78 * (u - ts + 1.2)
                    if -120 < x < 560:
                        its += CB.fig_items(CB.fig('refugee_man', 'walk', ((x + n * 37) / 70.0) % 1.0),
                                            x, 900, 0.3, 1, 'sil', 32)
            return its
        S.dyn = dyn
    S_.append(Shot(t4701, d4701, '4701 the papyrus: I slew the Denyen', seed=4701))

    # 4801 ---------------------------------------------------------------- the southern coast of Canaan
    t4802 = T(48, 'Most scholars')
    CITIES = [(34.66, 31.76), (34.55, 31.66), (34.46, 31.51), (34.85, 31.78), (34.85, 31.70)]   # Ashdod Ashkelon Gaza Ekron Gath

    def d4801(S):
        sk = S.sk
        m = B.paper_map(sk, 0, 3, pre=True)
        _pre(sk)
        pj = m['proj']
        ax, ay = pj(34.6, 31.66)
        sk.on(30)
        icons = ((ch3b_pot, 'pottery', (-190, -95), 0.75), (ch3b_jug, 'cooking habits', (-95, -40), 0.72),
                 (ch3b_houseplan, 'house plans', (120, -55), 0.75))
        for (fn, ph, (dx, dy), sc) in icons:
            sk.at(S.t(TM.w(48, ph)) - 0.1)
            fn(sk, ax + dx, ay + dy, sc)
        tc = S.t(TM.w(48, 'group of cities'))
        pts = [pj(lo, la) for lo, la in CITIES]
        for i, (x, y) in enumerate(pts):
            sk.on(31)
            sk.at(tc + 0.1 * i)
            sk.inkfill(ellpoly(x, y, 3.2, 3.2), a=0.95, dur=0.12)
        gx_, gy_ = np.mean(pts, 0)
        ch3b_ring(sk, gx_ + 1, gy_, 22, 26, tc + 0.6, w=3.0, dur=0.4, L=32)
        S.cam = ch3b_keys([(0.0, (1.7, 1080, 700)), (S.t(TM.w(48, 'new kinds')), (3.3, ax - 40, ay - 40)),
                           (S.dur, (3.7, ax - 30, ay - 30))])
    S_.append(B.BoardShot(t4801, d4801, '4801 the southern coast of Canaan', seed=4801))

    # 4802 ---------------------------------------------------------------- Peleset = Philistines
    t4901 = TM.ps(49) - 0.25

    def d4802(S):
        sk = S.sk
        tp = S.t(TM.w(48, 'Peleset'))
        B.name_card(sk, [('Peleset', 'the Philistines of the Bible')], 0.0, 1.0, title='most scholars')
        # the frame is there from the first frame; the title letters at 'Most scholars', the name at 'Peleset',
        # the gloss at 'Philistines', the rule after it
        tt, tg = S.t(TM.w(48, 'Most scholars')), S.t(TM.w(48, 'Philistines')) - 0.3
        its = sk.items
        for i, it in enumerate(its):
            if it[0] == 't':
                txt = it[1]['txt']
                t_ = tp - 0.05 if txt == 'PELESET' else tg if 'Philistines' in txt else tt
                its[i] = it[:-2] + (t_, it[-1])
            elif it[0] in ('r', 'q'):
                its[i] = it[:-2] + (tg + 0.6, it[-1])
            else:
                its[i] = it[:-2] + (-1.0, 0.0)
        S.cam = drift(1.0, (960, 540), 1.07, (960, 545), S.dur)
    S_.append(B.BoardShot(t4802, d4802, '4802 Peleset: the Philistines', seed=4802))

    # 4901 ---------------------------------------------------------------- Ashkelon, the plan
    t4902 = T(49, 'Four of them')

    def d4901(S):
        sk = S.sk
        an = SB.set_ashkelon(sk, 'plan', t0=0.0, dur=S.t(TM.w(49, 'ten people')) - 0.3, label_slots=False, ink_from=0.2)
        sk.on(80)
        sk.at(S.t(TM.w(49, 'twenty nineteen')))
        sk.text('2019', 190, 470, size=60, font='serif', dur=0.3, track=4)
        sk.at(S.t(TM.w(49, 'ancient DNA')))
        sk.text('ancient DNA', 190, 535, size=36, font='serif_i', dur=0.3)
        sk.at(S.t(TM.w(49, 'ten people')))
        sk.text('of ten people', 190, 582, size=36, font='serif_i', dur=0.3)
        sk.at(S.t(TM.w(49, 'Ashkelon')))
        tx, ty = an['title']
        sk.text('ASHKELON', tx, ty - 8, size=52, font='serif', dur=0.35, track=8)
        S.cam = drift(1.0, (960, 540), 1.1, (920, 580), S.dur)
    S_.append(Shot(t4901, d4901, '4901 Ashkelon: the house plan', seed=4901))

    # 4902 ---------------------------------------------------------------- four marks under the floor
    t5001 = TM.ps(50) - 0.25

    def d4902(S):
        sk = S.sk
        sk.cork = False
        an = SB.set_ashkelon(sk, 'marks', pre=True, label_slots=False)
        _pre(sk)
        t4 = S.t(TM.w(49, 'Four'))
        for i, (x, y) in enumerate(an['marks']):
            ch3b_ring(sk, x, y, 74, 52, t4 + 0.22 * i, w=4.0, dur=0.3)
        tf = S.t(TM.w(49, 'floors'))
        x, y = an['marks'][1]
        B.tag(sk, 'H', x + 120, y + 120, t0=tf, tie=(x + 40, y + 30), s=0.8)
        sk.on(80)
        sk.at(S.t(TM.w(49, 'beneath the floors')))
        sk.text('under the floor', 960, 1000, size=40, font='serif_i', dur=0.3)
        S.cam = drift(1.0, (1000, 540), 1.14, (1020, 560), S.dur)
    S_.append(B.BoardShot(t4902, d4902, '4902 four marks under the floor', seed=4902))

    # 5001 ---------------------------------------------------------------- the ancestry bars
    t5002 = T(50, 'Within about')
    BX = [760, 980, 1200, 1420]
    BY0, BH, BW = 840, 470, 120

    def d5001(S):
        sk = S.sk
        SB.set_ground(sk, 'paper', pre=True)
        _pre(sk)
        ta = S.t(TM.w(50, 'All four'))
        tsh = S.t(TM.w(50, 'share'))
        tw = S.t(TM.w(50, 'wide uncertainty'))
        te = S.t(TM.w(50, 'southern Europe'))
        tb = S.t(TM.w(50, 'the earlier people'))
        share = 0.36
        sk.on(10)
        sk.at(-1)
        sk.add(seg((420, BY0), (1600, BY0)), w=2.4, a=0.85, dur=0.0)
        for i, x in enumerate(BX):
            sk.at(ta + 0.12 * i)
            sk.text('infant', x, BY0 + 40, size=30, font='serif_i', dur=0.2)
        sk.on(12)
        for i, x in enumerate(BX):     # the frame of each bar (there from the first frame: four empty bars)
            sk.at(-1)
            sk.add(poly((x - BW / 2, BY0), (x - BW / 2, BY0 - BH), (x + BW / 2, BY0 - BH), (x + BW / 2, BY0)),
                   w=2.2, a=0.9, dur=0.0)
        for i, x in enumerate(BX):     # local share (umber), then the new band (verdigris) on top
            sk.on(11)
            sk.at(ta + 0.3 + 0.12 * i)
            sk.wash(_rect(x - BW / 2, BY0 - BH * (1 - share), x + BW / 2, BY0), UMBERW, a=0.55, dur=0.5)
            sk.at(tsh + 0.15 * i)
            sk.redfill(_rect(x - BW / 2 + 2, BY0 - BH, x + BW / 2 - 2, BY0 - BH * (1 - share)), a=0.55, dur=0.35)
            sk.on(13)
            yc = BY0 - BH * (1 - share)
            sk.at(tw + 0.12 * i)
            y_hi, y_lo = BY0 - BH * (1 - 0.62), BY0 - BH * (1 - 0.12)
            sk.add(seg((x, y_hi), (x, y_lo)), w=2.4, a=0.95, dur=0.2)
            sk.add(seg((x - 22, y_hi), (x + 22, y_hi)), w=2.4, a=0.95, dur=0.08)
            sk.add(seg((x - 22, y_lo), (x + 22, y_lo)), w=2.4, a=0.95, dur=0.08)
            sk.inkfill(ellpoly(x, yc, 7, 7), dur=0.1)
        sk.on(20)
        sk.at(tw + 0.5)
        sk.text('wide uncertainty', 1500 + 30, BY0 - BH * (1 - 0.62) - 4, size=30, font='serif_i', anchor='lm', dur=0.3)
        sk.at(te)
        sk.text('southern Europe', 1100, BY0 - BH - 52, size=46, font='serif_i', red=True, dur=0.35)
        # the earlier people: a bar with no new band
        sk.on(12)
        sk.at(tb)
        xb = 520
        sk.add(poly((xb - BW / 2, BY0), (xb - BW / 2, BY0 - BH), (xb + BW / 2, BY0 - BH), (xb + BW / 2, BY0)),
               w=2.2, a=0.9, dur=0.3)
        sk.on(11)
        sk.wash(_rect(xb - BW / 2, BY0 - BH, xb + BW / 2, BY0), UMBERW, a=0.55, dur=0.4)
        sk.on(10)
        sk.at(tb + 0.25)
        sk.text('earlier', xb, BY0 + 40, size=30, font='serif_i', dur=0.2)
        S.cam = ch3b_keys([(0.0, (1.12, 1090, 600)), (tw, (1.18, 1120, 560)), (tb - 0.3, (1.1, 1060, 560)),
                           (S.dur, (1.04, 980, 560))])
    S_.append(Shot(t5001, d5001, '5001 four infants: southern Europe, wide uncertainty', seed=5001))

    # 5002 ---------------------------------------------------------------- melted into the local population
    t5101 = TM.ps(51) - 0.25

    def d5002(S):
        sk = S.sk
        SB.set_ground(sk, 'paper', pre=True)
        _pre(sk)
        tw0 = S.t(TM.w(50, 'Within about'))
        tm = S.t(TM.w(50, 'melted'))
        tl = S.t(TM.we(50, 'population'))
        xs = np.linspace(330, 1590, 6)
        shares = [0.36, 0.26, 0.17, 0.09, 0.03, 0.0]
        bh, bw, y0 = 380, 110, 760
        sk.on(10)
        sk.at(-1)
        sk.add(seg((240, y0 + 70), (1690, y0 + 70)), w=2.4, a=0.85, dur=0.0)
        sk.add(poly((1660, y0 + 56), (1695, y0 + 70), (1660, y0 + 84)), w=2.4, a=0.85, dur=0.0)
        sk.at(tw0)
        sk.text('arrival', xs[0], y0 + 112, size=32, font='serif_i', dur=0.25)
        sk.at(S.t(TM.w(50, 'two centuries')))
        sk.text('about two centuries', 900, y0 + 112, size=34, font='serif_i', dur=0.3)
        span = tl - 0.6 - 0.25
        for i, (x, sh) in enumerate(zip(xs, shares)):
            t = -1 if i == 0 else 0.25 + span * i / 5
            sk.on(12)
            sk.at(t)
            sk.add(seg((x, y0 + 60), (x, y0 + 80)), w=2.0, a=0.8, dur=0.1)
            sk.add(poly((x - bw / 2, y0), (x - bw / 2, y0 - bh), (x + bw / 2, y0 - bh), (x + bw / 2, y0)), w=2.2,
                   a=0.9, dur=0.3)
            sk.on(11)
            sk.wash(_rect(x - bw / 2, y0 - bh * (1 - sh), x + bw / 2, y0), UMBERW, a=0.55, dur=0.4)
            if sh > 0:
                sk.redfill(_rect(x - bw / 2 + 2, y0 - bh, x + bw / 2 - 2, y0 - bh * (1 - sh)), a=0.55, dur=0.35)
        S.cam = ch3b_keys([(0.0, (1.5, 620, 560)), (S.dur, (1.12, 1120, 560))])
    S_.append(Shot(t5002, d5002, '5002 melted into the local population', seed=5002))

    # 5101 ---------------------------------------------------------------- a family at the door
    t5201 = TM.ps(52) - 0.25

    def d5101(S):
        sk = S.sk
        GY = 860
        ch3b_land(sk, -400, 2400, GY, hills=False, seed=21)
        sk.on(1)
        sk.wash(_rect(-400, GY - 470, 2400, GY - 410), SEA, a=0.28, dur=0.1)
        sk.add(seg((-400, GY - 470), (2400, GY - 470)), w=1.6, a=0.5, dur=0.1)
        hs = []
        for (hx, hw, hh, sc) in ((-260, 360, 230, 0.8), (1700, 420, 250, 0.85), (1180, 520, 300, 1.0)):
            hs.append((hx, hw, hh))
            sk.on(4)
            P = _rect(hx, GY - hh, hx + hw, GY)
            sk.wash(P, PLASTER, a=0.55, dur=0.1)
            sk.add(np.vstack([P, P[:1]]), w=2.4, a=0.9, dur=0.1)
            sk.add(seg((hx - 12, GY - hh), (hx + hw + 12, GY - hh)), w=3.2, a=0.95, dur=0.1)   # flat roof edge
            sk.add(seg((hx - 12, GY - hh - 14), (hx + hw + 12, GY - hh - 14)), w=2.0, a=0.8, dur=0.1)
            for bx in np.arange(hx + 30, hx + hw - 10, 48):   # roof beam ends
                sk.add(ell(bx, GY - hh - 7, 5, 5), w=1.4, a=0.7, dur=0.1)
        _pre(sk)
        hx, hw, hh = hs[2]
        dx0, dx1, dtop = hx + 70, hx + 200, GY - 200
        door = np.vstack([seg((dx0, GY), (dx0, dtop)), seg((dx0, dtop), (dx1, dtop)), seg((dx1, dtop), (dx1, GY))])
        sk.on(5)
        sk.at(-1)
        sk.wash(_rect(dx0, dtop, dx1, GY), DARK, a=0.75, dur=0.0)
        sk.add(door, w=3.0, a=0.95, dur=0.0)
        sk.add(_rect(hx + 320, GY - 230, hx + 400, GY - 170)[[0, 1, 2, 3, 0]], w=2.2, a=0.9, dur=0.0)
        sk.wash(_rect(hx + 320, GY - 230, hx + 400, GY - 170), DARK, a=0.6, dur=0.0)
        ta = S.t(TM.w(51, 'settled down'))
        sk.at(ta + 0.3)
        sk.on(6)
        sk.wash(ellpoly((dx0 + dx1) / 2, GY - 70, 50, 80), ink2.HIC, a=0.55, dur=1.2)
        sk.wash(ellpoly(hx + 360, GY - 200, 32, 22), ink2.HIC, a=0.55, dur=1.2)
        # the family walks to the door, slowing to a stop beside it
        t_stop = ta
        DIST = 940.0

        def dist(u):
            k = min(1.0, max(0.0, u / max(0.1, t_stop)))
            return DIST * (1 - (1 - k) ** 2.2)
        tm = S.t(TM.w(51, 'married into'))

        def dyn(u):
            d = dist(u)
            its = []
            for kind, off, s in (('refugee_man', 0, 0.82), ('sea_woman', -120, 0.8), ('sea_child', -200, 0.62)):
                x = dx0 - 960 + d + off - 40
                ph = (d / (CB.STRIDE * s)) % 1.0
                its += CB.fig_items(CB.fig(kind, 'walk', ph), x, GY + 4, s, 1, 'sil', 20)
            # smoke from the roof
            for j in range(4):
                v = (u * 0.35 + j / 4) % 1.0
                yy = GY - hh - 20 - v * 260
                xx = hx + 430 + 30 * math.sin(v * 5 + j) + v * 40
                its.append(('w', ellpoly(xx, yy, 26 + 30 * v, 20 + 22 * v), (200, 196, 188), 0.25 * (1 - v), 3))
            return its
        S.dyn = dyn
        S.cam = ch3b_keys([(0.0, (1.55, 800, 640)), (t_stop, (1.4, 1130, 640)), (tm, (1.3, 1150, 620)),
                           (S.dur, (1.0, 1000, 540))])
    S_.append(Shot(t5101, d5101, '5101 a family settles at Ashkelon', seed=5101))

    # 5201 ---------------------------------------------------------------- the five names: one placed
    t5202 = T(52, 'The Sherden')
    NAMES = ['PELESET', 'TJEKER', 'SHEKELESH', 'DENYEN', 'WESHESH']

    def d5201(S):
        sk = S.sk
        sk.cork = True
        xs = [300, 630, 960, 1290, 1620]
        boxes = []
        for i, (n, x) in enumerate(zip(NAMES, xs)):
            y = 540 + (16 if i % 2 else -12)
            boxes.append(B.slip(sk, n, x, y, t=0.0, size=54))
        _pre(sk)
        tpl = S.t(TM.w(52, 'placed'))
        b = boxes[0]
        cx = (b[0] + b[2]) / 2
        sk.on(9)
        sk.at(tpl - 0.1)
        sk.red(poly((b[0] - 20, b[1] - 20), (b[2] + 20, b[1] - 20), (b[2] + 20, b[3] + 20), (b[0] - 20, b[3] + 20),
                    (b[0] - 20, b[1] - 22)), w=6.0, dur=0.45)
        B.slip(sk, 'PLACED', cx, b[1] - 70, t=tpl + 0.35, size=40, L=10.0)
        S.cam = ch3b_keys([(0.0, (1.2, 960, 540)), (tpl - 0.3, (1.35, 640, 530)), (S.dur, (1.55, 470, 520))])
    S_.append(B.BoardShot(t5201, d5201, '5201 one of the five names is placed', seed=5201))

    # 5202 ---------------------------------------------------------------- Sherden, Shekelesh: Sardinia, Sicily?
    t5301 = TM.ps(53) - 0.25

    def d5202(S):
        sk = S.sk
        sk.cork = True
        sk.on(4)
        B.add_paper(sk, _rect(250, 170, 1670, 910) + np.array([(0, 0), (4, 3), (0, 5), (-3, 1)]), -1.0, 0.0, L=4.0,
                    off=(8, 12))
        for (px_, py_) in ((272, 192), (1648, 192), (272, 888), (1648, 888)):
            B._pin_sprite(sk, px_, py_, -1.0, s=0.8, drop=False)
        sk.on(4.5)
        t1 = S.t(TM.w(52, 'Sherden'))
        t2 = S.t(TM.w(52, 'Shekelesh'))
        sk.at(max(0.05, t1 - 0.6))
        sk.text('SHERDEN', 520, 380, size=58, dur=0.3, track=7)
        sk.at(t2 - 0.1)
        sk.text('SHEKELESH', 520, 690, size=58, dur=0.3, track=7)
        isl = [(SARDINIA, 'Sardinia', 1300, 380, 78, S.t(TM.w(52, 'Sardinia'))),
               (SICILY, 'Sicily', 1300, 690, 66, S.t(TM.w(52, 'Sicily')))]
        for pts, nm, x, y, sc, t in isl:
            Q = ch3b_isle(pts, x - 10, y, sc)
            sk.at(t - 0.1)
            sk.wash(Q, STONE, a=0.55, dur=0.4)
            sk.add(Q, w=2.6, a=0.95, dur=0.45)
            sk.at(t + 0.25)
            sk.text(nm + '?', x + 110, y + 4, size=46, font='serif_i', dur=0.25, anchor='lm')
        tc = S.t(TM.w(52, 'came from there'))
        tg = S.t(TM.w(52, 'went there'))
        xa0, xa1 = 790, 1180
        sk.on(5)
        for ya in (380, 690):
            # 'came from there': an arrow from the island to the name
            sk.at(tc)
            sk.add(seg((xa1, ya - 24), (xa0, ya - 24)), w=3.4, a=0.9, dur=0.3)
            sk.add(poly((xa0 + 24, ya - 38), (xa0, ya - 24), (xa0 + 24, ya - 10)), w=3.4, a=0.9, dur=0.1)
        for ya in (380, 690):
            # 'or went there later': an arrow the other way, dashed
            sk.at(tg)
            for xa in np.arange(xa0, xa1 - 20, 34):
                sk.add(seg((xa, ya + 24), (min(xa + 20, xa1), ya + 24)), w=3.4, a=0.9, dur=0.03, adv=1.0, wob=0)
            sk.add(poly((xa1 - 24, ya + 10), (xa1, ya + 24), (xa1 - 24, ya + 38)), w=3.4, a=0.9, dur=0.1)
        sk.at(S.t(TM.w(52, 'nobody knows')))
        sk.text('?', 965, 545, size=130, red=True, dur=0.2)
        S.cam = ch3b_keys([(0.0, (1.35, 700, 530)), (S.t(TM.w(52, 'Sardinia')) - 0.2, (1.25, 880, 535)),
                           (S.dur, (1.16, 960, 540))])
    S_.append(B.BoardShot(t5202, d5202, '5202 Sherden and Shekelesh: Sardinia? Sicily?', seed=5202))

    # 5301 ---------------------------------------------------------------- the first threads
    t5302 = T(53, 'Mycenae and Tiryns')

    def d5301(S):
        sk = S.sk
        B.board(sk, 0, 4, pre=True, pins=ALL, cards=(1,), ground='stone')
        B.tag(sk, 'F', 300, 520, pre=True, ang=0.08)
        _pre(sk)
        tu = S.t(TM.w(53, 'Ugarit'))
        te = S.t(TM.w(53, 'Egypt'))
        tp = S.t(TM.w(53, 'Pylos'))
        B.thread(sk, 'c1', 'ugarit', tu - 0.1, 1.1, 1)
        B.thread(sk, 'c1', 'egypt', te - 0.1, 1.1, 1)
        B.thread(sk, 'c1', 'pylos', tp - 0.1, 0.8, 1, style='dotted')
        ux, uy = B.pin_xy('ugarit')
        ex, ey = B.pin_xy('egypt')
        px, py = B.pin_xy('pylos')
        S.cam = ch3b_keys([(0.0, (1.9, 420, 260)), (tu - 0.3, (1.6, 600, 300)), (tu + 1.1, (1.45, 1100, 470)),
                           (te - 0.4, (1.4, 1080, 560)), (te + 1.0, (1.45, 960, 700)), (tp - 0.4, (1.4, 820, 560)),
                           (tp + 0.8, (1.6, 600, 400)), (S.dur, (1.7, 580, 380))])
    S_.append(B.BoardShot(t5301, d5301, '5301 the first threads: Ugarit, Egypt, Pylos', seed=5301))

    # 5302 ---------------------------------------------------------------- Mycenae and Tiryns: no evidence
    t5401 = TM.ps(54) - 0.25

    def d5302(S):
        sk = S.sk
        B.board(sk, 0, 4, pre=True, pins=ALL, cards=(1,), ground='stone')
        B.tag(sk, 'F', 300, 520, pre=True, ang=0.08)
        for a, b, st in (('ugarit', 1, 'solid'), ('egypt', 1, 'solid'), ('pylos', 1, 'dotted')):
            B.thread(sk, 'c1', a, 0, 1, b, style=st, pre=True)
        _pre(sk)
        mx, my = B.pin_xy('mycenae')
        tx, ty = B.pin_xy('tiryns')
        cx, cy = (mx + tx) / 2 + 6, (my + ty) / 2
        tn = S.t(TM.w(53, 'no direct'))
        sk.on(20)
        sk.at(tn - 0.1)
        sk.add(quad((tx - 4, ty + 16), (tx - 20, ty + 60), (tx - 50, ty + 92)), w=2.4, a=0.9, dur=0.3)
        sk.at(tn + 0.2)
        sk.text('no direct', tx - 80, ty + 112, size=24, font='serif_i', dur=0.2)
        sk.text('evidence', tx - 80, ty + 140, size=24, font='serif_i', dur=0.2)
        S.cam = ch3b_keys([(0.0, (2.3, 700, 430)), (S.dur, (2.7, 660, 480))])
    S_.append(B.BoardShot(t5302, d5302, '5302 Mycenae and Tiryns: no direct evidence', seed=5302))

    # 5401 ---------------------------------------------------------------- Hattusa: no thread
    t5402 = T(54, 'The strangers')
    HX, HY = B.pin_xy('hattusa')
    A1 = B.card_anchor(1)
    SHORT = (1080.0, 300.0)
    FALL = (1050.0, 345.0)

    def hatt_thread(v, swing, fall):
        """the thread from card 1: its end flies out toward Hattusa (swing 0..1), stops well short, then drops slack
        (fall 0..1) and hangs"""
        if v < 0:
            return []
        a = np.array(A1, float)
        k = min(1.0, max(0.0, swing))
        tgt = np.array(SHORT)
        e = a + (tgt - a) * (1 - (1 - k) ** 2)
        f = ss(max(0.0, fall)) if k >= 1 else 0.0
        e = e + (np.array(FALL) - tgt) * f + np.array((0.0, 3.0 * math.sin(v * 2.0) * f))
        P = B.thread_path(a, e, 18 + 50 * f)
        return [('line', P, 9.0, B.THREAD[1], 1.0, 'thread', True)]

    def d5401(S):
        sk = S.sk
        B.board(sk, 0, 4, pre=True, pins=ALL, cards=(1,), ground='stone')
        B.tag(sk, 'F', 300, 520, pre=True, ang=0.08)
        for a, b, st in (('ugarit', 1, 'solid'), ('egypt', 1, 'solid'), ('pylos', 1, 'dotted')):
            B.thread(sk, 'c1', a, 0, 1, b, style=st, pre=True)
        _pre(sk)
        th = S.t(TM.w(54, 'Hattusa'))
        tk = S.t(TM.w(54, 'hundreds of'))
        tn = S.t(TM.w(54, 'no thread'))
        ts0, ts1 = th - 0.2, th + 1.1
        B.add_colour(sk, lambda v: hatt_thread(v, (v + 0.0) / (ts1 - ts0), (v - (tn - 0.3 - ts0)) / 0.9),
                     ts0, L=55)
        # far from the sea: a dashed ink measure from the south coast up to Hattusa
        cx_, cy_ = B.PROJ(33.6, 36.25)
        sk.on(20)
        P = seg((cx_, cy_), (HX + 4, HY + 22), 60)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        for s0 in np.arange(0, d[-1], 18):
            m = (d >= s0) & (d <= s0 + 9)
            if m.sum() >= 2:
                sk.at(tk + 0.8 * s0 / d[-1])
                sk.add(P[m], w=2.4, a=0.85, dur=0.03, adv=1.0, wob=0)
        sk.at(tk + 0.9)
        mxx, myy = (cx_ + HX) / 2, (cy_ + HY) / 2
        sk.text('far from the sea', mxx + 26, myy + 20, size=22, font='serif_i', dur=0.3, anchor='lm')
        S.cam = ch3b_keys([(0.0, (1.5, 760, 320)), (ts1, (1.75, 1060, 330)), (tk + 0.4, (2.1, 1160, 360)),
                           (tn - 0.3, (2.1, 1140, 340)), (S.dur, (2.2, 1120, 330))])
    S_.append(B.BoardShot(t5401, d5401, '5401 Hattusa: no thread', seed=5401))

    # 5402 ---------------------------------------------------------------- not the whole answer
    def d5402(S):
        sk = S.sk
        B.board(sk, 0, 4, pre=True, pins=ALL, cards=(1,), ground='stone')
        B.tag(sk, 'F', 300, 520, pre=True, ang=0.08)
        for a, b, st in (('ugarit', 1, 'solid'), ('egypt', 1, 'solid'), ('pylos', 1, 'dotted')):
            B.thread(sk, 'c1', a, 0, 1, b, style=st, pre=True)
        _pre(sk)
        B.add_colour(sk, lambda v: hatt_thread(v + 20, 1.0, 1.0), 0.0, L=55)
        cx_, cy_ = B.PROJ(33.6, 36.25)
        sk.on(20)
        sk.at(-1)
        P = seg((cx_, cy_), (HX + 4, HY + 22), 60)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        for s0 in np.arange(0, d[-1], 18):
            m = (d >= s0) & (d <= s0 + 9)
            if m.sum() >= 2:
                sk.add(P[m], w=2.4, a=0.85, dur=0.0, adv=1.0, wob=0)
        ts = S.t(TM.w(54, 'something reached'))
        sk.on(21)
        sk.at(ts)
        B.slip(sk, '?', HX + 120, HY + 80, t=ts, size=72)
        S.cam = ch3b_keys([(0.0, (2.1, 1130, 340)), (ts - 0.4, (1.25, 1000, 470)), (S.dur, (1.12, 960, 520))])
    S_.append(B.BoardShot(t5402, d5402, '5402 not the whole answer', seed=5402))
    return S_


# the ox-cart close-up: rings (x, y, rx, ry, phrase) placed on the 'oxcarts' variant (see the preview sheet)
OXC_RINGS = [(955, 700, 112, 112, 'solid wheels'), (1330, 610, 175, 120, 'oxen'), (965, 455, 150, 78, 'women and')]
