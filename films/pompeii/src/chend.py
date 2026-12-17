"""Lost Worlds film 1 (Pompeii): the HAND-OFF to film 2 (p95-p97) and the END CARD.

Every time comes from TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds. No hour card (a YouTube chapter
only: 'Next: the Bronze Age Collapse', finish.py). The map pulls back from the bay to the eastern Mediterranean some
1,250 years earlier: palaces whose lamps go dark one by one, a row of ships drawn by a scribe's hand, then the same
hulls on a bare sea horizon, stopped short of the shore; the end card (cards.end_card_lw: 'Lost Worlds', 'Next: The
Bronze Age Collapse: Who Were the Sea Peoples?', 'Subscribe for more') inks on the right after the last word. The lower
right stays clear for YouTube's end-screen element. No ember on the map: the palace lights are lamp glow, not fire.

Shots (script 5e, 275-283):
  9501 p95  the buried road in the grey day: the boy's small figure from behind; slow pull back and up
  9502 p95  ('and he was watching') the bay map: the grey country round the mountain, two towns ringed: 'two towns'
  9503 p95  ('The empire around them') the Mediterranean: the pull back continues; sea lanes and roads ink round
            Italy, small ships moving on them: busy, unbroken
  9601 p96  the map slides east as a row of year notches counts back: AD 79 ... 'about 1,250 years earlier'
  9602 p96  ('Within a single lifetime') the eastern sea: palace marks with lamp dots (MYCENAE, PYLOS, KNOSSOS,
            HATTUSA, UGARIT), 'about 1200 BCE'; the lamps go out one by one on 'burned'; HATTUSA struck through on
            'an empire vanished'; a small clay tablet struck on 'stopped writing'
  9701 p97  a scribe's hand draws a row of ship outlines in stiff profile along the bottom of the map; EGYPT;
            'strangers who came in ships'
  9702 p97  ('That is the next film') the same hulls small on a bare sea horizon, coming in and stopping short of the
            shore; one take to the end of the film: the end card inks in after the last word and holds.
"""
import math
import numpy as np
import ink2
from ink2 import Sketch, at_time, seg, smooth, arc, ell, ellpoly, poly
import myth
from myth import Shot, env, ss
import cards
import sets
import cast
import fx
from ch0 import ch0_static, ch0_shift, ch0_alpha, ch0_hud, ch0_hud_dyn, ch0_Fig
from ch6 import c6_keys, c6_cat, c6_hud, c6_note, c6_cap, c6_cut, c6_rise, c6_dotted
from pal import ASH, OCHRE, UMBERW, PUMICE_W, PUMICE_G, CREAMW, STONE, TERRA

PALACES = [('MYCENAE', 22.76, 37.73, (-20, -44)), ('PYLOS', 21.70, 37.03, (-70, 30)), ('KNOSSOS', 25.16, 35.30, (0, 40)),
           ('TROY', 26.24, 39.96, (0, -40)), ('HATTUSA', 34.61, 40.02, (0, -42)), ('UGARIT', 35.78, 35.60, (-10, 42)),
           ('ENKOMI', 33.90, 35.16, (-80, 34))]
LABELLED = ('MYCENAE', 'PYLOS', 'KNOSSOS', 'HATTUSA', 'UGARIT')


def _med(sk, t0=-1.2, dur=1.4, seed=5):
    return cards.lw_map(sk, 'med', t0=t0, dur=dur, labels=False, seed=seed)


