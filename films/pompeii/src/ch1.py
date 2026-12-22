"""Lost Worlds film 1 (Pompeii): CHAPTER I "The Day Before" (morning), voice parts p6-p21, after hour card I.

The bay map, named place by place (p6-p8: one map, three framings, each new thing inked as it is named), one street
of Pompeii on the day before (p9-p10: bakery, loaves, bar, fuller's vats, stepping stones), the talking walls (p11-p12:
the Vatia notice and the scratched couplet, each with our English), the ordinary town and its count (p13), the
earthquake remembered in pale ink and Seneca's sheep (p14), the repairs (p15), the green mountain famous for wine
(p16), Strabo's burnt summit and the missing word (p17-p18), the tremors (p19), the small things to come back to
(p20), and the last ordinary morning with the clock strip arriving at the seventh hour (p21).

Every time comes from TM (TM.ps / TM.w / TM.sent_end), never fixed seconds. Shot numbers follow script 5e.
Helpers come from ch0 (ch0_keys, ch0_Fig, ch0_column, ch0_hud ...). Light: clean noon paper all chapter.
"""
import math
import numpy as np
import ink2
from ink2 import Sketch, at_time, seg, smooth, arc, ell, ellpoly, quad
import myth
from myth import Shot, env, ss
import cards
import sets
import cast
import fx
from pal import ASH, OLIVE, SEA, STONE, UMBERW, LINEN, OCHRE, TERRA, RUST, BRICK, VINE, CREAMW
from ch0 import (ch0_scr, ch0_keys, ch0_ink, ch0_static, ch0_shift, ch0_alpha, ch0_hud, ch0_hud_dyn, ch0_Fig, ch0_column,
                 ch0_Walkers, ch0_terrace, ch0_boy_at_table, ch0_seal_hud, MOTHER, BOY, TERRACE_COL)

MAP_SEED = 3
STREET_SEED = 31


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _note(sk, txt, x, y, t0, size=46, point=None, anchor='lm', font=None):
    """a margin note (italic, haloed so no line runs through it) at shot time t0"""
    return cards.margin_note(sk, txt, x, y, size=size, t0=t0, dur=0.5, point=point, anchor=anchor, font=font)


def _caption_hud(txt, t0, sub=None, x=120, y=985, size=46):
    return ch0_hud(lambda s_: cards.caption(s_, txt, x=x, y=y, size=size, t0=t0, dur=0.5, sub=sub))


# =================================================================== p6-p8: the bay, named place by place
def _bay_map(sk, t0=-50.0, dur=2.6):
    return cards.lw_map(sk, 'bay', t0=t0, dur=dur, labels=False, title=True, seed=MAP_SEED)


def _mk_place(sk, m, key, t0, label=True):
    x, y = m['pts'][key]
    offs = {'misenum': (0, -40), 'herculaneum': (-93, -57), 'pompeii': (112, -12), 'stabiae': (122, 34)}
    sk.at(t0)
    cards._dot(sk, x, y, r=6)
    if label:
        dx, dy = offs[key]
        cards._mlabel(sk, key.upper(), x + dx, y + dy, size=cards.LBL_MIN)


def _ov_misenum(sk, m, t0):
    """MISENUM, the dot and the fleet ticked in the harbour"""
    _mk_place(sk, m, 'misenum', t0)
    x, y = m['pts']['misenum']
    cards.map_ships(sk, m, [(x + 34, y + 30), (x + 70, y + 36), (x + 106, y + 30), (x + 52, y + 58), (x + 90, y + 62)],
                    t0=t0 + 0.6, s=0.34)
    sk.at(t0 + 1.0)
    cards._text(sk, 'the fleet', x + 74, y + 106, size=40, font='serif_i')


def _ov_sight(sk, m, t0):
    """the dotted line of sight from the cape across the water: about 30 km"""
    sk.at(t0)
    A, B = np.array(m['pts']['misenum'], float), np.array(m['pts']['vesuvius'], float)
    cards._dotted(sk, np.vstack([A, B]), red=False, dash=12, gap=9, w=2.4, dur=0.8)
    cards._mlabel(sk, 'about 30 km', 840, 452, size=cards.LBL_MIN, caps=False)      # under the line, in the sea


def _ov_vesuvius(sk, m, t0):
    """a single mountain drawn in profile on the map, green wash, tiny vine rows"""
    x, y = m['pts']['vesuvius']
    sk.at(t0)
    cone = sets.cone_profile(x, y + 14, 58, 40, seed=5)
    sk.occ(np.vstack([cone, [(cone[-1][0], y + 14), (cone[0][0], y + 14)]]), dur=0.1)
    sk.add(cone, w=2.4, wob=0.2, dur=0.5)
    sk.wash(np.vstack([cone, [(cone[-1][0], y + 14), (cone[0][0], y + 14)]]), (128, 150, 96), 0.45)
    for j in range(4):
        yy = y + 2 - j * 7
        sk.add(seg((x - 34 + j * 7, yy), (x + 30 - j * 7, yy - 3)), w=1.0, a=0.55, wob=0.1, dur=0.05)
    cards._mlabel(sk, 'VESUVIUS', x + 62, y - 66, size=cards.LBL_MIN)


def _ov_herculaneum(sk, m, t0):
    _mk_place(sk, m, 'herculaneum', t0)


def _ov_pompeii(sk, m, t0, t_town=None):
    """the river Sarnus winding to the bay, a walled town-shape near its mouth, the 10 km scale tick"""
    P = m['P']
    sk.at(t0)
    river = np.array([P(14.468, 40.727), P(14.49, 40.733), P(14.505, 40.728), P(14.525, 40.737), P(14.55, 40.733),
                      P(14.58, 40.742)])
    sk.add(smooth(*river), w=2.0, a=0.85, wob=0.3, dur=0.8)
    xs, ys = river[2]
    cards._mlabel(sk, 'river Sarnus', 1425, 590, size=40, caps=False)
    x, y = m['pts']['pompeii']
    sk.at(t0 + 0.4 if t_town is None else t_town)
    wall = np.array([(x + 24 * math.cos(a) * (1 + 0.18 * math.sin(3 * a)), y + 14 * math.sin(a)) for a in
                     np.linspace(0, 2 * math.pi, 24)])
    sk.occ(wall, dur=0.1)
    sk.add(wall, w=2.4, wob=0.2, dur=0.4)
    sk.wash(wall, OCHRE, 0.4)
    cards._mlabel(sk, 'POMPEII', x + 112, y - 12, size=cards.LBL_MIN)


def _ov_scale10(sk, m, t0):
    sk.at(t0)
    A, B = np.array(m['pts']['vesuvius'], float), np.array(m['pts']['pompeii'], float)
    sk.add(np.vstack([A, B]), w=2.0, wob=0.1, dur=0.5)
    for P_ in (A, B):
        sk.add(seg(P_ + (-8, -5), P_ + (8, 5)), w=2.0, wob=0.05, dur=0.05)
    cards._mlabel(sk, 'about 10 km', 1335, 440, size=cards.LBL_MIN, caps=False)


def _ov_stabiae(sk, m, t0):
    """a row of small villa marks on the bluff, and the name"""
    x, y = m['pts']['stabiae']
    sk.at(t0)
    for j in range(5):
        vx, vy = x - 30 + j * 16, y - 8 + abs(j - 2) * 3
        sq = _rect(vx - 5, vy - 6, vx + 5, vy + 2)
        sk.add(np.vstack([sq, sq[:1]]), w=1.2, wob=0.05, dur=0.05)
        sk.add(np.array([(vx - 7, vy - 6), (vx, vy - 11), (vx + 7, vy - 6)]), w=1.2, wob=0.05, dur=0.05)
    _mk_place(sk, m, 'stabiae', t0 + 0.3)


def _map_base(sk, upto):
    """the bay map with everything named before this shot already there"""
    m = _bay_map(sk, t0=-50.0)
    for fn in upto:
        fn(sk, m, -50.0)
    return m


