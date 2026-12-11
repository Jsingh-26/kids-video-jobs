"""Myths in Ink, film 1 (Persephone and Hades): CHAPTER IV, The Year Without Bread (parts p34-p46).

The temple at Eleusis is built; Demeter sits apart in it and stops the grain (the film's turning point); the cruel
year (oxen ploughing for nothing, barley that does not rise, the seed hidden in the earth); the gods lose their
offerings; Iris and all the gods are refused (the strike: wheat outweighs Olympus on the balance); Hermes goes down;
Hades smiles and obeys; THE SEED (one, red, singular); the golden chariot up; the maenad run and the embrace; the
question about food; Persephone's own account; one third below, two thirds above; Rhea; the fields bloom; the lords
of Eleusis.

Every time is taken from the narration (TM.ps / TM.w / TM.we): nothing is hard-coded against the voice.
Helpers made for this chapter are prefixed ch4_ (see the report): figure switching and walking on paths, item
rotation, wash fading, retiming parts of a set, a figure rising through the soil line, an animated pan balance.
"""
import math
import numpy as np
import ink2
from ink2 import Sketch, at_time, seg, poly, arc, ell, ellpoly, smooth, quad, rot, GLOW
import myth
from myth import Shot, drift, env, ss
import cast
import sets
import cards
import figs
from pal import (OCHRE, GOLDW, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SKYW, CREAMW, LINEN, SKIN, WINE)

_A = cast._A
F_SEAT = 84.0          # a seated rig's seat top is 84 px above its feet (s=1)
SPEED = 2600.0         # this chapter's default ink speed


# =================================================================== helpers
def ch4_put(sk, fig, x, y, s=1.0, f=1, L=20, t=0.0, dur=None):
    """place a figure into the sketch from shot time t (dur: squeeze its inking into dur seconds)"""
    sk.at(t)
    sk.on(L)
    i0 = len(sk.items)
    cast.put(sk, fig, x, y, s, f)
    if dur is not None:
        sk.squeeze(i0, t, t + dur)
    return sk


def ch4_pre(sk, fig, x, y, s=1.0, f=1, L=20):
    """a figure already there at the shot's first frame"""
    return ch4_put(sk, fig, x, y, s, f, L, t=-60.0, dur=0.05)


def ch4_switch(u, segs, seed=7):
    """dynamic figure that changes pose by cuts within the shot (snap, never a blend).
    segs: [(t_from, Fig, x, y, s, f, layer, t_rev)]; the last segment whose t_from <= u is shown.
    x, y may be functions of u. t_rev (or None) reveals that pose stroke by stroke from shot time t_rev."""
    cur = None
    for sg in segs:
        if u >= sg[0]:
            cur = sg
    if cur is None:
        return []
    t0, F, x, y, s, f, L, tr = cur
    xx = x(u) if callable(x) else x
    yy = y(u) if callable(y) else y
    if tr is None:
        return cast._fig_items(F, xx, yy, s, f, L, seed, None, u)
    sk = Sketch(seed)
    sk.speed = 4200.0           # a quick pen for figures that ink in inside the shot
    sk.at(tr)
    sk.on(L)
    cast.put(sk, F, xx, yy, s, f)
    return at_time(sk.items, u)


def ch4_path(pts):
    """a polyline -> function k in [0, 1] -> (x, y, tangent angle) by arc length"""
    P = np.asarray(pts, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])

    def at(k):
        L = d[-1] * min(1.0, max(0.0, k))
        x = float(np.interp(L, d, P[:, 0]))
        y = float(np.interp(L, d, P[:, 1]))
        i = int(min(len(P) - 2, max(0, np.searchsorted(d, L) - 1)))
        a = math.atan2(P[i + 1, 1] - P[i, 1], P[i + 1, 0] - P[i, 0])
        return x, y, a
    return at


def ch4_rot_items(items, c, ang):
    """rotate dynamic items about c by ang radians"""
    out = []
    for it in items:
        if it[0] == 't':
            out.append(it)
        else:
            out.append((it[0], rot(it[1], c, ang)) + tuple(it[2:]))
    return out


def ch4_fade_washes(items, k, grey=None):
    """scale the alpha of every wash item by k (0..1); grey: (colour, alpha) laid on the same polygons as k drops"""
    out = []
    for it in items:
        if it[0] == 'w' and it[2] not in (GLOW, ink2.HIC):
            if k > 0.01:
                out.append(('w', it[1], it[2], it[3] * k, it[4]))
            if grey is not None and k < 0.99:
                out.append(('w', it[1], grey[0], grey[1] * (1 - k), it[4]))
        else:
            out.append(it)
    return out


def ch4_retime(sk, i0, i1, pred, t_start, t_end):
    """retime the items i0..i1 that satisfy pred(item) to ink between t_start and t_end, in their own order"""
    idx = [i for i in range(i0, i1) if pred(sk.items[i])]
    if not idx:
        return
    a = min(sk.items[i][-2] for i in idx)
    b = max(sk.items[i][-2] + sk.items[i][-1] for i in idx)
    k = (t_end - t_start) / max(1e-6, b - a)
    for i in idx:
        it = sk.items[i]
        sk.items[i] = it[:-2] + (t_start + (it[-2] - a) * k, max(0.02, it[-1] * min(1.0, k * 3)))


def ch4_hand(u, x, y, s, pose_a, pose_b, t_a, t_b, ang=0.0, f=1, flip=1, L=420.0, sleeve=None, layer=30, t_rev=0.2,
             seed=False, seed_at=None):
    """a close-up hand easing from pose_a to pose_b between shot times t_a and t_b (finger curls interpolated)"""
    k = ss((u - t_a) / max(1e-6, t_b - t_a))
    A, B = cast.HAND_POSES[pose_a], cast.HAND_POSES[pose_b]
    curls = tuple(tuple(a + (b - a) * k for a, b in zip(ca, cb)) for ca, cb in zip(A[0], B[0]))
    th = tuple(a + (b - a) * k for a, b in zip(A[1], B[1]))
    cast.HAND_POSES['_ch4_mix'] = (curls, th)
    sk = Sketch(29)
    sk.speed = 5200.0
    sk.at(t_rev if t_rev is not None else -100.0)
    sk.on(layer)
    show_seed = seed and seed_at is not None and u >= seed_at
    cast.big_hand(sk, x, y, s, pose='_ch4_mix', ang=ang, f=f, flip=flip, L=L, sleeve=sleeve, seed=show_seed)
    its = at_time(sk.items, u if t_rev is not None else 1e9)
    if show_seed:      # the seed blooms in over 0.5 s from seed_at (its items were stamped at the inking time)
        kk = min(1.0, (u - seed_at) / 0.5)
        out = []
        for it in its:
            if it[-1] == layer + 9:
                if it[0] == 'q':
                    it = (it[0], it[1], it[2] * kk, it[3])
                elif it[0] in ('s', 'r'):
                    it = (it[0], it[1], it[2], it[3] * kk, it[4])
                elif it[0] == 'w':
                    it = (it[0], it[1], it[2], it[3] * kk, it[4])
            out.append(it)
        its = out
    return its


def ch4_rise(u, fig, x, y_feet, s, f, water, layer, seed=5):
    """a figure drawn only above the line y=water (rising through the soil line); fig complete"""
    sk = Sketch(seed)
    sk.at(-100.0)
    sk.on(layer)
    figs.place(sk, fig, x, y_feet, s, f, water=water)
    return at_time(sk.items, 1e9)


def ch4_bg_paper(sk, col=STONE, a=0.18, L=0):
    """a soft tone behind busts and close-ups (wavy edged)"""
    sk.on(L)
    sk.at(-60)
    sets.soft_band(sk, -200, 2120, 620, 1300, col, a, n=3, amp=18, seed=4)


