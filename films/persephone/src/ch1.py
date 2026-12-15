"""Myths in Ink, film 1 (Persephone and Hades): Chapter I 'The Story We Tell' (p6-p11), the popular version.

The whole chapter is a picture book: every picture is seen through the ruled page frame (cards.picture_book_frame),
held fixed on the screen like the page of a book being read, while the camera moves inside the illustration. The
pictures use the lighter, rounder storybook line (sets with book=True; figures softened). The chapter ends on the
desk, where the picture book closes.

Shots:
  card    I. The Story We Tell
  011 p6  the page frame inks; a spring meadow; Persephone, then her mother Demeter with a wheat sheaf (grain grows)
  012 p6  'One day she is gathering flowers in a meadow'
  013 p7  the ground opens; Hades' chariot rises out of the chasm with her and dives back down; the earth closes
  014 p7  her mother searches with two torches; the field turns cold, snow falls; nothing grows
  015 p8  Zeus on Olympus points down: give the girl back
  016 p8  in the underworld Persephone holds the fruit; six seeds are counted out; the dark deepens
  017 p9  the year wheel, cut in half: six seeds, six months
  018 p9  the split page: below, the queen enthroned and winter above; then (pan) spring and mother and daughter
  019 p10 a page turns: the gentle, lonely king; Persephone comes to him, her hand held out
  020 p10 close: her own hand lifts the pomegranate; drift up to her calm face
  021 p11 the desk: the picture book open, a pile of books growing beside it; three tags, each marked 'later';
          the picture book closes
Helpers (prefixed ch1_): ch1_scr, ch1_window (the screen-fixed page frame and its mask), ch1_soft (lighter figure
line), ch1_book (a picture book that can close, as dynamic items), ch1_hall (a storybook hall of Hades),
ch1_chasm_items, ch1_rot, ch1_clip, ch1_bookline.
"""
import math
import numpy as np
import ink2
from ink2 import (W, H, Sketch, seg, poly, arc, ell, ellpoly, quad, smooth, rot, at_time, clip_below, clip_poly_below,
                  GLOW)
import myth
from myth import Shot, drift, env
from ch0 import ch0_retime
import cards
import cast
import sets
from pal import (OCHRE, GOLDW, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SKYW, CREAMW, LINEN, WINE)

PRE = -60.0
PAGE = (150, 70, 1770, 1012)          # the page on screen
HOLE = (202, 122, 1718, 960)          # the picture area inside the frame (screen)
L_MASK = 290
L_FRAME = 300


# =================================================================== helpers
def ch1_scr(items, cam):
    """screen-space items -> world items for camera cam (so they stay fixed on the screen)"""
    z, cx, cy = cam

    def P(p):
        return (np.asarray(p, float) - (W / 2, H / 2)) / z + (cx, cy)

    out = []
    for it in items:
        k = it[0]
        if k in ('s', 'r'):
            out.append((k, P(it[1]), it[2] / z, it[3], it[4]))
        elif k == 't':
            pay = dict(it[1])
            x, y = P((pay['x'], pay['y']))
            pay.update(x=float(x), y=float(y), size=pay['size'] / z, track=pay.get('track', 0) / z)
            out.append(('t', pay, it[2], it[3], it[4]))
        elif k == 'w':
            out.append(('w', P(it[1]), it[2], it[3], it[4]))
        else:
            out.append((k, P(it[1]), it[2], it[3]))
    return out


def ch1_cam(keys):
    def cam(u):
        return env(u, keys)
    return cam


def _ring():
    """an occluder covering the whole screen except the picture area (a keyhole polygon)"""
    x0, y0, x1, y1 = HOLE
    hole = cards._rrect(x0, y0, x1, y1, 18, 6)[:-1]
    k = int(np.argmin(hole[:, 0] + 0.001 * np.abs(hole[:, 1] - 540)))
    hole = np.vstack([hole[k:], hole[:k + 1]])[::-1]
    m = 60
    outer = np.array([(-m, hole[0][1]), (-m, -m), (W + m, -m), (W + m, H + m), (-m, H + m), (-m, hole[0][1])])
    return np.vstack([outer, hole, outer[:1]])


RING = _ring()


def ch1_window(t0=None, dur=1.5, seed=61):
    """the page frame as screen-space items: returns f(u) -> screen items (mask + frame). t0=None: already drawn."""
    sk = Sketch(seed)
    sk.on(L_FRAME)
    cards.picture_book_frame(sk, t0=(PRE if t0 is None else t0), rect=PAGE, dur=dur)
    its = sk.items
    mask = ('f', RING, 1.0, L_MASK)

    def f(u):
        return [mask] + at_time(its, u)
    return f


def ch1_with_window(S, win, extra=None):
    """S.dyn combining a shot's own dynamic items (world) with the screen-fixed window"""
    def dyn(u):
        out = list(extra(u)) if extra is not None else []
        cam = S.cam(u) if callable(S.cam) else S.cam
        return out + ch1_scr(win(u), cam)
    S.dyn = dyn


def ch1_soft(sk, i0, k=0.78):
    """lighten the line of items i0.. (the storybook line for figures)"""
    sk.items[i0:] = [(it[0], it[1], it[2] * k) + tuple(it[3:]) if it[0] in ('s', 'r') else it for it in sk.items[i0:]]


def ch1_soft_items(items, k=0.78):
    return [(it[0], it[1], it[2] * k, it[3], it[4]) if it[0] in ('s', 'r') else it for it in items]


def ch1_ink_then_wash(sk, i0, dur=1.7):
    """retime a figure's items i0..: the whole line inks first (all of it within the first 60% of dur, every figure
    of a group together, in its own order); the figure's paper comes up under the line while it is still drawing
    (30-70% of dur) and the washes soak in after it (40-100%). So a figure never shows as a pale ghost of colour
    before its line (Gemini, build 6), nor as a finished outline with the set showing through it (build 5)"""
    its = sk.items[i0:]
    if not its:
        return
    t0 = min(it[-2] for it in its)
    strokes = [it for it in its if it[0] in ('s', 'r')]
    t_line = max((it[-2] + it[-1] for it in strokes), default=t0 + dur)
    k = 0.6 * dur / max(1e-6, t_line - t0)
    out = []
    for it in its:
        if it[0] in ('s', 'r', 't'):
            out.append(it[:-2] + (t0 + (it[-2] - t0) * k, it[-1] * k))
        elif it[0] == 'f':
            out.append(it[:-2] + (t0 + 0.3 * dur, 0.4 * dur))
        else:
            out.append(it[:-2] + (t0 + 0.4 * dur, 0.6 * dur))
    sk.items[i0:] = out
    if sk.t > t0 + dur:
        sk.t = t0 + dur