def d013_map(TM):
    """p6: the coastline inks from the north (the cape, the curve of the bay); 'a bite taken out of the Italian
    coast' (the water of the bay washed in); the naval base of Misenum and its fleet on its northern tip"""
    def draw(S):
        sk = S.sk
        m = _bay_map(sk, t0=0.0, dur=min(4.0, S.t(TM.sent_end(6, 1)) - 0.2))
        t_bite = S.t(TM.w(6, 'a bite'))
        t_mis = S.t(TM.w(6, 'Misenum'))
        px0, py0, px1, py1 = m['panel']
        sk.on(20)
        _ov_misenum(sk, m, t_mis - 0.2)
        mx, my = m['pts']['misenum']
        # the camera follows the pen down the coast from the north, then pulls back; pushes in on the cape
        S.cam = cards.safe_cam(ch0_keys([(0.0, (1.3, px0 + 420, py0 + 230)), (1.6, (1.25, 960, py0 + 260)),
                                         (t_bite, (1.0, 960, 540)), (t_mis - 0.3, (1.02, 940, 540)),
                                         (S.dur, (1.28, mx + 60, my + 40))]),
                               [cards.text_box_world('MISENUM', mx, my - 40, cards.LBL_MIN, track=7, pad=12),
                                cards.text_box_world('the fleet', mx + 74, my + 106, 40, 'serif_i', pad=12)])
        S.night = 0.0
    return draw


def d016_map(TM):
    """p7: the line of sight to the far shore (about 30 km), a single mountain (VESUVIUS), Herculaneum at its western
    foot, the river Sarnus, Pompeii near its mouth, 10 km south-east of the summit"""
    def draw(S):
        sk = S.sk
        m = _map_base(sk, [_ov_misenum])
        t_30 = S.t(TM.w(7, 'about thirty'))
        t_mtn = S.t(TM.w(7, 'a single mountain'))
        t_her = S.t(TM.w(7, 'Herculaneum'))
        t_ten = S.t(TM.w(7, 'ten kilometres'))
        t_sar = S.t(TM.w(7, 'the river Sarnus'))
        t_pom = S.t(TM.w(7, 'is Pompeii'))
        sk.on(20)
        _ov_sight(sk, m, t_30 - 0.2)
        _ov_vesuvius(sk, m, t_mtn - 0.3)
        _ov_herculaneum(sk, m, t_her - 0.2)
        _ov_scale10(sk, m, t_ten - 0.1)
        _ov_pompeii(sk, m, t_sar - 0.3, t_town=t_pom - 0.3)
        mx, my = m['pts']['misenum']
        vx, vy = m['pts']['vesuvius']
        hx, hy = m['pts']['herculaneum']
        pxx, pyy = m['pts']['pompeii']
        S.cam = ch0_keys([(0.0, (1.18, mx + 120, my + 20)), (t_30, (1.18, (mx + vx) / 2, (my + vy) / 2 + 20)),
                          (t_mtn, (1.32, vx - 20, vy + 10)), (t_her, (1.32, (vx + hx) / 2, hy - 10)),
                          (t_ten, (1.26, (vx + pxx) / 2 + 20, (vy + pyy) / 2 + 30)),
                          (t_pom, (1.22, pxx + 30, pyy + 10)), (S.dur, (1.16, pxx - 30, pyy - 10))])
        S.night = 0.0
    return draw


def d019_map(TM):
    """p8: round the curve of the coast, Stabiae's villas; the four names ringed in turn, each pulsing once; four
    small empty clock faces, one beside each name"""
    def draw(S):
        sk = S.sk
        m = _map_base(sk, [_ov_misenum, _ov_sight, _ov_vesuvius, _ov_herculaneum, _ov_scale10, _ov_pompeii])
        t_st = S.t(TM.w(8, 'Stabiae'))
        t_rem = S.t(TM.w(8, 'Remember those'))
        t_tom = S.t(TM.w(8, 'by tomorrow'))
        t_diff = S.t(TM.w(8, 'a different night'))
        sk.on(20)
        _ov_stabiae(sk, m, t_st - 0.5)
        keys = ('misenum', 'herculaneum', 'pompeii', 'stabiae')
        rings = []
        for j, k in enumerate(keys):
            tr = t_rem + 0.35 * j
            rings.append((cards.map_ring(sk, m, k, t0=tr, r=26), tr + 0.3))
        sk.on(24)
        CLK = {'misenum': (420, 440), 'herculaneum': (1040, 472), 'pompeii': (1150, 515), 'stabiae': (1168, 650)}
        cards.map_clocks(sk, dict(pts={k: (x - 70, y - 60) for k, (x, y) in CLK.items()}), keys, t0=t_tom)
        sx, sy = m['pts']['stabiae']

        def dyn(u):
            out = []
            for r, u0 in rings:
                out += r['pulse'](u, u0)
            return out
        S.dyn = dyn
        S.cam = ch0_keys([(0.0, (1.25, sx - 60, sy - 80)), (t_st + 0.4, (1.3, sx - 10, sy - 30)),
                          (t_rem, (1.0, 960, 540)), (t_diff, (1.02, 960, 545)), (S.dur, (1.05, 960, 545))])
        S.night = 0.0
    return draw


# =================================================================== p9-p10: one street on the day before
def _street_people(gy, s, seed=0):
    return ch0_Walkers([('townsman', -60, 30, 1, 0.0, None), ('townswoman', 900, -26, -1, 0.3, 'basket'),
                        ('child', 1250, 46, 1, 0.2, None), ('porter', 1700, -22, -1, 0.6, 'jar')], gy + 6, s, L=70)


def d022_street(TM):
    """p9 s1: the map's town-shape opens into the street set (inked left to right), push in, then pan right"""
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'wide', t0=0.0, pre=False, dur=min(3.0, S.dur * 0.7), ink_from=0.35, tod='noon',
                            seed=STREET_SEED)
        walkers = _street_people(A['gy'], 0.5)
        cap = _caption_hud('the day before', 0.6)
        col = ch0_column(A['summit'], lambda u: 0.0, L=8)
        S.cam = ch0_keys([(0.0, (1.0, 960, 540)), (S.dur * 0.45, (1.12, 860, 560)), (S.dur, (1.16, 1020, 570))])
        hud = ch0_hud_dyn(cap, S.cam)
        S.dyn = lambda u: walkers.items(u) + hud(u)
        S.night = A['night']
    return draw


def d023_bakery(TM):
    """p9: the bakery close: two hourglass mills, a donkey walking its circle (the upper stone turning), flour dust"""
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'bakery', t0=-1.0, pre=False, dur=1.4, ink_from=0.65, tod='noon', seed=STREET_SEED)
        u_ = [u for u in A['units'] if 'mills' in u][0]
        mills = u_['mills']
        c1 = mills[0]['centre']
        cx = (mills[0]['centre'][0] + mills[1]['centre'][0]) / 2
        gy = A['gy']
        rng = np.random.default_rng(3)
        dust = [(rng.uniform(-90, 90), rng.uniform(0, 1), rng.uniform(1.2, 2.4)) for _ in range(70)]

        def flour(u):
            out = []
            for dx, ph, r in dust:
                f = (ph + u * 0.12) % 1.0
                x = cx + dx + 30 * math.sin(u * 0.6 + dx)
                y = gy - 30 - 160 * f
                out.append(('w', ellpoly(x, y, r * 2.2, r * 2.2, 6), (238, 232, 220), 0.5 * (1 - f), 48))
            return out

        def turning(u):
            # the upper stone turning: a short tick mark sliding round each mill's waist
            out = []
            for mm in mills:
                mx, my = mm['centre']
                r = mm['r']
                a = u * 1.6
                x = mx + r * 0.55 * math.cos(a)
                if math.sin(a) < 0:
                    continue
                out.append(('s', seg((x, my - r * 0.42), (x, my - r * 0.12)), 2.0, 0.8, 47))
            return out
        donkey = lambda u: cast.mule_circle_items(u, (cx, gy + 6), rx=150, ry=26, s=0.85, period=7.0, mode='sil',
                                                  L=50, kind='donkey')
        S.dyn = lambda u: donkey(u) + turning(u) + flour(u)
        S.cam = ch0_keys([(0.0, (1.3, cx - 40, gy - 150)), (S.dur, (1.42, cx + 30, gy - 130))])
        S.night = A['night']
    return draw


def _loaf(sk, x, y, r, a=1.0, dur=0.6):
    """a round loaf scored into eight wedges (seen from above, a little tilted)"""
    t0 = sk.t
    P = ellpoly(x, y, r, r * 0.72, 40)
    sk.occ(P, dur=0.1)
    sk.add(np.vstack([P, P[:1]]), w=2.6, a=a, wob=0.3, dur=dur * 0.4)
    sk.wash(P, (196, 150, 96), 0.6)
    for j in range(4):
        an = math.pi * j / 4
        sk.add(seg((x - math.cos(an) * r * 0.86, y - math.sin(an) * r * 0.62),
                   (x + math.cos(an) * r * 0.86, y + math.sin(an) * r * 0.62)), w=1.8, a=a * 0.9, wob=0.15,
               dur=dur * 0.12)
    sk.add(ell(x, y, r * 0.16, r * 0.12, 0, 8), w=1.4, a=a * 0.8, wob=0.05, dur=0.05)
    sk.t = t0 + dur


