"""Lost Worlds film 2 (The Bronze Age Collapse): the HAND-OFF (p104-p107) and the end card. No chapter card.

  10401 p104 the full board; threads, cards, then pins lifted off one by one: only Troy is left
  10402 p104 ('But one pin') push in on Troy; a pencil ring and 'no thread'
  10501 p105 ('On a hill') a walled city on a hill above the straits, smoke on its walls, small ships below;
             'about 1180 BCE'. Slow push from the strait to the city.
  10502 p105 ('No tablet') close on the walls: a blank clay tablet hangs on a nail
  10601 p106 ('Yet centuries later') a lyre; its strings' lines run out and draw a fleet crossing to a walled city;
             ten tally strokes on 'ten years of war'
  10701 p107 ('Was that') Troy's pin close: nine thin layer lines under it; 'memory?' / 'invention?'
  10702 p107 ('That is our next') the board with the Troy pin: NEXT CASE: TROY; the end card; held END_CARD s after the
             last word while a thread finally runs from the new case slip to the Troy pin.
Helpers (chend_*): the Troy set (hill, walls, towers, houses, strait, smoke), the lyre, small galleys.
"""
import math
import numpy as np
import ink2
from ink2 import seg, smooth, ellpoly, ell
import myth
from myth import env, ss
import board as B
import cards as K
import props_ba as PB
from ch7 import ch7_push, ch7_slip

ink2.RED = np.array(B.VERDIGRIS, np.float32)
ALL = B.SCENES + ('egypt',)


def chend_troy(sk):
    """the city on its hill above the strait (all pre). Returns anchors."""
    sk.on(0).at(0)
    sk.wash(K._rect(-60, -60, 2000, 440), (206, 210, 204), 0.35, 0.0)
    # the far shore across the strait
    sk.on(1)
    far = smooth((-60, 380), (200, 330), (480, 352), (760, 318), (1040, 350), (1300, 340), (1980, 372), n=120)
    sk.add(far, w=1.6, a=0.45)
    sk.wash(np.vstack([far, [(1980, 400), (-60, 400)]]), (150, 156, 118), 0.28, 0.0)
    # the strait
    sk.on(2)
    sk.wash(K._rect(-60, 392, 1980, 620), (112, 146, 150), 0.4, 0.0)
    sk.add(seg((-60, 394), (1980, 394)), w=1.4, a=0.5)
    for i in range(10):
        y = 420 + i * 20
        x = (i * 397) % 1500
        sk.add(seg((x, y), (x + 110 + 8 * i, y)), w=1.0, a=0.25)
    # the near plain and the hill
    sk.on(3)
    shore = smooth((-60, 600), (500, 620), (900, 610), (1980, 640), n=60)
    sk.wash(np.vstack([shore, [(1980, 1140), (-60, 1140)]]), (204, 180, 126), 0.38, 0.0)
    sk.add(shore, w=1.8, a=0.6)
    hill = smooth((260, 1140), (560, 860), (800, 680), (980, 560), (1120, 500), (1360, 488), (1600, 500), (1760, 580), (1980, 680), n=100)
    sk.wash(np.vstack([hill, [(1980, 1140)]]), (170, 150, 104), 0.38, 0.0)
    sk.add(hill, w=2.2, a=0.75)
    # walls: battered (sloping) stone, with two towers
    sk.on(5)
    wb, wt = 560, 455
    x0, x1 = 1090, 1640
    wall = np.array([(x0, wb), (x0 + 26, wt), (x1 - 26, wt), (x1, wb), (x0, wb)])
    sk.occ(wall, dur=0.0)
    sk.wash(wall, (196, 182, 152), 0.6, 0.0)
    sk.add(wall, w=2.4)
    rng = np.random.default_rng(5)
    for k, y in enumerate(range(wt + 14, wb, 16)):
        f = (y - wt) / (wb - wt)
        xa, xb = x0 + 26 * (1 - f), x1 - 26 * (1 - f)
        sk.add(seg((xa, y), (xb, y)), w=1.0, a=0.45, wob=0.3)
        for xx in np.arange(xa + (k % 2) * 22, xb, 44):
            sk.add(seg((xx, y - 16), (xx, y)), w=0.9, a=0.35, wob=0.1)
    towers = []
    for tx in (1230, 1480):
        T = np.array([(tx - 40, wb + 2), (tx - 34, wt - 70), (tx + 34, wt - 70), (tx + 40, wb + 2), (tx - 40, wb + 2)])
        sk.occ(T, dur=0.0)
        sk.wash(T, (200, 186, 156), 0.65, 0.0)
        sk.add(T, w=2.4)
        for y in range(wt - 54, wb, 18):
            sk.add(seg((tx - 36, y), (tx + 36, y)), w=0.9, a=0.4, wob=0.2)
        sk.add(seg((tx - 8, wt - 40), (tx - 8, wt - 20)), w=3.0)
        towers.append(tx)
    # houses inside, above the wall line (flat roofs), some blackened
    sk.on(4)
    for i, hx in enumerate(range(1130, 1600, 58)):
        hh = 40 + (i * 13) % 26
        Hs = K._rect(hx, wt - hh, hx + 50, wt + 4)
        sk.occ(Hs, dur=0.0)
        sk.wash(Hs, (190, 172, 140) if i % 3 else (130, 110, 92), 0.55, 0.0)
        sk.add(K._close(Hs), w=1.6, a=0.8)
    # soot on the wall top
    sk.on(5.5)
    for sx in (1180, 1330, 1560):
        sk.wash(ellpoly(sx, wt + 12, 60, 22, 20), (70, 54, 44), 0.35, 0.0)
    for x in (300, 820, 1700):
        sk.on(3.5)
        sk.add(smooth((x, 900), (x + 10, 884), (x + 22, 900)), w=1.2, a=0.4)
    myth.predrawn(sk, 0)
    return dict(wall=(x0, wt, x1, wb), towers=towers)