def ch1_ink_topdown(sk, i0, t0, dur=1.8):
    """retime items i0..: the line inks top to bottom across the whole group at once (a figure and the throne it
    sits on come together, never an empty seat first), then the fills and washes follow the same way"""
    its = sk.items[i0:]
    if not its:
        return
    ys = [float(np.asarray(it[1])[:, 1].min()) if it[0] != 't' else 0.0 for it in its]
    lo, hi = min(ys), max(ys)
    out = []
    for it, y in zip(its, ys):
        r = (y - lo) / max(1.0, hi - lo)
        if it[0] in ('s', 'r', 't'):
            out.append(it[:-2] + (t0 + 0.5 * dur * r, 0.45 * dur))
        else:
            out.append(it[:-2] + (t0 + 0.62 * dur + 0.25 * dur * r, 0.4))
    sk.items[i0:] = out


def ch1_head_on_body(sk, i0, fig, k=0.45):
    """after cast.put (head/hair pens first, then the body pen, all from the same start): hold the head and hair
    strokes back until the body pen is k of the way through its line, so the head lands on drawn shoulders instead
    of floating alone beside an empty seat"""
    n_head = sum(1 for p in fig.parts if p['k'] == 's' and p.get('hb'))
    its = sk.items[i0:]
    lines = [j for j, it in enumerate(its) if it[0] in ('s', 'r')]
    if n_head == 0 or len(lines) <= n_head:
        return
    head, body = lines[:n_head], lines[n_head:]
    b0 = min(its[j][-2] for j in body)
    b1 = max(its[j][-2] + its[j][-1] for j in body)
    d = b0 + k * (b1 - b0) - min(its[j][-2] for j in head)
    if d <= 0:
        return
    for j in head:
        its[j] = its[j][:-2] + (its[j][-2] + d, its[j][-1])
    sk.items[i0:] = its


def ch1_put(sk, fig, x, y, s=1.0, f=1, layer=None, t=None):
    """place a figure in the storybook line"""
    if layer is not None:
        sk.on(layer)
    if t is not None:
        sk.at(t)
    i0 = len(sk.items)
    cast.put(sk, fig, x, y, s, f)
    ch1_soft(sk, i0)
    if sk.items[i0][-2] > PRE + 1:
        ch1_ink_then_wash(sk, i0)


class ch1_bookline:
    """with ch1_bookline(): sets props drawn outside a set use the picture-book line"""
    def __enter__(self):
        self.saved = (sets._WS, sets._WOB, sets._BOOK)
        sets._WS, sets._WOB, sets._BOOK = 0.72, 0.35, True

    def __exit__(self, *a):
        sets._WS, sets._WOB, sets._BOOK = self.saved


def ch1_rot(items, c, ang):
    if abs(ang) < 1e-4:
        return items
    out = []
    for it in items:
        if it[0] == 't':
            out.append(it)
        else:
            out.append((it[0], rot(it[1], c, ang)) + tuple(it[2:]))
    return out


def ch1_clip(items, ymax):
    """keep only what lies above y = ymax (a thing rising out of / sinking into the ground)"""
    out = []
    for it in items:
        k = it[0]
        if k in ('s', 'r'):
            for Q in clip_below(it[1], ymax):
                out.append((k, Q) + tuple(it[2:]))
        elif k == 't':
            out.append(it)
        else:
            P = it[1]
            if P[:, 1].max() <= ymax:
                out.append(it)
            elif P[:, 1].min() < ymax:
                Q = clip_poly_below(P, ymax)
                if Q is not None:
                    out.append((k, Q) + tuple(it[2:]))
    return out


def ch1_dark(sk, rect, a=0.42, layer=9, t=None, col=DARK):
    sk.on(layer)
    if t is not None:
        sk.at(t)
    x0, y0, x1, y1 = rect
    sk.wash(cards._rect(x0, y0, x1, y1), col, a=a, dur=1.0)


def ch1_hall(sk, x0, x1, floor=870, layer=0, t0=0.0, dur=3.0, lamps=(), cols=None, dark=0.38, pad=200, top=140):
    """a storybook hall of Hades: a dark back wall with a key frieze, a few columns, a floor, tripod lamps.
    Returns the lamp flame points."""
    i0 = len(sk.items)
    sk.at(t0)
    sk.on(layer)
    with ch1_bookline():
        sets.pen(sk, seg((x0 - pad, floor), (x1 + pad, floor)), 3.0)
        for k in range(1, 4):
            sets.ln(sk, seg((x0 - pad, floor + 34 * k * k ** 0.4), (x1 + pad, floor + 34 * k * k ** 0.4)), w=1.0, a=0.45)
        sets.meander(sk, x0 - pad * 0.8, x1 + pad * 0.8, top + 10, h=26, w=1.6, a=0.75)
        sets.pen(sk, seg((x0 - pad, top), (x1 + pad, top)), 2.2)
        sets.pen(sk, seg((x0 - pad, top + 46), (x1 + pad, top + 46)), 2.2)
        sk.on(layer + 1)
        for cx in (cols or np.arange(x0 + 120, x1, 520)):
            sets.column(sk, cx, floor, floor - top - 56, r=30, order='doric', wa=0.3, w=2.4)
        sk.on(layer + 2)
        pts = []
        for lx in lamps:
            pts.append(sets.tripod_lamp(sk, lx, floor, s=0.9))
    sk.on(layer)
    sk.wash(cards._rect(x0 - pad, top, x1 + pad, floor), DARK, a=dark, dur=1.0)
    sk.wash(cards._rect(x0 - pad, floor, x1 + pad, 1300), UMBERW, a=0.3, dur=1.0)
    cards._fit(sk, i0, t0, dur)
    return pts


def ch1_flames(pts, u, layer=60, k=1.0, t_on=None):
    out = []
    if t_on is not None and u < t_on:
        return out
    for i, (x, y) in enumerate(pts):
        out += cast.flame(u, x, y, s=0.85 * k, layer=layer, size=1.0, light=0.5, seed=i)
    return out


# =================================================================== the card
def card(TM):
    return cards.chapter_shot(TM.card_start(6), None, 'I', 'The Story We Tell')


# =================================================================== 011 spring: Persephone, then Demeter
MEADOW = dict(variant='spring', x0=-260, width=2280, layer=0, book=True, seed=11)
P_SPOT = (-260 + 2280 * 0.62, 884)


