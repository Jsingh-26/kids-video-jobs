"""Myths in Ink, film 3 (Isis and Osiris): CHAPTER II "The Chest", voice parts p18-p29.

Plutarch's telling on paper (Greek key strip along the bottom, tag PLUTARCH): the seventy-two close round Set (p18), the
king walks home past them, the feast and the chest carried in (p19), Set's joke (p20, Babbitt's words lettered on a
slip as they are read), the guests try the chest, Osiris lies down, the conspirators run in and the LID COMING DOWN IS
THE CUT (p21; no figure is ever shown inside), nails and molten lead on the seam (ochre, never red), the chest down
the river with the FIRST BLUE LINE under it (p22), the Tanitic mouth and the date. Then the turn (p23): the banquet
page is wiped by raking light into bare limestone; the desk crosses out BANQUET, PARTY GAME, CHEST. The wall (tag
PYRAMID TEXTS): Osiris lying at Nedyt (p24), the map with Nedyt? near Abydos, the gods finding him and the trial of Set
(p25). The Shabaka Stone (tag SHABAKA STONE) and the flood rising in blue (p26). The film's own voice (no tag): the
mourning, the wrapping and the waking, then THE EMPTY REGISTER named, with an unused chisel (p27); Ikhernofret's stela
opening into a festival frieze with a blank stretch where the death would be (p28); the desk's question (p29) and the
chest at sea on the blue line, drifting north.

Every time comes from the voice through TM (TM.ps / TM.w / TM.we / TM.sent_end), never fixed seconds.
Helpers made here (prefixed ch2_): ch2_hud / ch2_hud_dyn (screen-fixed overlay: the source tag, the Greek key strip,
quote slips; they stay put while the camera moves), ch2_slip (a quote on a small paper slip, lettered as it is read),
ch2_static / ch2_move (finished drawings as dynamic items), ch2_wipe_poly (the raking-light wipe region),
ch2_shabaka (the black stone, drawn), ch2_chisel, ch2_frieze (the Abydos festival frieze in sunk relief),
ch2_fragment (a broken limestone fragment), ch2_tagcard (a pinned label crossed out).
"""
import math
import numpy as np
import ink2
from ink2 import seg, poly, arc, ellpoly, smooth, at_time, Sketch, GLOW
import myth
from myth import Shot, drift, env, ss
import cards as C
import cards_eg as CE
import sets as S2
import sets_eg as SE
import cast_eg as CA
import props_eg as PR
import wall as WL
from pal import (OCHRE, SAND, SIENNA, UMBERW, DARK, LIMESTONE, OSIRISW, LINENW, STONE, FIRE, EMBER, OLIVE)

TAU = 2 * math.pi
HUD_L = 400          # overlay layers (in front of everything)


# ======================================================================= generic helpers
def _cam(keys):
    return lambda u: env(u, keys)


def ch2_static(fn, seed=5):
    """the finished items of whatever fn(sk) draws, as dynamic items"""
    sk = Sketch(seed)
    sk.at(-50)
    fn(sk)
    return at_time(sk.items, 1e9)


def ch2_move(items, dx=0.0, dy=0.0):
    out = []
    for it in items:
        if it[0] == 't':
            p = dict(it[1]); p['x'] += dx; p['y'] += dy
            out.append(('t', p) + tuple(it[2:]))
        else:
            out.append((it[0], np.asarray(it[1], float) + (dx, dy)) + tuple(it[2:]))
    return out


def _relayer(items, L):
    if not items:
        return items
    lo = min(it[-1] for it in items)
    return [it[:-1] + (L + (it[-1] - lo),) for it in items]


def ch2_squash(items, lo, hi):
    """dynamic items moved onto layers between lo and hi, keeping their order (a figure INSIDE the chest: between
    the chest's interior, layer 150, and its front panel, layers 151-152)"""
    if not items:
        return items
    a = min(it[-1] for it in items)
    b = max(it[-1] for it in items)
    k = (hi - lo) / max(1e-6, b - a)
    return [it[:-1] + (lo + (it[-1] - a) * k,) for it in items]


def _area(P):
    P = np.asarray(P, float)
    return float(np.ptp(P[:, 0]) * np.ptp(P[:, 1]))


def _pre(sk, i0):
    myth.predrawn(sk, i0)


def _ink(sk, t0, dur, fn, layer=None):
    """run fn() with the cursor at t0 (and on layer), squeezed into [t0, t0 + dur]"""
    i0 = len(sk.items)
    L0 = sk.layer
    if layer is not None:
        sk.on(layer)
    sk.at(t0)
    r = fn()
    C._fit(sk, i0, t0, dur, stretch=False)
    sk.on(L0)
    return r


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _closed(P):
    P = np.asarray(P, float)
    return np.vstack([P, P[:1]])


# ======================================================================= the overlay (tag, key strip, slips)
def ch2_hud(tag=None, key=False, night=False, slips=(), extra=None, seed=3):
    """timed items in SCREEN coordinates: the source tag (whole from the first frame), the Greek key strip along the
    bottom while Plutarch is the teller, quote slips. night=True lifts the umber under the tag so it stays readable."""
    sk = Sketch(seed)
    sk.on(HUD_L)
    if tag:
        if night:
            sk.at(-1.0)
            sk.glow(ellpoly(300, 992, 250, 62, 28), a=0.75, dur=0.01)
        sk.at(0.0)
        CE.ink_tag(sk, tag, t0=0.0)
    if key:
        sk.at(-5.0)
        i0 = len(sk.items)
        if night:
            sk.glow(_rect(40, 1030, 1880, 1076), a=0.55, dur=0.01)
        S2.meander(sk, 60, 1860, 1040, h=18, w=1.6, a=0.85)
        _pre(sk, i0)
    for sl in slips:
        ch2_slip(sk, **sl, night=night)
    if extra:
        extra(sk)
    return myth.soften_fades(sk.items)


def ch2_hud_dyn(items, cam):
    """u -> the overlay items at u mapped into the world for the camera at u (they stay fixed on the screen)"""
    def dyn(u):
        z, cx, cy = cam(u) if callable(cam) else cam
        c = np.array([cx, cy])
        o = np.array([960.0, 540.0])
        out = []
        for it in at_time(items, u):
            if it[0] == 't':
                pay = dict(it[1])
                pay['x'] = cx + (pay['x'] - 960) / z
                pay['y'] = cy + (pay['y'] - 540) / z
                pay['size'] = pay['size'] / z
                pay['track'] = pay.get('track', 0) / z
                out.append(('t', pay) + tuple(it[2:]))
                continue
            P = (np.asarray(it[1], float) - o) / z + c
            if it[0] in ('s', 'r'):
                out.append((it[0], P, it[2] / z) + tuple(it[3:]))
            else:
                out.append((it[0], P) + tuple(it[2:]))
        return out
    return dyn