def chend_smoke(u, pts=((1180, 430), (1330, 420), (1560, 430)), L=6):
    out = []
    for i, (x, y) in enumerate(pts):
        for k in range(5):
            ph = (u * 0.12 + k / 5 + i * 0.3) % 1.0
            r = 18 + 70 * ph
            cx = x + 40 * ph + 12 * math.sin(3 * ph + i)
            cy = y - 260 * ph
            a = 0.22 * math.sin(math.pi * ph)
            out.append(('w', ellpoly(cx, cy, r * 0.55, r * 0.9, 20), (96, 88, 82), a * 0.8, L))
    return out


def chend_strait_ships(u):
    out = []
    for i, (x, y, s, sp) in enumerate(((240, 470, 0.16, 9.0), (560, 520, 0.2, -7.0), (900, 455, 0.13, 6.0))):
        its, _ = PB.ship_items('merchant', x + sp * u, y, s=s, f=1 if sp > 0 else -1, u=u + i, L=2.5, bob=0.4,
                               wake=0.4, speed=0.0)
        out += its
    return out


def chend_galley(x, y, s=1.0, L=50, a=1.0):
    """a small schematic galley (ink): hull, mast, square sail, oar ticks"""
    hull = smooth((x - 70 * s, y - 14 * s), (x - 40 * s, y + 8 * s), (x + 40 * s, y + 8 * s), (x + 74 * s, y - 20 * s), n=24)
    out = [('s', hull, 2.4, a, L), ('s', seg((x - 64 * s, y - 6 * s), (x + 66 * s, y - 10 * s)), 1.6, a, L),
           ('s', seg((x, y - 6 * s), (x, y - 70 * s)), 2.0, a, L)]
    sail = K._rect(x - 26 * s, y - 66 * s, x + 26 * s, y - 24 * s)
    out += [('w', sail, (224, 210, 180), 0.8 * a, L - 0.1), ('s', K._close(sail), 1.6, a, L)]
    for k in range(6):
        ox = x - 44 * s + k * 17 * s
        out.append(('s', seg((ox, y + 2 * s), (ox - 10 * s, y + 22 * s)), 1.2, a, L))
    return out