def s011(TM):
    t_start = TM.card_end(6)

    def draw(S):
        sk = S.sk
        win = ch1_window(t0=-0.35, dur=0.9)
        sets.set_meadow(sk, t0=-0.1, dur=3.2, **MEADOW)
        t_p = S.t(TM.w(6, 'Persephone is the goddess'))
        t_d = S.t(TM.w(6, 'the daughter of Demeter'))
        t_g = S.t(TM.w(6, 'who makes the grain'))
        ch1_put(sk, cast.persephone('stand', expr='smile'), P_SPOT[0], P_SPOT[1], 1.3, f=-1, layer=20, t=max(2.0, t_p))
        # the mother at the field's edge, with a sheaf; the wheat comes up round her as the grain is named
        ch1_put(sk, cast.demeter('hold_sheaf', expr='calm'), 430, 884, 1.36, f=1, layer=40, t=t_d + 0.1)
        sk.on(12)
        sk.at(t_g + 0.1)
        rng = np.random.default_rng(4)
        with ch1_bookline():
            for k in range(26):
                x = 140 + k * 21 + rng.uniform(-6, 6)
                if 330 < x < 520:
                    continue
                sets.wheat_ear(sk, x, 905 + rng.uniform(-8, 14), h=rng.uniform(150, 230), lean=rng.uniform(-0.04, 0.16),
                               a=0.85, w=1.2)
        i1 = len(sk.items)
        for k in range(3):
            sk.wash(cards._rect(120 + k * 6, 700 - k * 20, 720 - k * 10, 905), OCHRE, a=0.18, dur=1.2, delay=0.4 * k)
        S.cam = ch1_cam([(0.0, (1.0, 960, 540)), (t_p - 0.3, (1.0, 960, 540)), (t_p + 2.4, (1.32, 1050, 640)),
                         (t_d - 0.2, (1.32, 1040, 640)), (t_d + 2.2, (1.2, 560, 610)), (S.dur - 1.6, (1.04, 800, 560)),
                         (S.dur, (1.03, 800, 560))])
        wind = sets.set_meadow(Sketch(1), pre=True, **MEADOW)['dyn']['wind']
        ch1_with_window(S, win, lambda u: wind(u, strength=0.7))
    return Shot(t_start, draw, name='011 the page: spring, Persephone and Demeter', seed=111)


# =================================================================== 012 gathering flowers
def s012(TM):
    t_start = TM.w(6, 'One day') - 0.25

    def draw(S):
        sk = S.sk
        an = sets.set_meadow(sk, pre=True, **MEADOW)
        sk.on(20)
        sk.at(PRE)
        i0 = len(sk.items)
        cast.put(sk, cast.persephone('gather', expr='smile'), P_SPOT[0] - 60, P_SPOT[1], 1.5, f=1)
        ch1_soft(sk, i0)
        # a few flowers right where her hand reaches, drawn as she reaches
        sk.on(30)
        sk.at(0.6)
        with ch1_bookline():
            for k, (dx, kd) in enumerate(((60, 'rose'), (95, 'crocus'), (130, 'iris'), (165, 'violet'))):
                sets.flower(sk, kd, P_SPOT[0] + dx, P_SPOT[1] + 12 + 6 * (k % 2), s=1.25, a=0.9)
        S.cam = drift(1.42, (P_SPOT[0] - 40, 690), 1.55, (P_SPOT[0], 700), S.dur)
        wind = an['dyn']['wind']
        win = ch1_window()
        ch1_with_window(S, win, lambda u: wind(u, strength=0.7))
    return Shot(t_start, draw, name='012 gathering flowers', seed=112)


# =================================================================== 013 the ground opens
CH_C = (P_SPOT[0], 896)
CH_RX, CH_RY = 440, 74


def ch1_chasm_items(k, L=14, seed=5):
    """the opening (k 0..1): a dark lens with a jagged rim, dynamic"""
    if k <= 0.01:
        return []
    rng = np.random.default_rng(seed)
    n = 44
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    jit = 1 + rng.uniform(-0.12, 0.12, n)
    cx, cy = CH_C
    rx = CH_RX * (0.55 + 0.45 * k)
    ry = CH_RY * k
    P = np.stack([cx + rx * np.cos(a) * jit, cy + ry * np.sin(a) * jit], 1)
    P[:, 1] = np.where(np.sin(a) < 0, cy + (P[:, 1] - cy) * 0.75, P[:, 1])
    out = [('f', P, 1.0, L), ('k', P, 0.86, L), ('w', P, DARK, 0.7, L),
           ('s', np.vstack([P, P[:1]]), 2.2, 1.0, L + 1)]
    # the far wall: a band of earth just inside the upper rim
    top = P[np.sin(a) < 0]
    if len(top) > 2:
        top = top[np.argsort(top[:, 0])]
        out.append(('w', np.vstack([top, top[::-1] + (0, 16 * k)]), UMBERW, 0.6, L + 1))
    return out


def s013(TM):
    t_start = TM.ps(7) - 0.25

    def draw(S):
        sk = S.sk
        an = sets.set_meadow(sk, pre=True, **MEADOW)
        t_open = S.t(TM.w(7, 'The ground opens'))
        t_rise = S.t(TM.w(7, 'rises in his chariot'))
        t_hades = S.t(TM.w(7, 'Hades, lord of'))
        t_down = S.t(TM.w(7, 'carries her down'))
        t_end = S.t(TM.sent_end(7, 2))
        t_close = min(S.dur - 1.0, t_down + 1.45)
        # cracks run out from the opening as it opens
        sk.on(13)
        sk.at(t_open + 0.05)
        rng = np.random.default_rng(9)
        for side in (-1, 1):
            for j in range(3):
                x0_ = CH_C[0] + side * (CH_RX * 0.92)
                pts = [(x0_, CH_C[1] + rng.uniform(-10, 10))]
                for q in range(4):
                    pts.append((pts[-1][0] + side * rng.uniform(26, 52), pts[-1][1] + rng.uniform(-14, 18) + (j - 1) * 6))
                sk.add(np.array(pts), w=1.6, a=0.8, dur=0.25, adv=0.3)
        H_ = cast.hades('hold_her')
        P_ = cast.persephone('lifted')
        s = 0.78

        def kopen(u):
            o = min(1.0, max(0.0, (u - t_open) / 0.7))
            c = min(1.0, max(0.0, (u - t_close) / 0.7))
            return o * (1 - c)

        def lift(u):       # ground under the wheels, above the hole's middle (the far rim is ~56 px up)
            return env(u, [(t_hades + 0.2, -300.0), (t_rise + 0.7, 54.0), (t_down - 0.1, 58.0), (t_down + 1.6, -330.0)])

        def ang(u):
            return env(u, [(t_hades + 0.2, -0.24), (t_rise + 0.7, -0.04), (t_down - 0.1, 0.0), (t_down + 0.8, 0.34)])

        rng_s = np.random.default_rng(21)
        xs = np.linspace(CH_C[0] - CH_RX * 0.8, CH_C[0] + CH_RX * 0.8, 16)
        seam = np.stack([xs, CH_C[1] + rng_s.uniform(-5, 5, len(xs))], 1)

        def scar(u):       # where the earth closed: a jagged seam, fading in as the lips meet
            c = min(1.0, max(0.0, (u - t_close - 0.35) / 0.5))
            return [('s', seam, 2.0, 0.85 * c, 13)] if c > 0 else []

        def dyn(u):
            out = ch1_chasm_items(kopen(u)) + scar(u)
            h = lift(u)
            if h > -300 and kopen(u) > 0.3:
                x = CH_C[0] - 190 + 30 * min(1, max(0, (u - t_rise) / 4)) + 60 * min(1, max(0, (u - t_down) / 1.6))
                y = CH_C[1] + 6 - h
                its = cast.chariot_dyn(u, x, y, s, 1, 2, True, 30, 2.6, 'gallop', DARK, H_, P_)
                its = ch1_soft_items(ch1_rot(its, (x + 120 * s, y), ang(u)))
                out += ch1_clip(its, CH_C[1] + 4)
            return out
        c0 = CH_C[0]
        S.cam = ch1_cam([(0.0, (1.08, c0 - 50, 640)), (t_rise + 0.5, (1.14, c0 - 10, 610)), (t_down, (1.14, c0, 620)),
                         (t_down + 2.4, (1.22, c0 + 10, 720)), (S.dur, (1.24, c0 + 10, 730))])
        win = ch1_window()
        wind = an['dyn']['wind']
        ch1_with_window(S, win, lambda u: dyn(u) + wind(u, strength=0.7))
    return Shot(t_start, draw, name='013 the ground opens: the chariot', seed=113)