def d024_oven(TM):
    """p9: the baker's silhouette slides a round loaf into the oven mouth on a long peel; the loaf drawn large in a
    ringed detail, scored into eight wedges; GROUND seal and 'loaves were found in an oven at Pompeii'"""
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'bakery', pre=True, tod='noon', seed=STREET_SEED)
        u_ = [u for u in A['units'] if 'oven' in u][0]
        mouth = u_['oven']['mouth']
        gy = A['gy']
        t_loaf = S.t(TM.w(9, 'round loaves'))
        t_same = S.t(TM.w(9, 'the same kind'))
        t_found = S.t(TM.w(9, 'would be found'))
        baker = ch0_Fig('baker', 'side', s=0.95, f=1, mode='sil', L=60, held='peel')
        # the baker steps toward the oven: the peel's end (with the loaf on it) goes into the mouth
        F0 = cast.figure('baker', 'peel', view='side', held='peel')
        pe = F0.anchors.get('peel_end', (150.0, -100.0))
        x_in = mouth[0] - pe[0] * 0.95 - 10

        def bk(u):
            k = ss((u - 0.3) / max(1.0, t_same - 0.3))
            x = x_in - 120 * (1 - k)
            its = baker.items(x, gy, pose='peel')
            ex, ey = x + pe[0] * 0.95, gy + pe[1] * 0.95
            loaf = [('w', ellpoly(ex - 8, ey - 8, 20, 9, 16), (196, 150, 96), 0.85, 61),
                    ('s', ell(ex - 8, ey - 8, 20, 9, 0, 6), 1.6, 0.9, 61.1)] if k < 0.98 else []
            return its + loaf
        # the detail ring: the loaf drawn large, upper left
        dx, dy, dr = 470, 330, 150
        sk.on(80)
        sk.at(t_loaf - 0.2)
        sk.occ(ellpoly(dx, dy, dr + 14, dr + 14, 40), dur=0.2)
        sk.add(ell(dx, dy, dr + 10, dr + 10, 200, 14), w=2.4, wob=0.3, dur=0.4)
        sk.add(seg((dx + dr * 0.72, dy + dr * 0.72), (mouth[0] - 40, mouth[1] - 20)), w=1.2, a=0.6, wob=0.4, dur=0.4)
        sk.at(t_loaf + 0.2)
        _loaf(sk, dx, dy + 6, 104, dur=1.0)
        sk.on(84)
        cards.margin_note(sk, 'eight wedges', dx - 98, dy + dr + 56, size=44, t0=t_loaf + 1.0, dur=0.4)
        seal = ch0_seal_hud('ground', t_found - 0.1, x=1700, y=860, r=84)
        cap = _caption_hud('loaves were found in an oven at Pompeii', t_found)
        glow = [('w', ellpoly(mouth[0], mouth[1] - 6, 70, 48, 20), OCHRE, 0.35, 40)]
        S.cam = ch0_keys([(0.0, (1.0, 960, 560)), (t_loaf, (1.08, 900, 540)), (S.dur, (1.14, 900, 540))])
        h1, h2 = ch0_hud_dyn(seal, S.cam), ch0_hud_dyn(cap, S.cam)
        S.dyn = lambda u: glow + bk(u) + h1(u) + h2(u)
        S.night = A['night']
    return draw


def d025_bar(TM):
    """p10: the L-shaped counter with jar mouths; one silhouette ladles, another leans; pan along the counter"""
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'bar', t0=-1.0, pre=False, dur=1.4, ink_from=0.65, tod='noon', seed=STREET_SEED)
        u_ = [u for u in A['units'] if 'counter' in u][0]
        gy = A['gy']
        ladler = ch0_Fig('townsman', 'side', s=0.95, f=1, mode='sil', L=60)
        leaner = ch0_Fig('townswoman', 'side', s=0.95, f=-1, mode='sil', L=61, held='cup')
        lx, ly = u_['ladle']
        nx, ny = u_['lean']

        def ppl(u):
            bob = 4 * math.sin(u * 2.4)
            return ladler.items(lx, ly, pose='ladle' if (u % 3.0) < 2.0 else 'stand') + \
                leaner.items(nx, ny + 0 * bob, pose='lean')
        S.dyn = ppl
        S.cam = ch0_keys([(0.0, (1.3, 760, 700)), (S.dur, (1.3, 1110, 700))])
        S.night = A['night']
    return draw


def d026_fuller(TM):
    """p10: figures tread cloth in low vats, hands on the side walls, cloth on a line behind; tilt down"""
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'fuller', t0=-1.0, pre=False, dur=1.4, ink_from=0.65, tod='noon', seed=STREET_SEED)
        u_ = [u for u in A['units'] if 'vats' in u][0]
        figs = [ch0_Fig('fuller', 'side', s=0.9, f=1 if j % 2 else -1, mode='sil', L=60 + j) for j in range(3)]

        def ppl(u):
            out = []
            for j, (F, v) in enumerate(zip(figs, u_['vats'])):
                x, y = v['stand']
                bob = 6 * max(0.0, math.sin(u * 4.2 + j * 2.1))      # the treading step
                out += F.items(x, y - bob, pose='tread')
            return out
        S.dyn = ppl
        S.cam = ch0_keys([(0.0, (1.35, 900, 560)), (S.dur, (1.35, 900, 720))])
        S.night = A['night']
    return draw


def d027_stones(TM):
    """p10: three raised blocks across the roadway; a walker crosses on them, a cart's wheels pass through the gaps"""
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'stones', t0=-1.0, pre=False, dur=1.4, ink_from=0.65, tod='noon', seed=STREET_SEED)
        st = A['stones']
        gy = A['gy']
        walker = ch0_Fig('townswoman', 'side', s=1.25, f=1, mode='sil', L=70, held='basket')
        t_wet = S.t(TM.w(10, 'without wetting'))
        # the walker: down off the kerb, stone to stone (a small lift on each), up the far kerb
        xs = [st[0][0] - 260] + [p[0] for p in st] + [st[-1][0] + 280]
        ys = [gy + 6] + [p[1] - 24 for p in st] + [gy + 6]

        def walk(u):
            k = ss(u / max(1.5, S.dur - 0.3))
            d = k * (len(xs) - 1)
            i = min(len(xs) - 2, int(d))
            f = d - i
            x = xs[i] + (xs[i + 1] - xs[i]) * f
            y = ys[i] + (ys[i + 1] - ys[i]) * f - 18 * math.sin(math.pi * f)
            return walker.items(x, y + 10, pose='walk', phase=u * 1.1)
        # the cart: a pair of wheels and a bed passing through the gaps, behind the walker
        cy = st[0][1] + 40

        def cart(u):
            t0c = max(0.5, t_wet - 2.0)
            if u < t0c:
                return []
            x = -300 + (u - t0c) * 420
            if x > 2300:
                return []
            out = []
            for wx in (x, x + 200):
                r = 62
                out.append(('f', ellpoly(wx, cy - r, r, r, 24), 1.0, 66))
                out.append(('s', ell(wx, cy - r, r, r, 0, 4), 3.0, 0.95, 66.2))
                for j in range(6):
                    a = (x / r) + j * math.pi / 3
                    out.append(('s', seg((wx, cy - r), (wx + r * math.cos(a), cy - r + r * math.sin(a))), 1.6, 0.85, 66.1))
            bed = _rect(x - 90, cy - 170, x + 290, cy - 120)
            out += [('f', bed, 1.0, 65), ('w', bed, (150, 112, 80), 0.6, 65.1), ('s', np.vstack([bed, bed[:1]]), 2.4, 0.9, 65.2)]
            return out
        S.dyn = lambda u: cart(u) + walk(u)
        S.cam = ch0_keys([(0.0, (1.12, xs[0] + 300, gy + 90)), (S.dur, (1.12, xs[-1] - 280, gy + 90))])
        S.night = A['night']
    return draw