def _clip_poly_y(P, yc):
    """clip a polygon to the half plane y >= yc (Sutherland-Hodgman, one edge)"""
    P = np.asarray(P, float)
    out = []
    n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        ia, ib = a[1] >= yc, b[1] >= yc
        if ia:
            out.append(a)
        if ia != ib:
            k = (yc - a[1]) / (b[1] - a[1])
            out.append(a + (b - a) * k)
    return np.asarray(out) if len(out) >= 3 else None


def ch4_clip_y(items, yc):
    """drop every part of the items above the line y = yc (a sceptre that would pass through an architrave is cut there,
    so it reads as going behind it). Works for static and dynamic items."""
    out = []
    for it in items:
        if it[0] == 't':
            out.append(it)
            continue
        P = np.asarray(it[1], float)
        if P.ndim != 2 or len(P) == 0 or P[:, 1].min() >= yc:
            out.append(it)
            continue
        if P[:, 1].max() < yc:
            continue
        if it[0] == 's':
            ins = P[:, 1] >= yc
            runs, cur = [], []
            for i in range(len(P)):
                if ins[i]:
                    if not cur and i > 0:          # entering: start on the cut line
                        a, b = P[i - 1], P[i]
                        cur.append(a + (b - a) * (yc - a[1]) / (b[1] - a[1]))
                    cur.append(P[i])
                elif cur:
                    a, b = P[i - 1], P[i]
                    cur.append(a + (b - a) * (yc - a[1]) / (b[1] - a[1]))
                    runs.append(cur)
                    cur = []
            if cur:
                runs.append(cur)
            for r in runs:
                if len(r) >= 2:
                    out.append((it[0], np.asarray(r)) + tuple(it[2:]))
        else:
            Q = _clip_poly_y(P, yc)
            if Q is not None:
                out.append((it[0], Q) + tuple(it[2:]))
    return out


def ch4_card_snap(sk, i0, start=0.12, rect=None):
    """a card's meander border (items hugging the card edge) is there at the first frame; everything else keeps its
    order and pacing but starts inking at `start`"""
    r = rect or cards.CARD_RECT
    band = 70
    rest = []
    for k in range(i0, len(sk.items)):
        it = sk.items[k]
        P = np.asarray(it[1], float) if it[0] != 't' else None
        edge = False
        if P is not None and P.ndim == 2 and len(P):
            x0, y0 = P.min(0)
            x1, y1 = P.max(0)
            edge = (x1 < r[0] + band or x0 > r[2] - band or y1 < r[1] + band or y0 > r[3] - band)
        if edge:
            sk.items[k] = it[:-2] + (-1.0, 0.0)
        else:
            rest.append(k)
    if rest:
        t_first = min(sk.items[k][-2] for k in rest)
        sh = t_first - start
        for k in rest:
            it = sk.items[k]
            sk.items[k] = it[:-2] + (it[-2] - sh, it[-1])


def ch4_spot(sk, shape, a=0.72, L=2):
    """the light a close-up stands in (a different shape each time: 'shaft' from above, 'band' low and wide,
    'slant' a diagonal beam)"""
    sk.on(L)
    sk.at(-60)
    if shape == 'shaft':
        P = smooth((980, -80), (1390, -80), (1560, 560), (1600, 1160), (720, 1160), (840, 560), (980, -80))
    elif shape == 'band':
        P = smooth((-80, 250), (700, 210), (1300, 230), (2000, 200), (2000, 960), (1250, 990), (600, 960),
                   (-80, 990), (-80, 250))
    else:   # 'slant'
        P = rot(ellpoly(620, 610, 900, 300, 36), (620, 610), -0.26)
    sk.glow(np.asarray(P, float), a=a, dur=0.1)


def ch4_car_shadow(x, y, s, f, L):
    """a soft cast shadow on the ground under a chariot and its team (wheel at x, horses toward f)"""
    return [('w', ellpoly(x + f * 175 * s, y + 4 * s, 285 * s, 16 * s, 24), DARK, 0.2, L - 1)]


def T(TM, k, phrase, after=None):
    return TM.w(k, phrase, after) - 0.25


def ch4_barren(sk, layer=0):
    """the barren plain used by several shots (the same drawing each time: same seed and width)"""
    return sets.set_fields(sk, 'barren', pre=True, width=2600, x0=-340, temple=True, layer=layer, seed=111)


