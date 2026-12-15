"""Myths in Ink, film 1 (Persephone and Hades): CHAPTER V 'Seven Seeds, Three Seeds, Six' (parts p47-p56).

The mid-film pause where the versions split: Ovid (timeline, bust, two rolls), the meadow moved to Sicily, the cause
changed (the family tree's 'gave' struck; Venus, Cupid and the arrow on the vase frieze; the quote strip from Met. 5.395),
the garden and the seven seeds, Ascalaphus made an owl, Jupiter's halves, THE COUNT (the versions table, seeds counted
out row by row on the words), Hawthorne's 1853 book and its tidy six, the one seed and the third of every year,
Claudian and Hawthorne softening Hades, dread Persephone enthroned, and the picture book once more.
While myth.CHAPTERS opens Chapter VI at p58, this module also covers p57 (two shots, the same as ch6.py's own p57 pair,
which ch6 draws instead once the card moves to p57).

Helpers made here (the kit lacked them), all prefixed ch5_:
  ch5_screen(items, cam)        screen-fixed overlay items (a quote strip or caption that stays put while the camera moves)
  ch5_overlay(ov, cam_fn)       S.dyn piece that shows a Sketch of overlay items fixed to the screen
  ch5_tl_base / ch5_tl_tick / ch5_tl_lines   the timeline with our own marker lettering timed word by word
                                (the kit's 'claudian' marker carries the poem's title, which the narration never says)
  ch5_frieze_dis(...)           Dis standing in black figure, with a sceptre (the frieze kit has him only in a chariot)
  ch5_arrow_items(...)          Cupid's arrow as dynamic items (flying, then lodged)
  ch5_wheel_ring / ch5_wheel_dyn   the year wheel whose dark part can sweep from a third to a half and turn
  ch5_count_table(...)          the versions table timed to the narration, seeds counted out one by one in red,
                                the 'six' row in ghost outline with its source cell left blank
"""
import math
import numpy as np
import ink2
import cards as C
import sets as St
import cast
import myth
from myth import Shot, env, drift
from ink2 import Sketch, seg, poly, arc, ell, ellpoly, smooth, quad, rot, at_time, W, H
from pal import OCHRE, GOLDW, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, LINEN, WINE, CREAMW

PRE = -60.0          # 'already drawn' time for places we return to


# =================================================================== small tools
def _fit(sk, i0, t0, t1):
    """retime items i0.. (wherever they were drawn) so they run exactly from t0 to t1"""
    _shift(sk, i0, len(sk.items), t0, max(0.05, t1 - t0))
    sk.t = t1


def _shift(sk, i0, i1, t0, dur):
    """retime items i0..i1 (a slice) to run from t0 over dur"""
    S = sk.items[i0:i1]
    if not S:
        return
    a = min(it[-2] for it in S)
    b = max(it[-2] + it[-1] for it in S)
    k = dur / max(1e-6, b - a)
    # start times follow the new span; a stretched item keeps its own (short) duration, so fills never linger
    # half-transparent
    sk.items[i0:i1] = [it[:-2] + (t0 + (it[-2] - a) * k, it[-1] * min(1.0, k)) for it in S]


def _cam(keys):
    def f(u):
        return env(u, keys)
    return f


def _dyns(*fns):
    fns = [f for f in fns if f is not None]

    def f(u):
        res = []
        for g in fns:
            res += list(g(u))
        return res
    return f


def ch5_screen(items, cam, a=1.0):
    """dynamic items designed for the frame at cam (1, 960, 540) -> world items that land on the same screen spot
    under camera cam (strokes and lettering scaled by 1/zoom)."""
    z, cx, cy = cam

    def T(P):
        return (np.asarray(P, float) - (W / 2, H / 2)) / z + (cx, cy)
    res = []
    for it in items:
        k = it[0]
        if k in ('s', 'r'):
            res.append((k, T(it[1]), it[2] / z, it[3] * a, it[4]))
        elif k in ('k', 'q', 'f'):
            res.append((k, T(it[1]), it[2] * a, it[3]))
        elif k == 'w':
            res.append(('w', T(it[1]), it[2], it[3] * a, it[4]))
        elif k == 't':
            p = dict(it[1])
            x, y = T([(p['x'], p['y'])])[0]
            p['x'], p['y'] = float(x), float(y)
            # a whole-number size (ink2 measures the lettering's box at int(size): a fractional size would clip it)
            p['size'] = float(math.ceil(p['size'] / z))
            p['track'] = p.get('track', 0) / z
            res.append(('t', p, it[2] * a, it[3], it[4]))
    return res


# =================================================================== the text safe area
SAFE = (96.0, 54.0, 1824.0, 1026.0)       # 5% of the frame: every letter stays inside, the whole shot


def ch5_text_boxes(items, upto=None):
    """(t0, box) of each piece of static lettering in a built item list (box at scene scale)"""
    out = []
    for it in items:
        if it[0] == 't' and it[2] > 0.05:
            out.append((it[-2], ink2.text_box(it[1])))
    return out


def ch5_union(boxes):
    if not boxes:
        return None
    b = np.array(boxes, float)
    return (b[:, 0].min(), b[:, 1].min(), b[:, 2].max(), b[:, 3].max())


def ch5_clamp(cam, box, pad=10.0, zmin=0.5):
    """the camera nearest `cam` that keeps `box` (scene coords) inside the safe area: zoom out first if it can't fit,
    then slide the centre"""
    z, cx, cy = cam
    if box is None:
        return cam
    x0, y0, x1, y1 = box
    hw, hh = (SAFE[2] - SAFE[0]) / 2 - pad, (SAFE[3] - SAFE[1]) / 2 - pad
    z = max(zmin, min(z, 2 * hw / max(1.0, x1 - x0), 2 * hh / max(1.0, y1 - y0)))
    sx, sy = (SAFE[0] + SAFE[2]) / 2 - W / 2, (SAFE[1] + SAFE[3]) / 2 - H / 2   # safe-area centre offset (0, 0)
    lo_x, hi_x = x1 - (hw - sx) / z, x0 + (hw + sx) / z
    lo_y, hi_y = y1 - (hh - sy) / z, y0 + (hh + sy) / z
    cx = min(max(cx, lo_x), hi_x) if lo_x <= hi_x else (lo_x + hi_x) / 2
    cy = min(max(cy, lo_y), hi_y) if lo_y <= hi_y else (lo_y + hi_y) / 2
    return (z, cx, cy)


def ch5_safe_cam(cam, items, dur, look=1.0, smooth=0.45, pad=10.0, extra=None, zmin=0.5):
    """wrap a camera (tuple or u -> (z, cx, cy)) so all static lettering already inked (or due within `look` s)
    stays inside the safe area; corrections are eased (smoothed over +-smooth s), never jumps.
    extra: more (t0, box) pairs to keep in view (e.g. a figure's head)."""
    cf = cam if callable(cam) else (lambda u: cam)
    tb = ch5_text_boxes(items) + list(extra or [])
    tb.sort(key=lambda p: p[0])
    us = np.arange(-0.5, dur + 0.55, 0.05)
    D = np.zeros((len(us), 3))
    for i, u in enumerate(us):
        bx = ch5_union([b for t0, b in tb if t0 <= u + look])
        c0 = np.array(cf(max(0.0, u)), float)
        D[i] = np.array(ch5_clamp(tuple(c0), bx, pad, zmin)) - c0
    n = max(1, int(smooth / 0.05))
    if n > 1:
        k = np.ones(2 * n + 1) / (2 * n + 1)
        Dp = np.pad(D, ((n, n), (0, 0)), mode='edge')
        Ds = np.stack([np.convolve(Dp[:, j], k, mode='valid') for j in range(3)], 1)
        # keep the full correction wherever the raw one is larger (a moving average can undershoot a step)
        D = np.where(np.abs(D) > np.abs(Ds), D, Ds)
        Dp = np.pad(D, ((n, n), (0, 0)), mode='edge')
        D = np.stack([np.convolve(Dp[:, j], k, mode='valid') for j in range(3)], 1)

    t0s = [t0 for t0, b in tb]
    boxes = [b for t0, b in tb]
    cache = {}

    def box_now(u):
        k = int(np.searchsorted(t0s, u, side='right'))
        if k not in cache:
            cache[k] = ch5_union(boxes[:k])
        return cache[k]

    def g(u):
        c0 = cf(u)
        d = [float(np.interp(u, us, D[:, j])) for j in range(3)]
        return (c0[0] + d[0], c0[1] + d[1], c0[2] + d[2])

    # the last correction where smoothing fell short: worked out per 1/48 s and eased in ahead of the moment it is
    # needed (and out after), at most RATE per step, so a new word never shoves the frame in a single frame
    ug = np.arange(-0.5, dur + 0.55, 1 / 48)
    G = np.array([g(u) for u in ug])
    R = np.array([np.array(ch5_clamp(tuple(c), box_now(u), pad * 0.5, zmin)) - c for u, c in zip(ug, G)])
    rate = np.array([0.0015, 1.2, 1.2])
    Sx = R.copy()
    for i in range(len(ug) - 2, -1, -1):
        cand = Sx[i + 1] - np.sign(Sx[i + 1]) * np.minimum(rate, np.abs(Sx[i + 1]))
        Sx[i] = np.where(np.abs(R[i]) >= np.abs(cand), R[i], cand)
    for i in range(1, len(ug)):
        cand = Sx[i - 1] - np.sign(Sx[i - 1]) * np.minimum(rate, np.abs(Sx[i - 1]))
        Sx[i] = np.where(np.abs(Sx[i]) >= np.abs(cand), Sx[i], cand)
    F = G + Sx

    def f(u):
        c = tuple(float(np.interp(u, ug, F[:, j])) for j in range(3))
        return ch5_clamp(c, box_now(u), pad * 0.25, zmin)    # only a sliver can be left for this
    return f