# =================================================================== p11-p12: the walls talk
# CIL IV 581, checked 17 Dec 2026 (EDCS/Clauss-Slaby and Fiorelli, via pompeiiinpictures VII.2.44): the full notice is
# M CERRINIVM / VATIAM AED OVF SERIBIBI / VNIVERSI ROGANT / SCR FLORVS CVM FRVCTO; the wall shows its middle lines
VATIA = ['VATIAM AED OVF', 'SERIBIBI VNIVERSI ROGANT']
# CIL IV 1904 (Basilica), checked 17 Dec 2026: 'admiror, paries, te non cecidisse ruinis, / qui tot scriptorum taedia
# sustineas' (sententiaeantiquae CIL IV 1904; LMU Munich site handout, which keeps the wall's PARIENS, CEDIDISSE). The
# earlier line had the order 'te paries' and lacked RVINIS. Spelling normalised here.
COUPLET = ['ADMIROR PARIES TE NON CECIDISSE RVINIS', 'QVI TOT SCRIPTORVM TAEDIA SVSTINEAS']


def _notice_items(A, t0, dur, size=84):
    """the painted notice (dark ink over a thin rust wash) inked line after line from t0 over dur; returns the
    sketch items and the line boxes"""
    sk = Sketch(41)
    x0, y0, x1, y1 = A['panel']
    cx = (x0 + x1) / 2
    sk.at(t0)
    sk.on(40)
    boxes = sets.painted_notice(sk, VATIA, cx, y0 + 140, size=size, dur=dur / len(VATIA))
    return sk.items, boxes


def d028_paint(TM):
    """p11: 'And the walls talk.' A whitened wall; a painter's hand with a brush letters tall capitals (dark ink over
    a thin rust wash), quickly; pull back to show older notices half whitewashed over; 'election notices'"""
    def draw(S):
        sk = S.sk
        A = sets.set_wall(sk, 'notice', t0=-1.0, pre=False, dur=1.2, ink_from=0.7, seed=41, old_notices=False)
        t_el = S.t(TM.w(11, 'election notices'))
        t_p = max(0.5, S.t(TM.w(11, 'Painted')) - 0.3)
        items, boxes = _notice_items(A, t_p, max(2.0, S.dur - t_p - 0.6))
        sk.items += items
        # the brush hand follows the inking front of each line
        hk = Sketch(9)
        hk.at(-50)
        anc = cast.big_hand(hk, 0.0, 0.0, s=0.8, pose='hold', dressing='plain', ang=-0.9, tool='brush', layer=70)
        hand = at_time(hk.items, 1e9)
        tip = np.array(anc['tip'], float)
        lines_t = [(it[-2], it[-1], it[1]) for it in items if it[0] == 't']

        def brush(u):
            for (a, d, pay), b in zip(lines_t, boxes):
                if a <= u <= a + d + 0.15:
                    f = min(1.0, (u - a) / max(1e-6, d))
                    x = b[0] + (b[2] - b[0]) * f
                    y = b[3] - 8
                    return ch0_shift(hand, x - tip[0], y - tip[1] + 4 * math.sin(u * 12))
            return []
        note = Sketch(5)
        cards.margin_note(note, 'election notices', 260, 860, size=48, t0=t_el - 0.1, dur=0.5)
        S.cam = ch0_keys([(0.0, (1.45, boxes[0][0] + 380, boxes[0][1] + 60)), (t_p + 1.0, (1.4, (boxes[0][0] + boxes[0][2]) / 2, boxes[0][1] + 70)),
                          (t_el, (1.05, 960, 560)), (S.dur, (1.0, 960, 560))])
        sk.items += myth.soften_fades(note.items)
        S.dyn = brush
        S.night = A['night']
    return draw


def d030_drinkers(TM):
    """p11: the finished notice; below it, at the bar door, three silhouettes raise their cups toward the wall;
    the English (our rendering) and the reference"""
    def draw(S):
        sk = S.sk
        A = sets.set_wall(sk, 'notice', pre=True, seed=41, old_notices=False)
        items, boxes = _notice_items(A, -50.0, 1.0)
        sk.items += items
        t_v = S.t(TM.w(11, 'Vatia'))
        t_dr = S.t(TM.w(11, 'late-night drinkers'))
        bd = A['bar_door']
        # the drinkers stand below the wall, at the bar door (lower right)
        figs = [ch0_Fig('townsman', 'side', s=1.05, f=-1, mode='sil', L=60 + j, held='cup') for j in range(3)]
        xs = (1180, 1360, 1540)
        ground = 1090

        def ppl(u):
            out = []
            for j, (F, x) in enumerate(zip(figs, xs)):
                up = u >= t_dr - 0.4 + 0.25 * j
                out += F.items(x, ground, pose='raise_cup' if up else 'stand')
            return out
        sk.on(80)
        sk.at(t_v - 0.1)
        # underline the name in the notice
        b0 = boxes[0]
        sk.add(seg((b0[0] + 40, b0[3] + 10), (b0[0] + (b0[2] - b0[0]) * 0.46, b0[3] + 12)), w=2.4, a=0.8, wob=0.3, dur=0.4)
        cap = ch0_hud(lambda s_: (cards.caption(s_, '\u2018all the late drinkers ask for Vatia\u2019', x=120, y=930,
                                                size=48, t0=t_dr - 0.2, dur=0.5,
                                                sub='our rendering \u00b7 CIL IV 581')))
        S.cam = ch0_keys([(0.0, (1.15, 960, 470)), (t_dr - 0.6, (1.1, 1040, 560)), (S.dur, (1.0, 980, 600))])
        hud = ch0_hud_dyn(cap, S.cam)
        S.dyn = lambda u: ppl(u) + hud(u)
        S.night = A['night']
    return draw


def d031_scratch(TM):
    """p12: a nail point scratches thin letters into plaster among dozens of other scratchings; then the couplet
    complete and our English lettered beneath it"""
    def draw(S):
        sk = S.sk
        A = sets.set_wall(sk, 'graffiti', t0=-1.0, pre=False, dur=1.2, ink_from=0.7, seed=42)
        x0, y0, x1, y1 = A['space']
        t_c = S.t(TM.w(12, 'a complaint'))
        t_am = S.t(TM.w(12, 'I am amazed'))
        t_since = S.t(TM.w(12, 'since you have'))
        cx = (x0 + x1) / 2
        # the couplet scratched (thin hand capitals), line by line as the voice reads it
        sk.on(40)
        lines_y = (y0 + 60, y0 + 140)
        ts_ = (max(0.6, t_c - 0.2), t_since - 0.3)
        sizes = [cards.fit_size(l, 64, x1 - x0 - 40, 'hand') for l in COUPLET]
        for txt, yy, t0, sz in zip(COUPLET, lines_y, ts_, sizes):
            sk.at(t0)
            sk.text(txt, cx, yy, size=sz, font='hand', anchor='mm', a=0.8, dur=1.6)
        # our English beneath, in ink
        sk.on(60)
        e1 = '\u2018I am amazed, wall, that you have not fallen down,'
        e2 = 'since you have to hold up so much tiresome writing.\u2019'
        se = min(cards.fit_size(e1, 52, x1 - x0 + 120, 'serif_i'), cards.fit_size(e2, 52, x1 - x0 + 120, 'serif_i'))
        cards._halo(sk, e1, cx, y1 + 70, se, 'serif_i', 'mm', 0.0, pad=10)
        sk.at(t_am)
        cards._text(sk, e1, cx, y1 + 70, size=se, font='serif_i', dur=1.2)
        cards._halo(sk, e2, cx, y1 + 140, se, 'serif_i', 'mm', 0.0, pad=10)
        sk.at(t_since)
        cards._text(sk, e2, cx, y1 + 140, size=se, font='serif_i', dur=1.2)
        sk.at(t_since + 0.8)
        cards._text(sk, 'our rendering \u00b7 CIL IV 1904', x1 - 10, y1 + 210, size=38, font='serif_i', anchor='rm')
        # the nail point that scratches the first line
        hk = Sketch(9)
        hk.at(-50)
        anc = cast.big_hand(hk, 0.0, 0.0, s=0.75, pose='pinch', dressing='plain', ang=-0.7, tool='nail', layer=70)
        hand = at_time(hk.items, 1e9)
        tip = np.array(anc['tip'], float)
        b = ink2.text_box(dict(txt=COUPLET[0], x=cx, y=lines_y[0], size=sizes[0], font='hand', anchor='mm', track=0))

        def nail(u):
            f = (u - ts_[0]) / 1.6
            if f < -0.3 or f > 1.25:
                return []
            a = min(1.0, (f + 0.3) / 0.3) * (1 - ss((f - 1.0) / 0.25))
            x = b[0] + (b[2] - b[0]) * min(1.0, max(0.0, f))
            return ch0_alpha(ch0_shift(hand, x - tip[0], b[3] - 6 - tip[1] + 3 * math.sin(u * 15)), a)
        S.cam = cards.safe_cam(ch0_keys([(0.0, (1.5, x0 + 260, y0 + 90)), (ts_[0] + 1.6, (1.3, cx, y0 + 120)),
                                         (t_am, (1.08, cx, (y0 + y1) / 2 + 80)), (S.dur, (1.04, cx, (y0 + y1) / 2 + 90))]),
                               [cards.text_box_world(e2, cx, y1 + 140, se, 'serif_i', pad=10),
                                cards.text_box_world(e1, cx, y1 + 70, se, 'serif_i', pad=10)])
        S.dyn = nail
        S.night = A['night']
    return draw