# =================================================================== 014 the mother searches; the earth turns cold
FIELDS = dict(variant='barren', x0=-300, width=2600, layer=0, book=True, seed=111)


def s014(TM):
    t_start = TM.w(7, 'Her mother searches') - 0.25

    def draw(S):
        sk = S.sk
        an = sets.set_fields(sk, t0=-0.3, dur=1.6, **FIELDS)
        ground = an['ground']
        t_cold = S.t(TM.w(7, 'lets the earth turn cold'))
        t_none = S.t(TM.w(7, 'Nothing grows'))
        bw, snow, wind = an['dyn']['barren_wash'], an['dyn']['snow'], an['dyn']['wind']
        v = 58.0

        def xd(u):
            return 240 + v * u

        def kc(u):
            return min(1.0, max(0.0, (u - t_cold + 0.3) / 2.5))

        def dyn(u):
            k = kc(u)
            out = bw(0.4 + 0.6 * k)
            if k > 0:
                out.append(('w', cards._rect(-400, 0, 2500, 1300), STONE, 0.22 * k, 7))
                out += snow(u, k * 0.85)
            x = xd(u)
            its = cast.dynfig(u, cast.demeter, x, ground(x) + 30, 1.08, f=1, pose='torches', walk=1.25, layer=20,
                              light=0.5)
            out += ch1_soft_items(its)
            out += wind(u, strength=0.5)
            return out
        S.cam = ch1_cam([(0.0, (1.3, 520, 700)), (t_cold - 1.0, (1.26, 640, 690)), (t_none, (1.04, 900, 600)),
                         (S.dur, (1.0, 930, 590))])
        win = ch1_window()
        ch1_with_window(S, win, dyn)
    return Shot(t_start, draw, name='014 the mother searches; the earth turns cold', seed=114)


# =================================================================== 015 Zeus points down
FL15 = 790


def s015(TM):
    t_start = TM.ps(8) - 0.25

    def draw(S):
        sk = S.sk
        sk.at(PRE)
        sk.on(0)
        with ch1_bookline():
            sets.sky(sk, -200, 2200, -200, 800, SKYW, 0.4)
            sets.cloud(sk, 420, 260, 1.0, a=0.6)
            sets.cloud(sk, 1560, 200, 0.8, a=0.6)
            sk.on(1)
            for cx in (560, 1360):
                sets.column(sk, cx, FL15, FL15 - 270, r=34, order='ionic', wa=0.3, w=2.4)
            sets.entablature(sk, 470, 1450, 270, h=70, triglyphs=False, wa=0.28)
            # the floor of Olympus: a two-stepped marble platform resting on the clouds; its top surface runs from
            # the column bases (back) to a front edge 24 px lower, so the near foot stands on it
            sk.on(2)
            top = np.array([(400, FL15 - 6), (1520, FL15 - 6), (1540, FL15 + 24), (380, FL15 + 24)])
            sk.occ(top)
            sk.wash(top, STONE, a=0.12, dur=0.5)
            sets.pen(sk, seg((380, FL15 + 24), (1540, FL15 + 24)), 2.4)
            for k, (xa, xb, ya, yb) in enumerate(((380, 1540, FL15 + 24, FL15 + 52), (330, 1590, FL15 + 52, FL15 + 82))):
                P = cards._rect(xa, ya, xb, yb)
                sk.occ(P)
                sets.pen(sk, cards._close(P), 2.4)
                sk.wash(P, STONE, a=0.22 + 0.08 * k, dur=0.5)
            for xx in np.arange(440, 1540, 150):
                sets.ln(sk, seg((xx, FL15 + 28), (xx + 4, FL15 + 48)), w=0.9, a=0.4)
            sets.cloud_bank(sk, -300, 2200, FL15 + 108, h=240, seed=4, under=0.12, rows=3, L0=4)
        sk.squeeze(0, PRE, -1.0)
        sk.on(20)
        sk.at(0.15)
        i0 = len(sk.items)
        zeus = cast.zeus('point_down', expr='stern')
        cast.put(sk, zeus, 900, FL15, 1.55, f=1)
        ch1_soft(sk, i0)
        # fix round 3: Zeus and his throne ink as one drawing in ~1 s (the kit's pens: throne and body contours, the
        # head joining as the shoulders arrive), never a head or scepter piece alone in the empty hall
        ch1_head_on_body(sk, i0, zeus, 0.45)
        ch1_ink_then_wash(sk, i0, 1.0)
        S.cam = ch1_cam([(0.0, (1.45, 900, 430)), (1.6, (1.45, 920, 440)), (S.dur, (1.4, 1080, 640))])
        win = ch1_window()
        ch1_with_window(S, win)
    return Shot(t_start, draw, name='015 Zeus orders: give the girl back', seed=115)