# =================================================================== p95: the end of two towns; the empire carried on
def d9501_road(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_misenum_night(sk, 'roadside', pre=True, tod='greyday', ash=0.3, seed=129)
        px, py = A['pair']
        boy = ch0_Fig('boy', 'back', s=0.62, L=60)
        t_world = S.t(TM.w(95, 'end of the world'))
        S.cam = c6_keys([(0.0, (1.55, px, py - 160)), (S.dur, (1.05, 960, 470))])
        n1 = c6_note('the end of the world?', t_world - 0.2, 960, 200, size=54)
        hud = c6_hud(S.cam, n1)

        def dyn(u):
            # he walks slowly along the buried road
            x = px - 60 + 26 * u
            return (boy.items(x, py + 30, pose='walk', phase=u * 0.9)
                    + fx.ash_items(u, (-40, -40, 1960, 1120), dens=0.15, drift=0.2, pale=True, seed=14, L=80, speed=25)
                    + hud(u))
        S.dyn = dyn
        S.night = A['night']
    return draw


def d9502_two(TM):
    def draw(S):
        sk = S.sk
        m = cards.lw_map(sk, 'bay', t0=-1.2, dur=1.4, seed=3)
        P = m['pts']
        vx, vy = P['vesuvius']
        t_two = S.t(TM.w(95, 'two towns'))
        sk.on(50)
        sk.at(-0.8)
        grey = smooth((vx - 120, vy - 30), (vx - 40, vy - 90), (vx + 90, vy - 60), (vx + 150, vy + 60), (vx + 120, vy + 200),
                      (vx + 30, vy + 260), (vx - 80, vy + 120), (vx - 140, vy + 20), (vx - 120, vy - 30))
        sk.wash(grey, (130, 124, 118), 0.55, dur=0.3)
        r1 = cards.map_ring(sk, m, 'pompeii', t0=t_two - 0.2, r=30)
        r2 = cards.map_ring(sk, m, 'herculaneum', t0=t_two, r=30)
        n1 = c6_note('two towns', t_two + 0.1, 960, 980, size=56)
        S.cam = cards.safe_cam(c6_keys([(0.0, (1.6, vx + 30, vy + 60)), (S.dur, (1.0, 960, 540))]), [], area=cards.SAFE)
        hud = c6_hud(S.cam, n1)
        S.dyn = lambda u: r1['pulse'](u, t_two) + r2['pulse'](u, t_two + 0.2) + hud(u)
    return draw


LANES_MED = [((12.29, 41.75), (13.0, 39.5), (15.6, 38.2), (19.0, 35.0), (29.9, 31.2)),       # Ostia -> Alexandria
             ((12.29, 41.75), (10.5, 40.0), (10.3, 37.4), (10.2, 36.9)),                    # Ostia -> Carthage
             ((14.1, 40.8), (17.5, 39.5), (20.5, 38.4), (23.6, 37.9)),                     # Puteoli -> Corinth
             ((12.29, 41.75), (9.0, 42.5), (5.4, 43.2)),                                   # Ostia -> Massilia
             ((23.6, 37.9), (26.0, 38.6), (28.9, 41.0)),                                   # Corinth -> Byzantium
             ((5.4, 43.2), (1.0, 41.0), (-0.5, 38.2), (-5.6, 36.0))]                        # Massilia -> the Straits


def d9503_empire(TM):
    def draw(S):
        sk = S.sk
        m = _med(sk)
        pr = m['proj']
        sk.on(50)
        T = max(2.0, S.dur)
        lanes = [pr.P(L) for L in LANES_MED]
        for j, Q in enumerate(lanes):
            cards.map_track(sk, m, [tuple(p) for p in Q], t0=0.2 + 0.25 * j, dur=1.0, w=2.2)
        # the roads of Italy: solid ink lines
        for Lr in (((12.5, 41.9), (14.25, 40.84), (16.0, 40.6), (17.9, 40.6)), ((12.5, 41.9), (11.3, 43.8), (11.3, 44.5))):
            sk.at(0.4)
            sk.add(smooth(*pr.P(Lr)), w=2.0, dur=0.8)
        nx, ny = pr(14.25, 40.84)
        n1 = c6_note('counted its losses, and carried on', S.t(TM.w(95, 'carried on')) - 0.6, 960, 980, size=50)
        S.cam = c6_keys([(0.0, (3.0, nx, ny)), (S.dur, (1.05, 960, 540))], clamp=False)
        hud = c6_hud(S.cam, n1)
        ships = ch0_static(lambda s_: fx.ship_glyph(s_, 0, 0, s=0.3, f=1, kind='galley', sail=True), seed=3)
        ds = [np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]) for Q in lanes]

        def dyn(u):
            out = []
            for j, (Q, d) in enumerate(zip(lanes, ds)):
                s_ = (d[-1] * ((u * 0.12 + j * 0.31) % 1.0))
                x, y = np.interp(s_, d, Q[:, 0]), np.interp(s_, d, Q[:, 1])
                out += ch0_shift(ships, x, y)
            return out + hud(u)
        S.dyn = dyn
    return draw