def ch2_slip(sk, lines, ref, times, translator=CE.TR_PLU, cy=None, y0=58, size=60, t_on=None, night=False,
             quotes=True, rule_under=None):
    """a quotation on a small paper slip (screen coords): the slip appears at t_on (default the first line's time),
    each line appears whole and fast at its time; reference + translator lower right with the blue rule under them.
    rule_under: (line index, word) -> a thin blue line under that word (the flood motif in 'his new water')."""
    lines = list(lines)
    if quotes:
        lines[0] = '\u2018' + lines[0]
        lines[-1] = lines[-1] + '\u2019'
    t_on = times[0] - 0.15 if t_on is None else t_on
    ws = [C.tw(l, size, 'serif_i') for l in lines]
    rs = 34
    rtxt = ref + ', ' + translator
    rw = C.tw(rtxt, rs, 'serif_i')
    W_ = max(max(ws), rw) + 110
    lh = size * 1.22
    Hh = len(lines) * lh + 34 + rs + 34
    x0, x1 = 960 - W_ / 2, 960 + W_ / 2
    y1 = y0 + Hh
    L = sk.layer
    sk.at(t_on)
    if night:
        sk.glow(_rect(x0 - 30, y0 - 24, x1 + 30, y1 + 24), a=0.92, dur=0.3)
    sk.items.append(('f', _rect(x0, y0, x1, y1), 1.0, L, t_on, 0.3))
    sk.items.append(('w', _rect(x0, y0, x1, y1), tuple(LINENW), 0.35, L, t_on, 0.3))
    for k, (a, w) in enumerate(((0, 1.6), (7, 0.9))):
        sk.items.append(('s', _closed(_rect(x0 + a, y0 + a, x1 - a, y1 - a)), w, 0.9, L + 0.2, t_on, 0.25))
    for k, (l, t) in enumerate(zip(lines, times)):
        y = y0 + 30 + lh * (k + 0.5)
        pay = dict(txt=l, x=960, y=y, size=size, font='serif_i', anchor='mm', red=False, track=0)
        sk.items.append(('t', pay, 1.0, L + 0.5, t, 0.3))
        if rule_under and rule_under[0] == k:
            i = l.find(rule_under[1])
            if i >= 0:
                xa = 960 - ws[k] / 2 + C.tw(l[:i], size, 'serif_i')
                xb = xa + C.tw(rule_under[1], size, 'serif_i')
                sk.items.append(('r', ink2.wave(xa, xb, y + size * 0.42, 2.0, 60), 3.0, 1.0, L + 0.5,
                                 t + 0.5, 0.6))
    yr = y1 - 34 - rs / 2
    tr = times[-1] + 0.2
    pay = dict(txt=rtxt, x=x1 - 40, y=yr, size=rs, font='serif_i', anchor='rm', red=False, track=0)
    sk.items.append(('t', pay, 0.95, L + 0.5, tr, 0.3))
    sk.at(tr + 0.2)
    CE.blue_rule(sk, x1 - 40 - rw / 2, yr + 26, w=min(160, rw * 0.5), t0=tr + 0.2, dur=0.3)
    sk.on(L)
    return (x0, y0, x1, y1)


def _finish(S, hud, *dyns):
    hd = ch2_hud_dyn(hud, S.cam)

    def dyn(u):
        out = hd(u)
        for d in dyns:
            out = out + list(d(u))
        return out
    S.dyn = dyn


def _flames(an):
    f = an.get('dyn', {}).get('flames')
    return (lambda u: f(u)) if f else (lambda u: [])


# ======================================================================= small drawings of this chapter
def ch2_tagcard(sk, txt, x, y, t0, t_cross, ang=0.0):
    """a pinned paper label with a word in capitals; an ink stroke crosses it out at t_cross"""
    size = 42
    w = C.tw(txt, size, 'serif', size * 0.14) + 50
    h = 86
    P = _rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    P = ink2.rot(P, (x, y), ang)
    L = sk.layer
    sk.items.append(('f', P, 1.0, L, t0, 0.2))
    sk.items.append(('w', P, tuple(LINENW), 0.5, L, t0, 0.2))
    sk.items.append(('s', _closed(P), 1.6, 0.9, L + 0.2, t0, 0.25))
    pin = (x, y - h / 2 + 12)
    sk.items.append(('k', ellpoly(pin[0], pin[1], 6, 6, 12), 0.9, L + 0.3, t0 + 0.1, 0.1))
    pay = dict(txt=txt, x=x, y=y + 4, size=size, font='serif', anchor='mm', red=False, track=size * 0.14)
    sk.items.append(('t', pay, 1.0, L + 0.4, t0 + 0.1, 0.3))
    a = np.array([x - w / 2 - 14, y + 16]); b = np.array([x + w / 2 + 14, y - 12])
    sk.items.append(('s', sk.wobble(seg(a, b), 1.2), 4.2, 0.95, L + 0.6, t_cross, 0.35))


def ch2_fragment(sk, cx, cy, r, t0, dur=0.8, seed=4):
    """a broken limestone fragment, blank: a jagged outline, limestone wash, a little raking shade"""
    rng = np.random.default_rng(seed)
    n = 11
    ang = np.linspace(0, TAU, n, endpoint=False) + rng.uniform(-0.15, 0.15, n)
    rr = r * rng.uniform(0.78, 1.08, n)
    P = np.stack([cx + rr * np.cos(ang) * 1.15, cy + rr * np.sin(ang)], 1)
    L = sk.layer
    sk.items.append(('f', P, 1.0, L, t0, 0.3))
    sk.items.append(('w', P, tuple(LIMESTONE), 0.95, L, t0, dur * 0.5))
    sk.items.append(('w', P, tuple(SAND), 0.35, L + 0.1, t0 + dur * 0.3, dur * 0.5))
    sk.items.append(('s', _closed(P), 2.0, 0.95, L + 0.3, t0, dur * 0.6))
    # the broken edge's thickness: a darker band on the lower right
    Q = np.vstack([P[2:6], (P[5:1:-1] + (10, 12))])
    sk.items.append(('w', Q, tuple(UMBERW), 0.45, L + 0.2, t0 + dur * 0.5, dur * 0.4))
    return P


def ch2_chisel(sk, x, y, s, t0, dur=0.6):
    """a stone-cutter's copper chisel and a wooden mallet lying on the floor (side view), unused"""
    L = sk.layer
    sk.at(t0)
    # chisel: a long bar with a flared edge
    bar = np.array([(x - 150 * s, y - 8 * s), (x + 60 * s, y - 8 * s), (x + 92 * s, y - 13 * s), (x + 92 * s, y),
                    (x + 60 * s, y - 2 * s), (x - 150 * s, y - 2 * s)])
    sk.items.append(('f', bar, 1.0, L, t0, 0.2))
    sk.items.append(('w', bar, tuple(OCHRE), 0.55, L, t0, dur * 0.5))
    sk.items.append(('s', _closed(bar), 1.8, 1.0, L + 0.2, t0, dur * 0.5))
    # mallet: a rounded club head and handle
    mx = x - 330 * s
    head = smooth((mx - 70 * s, y - 2 * s), (mx - 74 * s, y - 40 * s), (mx - 40 * s, y - 52 * s),
                  (mx + 30 * s, y - 34 * s), (mx + 56 * s, y - 20 * s), (mx + 52 * s, y - 4 * s), (mx - 70 * s, y - 2 * s))
    hand = _rect(mx + 50 * s, y - 14 * s, mx + 190 * s, y - 2 * s)
    sk.items.append(('f', head, 1.0, L, t0 + dur * 0.3, 0.2))
    sk.items.append(('w', head, tuple(SIENNA), 0.45, L, t0 + dur * 0.3, dur * 0.4))
    sk.items.append(('s', _closed(head), 1.8, 1.0, L + 0.2, t0 + dur * 0.3, dur * 0.4))
    sk.items.append(('f', hand, 1.0, L - 0.1, t0 + dur * 0.5, 0.2))
    sk.items.append(('w', hand, tuple(SIENNA), 0.4, L - 0.1, t0 + dur * 0.5, dur * 0.3))
    sk.items.append(('s', _closed(hand), 1.6, 1.0, L + 0.1, t0 + dur * 0.5, dur * 0.4))