# =================================================================== p13: an ordinary town
def d033_waiting(TM):
    """p13 s1: the whole street alive; small labels inked over three walkers in turn: an election, a delivery, a
    festival"""
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'wide', pre=True, tod='noon', seed=STREET_SEED)
        gy = A['gy']
        s = 0.5
        u_ = A['units']
        t_el = S.t(TM.w(13, 'an election'))
        t_de = S.t(TM.w(13, 'a delivery'))
        t_fe = S.t(TM.w(13, 'a festival'))
        # three who are waiting: a man reading the notices (house front), a porter with a jar, a woman with a basket
        notice = [u for u in u_ if 'notice' in u][0]['notice']
        reader = ch0_Fig('townsman', 'side', s=s, f=1, mode='sil', L=72)
        porter = ch0_Fig('porter', 'side', s=s, f=-1, mode='sil', L=73, held='jar')
        woman = ch0_Fig('townswoman', 'side', s=s, f=1, mode='sil', L=74, held='basket')
        others = ch0_Walkers([('child', 300, 44, 1, 0.2, None), ('townsman', 1900, -26, -1, 0.5, 'bundle'),
                              ('old', 520, 12, 1, 0.1, None)], gy + 6, s, L=70)
        rx = notice[0] - 30
        sk.on(90)
        _note(sk, 'an election', rx - 150, gy - 150, t_el - 0.1, size=44, point=(rx, gy - 96))
        _note(sk, 'a delivery', 1150, gy - 170, t_de - 0.1, size=44, point=(1250, gy - 100))
        _note(sk, 'a festival', 1500, gy - 190, t_fe - 0.1, size=44, point=(1520, gy - 104))

        def ppl(u):
            return (reader.items(rx, gy + 6, pose='look_up') +
                    porter.items(1290 - 18 * u, gy + 6, pose='walk', phase=u * 0.5) +
                    woman.items(1470 + 14 * u, gy + 6, pose='walk', phase=u * 0.45) + others.items(u))
        S.dyn = ppl
        S.cam = ch0_keys([(0.0, (1.15, 760, 620)), (t_de, (1.15, 1000, 620)), (S.dur, (1.15, 1080, 620))])
        S.night = A['night']
    return draw


def d035_plan(TM):
    """p13 s2: the street shrinks into the town plan; small dots for people fill it, uncounted; 'perhaps 11,000 to
    12,000' and 'some estimates much higher'"""
    def draw(S):
        sk = S.sk
        A = sets.set_plan(sk, 'town', t0=-0.8, pre=False, dur=1.6, ink_from=0.5, seed=111)
        t_pe = S.t(TM.w(13, 'perhaps eleven'))
        t_hi = S.t(TM.w(13, 'some estimates'))
        dots = A['dyn']['dots']
        cap = ch0_hud(lambda s_: (cards._text(s_, 'perhaps 11,000 to 12,000', 960, 960, size=54, font='serif_i', dur=0.5)
                                  if s_.at(t_pe - 0.1) else None))
        cap2 = ch0_hud(lambda s_: (cards._text(s_, 'some estimates much higher', 960, 1016, size=42, font='serif_i', dur=0.4)
                                   if s_.at(t_hi - 0.1) else None))
        S.cam = ch0_keys([(0.0, (1.5, 760, 560)), (1.6, (1.08, 960, 520)), (S.dur, (1.0, 960, 500))])
        h1, h2 = ch0_hud_dyn(cap, S.cam), ch0_hud_dyn(cap2, S.cam)

        def dyn(u):
            n = int(40 + 360 * ss((u - 0.3) / max(1.0, t_hi - 0.3)))
            return dots(u, 'solid', n=n) + h1(u) + h2(u)
        S.dyn = dyn
        S.night = 0.0
    return draw


# =================================================================== p14: the earthquake, remembered
def d036_quake(TM):
    """p14: the same street redrawn in pale ink as a memory: the frame shakes, a crack runs up a wall;
    '16 or 17 years earlier'"""
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'temple', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, tod='noon', seed=STREET_SEED,
                            pale=0.55)
        t_six = S.t(TM.w(14, 'Sixteen or'))
        t_eq = S.t(TM.w(14, 'an earthquake'))
        t_wr = S.t(TM.w(14, 'had wrecked'))
        gy = A['gy']
        # the crack: a jagged line up the middle unit's wall, inked fast as the shaking starts
        sk.on(30)
        sk.at(t_wr - 0.2)
        rng = np.random.default_rng(4)
        y_ = np.linspace(gy - 20, 360, 12)
        x_ = CRACK_X + np.cumsum(rng.normal(0, 14, 12))
        sk.add(np.stack([x_, y_], 1), w=3.0, a=0.9, wob=0.2, dur=0.5)
        for j in (3, 6, 9):
            sk.add(seg((x_[j], y_[j]), (x_[j] + rng.choice([-1, 1]) * 50, y_[j] - 30)), w=1.8, a=0.8, wob=0.2, dur=0.15)
        # plaster falling from the crack as the frame shakes: a few flakes dropping to the pavement
        self_flakes = [(CRACK_X + rng.uniform(-60, 60), rng.uniform(380, 620), rng.uniform(5, 11)) for _ in range(9)]
        cap = _caption_hud('16 or 17 years earlier', t_six - 0.1)

        def flakes(u):
            out = []
            for j, (fx_, fy, r) in enumerate(self_flakes):
                t0f = t_wr + 0.1 * j
                if u < t0f:
                    continue
                y = min(gy - 6, fy + 0.5 * 900 * (u - t0f) ** 2)
                out.append(('k', ellpoly(fx_ + 6 * j % 13, y, r, r * 0.6, 6), 0.55, 34))
            return out
        base = ch0_keys([(0.0, (1.1, 700, 560)), (S.dur, (1.18, 560, 520))])
        S.cam = lambda u: fx.shake(base, u, t_eq - 0.2, 2.6, amp=14.0)
        hud = ch0_hud_dyn(cap, S.cam)
        S.dyn = lambda u: flakes(u) + hud(u)
        S.night = A['night']
    return draw