def chend_city_small(sk, x, y):
    sk.add(smooth((x - 220, y + 60), (x - 120, y - 10), (x + 120, y - 16), (x + 230, y + 60), n=40), w=2.0, a=0.8)
    W = np.array([(x - 110, y - 10), (x - 100, y - 70), (x + 100, y - 70), (x + 110, y - 14), (x - 110, y - 10)])
    sk.wash(W, (196, 182, 152), 0.5, 0.3)
    sk.add(W, w=2.0)
    for tx in (x - 60, x + 50):
        T = np.array([(tx - 18, y - 70), (tx - 16, y - 110), (tx + 16, y - 110), (tx + 18, y - 70)])
        sk.wash(np.vstack([T, T[:1]]), (200, 186, 156), 0.55, 0.3)
        sk.add(T, w=2.0)


def chend_lyre(sk, x, y, s=1.0):
    """a lyre (phorminx): a round sound box, two curved arms, a crossbar and five strings"""
    box = smooth((x - 70 * s, y - 40 * s), (x - 80 * s, y + 40 * s), (x, y + 90 * s), (x + 80 * s, y + 40 * s),
                 (x + 70 * s, y - 40 * s), n=60)
    sk.wash(np.vstack([box, box[:1]]), (176, 128, 80), 0.5, 0.4)
    sk.add(box, w=2.6)
    sk.add(seg((x - 70 * s, y - 40 * s), (x + 70 * s, y - 40 * s)), w=2.2)
    for f in (-1, 1):
        sk.add(smooth((x + f * 62 * s, y - 40 * s), (x + f * 90 * s, y - 130 * s), (x + f * 70 * s, y - 220 * s),
                      (x + f * 84 * s, y - 250 * s), n=40), w=3.0)
    sk.add(seg((x - 82 * s, y - 228 * s), (x + 82 * s, y - 228 * s)), w=3.0)
    for k in range(5):
        xx = x + (k - 2) * 18 * s
        sk.add(seg((xx, y - 228 * s), (xx, y + 50 * s)), w=1.1, a=0.8)
    return [(x + (k - 2) * 18 * s, y - 100 * s) for k in range(5)]