def ch2_shabaka(sk, cx, cy, w, h, t0, dur=2.0, seed=6):
    """the Shabaka Stone, drawn: a dark rectangular slab whose ruled text lines (EMPTY: nothing written) show as pale
    incisions between the dark bands, the worn centre where it was later used as a millstone (lighter, radial
    grooves round a square socket)"""
    rng = np.random.default_rng(seed)
    L = sk.layer
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    P = np.array([(x0, y0 + 6), (x0 + w * 0.4, y0), (x1, y0 + 4), (x1 - 3, y1 - 14), (x1 - w * 0.12, y1),
                  (x0 + 8, y1 - 3)])
    sk.items.append(('f', P, 1.0, L, t0, 0.3))
    sk.items.append(('w', P, tuple(STONE), 0.5, L, t0, dur * 0.3))
    rx, ry = w * 0.21, h * 0.3
    nl = 16
    gap = 3.0
    band = (h - 24) / nl
    for k in range(nl):
        ya = y0 + 12 + band * k + gap / 2
        yb = ya + band - gap
        ym = (ya + yb) / 2
        tk = t0 + dur * (0.15 + 0.4 * k / nl)
        dy = (ym - cy) / ry
        pieces = [(x0 + 6, x1 - 6)]
        if abs(dy) < 1:
            hw = rx * math.sqrt(1 - dy * dy)
            pieces = [(x0 + 6, cx - hw), (cx + hw, x1 - 6)]
        for xa, xb in pieces:
            if xb - xa > 4:
                Q = _rect(xa, ya, xb, yb)
                sk.items.append(('w', Q, tuple(OSIRISW), 0.85, L + 0.1, tk, 0.3))
    sk.items.append(('s', _closed(P), 2.4, 1.0, L + 0.4, t0, dur * 0.3))
    # the worn centre: lighter stone, radial grooves, the square socket
    sk.items.append(('w', ellpoly(cx, cy, rx, ry, 48), tuple(UMBERW), 0.45, L + 0.15, t0 + dur * 0.6, dur * 0.2))
    sk.items.append(('s', ink2.ell(cx, cy, rx, ry), 1.4, 0.8, L + 0.3, t0 + dur * 0.6, dur * 0.15))
    for k in range(18):
        a = TAU * k / 18 + rng.uniform(-0.05, 0.05)
        A = (cx + 0.2 * rx * math.cos(a), cy + 0.2 * ry * math.sin(a))
        B = (cx + 0.92 * rx * math.cos(a), cy + 0.92 * ry * math.sin(a))
        sk.items.append(('s', seg(A, B), 1.3, 0.75, L + 0.3, t0 + dur * (0.72 + 0.18 * k / 18), 0.1))
    sq = _rect(cx - rx * 0.14, cy - rx * 0.14, cx + rx * 0.14, cy + rx * 0.14)
    sk.items.append(('k', sq, 0.9, L + 0.35, t0 + dur * 0.92, 0.1))
    return (x0, y0, x1, y1)


def ch2_wipe_poly(k, rect=(-80, -80, 2000, 1160), slope=0.8):
    """the part of rect with x + slope * y <= k (the raking light comes from the upper left)"""
    x0, y0, x1, y1 = rect
    R = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    f = lambda p: p[0] + slope * p[1] - k
    out = []
    for i in range(4):
        a, b = R[i], R[(i + 1) % 4]
        fa, fb = f(a), f(b)
        if fa <= 0:
            out.append(a)
        if (fa < 0) != (fb < 0):
            q = fa / (fa - fb)
            out.append((a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q))
    return np.array(out, float) if len(out) >= 3 else None


# the festival frieze (p28) in sunk relief: procession with the god's portable boat, the mock fight, a blank, burial
def ch2_frieze(sk, x0, x1, top, base, t0, dur, seed=2):
    H = (base - top) * 0.8
    out = {}
    wd = WL.wall_slab(sk, (x0, top - 70, x1, base + 70), t0, dur * 0.15, seed=seed)
    WL.registers(sk, (x0, top - 70, x1, base + 70), 1, t0 + dur * 0.12, dur * 0.06)
    figs_proc = []
    xb = x0 + 260
    # the portable barque on its carrying poles, carried by four priests
    bx = xb + 330
    boat = WL._boat(bx, base - H * 0.55, H * 1.25, 1, z=40)
    shrine = dict(parts=[WL._part(np.array([(bx - H * 0.18, base - H * 0.63), (bx + H * 0.18, base - H * 0.63),
                                            (bx + H * 0.18, base - H * 0.93), (bx - H * 0.18, base - H * 0.93)]),
                                  45, 'wood', 'body')], details=[])
    pole = dict(parts=[WL._part(_rect(bx - H * 0.75, base - H * 0.56, bx + H * 0.75, base - H * 0.52), 38,
                                'wood', 'body')], details=[])
    carriers = [WL.eg_figure(bx + dx, base, H * 0.62, 1, 'human', None, 'm', 'carry', z=10 + 5 * k,
                             hands=((0.1, 0.13), (0.0, 0.15)))
                for k, dx in enumerate((-H * 0.55, -H * 0.2, H * 0.2, H * 0.55))]
    lead = WL.eg_figure(xb - 60, base, H * 0.95, 1, 'human', None, 'm', 'adore', z=5)
    figs_proc = [lead] + carriers + [pole, boat, shrine]
    out['proc'] = (xb - 160, bx + H * 0.9)
    # the mock fight: two pairs facing each other with sticks raised
    fx = bx + H * 1.6
    fight = []
    for k, (dx, f) in enumerate(((0, 1), (H * 0.42, -1), (H * 0.95, 1), (H * 1.37, -1))):
        fight.append(WL.eg_figure(fx + dx, base, H * 0.95, f, 'human', None, 'm', 'staff', hold='staff', z=60 + 5 * k,
                                  hands=((0.22, -0.02), (-0.06, 0.42))))
    out['fight'] = (fx - H * 0.3, fx + H * 1.7)
    # the blank stretch, then the burial procession: two men draw a sledge with the god on a bier
    gx0 = fx + H * 1.7 + 60
    gx1 = gx0 + H * 1.6
    out['blank'] = (gx0, gx1)
    sx = gx1 + H * 0.4
    pull = [WL.eg_figure(sx + H * (1.85 + 0.45 * k), base, H * 0.95, 1, 'human', None, 'm', 'walk', hold='rope',
                         z=90 + 5 * k) for k in range(2)]
    bi = WL.bier(sx + H * 0.6, base, H * 1.05, 1, z=80)
    mu = WL.mummy(sx + H * 0.6, bi['top'] - 1, H * 0.85, 1, lying=True, crown=None, z=85)
    mourner = WL.eg_figure(sx - H * 0.2, base, H * 0.9, 1, 'human', None, 'f', 'mourn', z=75)
    figs_bur = [mourner, bi, mu] + pull
    rope = [np.array([(sx + H * 1.15, base - H * 0.3), (sx + H * 1.95, base - H * 0.55)])]
    out['burial'] = (sx - H * 0.5, sx + H * 2.6)
    t = t0 + dur * 0.22
    d = dur * 0.78
    WL.sink(sk, figs_proc, t, d * 0.33)
    WL.sink(sk, fight, t + d * 0.33, d * 0.3)
    WL.sink(sk, figs_bur, t + d * 0.66, d * 0.34)
    for P in rope:
        sk.items.append(('s', P, 1.6, 0.85, sk.layer + 2.3, t + d * 0.9, 0.2))
    return out