def d038_sheep(TM):
    """p14: Seneca's sheep: a flock in outline on a slope; one by one the fills go, leaving empty outlines; the
    source line (Seneca wrote before the eruption: a plain source line, no seal)"""
    def draw(S):
        sk = S.sk
        A = sets.set_hillside(sk, 'sheep', t0=-1.0, pre=False, dur=1.2, ink_from=0.6, seed=161, pale=0.6)
        t_sen = S.t(TM.w(14, 'Seneca wrote'))
        t_fl = S.t(TM.w(14, 'a flock'))
        t_end = S.dur
        flock = A['flock']
        rng = np.random.default_rng(6)
        SH = []
        for j, (x, y) in enumerate(flock[::2]):
            F = cast.sheep(j % 5)
            f = 1 if rng.random() < 0.5 else -1
            s = 0.95 + 0.2 * rng.random()
            x, y = x + rng.uniform(-70, 70), y + rng.uniform(-25, 25) + 20
            if x < 760 and y > 700:      # keep the source line's corner clear
                continue
            outl = [it for it in cast.figure_items(F, x, y, s, f, 'line', 40 + y * 0.01)]
            fill = [(it[0], it[1], (150, 138, 120), 0.75, it[-1]) if it[0] == 'w' else it
                    for it in cast.figure_items(F, x, y, s, f, 'wash', 40 + y * 0.01) if it[0] in ('f', 'w')]
            SH.append((outl, fill, rng.uniform(0, 1)))
        order = sorted(range(len(SH)), key=lambda j: SH[j][2])

        def dyn(u):
            out = []
            for rank, j in enumerate(order):
                outl, fill, _ = SH[j]
                tj = t_fl + 0.4 + (t_end - t_fl - 1.2) * rank / max(1, len(order))
                a = 1.0 - ss((u - tj) / 0.5)
                out += outl
                if a > 0.02:
                    out += ch0_alpha(fill, a)
            return out
        src = ch0_hud(lambda s_: cards.caption(s_, 'Seneca, Natural Questions 6', x=120, y=960, size=46,
                                               t0=t_sen - 0.2, dur=0.5, sub='written soon after the earthquake'))
        par = ch0_hud(lambda s_: cards.margin_note(s_, '\u2018a flock of six hundred sheep\u2019 (our paraphrase)', 1800, 120,
                                                   size=46, t0=t_fl, dur=0.5, anchor='rm'))
        S.cam = ch0_keys([(0.0, (1.12, 860, 640)), (S.dur, (1.12, 1080, 640))])
        h1, h2 = ch0_hud_dyn(src, S.cam), ch0_hud_dyn(par, S.cam)
        S.dyn = lambda u: dyn(u) + h1(u) + h2(u)
        S.night = A['night']
    return draw


# =================================================================== p15: still being repaired
CRACK_X = 330          # the crack on the fuller's wall (left unit of the 'temple' street view), x at its foot


def d039_patch(TM):
    """p15: the crack from the memory, now patched with a different hatch of brick; then pan right onto the temple
    front behind its scaffolding, two workers passing a basket up; 'under repair' (039 + 040 in one move)"""
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'temple', t0=-1.0, pre=False, dur=1.4, ink_from=0.65, tod='noon', seed=STREET_SEED)
        gy = A['gy']
        t_br = S.t(TM.w(15, 'new brick'))
        t_sc = S.t(TM.w(15, 'temples under'))
        rng = np.random.default_rng(4)
        y_ = np.linspace(gy - 20, 360, 12)
        x_ = CRACK_X + np.cumsum(rng.normal(0, 14, 12))
        sk.on(30)
        sk.at(-50)
        sk.add(np.stack([x_, y_], 1), w=2.6, a=0.8, wob=0.2)
        # the patch: courses of new brick laid over the middle of the crack, course by course
        px0, px1, py0, py1 = CRACK_X - 110, CRACK_X + 110, 400, 600
        sk.on(32)
        sk.at(max(0.3, t_br - 1.4))
        sk.occ(_rect(px0, py0, px1, py1), dur=0.2)
        sk.wash(_rect(px0, py0, px1, py1), BRICK, 0.55, dur=0.6)
        for r in range(int((py1 - py0) / 25)):
            yy = py0 + r * 25
            sk.add(seg((px0, yy), (px1, yy)), w=1.4, a=0.8, wob=0.2, dur=0.06)
            off = 0 if r % 2 else 27
            for xx in np.arange(px0 + off, px1, 54):
                sk.add(seg((xx, yy), (xx, yy + 25)), w=1.0, a=0.7, wob=0.1, dur=0.02)
        sk.add(np.vstack([_rect(px0, py0, px1, py1), [(px0, py0)]]), w=2.2, a=0.9, wob=0.3, dur=0.3)
        # the temple and its workers
        u_ = [u for u in A['units'] if 'scaffold' in u][0]
        (wx1, wy1), (wx2, wy2) = u_['workers'][1], u_['workers'][0]
        lo = ch0_Fig('worker', 'side', s=0.8, f=1, mode='sil', L=60)
        hi = ch0_Fig('worker', 'side', s=0.8, f=1, mode='sil', L=61)

        def ppl(u):
            k = (u * 0.5) % 1.0
            up = ss(min(1.0, k / 0.6))
            bx = wx1 + 50 + (wx2 - wx1) * up
            by = wy1 - 120 + (wy2 - wy1) * up
            basket = [('f', ellpoly(bx, by, 22, 14, 12), 1.0, 63), ('w', ellpoly(bx, by, 22, 14, 12), (170, 130, 80), 0.7, 63.1),
                      ('s', ell(bx, by, 22, 14, 0, 6), 1.8, 0.9, 63.2)]
            return lo.items(wx1, wy1, pose='pass_up') + hi.items(wx2, wy2, pose='pass_up' if k > 0.5 else 'stand') + basket
        note = ch0_hud(lambda s_: cards.margin_note(s_, 'under repair', 1380, 160, size=48, t0=t_sc, dur=0.4))
        S.cam = ch0_keys([(0.0, (1.3, CRACK_X + 120, 520)), (t_br, (1.5, CRACK_X + 40, 500)),
                          (t_sc - 0.5, (1.4, CRACK_X + 120, 500)), (t_sc + 1.0, (1.25, 900, 560)), (S.dur, (1.22, 900, 520))])
        hud = ch0_hud_dyn(note, S.cam)
        S.dyn = lambda u: ppl(u) + hud(u)
        S.night = A['night']
    return draw


def d041_trench(TM):
    """p15: a trench open along the kerb; a length of lead pipe beside it, tools on the spoil heap; GROUND seal"""
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'trench', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, tod='noon', seed=STREET_SEED)
        t_rec = S.t(TM.w(15, 'which may mean'))
        seal = ch0_seal_hud('ground', t_rec - 0.2, x=1700, y=860, r=84)
        S.cam = ch0_keys([(0.0, (1.2, 760, 640)), (S.dur, (1.2, 1180, 640))])
        hud = ch0_hud_dyn(seal, S.cam)
        S.dyn = hud
        S.night = A['night']
    return draw


# =================================================================== p16: the green mountain
def d042_green(TM):
    """p16: seen from the street's end over the rooftops: a single broad cone, green wash to the top; tilt up"""
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'street_end', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, tod='noon', seed=22)
        sm = A['summit']
        S.cam = ch0_keys([(0.0, (1.25, 960, 760)), (S.dur, (1.1, sm[0], 450))])
        S.night = A['night']
    return draw


def d043_vines(TM):
    """p16: vine rows in long strokes up the slope; pickers small among them; a wine jar in the foreground;
    VESUVIUS / famous for wine"""
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'vines', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, tod='noon', seed=23)
        t_wine = S.t(TM.w(16, 'famous for'))
        pk = [ch0_Fig('townsman' if j != 1 else 'townswoman', 'side', s=0.48, f=1 if j % 2 else -1, mode='sil',
                      L=60 + j, held='basket') for j in range(len(A['pickers']))]

        def ppl(u):
            out = []
            for j, (F, (x, y)) in enumerate(zip(pk, A['pickers'])):
                out += F.items(x + 14 * math.sin(u * 0.4 + j), y, pose='carry' if j == 1 else 'kneel')
            return out
        note = ch0_hud(lambda s_: (cards._mlabel(s_, 'VESUVIUS', 1540, 130, size=56) if s_.at(0.3) else None))
        note2 = ch0_hud(lambda s_: cards.margin_note(s_, 'famous for wine', 1540, 200, size=48, t0=t_wine, dur=0.4,
                                                    anchor='mm'))
        S.cam = ch0_keys([(0.0, (1.15, 700, 760)), (S.dur, (1.12, 1060, 480))])
        h1, h2 = ch0_hud_dyn(note, S.cam), ch0_hud_dyn(note2, S.cam)
        S.dyn = lambda u: ppl(u) + h1(u) + h2(u)
        S.night = A['night']
    return draw