# =================================================================== shots
def shots(TM):
    S_ = []

    def add(start, draw, name, seed=7):
        S_.append(Shot(start, draw, name=name, seed=seed, speed=SPEED))

    S_.append(cards.chapter_shot(TM.card_start(34), None, 'IV', 'The Year Without Bread'))

    # ---------------------------------------------------------------- p34 the temple is built
    def d_build(S):
        sk = S.sk
        an = sets.set_temple(sk, 'bare', pre=True)
        hx, htop = an['hill']
        # first the ground plan is ruled on the hilltop, then the temple rises from it: steps, columns, entablature
        tp = 0.15
        tb = min(max(0.9, S.t(TM.w(34, 'build')) - 0.2), S.dur - 2.6)
        te = S.dur - 0.45
        sk.on(5)
        sk.at(tp)
        i0 = len(sk.items)
        P0 = [(hx - 200, htop + 4), (hx + 220, htop + 4), (hx + 232, htop + 24), (hx - 212, htop + 24)]
        sets.ln(sk, np.array(P0 + [P0[0]]), w=1.6, a=0.85, wob=0.2, speed=900)
        for t in np.linspace(0, 1, 6):
            for (A_, B_) in ((P0[3], P0[2]), (P0[0], P0[1])):
                sk.inkfill(ellpoly(A_[0] + (B_[0] - A_[0]) * t, A_[1] + (B_[1] - A_[1]) * t, 4, 2.5, 8), a=0.85,
                           dur=0.1)
        sk.squeeze(i0, tp, tb - 0.1)
        sk.at(tb)
        sk.on(6)
        i1 = len(sk.items)
        sets.temple_front(sk, hx + 10, htop + 14, w2=190, h=230, n=6, order='doric', inner=0.35, wa=0.32, steps_n=3,
                          door=True)
        # rebuild the order: lines from the ground up (by their lowest point), fills and washes once walls stand
        its = sk.items[i1:]
        lines = sorted([it for it in its if it[0] not in ('f', 'w')], key=lambda it: -float(np.max(np.asarray(it[1])[:, 1])))
        fills = [it for it in its if it[0] in ('f', 'w')]
        # upright strokes ink from the bottom up, so the columns rise
        lines = [(it[0], np.asarray(it[1])[::-1]) + tuple(it[2:])
                 if it[0] == 's' and np.asarray(it[1])[0, 1] < np.asarray(it[1])[-1, 1] - 20 else it for it in lines]
        n = max(1, len(lines))
        span = (te - tb) * 0.8
        step = span / n
        new = [it[:-2] + (tb + k * step, max(0.04, min(it[-1], step * 3))) for k, it in enumerate(lines)]
        tw_ = tb + 0.45 * (te - tb)
        new += [it[:-2] + (tw_ + 0.3 * k / max(1, len(fills)), max(0.6, it[-1])) for k, it in enumerate(fills)]
        sk.items[i1:] = new
        wind = an['dyn']['wind']
        S.dyn = lambda u: wind(u)
        # framed on the hill and the town; the house roof in the foreground stays out of the picture
        S.cam = drift(1.3, (1060, 475), 1.55, (hx + 10, 420), S.dur)
    add(TM.card_end(34), d_build, '073 the people of Eleusis build the temple')

    def d_cella(S):
        sk = S.sk
        an = sets.set_temple(sk, 'interior', pre=True)
        sx, sy = an['seat']
        s = 1.0
        D = cast.demeter('seated', seat='none', bow=0.28, tilt=0.42, expr='down', himation='heavy',
                         arm_n=_A((44, -100), 'relaxed', wrist=0.4), arm_f=_A((36, -96)))
        ch4_put(sk, D, sx + 10, sy + F_SEAT * s, s, -1, L=20, t=0.3, dur=2.2)
        sk.on(4)
        sk.at(0.0)
        sk.glow(ellpoly(sx, sy - 90, 170, 200, 24), a=0.35, dur=1.5)
        dust = an['dyn']['dust']
        S.dyn = lambda u: dust(u)
        S.night = 0.45
        S.cam = drift(1.75, (1400, 770), 1.0, (980, 560), S.dur)
    add(T(TM, 34, 'Demeter goes in'), d_cella, '074 Demeter sits apart in the temple, wasting with longing')

    # ---------------------------------------------------------------- the turning point: she stops the grain
    def d_hand(S):
        sk = S.sk
        ch4_bg_paper(sk, OCHRE, 0.16)
        t_close = S.t(TM.w(34, 'stops'))
        t_c1 = t_close + 0.9
        ears = [(800, 1140, 2.0, -0.10, 3), (980, 1160, 2.15, 0.06, 5), (1160, 1140, 1.95, 0.20, 7)]

        def wheat_items(u):
            k = ss((u - t_close - 0.2) / 2.6)           # 0 ripe .. 1 dead
            out = []
            for (x, y, s, a0, sd) in ears:
                w = Sketch(sd)
                w.at(-100)
                w.on(10)
                cards.wheat_ear(w, x, y, s=s, ang=a0 + k * (0.28 if a0 >= 0 else -0.24), length=330 * (1 - 0.04 * k),
                                leaf=True, seed=sd)
                its = at_time(w.items, 1e9)
                out += ch4_fade_washes(its, 1 - k, grey=(STONE, 0.42))
            return out

        def dyn(u):
            out = wheat_items(u)
            out += ch4_hand(u, 470, 250, 1.0, 'open', 'fist', t_close, t_c1, ang=0.42, flip=1, L=440, sleeve='chiton',
                            layer=40, t_rev=None)
            return out
        S.dyn = dyn
        S.cam = drift(1.0, (960, 560), 1.14, (900, 520), S.dur)
    add(T(TM, 34, 'And then she does'), d_hand, '075 her hand closes over the wheat: she stops the grain')

    def d_drain(S):
        sk = S.sk
        an = sets.set_fields(sk, 'wheat', pre=True, width=2200, x0=-140, wash_k=0.0, seed=113)
        ww, bw, wind = an['dyn']['wheat_wash'], an['dyn']['barren_wash'], an['dyn']['wind']

        def dyn(u):
            k = 1 - ss((u - 0.2) / 3.6)
            return ww(k) + bw(1 - k) + wind(u, strength=max(0.0, k))
        S.dyn = dyn
        S.cam = drift(1.06, (960, 620), 1.0, (960, 520), S.dur)
    add(T(TM, 35, 'The poem calls'), d_drain, '075b the ochre drains from the wheat: a most dreadful and cruel year')

    # ---------------------------------------------------------------- p35 the cruel year
    def d_oxen(S):
        sk = S.sk
        an = ch4_barren(sk)
        g = an['ground']
        x_of = lambda u: 120 + 95 * u
        S.dyn = lambda u: cast.plod(u, x_of(u), g(x_of(u)) + 30, s=0.95, f=1, layer=20, speed=0.5)
        S.cam = lambda u: (1.18, 560 + 95 * u * 0.92, 700)
    add(T(TM, 35, 'The oxen drag'), d_oxen, '076 oxen drag the plough across bare furrows for nothing')

    def d_barley(S):
        sk = S.sk
        an = sets.set_fields(sk, 'cutaway', pre=True, seed=115)
        gy = 380.0
        t_fall = max(0.05, S.t(TM.w(35, 'falls')) - 1.6)
        t_tilt0 = S.t(TM.w(35, 'does not rise')) + 0.2
        t_tilt1 = S.t(TM.w(35, 'The seed stays')) + 0.6
        rng = np.random.default_rng(3)
        grains = [(rng.uniform(260, 1660), t_fall + rng.uniform(0, 1.8), rng.uniform(-0.8, 0.8), rng.uniform(0.8, 1.2))
                  for _ in range(46)]

        def grain_poly(x, y, a, s):
            return rot(ellpoly(x, y, 13 * s, 6 * s, 12), (x, y), a)

        def dyn(u):
            out = []
            for (x, t0, a, s) in grains:
                if u < t0:
                    continue
                dt = u - t0
                y = -380 + 900 * dt * dt * 0.5 + 160 * dt
                if y >= gy - 3:
                    y, aa = gy - 3 * s, a * 0.3
                else:
                    aa = a + dt * 3.0
                P = grain_poly(x, y, aa, s)
                out.append(('w', P, CREAMW, 0.95, 30))
                out.append(('s', np.vstack([P, P[:1]]), 1.6, 0.9, 30))
            return out
        S.dyn = dyn
        cam_y = lambda u: env(u, [(0, 250.0), (t_tilt0, 280.0), (t_tilt1, 600.0)])   # the soil fills the lower half at the cut
        sx_, sy_ = an['seed']
        kz = lambda u: ss((u - t_tilt1 + 0.4) / max(1, S.dur - t_tilt1 + 0.4))
        S.cam = lambda u: (1.0 + 0.45 * kz(u), 960 + (sx_ - 960) * kz(u), cam_y(u) + (sy_ - 40 - cam_y(u)) * kz(u))
        S.night = lambda u: an['night_at'](cam_y(u))
    add(T(TM, 35, 'The white barley'), d_barley, '077 white barley falls and does not rise; the seed hidden in the earth')

    # ---------------------------------------------------------------- p36 famine; the gods lose their offerings
    def d_famine(S):
        sk = S.sk
        an = ch4_barren(sk)
        g = an['ground']
        walkers = [(1500, 0.0, 1, 1.0), (1700, 0.5, 3, 0.96), (1880, 1.2, 0, 1.02)]

        def dyn(u):
            out = []
            for i, (x0, ph, v, s) in enumerate(walkers):
                xx = x0 - 34 * u
                out += cast.dynfig(u + ph, cast.girl, xx, g(xx) + 40, s=s, f=-1, layer=20 + 12 * i, seed=60 + i,
                                   walk=1.6, pose='carry_basket', role='villager', variant=v, empty=True, bow=0.12,
                                   tilt=0.22, expr='down')
            return out
        S.dyn = dyn
        S.cam = drift(1.25, (1640, 700), 1.25, (1420, 690), S.dur)
    add(T(TM, 36, 'She would have'), d_famine, '078 villagers with empty baskets: famine')

    # underside of the Olympus porch's architrave (set_olympus 'temple': temple_front at y 790, h 540, 3 steps, r 30)
    OLY_ARCH = 790 - 3 * 21.6 - 540 * 0.84 - 30 * 0.5 + 2 + 4

    def d_altars(S):
        sk = S.sk
        an = sets.set_olympus(sk, 'temple', pre=True, seed=41)
        tx, ty = an['throne']
        s = 1.5
        Z = cast.zeus('enthroned_away', seat='none')
        i0 = len(sk.items)
        ch4_pre(sk, Z, tx - 10, ty + F_SEAT * s - 4, s, 1, L=20)
        sk.items[i0:] = ch4_clip_y(sk.items[i0:], OLY_ARCH)     # the sceptre passes behind the architrave
        smoke = an['dyn']['smoke']
        t1 = S.t(TM.w(36, 'no sacrifices'))
        t2 = S.t(TM.w(36, 'would lose'))
        t3 = S.t(TM.w(36, 'offerings'))

        def dyn(u):
            ks = [1 - ss((u - t) / 1.6) for t in (t1, t2, t3)]
            ks = [ks[1], ks[0], ks[2]]   # right altar first, then the main one, then the last
            return smoke(u, k=ks)
        S.dyn = dyn
        S.cam = drift(1.12, (760, 640), 1.0, (960, 540), S.dur)
    add(T(TM, 36, 'With no harvest'), d_altars, '079 altar smoke on Olympus thins and stops')

    def d_zeus(S):
        sk = S.sk
        an = sets.set_olympus(sk, 'temple', pre=True, seed=41)
        tx, ty = an['throne']
        s = 1.5
        tn = S.t(TM.w(36, 'takes notice')) - 0.1
        Za = cast.zeus('enthroned_away', seat='none')
        Zb = cast.zeus('look_down', seat='none')
        y = ty + F_SEAT * s - 4
        S.dyn = lambda u: ch4_clip_y(ch4_switch(u, [(-1, Za, tx - 10, y, s, 1, 20, None),
                                                    (tn, Zb, tx - 10, y, s, 1, 20, None)]), OLY_ARCH)
        S.cam = drift(1.55, (1060, 520), 1.9, (1070, 500), S.dur)
    add(T(TM, 36, 'So, at last'), d_zeus, '079b Zeus takes notice')

    # ---------------------------------------------------------------- p37 Iris; all the gods; refusal
    def door_spot(an):
        return an['door'][0], an['door'][1] + 70

    def d_iris(S):
        sk = S.sk
        an = sets.set_temple(sk, 'front', pre=True, seed=101, x0=-240, width=2400)
        dx, dy = door_spot(an)
        s = 1.0
        tr = S.t(TM.w(37, 'Demeter refuses'))
        Da = cast.demeter('stand', expr='stern')
        Db = cast.demeter('refuse', arm_n=_A((92, -206), 'palm_out'))   # arm out, elbow soft (no square elbow)
        t_land = max(2.2, tr - 1.6)
        path = ch4_path(smooth((2150, -160), (1950, 120), (1760, 560), (1560, 940)))
        I_fly = lambda u: cast.messenger('fly', as_='iris', wing_up=0.25 + 0.22 * math.sin(u * 7))
        I_del = cast.messenger('deliver', as_='iris')

        def dyn(u):
            out = ch4_switch(u, [(-1, Da, dx, dy, s, 1, 20, None), (tr, Db, dx, dy, s, 1, 20, None)])
            if u < t_land:
                k = ss(max(0.0, u - 0.2) / (t_land - 0.2))
                x, y, a = path(k)
                F = I_fly(u)
                out += cast._fig_items(F, x, y, 0.95, -1, 40, 41, None, u)
            else:
                out += cast._fig_items(I_del, 1560, 940, 0.95, -1, 40, 41, None, u)
            return out
        S.dyn = dyn
        S.cam = lambda u: env(u, [(0, (1.0, 1180, 480)), (t_land, (1.05, 1180, 590)), (S.dur, (1.08, 1180, 600))])
    add(T(TM, 37, 'He sends Iris'), d_iris, '080 Iris flies down to the temple; Demeter refuses')

    def d_gods(S):
        sk = S.sk
        an = sets.set_temple(sk, 'front', pre=True, seed=101, x0=-240, width=2400)
        dx, dy = door_spot(an)
        tr = S.t(TM.w(37, 'She refuses them'))
        Da = cast.demeter('stand', expr='stern')
        Db = cast.demeter('refuse', arm_n=_A((92, -206), 'palm_out'))   # arm out, elbow soft (no square elbow)
        gods = [  # (stop x, walk start, rig fn, kwargs)
            (1330, 0.0, cast.girl, dict(role='lord', variant=0, pose='offer')),
            (1500, 0.6, cast.girl, dict(role='ocean', variant=1, pose='carry_basket')),
            (1670, 1.2, cast.girl, dict(role='lord', variant=2, pose='offer')),
            (1840, 1.8, cast.girl, dict(role='ocean', variant=3, pose='carry_basket')),
        ]
        sp = 150.0
        static = {}
        for i, (xs, t0, fn, kw) in enumerate(gods):
            static[i] = (fn(**kw), fn(**dict(kw, pose='stand', tilt=0.3, expr='down')))

        def dyn(u):
            out = ch4_switch(u, [(-1, Da, dx, dy, 1.0, 1, 20, None), (tr, Db, dx, dy, 1.0, 1, 20, None)])
            for i, (xs, t0, fn, kw) in enumerate(gods):
                x_start = xs + 620
                t_arr = t0 + (x_start - xs) / sp
                L = 40 + 12 * i
                if u < t_arr:
                    x = x_start - sp * max(0.0, u - t0)
                    wk = dict(kw, pose='walk')
                    out += cast.dynfig(u, fn, x, 960, s=1.0, f=-1, layer=L, seed=70 + i, walk=1.0, **wk)
                elif u < tr + 0.25 * i:
                    out += cast._fig_items(static[i][0], xs, 960, 1.0, -1, L, 70 + i, None, u)
                else:
                    out += cast._fig_items(static[i][1], xs, 960, 1.0, 1, L, 70 + i, None, u)
            return out
        S.dyn = dyn
        S.cam = drift(1.18, (1220, 640), 1.18, (1400, 640), S.dur)
    add(T(TM, 37, 'He sends all'), d_gods, '081 all the gods with gifts, one after another; refused')

    def d_vow(S):
        sk = S.sk
        ch4_bg_paper(sk, STONE, 0.22)
        sk.on(1)
        sk.at(-60)
        sets.column(sk, 230, 1120, 1200, r=70, order='doric', wa=0.3)
        sets.column(sk, 1690, 1120, 1200, r=70, order='doric', wa=0.3)
        B = cast.bust('demeter', expr='stern', angle='three_quarter')
        ch4_pre(sk, B, 800, 1100, 1.45, 1, L=20)
        S.cam = drift(1.0, (960, 560), 1.2, (990, 470), S.dur)
    add(T(TM, 37, 'Nothing will grow'), d_vow, '082 Demeter: nothing will grow until she sees her daughter')

    # ---------------------------------------------------------------- p38 the strike
    def d_still(S):
        sk = S.sk
        an = ch4_barren(sk)
        heat = an['dyn']['heat']
        S.dyn = lambda u: heat(u, k=0.8)
        S.cam = drift(1.0, (1300, 540), 1.04, (1330, 530), S.dur)
    add(T(TM, 38, 'This is not'), d_still, '083 bare earth, the small temple on its hill, nothing moving')

    def d_balance(S):
        sk = S.sk
        ch4_bg_paper(sk, OCHRE, 0.12)
        t_ol = S.t(TM.w(38, 'the powerful'))
        t_wh = S.t(TM.w(38, 'the one thing'))
        t_drop = t_wh + 0.9
        t_sink0 = S.t(TM.w(38, 'withholds'))
        t_sink1 = S.t(TM.we(38, 'gives way'))
        x, y, s = 960, 940, 1.3

        def tilt(u):
            k = (u - t_sink0) / max(0.5, t_sink1 - t_sink0)
            v = (-0.06 * ss((u - t_drop) / 0.6) + 0.06 * ss((u - t_ol - 0.5) / 0.6)    # wheat lands; Olympus evens it
                 - 0.19 * ss(k))                                                     # then the wheat goes down
            if u > t_sink1:
                v += -0.02 * math.exp(-(u - t_sink1) * 2.5) * math.sin((u - t_sink1) * 7)
            return v

        def dyn(u):
            b = Sketch(17)
            b.on(10)
            A = cards.balance(b, x, y, s=s, tilt=tilt(u), t0=-0.25, dur=0.9, left=None, right=None)
            out = at_time(b.items, u)
            (lx, ly), (rx, ry) = A['pans']
            if u >= t_ol:
                o = Sketch(19)
                o.on(14)
                o.at(t_ol)
                i0 = len(o.items)
                cards.tiny_olympus(o, rx, ry - 2 * s, s * 1.05)
                cards._fit(o, i0, t_ol, 0.8)
                out += at_time(o.items, u)
            if u >= t_wh:
                w = Sketch(21)
                w.on(16)
                if u < t_drop:
                    k = ss((u - t_wh) / (t_drop - t_wh))
                    ey = (ly - 520) + 518 * k * k
                else:
                    ey = ly - 2 * s
                w.at(-100)
                cards.wheat_ear(w, lx - 92 * s, ey, s * 0.62, ang=1.32, length=330, leaf=False)
                out += at_time(w.items, 1e9)
            return out
        S.dyn = dyn
        S.cam = lambda u: (1.22 + 0.08 * ss(u / S.dur), 960, 640 + 30 * ss((u - t_sink0) / max(0.5, t_sink1 - t_sink0)))
    add(T(TM, 38, 'A goddess who'), d_balance, '084 the balance: one ear of wheat outweighs Olympus')

    # ---------------------------------------------------------------- p39 Hermes goes down; Hades smiles and obeys
    def d_down(S):
        sk = S.sk
        an = sets.set_underworld(sk, 'stair', pre=True, seed=31)
        tr = an['stair']
        k0, k1 = 6, 17
        path = ch4_path([(p[0] - 30, p[1] + 4) for p in tr[k0:k1 + 1]])

        def pos(u):
            k = min(1.0, max(0.0, u / max(1.0, S.dur - 0.3)))
            return path(k)

        def dyn(u):
            x, y, a = pos(u)
            out = cast.dynfig(u, cast.messenger, x, y, s=0.95, f=1, layer=30, seed=37, walk=0.9, pose='walk', as_='hermes')
            out += an['dyn']['flames'](u)
            out.append(('w', ellpoly(x, y - 140, 190, 220, 24), GLOW, 0.55, 29))
            return out
        S.dyn = dyn
        cy = lambda u: pos(u)[1] - 120
        S.cam = lambda u: (1.05, pos(u)[0] - 60, cy(u))
        S.night = lambda u: an['night_at'](cy(u))
    add(T(TM, 39, 'So Zeus sends'), d_down, '085 Hermes goes down the long stair into the dark')

    HALL = dict(width=2400, seed=31)

    def hall_cast(sk, an, hades_pose='enthroned', with_hades=True, pers=True):
        """Hades on the throne, Persephone on the couch turned from him (both already there)"""
        tx, ty = an['throne']
        cx, cy = an['couch']
        sh, sp_ = 1.55, 1.42
        out = {}
        if with_hades:
            H = cast.hades(hades_pose, seat='none', expr='stern')
            ch4_pre(sk, H, tx + 8, ty + F_SEAT * sh, sh, -1, L=30)
        if pers:
            P = cast.persephone('seated_away', seat='none')
            ch4_pre(sk, P, cx + 20, cy + F_SEAT * sp_, sp_, -1, L=20)
        return dict(hades=(tx + 8, ty + F_SEAT * sh, sh), pers=(cx + 20, cy + F_SEAT * sp_, sp_))

    def hall_light(sk, pts):
        sk.on(9)
        sk.at(-60)
        for (x, y, r) in pts:
            sk.glow(ellpoly(x, y, r, r * 1.1, 24), a=0.45, dur=0.1)

    def d_hall(S):
        sk = S.sk
        an = sets.set_underworld(sk, 'hall', pre=True, **HALL)
        P = hall_cast(sk, an)
        hall_light(sk, [(P['pers'][0], P['pers'][1] - 180, 240), (P['hades'][0], P['hades'][1] - 220, 260)])
        td = S.t(TM.w(39, 'Hermes delivers'))
        t_in = td - 2.6
        xs, xe = 150.0, 1240.0
        Hd = cast.messenger('deliver', as_='hermes')

        def dyn(u):
            out = an['dyn']['flames'](u)
            if t_in <= u < td:
                x = xs + (xe - xs) * min(1.0, (u - t_in) / (td - t_in - 0.15))
                out += cast.dynfig(u, cast.messenger, x, 960, s=1.4, f=1, layer=60, seed=37, walk=0.8, pose='walk',
                                   as_='hermes')
                out.append(('w', ellpoly(x, 760, 200, 260, 24), GLOW, 0.4, 59))
            elif u >= td:
                out += cast._fig_items(Hd, xe, 960, 1.4, 1, 60, 37, None, u)
                out.append(('w', ellpoly(xe, 760, 200, 260, 24), GLOW, 0.4, 59))
            return out
        S.dyn = dyn
        S.night = 0.72
        S.cam = lambda u: env(u, [(0, (1.15, 1280, 600)), (td - 2.8, (1.32, 1300, 610)), (S.dur, (1.22, 1230, 610))])
    add(T(TM, 39, 'He finds the'), d_hall, '086 Hades at home, his unwilling bride beside him; Hermes delivers the order')

    def d_smile(S):
        sk = S.sk
        ch4_bg_paper(sk, DARK, 0.3)
        ch4_spot(sk, 'shaft', a=0.75)        # a shaft of light from above (each close-up has its own light)
        tsm = S.t(TM.w(39, 'smiles')) - 0.1
        Ba = cast.bust('hades', expr='stern', angle='profile')
        Bb = cast.bust('hades', expr='smile', angle='profile')
        S.dyn = lambda u: ch4_switch(u, [(-1, Ba, 1260, 1110, 1.45, -1, 20, None), (tsm, Bb, 1260, 1110, 1.45, -1, 20, None)])
        S.night = 0.55
        S.cam = drift(1.0, (1060, 540), 1.16, (1090, 470), S.dur)
    add(T(TM, 39, 'And Hades smiles'), d_smile, '087 Hades smiles (the brows), and obeys')

    # ---------------------------------------------------------------- p40 go to your mother; she springs up
    def d_go(S):
        sk = S.sk
        an = sets.set_underworld(sk, 'hall', pre=True, **HALL)
        P = hall_cast(sk, an, with_hades=False)
        H = cast.hades('gesture_go', expr='calm', arm_n=_A((92, -196), 'open', wrist=-0.25))   # open hand toward the way up
        hx, hy = 1360, 965
        ch4_pre(sk, H, hx, hy, 1.5, -1, L=40)
        hall_light(sk, [(P['pers'][0], P['pers'][1] - 180, 240), (hx, hy - 260, 260)])
        S.dyn = lambda u: an['dyn']['flames'](u)
        S.night = 0.72
        S.cam = drift(1.3, (1150, 640), 1.42, (1100, 630), S.dur)
    add(T(TM, 40, 'He tells Persephone'), d_go, '088 Hades: go to your mother')

    def d_promise(S):
        sk = S.sk
        ch4_bg_paper(sk, DARK, 0.3)
        ch4_spot(sk, 'band', a=0.7)          # a low wide band of light for the two faces
        tlift = S.t(TM.w(40, 'great honours'))
        Pa = cast.bust('persephone', expr='down', angle='profile')
        Pb = cast.bust('persephone', expr='calm', angle='profile')
        Hb = cast.bust('hades', expr='speak', angle='profile')
        ch4_put(sk, Hb, 1560, 1110, 1.3, -1, L=40, t=-60, dur=0.05)
        S.dyn = lambda u: ch4_switch(u, [(-1, Pa, 330, 1110, 1.3, 1, 20, None), (tlift, Pb, 330, 1110, 1.3, 1, 20, None)])
        S.night = 0.55
        S.cam = drift(1.04, (900, 560), 1.1, (1020, 540), S.dur)
    add(T(TM, 40, 'He tells her, too'), d_promise, '088b no unfitting husband; as his queen, great honours')

    def d_spring(S):
        sk = S.sk
        an = sets.set_underworld(sk, 'hall', pre=True, **HALL)
        cx, cy = an['couch']
        sp_ = 1.42
        tsp = S.t(TM.w(40, 'springs up')) - 0.05
        Pa = cast.persephone('seated_away', seat='none')
        Pb = cast.persephone('spring_up')
        Hh = cast.hades('hand_behind', expr='calm')
        Hm = cast.messenger('stand', as_='hermes')
        hx = 1500
        ch4_pre(sk, Hh, hx, 965, 1.5, -1, L=50)
        ch4_pre(sk, Hm, 520, 965, 1.4, 1, L=60)
        hall_light(sk, [(cx + 40, cy - 120, 260), (hx, 700, 260), (520, 720, 220)])
        tpan = S.t(TM.w(40, 'Then he does'))
        S.dyn = lambda u: (an['dyn']['flames'](u) +
                           ch4_switch(u, [(-1, Pa, cx + 20, cy + F_SEAT * sp_, sp_, -1, 20, None),
                                          (tsp, Pb, cx + 120, 965, sp_ * 0.98, -1, 20, None)]))
        S.night = 0.72
        S.cam = lambda u: env(u, [(0, (1.35, 940, 620)), (tpan, (1.35, 960, 620)), (S.dur, (1.7, hx - 90, 700))])
    add(T(TM, 40, 'She springs up'), d_spring, '089 she springs up for joy; behind his back, a closed hand')

    # ---------------------------------------------------------------- p41 THE SEED
    def d_seed(S):
        sk = S.sk
        ch4_bg_paper(sk, DARK, 0.35)
        ch4_spot(sk, 'slant', a=0.7)         # a slanting beam along the arm
        tseed = S.t(TM.w(41, 'pomegranate seed')) - 0.2
        to = tseed - 1.0
        S.dyn = lambda u: ch4_hand(u, 330, 640, 1.0, 'fist', 'palm_up', to, to + 1.4, ang=-0.12, flip=-1, L=560,
                                   sleeve='dark', layer=30, t_rev=None, seed=True, seed_at=tseed)
        S.night = 0.5
        S.cam = drift(1.0, (900, 560), 1.65, (600, 560), S.dur)
    add(T(TM, 41, 'Secretly, he gives'), d_seed, '090 his fingers open: one pomegranate seed, red')

    def d_seedcard(S):
        sk = S.sk
        twhy = S.t(TM.w(41, 'And the poet'))
        i0 = len(sk.items)
        q = cards.quote_card(sk, ['he secretly gave her sweet', 'pomegranate seed to eat,'],
                             'Homeric Hymn to Demeter 371-374', 'Evelyn-White', t0=0.1, dur=2.6, highlight='seed',
                             note='kokkon, “seed”: singular', cy=300)
        ch4_card_snap(sk, i0, start=0.12)     # the card's border is there on the cut; the words ink at once
        # the poet's reason, as large as the quote above it, below the red rule
        y_r = q.get('rule_y', 470)
        y1 = max(y_r + 120, 620)
        sk.at(twhy + 0.2)
        cards._text(sk, '“taking care for himself that she might not remain', 960, y1, size=66, font='serif_i',
                    dur=1.6, adv=1.0)
        cards._text(sk, 'continually with grave, dark-robed Demeter.”', 960, y1 + 92, size=66, font='serif_i',
                    dur=1.4, adv=1.0)
        # a slow push that keeps every word (the reference and the note included) inside the safe area
        S.cam = lambda u: env(u, [(0, (1.0, 960, 540)), (twhy - 0.4, (1.035, 960, 520)), (S.dur, (1.03, 960, 545))])
    add(T(TM, 41, 'One seed'), d_seedcard, '091 quote card: Hymn 371-374, one seed, singular')

    # ---------------------------------------------------------------- p42 up in the golden chariot; the run; the leap
    def d_up(S):
        sk = S.sk
        an = sets.set_chasm(sk, 'way_up', pre=True, seed=21)
        path = ch4_path(an['path'][int(len(an['path']) * 0.12):])
        drv = cast.messenger('hold_reins', as_='hermes')
        pas = cast.persephone('stand', expr='smile')

        def pos(u):
            k = 0.05 + 0.85 * ss(u / S.dur) * 0.7 + 0.3 * min(1, u / S.dur) * 0.85
            return path(min(1.0, k))

        def dyn(u):
            x, y, a = pos(u)
            ang = max(-0.55, min(0.0, a)) if abs(a) < math.pi / 2 else -0.5
            its = ch4_car_shadow(x, y, 1.0, 1, 30) + cast.chariot_dyn(u, x, y, 1.0, 1, 2, True, 30, 2.6, 'gallop', DARK,
                                                                      drv, pas)
            out = ch4_rot_items(its, (x, y), -0.42)     # racing up the rising floor of the passage
            out.append(('w', ellpoly(x + 60, y - 120, 360, 260, 24), GLOW, 0.5, 29))
            return out
        S.dyn = dyn
        cy = lambda u: pos(u)[1] - 160
        S.cam = lambda u: (1.0, 960, cy(u))
        S.night = lambda u: an['night_at'](cy(u))
    add(T(TM, 42, 'Hermes drives'), d_up, '092 Hermes drives her up in the golden chariot')

    HILL = dict(seed=101, width=2600)
    MEET = 1690.0          # where mother and daughter meet on the run path (clear of the trees)
    CAR = (1760.0, 1070.0)  # the golden chariot halted on the open ground below the path, nearer to us (clear of the cypress)

    def hill_s(y):
        """figures grow as they come down the slope toward us (temple 0.5 .. the meeting place 0.9)"""
        return 0.5 + 0.4 * min(1.0, max(0.0, (y - 360.0) / 440.0))

    def d_run(S):
        sk = S.sk
        an = sets.set_temple(sk, 'hillside', pre=True, **HILL)
        g = an['ground']
        sl = [p for p in an['slope'] if p[0] <= MEET] + [(MEET, g(MEET))]
        run = ch4_path(sl)
        t0 = max(0.3, S.t(TM.w(42, 'rushes out')) - 0.4)
        t1 = S.dur - 0.3
        drv = cast.messenger('hold_reins', as_='hermes')
        pas = cast.persephone('stand', expr='smile')
        t_car0, t_car1 = S.dur - 3.4, S.dur - 0.6

        ta = 0.25                                   # she is already moving almost at the cut
        kmid = 0.14 if t0 > ta + 0.6 else 0.0       # a hurried start, then the full run from 'rushes out'

        def pos(u):
            if u < ta:
                k = 0.0
            elif u < t0:
                k = kmid * (u - ta) / max(1e-6, t0 - ta)
            else:
                k = kmid + (1 - kmid) * min(1.0, (u - t0) / (t1 - t0))
            x, y, a = run(k)
            return x, y + 4

        def dyn(u):
            x, y = pos(u)
            out = []
            if u < ta:
                out += cast._fig_items(cast.demeter('stand'), x, y, hill_s(y), 1, 20, 11, None, u)
            else:
                out += cast.dynfig(u, cast.demeter, x, y, s=hill_s(y), f=1, layer=20, seed=11, walk=(0.55, 'run'),
                                   pose='run', expr='calm')
            if u >= t_car0:       # the chariot comes up onto the open ground at the right and halts
                k = ss((u - t_car0) / (t_car1 - t_car0))
                cx_ = CAR[0] + 520 * (1 - k)
                gait = 'gallop' if k < 0.97 else 'stand'
                ph = 520 * k / 110.0           # strides follow the distance covered, so the team slows as it halts
                out += ch4_car_shadow(cx_, CAR[1], 0.8, -1, 90)
                out += cast.chariot_dyn(ph / 2.4, cx_, CAR[1], 0.8, -1, 2, True, 90, 2.4, gait, DARK, drv, pas)
            out += an['dyn']['wind'](u)
            return out
        S.dyn = dyn
        S.cam = lambda u: (1.3, min(2600 - 740, max(740, pos(u)[0] + 60)), min(680, max(415, pos(u)[1] - 130)))
    add(T(TM, 42, 'Demeter sees them'), d_run, '093 Demeter rushes down the wooded slope like a maenad')

    def ch4_open_arms():
        """Demeter receiving her daughter: arms forward and open, elbows low and soft (no square elbows)"""
        return cast.demeter('embrace', arm_n=_A((92, -178), 'open', wrist=-0.15), arm_f=_A((78, -190), 'open', wrist=-0.1),
                            tilt=-0.04, bow=0.02, expr='calm')

    def embrace_figs(dexpr='closed'):
        D = cast.demeter('embrace', expr=dexpr)
        P = cast.persephone('embrace')
        cast._split_arm(D, 'n', 30)
        return D, P

    def meet_pts(an, gap):
        g = an['ground']
        dX, pX = MEET - gap / 2, MEET + gap / 2
        return dX, g(dX) + 4, pX, g(pX) + 4

    def d_leap(S):
        sk = S.sk
        an = sets.set_temple(sk, 'hillside', pre=True, **HILL)
        g = an['ground']
        s = 0.9
        dX, dY, pX, pY = meet_pts(an, 78 * s)
        tl = S.t(TM.w(42, 'leaps down'))
        tland = tl + 0.75
        temb = S.t(TM.w(42, "mother's arms")) - 0.1
        drv = cast.messenger('hold_reins', as_='hermes')
        pas = cast.persephone('stand', expr='smile')
        leapF = cast.persephone('leap')
        Dopen = ch4_open_arms()
        D, P = embrace_figs()
        sk.at(temb)
        i0 = len(sk.items)
        sk.on(60)
        cast.put(sk, D, dX, dY, s, 1)
        sk.on(72)
        cast.put(sk, P, pX, pY, s, -1)
        sk.squeeze(i0, temb, temb + 0.04)
        car_x, car_y = CAR
        lx0, ly0 = car_x + 30, car_y - 66 * 0.8
        lx1 = pX + 110
        ly1 = g(lx1) + 4

        def dyn(u):
            out = ch4_car_shadow(car_x, car_y, 0.8, -1, 90)
            out += cast.chariot_dyn(0.0, car_x, car_y, 0.8, -1, 2, True, 90, 0.0, 'stand', DARK, drv,
                                    pas if u < tl else None)
            if u < temb:
                out += cast._fig_items(Dopen, dX - 20, dY, s, 1, 60, 11, None, u)
            if tl <= u < tland:
                k = (u - tl) / (tland - tl)
                x = lx0 + (lx1 - lx0) * k
                y = ly0 + (ly1 - ly0) * k - 110 * math.sin(math.pi * k)
                out += cast._fig_items(leapF, x, y, s, -1, 140, 5, None, u)
            elif tland <= u < temb:
                k = ss((u - tland) / max(0.3, temb - tland))
                x = lx1 + (pX - lx1) * k
                out += cast.dynfig(u, cast.persephone, x, g(x) + 4, s=s, f=-1, layer=72, seed=5,
                                   walk=(0.5, 'run'), pose='walk', expr='smile')
            out += an['dyn']['wind'](u)
            return out
        S.dyn = dyn
        S.cam = lambda u: env(u, [(0, (1.22, 1870, 760)), (tland, (1.24, 1850, 750)), (S.dur, (1.5, 1760, 700))])
    add(T(TM, 42, 'Persephone leaps'), d_leap, '094 Persephone leaps down and runs into her mother\'s arms')

    # ---------------------------------------------------------------- p43 the question
    def d_hold(S):
        sk = S.sk
        an = sets.set_temple(sk, 'hillside', pre=True, **HILL)
        s = 0.9
        dX, dY, pX, pY = meet_pts(an, 78 * s)
        tm = S.t(TM.w(43, 'suddenly misgives'))
        Da, P = embrace_figs('closed')
        Db, _ = embrace_figs('fear')
        ch4_pre(sk, P, pX, pY, s, -1, L=72)
        S.dyn = lambda u: (ch4_switch(u, [(-1, Da, dX, dY, s, 1, 60, None), (tm, Db, dX, dY, s, 1, 60, None)])
                           + an['dyn']['wind'](u))
        S.cam = drift(1.9, (MEET, dY - 140), 2.4, (MEET + 5, dY - 165), S.dur)
    add(T(TM, 43, 'And while she'), d_hold, '095 still holding her, Demeter\'s heart misgives her')

    def d_ask(S):
        sk = S.sk
        an = sets.set_temple(sk, 'hillside', pre=True, **HILL)
        s = 0.9
        dX, dY, pX, pY = meet_pts(an, 118 * s)
        D = cast.demeter('hold_shoulders', expr='speak', arm_n=_A((86, -146), 'open', wrist=0.7),
                         arm_f=_A((80, -152), 'open', wrist=0.7))
        cast._split_arm(D, 'n', 30)
        P = cast.persephone('stand', expr='down', arm_n=_A((14, -116)), arm_f=_A((0, -116)))
        ch4_pre(sk, D, dX, dY, s, 1, L=60)
        ch4_pre(sk, P, pX, pY, s, -1, L=72)
        S.dyn = lambda u: an['dyn']['wind'](u)
        S.cam = drift(2.1, (MEET + 10, dY - 150), 2.3, (MEET + 15, dY - 160), S.dur)
    add(T(TM, 43, 'Child, she asks'), d_ask, '095b Child, you did not taste any food down there?')

    def d_rule(S):
        sk = S.sk
        ch4_bg_paper(sk, SAGE, 0.2)
        B = cast.bust('demeter', expr='grief', angle='three_quarter')
        ch4_pre(sk, B, 760, 1100, 1.45, 1, L=20)
        S.cam = drift(1.0, (960, 560), 1.18, (920, 470), S.dur)
    add(T(TM, 43, 'Because if you'), d_rule, '095c if you did, you must go back for a third of every year')

    # ---------------------------------------------------------------- p44 Persephone's own account
    def d_speaks(S):
        sk = S.sk
        ch4_bg_paper(sk, OCHRE, 0.16)
        B = cast.bust('persephone', expr='speak', angle='three_quarter')
        ch4_pre(sk, B, 820, 1100, 1.5, 1, L=20)
        S.cam = drift(1.0, (960, 560), 1.2, (1000, 460), S.dur)
    add(T(TM, 44, 'Now, at last'), d_speaks, '097 Persephone speaks for the first time')

    def d_account(S):
        sk = S.sk
        i0 = len(sk.items)
        q = cards.quote_card(sk, ['He secretly put in my mouth sweet food,', 'a pomegranate seed, and forced me',
                                  'to taste against my will.'], 'Homeric Hymn to Demeter 411-413', 'Evelyn-White',
                             t0=0.1, dur=7.5, highlight='seed', cy=450)
        ch4_card_snap(sk, i0, start=0.12)
        tf = S.t(TM.w(44, 'forced me'))
        S.cam = lambda u: env(u, [(0, (1.0, 960, 540)), (tf, (1.03, 960, 530)), (S.dur, (1.035, 960, 525))])
    add(T(TM, 44, 'He secretly put'), d_account, '098 quote card: Hymn 411-413, her account')

    # ---------------------------------------------------------------- p45 one third below
    def d_wheel(S):
        sk = S.sk
        cx, cy, r = 960, 520, 290
        t_b = S.t(TM.w(45, 'One third'))
        t_a = S.t(TM.w(45, 'Two thirds'))
        t_n = S.t(TM.w(45, 'Not half'))
        g = cards.wheel_geom(cx, cy, r, 'thirds')
        i0 = len(sk.items)
        cards.versions_wheel(sk, 'thirds', t0=0.0, dur=1.2, cx=cx, cy=cy, r=r, labels=False, wash=False,
                             ref='Hymn to Demeter 445-447')
        ch4_card_snap(sk, i0, start=0.05)
        sk.at(t_b)
        sk.wash(g['below'], UMBERW, a=0.62, dur=0.9)
        cards._text(sk, 'one third below', cx, cy + r + 70, size=44, font='serif_i', dur=0.5)
        sk.at(t_a)
        sk.wash(g['above'], OCHRE, a=0.45, dur=0.9)
        cards._text(sk, 'two thirds above', cx, cy - r - 56, size=44, font='serif_i', dur=0.5)
        sk.at(t_n)
        cards._dashed_rect(sk, (cx - r + 4, cy, cx + r - 4, cy), dash=12, gap=8, dur=0.4, w=1.6, a=0.45)
        sk.at(t_n + 0.45)
        for sx in (-0.55, 0.55):
            sk.add(seg((cx + sx * r - 22, cy + 26), (cx + sx * r + 22, cy - 26)), w=2.4, a=0.95, dur=0.15)
        S.cam = lambda u: env(u, [(0, (1.0, 960, 540)), (t_b, (1.02, 960, 550)), (t_a, (1.03, 960, 530)),
                                  (t_n, (1.035, 960, 540)), (S.dur, (1.04, 960, 540))])
    add(T(TM, 45, 'So it is'), d_wheel, '099 the year wheel: one third below, two thirds above, not half')

    def d_rise(S):
        sk = S.sk
        an = sets.set_meadow(sk, 'cutaway', pre=True, seed=11)
        i0, i1 = an['items']
        L2 = an['layers'][0] + 2
        tb = S.t(TM.w(45, 'blooms')) - 0.6
        ch4_retime(sk, i0, i1, lambda it: math.floor(it[-3]) == L2, tb, tb + 2.6)
        gy = an['ground'](0)
        t_r0 = S.t(TM.w(45, 'when the earth')) - 0.3
        t_r1 = t_r0 + 2.4
        P = cast.persephone('stand', expr='smile', arm_n=_A((52, -150), 'open', wrist=-0.2), arm_f=_A((-20, -140), 'open'),
                            tilt=-0.12)
        px = 900
        sp_ = 1.45
        rng = np.random.default_rng(12)
        sk.on(L2 + 30)
        for k, fx in enumerate([380, 560, 700, 1080, 1230, 1420, 1600]):
            sk.at(tb + 0.25 * k)
            i0_ = len(sk.items)
            cast.flowers(sk, fx + rng.uniform(-30, 30), gy + 4, kind=['crocus', 'rose', 'violet', 'hyacinth'][k % 4], n=3,
                         spread=40, h=rng.uniform(80, 110), seed=k)
            sk.squeeze(i0_, tb + 0.25 * k, tb + 0.25 * k + 0.9)

        def dyn(u):
            out = an['dyn']['wind'](u)
            if u >= t_r0:
                k = ss((u - t_r0) / (t_r1 - t_r0))
                out += ch4_rise(u, P, px, gy + 400 * (1 - k), sp_, 1, gy, 30)
                out.append(('w', ellpoly(px, gy - 200, 300, 260, 24), GLOW, 0.3 * k, 29))
            return out
        S.dyn = dyn
        t_up = S.t(TM.w(45, 'the Hymn says'))
        cam_y = lambda u: env(u, [(0, 880.0), (t_up, 760.0), (t_r0 + 0.6, 470.0)])   # the surface line in view from the cut
        S.cam = lambda u: (1.0 + 0.3 * ss((u - t_r0) / 4.5), 940 - 20 * ss((u - t_r0) / 4.5), cam_y(u) - 40 * ss((u - t_r0) / 4.5))
        S.night = lambda u: an['night_at'](cam_y(u))
    add(T(TM, 45, 'And she comes'), d_rise, '100 she comes up when the earth blooms with spring flowers')

    # ---------------------------------------------------------------- p46 Rhea; the fields bloom; the rites
    def d_rhea(S):
        sk = S.sk
        an = ch4_barren(sk)
        g = an['ground']
        tsp = S.t(TM.w(46, 'to make the'))
        trel = S.t(TM.w(46, 'Demeter relents'))
        dX = 1220
        Da = cast.demeter('stand', expr='stern')
        Db = cast.demeter('stand', expr='calm', tilt=0.26)
        Rs = cast.matron('speak', as_='rhea')
        rx0, rx1 = 420, 980
        t_stop = max(1.6, tsp - 0.2)

        def dyn(u):
            out = ch4_switch(u, [(-1, Da, dX, g(dX) + 40, 1.0, -1, 20, None), (trel, Db, dX, g(dX) + 40, 1.0, -1, 20, None)])
            if u < t_stop:
                x = rx0 + (rx1 - rx0) * min(1.0, u / t_stop)
                out += cast.dynfig(u, cast.matron, x, g(x) + 40, s=1.0, f=1, layer=40, seed=43, walk=1.2, pose='stand',
                                   as_='rhea')
            else:
                out += cast._fig_items(Rs, rx1, g(rx1) + 40, 1.0, 1, 40, 43, None, u)
            return out
        S.dyn = dyn
        S.cam = drift(1.35, (960, 760), 1.5, (1100, 760), S.dur)
    add(T(TM, 46, 'Zeus sends Rhea'), d_rhea, '101 Rhea comes to make the peace; Demeter relents')

    def d_bloom(S):
        sk = S.sk
        an = sets.set_fields(sk, 'blooming', pre=True, width=2600, x0=-340, seed=117)
        i0, i1 = an['items']
        L2 = an['layers'][0] + 2
        ch4_retime(sk, i0, i1, lambda it: math.floor(it[-3]) >= L2, 0.1, 3.2)
        sk.on(20)
        rng = np.random.default_rng(9)
        for k in range(9):
            x = 80 + k * 260 + rng.uniform(-40, 40)
            sk.at(0.6 + 0.25 * k)
            cast.wheat(sk, x, 1110 + rng.uniform(-10, 30), h=rng.uniform(260, 330), n_ears=5, seed=k)
            sk.at(0.8 + 0.25 * k)
            cast.flowers(sk, x + 120, 1090, kind=['rose', 'crocus', 'violet'][k % 3], n=3, spread=50, h=90, seed=k)
        wind = an['dyn']['wind']
        bare = sets.set_fields(Sketch(1), 'barren', pre=True, width=2600, x0=-340, seed=111)['dyn']['barren_wash']
        S.dyn = lambda u: wind(u) + bare(1 - ss(u / 2.6), L=L2 - 1)
        S.cam = drift(1.05, (760, 600), 1.05, (1240, 580), S.dur)
    add(T(TM, 46, 'The bare fields'), d_bloom, '102 the bare fields grow heavy with leaves and flowers')

    def d_lords(S):
        sk = S.sk
        an = sets.set_temple(sk, 'front', pre=True, seed=101, x0=-240, width=2400)
        D = cast.demeter('speak')
        ch4_pre(sk, D, 520, 960, 1.0, 1, L=20)
        names = ['Triptolemus', 'Diocles', 'Eumolpus', 'Celeus']
        xs = [800, 1080, 1360, 1640]          # wide enough for the name labels to stand apart
        for i, (nm, x) in enumerate(zip(names, xs)):
            Lg = cast.girl('stand', role='lord', variant=i, tilt=0.05)
            ch4_pre(sk, Lg, x, 960, 1.0, -1, L=40 + 12 * i)
            sk.on(100)
            sk.at(S.t(TM.w(46, nm)) - 0.05)
            T_ = nm.upper()
            cards._halo(sk, T_, x, 1010, 34, 'serif', 'mm', 34 * 0.16, pad=10)
            cards.label(sk, nm, x, 1010, size=34, dur=0.5)
        t_first = S.t(TM.w(46, names[0]))
        t_last = S.t(TM.we(46, 'Celeus'))
        S.dyn = lambda u: an['dyn']['wind'](u)
        S.cam = lambda u: env(u, [(0, (1.3, 760, 700)), (t_first - 0.5, (1.3, 800, 700)), (t_last, (1.3, 1200, 700)),
                                  (t_last + 6, (1.22, 1200, 660))])
    add(T(TM, 46, 'And she teaches'), d_lords, '103 she teaches her rites to the lords of Eleusis')

    return S_