# ======================================================================= the shots
def shots(TM):
    T = TM
    W_ = T.w
    out = []

    def add(start, draw, name, seed=7):
        out.append(Shot(start, draw, name=name, seed=seed))

    # ------------------------------------------------------------------ card
    out.append(CE.chapter_shot(T.card_start(18), None, 'II', 'The Chest'))

    # ------------------------------------------------------------------ p18 the ring of seventy-two
    st201 = T.card_end(18)

    def d201(S):
        sk = S.sk
        an = SE.set_palace(sk, 'night_empty', pre=True)
        ring_c = (960, 905)
        rings = [(8, 150, W_(18, 'the plot is ready')), (14, 270, W_(18, 'formed a group')),
                 (22, 400, W_(18, 'seventy-two in number')), (28, 540, W_(18, 'helped by a'))]
        CA.place(sk, 'set', 'speak', x=900, y=890, s=0.95, face=1, t0=-30, layer=2000)
        CA.place(sk, 'queen_byblos', 'stand', x=1030, y=890, s=0.9, face=-1, t0=S.t(W_(18, 'a visiting queen')),
                 dur=0.9, layer=1900)
        i0 = len(sk.items)
        for k, (n, r, t) in enumerate(rings):
            CA.conspirators(sk, ring_c[0], ring_c[1], s=0.62 + 0.06 * k, n=n, radius=r, t0=S.t(t) - 0.1,
                            dur=1.4, layer=40 + 30 * k)
        # ink silhouettes: fills and paper (no outline strokes) make the same picture at a fraction of the cost
        sk.items[i0:] = [(it[:2] + (1.0,) + it[3:] if it[0] == 'k' else it) for it in sk.items[i0:]
                         if it[0] == 'k' or (it[0] == 'f' and _area(it[1]) > 2500)]
        sk.on(30); sk.at(-1)
        sk.glow(ellpoly(960, 820, 520, 260, 40), a=0.55, dur=0.01)
        _pre(sk, len(sk.items) - 1)
        S.cam = _cam([(0.0, (1.85, 965, 760)), (S.t(rings[1][2]), (1.5, 962, 730)),
                      (S.t(rings[3][2]) + 1.2, (1.0, 960, 560)), (S.dur, (0.98, 960, 552))])
        S.night = 0.62
        hud = ch2_hud('PLU', key=True, night=True, slips=[dict(
            lines=['formed a group of conspirators seventy-two in number'], ref='Plutarch, Isis and Osiris 13',
            times=[S.t(W_(18, 'formed a group'))], size=60)])
        _finish(S, hud, _flames(an))
    add(st201, d201, '201 the seventy-two close round Set', 21)

    # ------------------------------------------------------------------ p18 the king walks home past them
    def d202(S):
        sk = S.sk
        an = SE.set_palace(sk, 'night_empty', pre=True)
        for k, (x, s) in enumerate(((150, 1.55), (420, 1.45), (650, 1.6))):
            CA.place(sk, 'conspirator', 'cup', x=x, y=1150, s=s, face=1, mode='ink', t0=-30, layer=200 + 20 * k)
        T1 = S.t(W_(18, 'Not one of'))
        xk = lambda u: 1780 - 520 * ss(min(1.0, u / max(1.0, S.dur)))
        walk = lambda u: CA.place_dyn(u, 'osiris', 'walk', xk(u), 880, s=0.82, face=-1, layer=120)
        S.cam = drift(1.08, (1040, 600), 1.16, (980, 610), S.dur)
        S.night = 0.66
        hud = ch2_hud('PLU', key=True, night=True)
        _finish(S, hud, walk, _flames(an))
    add(W_(18, 'Seventy-two people kept') - 0.25, d202, '202 the king walks home past them', 22)

    # ------------------------------------------------------------------ p19 the feast; the chest carried in
    def d203(S):
        sk = S.sk
        an = SE.set_palace(sk, 'night_empty', pre=True)
        CA.place(sk, 'osiris', 'recline', x=1560, y=900, s=0.86, face=-1, t0=-30, layer=60)
        tg = S.t(W_(19, 'the guests are'))
        for k, x in enumerate((230, 640, 1130)):
            CA.place(sk, 'guest', 'recline', x=x, y=900, s=0.8, face=1 if x < 960 else -1, t0=tg + 0.35 * k,
                     dur=0.8, layer=70 + 15 * k, variant=k)
        tb = S.t(W_(19, 'servants carry'))

        def load(sk_, x, y, s, face, layer):
            return PR.chest(sk_, x, y, s * 0.9, face, layer=layer, state='closed')
        frames = [ch2_static(lambda s_, st=st: CA.four_bearers(s_, 0, 1010, s=0.82, face=1, layer=150, load=load,
                                                               stride=st)) for st in (0.35, -0.35)]
        x0, x1 = -520, 860

        def bear(u):
            if u < tb:
                return []
            q = min(1.0, (u - tb) / 4.2)
            x = x0 + (x1 - x0) * (1 - (1 - q) ** 1.6)
            fr = frames[int(u / 0.32) % 2] if q < 1 else frames[0]
            return ch2_move(fr, x, 0)
        S.cam = _cam([(0.0, (1.3, 1180, 730)), (tb, (1.3, 1000, 730)), (tb + 4.5, (1.32, 820, 740)),
                      (S.dur, (1.34, 820, 740))])
        S.night = 0.64
        hud = ch2_hud('PLU', key=True, night=True)
        _finish(S, hud, bear, _flames(an))
    add(T.ps(19) - 0.25, d203, '203 the feast; the chest carried in', 23)

    # ------------------------------------------------------------------ p19 every guest crowds round
    def d204(S):
        sk = S.sk
        an = SE.set_palace(sk, 'night_empty', pre=True)
        tc = S.t(W_(19, 'every guest crowds'))
        spots = [(520, 900, 1, 'point', 0.9), (700, 895, 1, 'cup', 0.88), (1230, 895, -1, 'cup', 0.88),
                 (1420, 900, -1, 'point', 0.9), (360, 1120, 1, 'stand', 1.25), (1600, 1120, -1, 'stand', 1.25)]
        for k, (x, y, f, p, s) in enumerate(spots):
            CA.place(sk, 'guest', p, x=x, y=y, s=s, face=f, t0=tc - 0.6 + 0.28 * k, dur=0.7,
                     layer=50 + 20 * k if y < 1000 else 220 + 20 * k, variant=k % 4)
        sk.on(30); sk.at(-1)
        sk.glow(ellpoly(960, 900, 420, 160, 36), a=0.6, dur=0.01)
        _pre(sk, len(sk.items) - 1)
        PR.chest(sk, 960, 945, s=1.15, f=1, t0=-30, layer=160, state='closed')
        S.cam = drift(1.0, (960, 600), 1.3, (960, 760), S.dur)
        S.night = 0.62
        hud = ch2_hud('PLU', key=True, night=True)
        _finish(S, hud, _flames(an))
    add(W_(19, 'It is carved') - 0.25, d204, '204 the guests crowd round the chest', 24)

    # ------------------------------------------------------------------ p20 Set's joke
    def d205(S):
        sk = S.sk
        an = SE.set_palace(sk, 'night_empty', pre=True)
        PR.chest(sk, 820, 950, s=1.05, f=1, t0=-30, layer=150, state='open')
        for k, (x, f) in enumerate(((210, 1), (1700, -1))):
            CA.place(sk, 'guest', 'recline', x=x, y=905, s=0.78, face=f, t0=-30, layer=60 + 20 * k, variant=k + 1)
        for k, (x, f) in enumerate(((480, 1), (1500, -1))):
            CA.place(sk, 'guest', 'cup', x=x, y=890, s=0.82, face=f, t0=-30, layer=100 + 10 * k, variant=k + 2)
        sk.on(30); sk.at(-1)
        sk.glow(ellpoly(1000, 860, 520, 220, 36), a=0.6, dur=0.01)
        _pre(sk, len(sk.items) - 1)
        setd = lambda u: CA.place_dyn(u, 'set', 'argue', 1150, 915, s=0.98, face=-1, layer=180, period=2.6)
        q = W_(20, 'he jestingly')
        S.cam = drift(1.02, (960, 560), 1.22, (1010, 600), S.dur)
        S.night = 0.6
        hud = ch2_hud('PLU', key=True, night=True, slips=[dict(
            lines=['jestingly promised to present it to the man who should',
                   'find the chest to be exactly his length', 'when he lay down in it'],
            ref='Plutarch, Isis and Osiris 13',
            times=[S.t(q), S.t(W_(20, 'find the chest')), S.t(W_(20, 'when he lay'))], size=56)])
        _finish(S, hud, setd, _flames(an))
    add(T.ps(20) - 0.25, d205, "205 Set's joke", 25)

    # ------------------------------------------------------------------ p20 a party game; the king plays
    def d206(S):
        sk = S.sk
        an = SE.set_palace(sk, 'night_empty', pre=True)
        PR.chest(sk, 760, 950, s=1.05, f=1, t0=-30, layer=150, state='open')
        CA.place(sk, 'set', 'stand', x=520, y=905, s=0.95, face=1, t0=-30, layer=120)
        for k, (x, f, p) in enumerate(((300, 1, 'cup'), (1120, -1, 'point'))):
            CA.place(sk, 'guest', p, x=x, y=890, s=0.85, face=f, t0=-30, layer=60 + 20 * k, variant=k)
        sk.on(30); sk.at(-1)
        sk.glow(ellpoly(960, 860, 560, 220, 36), a=0.6, dur=0.01)
        _pre(sk, len(sk.items) - 1)
        tk = S.t(W_(20, 'And the king'))
        xk = lambda u: 1760 - 520 * ss(min(1.0, max(0.0, (u - tk + 1.6) / (S.dur - tk + 1.2))))
        king = lambda u: CA.place_dyn(u, 'osiris', 'walk', xk(u), 905, s=0.9, face=-1, layer=200)
        S.cam = drift(1.0, (980, 560), 1.12, (1020, 590), S.dur)
        S.night = 0.6
        hud = ch2_hud('PLU', key=True, night=True)
        _finish(S, hud, king, _flames(an))
    add(W_(20, 'A party game') - 0.25, d206, '206 a party game; the king joins', 26)

    # ------------------------------------------------------------------ p21 the guests try; Osiris lies down
    def d207(S):
        sk = S.sk
        an = SE.set_palace(sk, 'night_empty', pre=True)
        cx, cy, cs = 880, 975, 1.25
        PR.chest(sk, cx, cy, s=cs, f=1, t0=-30, layer=150, state='open')
        for k, (x, f) in enumerate(((330, 1), (1560, -1))):
            CA.place(sk, 'guest', 'cup', x=x, y=905, s=0.85, face=f, t0=-30, layer=60 + 20 * k, variant=k + 1)
        sk.on(30); sk.at(-1)
        sk.glow(ellpoly(960, 880, 600, 240, 36), a=0.62, dur=0.01)
        _pre(sk, len(sk.items) - 1)
        t_out = S.t(T.sent_end(21, 1)) - 0.5
        t_os = S.t(W_(21, 'Then Osiris lies'))
        IN = lambda its: ch2_squash(its, 151.2, 151.9)
        g_st = ch2_static(lambda s_: CA.place(s_, 'guest', 'stand', x=0, y=0, s=0.86, face=-1, layer=0,
                                              variant=3))

        def guest(u):
            if u < t_out:
                return IN(ch2_move(g_st, 760, 905))
            q = min(1.0, (u - t_out) / 0.6)
            if q < 1:   # climbing out over the near end, then walking off
                return _relayer(ch2_move(g_st, 760 - 180 * q, 905 + 20 * q - 60 * math.sin(math.pi * q)), 170)
            return CA.place_dyn(u, 'guest', 'walk', 580 - 420 * (u - t_out - 0.6), 925, s=0.86, face=-1, layer=170,
                                variant=3)
        low = {k: ch2_static(lambda s_, k=k: CA.place(s_, 'osiris', 'lower', x=0, y=0, s=0.9 + 0.27 * k / 6.0, face=-1, layer=0,
                                                      t=k / 6.0)) for k in range(7)}
        lie = ch2_static(lambda s_: CA.place(s_, 'osiris', 'lie', x=0, y=0, s=1.17, face=-1, layer=0))   # fills the chest
        stand = ch2_static(lambda s_: CA.place(s_, 'osiris', 'stand', x=0, y=0, s=0.9, face=-1, layer=0))
        xw0, xw1 = 1480, 1190

        def king(u):
            if u < t_os - 1.4:
                return _relayer(ch2_move(stand, xw0, 935), 110)
            if u < t_os:
                q = (u - t_os + 1.4) / 1.4
                return CA.place_dyn(u, 'osiris', 'walk', xw0 + (xw1 - xw0) * ss(q), 935, s=0.9, face=-1, layer=110)
            q = (u - t_os) / 2.0
            if q < 1:
                k = min(6, int(q * 7))
                its = ch2_move(low[k], xw1 - 120 * ss(q), 935 - 40 * ss(q))
                return IN(its) if q > 0.25 else _relayer(its, 110)
            return IN(ch2_move(lie, cx + 10, cy - 88))
        S.cam = _cam([(0.0, (1.12, 900, 640)), (t_os, (1.18, 940, 660)), (S.dur, (1.32, 900, 700))])
        S.night = 0.6
        hud = ch2_hud('PLU', key=True, night=True)
        _finish(S, hud, guest, king, _flames(an))
    add(T.ps(21) - 0.25, d207, '207 the guests try it; Osiris lies down', 27)

    # ------------------------------------------------------------------ p21 they run in; the lid comes down (CUT)
    t_lid = T.we(21, 'slam down the lid')

    def d208(S):
        sk = S.sk
        an = SE.set_palace(sk, 'night_empty', pre=True)
        cx, cy, cs = 960, 990, 1.45
        sk.on(30); sk.at(-1)
        sk.glow(ellpoly(960, 900, 600, 260, 36), a=0.6, dur=0.01)
        _pre(sk, len(sk.items) - 1)
        tl1 = S.dur - 0.06
        tl0 = tl1 - 0.55
        chestd = lambda u: PR.chest_dyn(u, cx, cy, s=cs, f=1, t0=tl0, dur=tl1 - tl0, layer=150)
        lie = ch2_static(lambda s_: CA.place(s_, 'osiris', 'lie', x=0, y=0, s=1.3 * cs / 1.25, face=-1, layer=0))
        # Astra fix (Dec 23): the chest is made to his measure, so he fills it head to foot
        inside = lambda u: ch2_squash(ch2_move(lie, cx + 10 * cs / 1.25, cy - 88 * cs / 1.25), 151.2, 151.9) \
            if u < tl0 + 0.22 else []
        runners = []
        for k, (xa, xb, f, y, s) in enumerate(((-300, 520, 1, 1010, 1.1), (-520, 330, 1, 1060, 1.25),
                                              (2220, 1420, -1, 1010, 1.1), (2420, 1620, -1, 1060, 1.25))):
            def r(u, xa=xa, xb=xb, f=f, y=y, s=s, k=k):
                q = min(1.0, u / max(0.5, tl0 - 0.2))
                x = xa + (xb - xa) * (1 - (1 - q) ** 2)
                pose = 'walk' if q < 1 else 'stand'
                return [it for it in CA.place_dyn(u, 'conspirator', pose, x, y, s=s, face=f, layer=200 + 15 * k,
                                                  mode='ink', period=0.7) if it[0] in ('k', 'f')]
            runners.append(r)
        S.cam = drift(1.05, (960, 640), 1.25, (960, 720), S.dur)
        S.night = 0.6
        hud = ch2_hud('PLU', key=True, night=True)
        _finish(S, hud, chestd, inside, *runners, _flames(an))
    add(T.w(21, 'The conspirators run') - 0.25, d208, '208 they run in; the lid comes down', 28)

    # ------------------------------------------------------------------ p21 nails and molten lead (after the cut)
    def d209(S):
        sk = S.sk
        an = SE.set_palace(sk, 'night_empty', pre=True)
        cx, cy, cs = 960, 980, 1.9
        A = PR.chest(sk, cx, cy, s=cs, f=1, t0=-30, layer=150, state='closed')
        seam = A.get('seam')
        tn = S.t(W_(21, 'nail it shut'))
        ts_ = S.t(W_(21, 'seal the cracks'))
        # nail heads along the lid's front edge, struck one by one
        lf = np.asarray(A.get('lid_front', (cx, cy - 170)), float)
        y_n = lf[1] + 12 if np.ndim(lf) == 1 else cy - 160
        xs = np.linspace(cx - 330 * cs * 0.85 / 1.9 * 1.9 * 0.5, cx + 330 * cs * 0.5, 6)
        sk.on(170)
        for k, x in enumerate(xs):
            sk.items.append(('k', ellpoly(x, y_n, 7, 6, 12), 0.95, 170, tn + 0.16 * k, 0.06))
        sk.on(30); sk.at(-1)
        sk.glow(ellpoly(960, 820, 700, 300, 36), a=0.55, dur=0.01)
        _pre(sk, len(sk.items) - 1)
        x_a, x_b = xs[0] - 40, xs[-1] + 40
        y_s = y_n - 16
        lad = PR.lead_ladle_fig(pour=True) if hasattr(PR, 'lead_ladle_fig') else None

        def lead(u):
            if u < ts_ - 0.4:
                return []
            q = min(1.0, max(0.0, (u - ts_) / max(1.0, S.dur - ts_ - 0.3)))
            x = x_a + (x_b - x_a) * q
            out_ = []
            if q > 0:
                band = np.array([(x_a, y_s - 5), (x, y_s - 5), (x, y_s + 5), (x_a, y_s + 5)])
                out_.append(('w', band, tuple(OCHRE), 0.9, 175))
                out_.append(('w', band, tuple(EMBER), 0.35, 176))
                out_.append(('w', ellpoly(x, y_s, 90, 50, 20), GLOW, 0.7, 30))
            if lad is not None:
                out_ += PR.dyn(lad, x + 30, y_s - 70, s=1.1, f=-1, ang=0.35, layer=190, u=u)
            return out_
        S.cam = drift(1.35, (900, 820), 1.5, (980, 800), S.dur)
        S.night = 0.62
        hud = ch2_hud('PLU', key=True, night=True)
        _finish(S, hud, lead, _flames(an))
    add(t_lid + 0.04, d209, '209 nails and molten lead on the seam', 29)

    # ------------------------------------------------------------------ p22 down the river: the first blue line
    def d210(S):
        sk = S.sk
        an = SE.set_nile(sk, 'mouth', pre=True)
        fx, fy = an['float']
        for k, x in enumerate((150, 300)):
            CA.place(sk, 'conspirator', 'stand', x=x, y=an['ground'](x) + 4, s=0.62, face=1, mode='ink', t0=-30,
                     layer=40 + 10 * k)
        tb = S.t(W_(22, 'send it down'))
        xc = lambda u: 620 + 640 * ss(min(1.0, u / S.dur))
        chest = lambda u: PR.chest_float_dyn(u, xc(u), fy, s=0.55, f=1, layer=60, line=False)

        def blue(u):
            if u < tb:
                return []
            q = min(1.0, (u - tb) / 1.2)
            x = xc(u)
            P = ink2.wave(x - 240, x + 240, fy + 2, 4.0, 190, phase=u * 0.8)
            n = max(2, int(len(P) * q))
            i0 = (len(P) - n) // 2
            return [('r', P[i0:i0 + n], 3.2, 1.0, 58)]
        S.cam = lambda u: (1.35, 700 + 0.6 * (xc(u) - 620), 700)
        S.night = an.get('night', 0.72)
        hud = ch2_hud('PLU', key=True, night=True)
        wd = an['dyn'].get('water')
        _finish(S, hud, chest, blue, (lambda u: wd(u)) if wd else (lambda u: []))
    add(T.ps(22) - 0.25, d210, '210 down the river: the first blue line', 30)

    # ------------------------------------------------------------------ p22 the Tanitic mouth; the date
    def d211(S):
        sk = S.sk
        A = CE.map_card(sk, 'emed', t0=-6, dur=4.0, labels=True, border=False)
        _pre(sk, 0)
        tx, ty = A['pts']['tanitic']
        sk.on(80)
        PR.chest(sk, tx + 70, ty - 22, s=0.16, f=1, t0=0.4, dur=0.4, layer=80, state='closed')
        sk.items.append(('r', ink2.wave(tx + 20, tx + 125, ty - 21, 1.6, 40), 2.4, 1.0, 85, 0.9, 0.5))
        S.cam = drift(1.85, (tx - 40, ty + 70), 2.0, (tx + 10, ty + 55), S.dur)
        S.night = 0.0
        hud = ch2_hud('PLU', key=True, slips=[dict(
            lines=['the seventeenth day of Athyr', '\u2026 in the twenty-eighth year of the reign of Osiris'],
            ref='Plutarch, Isis and Osiris 13',
            times=[S.t(W_(22, 'the seventeenth day')), S.t(W_(22, 'in the twenty-eighth'))], size=58)])
        _finish(S, hud)
    add(W_(22, 'He even gives') - 0.25, d211, '211 the Tanitic mouth; the date', 31)

    # ------------------------------------------------------------------ p23 the page becomes a wall
    def d212(S):
        sk = S.sk
        an = SE.set_palace(sk, 'night_empty', pre=True)
        PR.chest(sk, 960, 960, s=1.0, f=1, t0=-30, layer=150, state='closed')
        for k, (x, f) in enumerate(((250, 1), (640, 1), (1290, -1), (1680, -1))):
            CA.place(sk, 'guest', 'recline', x=x, y=905, s=0.76, face=f, t0=-30, layer=60 + 15 * k, variant=k)
        tw0 = S.t(T.sent_end(23, 1)) - 0.3
        tw1 = tw0 + 1.8
        tz = S.t(W_(23, 'And it is'))
        rect = (40, 30, 1880, 1050)
        sk.on(320)
        WL.wall_slab(sk, rect, tw1 - 0.2, 1.2, seed=11)
        WL.registers(sk, rect, 3, tw1 + 0.6, 0.8)
        kmax = 1920 + 0.8 * 1080 + 200

        def wipe(u):
            if u < tw0:
                return []
            q = min(1.0, (u - tw0) / (tw1 - tw0))
            k = -150 + (kmax + 150) * ss(q)
            P = ch2_wipe_poly(k)
            if P is None:
                return []
            out_ = [('f', P, 1.0, 300), ('w', P, tuple(LIMESTONE), 0.85, 301)]
            if q < 1:
                E = ch2_wipe_poly(k + 70)
                if E is not None:
                    out_.append(('w', E, GLOW, 0.5, 302))
            return out_
        S.cam = drift(1.0, (960, 560), 1.06, (960, 540), S.dur)
        S.night = lambda u: 0.6 * (1 - ss((u - tw0) / max(0.1, tw1 - tw0)))
        hud = ch2_hud(None)
        _finish(S, hud, wipe, lambda u: _flames(an)(u) if u < tw0 + 0.5 else [])
    add(T.ps(23) - 0.25, d212, '212 the banquet page becomes bare stone', 32)

    # ------------------------------------------------------------------ p23 the desk: crossed out
    def d213(S):
        sk = S.sk
        SE.set_desk_eg(sk, 'desk', pre=True)
        sk.on(60)
        for k, (word, x, a) in enumerate((('BANQUET', 560, -0.03), ('PARTY GAME', 905, 0.02), ('CHEST', 1225, -0.02))):
            key = {'BANQUET': 'No banquet', 'PARTY GAME': 'no party game', 'CHEST': 'no chest'}[word]
            t = S.t(W_(23, key))
            ch2_tagcard(sk, word, x, 290, t - 0.15, t + 0.55, ang=a)
        ts_ = S.t(W_(23, 'Scholars have'))
        sk.on(80)
        ch2_fragment(sk, 1450, 320, 92, ts_, 0.9)
        tn = S.t(W_(23, 'nothing like it'))
        sk.on(90)
        sk.items.append(('t', dict(txt='in no surviving Egyptian text', x=905, y=402, size=44, font='serif_i',
                                   anchor='mm', red=False, track=0), 1.0, 90, tn, 0.4))
        S.cam = _cam([(0.0, (1.0, 960, 540)), (S.t(W_(23, 'No banquet')) + 0.5, (1.3, 930, 380)),
                      (ts_, (1.32, 1000, 380)), (S.dur, (1.4, 1080, 390))])
        S.night = 0.0
        hud = ch2_hud(None)
        _finish(S, hud)
    add(W_(23, 'No banquet') - 0.25, d213, '213 the desk: BANQUET, PARTY GAME, CHEST crossed out', 33)

    # ------------------------------------------------------------------ p24 the wall: Nedyt
    NED_RECT = (40, 300, 1880, 1060)

    def nedyt_wall(sk, t0, dur, pre=False):
        i0 = len(sk.items)
        x0, y0, x1, y1 = NED_RECT
        WL.wall_slab(sk, NED_RECT, t0, dur * 0.25, seed=4)
        regs = WL.registers(sk, NED_RECT, 1, t0 + dur * 0.2, dur * 0.1)
        top, base = regs[0]
        w = x1 - x0 - 68
        H = w * 0.34
        o = WL.mummy(x0 + 34 + w * 0.62, base - 2, H, -1, lying=True, crown=None)
        pc = WL.papyrus_clump(x0 + 34 + w * 0.9, base, (base - top) * 0.55, z=30)
        pc['details'] += WL.water(x0 + 34 + w * 0.77, x1 - 42, base - (base - top) * 0.12, base - 4, amp=6, per=24,
                                  gap=14)
        WL.text_columns(sk, x0 + 64, top + 14, x0 + 64 + 58 * 3, base - 14, 3, 'empty', t0 + dur * 0.3, dur * 0.2)
        WL.sink(sk, [o, pc], t0 + dur * 0.45, dur * 0.55)
        if pre:
            _pre(sk, i0)
        return dict(top=top, base=base, osiris=o, w=w)

    def d214(S):
        sk = S.sk
        A = nedyt_wall(sk, 0.0, 4.2)
        S.cam = drift(1.0, (960, 560), 1.25, (1130, 700), S.dur)
        S.night = 0.0
        hud = ch2_hud('PT', slips=[dict(lines=['his brother Set felled him to the earth in Nedyt'],
                                         ref='Pyramid Texts \u00a71256', translator=CE.TR_BR,
                                         times=[S.t(W_(24, 'his brother Set'))], size=62)])
        _finish(S, hud)
    add(T.ps(24) - 0.25, d214, '214 the wall: Osiris at Nedyt', 34)

    # ------------------------------------------------------------------ p24 Nedyt? near Abydos
    def d215(S):
        sk = S.sk
        A = CE.map_card(sk, 'egypt', t0=-6, dur=4.0, labels=True, border=False)
        _pre(sk, 0)
        ax, ay = A['pts']['abydos']
        tq = S.t(W_(24, 'Nedyt may'))
        sk.on(90)
        nx, ny = ax - 12, ay - 58
        sk.items.append(('k', ellpoly(nx, ny, 8, 8, 14), 1.0, 90, tq - 0.1, 0.1))
        sk.items.append(('s', ink2.ell(nx, ny, 17, 17), 1.6, 1.0, 90, tq, 0.3))
        sk.items.append(('t', dict(txt='Nedyt?', x=nx - 28, y=ny - 6, size=44, font='serif_i', anchor='rm',
                                   red=False, track=0), 1.0, 90.5, tq + 0.1, 0.3))
        S.cam = _cam([(0.0, (1.0, 960, 540)), (S.t(W_(24, 'A verb')) + 0.6, (1.15, 900, 560)),
                      (tq, (1.7, ax - 40, ay - 50)), (S.dur, (1.85, ax - 50, ay - 50))])
        S.night = 0.0
        hud = ch2_hud('PT')
        _finish(S, hud)
    add(W_(24, 'A verb, and') - 0.25, d215, '215 Nedyt? near Abydos', 35)

    # ------------------------------------------------------------------ p25 the gods find him on the shore
    def d216(S):
        sk = S.sk
        A = nedyt_wall(sk, -6, 3, pre=True)
        top, base = A['top'], A['base']
        H = (base - top) * 0.62
        tg = S.t(W_(25, 'The gods find'))
        gods = [WL.eg_figure(430 + 185 * k, base, H, 1, hd, cr, 'm', 'adore', z=40 + 10 * k)
                for k, (hd, cr) in enumerate((('falcon', 'double'), ('jackal', None), ('ibis', None)))]
        sk.on(10)
        WL.sink(sk, gods, tg - 0.3, 1.6)
        S.cam = _cam([(0.0, (1.2, 1080, 700)), (tg + 0.8, (1.15, 800, 700)), (S.dur, (1.1, 880, 690))])
        S.night = 0.0
        hud = ch2_hud('PT')
        _finish(S, hud)
    add(T.ps(25) - 0.25, d216, '216 the gods find him on his side on the shore', 36)

    # ------------------------------------------------------------------ p25 the trial of Set
    def d217(S):
        sk = S.sk
        WL.wall(sk, 'trial', t0=0.0, dur=3.6, seed=5, rect=(40, 262, 1880, 1050))
        S.cam = _cam([(0.0, (1.0, 960, 540)), (S.t(W_(25, 'I have not')), (1.06, 930, 560)),
                      (S.dur, (1.16, 900, 590))])
        S.night = 0.0
        hud = ch2_hud('PT', slips=[dict(lines=['I have not done this to him,'], ref='Pyramid Texts \u00a7\u00a7956\u2013960',
                                         translator=CE.TR_BR, times=[S.t(W_(25, 'I have not'))], size=64)])
        _finish(S, hud)
    add(W_(25, 'In one, the') - 0.25, d217, '217 the wall: the trial of Set', 37)

    # ------------------------------------------------------------------ p26 the Shabaka Stone
    def d218(S):
        sk = S.sk
        SE.set_desk_eg(sk, 'desk', pre=True)
        sk.on(60)
        sh = _rect(380, 120, 1540, 900)
        sk.at(0)
        sk.items.append(('f', sh, 1.0, 58, 0.0, 0.3))
        sk.items.append(('w', sh, tuple(LINENW), 0.5, 58, 0.0, 0.3))
        sk.items.append(('s', _closed(sh), 1.4, 0.8, 58.3, 0.0, 0.4))
        ch2_shabaka(sk, 960, 500, 860, 560, 0.4, 2.4)
        sk.items.append(('t', dict(txt='British Museum, London (EA 498)', x=960, y=850, size=40, font='serif_i',
                                   anchor='mm', red=False, track=0), 1.0, 61, 2.6, 0.4))
        tq = S.t(W_(26, 'Osiris was drowned'))
        S.cam = _cam([(0.0, (1.0, 960, 520)), (tq - 0.5, (1.12, 960, 520)), (S.dur, (1.16, 960, 520))])
        S.night = 0.0
        hud = ch2_hud('SHABAKA STONE, c. 710 BCE', slips=[dict(
            lines=['Osiris was drowned in his new water'], ref='Shabaka Stone', translator=CE.TR_BR,
            times=[tq], size=64, rule_under=(0, 'new water'))])
        _finish(S, hud)
    add(T.ps(26) - 0.25, d218, '218 the Shabaka Stone', 38)

    # ------------------------------------------------------------------ p26 the new water: the flood in blue
    def d219(S):
        sk = S.sk
        an = SE.set_lands(sk, 'day', pre=True)
        tf = S.t(W_(26, 'The new water')) + 0.3
        fl = an['dyn'].get('flood')
        S.cam = drift(1.0, (960, 520), 1.15, (960, 600), S.dur)
        S.night = 0.0
        hud = ch2_hud('SHABAKA STONE, c. 710 BCE')
        _finish(S, hud, lambda u: fl(u, ss(min(1.0, max(0.0, (u - tf) / 3.5)))) if fl else [])
    add(W_(26, 'The new water') - 0.25, d219, '219 the new water: the flood rises in blue', 39)

    # ------------------------------------------------------------------ p27 mourning, wrapping, waking
    def d220(S):
        sk = S.sk
        rect = (40, 30, 1880, 1050)
        WL.wall_slab(sk, rect, -6, 1.0, seed=8)
        _pre(sk, 0)
        names = ['the mourning', 'the wrapping', 'the waking']
        xs = [(80, 650), (675, 1245), (1270, 1840)]
        y0, y1 = 120, 960
        base = y1 - 40
        for k, ((a, b), nm) in enumerate(zip(xs, names)):
            t = S.t(W_(27, nm)) - 0.3
            sk.on(10 + 10 * k)
            fr = _closed(_rect(a, y0, b, y1))
            sk.items.append(('s', fr, 2.2, 0.85, sk.layer + 2.2, 0.1 + 0.25 * k, 0.5))
            sk.items.append(('s', _closed(_rect(a + 9, y0 + 9, b - 9, y1 - 9)), 1.2, 0.7, sk.layer + 2.2,
                             0.2 + 0.25 * k, 0.5))
            cx = (a + b) / 2
            Lb = (b - a) * 0.72
            if k == 0:
                bi = WL.bier(cx, base, Lb, 1)
                mu = WL.mummy(cx, bi['top'] - 1, Lb * 0.8, 1, lying=True, z=5)
                s = Lb * 0.32
                ky = bi['top'] - Lb * 0.42
                figs = [bi, mu, WL.kite(cx - Lb * 0.24, ky, s, -1, z=10), WL.kite(cx + Lb * 0.24, ky, s, 1, z=20)]
            elif k == 1:
                bi = WL.bier(cx + 30, base, Lb * 0.9, 1)
                mu = WL.mummy(cx + 30, bi['top'] - 1, Lb * 0.72, 1, lying=True, z=5)
                an_ = WL.eg_figure(cx + 10, base, (base - y0) * 0.78, -1, 'jackal', None, 'm', 'offer', z=-10)
                figs = [an_, bi, mu]
            else:
                figs = [WL.mummy(cx, base, (base - y0) * 0.86, -1, seated=True, z=0),
                        WL.offering_table(cx - 150, base, (base - y0) * 0.3, z=10)]
            WL.sink(sk, figs, t + 0.3, 1.5)
        pts = [S.t(W_(27, nm)) for nm in names]
        # fix (build 1 QC pop at 428.96): the three names come within 1.7 s, so the stepped pans squeezed into a
        # 0.08 s jump; now one continuous eased move from the first wall across to the third
        S.cam = _cam([(0.0, (1.3, 780, 545)), (pts[1] - 0.3, (1.3, 800, 545)), (S.dur, (1.12, 1060, 545))])
        S.night = 0.0
        hud = ch2_hud(None)
        _finish(S, hud)
    add(T.ps(27) - 0.25, d220, '220 the walls: the mourning, the wrapping, the waking', 40)

    # ------------------------------------------------------------------ p27 THE EMPTY REGISTER, named
    def d221(S):
        sk = S.sk
        rect = (40, 30, 1880, 930)
        sk.on(0)
        fl = _rect(0, 900, 1920, 1080)
        sk.items.append(('w', fl, tuple(SAND), 0.55, 0, -5, 0.1))
        sk.items.append(('s', seg((0, 930), (1920, 930)), 2.0, 0.9, 0.5, -5, 0.1))
        i0 = len(sk.items)
        A = WL.empty_register(sk, t0=-12.0, dur=3.4, rect=rect, seed=1)
        _pre(sk, i0)
        tc = S.t(W_(27, 'to write or carve'))
        sk.on(40)
        ch2_chisel(sk, 1120, 1000, 1.0, tc, 0.7)
        e = A['empty']
        ex, ey = (e[0] + e[2]) / 2, (e[1] + e[3]) / 2
        S.cam = _cam([(0.0, (1.0, 960, 520)), (1.2, (1.0, 960, 520)), (tc - 0.4, (1.35, ex, ey + 60)),
                      (tc + 1.2, (1.3, 1000, ey + 150)), (S.dur, (1.36, 980, ey + 120))])
        S.night = 0.0
        hud = ch2_hud(None)
        _finish(S, hud)
    add(W_(27, 'You never find') - 0.25, d221, '221 THE EMPTY REGISTER', 41)

    # ------------------------------------------------------------------ p28 the stela opens into the festival
    FR = dict(x0=1500, x1=5900, top=380, base=780)

    def frieze_world(sk, t_st, t_fr, pre=False):
        i0 = len(sk.items)
        # the drawing of the stela, pinned on its sheet (left)
        sheet = _rect(170, 110, 1170, 990)
        sk.on(0)
        sk.items.append(('w', _rect(-400, -200, 6400, 1300), tuple(SAND), 0.25, 0, t_st - 1, 0.1))
        sk.items.append(('f', sheet, 1.0, 1, t_st, 0.3))
        sk.items.append(('w', sheet, tuple(LINENW), 0.5, 1, t_st, 0.3))
        sk.items.append(('s', _closed(sheet), 1.4, 0.8, 1.3, t_st, 0.4))
        st = np.vstack([arc(670, 330, 290, 170, 180, 360), np.array([(960, 330), (960, 860), (380, 860), (380, 330)])])
        sk.items.append(('w', st, tuple(STONE), 0.55, 2, t_st + 0.3, 0.6))
        sk.items.append(('s', _closed(st), 2.2, 1.0, 2.3, t_st + 0.2, 0.8))
        for k in range(12):
            y = 420 + 34 * k
            sk.items.append(('s', seg((420, y), (920, y)), 1.0, 0.55, 2.3, t_st + 0.8 + 0.06 * k, 0.15))
        sk.on(10)
        F = ch2_frieze(sk, FR['x0'], FR['x1'], FR['top'], FR['base'], t_fr, 3.5)
        if pre:
            _pre(sk, i0)
        return F

    def d222(S):
        sk = S.sk
        F = frieze_world(sk, 0.0, 0.6)
        sk.on(5)
        tc = S.t(W_(28, 'a royal official'))
        sk.items.append(('t', dict(txt='Stela of Ikhernofret, c. 1850 BCE', x=670, y=930, size=42, font='serif_i',
                                   anchor='mm', red=False, track=0), 1.0, 5, tc, 0.4))
        tp, tf, tb = (S.t(W_(28, 'the procession')), S.t(W_(28, 'the fight around')), S.t(W_(28, 'the burial')))
        pc = sum(F['proc']) / 2
        fc = sum(F['fight']) / 2
        bc = sum(F['burial']) / 2
        S.cam = _cam([(0.0, (1.15, 670, 520)), (tp - 1.5, (1.15, 700, 520)), (tp + 0.2, (1.25, pc, 580)),
                      (tf + 0.2, (1.25, fc, 580)), (tb + 0.2, (1.25, bc, 580)), (S.dur, (1.2, bc - 150, 580))])
        S.night = 0.0
        hud = ch2_hud(None)
        _finish(S, hud)
    add(T.ps(28) - 0.25, d222, "222 Ikhernofret's stela and the festival frieze", 42)

    def d223(S):
        sk = S.sk
        F = frieze_world(sk, -9, -8, pre=True)
        g0, g1 = F['blank']
        gc = (g0 + g1) / 2
        S.cam = drift(1.05, (gc, 580), 1.45, (gc, 580), S.dur)
        S.night = 0.0
        hud = ch2_hud(None)
        _finish(S, hud)
    add(W_(28, 'Of the death') - 0.25, d223, '223 the blank between the fight and the burial', 43)

    # ------------------------------------------------------------------ p29 Greek or Egyptian?
    def d224(S):
        sk = S.sk
        SE.set_desk_eg(sk, 'desk', pre=True)
        sk.on(60)
        ch2_fragment(sk, 1530, 590, 125, -30, 0.5, seed=9)
        _pre(sk, len(sk.items) - 5)
        tq = S.t(W_(29, 'we cannot tell'))
        sk.items.append(('t', dict(txt='?', x=1290, y=585, size=170, font='serif', anchor='mm', red=False, track=0),
                         1.0, 70, tq, 0.3))
        for txt, x, y, key in (('priests?', 1530, 330, 'from priests'), ('storytellers?', 1530, 392, 'from storytellers')):
            sk.items.append(('t', dict(txt=txt, x=x, y=y, size=44, font='serif_i', anchor='mm', red=False, track=0),
                             1.0, 72, S.t(W_(29, key)) + 0.1, 0.3))
        S.cam = drift(1.4, (1180, 600), 1.12, (1080, 600), S.dur)
        S.night = 0.0
        hud = ch2_hud(None)
        _finish(S, hud)
    add(T.ps(29) - 0.25, d224, '224 the desk: Greek or Egyptian?', 44)

    # ------------------------------------------------------------------ p29 at sea, drifting north
    def d225(S):
        sk = S.sk
        an = SE.set_nile(sk, 'sea', pre=True)
        fx, fy = an['float']
        xc = lambda u: 700 + 22 * u
        chest = lambda u: PR.chest_float_dyn(u, xc(u), fy, s=0.6, f=1, layer=60, line=True, w_line=(-300, 300))
        S.cam = lambda u: (1.4 + 0.012 * u, 760 + 18 * u, fy - 120)
        S.night = an.get('night', 0.72)
        hud = ch2_hud(None)
        wd = an['dyn'].get('water')
        _finish(S, hud, chest, (lambda u: wd(u)) if wd else (lambda u: []))
    add(W_(29, 'But in his') - 0.25, d225, '225 the chest at sea, drifting north', 45)

    return out