# =================================================================== 016 six seeds in the underworld
def s016(TM):
    t_start = TM.w(8, 'But in the underworld') - 0.25

    def draw(S):
        sk = S.sk
        i0 = len(sk.items)
        lamps = ch1_hall(sk, 0, 1920, floor=870, layer=0, t0=0.0, dur=1.3, lamps=(330, 1700), cols=(160, 1060, 1860))
        myth.predrawn(sk, i0)       # the storybook hall is printed on the page when we cut to it
        t_six = S.t(TM.w(8, 'six seeds of a'))
        t_dead = S.t(TM.w(8, 'whoever eats the food'))
        ch1_put(sk, cast.persephone('hold_fruit', expr='calm'), 700, 874, 1.3, f=1, layer=20, t=0.6)
        ch1_put(sk, cast.hades('enthroned', expr='calm'), 1440, 874, 1.3, f=-1, layer=40, t=1.3)
        sk.on(60)
        seeds = cards.seed_row(sk, 880, 430, n=6, gap=82, s=0.72, t0=t_six - 0.1, dur=2.0, ticks=True, seed=6)

        def dyn(u):
            k = min(1.0, max(0.0, (u - t_dead) / 3.0))
            out = ch1_flames(lamps, u, layer=60, t_on=1.6)
            if k > 0:
                out.append(('w', cards._rect(-200, 0, 2200, 1300), DARK, 0.3 * k, 10))
            return out
        S.cam = ch1_cam([(0.0, (1.0, 1060, 560)), (t_dead, (1.04, 1040, 560)), (S.dur, (1.2, 960, 590))])
        win = ch1_window()
        ch1_with_window(S, win, dyn)
    return Shot(t_start, draw, name='016 six seeds in the underworld', seed=116)


# =================================================================== 017 six seeds, six months
def s017(TM):
    t_start = TM.ps(9) - 0.25

    def draw(S):
        sk = S.sk
        t_six = S.t(TM.w(9, 'Six seeds'))
        t_mon = S.t(TM.w(9, 'six months'))
        i0 = len(sk.items)
        cards.versions_wheel(sk, 'halves', t0=0.2, dur=3.0, cx=960, cy=505, r=250, card=False, labels=True,
                             caption_='The familiar version: 6 seeds = 6 months', seeds=6)
        # the wheel (rim, ticks, the dividing line, the lower half's wash) is up at the cut; the six seeds are laid on
        # 'Six seeds', the halves named on 'six months'
        its = sk.items
        iw = next(i for i in range(i0, len(its)) if its[i][0] == 'w')
        iq = next(i for i in range(iw, len(its)) if its[i][0] == 'q')
        it_ = next(i for i in range(iq, len(its)) if its[i][0] == 't')
        ch0_retime(sk, i0, iw, -0.35, 0.3)
        ch0_retime(sk, iw, iq, 0.0, 0.6)
        ch0_retime(sk, iq, it_, max(0.2, t_six - 0.05), max(1.2, t_six + 1.1))
        ch0_retime(sk, it_, it_ + 2, max(1.4, t_mon + 0.05), max(2.0, t_mon + 0.7))
        ic = it_ + 2                                    # the caption: under the wheel once the seeds are laid
        its[ic] = its[ic][:-2] + (min(t_mon - 0.6, t_six + 1.3), 0.6)
        S.cam = drift(1.0, (960, 540), 1.08, (960, 528), S.dur)
        win = ch1_window()
        ch1_with_window(S, win)
    return Shot(t_start, draw, name='017 six seeds, six months', seed=117)


# =================================================================== 018 the split page: winter below, spring above
def s018(TM):
    t_start = TM.w(9, 'For half of every year') - 0.25

    def draw(S):
        sk = S.sk
        t_q = S.t(TM.w(9, 'she reigns below'))
        t_w = S.t(TM.w(9, 'the world has winter'))
        t_r = S.t(TM.w(9, 'When she returns'))
        t_m = S.t(TM.w(9, 'her mother rejoices'))
        t_s = S.t(TM.w(9, 'the world has spring'))
        FL, SUR = 820, 300
        # --- the divider between the two halves of the page
        sk.on(80)
        sk.at(-0.3)
        sk.add(seg((960, -100), (960, 1200)), w=2.0, a=0.85, dur=0.5)
        sk.add(seg((972, -100), (972, 1200)), w=1.1, a=0.6, dur=0.5)
        # --- left: winter on the surface, the hall below with the queen on her throne
        sk.on(0)
        sk.at(-0.2)
        with ch1_bookline():
            sets.pen(sk, seg((-200, SUR), (960, SUR)), 2.6)
            sk.wash(cards._rect(-200, -200, 960, SUR), STONE, a=0.32, dur=1.0)
            sets.ln(sk, smooth((240, SUR), (246, SUR - 90), (232, SUR - 170)), w=2.4)
            for a_, b_ in (((244, SUR - 90), (300, SUR - 150)), ((238, SUR - 130), (190, SUR - 190)),
                           ((236, SUR - 160), (260, SUR - 220))):
                sets.ln(sk, quad(a_, ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2 - 6), b_), w=1.6)
            for x in np.arange(-150, 950, 90):
                sets.flick(sk, arc(x, SUR + 2, 30, 6, 190, 350, 8), w=1.0, a=0.5)
        lamps = ch1_hall(sk, -200, 958, floor=FL, layer=1, t0=-0.2, dur=1.2, lamps=(150, 850), cols=(-60, 720), pad=0, top=SUR + 14)
        sk.on(1)
        sk.at(0.0)
        sk.wash(cards._rect(-200, SUR, 958, 1300), DARK, a=0.25, dur=1.0)
        # the page is printed when we turn to it (the hall was seen in 016): only the queen inks, on her words
        myth.predrawn(sk, 0)
        ch1_put(sk, cast.persephone('enthroned', crown=True, expr='calm'), 470, FL + 4, 1.18, f=1, layer=20,
                t=min(0.3, t_q - 0.2))
        # --- right: spring, the mother and daughter together
        sk.on(0)
        sk.at(t_r - 0.6)
        i0 = len(sk.items)
        with ch1_bookline():
            sk.wash(cards._rect(972, -200, 2200, FL), SKYW, a=0.35, dur=1.0)
            sets.ridge(sk, [(972, 560), (1300, 500), (1650, 540), (2100, 480)], OLIVE, 0.28, w=3.0, base=FL, shade=0.3)
            sets.pen(sk, seg((972, FL), (2200, FL)), 2.6)
            sk.on(2)
            sun = ell(1700, 250, 54, 54, 0, 10)
            sets.pen(sk, sun, 2.2)
            for j in range(14):
                aa = j * 2 * math.pi / 14
                sets.flick(sk, seg((1700 + 72 * math.cos(aa), 250 + 72 * math.sin(aa)),
                                   (1700 + 98 * math.cos(aa), 250 + 98 * math.sin(aa))), w=1.4, a=0.7)
            sk.wash(ellpoly(1700, 250, 54, 54, 24), OCHRE, a=0.5, dur=0.8)
            sk.on(3)
            sets.olive(sk, 1840, FL + 4, h=330, f=-1, wa=0.4)
        cards._fit(sk, i0, t_r - 0.6, 2.0)
        sk.on(30)
        sk.at(t_m - 0.1)
        i0 = len(sk.items)
        cast.embrace_pair(sk, 1400, FL + 4, s=1.22, layer=30)
        ch1_soft(sk, i0)
        ch1_ink_then_wash(sk, i0, 1.8)
        sk.on(70)
        sk.at(t_s - 0.1)
        i0 = len(sk.items)
        rng = np.random.default_rng(8)
        with ch1_bookline():
            for k in range(18):
                fx = 1000 + k * 52 + rng.uniform(-14, 14)
                if 1260 < fx < 1540:
                    continue
                sets.flower(sk, ['rose', 'crocus', 'iris', 'violet', 'poppy', 'daisy'][k % 6], fx,
                            FL + 30 + rng.uniform(0, 70), s=1.05, a=0.9)
        cards._fit(sk, i0, t_s - 0.1, 1.6)

        def dyn(u):
            out = ch1_flames(lamps, u, layer=60, t_on=1.6)
            k = min(1.0, max(0.0, (u - t_w) / 1.0))
            if k > 0:
                rng2 = np.random.default_rng(12)
                for i in range(int(40 * k)):
                    x = rng2.uniform(-150, 950)
                    y = -150 + (rng2.uniform(0, SUR + 150) + u * rng2.uniform(25, 45)) % (SUR + 150)
                    r_ = rng2.uniform(1.6, 3.0)
                    out.append(('s', seg((x - r_, y), (x + r_, y), 3), 1.1, 0.7, 75))
                    out.append(('s', seg((x, y - r_), (x, y + r_), 3), 1.1, 0.7, 75))
            return out
        S.cam = ch1_cam([(0.0, (1.15, 590, 470)), (t_r - 0.4, (1.15, 610, 480)), (t_r + 2.2, (1.15, 1330, 530)),
                         (S.dur, (1.18, 1350, 550))])
        win = ch1_window()
        ch1_with_window(S, win, dyn)
    return Shot(t_start, draw, name='018 the split page: winter below, spring above', seed=118)