# =================================================================== p17-p18: Strabo, and the missing word
def d044_strabo(TM):
    """p17: a different scroll; a traveller's hand rules a small sketch of a mountain in its margin; the source line
    (Strabo wrote before the eruption: a plain source line, no seal)"""
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'scroll', t0=-1.0, pre=False, dur=1.4, ink_from=0.65, seed=132)
        mx, my = A['margin']
        t_st = S.t(TM.w(17, 'Strabo'))
        # the sketch in the margin: a flat-topped cone, a few burnt rocks on top
        sk.on(40)
        sk.at(max(0.4, t_st - 0.4))
        cone = sets.cone_profile(mx, my + 90, 120, 90, flat=0.3, seed=7)
        sk.add(cone, w=2.4, a=0.9, wob=0.4, dur=1.0)
        for j in range(4):
            sk.add(ell(mx - 40 + 26 * j, my + 2 - (j % 2) * 4, 7, 4, 0, 6), w=1.4, a=0.8, wob=0.2, dur=0.08)
        hk = Sketch(9)
        hk.at(-50)
        anc = cast.big_hand(hk, 0.0, 0.0, s=0.8, pose='write', dressing='old', ang=-0.5, tool='pen', layer=70)
        hand = at_time(hk.items, 1e9)
        tip = np.array(anc['tip'], float)
        pts = cone

        def pen(u):
            f = (u - max(0.4, t_st - 0.4)) / 1.0
            if f < -0.3 or f > 1.6:
                return []
            a = min(1.0, (f + 0.3) / 0.3) * (1 - ss((f - 1.1) / 0.4))
            i = int(min(1.0, max(0.0, f)) * (len(pts) - 1))
            x, y = pts[i]
            return ch0_alpha(ch0_shift(hand, x - tip[0], y - tip[1]), a)
        src = _caption_hud('Strabo, Geography 5.4.8', t_st - 0.1, sub='two generations earlier')
        S.cam = ch0_keys([(0.0, (1.15, 960, 700)), (S.dur, (1.45, mx - 60, my + 40))])
        hud = ch0_hud_dyn(src, S.cam)
        S.dyn = lambda u: pen(u) + hud(u)
        S.night = A['night']
    return draw


def d045_summit(TM):
    """p17: the summit as Strabo describes it: a flat barren top in grey, pitted sooty rocks; rise over the rim, then
    slide across the rocks; 'as if eaten by fire' (our paraphrase)"""
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'summit', t0=-1.0, pre=False, dur=1.4, ink_from=0.6, tod='noon', seed=24)
        t_eat = S.t(TM.w(17, 'looked as if'))
        note = ch0_hud(lambda s_: cards.margin_note(s_, '\u2018as if eaten by fire\u2019 (our paraphrase)', 1800, 130,
                                                    size=46, t0=t_eat, dur=0.4, anchor='rm'))
        S.cam = ch0_keys([(0.0, (1.3, 960, 900)), (S.dur * 0.45, (1.25, 760, 700)), (S.dur, (1.3, 1160, 700))])
        hud = ch0_hud_dyn(note, S.cam)
        S.dyn = hud
        S.night = A['night']
    return draw


def d047_spark(TM):
    """p18: a tiny ember spark drawn in a hollow of the rocks, then rubbed out to a grey smudge; 'burned once, then
    went out' (our paraphrase). The film's ember is the mountain's fire: this is its first, smallest use."""
    def draw(S):
        sk = S.sk
        A = sets.set_mountain(sk, 'summit', pre=True, tod='noon', seed=24)
        hx, hy = A['hollow']
        t_bu = S.t(TM.w(18, 'once burned'))
        t_out = S.t(TM.w(18, 'gone out'))

        def spark(u):
            a_on = ss((u - t_bu + 0.3) / 0.5)
            a_off = ss((u - t_out) / 0.9)
            out = []
            if a_on > 0.01 and a_off < 0.99:
                fl = 0.85 + 0.15 * math.sin(u * 13)
                k = a_on * (1 - a_off)
                out.append(('q', ellpoly(hx, hy - 8, 14 * fl, 18 * fl, 14), k, 60))
                out.append(('w', ellpoly(hx, hy - 10, 46, 40, 16), (217, 100, 43), 0.3 * k, 59))
            if a_off > 0.01:
                out.append(('w', ellpoly(hx + 4, hy - 4, 40 * a_off + 8, 22 * a_off + 6, 16), ASH, 0.8 * a_off, 61))
                out.append(('k', ellpoly(hx - 6, hy - 6, 8 * a_off, 5 * a_off, 8), 0.4 * a_off, 61.1))
            return out
        note = ch0_hud(lambda s_: cards.margin_note(s_, '\u2018burned once, then went out\u2019 (our paraphrase)', 1800,
                                                    130, size=46, t0=t_out - 0.2, dur=0.4, anchor='rm'))
        S.cam = ch0_keys([(0.0, (1.6, hx + 80, hy - 60)), (S.dur, (2.0, hx + 40, hy - 40))])
        hud = ch0_hud_dyn(note, S.cam)
        S.dyn = lambda u: spark(u) + hud(u)
        S.night = A['night']
    return draw


def d048_shelf(TM):
    """p18 ('So the idea existed, in a book'): the scroll is rolled up and slid into a pigeonhole among many others"""
    def draw(S):
        sk = S.sk
        A = sets.set_desk(sk, 'shelves', t0=-1.0, pre=False, dur=1.2, ink_from=0.6, seed=133)
        holes = A['holes']
        hx, hy = holes[24]
        roll = ch0_static(lambda s_: sets.scroll_prop(s_, 0.0, 0.0, w=150, s=0.8, open_=False, lines=0, seed=2), seed=2)

        def dyn(u):
            k = ss((u - 0.2) / max(1.0, S.dur - 0.8))
            x = hx + 520 * (1 - k)
            y = hy + 260 * (1 - k) * (1 - k)
            return [it[:-1] + (60,) for it in ch0_shift(roll, x, y)]
        S.cam = ch0_keys([(0.0, (1.35, hx + 320, hy + 170)), (S.dur, (1.55, hx + 30, hy + 10))])
        S.dyn = dyn
        S.night = A['night']
    return draw


def d049_words(TM):
    """p18: MONS, IGNIS, CINIS lettered in a row and a fourth space left as a ringed blank: no word for 'volcano'"""
    def draw(S):
        sk = S.sk
        cards.words_card(sk, t0=0.0, dur=min(2.4, S.dur * 0.6))
        S.cam = cards.card_cam(S.dur, z1=1.06, c1=(1060, 540))
        S.night = 0.0
    return draw


# =================================================================== p19: the tremors
def d050_cup(TM):
    """p19: the surface of the wine in a cup shivers into rings; the frame trembles a little; 'the days before'"""
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'cup', t0=-1.0, pre=False, dur=1.2, ink_from=0.6, tod='noon', seed=STREET_SEED)
        cx, cy = A['cup']
        rx, ry = A['cup_r']
        cap = _caption_hud('the days before', 0.4)
        base = ch0_keys([(0.0, (1.2, cx - 120, cy - 60)), (S.dur, (1.45, cx - 40, cy - 30))])
        S.cam = lambda u: fx.shake(base, u, 0.6, S.dur - 1.0, amp=5.0)
        hud = ch0_hud_dyn(cap, S.cam)
        S.dyn = lambda u: fx.rings_items(u, (cx, cy - ry * 0.4), rx * 0.8, ry * 0.7, k=0.9, L=60) + hud(u)
        S.night = A['night']
    return draw


def d051_boy(TM):
    """p19: across the bay, the boy's back at his table on the terrace; his stylus skips once (the frame jolts);
    he steadies the tablet and goes on; SEAL: SEEN; 'tremors were ordinary'"""
    def draw(S):
        sk = S.sk
        A = ch0_terrace(sk, pre=True)
        tb = ch0_boy_at_table(sk, layer=50, t0=-50.0)
        boy = ch0_Fig('boy', 'back', s=BOY['s'], L=68)
        bx, by = tb['seat']
        t_ord = S.t(TM.w(19, 'tremors were'))
        t_rem = S.t(TM.w(19, 'will remember'))
        seal = ch0_seal_hud('seen', t_rem - 0.2, x=1700, y=850, r=84)
        cap = _caption_hud('tremors were ordinary', t_ord - 0.1)
        base = ch0_keys([(0.0, (1.12, 1180, 640)), (S.dur, (1.3, 1260, 700))])
        S.cam = lambda u: fx.shake(base, u, t_rem + 0.4, 0.5, amp=7.0)
        h1, h2 = ch0_hud_dyn(seal, S.cam), ch0_hud_dyn(cap, S.cam)
        S.dyn = lambda u: boy.items(bx, by, pose='seated_write') + h1(u) + h2(u)
        S.night = A['night']
    return draw