# =================================================================== p96: 1,250 years earlier; the palaces go dark
def d9601_back(TM):
    def draw(S):
        sk = S.sk
        m = _med(sk)
        pr = m['proj']
        px0, py0, px1, py1 = m['panel']
        t_yrs = S.t(TM.w(96, 'twelve hundred'))
        t_sea = S.t(TM.w(96, 'the same sea'))
        T = max(2.0, S.dur - 0.4)
        # a row of year notches under the map panel, inked right to left as they count back
        sk.on(40)
        n = 26
        for j in range(n):
            x = px1 - j * (px1 - px0) / (n - 1)
            sk.at(0.1 + T * 0.8 * j / n)
            sk.add(seg((x, py1 + 18), (x, py1 + 34 + (10 if j % 5 == 0 else 0))), w=2.0, dur=0.04)
        yrs = [('AD 79', 0.0), ('AD 1', 0.25), ('500 BCE', 0.5), ('1000 BCE', 0.72), ('about 1200 BCE', 0.9)]
        notes = []
        for j, (txt, f) in enumerate(yrs):
            notes.append((c6_note(txt, -1.0, 960, 300, size=60, font='serif'), 0.2 + T * 0.8 * f))
        n_far = c6_note('about 1,250 years earlier', t_yrs + 0.6, 960, 860, size=50)
        cx0, cy0 = pr(14.0, 40.5)
        cx1, cy1 = pr(27.0, 37.0)
        S.cam = c6_keys([(0.0, (1.05, 960, 540)), (T, (1.6, cx1, cy1))])
        huds = [(c6_hud(S.cam, nt), t) for nt, t in notes]
        hud2 = c6_hud(S.cam, n_far)
        xs = [px1 - j * (px1 - px0) / (n - 1) for j in range(n)]

        def dyn(u):
            out = []
            # one year label at a time, cross-fading as the notches count back
            for i, (h, t) in enumerate(huds):
                t_next = huds[i + 1][1] if i + 1 < len(huds) else 1e9
                a = c6_rise(u, t, 0.3) * (1 - c6_rise(u, t_next - 0.1, 0.3))
                if a > 0.01:
                    out += ch0_alpha(h(u), a)
            # the pointer under the notch being counted
            k = min(1.0, max(0.0, (u - 0.1) / (T * 0.8)))
            x = px1 - k * (px1 - px0)
            out.append(('s', np.array([(x, py1 + 50), (x - 10, py1 + 68), (x + 10, py1 + 68), (x, py1 + 50)]), 1.8, 0.9, 60))
            return out + hud2(u)
        S.dyn = dyn
    return draw


def _palace_glyph(sk, x, y, s=1.0):
    """a small palace mark: a stepped block with a column front"""
    B = cards._rect(x - 18 * s, y - 12 * s, x + 18 * s, y + 6 * s)
    sk.occ(B)
    sk.add(sets.closed(B), w=1.6, dur=0.08)
    sk.add(poly((x - 22 * s, y - 12 * s), (x, y - 22 * s), (x + 22 * s, y - 12 * s)), w=1.6, dur=0.08)
    for k in range(3):
        sk.add(seg((x - 10 * s + k * 10 * s, y - 10 * s), (x - 10 * s + k * 10 * s, y + 4 * s)), w=1.0, dur=0.03)
    sk.wash(B, STONE, 0.7, dur=0.1)