# =================================================================== 019 a page turns: the gentle king
def ch1_page_turn(t0, d=1.4, L=280):
    """a blank page turning over to the left across the picture area (screen items)"""
    x0, y0, x1, y1 = HOLE

    def f(u):
        k = (u - t0) / d
        if k >= 1.0:
            return []
        k = max(0.0, k)
        e = x1 - (x1 - x0 + 40) * (k * k * (3 - 2 * k))
        if e <= x0:
            return []
        bend = 60 * math.sin(math.pi * min(1, k * 1.2))
        edge = np.array([(e, y0 - 20), (e - bend * 0.5, (y0 + y1) / 2), (e - bend * 0.2, y1 + 20)])
        E = smooth(*edge)
        P = np.vstack([[(x0 - 20, y0 - 20)], E, [(x0 - 20, y1 + 20)]])
        out = [('f', P, 1.0, L), ('w', P, LINEN, 0.25, L), ('s', E, 2.0, 0.9, L + 1)]
        sh = np.vstack([E, E[::-1] + (40, 0)])
        out.append(('w', sh, UMBERW, 0.25, L))
        return out
    return f


def s019(TM):
    t_start = TM.ps(10) - 0.25

    def draw(S):
        sk = S.sk
        lamps = ch1_hall(sk, 0, 1920, floor=870, layer=0, t0=PRE, dur=1.0, lamps=(290, 1630), cols=(420, 1040),
                         dark=0.26)
        t_h = S.t(TM.w(10, 'Hades is a lonely'))
        t_p = S.t(TM.w(10, 'and Persephone is no'))
        ch1_put(sk, cast.hades('seated_soft'), 1380, 874, 1.32, f=-1, layer=40, t=PRE)
        turn = ch1_page_turn(-0.25, 1.0)
        x_stop = 900
        t_go = max(3.5, t_h + 1.2)
        t_arr = max(t_go + 2.5, t_p + 1.0)

        def xp(u):
            return env(u, [(t_go, 80.0), (t_arr, x_stop)])

        def dyn(u):
            out = ch1_flames(lamps, u, layer=60, t_on=0.0)
            if u >= t_go:
                if u < t_arr:
                    its = cast.dynfig(u, cast.persephone, xp(u), 874, 1.32, f=1, pose='walk', walk=1.2, layer=20)
                else:
                    its = cast.dynfig(u, cast.persephone, x_stop, 874, 1.32, f=1, pose='offer', expr='calm', layer=20)
                out += ch1_soft_items(its)
            return out
        S.cam = ch1_cam([(0.0, (1.0, 960, 540)), (3.0, (1.0, 960, 540)), (t_h + 0.5, (1.28, 1300, 640)),
                         (t_p - 0.6, (1.3, 1310, 650)), (t_p + 1.6, (1.1, 1120, 590)), (S.dur, (1.12, 1130, 590))])

        def dyn_all(u):
            cam = S.cam(u)
            return dyn(u) + ch1_scr(turn(u), cam)
        win = ch1_window()
        ch1_with_window(S, win, dyn_all)
    return Shot(t_start, draw, name='019 a page turns: the gentle king', seed=119)