def shots(TM):
    BS = B.BoardShot
    out = []

    # ------------------------------------------------ 10401 the board comes down
    t10401 = TM.ps(104) - 0.25

    def d10401(S):
        sk = S.sk
        an = B.board(sk, 0, 3, pre=True, pins=ALL, cards=(1, 2, 3, 4))
        B.empty_to(sk, an, keep=('troy',), t0=0.2, dur=min(2.3, S.dur - 0.7))
        S.cam = myth.drift(1.05, (930, 520), 1.0, (960, 540), S.dur)
    out.append(BS(t10401, d10401, '10401 the board comes down', seed=1041))

    # ------------------------------------------------ 10402 one pin left: Troy
    t10402 = TM.w(104, 'But one pin') - 0.25

    def d10402(S):
        sk = S.sk
        B.map_sheet(sk, pre=True)
        B.pin(sk, 'troy', pre=True)
        tx, ty = B.pin_xy('troy')
        u = S.t(TM.w(104, 'never ran')) - 0.2
        sk.on(4.5).at(u)
        sk.add(ell(tx - 40, ty + 2, 150, 70, 200, 25), w=2.2, a=0.75, wob=0.5, dur=0.8)
        sk.at(u + 0.9)
        K._text(sk, 'no thread', tx + 200, ty - 10, size=40, font='hand', dur=0.4)
        S.cam = ch7_push((1.0, 960, 540), (2.3, tx - 40, ty + 30), 0.2, S.dur - 0.4)
    out.append(BS(t10402, d10402, '10402 the Troy pin', seed=1042))

    # ------------------------------------------------ 10501 the walled city above the straits
    t10501 = TM.w(105, 'On a hill') - 0.25

    def d10501(S):
        sk = S.sk
        chend_troy(sk)
        u = S.t(TM.w(105, 'eleven eighty')) - 0.3
        sk.on(80).at(u)
        K._text(sk, 'about 1180 BCE', 1040, 190, size=60, font='serif_i', dur=0.5)
        sk.at(u + 0.5)
        sk.red(seg((870, 236), (1210, 236)), w=3.0, dur=0.3)
        sk.at(S.t(TM.w(105, 'straits')) - 0.1)
        K._text(sk, 'the straits', 520, 575, size=36, font='serif_i', a=0.85, dur=0.3)
        S.dyn = lambda u_: chend_strait_ships(u_) + chend_smoke(u_)
        S.cam = myth.drift(1.2, (820, 520), 1.5, (1330, 470), S.dur)
    out.append(myth.Shot(t10501, d10501, '10501 the city above the straits', seed=1051))

    # ------------------------------------------------ 10502 no tablet tells us who
    t10502 = TM.w(105, 'No tablet') - 0.25

    def d10502(S):
        sk = S.sk
        chend_troy(sk)
        sk.on(8).at(0)
        nx, ny = 1385, 470
        sk.inkfill(ellpoly(nx, ny, 4, 4, 10), dur=0.0)
        sk.add(seg((nx, ny), (nx - 22, ny + 30)), w=1.3, dur=0.0)
        sk.add(seg((nx, ny), (nx + 22, ny + 30)), w=1.3, dur=0.0)
        T = np.array([(nx - 34, ny + 28), (nx + 34, ny + 28), (nx + 32, ny + 96), (nx - 32, ny + 98), (nx - 34, ny + 28)])
        sk.occ(T, dur=0.0)
        sk.wash(T, (190, 128, 92), 0.7, 0.0)
        sk.add(T, w=2.0, dur=0.0)
        myth.predrawn(sk, 0)
        S.dyn = lambda u_: chend_smoke(u_ + 3.0)
        S.cam = myth.drift(2.2, (1330, 500), 2.9, (1385, 525), S.dur)
    out.append(myth.Shot(t10502, d10502, '10502 a blank tablet', seed=1052))

    # ------------------------------------------------ 10601 poets, a fleet, ten years
    t10601 = TM.w(106, 'Yet centuries') - 0.25

    def d10601(S):
        sk = S.sk
        sk.on(0).at(0)
        sk.wash(K._rect(-60, -60, 1980, 1140), (236, 224, 200), 0.3, 0.0)
        sea = 690
        sk.add(seg((-60, sea), (1980, sea)), w=1.4, a=0.5)
        sk.wash(K._rect(-60, sea, 1980, 1140), (130, 156, 156), 0.25, 0.0)
        strings = chend_lyre(sk, 300, 620, 1.3)
        myth.predrawn(sk, 0)
        sk.on(10).at(0.1)
        K._text(sk, 'centuries later', 300, 170, size=50, font='serif_i', dur=0.5)
        ug = S.t(TM.w(106, 'Greek poets'))
        sk.at(ug)
        K._text(sk, 'Greek poets sang', 300, 950, size=40, font='serif_i', dur=0.4)
        # the sung lines: ink strands leaving the strings toward the sea
        us = S.t(TM.w(106, 'sang of'))
        for k, (x, y) in enumerate(strings):
            sk.at(us + 0.12 * k)
            sk.add(smooth((x, y), (560, y - 40 + 14 * k), (760, 600 + 12 * k), (900, sea - 30 + 6 * k), n=50),
                   w=1.3, a=0.55, wob=0.6, dur=1.4)
        uc = S.t(TM.w(106, 'such a city'))
        sk.on(9).at(uc)
        chend_city_small(sk, 1640, 620)
        ut = S.t(TM.w(106, 'ten years'))
        sk.on(10)
        for k in range(10):
            sk.at(ut + 0.1 * k)
            xx = 1530 + k * 24 + (12 if k >= 5 else 0)
            if k == 4 or k == 9:
                sk.add(seg((xx - 100, 780), (xx + 4, 720)), w=2.6, dur=0.12)
            else:
                sk.add(seg((xx, 716), (xx, 786)), w=2.6, dur=0.12)
        sk.at(ut + 1.1)
        K._text(sk, 'ten years of war', 1640, 840, size=44, font='serif_i', dur=0.4)
        ua = S.t(TM.w(106, 'an army'))

        def fleet(u):
            if u < ua - 0.6:
                return []
            o = []
            for i in range(5):
                a = min(1.0, max(0.0, (u - ua + 0.6 - 0.25 * i) / 0.3))
                if a <= 0:
                    continue
                x = 880 + i * 95 + 28 * (u - ua) - (i % 2) * 40
                y = sea - 4 + (i % 2) * 34 + 3 * math.sin(u * 1.5 + i)
                o += chend_galley(x, y, 1.1, L=20 + i * 0.1, a=a)
            return o
        S.dyn = fleet
        S.cam = myth.drift(1.0, (960, 540), 1.08, (1050, 540), S.dur)
    out.append(myth.Shot(t10601, d10601, '10601 the poets\' war', seed=1061))

    # ------------------------------------------------ 10701 memory or invention
    t10701 = TM.w(107, 'Was that') - 0.25

    def d10701(S):
        sk = S.sk
        B.map_sheet(sk, pre=True)
        B.pin(sk, 'troy', pre=True)
        tx, ty = B.pin_xy('troy')
        sk.on(4.5).at(0)
        sk.add(ell(tx - 40, ty + 2, 150, 70, 200, 25), w=2.2, a=0.75, wob=0.5, dur=0.0)
        K._text(sk, 'no thread', tx + 200, ty - 10, size=40, font='hand', dur=0.0)
        myth.predrawn(sk, 0)
        u0 = S.t(TM.w(107, 'Was that')) + 0.2
        sk.on(4.6)
        for k in range(9):        # nine layers under the city
            sk.at(u0 + 0.12 * k)
            sk.add(seg((tx + 20, ty + 44 + 8 * k), (tx + 130 - 4 * k, ty + 44 + 8 * k)), w=1.6, a=0.8, dur=0.12)
        sk.at(u0 + 1.2)
        K._text(sk, 'nine cities, one on another', tx + 90, ty + 150, size=26, font='serif_i', dur=0.3)
        ch7_slip(sk, 'memory?', tx - 120, ty - 90, S.t(TM.w(107, 'memory')) - 0.1, size=34, font='serif_i')
        ch7_slip(sk, 'invention?', tx + 110, ty - 90, S.t(TM.w(107, 'invention')) - 0.1, size=34, font='serif_i')
        S.cam = myth.drift(2.2, (tx + 20, ty + 30), 2.4, (tx + 40, ty + 20), S.dur)
    out.append(BS(t10701, d10701, '10701 memory or invention', seed=1071))

    # ------------------------------------------------ 10702 next case: Troy, the end card
    t10702 = TM.w(107, 'That is our') - 0.25

    def d10702(S):
        sk = S.sk
        B.map_sheet(sk, pre=True)
        B.pin(sk, 'troy', pre=True)
        tx, ty = B.pin_xy('troy')
        un = S.t(TM.w(107, 'next case'))
        sx, sy = 700, 640
        ch7_slip(sk, 'NEXT CASE: TROY', sx, sy, un, size=44)
        ue = S.t(TM.pe(107)) + 0.4
        B.end_card(sk, ue, 3.0)
        B.thread(sk, (sx, sy - 30), 'troy', ue + 1.6, 5.5, 1)
        S.cam = myth.drift(1.25, (tx + 20, ty + 220), 1.0, (960, 540), min(S.dur, ue + 1.0))
    out.append(BS(t10702, d10702, '10702 next case: Troy; end card', seed=1072))
    return out