def d9602_palaces(TM):
    def draw(S):
        sk = S.sk
        m = _med(sk)
        pr = m['proj']
        t_burn = S.t(TM.w(96, 'burned'))
        t_emp = S.t(TM.w(96, 'an empire vanished'))
        t_wr = S.t(TM.w(96, 'stopped writing'))
        sk.on(50)
        pts = {}
        for j, (name, lon, lat, (dx, dy)) in enumerate(PALACES):
            x, y = pr(lon, lat)
            pts[name] = (x, y)
            sk.at(-0.6 + 0.05 * j)
            _palace_glyph(sk, x, y, s=1.0)
            if name in LABELLED:
                cards._mlabel(sk, name, x + dx * 0.8, y + dy * 0.8, size=26, min_size=26)
        hx, hy = pts['HATTUSA']
        sk.at(t_emp + 0.1)
        w = cards.tw('HATTUSA', cards.LBL_MIN, 'serif', cards.LBL_MIN * 0.16)
        w = cards.tw('HATTUSA', 26, 'serif', 26 * 0.16)
        sk.add(seg((hx - w / 2 - 8, hy - 34), (hx + w / 2 + 8, hy - 34)), w=2.4, dur=0.4)
        cap = c6_cap('about 1200 BCE', 0.3, x=140, y=985)
        n_emp = c6_note('the Hittite empire', t_emp + 0.2, 1500, 420, size=44)
        # a clay tablet (Linear B) beside Pylos, struck through on 'stopped writing'
        tx, ty = pts['PYLOS'][0] - 110, pts['PYLOS'][1] + 70
        sk.at(t_wr - 0.6)
        Tb = cards._rect(tx - 40, ty - 26, tx + 40, ty + 26)
        sk.occ(Tb)
        sk.add(sets.closed(Tb), w=1.8, dur=0.2)
        sk.wash(Tb, TERRA, 0.45, dur=0.2)
        for r in range(3):
            sk.add(seg((tx - 30, ty - 12 + r * 12), (tx + 28, ty - 12 + r * 12)), w=1.0, a=0.8, dur=0.05)
        sk.at(t_wr + 0.2)
        sk.add(seg((tx - 54, ty + 34), (tx + 54, ty - 34)), w=2.6, dur=0.3)
        lx0, ly0 = pr(21.0, 41.5)
        lx1, ly1 = pr(36.0, 33.5)
        S.cam = c6_keys([(0.0, (1.55, (lx0 + lx1) / 2 - 60, (ly0 + ly1) / 2)), (S.dur, (1.65, (lx0 + lx1) / 2 + 20, (ly0 + ly1) / 2 + 10))])
        hud = c6_hud(S.cam, cap, n_emp)
        order = ['PYLOS', 'MYCENAE', 'KNOSSOS', 'TROY', 'UGARIT', 'ENKOMI', 'HATTUSA']
        t_out = {nm: t_burn - 0.3 + 0.32 * i for i, nm in enumerate(order)}

        def dyn(u):
            out = []
            for nm, (x, y) in pts.items():
                k = 1.0 - c6_rise(u, t_out[nm], 0.35)
                if k > 0.01:
                    out += fx.lamp_items(u, x, y - 30, r=34, k=k, flame=True, seed=len(nm), L=55)
                else:
                    out.append(('s', ell(x, y - 30, 7, 7, 0, 8), 1.2, 0.6, 55))
            return out + hud(u)
        S.dyn = dyn
    return draw