def ch5_overlay(ov, cam_fn, fade=None):
    """S.dyn piece: the overlay Sketch ov (lettered at shot time, screen layout) kept fixed on screen.
    fade: (t_out, d) to fade it away."""
    def f(u):
        its = at_time(ov.items, u)
        if not its:
            return []
        a = 1.0
        if fade is not None:
            a = 1.0 - min(1.0, max(0.0, (u - fade[0]) / fade[1]))
            if a <= 0.01:
                return []
        cam = cam_fn(u) if callable(cam_fn) else cam_fn
        return ch5_screen(its, cam, a)
    return f


# =================================================================== the timeline
XH = (C.TL_X(-650) + C.TL_X(-550)) / 2      # the Hymn's bar centre
XO = C.TL_X(8)                              # Ovid
XC = C.TL_X(400)                            # Claudian
XW = C.TL_X(1853)                           # Hawthorne
TY = C.TL_Y


def ch5_tl_tick(sk, x, t, y=TY):
    sk.at(t)
    sk.add(seg((x, y - 16), (x, y + 16)), w=2.6, dur=0.15)
    sk.inkfill(ellpoly(x, y, 6, 6, 14), dur=0.2)


def ch5_tl_lines(sk, x, lines, times, y=TY, leader_t=None):
    """lettering stacked above a marker (first line = name, larger), each line inked at its own time"""
    y1 = y - 70
    sk.at(times[0] if leader_t is None else leader_t)
    sk.add(seg((x, y - 20), (x, y1)), w=1.4, a=0.8, dur=0.2)
    n = len(lines)
    ys = [y1 - 38 - 54 * (n - 1 - k) for k in range(n)]
    for k, (ln_, yy, tt) in enumerate(zip(lines, ys, times)):
        sk.at(tt)
        if k == 0:
            C._text(sk, ln_, x, yy, size=52, font='serif', dur=0.3 + 0.02 * len(ln_))
        else:
            C._text(sk, ln_, x, yy, size=40, font='serif_i', a=0.9, dur=0.2 + 0.015 * len(ln_))


def ch5_tl_base(sk, upto='hymn'):
    """the timeline as Chapter V leaves it, fully drawn: bands, axis, the Hymn; upto='ovid' adds Ovid and the span;
    upto='ovid_only': bands, the axis up to Ovid and Ovid's marker (no Hymn: for pictures that start at Ovid)"""
    C.frieze_bands(sk, -500, 4300, t0=PRE, dur=1.0)
    if upto == 'ovid_only':
        C.tl_line(sk, XO - 900, XO, t0=PRE, dur=0.5)
        ch5_tl_tick(sk, XO, PRE)
        ch5_tl_lines(sk, XO, ['Ovid', 'Rome, c. 8 CE'], [PRE, PRE])
        return
    C.tl_line(sk, C.TL_X0, C.TL_X(-500) if upto == 'hymn' else XO, t0=PRE, dur=0.5)
    C.tl_mark(sk, 'hymn', t0=PRE, dur=0.5, red=True)
    if upto == 'ovid':
        ch5_tl_tick(sk, XO, PRE)
        ch5_tl_lines(sk, XO, ['Ovid', 'Rome, c. 8 CE'], [PRE, PRE])
        C.tl_span(sk, 'hymn', 'ovid', 'some six hundred years', t0=PRE, dur=0.5)


# =================================================================== frieze extras
def ch5_snap_fills(sk, i0, d=0.1):
    """fix round 3: a black-figure silhouette's ink fills land solid, part by part (a fill fading in over half a
    second showed a see-through ghost throne and a ghost Dis over the frieze)"""
    sk.items[i0:] = [it[:-1] + (min(it[-1], d),) if it[0] in ('k', 'q') else it for it in sk.items[i0:]]


def ch5_frieze_dis(sk, x, fr, f=-1, s=1.0, t0=None):
    """Dis standing in black figure: long dark robe, beard, a cloak over the back shoulder, a tall sceptre held
    forward (the elbow below the hand, never square). Returns key points."""
    sc = fr['scale'] * s
    yb = fr['base']
    FL = fr['fig_layer']
    L2 = FL + 1
    Ls = sk.layer
    sk.on(FL)
    if t0 is not None:
        sk.at(t0)

    def P(dx, dy):
        return (x + f * dx * sc, yb + dy * sc)
    hy = -270
    # sloped, rounded shoulders (fix round 4: a flat square torso top read as an arm held out level)
    sk.inkfill(np.array([P(-18, hy + 56), P(-15, hy + 46), P(-8, hy + 41), P(12, hy + 40), P(19, hy + 43),
                         P(23, hy + 50), P(22, hy + 58), P(19, -150), P(-16, -150)]), dur=0.3)
    sk.inkfill(np.array([P(-16, -152), P(19, -152), P(38, -4), P(-34, -4)]), dur=0.3)
    for j in range(3):
        St._incise(sk, seg(P(-8 + j * 12, -140), P(-16 + j * 20, -14)), w=1.8, L=L2)
    sk.inkfill(np.array([P(30, -6), P(56, -6), P(52, 0), P(28, 0)]), dur=0.3)
    # the cloak falling from the back shoulder
    sk.inkfill(np.array([P(-18, hy + 42), P(-40, -170), P(-44, -40), P(-22, -60), P(-14, -150)]), dur=0.3)
    St._incise(sk, smooth(P(-24, hy + 60), P(-34, -150), P(-36, -60)), w=1.6, L=L2)
    St._limb(sk, [P(4, hy + 22), P(4, hy + 40)], 13 * sc)
    St._head(sk, *P(6, hy), sc, f=f, beard=True, hair='bun', L2=L2, female=False)
    # the sceptre arm reaching forward and down to the staff, nearly straight (fix round 3: the elbow folded at
    # about 70 deg read as square)
    # fix round 4 (build 10, shot 618): the hand now rests lower on the staff, at the hip, the arm one long straight line
    St._limb(sk, [P(18, hy + 46), P(39, -184), P(58, -142)], 11 * sc)
    sk.add(np.array([P(58, -346), P(60, -4)]), w=4 * sc, a=1.0, wob=0.05)
    sk.inkfill(ellpoly(*P(58, -352), 7 * sc, 9 * sc, 10), a=1.0)
    St._incise(sk, seg(P(-12, hy + 50), P(14, hy + 48)), w=1.6, L=L2)
    sk.on(Ls)
    return dict(head=P(6, hy), chest=P(4, -230), hand=P(58, -142))


def ch5_arrow_items(tip, ang, sc, L=6, a=1.0):
    """Cupid's arrow in black figure: tip at `tip`, pointing along ang (radians)"""
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([-d[1], d[0]])
    tip = np.asarray(tip, float)
    tail = tip - d * 76 * sc
    res = [('s', np.array([tail, tip - d * 10 * sc]), 2.6 * sc, a, L)]
    res.append(('k', np.array([tip, tip - d * 14 * sc + n * 6 * sc, tip - d * 10 * sc, tip - d * 14 * sc - n * 6 * sc]), a, L))
    for sg in (1, -1):
        for j in range(2):
            b = tail + d * (6 + j * 7) * sc
            res.append(('s', np.array([b, b - d * 9 * sc + n * sg * 7 * sc]), 1.8 * sc, a, L))
    return res


def ch5_vignette(sk, cx, y0, y1, w, t0, dur, L=40, scale=0.72):
    """a small panel in the frieze style (terracotta, black glaze edges, a ground line) for one black-figure scene;
    returns a frieze anchor dict for frieze_figure"""
    x0, x1 = cx - w / 2, cx + w / 2
    Ls = sk.layer
    sk.on(L + 2)
    sk.at(t0)
    sk.occ(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), dur=0.2)
    sk.inkfill(np.array([(x0, y0), (x1, y0), (x1, y0 + 14), (x0, y0 + 14)]), a=0.92, dur=0.3)
    sk.inkfill(np.array([(x0, y1 - 14), (x1, y1 - 14), (x1, y1), (x0, y1)]), a=0.92, dur=0.3)
    sk.on(L + 3)
    base = y1 - 34
    sk.add(seg((x0 + 6, base), (x1 - 6, base)), w=2.6, wob=0.2, dur=dur * 0.4)
    sk.add(seg((x0 + 6, y0 + 24), (x1 - 6, y0 + 24)), w=1.6, wob=0.2, dur=dur * 0.4)
    sk.on(L + 5)
    sk.at(t0 + 0.1)
    sk.wash(np.array([(x0, y0 + 14), (x1, y0 + 14), (x1, y1 - 14), (x0, y1 - 14)]), TERRA, a=0.62, dur=dur)
    sk.on(Ls)
    return dict(scale=scale, base=base, fig_layer=L + 4, top=y0 + 24)


# =================================================================== the year wheel
WCX, WCY, WR = 960, 520, 290


def ch5_wheel_ring(sk, t0=PRE, cx=WCX, cy=WCY, r=WR, border=True, rule=True, ticks=True):
    """the wheel's ring, month ticks and centre (static), the card border and red rule"""
    if border:
        C.meander_border(sk, C.CARD_RECT, t0, 0.5)
    sk.at(t0)
    sk.add(ell(cx, cy, r, r, -90, 4), w=3.2, dur=0.3, wob=0.4)
    sk.add(ell(cx, cy, r * 1.06, r * 1.06, -90, 4), w=1.2, a=0.7, dur=0.3, wob=0.3)
    if ticks:
        for p, q in C.wheel_geom(cx, cy, r, 'thirds')['ticks']:
            sk.add(seg(p, q), w=1.8, dur=0.06)
    if rule:
        C.red_rule(sk, cx, cy + r + 112, w=90, t0=t0, dur=0.3)