# =================================================================== 020 her own hand lifts the fruit
def s020(TM):
    t_start = TM.w(10, 'She chooses him') - 0.25

    def draw(S):
        sk = S.sk
        sk.at(PRE)
        sk.on(0)
        sk.wash(cards._rect(-200, -200, 2200, 1300), DARK, a=0.22, dur=0.5)
        for k, (rx, ry) in enumerate(((620, 420), (480, 330))):
            sk.wash(ellpoly(860, 520, rx, ry, 40), OCHRE, a=0.12, dur=0.5)
        sk.on(20)
        B = cast.bust('persephone', expr='calm', angle='three_quarter')
        i0 = len(sk.items)
        cast.put(sk, B, 760, 1060, 1.08, f=1)
        ch1_soft(sk, i0, 0.85)
        # fix round 3: her own arm lifts the fruit. Her far shoulder and upper arm (in the chiton sleeve, pinned like
        # the other) hang down her side to the elbow, inside the picture; the forearm and hand turn up about that elbow, from hanging
        # down to the fruit at her lips, so the hand plainly joins her arm (it rose alone from the frame edge before).
        # The hand is life-size to her face now (it was nearly twice that).
        EL = np.array([962.0, 926.0])
        HS, HL = 0.56, 330.0

        def wpt(p):      # a point placed by eye on the final framing (zoom 1.34 at 850, 640) -> world
            return ((p[0] - 960.0) / 1.34 + 850.0, (p[1] - 540.0) / 1.34 + 640.0)
        sk.on(50)
        outer = smooth(*[wpt(p) for p in ((1036, 746), (1078, 752), (1114, 780), (1136, 832), (1150, 900), (1162, 990))])
        inner = smooth(*[wpt(p) for p in ((1044, 800), (1050, 880), (1054, 990))])
        sleeve = np.vstack([outer, inner[::-1], [wpt((1036, 760))]])
        i_ua = len(sk.items)
        sk.occ(sleeve, dur=0.01)
        sk.wash(sleeve, (232, 204, 164), a=0.5, dur=0.01)
        sk.add(outer, w=3.0, dur=0.01)
        for p in ((1060, 758), (1090, 766), (1116, 790)):         # the sleeve's pins, as on her other shoulder
            q = wpt(p)
            sk.add(ell(q[0], q[1] + 4, 3.4, 3.4), w=1.6, dur=0.01)
        for k in range(3):                                         # folds hanging from the pins
            sk.add(smooth(wpt((1066 + 26 * k, 772 + 8 * k)), wpt((1072 + 22 * k, 850)), wpt((1076 + 18 * k, 930))),
                   w=1.2, a=0.45, dur=0.01)
        ch1_soft(sk, i_ua, 0.85)
        sk.items[i_ua:] = [it[:-2] + (PRE, 0.01) for it in sk.items[i_ua:]]
        hs = Sketch(5)
        hs.at(PRE)
        # built pointing straight up with its forearm's end at the origin (the elbow): turned about it each frame
        fa = 0.75 * HL * HS
        cast.big_hand(hs, 0, -fa, s=HS, pose='cup', ang=-math.pi / 2, f=1, flip=-1, fruit=True, sleeve='chiton',
                      layer=60, L=HL)
        hand = ch1_soft_items(at_time(hs.items, 0.0), 0.85)
        t_eat = S.t(TM.w(10, 'She eats the seeds'))
        a_lips = -1.95

        def ang(u):
            # from hanging at her side, up across the front of her body to her lips (no swing out to the side)
            return env(u, [(0.0, 1.72), (0.4, 1.72), (t_eat + 0.2, a_lips + 2 * math.pi), (S.dur, a_lips + 2 * math.pi - 0.03)])

        def dyn(u):
            its = ch1_rot(hand, (0.0, 0.0), ang(u) + math.pi / 2)
            return [(it[0], it[1] + EL) + tuple(it[2:]) if it[0] != 't' else it for it in its]
        S.cam = ch1_cam([(0.0, (1.22, 900, 720)), (t_eat - 0.4, (1.24, 880, 690)), (S.dur, (1.34, 850, 640))])
        win = ch1_window()
        ch1_with_window(S, win, dyn)
    return Shot(t_start, draw, name='020 her own hand lifts the fruit', seed=120)


# =================================================================== the closing picture book (021, 022)
BK = (600, 730, 0.95)          # x (gutter), y (centre), s


def ch1_book(seed=3):
    """a picture book on the desk that can close: f(k) -> items (k = 0 open .. 1 closed, the right half swinging
    over onto the left). Its two pages carry small storybook pictures."""
    x, y, s = BK
    Wp, Hp = 330 * s, 440 * s
    y0, y1 = y - Hp / 2, y + Hp / 2
    # page pictures (static, drawn once, page-local)
    pics = {}
    for side, who in ((-1, 'girl'), (1, 'king')):
        sk = Sketch(seed + side)
        sk.at(PRE)
        fx0, fx1 = (x - Wp + 30 * s, x - 42 * s) if side == -1 else (x + 42 * s, x + Wp - 30 * s)
        fy0, fy1 = y0 + 34 * s, y1 - 30 * s
        sk.on(4)
        sk.add(cards._rrect(fx0, fy0, fx1, fy1, 16 * s), w=1.5, a=0.8, wob=0.3)
        gy = fy1 - 34
        sk.add(seg((fx0 + 14, gy), (fx1 - 14, gy)), w=1.2, a=0.7, wob=0.3)
        sk.on(6)
        if who == 'girl':
            cast.put(sk, cast.persephone('hold_fruit', expr='calm'), (fx0 + fx1) / 2 - 10, gy, 0.62, f=1)
        else:
            cast.put(sk, cast.hades('seated_soft'), (fx0 + fx1) / 2 + 20, gy, 0.6, f=-1)
        pics[side] = ch1_soft_items(at_time(sk.items, 0.0), 0.7)
    rng = np.random.default_rng(seed)
    # the closed cover's ornament (cover-local: drawn on the left half)
    cs = Sketch(seed + 9)
    cs.at(PRE)
    cs.on(12)
    cx0, cx1 = x - Wp - 10 * s, x + 2
    m = 30 * s
    cs.add(cards._close(cards._rect(cx0 + m, y0 + m, cx1 - m, y1 - m)), w=1.5)
    cs.add(cards._close(cards._rect(cx0 + m + 7, y0 + m + 7, cx1 - m - 7, y1 - m - 7)), w=1.0, a=0.8)
    cs.add(ell((cx0 + cx1) / 2, y - 20 * s, (cx1 - cx0) * 0.28, Hp * 0.2, -90, 8), w=1.6)
    cs.occ(ellpoly((cx0 + cx1) / 2, y - 20 * s, (cx1 - cx0) * 0.28 - 6, Hp * 0.2 - 6, 40))
    cs.wash(ellpoly((cx0 + cx1) / 2, y - 20 * s, (cx1 - cx0) * 0.28 - 6, Hp * 0.2 - 6, 40), CREAMW, a=0.5)
    cards._text(cs, 'Persephone', (cx0 + cx1) / 2, y - 20 * s, size=38, font='serif_i', dur=0.2)
    cover_orn = at_time(cs.items, 0.0)

    def squash(items, k_w):
        """map page-right items onto a right half compressed to k_w (1 = flat open, 0 = upright)"""
        out = []
        for it in items:
            if it[0] == 't':
                continue
            P = it[1].copy()
            P[:, 0] = x + (P[:, 0] - x) * k_w
            P[:, 1] = P[:, 1] - (1 - k_w) * 18 * (P[:, 0] - x) / max(1, Wp)
            out.append((it[0], P) + tuple(it[2:]))
        return out

    def flip_left(items, k_w):
        """cover-local items (left half) shown at width k_w (0..1) of the swinging board landing on the left"""
        out = []
        for it in items:
            if it[0] == 't':
                pay = dict(it[1])
                if k_w < 0.85:
                    continue
                pay['x'] = x + (pay['x'] - x) * k_w
                out.append(('t', pay, it[2], it[3], it[4]))
                continue
            P = it[1].copy()
            P[:, 0] = x + (P[:, 0] - x) * k_w
            P[:, 1] = P[:, 1] - (1 - k_w) * 18 * (x - P[:, 0]) / max(1, Wp)
            out.append((it[0], P) + tuple(it[2:]))
        return out

    def page(side):
        xo = x + side * Wp
        return np.array([(x, y0 + 6), (xo, y0), (xo, y1), (x, y1 + 8)])

    def f(k):
        k = min(1.0, max(0.0, k))
        th = math.pi * (k * k * (3 - 2 * k))
        c = math.cos(th)
        out = []
        L = 0
        # shadow and the left board + left page (always there)
        out.append(('w', ellpoly(x - (Wp * 0.5 * k) + 14, y1 + 16, Wp * (1.05 - 0.5 * k), 22 * s, 30), UMBERW, 0.2, L))
        lb = cards._rect(x - Wp - 12 * s, y0 - 6 * s, x, y1 + 18 * s)
        out += [('f', lb, 1.0, L), ('w', lb, WINE, 0.45, L), ('s', cards._close(lb), 2.2, 1.0, L)]
        lp = page(-1)
        out += [('f', lp, 1.0, L + 1), ('s', cards._close(lp), 2.0, 1.0, L + 1)]
        out += [(it[0], it[1]) + tuple(it[2:]) for it in pics[-1]]
        out.append(('w', np.array([(x, y0 + 6), (x - 34 * s, y0 + 4), (x - 34 * s, y1 + 6), (x, y1 + 8)]), UMBERW, 0.14,
                    L + 1))
        if c > 0.02:        # the right half, still on the right, tilting up
            rb = np.array([(x, y0 - 6 * s), (x + (Wp + 12 * s) * c, y0 - 6 * s - (1 - c) * 18),
                           (x + (Wp + 12 * s) * c, y1 + 18 * s - (1 - c) * 18), (x, y1 + 18 * s)])
            out += [('f', rb, 1.0, 20), ('w', rb, WINE, 0.45, 20), ('s', cards._close(rb), 2.2, 1.0, 20)]
            rp = page(1)
            rp[:, 0] = x + (rp[:, 0] - x) * c
            rp[1:3, 1] -= (1 - c) * 18
            out += [('f', rp, 1.0, 21), ('s', cards._close(rp), 2.0, 1.0, 21)]
            out += squash([(i[0], i[1]) + tuple(i[2:-1]) + (i[-1] + 18,) for i in pics[1]], c)
            out.append(('s', seg((x, y0 + 6), (x, y1 + 8)), 1.8, 1.0, 33))
        elif c < -0.02:     # the right board's outside, coming down over the left half
            w_ = -c
            cb = np.array([(x, y0 - 6 * s), (x - (Wp + 12 * s) * w_, y0 - 6 * s - (1 - w_) * 18),
                           (x - (Wp + 12 * s) * w_, y1 + 18 * s - (1 - w_) * 18), (x, y1 + 18 * s)])
            out += [('f', cb, 1.0, 40), ('w', cb, WINE, 0.55, 40), ('s', cards._close(cb), 2.4, 1.0, 40)]
            out += flip_left([(i[0], i[1]) + tuple(i[2:-1]) + (i[-1] + 30,) for i in cover_orn], w_)
            if w_ > 0.6:        # the page block's edge along the fore-edge
                for j in range(1, 4):
                    xx = x - (Wp + 12 * s) * w_ - j * 2.4
                    out.append(('s', seg((xx, y0 - 2 + j * 2), (xx, y1 + 18 * s + j * 2.4)), 0.9, 0.55, 41))
        else:
            out.append(('s', seg((x, y0 - 20), (x, y1 + 20)), 2.4, 1.0, 41))
        return out
    return f