# =================================================================== p97: strangers in ships; the horizon; the end card
def d9701_ships(TM):
    def draw(S):
        sk = S.sk
        m = _med(sk)
        pr = m['proj']
        px0, py0, px1, py1 = m['panel']
        t_eg = S.t(TM.w(97, 'Egyptian scribes'))
        t_str = S.t(TM.w(97, 'strangers'))
        ex, ey = pr(31.2, 30.6)
        sk.on(50)
        sk.at(t_eg - 0.2)
        cards._mlabel(sk, 'EGYPT', ex, ey - 40, size=cards.LBL_MIN)
        # the scribe's row of ships along the bottom of the map, drawn one by one
        y = pr(25.0, 32.9)[1]
        xs = [ex - 900 + k * 110 for k in range(7)]
        T0 = max(0.3, t_eg + 0.2)
        dt = max(0.25, (S.dur - T0 - 0.8) / len(xs))
        for k, x in enumerate(xs):
            sk.at(T0 + k * dt)
            i0 = len(sk.items)
            fx.ship_glyph(sk, x, y, s=0.75, f=-1, kind='galley', sail=True, wash=False)
            cards._fit(sk, i0, T0 + k * dt, dt * 0.9, stretch=False)
        tmp = Sketch(5)
        tmp.at(-50)
        an = cast.big_hand(tmp, 0, 0, s=0.8, pose='write', dressing='plain', tool='brush', ang=0.25, f=-1)
        tx, ty = an['tip']
        hand = ch0_shift(at_time(tmp.items, 1e9), -tx, -ty)
        n1 = c6_note('strangers who came in ships', t_str + 0.2, 960, 200, size=54)
        cap = c6_note('nobody is sure who they were', S.t(TM.w(97, 'nobody is sure')) - 0.2, 960, 900, size=48)
        S.cam = c6_keys([(0.0, (1.5, ex - 100, ey - 140)), (T0, (1.45, xs[2], y - 120)), (S.dur, (1.4, xs[-2], y - 110))])
        hud = c6_hud(S.cam, n1, cap)

        def dyn(u):
            out = []
            k = (u - T0) / (dt * len(xs))
            if 0.0 <= k <= 1.05:
                x = xs[0] - 60 + (xs[-1] - xs[0] + 120) * min(1.0, k)
                out += ch0_shift(hand, x, y - 30 + 10 * math.sin(u * 7))
            return out + hud(u)
        S.dyn = dyn
    return draw


def d9702_horizon(TM, t_start):
    def draw(S):
        sk = S.sk
        A = sets.set_horizon(sk, 'empty', pre=True, seed=141)
        yh = A['horizon']
        t_card = TM.pe(97) + 1.0 - t_start
        ships = ch0_static(lambda s_: fx.ship_glyph(s_, 0, 0, s=0.9, f=-1, kind='galley', sail=True), seed=4)
        final = [470 + k * 120 for k in range(7)]
        card = ch0_hud(lambda s_: cards.end_card_lw(s_, t0=t_card, dur=2.4, lift=0.0), seed=164, layer=300)
        T_in = max(2.5, t_card - 0.5)
        cam_keys = [(0.0, (1.12, 760, 600)), (t_card, (1.04, 940, 560)), (t_card + 2.0, (1.0, 960, 540)), (S.dur, (1.0, 960, 540))]
        S.cam = c6_keys(cam_keys)
        hud = c6_hud(S.cam, card)

        def dyn(u):
            out = sets.sea_glints(-40, 1960, yh, 1100, u, 30)
            k = ss(u / T_in)
            for j, xf in enumerate(final):
                x = xf + (900 + 60 * j) * (1 - k)
                bob = 2.0 * math.sin(u * 1.3 + j)
                out += ch0_shift(ships, x, yh + 22 + (j % 2) * 6 + bob)
            return out + hud(u)
        S.dyn = dyn
    return draw


# =================================================================== the shot list
def shots(TM):
    W_ = lambda k, ph: c6_cut(TM, k, ph)
    t_hz = W_(97, 'That is the next')
    return [
        Shot(TM.ps(95) - 0.3, d9501_road(TM), name='9501 the boy on the buried road', seed=951),
        Shot(W_(95, 'and he was watching'), d9502_two(TM), name='9502 map: two towns', seed=952),
        Shot(TM.sent_end(95, 1), d9503_empire(TM), name='9503 the empire carried on', seed=953),
        Shot(TM.ps(96) - 0.3, d9601_back(TM), name='9601 about 1,250 years earlier', seed=961),
        Shot(W_(96, 'Within a single'), d9602_palaces(TM), name='9602 the palaces go dark', seed=962),
        Shot(TM.ps(97) - 0.3, d9701_ships(TM), name='9701 strangers who came in ships', seed=971),
        Shot(t_hz, d9702_horizon(TM, t_hz), name='9702 the horizon; END CARD: next, the Sea Peoples', seed=972),
    ]