def ch5_wheel_dyn(frac_fn, ang_fn=None, wash_fn=None, cx=WCX, cy=WCY, r=WR, L=10, ticks=False):
    """the wheel's washes and dividers per frame: the dark part (centred south) spans frac_fn(u) of the year,
    the whole wheel turned by ang_fn(u) degrees; wash_fn(u) scales the washes (0..1)"""
    def f(u):
        fr = frac_fn(u)
        ang = ang_fn(u) if ang_fn else 0.0
        wa = wash_fn(u) if wash_fn else 1.0
        half = 180 * fr
        a0, a1 = 90 - half + ang, 90 + half + ang
        res = []
        if wa > 0.01:
            res.append(('w', C._wedge(cx, cy, r, a0, a1), UMBERW, 0.62 * wa, L))
            res.append(('w', C._wedge(cx, cy, r, a1, a0 + 360), OCHRE, 0.45 * wa, L))
        for a_ in (a0, a1):
            ra = math.radians(a_)
            res.append(('s', seg((cx, cy), (cx + r * math.cos(ra), cy + r * math.sin(ra))), 2.2, 1.0, L))
        res.append(('k', ellpoly(cx, cy, 6, 6, 12), 1.0, L))
        if ticks:
            for k in range(12):
                a = math.radians(ang + 90 + 15 + 30 * k)
                res.append(('s', seg((cx + r * 0.9 * math.cos(a), cy + r * 0.9 * math.sin(a)),
                                     (cx + r * 1.06 * math.cos(a), cy + r * 1.06 * math.sin(a))), 1.8, 1.0, L))
        return res
    return f


# =================================================================== the count
COLS = [150, 790, 1330, 1770]
HT, RH = 318, 152


def _row_y(k):
    return HT + k * RH, HT + (k + 1) * RH


def ch5_seed(sk, cx, cy, s, k, red=True, a=1.0):
    rng = np.random.default_rng(140 + k)
    return C._aril(sk, cx, cy, s, rng, ang=rng.uniform(-0.3, 0.3), red=red, a=a)


def ch5_count_table(sk, TM, S):
    """THE COUNT, timed to p52: each row's source title, then its subtitle, then the seeds counted out on the word.
    Lettering sized for a phone (titles 52, notes 34+). Returns row times and geometry."""
    t = S.t
    C.meander_border(sk, C.CARD_RECT, PRE, 0.6)        # the card frame the viewer knows: already there
    # the question, begun at the cut
    sk.at(min(0.1, t(TM.ps(52))))
    q = 'How many pomegranate seeds did Persephone eat?'
    C._text(sk, q, 960, 172, size=56, font='serif_i', dur=max(1.0, t(TM.we(52, 'Persephone eat')) - t(TM.ps(52)) - 0.3))
    # header and the row rules: the table the viewer has seen is there, ruled and headed, at the cut (only the question
    # and then the rows' contents ink in on the words)
    th = min(t(TM.we(52, 'Persephone eat')) - 0.3, t(TM.ps(52)) + 0.5)
    i_grid = len(sk.items)
    sk.at(th)
    for x, txt in zip((COLS[0] + 20, COLS[1] + 20, COLS[2] + 20), ('Source', 'Seeds', 'Time below')):
        C.label(sk, txt, x, HT - 32, size=34, anchor='lm', a=0.85, dur=0.25)
    sk.at(th)
    sk.add(seg((COLS[0], HT), (COLS[3], HT)), w=2.2, dur=0.5)
    C.red_rule(sk, COLS[0] + 45, HT + 8, w=90, t0=th + 0.3, dur=0.25, lw=2.8)
    for x in COLS[1:3]:
        sk.items.append(('s', sk.wobble(seg((x, HT - 54), (x, HT + 4 * RH)), 0.2), 1.2, 0.6, sk.layer, th + 0.2, 0.9))
    for k in range(4):
        yb = _row_y(k)[1]
        sk.items.append(('s', sk.wobble(seg((COLS[0], yb), (COLS[3], yb)), 0.2), 1.2, 0.6, sk.layer, th + 0.35 + 0.12 * k,
                         0.5))
    myth.predrawn(sk, i_grid)
    rows = []

    def row(k, src, sub, t_src, t_sub, n, t_seeds0, t_seeds1, t_num, below, t_below, ghost=False):
        ya, yb = _row_y(k)
        ym = (ya + yb) / 2
        if not ghost:
            sk.at(t_src)
            C._text(sk, src, COLS[0] + 20, ym - 18, size=52, font='serif', anchor='lm', dur=0.5)
            sk.at(t_sub)
            C._text(sk, sub, COLS[0] + 22, ym + 38, size=40, font='serif_i', anchor='lm', a=0.85, dur=0.4)
        sp = 58
        for j in range(n):
            tj = t_seeds0 + (t_seeds1 - t_seeds0) * (j / (n - 1) if n > 1 else 0.0)
            sk.at(tj)
            ch5_seed(sk, COLS[1] + 120 + j * sp, ym, 0.8, k * 10 + j, red=not ghost, a=1.0 if not ghost else 1.6)
        sk.at(t_num)
        # build 8 (Gemini): the count sits at the start of its own SEEDS cell, before the seeds, so it never reads as
        # part of the next column's 'half'
        C._text(sk, str(n), COLS[1] + 40, ym + 2, size=54, font='serif', anchor='lm', a=0.9, dur=0.2)
        if below:
            sk.at(t_below)
            C._text(sk, below, COLS[2] + 22, ym, size=46, font='serif_i', anchor='lm', dur=0.35)
        rows.append((ya, yb, t_src))

    # 1: the Hymn - one. Its title is lettered on 'In the oldest', its subtitle as the words say it
    t1 = t(TM.w(52, 'In the oldest'))
    t_one = t(TM.w(52, 'one'))
    row(0, 'Hymn to Demeter', 'the oldest Greek poem', t1, max(t1 + 0.8, t(TM.w(52, 'Greek poem'))), 1, t_one, t_one,
        t_one, 'a third of the year', t_one + 0.35)
    # 2: the Metamorphoses - seven, counted out
    t2 = t(TM.w(52, "In Ovid's Metamorphoses"))
    t_seven = t(TM.w(52, 'seven'))
    row(1, 'Ovid, Metamorphoses', 'Book 5', t2 + 0.05, t2 + 0.6, 7, t2 + 0.5, t_seven, t_seven, 'half', t_seven + 0.35)
    # 3: the Fasti - three
    t3 = t(TM.w(52, 'In his Fasti'))
    t_three = t(TM.w(52, 'three'))
    row(2, 'Ovid, Fasti', 'Book 4', t3 + 0.05, t3 + 0.55, 3, t3 + 0.45, t_three, t_three, 'half', t_three + 0.35)
    # 4: six - no ancient source: the source cell is a blank dashed frame, the seeds only ghosts
    t4 = t(TM.w(52, 'No ancient source'))
    t_six = t(TM.w(52, 'says six'))
    ya, yb = _row_y(3)
    ym = (ya + yb) / 2
    sk.at(t4)
    blank = (COLS[0] + 10, ya + 14, COLS[1] - 20, yb - 14)
    C._dashed_rect(sk, blank, dur=0.6)
    sk.at(t4 + 0.3)
    C._text(sk, 'no ancient source', COLS[0] + 34, ym - 22, size=40, font='serif_i', anchor='lm', a=0.78, dur=0.5)
    row(3, '', '', t4, t4, 6, t_six, t_six + 0.9, t_six + 0.2, None, None, ghost=True)
    return dict(rows=rows, blank=blank, ym4=ym, t=(t1, t2, t3, t4))


def ch5_row_band(times, until=None, L=1, a=0.2):
    """S.dyn: a soft ochre band that settles on the row being read (times[k] = when row k starts), easing between
    rows; gone after `until`"""
    def f(u):
        if u < times[0] - 0.3:
            return []
        k = 0
        for i, tt in enumerate(times):
            if u >= tt - 0.3:
                k = i
        y0 = _row_y(k)[0]
        if k > 0:
            e = min(1.0, (u - (times[k] - 0.3)) / 0.45)
            e = e * e * (3 - 2 * e)
            y0 = _row_y(k - 1)[0] + (y0 - _row_y(k - 1)[0]) * e
        g = min(1.0, (u - (times[0] - 0.3)) / 0.4)
        if until is not None and u > until:
            g *= max(0.0, 1 - (u - until) / 0.8)
        if g <= 0.01:
            return []
        R = np.array([(COLS[0] + 4, y0 + 8), (COLS[3] - 4, y0 + 8), (COLS[3] - 4, y0 + RH - 8), (COLS[0] + 4, y0 + RH - 8)])
        return [('w', R, OCHRE, a * g, L)]
    return f