# =================================================================== p20: a few small things
def d052_bowl(TM):
    """p20: a bowl of fruit, pomegranates and walnuts, inked carefully, larger than anything so far; push in"""
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'kitchen', t0=-0.6, pre=False, dur=1.8, ink_from=0.45, tod='noon', seed=62)
        bx, by = A['bowl']
        t_wal = S.t(TM.w(20, 'and walnuts'))
        sk.on(70)
        _note(sk, 'pomegranates', bx - 330, by - 230, t_wal - 1.0, size=48, point=(bx - 100, by - 60))
        _note(sk, 'walnuts', bx + 230, by - 200, t_wal, size=48, point=(bx + 130, by + 10))
        S.cam = cards.safe_cam(ch0_keys([(0.0, (1.15, bx, by + 60)), (S.dur, (1.5, bx, by - 40))]),
                               [cards.text_box_world('pomegranates', bx - 330, by - 230, 48, 'serif_i', 'lm', pad=12),
                                cards.text_box_world('walnuts', bx + 230, by - 200, 48, 'serif_i', 'lm', pad=12)])
        S.night = A['night']
    return draw


def d053_brazier(TM):
    """p20: a bronze brazier on three legs with charcoal in it, unlit; then a small ringed question mark beside it,
    fading to a faint ring that stays; 'we will come back to these'"""
    def draw(S):
        sk = S.sk
        A = sets.set_house(sk, 'brazier', t0=-0.8, pre=False, dur=1.4, ink_from=0.55, tod='noon', seed=63)
        bx, by = A['brazier']
        t_back = S.t(TM.w(20, 'We will come'))
        sk.on(70)
        rx, ry = bx + 260, by - 150
        sk.at(t_back - 0.4)
        sk.add(ell(rx, ry, 56, 56, 200, 14), w=2.4, wob=0.5, dur=0.4)
        cards._text(sk, '?', rx, ry + 4, size=78, dur=0.3)
        cap = _caption_hud('we will come back to these', t_back - 0.1)
        S.cam = ch0_keys([(0.0, (1.3, bx - 60, by - 60)), (S.dur, (1.18, bx + 90, by - 80))])
        hud = ch0_hud_dyn(cap, S.cam)

        def dyn(u):
            # the ring stays, the mark fades a little
            return hud(u)
        S.dyn = dyn
        S.night = A['night']
    return draw


# =================================================================== p21: the last ordinary morning
def d055_morning(TM):
    """p21: clear white paper sky; shutters open; the mountain green at the end of the street; push in toward it"""
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'wide', pre=True, tod='noon', seed=STREET_SEED)
        walkers = _street_people(A['gy'], 0.5)
        sm = A['summit']
        S.cam = ch0_keys([(0.0, (1.13, 800, 560)), (S.dur, (1.25, 1150, 470))])
        S.dyn = walkers.items
        S.night = A['night']
    return draw


def d056_strip(TM):
    """p21 ('and by the Roman clock ...'): the clock strip slides in along the top edge over the street and takes its
    place (SEEN = Misenum, GROUND = Pompeii); the marker moves to the seventh notch: hora VII, about 1 pm. The hour
    card II follows."""
    def draw(S):
        sk = S.sk
        A = sets.set_street(sk, 'wide', pre=True, tod='noon', seed=STREET_SEED)
        walkers = _street_people(A['gy'], 0.5)
        sm = A['summit']
        t_7 = S.t(TM.w(21, 'seventh hour'))
        strip = Sketch(5)
        strip.on(300)
        st = cards.clock_strip(strip, 'top', t0=0.0, dur=1.0, hour=13.0, upto=12.6)
        its = myth.soften_fades(strip.items)
        lab = ch0_hud(lambda s_: cards.margin_note(s_, 'HORA VII \u00b7 the hour after noon', 1580, 215, size=46, t0=t_7 - 0.2,
                                                   dur=0.4, anchor='mm'))

        def strip_dyn(u):
            # slides down into place from above the frame, then the marker steps to the seventh notch
            dy = -190 * (1 - ss(u / 1.1))
            h = 12.6 + 0.4 * ss((u - t_7 + 0.6) / 0.6)
            out = at_time(its, u) + st['dyn']['ink'](h, 300.2) + st['dyn']['marker'](u, h, 300.8)
            return ch0_shift(out, 0, dy)
        S.cam = ch0_keys([(0.0, (1.25, 1150, 470)), (S.dur, (1.2, 1110, 490))])
        h2 = ch0_hud_dyn(lab, S.cam)
        S.dyn = lambda u: walkers.items(u) + ch0_scr(strip_dyn(u), S.cam(u)) + h2(u)
        S.night = A['night']
    return draw


# =================================================================== the shot list
def shots(TM):
    W_ = lambda k, ph, d=0.25: TM.w(k, ph) - d
    mid = lambda k, n, ph: (TM.sent_end(k, n) + TM.w(k, ph)) / 2      # in the quiet between two sentences
    return [
        cards.hour_shot(TM.card_start(6), 'I'),
        Shot(TM.card_end(6), d013_map(TM), name='013 map: the bay, Misenum and the fleet', seed=113),
        Shot(TM.ps(7) - 0.3, d016_map(TM), name='016 map: 30 km, Vesuvius, Herculaneum, Sarnus, Pompeii', seed=116),
        Shot(TM.ps(8) - 0.3, d019_map(TM), name='019 map: Stabiae; four names, four clocks', seed=119),
        Shot(TM.ps(9) - 0.3, d022_street(TM), name='022 one street in Pompeii, the day before', seed=122),
        Shot(mid(9, 1, 'There is a bakery'), d023_bakery(TM), name='023 the bakery: mills and the donkey', seed=123),
        Shot(W_(9, 'and round loaves'), d024_oven(TM), name='024 the loaf in eight wedges; GROUND', seed=124),
        Shot(TM.ps(10) - 0.3, d025_bar(TM), name='025 the bar counter', seed=125),
        Shot(W_(10, 'a laundry'), d026_fuller(TM), name="026 the fuller's vats", seed=126),
        Shot(W_(10, 'and stepping'), d027_stones(TM), name='027 the stepping stones', seed=127),
        Shot(TM.ps(11) - 0.3, d028_paint(TM), name='028 the walls talk: the notice painted', seed=128),
        Shot(W_(11, 'and in one'), d030_drinkers(TM), name='030 Vatia and the late drinkers', seed=130),
        Shot(TM.ps(12) - 0.3, d031_scratch(TM), name='031 the scratched couplet and our English', seed=131),
        Shot(TM.ps(13) - 0.3, d033_waiting(TM), name='033 an election, a delivery, a festival', seed=133),
        Shot(mid(13, 1, 'It is an ordinary'), d035_plan(TM), name='035 the town plan, uncounted dots', seed=135),
        Shot(TM.ps(14) - 0.3, d036_quake(TM), name='036 the earthquake remembered, pale ink', seed=136),
        Shot(W_(14, 'and the philosopher'), d038_sheep(TM), name="038 Seneca's sheep", seed=138),
        Shot(TM.ps(15) - 0.3, d039_patch(TM), name='039 the crack patched; the temple under repair', seed=139),
        Shot(W_(15, 'and water pipes'), d041_trench(TM), name='041 the trench and the lead pipe; GROUND', seed=141),
        Shot(TM.ps(16) - 0.3, d042_green(TM), name='042 the green mountain over the roofs', seed=142),
        Shot(mid(16, 1, 'Vesuvius is green'), d043_vines(TM), name='043 vines: famous for wine', seed=143),
        Shot(TM.ps(17) - 0.3, d044_strabo(TM), name="044 Strabo's scroll", seed=144),
        Shot(W_(17, 'noticed that'), d045_summit(TM), name="045 Strabo's burnt summit", seed=145),
        Shot(TM.ps(18) - 0.3, d047_spark(TM), name='047 burned once, then went out', seed=147),
        Shot(mid(18, 1, 'So the idea'), d048_shelf(TM), name='048 the idea existed, in a book', seed=148),
        Shot(W_(18, 'what did not'), d049_words(TM), name="049 words card: no word for 'volcano'", seed=149),
        Shot(TM.ps(19) - 0.3, d050_cup(TM), name='050 the wine shivers in the cup', seed=150),
        Shot(mid(19, 1, 'The boy across'), d051_boy(TM), name='051 the boy at his table; SEEN', seed=151),
        Shot(TM.ps(20) - 0.3, d052_bowl(TM), name='052 pomegranates and walnuts', seed=152),
        Shot(W_(20, 'and charcoal'), d053_brazier(TM), name='053 the brazier; we will come back', seed=153),
        Shot(TM.ps(21) - 0.3, d055_morning(TM), name='055 the last ordinary morning', seed=155),
        Shot(W_(21, 'and by the Roman'), d056_strip(TM), name='056 clock strip arrives: hora VII', seed=156),
    ]