# =================================================================== 021 the books pile up; later, later, later; the book closes
def ch1_tag(sk, x, y, txt, t_tag, t_txt):
    """an ink tag hung blank at t_tag, lettered (and marked 'later') at t_txt"""
    i0 = len(sk.items)
    cards.ink_tag(sk, x, y, txt, note='later', t0=t_tag, dur=1.0)
    k = 0
    for i in range(i0, len(sk.items)):
        it = sk.items[i]
        if it[0] == 't':
            pay = dict(it[1])
            if pay.get('font') == 'hand':           # the 'later' note in the film's italic serif, not the casual hand
                pay['font'] = 'serif_i'
                pay['size'] = max(pay['size'], 38)
            sk.items[i] = (it[0], pay) + tuple(it[2:-2]) + (t_txt + 0.7 * k, 0.6 if k == 0 else 0.4)
            k += 1
    # the note's pointer stroke is the last stroke: draw it with the note
    for i in range(len(sk.items) - 1, i0, -1):
        if sk.items[i][0] == 's':
            sk.items[i] = sk.items[i][:-2] + (t_txt + 0.6, 0.2)
            break


def s021(TM):
    t_start = TM.ps(11) - 0.25

    def draw(S):
        sk = S.sk
        t_ret = S.t(TM.w(11, 'myths have always'))
        t_but = S.t(TM.w(11, 'But almost every'))
        t1 = S.t(TM.w(11, 'the six seeds'))
        t2 = S.t(TM.w(11, 'the half year'))
        t3 = S.t(TM.w(11, 'the willing bride'))
        t_close = min(S.t(TM.pe(11)) + 0.05, S.dur - 1.5)
        sk.on(30)
        cards.book_stack(sk, 1400, 950, n=7, s=1.0, t0=0.3, dur=max(3.0, t_ret + 1.0), seed=7)
        sk.on(50)
        X = 1000
        ch1_tag(sk, X, 250, 'six seeds', t_but + 0.6, t1)
        ch1_tag(sk, X, 365, 'half the year', t_but + 1.3, t2)
        ch1_tag(sk, X, 480, 'the willing bride', t_but + 2.0, t3)
        book = ch1_book()
        S.dyn = lambda u: book((u - t_close) / 1.0)
        S.cam = ch1_cam([(0.0, (1.0, 980, 620)), (1.0, (1.0, 990, 620)), (t_but + 0.3, (1.22, 1290, 680)),
                         (t_but + 2.6, (1.04, 990, 580)), (min(t3 + 1.0, t_close - 0.8), (1.0, 970, 585)), (t_close - 0.1, (1.0, 960, 590)),
                         (t_close + 1.1, (1.1, 700, 650)), (S.dur, (1.11, 695, 652))])
    return Shot(t_start, draw, name='021 the desk: books pile up; later, later, later; the picture book closes', seed=121)


def shots(TM):
    return [card(TM), s011(TM), s012(TM), s013(TM), s014(TM), s015(TM), s016(TM), s017(TM), s018(TM), s019(TM),
            s020(TM), s021(TM)]