# =================================================================== shots
def shots(TM):
    out = []

    def sh(start, draw, name, seed=51):
        out.append(Shot(start, draw, name=name, seed=seed))

    def cut_at(k, phrase):
        return TM.w(k, phrase) - 0.25

    def colon_cut(k, before, after):
        """a cut in the pause at a colon inside a sentence: halfway between the two words"""
        return (TM.we(k, before) + TM.w(k, after)) / 2

    # ------------------------------------------------------------ the chapter card
    out.append(C.chapter_shot(TM.card_start(47), None, 'V', 'Seven Seeds, Three Seeds, Six'))

    # ------------------------------------------------------------ 104 the timeline runs to Ovid
    def d_timeline(S):
        sk, t = S.sk, S.t
        ch5_tl_base(sk, 'hymn')
        u_part = t(TM.w(47, 'the versions part'))
        u_six = t(TM.w(47, 'Some six hundred'))
        u_hymn = t(TM.we(47, 'after the Hymn'))
        u_rome = t(TM.w(47, 'in Rome'))
        u_ovid = t(TM.w(47, 'the poet Ovid'))
        C.tl_line(sk, C.TL_X(-500), XO, t0=u_part, dur=max(1.5, u_hymn - u_part))
        C.tl_span(sk, 'hymn', 'ovid', 'some six hundred years', t0=u_six, dur=max(1.0, u_hymn - u_six))
        ch5_tl_tick(sk, XO, u_rome)
        ch5_tl_lines(sk, XO, ['Ovid', 'Rome, c. 8 CE'], [u_ovid + 0.1, u_rome + 0.1], leader_t=u_rome)
        # 'worth stopping': a pause mark (two short upright strokes) beside the Hymn's bar, inked on the words;
        # 'where the versions part': the line beyond the Hymn splits into strands that fan apart (dynamic: they
        # fade as the single line runs on to Ovid and the span is measured)
        xe = C.TL_X(-500)
        u_stop = max(0.3, t(TM.w(47, 'worth stopping')))
        stops = [(np.array([(xe + dx, TY - 26), (xe + dx + 2, TY + 26)], float), u_stop + 0.12 * j)
                 for j, dx in enumerate((26, 40))]
        strands = []
        for k_, (dy, ln_) in enumerate(((-58, 380), (-24, 470), (30, 430), (66, 340))):
            P = smooth((xe + 52, TY), (xe + 52 + ln_ * 0.35, TY + dy * 0.25), (xe + 52 + ln_ * 0.7, TY + dy * 0.8),
                       (xe + 52 + ln_, TY + dy))
            strands.append((P, u_part + 0.12 * k_))
        u_fade = u_six - 0.2

        def dyn(u):
            out = []
            for P, t0_ in stops:          # the pause mark, gone once the line runs on past it
                if t0_ <= u < u_part + 1.6:
                    f = min(1.0, (u - t0_) / 0.2)
                    a = min(1.0, (u_part + 1.6 - u) / 0.5)
                    out.append(('s', ink2.cut(P, f) if f < 1 else P, 2.4, a, 5))
            for P, t0_ in strands:
                if u < t0_:
                    continue
                f = min(1.0, (u - t0_) / 0.9)
                a = 0.75 * max(0.0, 1.0 - (u - u_fade) / 0.7) if u > u_fade else 0.75
                if a > 0.01:
                    out.append(('s', ink2.cut(P, f) if f < 1 else P, 1.6, a, 5))
            return out
        S.dyn = dyn
        # open on the Hymn with the Ovid side of the card still to come; drift right as the narrator stops on it,
        # pan with the line; end on the whole stretch, Hymn to Ovid, every letter inside the safe area
        mid = (XH + XO) / 2
        # (zoom never above 1 and no vertical move: the timeline's meander bands stay whole, never a cut strip)
        S.cam = ch5_safe_cam(_cam([(0.0, (1.0, XH + 180, 540)), (u_part, (1.0, XH + 420, 540)),
                                   (u_hymn + 0.3, (1.0, mid, 540)), (S.dur, (1.0, mid + 20, 540))]),
                             sk.items, S.dur)
        S.night = 0.0
    sh(TM.card_end(47), d_timeline, '104 the timeline runs on to Ovid', 52)

    # ------------------------------------------------------------ 105 Ovid's bust and his two rolls
    def d_rolls(S):
        sk, t = S.sk, S.t
        C.roman_bust(sk, 470, 980, s=1.28, who='ovid', f=1, t0=0.0, dur=0.9)
        y1, y2 = 470, 790
        u_m = t(TM.w(47, 'once in the Metamorphoses'))
        u_mt = t(TM.w(47, 'Metamorphoses'))
        u_c = t(TM.w(47, 'once in his calendar'))
        u_f = t(TM.w(47, 'the Fasti'))
        sk.on(10)
        C.papyrus_roll(sk, 1080, y1, s=1.0, t0=max(0.2, u_m), dur=1.1, seed=6)
        C.papyrus_roll(sk, 1080, y2, s=1.0, t0=u_c, dur=1.1, seed=9)
        sk.on(20)
        C.ink_tag(sk, 1400, y1 + 56, 'Metamorphoses, Book 5', t0=u_mt + 0.05, dur=0.9)
        C.ink_tag(sk, 1400, y2 + 56, 'Fasti, Book 4', t0=u_f + 0.05, dur=0.8)
        sk.at(u_c + 0.5)
        C._text(sk, 'his calendar poem', 1430, y2 + 146, size=44, font='serif_i', anchor='lm', a=0.92, dur=0.6)
        sk.on(0)
        S.cam = ch5_safe_cam(_cam([(0.0, (1.1, 760, 600)), (u_c, (1.03, 1100, 590)), (S.dur, (1.0, 1130, 580))]),
                             sk.items, S.dur)
    sh(colon_cut(47, 'the story twice', 'once in the Metamorphoses'), d_rolls, '105 Ovid: Metamorphoses and Fasti', 53)

    # ------------------------------------------------------------ 106 the meadow moves to Sicily
    def d_map(S):
        sk, t = S.sk, S.t
        # framed inside the map panel from the first frame (no card border, no title cut by the frame edge),
        # inked fast: this view is new, so its coasts come in within about a second
        A = C.map_card(sk, 'west', t0=0.0, dur=1.3, labels=False)
        pr, pts = A['proj'], A['pts']
        hx, hy = pts['henna']
        ex, ey = pts['etna']
        gx, gy = pr(22.1, 39.0)
        u_mv = t(TM.w(48, 'moves the meadow'))
        u_sic = t(TM.w(48, 'to Sicily'))
        u_sic_e = t(TM.we(48, 'to Sicily'))
        u_hen = t(TM.w(48, 'Henna'))
        sk.on(30)
        sk.at(0.9)
        C._mlabel(sk, 'Greece', *pr(21.9, 40.25), size=34, caps=True, a=0.85, dur=0.3)
        sk.at(u_sic + 0.1)
        # Sicily's name in the sea north of the island, clear of the target at Henna
        C._mlabel(sk, 'Sicily', *pr(13.75, 38.5), size=34, caps=True, a=0.9, dur=0.35)
        sk.at(u_hen + 0.05)
        C._mlabel(sk, 'Henna', hx - 14, hy + 62, size=32, anchor='mm', dur=0.35)
        sk.at(u_sic + 0.6)
        C._mlabel(sk, 'Etna', ex + 30, ey - 26, size=28, caps=False, anchor='lm', a=0.85, dur=0.3)
        sk.on(0)
        u_in = 0.8
        u_end = max(u_sic_e, u_mv + 1.2)
        ctrl = ((gx + hx) / 2, min(gy, hy) - 120)

        def pos(u):
            if u <= u_mv:
                return gx, gy
            k = min(1.0, (u - u_mv) / max(0.1, u_end - u_mv))
            k = k * k * (3 - 2 * k)
            return (1 - k) ** 2 * np.array((gx, gy)) + 2 * (1 - k) * k * np.array(ctrl) + k * k * np.array((hx, hy))

        def dyn(u):
            if u < u_in:
                return []
            a = min(1.0, (u - u_in) / 0.3)
            x, y = pos(u)
            return C.map_marker_items(x, y, s=1.25, L=60, a=a)
        S.dyn = dyn
        # the panel spans x 150..1770, y 135..945, its title at the top left: every frame stays inside the panel
        # (left edge past its frame line) and below the title, so no border strip and no cut lettering
        S.cam = _cam([(0.0, (1.55, 880, 575)), (u_mv, (1.55, 880, 575)), (u_end, (1.6, 810, 577)),
                      (S.dur, (1.63, 795, 578))])
    sh(TM.ps(48) - 0.25, d_map, '106 the meadow moves to Sicily, near Henna', 54)

    # ------------------------------------------------------------ 106b no longer a father's bargain
    def d_tree(S):
        sk, t = S.sk, S.t
        A = C.family_tree(sk, t0=PRE, dur=1.0)
        R = A['red']
        px, py = A['pos']['persephone']
        u_m = t(TM.w(48, 'in the Metamorphoses'))
        u_no = t(TM.w(48, 'no longer'))
        u_bg = t(TM.w(48, "father's bargain"))
        sk.on(40)
        # a heading to the left of Cronus and Rhea, well clear of the tree's lines
        sk.at(u_m + 0.1)
        C._text(sk, 'Ovid, Metamorphoses:', 636, 262, size=44, font='serif_i', anchor='rm', a=0.95, dur=0.6)
        # strike the red line and its word
        m = R[len(R) // 2]
        sk.at(u_no + 0.1)
        for sg in (1, -1):
            sk.add(seg((m[0] - 34, m[1] - 34 * sg), (m[0] + 34, m[1] + 34 * sg)), w=3.0, dur=0.25)
        gx_, gy_ = px - 450, py + 150
        sk.at(u_bg)
        sk.add(seg((gx_ - 48, gy_ + 2), (gx_ + 48, gy_ - 4)), w=2.6, dur=0.3)
        sk.on(0)
        # push in toward the struck line, never so far that a name of the tree leaves the safe area
        # (framed inside the card from the first frame: the meander border stays wholly out of the picture)
        S.cam = ch5_safe_cam(_cam([(0.0, (1.26, 975, 566)), (u_m, (1.27, 965, 568)), (u_no, (1.33, 910, 585)),
                                   (S.dur, (1.35, 895, 588))]), sk.items, S.dur)
    sh(cut_at(48, 'And in the Metamorphoses'), d_tree, "106b the 'gave' struck: no longer a father's bargain", 55)

    # ------------------------------------------------------------ 107-109 Venus, Cupid, the arrow, the line
    CHX = 1880        # the chariot (facing left, toward the archer)

    def arrow_path(fr, co):
        """the arrow's flight: from Cupid's bow in an arc over the team into Dis's body below his rein arm"""
        sc, base = fr['scale'], fr['base']
        p0 = np.array(co['arrow'])
        hit = np.array((CHX + 8 * sc, base - 200 * sc))
        ctrl = np.array(((p0[0] + hit[0]) / 2, base - 470 * sc))

        def bez(k):
            return (1 - k) ** 2 * p0 + 2 * (1 - k) * k * ctrl + k * k * hit
        b = bez(0.97)
        ang = math.atan2(hit[1] - b[1], hit[0] - b[0])
        tip = hit + np.array([math.cos(ang), math.sin(ang)]) * 16 * sc
        return bez, hit, ang, tip

    def frieze_abduction(sk, fr, t_ch=None, t_p=None, dur_ch=1.6, dur_p=0.7, pre=False):
        """Dis in his chariot, the team facing left; Proserpina's items are split off so she can be inked into the
        car later. Returns (chariot dict, index range of her items)."""
        i0 = len(sk.items)
        sk.at(PRE if pre else t_ch)
        o = St.frieze_figure(sk, 'dis_chariot', CHX, fr=fr, f=-1)
        i1 = len(sk.items)
        # Proserpina's items start with the ink fill of her body (frieze kit: polygon dx -120..-56, dy -284..-150):
        # find the fill whose box matches it best
        sc_, yb_ = fr['scale'], fr['base']
        want = np.array([CHX + 56 * sc_, yb_ - 284 * sc_, CHX + 120 * sc_, yb_ - 150 * sc_])
        split, best = i0, 1e9
        for i in range(i0, i1):
            it = sk.items[i]
            if it[0] == 'k':
                Q = np.asarray(it[1])
                bx = np.array([Q[:, 0].min(), Q[:, 1].min(), Q[:, 0].max(), Q[:, 1].max()])
                d = float(np.abs(bx - want).sum())
                if d < best:
                    split, best = i, d
        if best > 40 * sc_:
            split = i1          # not found: keep everything with the chariot
        if not pre:
            _shift(sk, i0, split, t_ch, dur_ch)
            _shift(sk, split, i1, t_p, dur_p)
        return o, (split, i1)

    def d_frieze1(S):
        sk, t = S.sk, S.t
        fr = St.set_frieze(sk, 'band', t0=0.0, x0=-700, width=3700, layer=0, dur=0.7)
        sc = fr['scale']
        base = fr['base']
        u_v = t(TM.w(48, 'Venus'))
        u_cu = t(TM.w(48, 'tells Cupid'))
        u_ar = t(TM.w(49, 'The arrow'))
        u_hit = max(u_ar + 1.3, t(TM.we(49, 'the lord of the dead')) - 0.15)
        u_q = t(TM.w(49, "In Brookes More's"))
        u_off = t(TM.w(49, 'carried off'))
        # Venus, then Cupid with his bow
        i0 = len(sk.items)
        cast.frieze_figure(sk, 'venus', 380, fr=fr, t0=0.0)
        _fit(sk, i0, max(0.8, u_v + 0.1), max(0.8, u_v + 0.1) + 1.1)
        ch5_snap_fills(sk, i0)          # fix round 4: no see-through ghost of her while she inks in
        i0 = len(sk.items)
        co = St.frieze_figure(sk, 'cupid', 640, fr=fr, t0=0.0)
        _fit(sk, i0, u_cu - 0.2, u_cu + 0.9)
        ch5_snap_fills(sk, i0)
        # lift the nocked arrow out of the drawing: it is dynamic until it flies
        nock = sk.items.pop()
        # the chariot comes into view as the camera follows the arrow
        frieze_abduction(sk, fr, t_ch=u_ar - 1.6, t_p=u_off - 0.05, dur_ch=1.7, dur_p=0.7)
        # the flight: from the bow over the team to Dis's chest
        bez, chest, ang_hit, tip_hit = arrow_path(fr, co)

        def dyn_arrow(u):
            if u < u_ar:
                if u < nock[-2]:
                    return []
                f = min(1.0, (u - nock[-2]) / max(0.01, nock[-1]))
                P = nock[1] if f >= 1 else ink2.cut(nock[1], f)
                return [('s', P, nock[2], nock[3], nock[4])]
            k = min(1.0, (u - u_ar) / (u_hit - u_ar))
            k = k * (0.65 + 0.35 * k)
            if k < 1:
                p, q = bez(k), bez(min(1.0, k + 0.01))
                ang = math.atan2(q[1] - p[1], q[0] - p[0])
                tip = p
            else:
                ang, tip = ang_hit, tip_hit
            its = ch5_arrow_items(tip, ang, sc, L=fr['fig_layer'] + 3)
            if k >= 1 and u < u_hit + 0.5:
                g = 1 - (u - u_hit) / 0.5
                for j in range(5):
                    a_ = ang + math.pi + (j - 2) * 0.45
                    d = np.array([math.cos(a_), math.sin(a_)])
                    its.append(('s', np.array([chest + d * 26 * sc, chest + d * (44 + 8 * (j % 2)) * sc]), 2.0, g,
                                fr['fig_layer'] + 3))
            return its
        # the quote strip, fixed to the screen
        ov = Sketch(5)
        C.quote_strip(ov, 'she was seen, beloved, and carried off', 'Ovid, Metamorphoses 5.395 · tr. Brookes More, 1922',
                      t0=u_q, dur=max(1.6, u_off - u_q + 0.6), y=945, layer=80)
        cam = _cam([(0.0, (1.15, 400, 540)), (u_cu + 0.6, (1.15, 520, 540)), (u_ar - 0.4, (1.08, 640, 540)),
                    (u_hit, (1.0, 1640, 540)), (u_hit + 1.4, (1.02, 1880, 530)), (u_q, (1.04, 1900, 520)),
                    (S.dur, (1.08, 1910, 520))])
        S.cam = cam
        S.dyn = _dyns(dyn_arrow, ch5_overlay(ov, cam))
        S.night = 0.0
    sh(cut_at(48, 'Venus'), d_frieze1, '107-109 Venus, Cupid, the arrow; "seen, beloved, and carried off"', 56)

    # ------------------------------------------------------------ 110 she cries for her mother
    def d_frieze2(S):
        sk, t = S.sk, S.t
        fr = St.set_frieze(sk, 'band', pre=True, x0=-700, width=3700, layer=0)
        sc, base = fr['scale'], fr['base']
        sk.at(PRE)
        cast.frieze_figure(sk, 'venus', 380, fr=fr)
        co = St.frieze_figure(sk, 'cupid', 640, fr=fr)
        sk.items.pop()                         # the arrow has gone from the bow
        frieze_abduction(sk, fr, pre=True)
        _, _, ang, tip = arrow_path(fr, co)
        lodged = ch5_arrow_items(tip, ang, sc, L=fr['fig_layer'] + 3)
        # her head (dis_chariot, f=-1: she stands behind him, on the right, looking back)
        hx, hy = CHX + 100 * sc, base - 314 * sc
        u_cry = t(TM.w(49, 'She cries'))
        u_des = t(TM.w(49, 'But desire'))
        cry = smooth((hx + 22 * sc, hy + 4 * sc), (hx + 70 * sc, hy - 30 * sc), (hx + 120 * sc, hy - 10 * sc),
                     (hx + 190 * sc, hy - 50 * sc), (hx + 270 * sc, hy - 20 * sc), (hx + 380 * sc, hy - 60 * sc))
        sk.on(fr['fig_layer'] + 4)
        sk.at(u_cry + 0.05)
        sk.red(cry, w=2.2, dur=1.1, wob=1.2)
        sk.on(0)
        # flowers falling from her dress to the ground line
        rng = np.random.default_rng(12)
        fl = [(CHX + rng.uniform(60, 130) * sc, base - rng.uniform(150, 210) * sc, rng.uniform(0.2, 2.6),
               rng.uniform(0, 6.28), CHX + (170 + 46 * j) * sc) for j in range(7)]

        def dyn(u):
            its = list(lodged)
            for (x0_, y0_, td, ph, xl) in fl:
                if u < td:
                    continue
                k = min(1.0, (u - td) / 2.4)
                kk = k * k * (3 - 2 * k)
                y = y0_ + (base - 7 * sc - y0_) * (k ** 1.6)
                x = x0_ + (xl - x0_) * kk + 14 * sc * math.sin(ph + u * 2.2) * (1 - k)
                for j in range(4):
                    a_ = ph + j * math.pi / 2
                    its.append(('k', ellpoly(x + 4.5 * sc * math.cos(a_), y + 4.5 * sc * math.sin(a_), 3.6 * sc,
                                             3.6 * sc, 8), 1.0, fr['fig_layer']))
            return its
        S.dyn = dyn
        S.cam = _cam([(0.0, (1.66, CHX + 60, 545)), (u_cry, (1.75, CHX + 110, 540)), (u_des - 0.2, (1.78, CHX + 110, 540)),
                      (S.dur, (1.85, CHX + 20, 545))])
    sh(cut_at(49, 'It is not gentle'), d_frieze2, '110 she cries for her mother; desire enters', 57)

    # ------------------------------------------------------------ 111-112 the garden: seven seeds; the owl
    TX = 1000          # the tree (garden variant: x0 + width/2)

    def d_garden(S):
        sk, t = S.sk, S.t
        fr = St.set_frieze(sk, 'garden', pre=True, x0=-500, width=3000, layer=0)    # the frieze seen a moment ago
        sc, base, FL = fr['scale'], fr['base'], fr['fig_layer']
        xp = TX - 380
        xa = TX + 380
        u_in = t(TM.w(50, 'In the Metamorphoses'))
        u_pick = t(TM.w(50, 'picks the fruit'))
        u_eat = t(TM.w(50, 'eats seven seeds'))
        u_7 = t(TM.we(50, 'seven seeds'))
        u_wit = t(TM.w(50, 'A witness'))
        u_asc = t(TM.w(50, 'Ascalaphus'))
        u_owl = t(TM.w(50, 'turned into an owl'))
        i0 = len(sk.items)
        po = cast.frieze_figure(sk, 'proserpina_pick', xp, fr=fr, t0=0.0)
        _fit(sk, i0, 0.8, max(1.8, min(u_in + 0.6, 2.0)))
        ch5_snap_fills(sk, i0)
        # the fruit she picks, in her raised hand
        hand = np.array(po['hand'])
        fc = hand + np.array((10 * sc, -12 * sc))
        sk.on(FL)
        sk.at(u_pick + 0.1)
        sk.inkfill(ellpoly(fc[0], fc[1], 15 * sc, 15 * sc, 16), dur=0.3)
        sk.inkfill(np.array([(fc[0] - 5 * sc, fc[1] - 13 * sc), (fc[0], fc[1] - 22 * sc), (fc[0] + 5 * sc, fc[1] - 13 * sc)]),
                   dur=0.3)
        St._incise(sk, arc(fc[0], fc[1], 10 * sc, 10 * sc, 200, 340, 8), w=1.4, L=FL + 1)
        # seven seeds counted out in red, a row in the clay before her
        sk.on(FL + 5)
        n = 7
        gap = 30
        x0s = xp + 80 * sc
        ys = base - 150 * sc
        for j in range(n):
            tj = u_eat + 0.15 + (u_7 - u_eat - 0.1) * j / (n - 1)
            sk.at(tj)
            rng = np.random.default_rng(70 + j)
            C._aril(sk, x0s + j * gap, ys + 6 * math.sin(j * 0.9), 0.55, rng, ang=rng.uniform(-0.4, 0.4))
        sk.at(u_7 + 0.05)
        C._text(sk, 'seven', x0s + gap * 3, ys + 54, size=40, font='serif_i', a=0.95, dur=0.4)
        sk.on(0)

        # Ascalaphus, drawn live so his outline can be redrawn into the owl
        def figure_items(kind, k):
            s_ = Sketch(3)
            s_.at(0.0)
            St.frieze_figure(s_, kind, xa, fr=fr, f=-1, k=k)
            return s_.items
        asc0 = figure_items('ascalaphus', 0.0)
        end0 = max(it[-2] + it[-1] for it in asc0)
        # fix round 4 (build 10): inked over 0.8 s in drawing order, the half-drawn man showed a see-through body and
        # a level arm beside the bare neck stub (read as a right-angle arm). Now his silhouette (body, head) lands
        # solid at once and only the strokes (legs, arm, incisions) draw on over the next half second
        asc0 = [(it[:-2] + (0.0, 0.1)) if it[0] == 'k' else
                (it[:-2] + (0.08 + 0.45 * it[-2] / end0, max(0.06, it[-1] * 0.45 / end0))) for it in asc0]
        ks = np.linspace(0.04, 0.96, 12)
        morph = [at_time(figure_items('ascalaphus', float(k)), 1e9) for k in ks]
        owl = at_time(figure_items('owl', 1.0), 1e9)
        md = 1.0

        def dyn(u):
            if u < u_asc - 0.1:
                return []
            if u < u_owl:
                return at_time(asc0, u - (u_asc - 0.1))
            k = (u - u_owl) / md
            if k >= 1:
                return owl
            return morph[min(len(morph) - 1, int(k * len(morph)))]
        S.dyn = dyn
        S.cam = ch5_safe_cam(_cam([(0.0, (1.0, 1000, 540)), (u_pick - 0.3, (1.25, xp + 150, 520)),
                      (u_eat, (1.6, xp + 170, 520)), (u_7 + 0.6, (1.65, xp + 180, 525)),
                      (u_wit + 0.2, (1.15, TX + 60, 540)), (u_owl, (1.35, TX + 220, 530)),
                      (S.dur, (1.5, xa - 40, 520))]), sk.items, S.dur)
    sh(TM.ps(50) - 0.25, d_garden, '111-112 the garden: seven seeds; Ascalaphus made an owl', 58)

    # ------------------------------------------------------------ 113 Jupiter between Ceres and Dis
    def d_jupiter(S):
        sk, t = S.sk, S.t
        fr = St.set_frieze(sk, 'band', pre=True, x0=-500, width=3000, layer=0)
        u_j = t(TM.w(51, 'Jupiter divides'))
        u_b = t(TM.w(51, "both of Ovid's"))
        i0 = len(sk.items)
        cast.frieze_figure(sk, 'ceres', 520, fr=fr, f=1, t0=0.0)
        _fit(sk, i0, 0.1, 1.2)
        ch5_snap_fills(sk, i0)
        i0 = len(sk.items)
        ch5_frieze_dis(sk, 1430, fr, f=-1, t0=0.0)
        _fit(sk, i0, 0.5, 1.6)
        ch5_snap_fills(sk, i0)
        i0 = len(sk.items)
        cast.frieze_figure(sk, 'jupiter', 960, fr=fr, f=1, t0=0.0)
        _fit(sk, i0, max(1.0, u_j - 0.1), max(1.0, u_j - 0.1) + 1.1)
        ch5_snap_fills(sk, i0)
        ov = Sketch(6)
        C.caption(ov, 'in both poems', x=130, y=957, size=40, t0=u_b + 0.1, dur=0.6,
                  sub='Metamorphoses, Book 5 · Fasti, Book 4')
        cam = _cam([(0.0, (1.0, 975, 540)), (S.dur, (1.06, 975, 522))])     # the frieze stays clear of the caption
        S.cam = cam
        S.dyn = ch5_overlay(ov, cam)
    sh(TM.ps(51) - 0.25, d_jupiter, '113 Jupiter enthroned between Ceres and Dis', 59)

    # ------------------------------------------------------------ 114 the year in halves
    def d_halves(S):
        sk, t = S.sk, S.t
        ch5_wheel_ring(sk, PRE)
        u_m = t(TM.w(51, 'six months with'))
        u_h = t(TM.w(51, 'six with her husband'))
        u_sf = t(TM.w(51, 'So far as'))
        u_six = t(TM.w(51, 'the six months begin'))
        sk.at(max(0.3, u_m + 0.05))
        C._text(sk, 'six months with her mother', WCX, WCY - WR - 56, size=46, font='serif_i', dur=0.7)
        sk.at(u_h + 0.05)
        C._text(sk, 'six with her husband', WCX, WCY + WR + 70, size=46, font='serif_i', dur=0.6)
        sk.at(u_sf)
        C._text(sk, 'Ovid, Metamorphoses 5.564–571', C.CARD_RECT[2] - 70, C.CARD_RECT[3] - 136,
                size=38, font='serif_i', anchor='rm', a=0.85, dur=0.4)
        C._text(sk, 'Fasti 4.613–614', C.CARD_RECT[2] - 70, C.CARD_RECT[3] - 90,
                size=38, font='serif_i', anchor='rm', a=0.85, dur=0.3)
        # the six months of the dark half numbered as they 'begin'
        sk.on(20)
        for k in range(6):
            a = math.radians(15 + 30 * k)
            sk.at(u_six + 0.1 + 0.18 * k)
            C._text(sk, str(k + 1), WCX + WR * 0.74 * math.cos(a), WCY + WR * 0.74 * math.sin(a), size=42,
                    font='serif_i', a=0.95, dur=0.15)
        sk.on(0)

        # the year in halves from the first frame (the cut lands on 'in halves'): the two halves wash in as the
        # first label is lettered
        def wash(u):
            return min(1.0, max(0.0, (u - 0.05) / 0.7))
        S.dyn = ch5_wheel_dyn(lambda u: 0.5, None, wash)
        S.cam = ch5_safe_cam(_cam([(0.0, (1.0, 960, 545)), (S.dur, (1.04, 960, 535))]), sk.items, S.dur)
    sh(colon_cut(51, 'in halves', 'six months with'), d_halves, '114 the year in halves: six and six', 60)

    # ------------------------------------------------------------ 115-116 THE COUNT
    def d_count(S):
        sk, t = S.sk, S.t
        G = ch5_count_table(sk, TM, S)
        t1, t2, t3, t4 = G['t']
        ym4 = G['ym4']
        u_later = t(TM.w(53, 'much later'))
        u_match = t(TM.w(53, 'to match'))
        u_6m = t(TM.w(53, "Ovid's six months"))
        sk.on(30)
        sk.at(u_later + 0.05)
        C._text(sk, 'much later', COLS[0] + 34, ym4 + 30, size=40, font='serif_i', anchor='lm', dur=0.5)
        # Ovid's two halves carried down to the six: a bracket and arrow from the 'half' cells to the last row
        ya2 = (_row_y(1)[0] + _row_y(1)[1]) / 2
        ya3 = (_row_y(2)[0] + _row_y(2)[1]) / 2
        xr = COLS[2] + 150
        sk.at(u_match + 0.05)
        sk.add(smooth((xr - 40, ya2), (xr + 30, ya2 + 10), (xr + 50, (ya2 + ya3) / 2)), w=1.6, a=0.85, dur=0.35)
        sk.add(smooth((xr - 40, ya3), (xr + 30, ya3 - 6), (xr + 50, (ya2 + ya3) / 2)), w=1.6, a=0.85, dur=0.3)
        A = smooth((xr + 50, (ya2 + ya3) / 2), (xr + 120, ya3 + 40), (xr + 110, ym4 - 62), (xr + 66, ym4 - 36))
        sk.add(A, w=1.8, dur=0.6)
        d = A[-1] - A[-4]
        d = d / (np.hypot(*d) + 1e-9)
        n = np.array([-d[1], d[0]])
        tip = A[-1]
        sk.add(poly(tip - d * 16 + n * 9, tip, tip - d * 16 - n * 9), w=1.8, dur=0.15)
        sk.at(u_6m + 0.1)
        C._text(sk, 'six months', COLS[2] + 22, ym4, size=46, font='serif_i', anchor='lm', dur=0.5)
        sk.on(0)
        # the whole table always in view (lettering readable at full frame); a band of ochre settles on the row
        # being read, and the camera leans gently toward it
        S.dyn = ch5_row_band([t1, t2, t3, t4], until=u_match)
        r = [(_row_y(k)[0] + _row_y(k)[1]) / 2 for k in range(4)]
        S.cam = ch5_safe_cam(_cam([(0.0, (1.0, 960, 540)), (t1 - 0.3, (1.012, 960, 532)), (t1 + 0.5, (1.02, 960, 520)),
                                   (t2 + 0.5, (1.02, 960, 535)), (t3 + 0.5, (1.02, 960, 550)), (t4 + 0.5, (1.03, 960, 565)),
                                   (u_match, (1.0, 960, 545)), (S.dur, (1.02, 965, 548))]), sk.items, S.dur)
    sh(TM.ps(52) - 0.25, d_count, '115-116 THE COUNT: one, seven, three; six has no ancient source', 61)

    # ------------------------------------------------------------ 117 Hawthorne, 1853
    def d_hawthorne(S):
        sk, t = S.sk, S.t
        bx, by, bw, bh = 640, 540, 440, 580
        C.book_cover(sk, bx, by, bw, bh, (), style='victorian', col=WINE, t0=0.0, dur=0.7)
        u_cb = t(TM.w(53, "a children's book"))
        u_53 = t(TM.w(53, 'eighteen fifty-three'))
        u_nh = t(TM.w(53, 'Nathaniel'))
        u_tt = t(TM.w(53, 'Tanglewood Tales'))
        ox, oy = bx + bw * 0.02, by - bh * 0.06
        sk.on(10)
        sk.at(u_tt + 0.05)
        C._text(sk, 'Tanglewood', ox, oy - 22, size=34, font='serif_b', dur=0.4)
        C._text(sk, 'Tales', ox, oy + 22, size=34, font='serif_b', dur=0.3)
        sk.at(u_nh + 0.05)
        C._text(sk, 'Nathaniel Hawthorne', ox, by + bh / 2 - bw * 0.11 - 30, size=30, font='serif_i', dur=0.4)
        # the lettering at the right
        xr = 1060
        sk.at(u_cb + 0.05)
        C._text(sk, "a children's book", xr, 380, size=48, font='serif_i', anchor='lm', a=0.92, dur=0.6)
        sk.at(u_53 + 0.05)
        C._text(sk, '1853', xr, 480, size=72, font='serif', anchor='lm', dur=0.5)
        C.red_rule(sk, xr + 70, 532, w=110, t0=u_53 + 0.4, dur=0.3)
        sk.at(u_nh + 0.05)
        C._text(sk, 'Nathaniel Hawthorne', xr, 610, size=46, font='serif', anchor='lm', dur=0.6)
        sk.at(u_tt + 0.05)
        C._text(sk, 'Tanglewood Tales', xr, 672, size=44, font='serif_i', anchor='lm', dur=0.5)
        sk.on(0)
        S.cam = ch5_safe_cam(_cam([(0.0, (1.0, 980, 545)), (S.dur, (1.1, 940, 535))]), sk.items, S.dur)
    sh(cut_at(53, 'The earliest clear case'), d_hawthorne, "117 Hawthorne's Tanglewood Tales, 1853", 62)

    # ------------------------------------------------------------ 118-119 tidy: six seeds, six months; five go
    def d_tidy(S):
        sk, t = S.sk, S.t
        bk = C.picture_book(sk, 960, 545, s=1.45, open=True, t0=PRE, dur=1.0, cover_col=WINE)
        lx0, ly0, lx1, ly1 = bk['left']
        rx0, ry0, rx1, ry1 = bk['right']
        u_not = t(TM.w(54, 'The oldest version is not'))
        u_nt = t(TM.w(54, 'not tidy'))
        ys = np.linspace(ly0 + 105, ly1 - 40, 6)
        xs_ = (lx0 + lx1) / 2 + 40
        xm = (rx0 + rx1) / 2 - 40
        sk.on(10)
        sk.at(0.4)
        C._text(sk, 'six seeds', xs_, ly0 + 44, size=42, font='serif_i', a=0.92, dur=0.5)
        C._text(sk, 'six months', xm, ry0 + 44, size=42, font='serif_i', a=0.92, dur=0.5)
        seeds, appear = [], []
        rng = np.random.default_rng(31)
        for k, y in enumerate(ys):
            tt = 0.5 + 0.22 * k
            sk.at(tt)
            P = C._aril_shape(xs_, y, 1.05, rng, ang=rng.uniform(-0.3, 0.3))
            sk.add(C._close(P), w=1.4, a=0.35, wob=0.1, dur=0.15)
            seeds.append(dict(c=(xs_, y), poly=P, s=1.05))
            appear.append(tt + 0.05)
            # the moon of each month
            sk.at(tt + 0.1)
            sk.add(ell(xm, y, 24, 24, -90, 4), w=1.6, dur=0.25)
            dk = np.vstack([arc(xm, y, 24, 24, 90, 270, 16), arc(xm + 10, y, 12, 24, 270, 90, 16)])
            sk.wash(dk, UMBERW, a=0.5, dur=0.4)
        sk.on(0)
        lines = [np.array([(xs_ + 30, y), (xm - 34, y)]) for y in ys]
        lt = [1.9 + 0.22 * k for k in range(6)]
        sd = C.seed_dyn(seeds, appear, fade_at=u_nt, fade_d=1.0, keep=(0,), L=20, ghost_a=0.25)

        def dyn(u):
            its = sd(u)
            for k, (Pl, t0_) in enumerate(zip(lines, lt)):
                if u < t0_:
                    continue
                f = min(1.0, (u - t0_) / 0.35)
                a = 0.85
                if k != 0 and u > u_nt:
                    a *= max(0.0, 1 - (u - u_nt) / 1.0)
                if a > 0.01:
                    its.append(('s', ink2.cut(Pl, f) if f < 1 else Pl, 1.5, a, 15))
            return its
        S.dyn = dyn
        S.cam = ch5_safe_cam(_cam([(0.0, (1.0, 960, 545)), (u_not, (1.04, 960, 545)), (S.dur, (1.3, 900, ys[0] + 60))]),
                             sk.items, S.dur)
    sh(TM.ps(54) - 0.25, d_tidy, '118-119 tidy: six seeds to six months; five go', 63)

    # ------------------------------------------------------------ 120 one seed, a third of every year, for ever
    def d_third(S):
        sk, t = S.sk, S.t
        ch5_wheel_ring(sk, PRE, ticks=False)
        u_one = max(0.25, t(TM.w(54, 'One seed')))
        u_th = t(TM.w(54, 'a third of every year'))
        u_ev = t(TM.w(54, 'for ever'))
        sk.at(u_one + 0.05)
        C._text(sk, 'one seed', WCX, WCY - WR - 56, size=46, font='serif_i', dur=0.5)
        sk.at(u_th + 0.1)
        C._text(sk, 'a third of every year', WCX, WCY + WR + 70, size=46, font='serif_i', dur=0.6)
        C._text(sk, 'Hymn to Demeter 372; 445–447', C.CARD_RECT[2] - 70, C.CARD_RECT[3] - 92, size=38,
                font='serif_i', anchor='rm', a=0.85, dur=0.4)
        rng = np.random.default_rng(77)
        base_shape = C._aril_shape(0, 0, 1.5, rng, 0.0)

        def ang(u):
            return 0.0 if u < u_ev else -14.0 * (u - u_ev) * min(1.0, (u - u_ev) / 1.0 + 0.3)

        def wash(u):
            return min(1.0, max(0.0, (u - u_th) / 0.8))
        wd = ch5_wheel_dyn(lambda u: 1 / 3, ang, wash, ticks=True)

        def dyn(u):
            its = wd(u)
            if u >= u_one:
                a = math.radians(90 + ang(u))
                c = (WCX + WR * 0.56 * math.cos(a), WCY + WR * 0.56 * math.sin(a))
                P = rot(base_shape, (0, 0), math.radians(ang(u)) - 0.3) + c
                r = min(1.0, (u - u_one) / 0.3)
                its.append(('q', P, r, 20))
                its.append(('s', C._close(P), 2.0, 0.85 * r, 20))
                its.append(('f', ellpoly(c[0] - 7, c[1] - 12, 4, 6, 10), r, 21))
            return its
        S.dyn = dyn
        S.cam = ch5_safe_cam(_cam([(0.0, (1.06, 960, 540)), (S.dur, (1.0, 960, 545))]), sk.items, S.dur)
    sh(cut_at(54, 'One seed'), d_third, '120 one seed: a third of every year, for ever', 64)

    # ------------------------------------------------------------ 121-122 Hades softens: Claudian, Hawthorne
    def d_soften(S):
        sk, t = S.sk, S.t
        ch5_tl_base(sk, 'ovid_only')
        u_400 = t(TM.w(55, 'Around the year'))
        u_cl = t(TM.w(55, 'Claudian'))
        u_dry = t(TM.w(55, 'has him dry'))
        u_hw = t(TM.w(55, "Hawthorne's Proserpina"))
        u_q = t(TM.w(55, 'some very good qualities'))
        C.tl_line(sk, XO, XC + 40, t0=0.3, dur=max(1.2, u_400 - 0.4))
        ch5_tl_tick(sk, XC, u_400 + 0.1)
        ch5_tl_lines(sk, XC, ['Claudian', 'c. 400 CE'], [u_cl + 0.05, u_400 + 0.2], leader_t=u_400 + 0.1)
        # the vignette in frieze style: the dark god dries her tears with his cloak
        vx, vy0, vy1, vw = XC + 10, 660, 960, 400
        fr = ch5_vignette(sk, vx, vy0, vy1, vw, u_dry - 0.3, 0.8, L=40, scale=0.72)
        i0 = len(sk.items)
        St.frieze_figure(sk, 'dis_consoling', XC + 30, fr=fr, t0=0.0)
        _fit(sk, i0, u_dry + 0.4, u_dry + 1.4)
        sk.on(0)
        # the line runs on toward Hawthorne as soon as Claudian's sentence ends (no still hold before the next name)
        u_cs = t(TM.we(55, 'courtly speech'))
        u_cf = max(u_dry + 1.5, t(TM.w(55, 'and comfort her')))
        C.tl_line(sk, XC + 40, XW + 160, t0=u_cf, dur=max(1.0, u_hw - u_cf - 0.1))
        ch5_tl_tick(sk, XW, u_hw + 0.05)
        ch5_tl_lines(sk, XW, ['Hawthorne', '1853', 'Tanglewood Tales'], [u_hw + 0.1, u_hw + 0.25, u_hw + 0.4],
                     leader_t=u_hw + 0.05)
        sk.at(u_q + 0.05)
        C._text(sk, '“some very good qualities”', XW, TY + 150, size=50, font='serif_i', dur=0.9)
        C._text(sk, 'Proserpina, of the king', XW, TY + 210, size=40, font='serif_i', a=0.85, dur=0.4)
        # from Ovid on to Claudian, close on the vignette, then back to hold Ovid, Claudian and Hawthorne together;
        # ch5_safe_cam keeps every word (and the vignette) inside the safe area
        # (zoom never above 1 and no vertical move: the timeline's meander bands stay whole, never a cut strip)
        S.cam = ch5_safe_cam(_cam([(0.0, (1.0, 2330, 540)), (0.6, (1.0, 2330, 540)),
                                   (u_400 + 0.4, (1.0, XC - 200, 540)),
                                   (u_dry + 0.2, (1.0, XC - 60, 540)), (u_cf, (1.0, XC - 50, 540)), (u_hw - 0.2, (1.0, XC + 120, 540)),
                                   (u_hw + 0.6, (1.0, (XO + XW) / 2 + 80, 540)), (S.dur, (1.0, (XO + XW) / 2 + 90, 540))]),
                             sk.items, S.dur, extra=[(u_dry - 0.3, (vx - vw / 2, vy0, vx + vw / 2, vy1))])
    sh(TM.ps(55) - 0.25, d_soften, '121-122 Hades softens: Claudian c. 400, Hawthorne 1853', 65)

    # ------------------------------------------------------------ 123 dread Persephone, ruling the dead
    def d_queen(S):
        sk, t = S.sk, S.t
        A = St.set_underworld(sk, 'hall', pre=True, x0=0, width=2400, layer=0)
        tx = 2400 * 0.66
        floor = A['floor']
        dais = floor - 44
        sq = 1.55
        sk.on(20)
        sk.at(PRE)
        F = cast.persephone_front(expr='calm')
        cast.put(sk, F, tx, dais, s=sq, f=1)
        hx, hy = cast.anchor(F, 'head', tx, dais, s=sq, f=1)
        sk.on(0)
        u_dr = t(TM.w(56, 'dread Persephone'))
        ov = Sketch(8)
        ov.on(76)
        ov.at(u_dr)
        ov.glow(np.array([(60, 880), (560, 880), (560, 1030), (60, 1030)]), a=0.9, dur=0.5)
        ov.on(80)
        C.caption(ov, '‘dread Persephone’', x=110, y=962, size=44, t0=u_dr + 0.05, dur=0.7, sub='Homer, Odyssey',
                  lift=1.0)
        # fix round 3: she is framed whole, crown to footstool, from the first frame (the old opening on her feet
        # showed a headless queen for a second), then the camera closes in on her face as she is named
        hf = dais - 330 * sq          # the sceptre's top
        z0 = min(1.45, 1080 * 0.86 / (dais + 30 - hf))
        cam = _cam([(0.0, (z0, tx, (hf + dais + 30) / 2)), (max(0.5, u_dr - 0.9), (z0 * 1.04, tx - 10, (hf + dais + 30) / 2 + 10)),
                    (u_dr + 0.4, (1.6, tx - 40, hy + 120)),
                    (S.dur, (1.5, tx - 60, hy + 140))])
        S.cam = cam
        fl = A['dyn']['flames']
        S.dyn = _dyns(lambda u: fl(u), ch5_overlay(ov, cam))
        S.night = A['night']
    sh(TM.ps(56) - 0.25, d_queen, '123 dread Persephone, queen of the dead', 66)

    # ------------------------------------------------------------ 124 the picture book, once more: ours, not theirs
    def d_book(S):
        sk, t = S.sk, S.t
        fb = C.picture_book_frame(sk, t0=PRE, dur=1.0)
        x0, y0, x1, y1 = fb['inner']
        u_ours = t(TM.w(56, 'ours and not'))
        gy = y1 - 70
        i_bk = len(sk.items)
        sk.on(4)
        sk.at(0.05)
        # 'the dark' as the storybook paints it: a soft umber wash, a floor, two columns, the fruit tree
        sk.wash(np.array([(x0 + 10, y0 + 10), (x1 - 10, y0 + 10), (x1 - 10, y1 - 10), (x0 + 10, y1 - 10)]), UMBERW,
                a=0.32, dur=1.0)
        sk.add(seg((x0 + 20, gy), (x1 - 20, gy)), w=2.2, dur=0.4)
        for cx_ in (x0 + 170, x1 - 170):
            St.column(sk, cx_, gy, 560, r=26, order='doric', wa=0.3)
        St.pomegranate_tree(sk, x1 - 330, gy, 1.1)
        _fit(sk, i_bk, 0.05, 1.1)
        sk.on(20)
        i1 = len(sk.items)
        Hf = cast.hades('seated_soft')
        cast.put(sk, Hf, 790, gy, s=1.55, f=1)
        _fit(sk, i1, 0.9, 1.9)
        sk.on(40)
        i1 = len(sk.items)
        Pf = cast.persephone('hold_fruit', expr='smile')
        cast.put(sk, Pf, 1160, gy, s=1.55, f=-1)
        _fit(sk, i1, 1.7, 2.7)
        # the storybook's lighter line
        sk.items[i_bk:] = [(it[0], it[1], it[2] * 0.78) + tuple(it[3:]) if it[0] in ('s', 'r') else it
                           for it in sk.items[i_bk:]]
        sk.on(60)
        C.book_stack(sk, 2260, 990, n=7, s=0.95, t0=u_ours - 0.4, dur=1.4, seed=5)
        sk.on(0)
        S.cam = _cam([(0.0, (1.12, 960, 545)), (u_ours - 0.9, (1.05, 975, 545)), (u_ours + 1.0, (0.74, 1200, 560)),
                      (S.dur, (0.71, 1220, 560))])
    sh(cut_at(56, 'But a Persephone'), d_book, '124 the picture book once more: ours, not theirs', 67)

    # ------------------------------------------------------------ p57, while myth.CHAPTERS puts card VI before p58
    # (the plan opens Chapter VI at p57; ch6.py draws these two shots itself once the card moves to p57)
    k6 = min(k for k, v in myth.CHAPTERS.items() if v == 'VI')
    if k6 > 57:
        def d_promise(S):
            C.quote_card(S.sk, ['Happy is he among men upon earth', 'who has seen these mysteries'],
                         'Homeric Hymn to Demeter 480–482', 'Hugh G. Evelyn-White', t0=0.1, dur=min(5.0, S.dur * 0.6))
            S.cam = drift(1.0, (960, 540), 1.05, (960, 520), S.dur)
        sh(TM.ps(57) - 0.25, d_promise, '125 Hymn 480: happy is he who has seen (p57)', 68)

        def d_gloom(S):
            an = St.set_underworld(S.sk, 'gloom', pre=True, layer=0, lamps=True)
            lit = an.get('lit', (1400, 800))
            S.sk.at(0.6)
            for i, (dx, v) in enumerate(((-110, 0), (0, 1), (110, 2))):
                S.sk.on(30 + 12 * i)
                cast.put(S.sk, cast.girl('torch' if i == 1 else 'stand', role='initiate', variant=v), lit[0] + dx,
                         lit[1], 0.42, 1)
            mist = an['dyn'].get('mist')
            fl = an['dyn'].get('flames')
            S.dyn = lambda u: (mist(u) if mist else []) + (fl(u) if fl else [])
            S.cam = drift(1.0, (760, 560), 1.08, (lit[0] - 200, lit[1] - 160), S.dur)
            S.night = an.get('night', 0.75)
        sh(cut_at(57, 'Whoever has not'), d_gloom, '126 darkness and gloom (p57)', 69)

    return out
