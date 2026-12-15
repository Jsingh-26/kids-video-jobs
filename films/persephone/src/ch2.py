"""Myths in Ink, film 1 (Persephone and Hades): CHAPTER II 'A Snare for the Girl', voice parts p12-p19.

The Hymn begins: the one manuscript and Eleusis (p12), the opening sentence (Zeus gave her; the family tree and its red
'gave' line, p13), the meadow with the daughters of Ocean and each flower drawn as it is named (p14), the narcissus and
the snare (p14-p15), the abduction (p16: the ground gapes, the immortal horses burst out, he catches her up), the cry
(p17: a thin red line that does not reach Zeus; Hecate, Helios, at last her mother), what the poem has done (p18), and
the turn to Demeter (p19).

Every action is timed from the voice with TM.w / TM.ps (never fixed seconds), so it follows the real narration.
Helpers made here (the kit lacks them): ch2_tree (a family tree whose names ink as they are spoken), ch2_car
(the kit's chariot and pair with driver and passenger both inside the car), ch2_clip_above (hides the part of moving items
below a curve: the chariot rising out of the chasm behind its near lip), ch2_scale_items (the chasm gaping open),
ch2_cry (the thin red line of the cry), ch2_roundel (the three emblems of p18).
"""
import math
import numpy as np
import ink2
from ink2 import seg, poly, arc, ell, ellpoly, smooth, quad, rot, at_time, Sketch, GLOW
import myth
from myth import Shot, drift, env, ss, lerp
from ch0 import ch0_retime
import cards
import sets
import cast
from figs import place
from pal import (OCHRE, GOLDW, TERRA, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, SKIN, LINEN, WINE, FIRE)

TAU = 2 * math.pi


# ======================================================================= small helpers
def _cam_keys(keys):
    """camera from keys [(u, (zoom, cx, cy))], eased between keys"""
    def cam(u):
        return env(u, keys)
    return cam


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _ink(sk, t0, dur, fn, layer=None):
    """run fn() with the cursor at t0 (and on layer) and squeeze what it draws into [t0, t0 + dur]"""
    i0 = len(sk.items)
    L0 = sk.layer
    if layer is not None:
        sk.on(layer)
    sk.at(t0)
    r = fn()
    cards._fit(sk, i0, t0, dur, stretch=False)
    sk.on(L0)
    return r


def _border_items(rect=cards.CARD_RECT):
    """how many items cards.meander_border makes for rect (so a card's border can be shown already drawn)"""
    k = Sketch(1)
    cards.meander_border(k, rect, 0.0, 1.0)
    return len(k.items)


def ch2_quote(sk, lines, ref, tr, t0, dur):
    """cards.quote_card on a border that is already drawn (the viewer knows this card frame): only the words ink"""
    i0 = len(sk.items)
    r = cards.quote_card(sk, lines, ref, tr, t0=t0 - 0.21 * dur, dur=dur)     # the words start at t0
    myth.predrawn(sk, i0, i0 + _border_items())
    # the reference and translator lines read on a phone: at least 36 / 34 px, the pair kept apart
    xr, yb = r['ref_xy']
    for i in range(i0, len(sk.items)):
        it = sk.items[i]
        if it[0] == 't' and it[1]['size'] < 36 and abs(it[1]['x'] - xr) < 1:
            pay = dict(it[1])
            if abs(pay['y'] - yb) < 1:
                pay['size'] = max(pay['size'], 34)
            else:
                pay['size'] = max(pay['size'], 36)
                pay['y'] = yb - 46
            sk.items[i] = (it[0], pay) + tuple(it[2:])
    return r


def ch2_note(sk, txt, x, y, size=40, t0=None, dur=0.9, point=None, a=0.9, anchor='lm'):
    """a margin annotation in the film's italic serif (not the casual hand), optional pointer stroke to `point`"""
    sk.at(t0)
    i0 = len(sk.items)
    cards._text(sk, txt, x, y, size=max(size, 38), font='serif_i', anchor=anchor, a=a)
    if point is not None:
        bx = x - 10 if anchor[0] == 'l' else x + 10
        sk.add(quad((bx, y - 4), ((bx + point[0]) / 2, (y + point[1]) / 2 + 14), point), w=1.3, a=0.7 * a, wob=0.3)
    cards._fit(sk, i0, t0, dur)


def ch2_drop_in(sk, i0, rects):
    """remove the items from sk.items[i0:] that lie wholly inside one of rects (x0, y0, x1, y1): small corner furniture
    of a kit card that a camera push would cut at the frame edge"""
    from ink2 import text_box
    def bb(it):
        if it[0] == 't':
            return text_box(it[1])
        P = np.asarray(it[1], float)
        return P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()
    keep = sk.items[:i0]
    for it in sk.items[i0:]:
        b = bb(it)
        if any(b[0] >= r[0] and b[1] >= r[1] and b[2] <= r[2] and b[3] <= r[3] for r in rects):
            continue
        keep.append(it)
    sk.items[:] = keep


def _fig(sk, fig, x, y, s=1.0, f=1, layer=20, t0=-50.0, dur=1.0, **kw):
    """a cast figure inked into sk between t0 and t0 + dur (t0 < 0: already drawn)"""
    return _ink(sk, t0, dur, lambda: cast.put(sk, fig, x, y, s, f, **kw), layer)


def ch2_scale_items(items, c, kx, ky):
    """dynamic items scaled about c by (kx, ky)"""
    c = np.asarray(c, float)
    k = np.array([kx, ky])
    out = []
    for it in items:
        P = (np.asarray(it[1], float) - c) * k + c if it[0] != 't' else it[1]
        out.append((it[0], P) + tuple(it[2:]))
    return out


def _clip_poly_above(P, f):
    """Sutherland-Hodgman against the curve y = f(x): keep the part of polygon P with y <= f(x)"""
    P = np.asarray(P, float)
    n = len(P)
    if n < 3:
        return None
    dv = P[:, 1] - f(P[:, 0])
    out = []
    for i in range(n):
        a, b = P[i - 1], P[i]
        da, db = dv[i - 1], dv[i]
        if db <= 0:
            if da > 0:
                t = da / (da - db)
                out.append(a + (b - a) * t)
            out.append(b)
        elif da <= 0:
            t = da / (da - db)
            out.append(a + (b - a) * t)
    return np.array(out) if len(out) >= 3 else None


def _clip_line_above(P, f):
    P = np.asarray(P, float)
    dv = P[:, 1] - f(P[:, 0])
    out, cur = [], []
    for i in range(len(P)):
        if dv[i] <= 0:
            if not cur and i > 0 and dv[i - 1] > 0:
                t = dv[i - 1] / (dv[i - 1] - dv[i])
                cur.append(P[i - 1] + (P[i] - P[i - 1]) * t)
            cur.append(P[i])
        elif cur:
            t = dv[i - 1] / (dv[i - 1] - dv[i])
            cur.append(P[i - 1] + (P[i] - P[i - 1]) * t)
            out.append(np.array(cur))
            cur = []
    if len(cur) > 1:
        out.append(np.array(cur))
    return [c for c in out if len(c) > 1]


def ch2_clip_above(items, f, x0=-1e9, x1=1e9):
    """keep only what lies above the curve y = f(x) (items between x0 and x1; the rest pass unchanged).
    Used for the chariot rising out of the chasm: the near lip hides its lower part."""
    out = []
    for it in items:
        P = np.asarray(it[1], float) if it[0] != 't' else None
        if P is None or P[:, 0].max() < x0 or P[:, 0].min() > x1:
            out.append(it)
            continue
        dv = P[:, 1] - f(P[:, 0])
        if dv.max() <= 0:
            out.append(it)
            continue
        if dv.min() > 0:
            continue
        if it[0] in ('s', 'r'):
            for Q in _clip_line_above(P, f):
                out.append((it[0], Q) + tuple(it[2:]))
        else:
            Q = _clip_poly_above(P, f)
            if Q is not None:
                out.append((it[0], Q) + tuple(it[2:]))
    return out


def ch2_cry(sk, pts, t0, dur, w=2.6, amp=7.0, per=46.0):
    """the thin red line of Persephone's cry: a slightly trembling red line along pts, drawn over dur"""
    P = smooth(*pts)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    T = np.gradient(P, axis=0)
    T = T / (np.hypot(T[:, 0], T[:, 1])[:, None] + 1e-9)
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    taper = np.minimum(1, d / 60.0) * np.minimum(1, (d[-1] - d) / 120.0 + 0.25)
    wav = np.sin(d / per * TAU) + 0.45 * np.sin(d / (per * 0.43) * TAU + 1.3) + 0.3 * np.sin(d / (per * 2.7) * TAU)
    Q = P + N * (amp * 0.7 * wav * taper)[:, None]
    sk.at(t0)
    sk.red(Q, w=w, dur=dur, wob=0.3)
    return Q


# ======================================================================= p12: the manuscript, Eleusis
def d023_manuscript(TM):
    def draw(S):
        sk = S.sk
        sk.on(0)
        i0 = len(sk.items)
        cards.manuscript_leaf(sk, 760, 540, s=1.1, t0=0.0, dur=3.6, ang=-0.06)
        ch0_retime(sk, i0, None, -0.35, 1.0)    # the leaf's outline is there at the cut, the whole page within 1 s
        # the caption on the sentence that names the manuscript
        t_cap = S.t(TM.w(12, 'Moscow')) - 0.6
        sk.on(20)
        cards.caption(sk, 'One manuscript. Moscow, 1777.', x=1110, y=840, size=38, t0=t_cap, dur=1.4)
        S.cam = drift(1.0, (960, 540), 1.17, (905, 532), S.dur)
    return draw


def d024_attica(TM):
    def draw(S):
        sk = S.sk
        sk.on(0)
        t_el = S.t(TM.w(12, 'Eleusis'))
        dur = max(2.4, (t_el - 0.15) / 0.74)
        i0 = len(sk.items)
        M = cards.map_card(sk, 'attica', t0=0.0, dur=dur, road=None, labels=True)
        # the frame and the coast are up at the cut, land and sea wash in; the names keep their cues
        its = sk.items
        iw = next(i for i in range(i0, len(its)) if its[i][0] == 'w')
        isea = next(i for i in range(iw, len(its)) if its[i][0] == 's')
        ik = next(i for i in range(isea, len(its)) if its[i][0] != 's')
        ch0_retime(sk, i0, iw, -0.35, 0.3)
        ch0_retime(sk, iw, isea, 0.1, 0.7)
        ch0_retime(sk, isea, ik, 0.2, 0.9)
        # the push in to Athens and Eleusis would cut the small title cartouche and scale bar at the frame's left
        # edge; the map names Attica large anyway
        px0, py0, px1, py1 = M['panel']
        ch2_drop_in(sk, i0, [(px0 - 2, py0 - 2, px0 + 240, py0 + 90), (px0 - 2, py1 - 80, px0 + 300, py1 + 4)])
        # a day's walk: the road inked from Athens to Eleusis as it is said
        sk.on(4)
        sk.at(S.t(TM.w(12, "a day's walk")) - 0.1)
        road = M['road']
        cards._dotted(sk, road, red=False, dur=1.6, w=3.6)
        mid = road[len(road) // 2]
        sk.at(S.t(TM.w(12, "a day's walk")) + 1.2)
        cards._mlabel(sk, "about 21 km, a day's walk", mid[0] + 175, mid[1] - 46, size=38, caps=False, a=0.9, dur=0.8)
        ax, ay = M['pts']['athens']
        ex, ey = M['pts']['eleusis']
        ta = S.t(TM.w(12, 'Athens'))
        tw_ = S.t(TM.w(12, 'where Demeter'))
        S.cam = _cam_keys([(0.0, (1.0, 960, 540)), (max(0.5, ta - 1.6), (1.04, 965, 538)),
                           (ta + 0.4, (1.45, ax - 60, ay - 40)), (tw_ + 1.6, (1.5, ex + 60, ey - 20)),
                           (S.dur, (1.56, ex + 50, ey - 24))])
    return draw


# ======================================================================= p13: the opening sentence
TREE = {'cronus': (820, 260), 'rhea': (1100, 260), 'hades': (520, 515), 'zeus': (960, 515), 'demeter': (1400, 515),
        'persephone': (1180, 775)}


def ch2_tree(sk, T, pre=False):
    """the family tree with each name inked on its cue. T: dict of shot times {'base', 'demeter', 'persephone',
    'aidoneus', 'hades'}; pre=True: everything already drawn. Returns the positions."""
    P = TREE
    sz = 40
    if pre:
        T = {k: -50.0 for k in ('base', 'demeter', 'persephone', 'aidoneus', 'hades')}
    i0 = len(sk.items)
    sk.on(0)
    cards.meander_border(sk, cards.CARD_RECT, -50.0, 0.1)      # the card frame is already there
    sk.at(T['base'] + 0.05)
    cards.label(sk, 'Cronus', *P['cronus'], size=sz, dur=0.35)
    cards._text(sk, '+', 960, 258, size=36, font='serif', dur=0.1)
    cards.label(sk, 'Rhea', *P['rhea'], size=sz, dur=0.3)
    yb = 385
    sk.add(seg((960, 290), (960, yb)), w=1.8, dur=0.25)
    sk.add(seg((520, yb), (1400, yb)), w=1.8, dur=0.45)
    for k in ('hades', 'zeus', 'demeter'):
        sk.add(seg((P[k][0], yb), (P[k][0], P[k][1] - 32)), w=1.8, dur=0.15)
    sk.at(T['base'] + 1.6)
    cards.label(sk, 'Zeus', *P['zeus'], size=sz, dur=0.3)
    sk.at(T['demeter'])
    cards.label(sk, 'Demeter', *P['demeter'], size=sz, dur=0.4)
    yz = P['zeus'][1]
    xa = P['zeus'][0] + cards.tw('ZEUS', sz, 'serif', sz * 0.16) / 2 + 16
    xb = P['demeter'][0] - cards.tw('DEMETER', sz, 'serif', sz * 0.16) / 2 - 16
    sk.at(T['persephone'] - 0.5)
    cards._text(sk, '+', (xa + xb) / 2, yz - 2, size=34, font='serif', dur=0.1)
    sk.add(seg((xa, yz + 28), (xa, yz + 46)), w=1.6, dur=0.08)
    sk.add(seg((xb, yz + 28), (xb, yz + 46)), w=1.6, dur=0.08)
    sk.add(seg((xa, yz + 46), (xb, yz + 46)), w=1.6, dur=0.2)
    px, py = P['persephone']
    sk.add(seg((px, yz + 46), (px, py - 34)), w=1.8, dur=0.2)
    sk.at(T['persephone'])
    cards.label(sk, 'Persephone', px, py, size=sz + 4, dur=0.45)
    cards._text(sk, 'Kore, “the Maiden”', px, py + 54, size=38, font='serif_i', a=0.9, dur=0.4)
    hx, hy = P['hades']
    sk.at(T['aidoneus'])
    cards._text(sk, 'Aidoneus', hx, hy + 54, size=38, font='serif_i', a=0.9, dur=0.45)
    sk.at(T['hades'])
    cards.label(sk, 'Hades', hx, hy, size=sz, dur=0.35)
    return P


def ch2_tree_red(sk, t0, dur=1.3):
    """the red 'gave' line from Zeus, past Persephone, round to Hades (as in cards.family_tree), and the word"""
    P = TREE
    zx, zy = P['zeus']
    hx, hy = P['hades']
    px, py = P['persephone']
    R = smooth((zx - 22, zy + 40), (zx - 14, zy + 140), (px - 212, py - 24), (px - 214, py + 52), (px - 330, py + 112),
               (hx + 150, py + 86), (hx + 40, hy + 170), (hx + 8, hy + 90))
    sk.on(6)
    sk.at(t0)
    sk.red(R, w=3.0, dur=dur, wob=0.4)
    tip = np.array((hx + 9, hy + 84))
    dv = R[-1] - R[-4]
    dv = dv / (np.hypot(*dv) + 1e-9)
    nv = np.array([-dv[1], dv[0]])
    sk.red(poly(tip - dv * 16 + nv * 9, tip, tip - dv * 16 - nv * 9), w=2.8, dur=0.15, wob=0.1)
    cards._text(sk, 'gave', px - 450, py + 150, size=42, font='serif_i', a=0.95, dur=0.35)


def d025_tree(TM):
    def draw(S):
        sk = S.sk
        T = dict(base=0.0, demeter=S.t(TM.w(13, "Demeter's daughter")), persephone=S.t(TM.w(13, 'daughter')),
                 aidoneus=S.t(TM.w(13, 'Aidoneus')), hades=S.t(TM.w(13, 'Hades')))
        ch2_tree(sk, T)
        S.cam = _cam_keys([(0.0, (1.0, 960, 540)), (T['demeter'], (1.03, 1000, 545)),
                           (T['aidoneus'] + 0.4, (1.06, 900, 560)), (S.dur, (1.08, 860, 565))])
    return draw


def d025_quote(TM):
    def draw(S):
        sk = S.sk
        sk.on(0)
        q0 = S.t(TM.w(13, 'given to him'))
        ch2_quote(sk, ['given to him by all-seeing Zeus', 'the loud-thunderer'], 'Homeric Hymn to Demeter 2-3',
                  'Hugh G. Evelyn-White', t0=0.0, dur=max(2.6, min(4.2, q0 + 2.6)))
        S.cam = drift(1.0, (960, 540), 1.025, (960, 534), S.dur)
    return draw


def d026_tree_gave(TM):
    def draw(S):
        sk = S.sk
        ch2_tree(sk, None, pre=True)
        t_f = S.t(TM.w(13, 'Her father'))
        ch2_tree_red(sk, t_f + 0.1, dur=1.3)
        t_m = S.t(TM.w(13, 'Her mother'))
        dx, dy = TREE['demeter']
        sk.on(8)
        ch2_note(sk, 'knew nothing', dx + 10, dy + 80, size=40, t0=t_m + 0.4, dur=0.9)
        S.cam = _cam_keys([(0.0, (1.06, 880, 600)), (t_f + 1.6, (1.08, 860, 610)),
                           (t_m + 0.2, (1.1, 1080, 590)), (S.dur, (1.14, 1150, 585))])
    return draw


# ======================================================================= p14: the meadow, the narcissus
MW = 2600                 # the meadow's world width (shots 028, 029, 032)
MSEED = 11
NX = MW * 0.62            # the narcissus spot (set_meadow's clearing)
NY = 870
PX = NX - 250             # where Persephone stands


def _meadow(sk, pre=True, t0=0.0, dur=None):
    return sets.set_meadow(sk, 'spring', t0=t0, pre=pre, x0=0, width=MW, layer=0, dur=dur, seed=MSEED)


def d028_meadow(TM):
    FLOW = [('roses', 'rose'), ('crocuses', 'crocus'), ('violets', 'violet'), ('irises', 'iris'), ('hyacinths', 'hyacinth')]

    def draw(S):
        sk = S.sk
        A = _meadow(sk, pre=False, t0=-0.3, dur=1.6)      # big forms at the cut, the whole meadow within 1.3 s
        g = A['ground']
        cam_x = lambda u: 880 + (1560 - 880) * ss(u / S.dur)
        S.cam = lambda u: (1.0, cam_x(u), 540)
        t_girl = 0.5
        t_oc = S.t(TM.w(14, 'daughters of Ocean'))
        # the girl, then the daughters of Ocean
        _fig(sk, cast.persephone('gather'), PX - 60, g(PX - 60), 1.0, 1, layer=60, t0=t_girl + 1.2, dur=1.1)
        girls = [(360, 'gather', 0, 1), (1110, 'gather', 2, -1), (1640 + 280, 'stand', 3, -1)]
        for i, (x, pose, v, f) in enumerate(girls):
            _fig(sk, cast.girl(pose, role='ocean', variant=v), x, g(x) - 6, 0.94, f, layer=20 + 10 * i,
                 t0=t_oc + 0.25 * i, dur=1.0)
        # one daughter is inked standing, then walks slowly through the flowers (starting from her feet together)
        wx0 = 600
        t_w = t_oc + 1.9
        tmp = Sketch(9)
        _fig(tmp, cast.girl('walk', role='ocean', variant=1, stride=0.0), wx0, g(wx0) - 4, 0.92, 1, layer=52,
             t0=t_oc + 0.6, dur=1.0)
        W0 = tmp.items
        def walker(u):
            if u < t_w:
                return at_time(W0, u)
            v = u - t_w
            x = wx0 + 26 * v
            return cast.dynfig(v, cast.girl, x, g(x) - 4, 0.92, 1, layer=52, walk=1.5, pose='walk', role='ocean',
                               variant=1)
        S.dyn_walk = walker
        # each flower drawn large in the foreground as it is named
        for k, (word, kind) in enumerate(FLOW):
            tk = S.t(TM.w(14, word))
            x = cam_x(tk) - 600 + 300 * k
            y = 1066 + 10 * math.sin(k * 1.7)
            _ink(sk, tk - 0.05, 0.6, lambda kind=kind, x=x, y=y: cast.flowers(sk, x, y, kind, s=2.5, n=3, spread=40,
                                                                              h=84, seed=k), layer=80)
        wind = A['dyn']['wind']
        sea = A['dyn']['sea']
        S.dyn = lambda u: wind(u) + sea(u) + S.dyn_walk(u)
    return draw


def d029_narcissus(TM):
    def draw(S):
        sk = S.sk
        A = _meadow(sk, pre=True)
        g = A['ground']
        # fix round 3: her near hand drawn up to her chest as she sees the flower (elbow down and in); the plain
        # hanging arm under its pinned sleeve read as a square 'L' arm at review size
        _fig(sk, cast.persephone('stand', expr='smile', tilt=0.16, bow=0.06,
                                 arm_n=cast._A((40, -178), 'cup', wrist=-0.9), arm_f=cast._A((8, -118))),
             PX, g(PX), 1.12, 1, layer=60)
        t_n = S.t(TM.w(14, 'narcissus'))
        _ink(sk, t_n - 0.15, 2.6, lambda: cast.narcissus(sk, NX, NY, s=1.22, blooms=100, seed=8), layer=40)
        t_j = S.t(TM.w(14, 'sky and earth'))
        S.cam = _cam_keys([(0.0, (1.62, 1500, 700)), (t_n + 2.8, (1.74, 1530, 668)),
                           (t_j - 0.6, (1.70, 1530, 660)), (t_j + 2.2, (1.12, 1440, 560)), (S.dur, (1.1, 1440, 552))])
        rip = A['dyn']['ripples']
        wind = A['dyn']['wind']
        sea = A['dyn']['sea']

        def dyn(u):
            k = ss((u - t_j + 0.3) / 1.2)
            return wind(u) + sea(u) + (rip(u - t_j, k=k) if k > 0 else [])
        S.dyn = dyn
    return draw


# ======================================================================= the chariot
def ch2_car(sk, x, y, s=1.0, f=1, phase=0.0, gait='gallop', team=2, gold=True, horse_col=DARK, driver=None,
            passenger=None, layer=50, reins=True, lift=0.0):
    """the kit's chariot and its pair of horses (cast.chariot: the far horse out of step with the near one), with
    the driver and a passenger placed here so both stand inside the car (the passenger in the driver's arm, in front
    of him) and the reins running from the driver's hands to the mouths. (x, y) ground under the hub. lift is kept
    for callers (the kit's team carries its own head positions). Layers layer .. layer + 50."""
    out = cast.chariot(sk, x, y, s, f, team=2, gold=gold, phase=phase, gait=gait, horse_col=horse_col,
                       wheel_rot=-phase * 11 * TAU / 6 * f, layer=layer, driver=None, passenger=None, reins=False)
    if driver is not None:
        dxd = -40 if passenger is not None else -6
        sk.on(layer + 24)
        cast.put(sk, driver, x + f * dxd * s, y - 66 * s, s, f)
        out['hands'] = [tuple(cast._map(np.array(driver.anchors[k]), x + f * dxd * s, y - 66 * s, s, f))
                        for k in ('hand_n', 'hand_f') if k in driver.anchors]
    if passenger is not None:
        sk.on(layer + 34)
        cast.put(sk, passenger, x + f * 50 * s, y - 72 * s, s, f)      # inside the car box, in his arm
    if reins and driver is not None and out.get('hands'):
        sk.on(layer + 48)
        h = np.array(out['hands'][0 if passenger is None else -1])
        for m in out['mouths'][-2:]:
            m = np.array(m)
            sk.add(smooth(tuple(h), tuple((h + m) / 2 + np.array([0, 16 * s])), tuple(m)), w=1.2 * s ** 0.6, a=0.85)
    return out


def ch2_car_dyn(u, x, y, s=1.0, f=1, speed=1.2, layer=50, **kw):
    """ch2_car as dynamic items at time u (x, y, s may be functions of u); speed = strides per second"""
    V = lambda v: v(u) if callable(v) else v
    sk = Sketch(3)
    sk.at(-100.0)
    ch2_car(sk, V(x), V(y), V(s), f, phase=(u * speed) % 1.0, layer=layer, **kw)
    return at_time(sk.items, 1e9)


# ======================================================================= p15: the snare
def d030_cutaway(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_meadow(sk, 'cutaway', pre=True, x0=0, width=1920, layer=0)
        nx, gy = A['root_top']
        _fig(sk, cast.persephone('stand', expr='smile', tilt=0.16, bow=0.06,
                                 arm_n=cast._A((40, -178), 'cup', wrist=-0.9), arm_f=cast._A((8, -118))),
             nx - 190, gy, 0.8, 1, layer=30)     # as 029 left her (fix round 3: hand to her chest, no 'L' arm)
        _ink(sk, -50, 1, lambda: cast.narcissus(sk, nx, gy, s=0.85, blooms=100, seed=8), layer=20)
        t_z = S.t(TM.w(15, 'will of Zeus'))
        t_l = S.t(TM.w(15, 'lord of the dead'))
        # Zeus, small and far above on his cloud throne, points down at the flower; a dotted line of his will runs
        # from his finger to the bloom
        zx, zy, zs = nx + 510, 128, 0.55
        ZF = cast.zeus('point_down', expr='stern', arm_n=cast._A((128, -98), 'point', wrist=0.1, sleeve='bare'))
        _fig(sk, ZF, zx, zy, zs, -1, layer=40, t0=t_z - 0.45, dur=1.1)
        _ink(sk, t_z - 0.5, 0.6, lambda: sets.cloud(sk, zx - 6, zy + 46, 0.7, a=0.75, wa=0.4), layer=36)
        hx, hy = cast.anchor(ZF, 'hand_n', zx, zy, zs, -1)
        sk.on(46)
        sk.at(t_z + 0.5)
        cards._dotted(sk, smooth((hx - 8, hy + 4), (hx - 90, hy + 70), (nx + 40, gy - 300)), red=False, dash=9, gap=9,
                      w=1.8, dur=0.9)
        # the root runs down into the dark, to the lord of the dead
        rng = np.random.default_rng(4)
        pts = [(nx, gy + 22)]
        for k in range(12):
            pts.append((nx + 22 * math.sin(k * 0.9) + rng.uniform(-8, 8), gy + 22 + (k + 1) * 108))
        R = smooth(*pts)
        sk.on(12)
        sk.at(t_z + 1.0)
        sk.add(R, w=2.4, dur=max(1.5, t_l + 1.4 - (t_z + 1.0)), a=0.95)
        for k in range(2, 12, 2):
            p = np.array(pts[k])
            d = 1 if k % 4 else -1
            sk.at(t_z + 1.0 + (t_l + 1.4 - t_z - 1.0) * k / 12.0)
            sk.add(quad(p, p + (d * 40, 30), p + (d * 70, 80)), w=1.3, a=0.8, dur=0.3)
        sk.at(t_l + 0.6)
        sk.on(50)
        _fig(sk, cast.hades('enthroned', expr='calm'), nx + 140, gy + 1380, 0.95, -1, layer=50, t0=t_l + 0.4, dur=1.4)
        S.cam = _cam_keys([(0.0, (1.45, nx - 60, 420)), (t_z - 0.8, (1.5, nx - 40, 410)), (t_z + 0.6, (1.06, 1000, 330)),
                           (t_l - 0.6, (1.1, 1040, 470)), (t_l + 1.6, (1.0, 1040, 1560)), (S.dur, (1.04, 1040, 1590))])
        cam = S.cam
        S.night = lambda u: A['night_at'](cam(u)[2]) * 0.92
        wind = A['dyn']['wind']
        glow_items = [('w', ellpoly(nx + 120, gy + 1260, 260, 200, 30), GLOW, 0.28, 60)]
        S.dyn = lambda u: wind(u) + (glow_items if u > t_l + 0.6 else [])
    return draw


def d031_quote(TM):
    def draw(S):
        sk = S.sk
        sk.on(0)
        q0 = S.t(TM.w(15, 'a snare'))
        ch2_quote(sk, ['a snare for the bloom-like girl'], 'Homeric Hymn to Demeter 8', 'Hugh G. Evelyn-White',
                  t0=-0.1, dur=max(2.2, min(2.8, q0 + 1.6)))
        S.cam = drift(1.0, (960, 540), 1.025, (960, 534), S.dur)
    return draw


# ======================================================================= p16: the abduction
def d032_reach(TM):
    def draw(S):
        sk = S.sk
        A = _meadow(sk, pre=True)
        g = A['ground']
        x = NX - 190
        _fig(sk, cast.persephone('reach_both', expr='smile'), x, g(x), 1.12, 1, layer=60)
        _ink(sk, -50, 1, lambda: cast.narcissus(sk, NX, NY, s=1.22, blooms=100, seed=8), layer=40)
        S.cam = drift(1.75, (NX - 70, 700), 2.15, (NX - 40, 690), S.dur)
        wind = A['dyn']['wind']
        S.dyn = lambda u: wind(u)
    return draw


CH_X0, CH_W = -640, 3200      # the chasm set reaches well past the frame on both sides (the team arrives from the left)


def _chasm_open(sk):
    """set_chasm('open') pre-drawn; the chasm's own items are taken out (returned) so a shot can open them"""
    A = sets.set_chasm(sk, 'open', pre=True, x0=CH_X0, width=CH_W, layer=0, seed=21)
    i0, i1 = A['items']
    ch = [it for it in sk.items[i0:i1] if it[-3] in (5, 6)]
    near = next(it[1] for it in ch if it[0] == 's' and it[-3] == 6)
    sk.items[i0:i1] = [it for it in sk.items[i0:i1] if it[-3] not in (5, 6)]
    lip = np.asarray(near, float)
    o = np.argsort(lip[:, 0])
    lx, ly = lip[o, 0], lip[o, 1]
    f = lambda xs: np.interp(xs, lx, ly, left=2000.0, right=2000.0)
    return A, at_time(ch, 1e9), f, (lx.min(), lx.max())


def d033_gape(TM):
    def draw(S):
        sk = S.sk
        A, CH, lip, (lx0, lx1) = _chasm_open(sk)
        g = A['ground']
        cx, cy = A['chasm']
        t_g = S.t(TM.w(16, 'The ground gapes'))
        t_d = S.t(TM.w(16, 'drives out'))
        # the narcissus by the place where the ground will open, the girl reaching for it
        tmp = Sketch(8)
        tmp.on(40)
        tmp.at(-50)
        cast.narcissus(tmp, 395, 845, s=0.8, blooms=100, seed=8)
        NARC = at_time(tmp.items, 1e9)
        px = 255
        F_reach = cast.persephone('reach_both', expr='calm')
        F_fear = cast.persephone('spring_up', expr='fear')
        def girl(u, F):
            k = Sketch(5)
            k.on(60)
            k.at(-50)
            cast.put(k, F, px, g(px), 0.95, 1)
            return at_time(k.items, 1e9)
        G_reach, G_fear = girl(0, F_reach), girl(0, F_fear)
        # the chariot rises out of the chasm and leaps away up and to the right
        x0, x1, x2 = cx - 330, cx - 120, 1500
        yb, yl, ya = cy + 330, cy + 40, 560
        def car_x(u):
            k = (u - t_d) / 1.1
            if k < 1:
                return x0 + (x1 - x0) * ss(k)
            return x1 + (x2 - x1) * min(1.0, (u - t_d - 1.1) / 3.2)
        def car_y(u):
            k = (u - t_d) / 1.1
            if k < 1:
                return yb + (yl - yb) * (1 - (1 - max(0, k)) ** 2)
            return yl + (ya - yl) * min(1.0, (u - t_d - 1.1) / 3.2)
        H = cast.hades('drive')

        def dyn(u):
            out = list(A['dyn']['wind'](u))
            k = ss((u - t_g) / 0.9) if u >= t_g else 0.0
            if k < 0.86:
                out += NARC
            if u >= t_g:
                out += ch2_scale_items(CH, (cx, cy), 0.3 + 0.7 * k, 0.04 + 0.96 * k)
                out += A['dyn']['dust'](u, k=k)
            out += G_reach if u < t_g + 0.25 else G_fear
            if u >= t_d - 0.1:
                its = ch2_car_dyn(u, car_x(u), car_y(u), 0.95, 1, speed=1.3, layer=80, team=2, driver=H,
                                  lift=0.12 * max(0, 1 - (u - t_d) / 1.6))
                if u < t_d + 1.4:
                    its = ch2_clip_above(its, lip, lx0, lx1)
                out += its
            return out
        S.dyn = dyn

        def cam(u):
            base = env(u, [(0.0, (1.4, 620, 760)), (t_g, (1.42, 640, 760)), (t_d - 0.4, (1.3, 760, 720)),
                           (t_d + 1.0, (1.08, 980, 600)), (S.dur, (1.08, 1010, 585))])
            q = max(0.0, 1 - (u - t_g) / 0.9) if u >= t_g else 0.0
            j = 7 * q * math.sin(u * 61) , 5 * q * math.sin(u * 47 + 1)
            return (base[0], base[1] + j[0], base[2] + j[1])
        S.cam = cam
    return draw


def ch2_rot_items(items, c, ang):
    """dynamic items rotated about c by ang (radians; text left as it is)"""
    if abs(ang) < 1e-4:
        return items
    return [it if it[0] == 't' else (it[0], rot(it[1], c, ang)) + tuple(it[2:]) for it in items]


def d034_caught(TM):
    def draw(S):
        sk = S.sk
        A, CH, lip, (lx0, lx1) = _chasm_open(sk)
        g = A['ground']
        cx, cy = A['chasm']
        px = 250
        t_c = max(0.9, S.t(TM.we(16, 'catches her up')) - 0.1)
        t_a = S.t(TM.w(16, 'carries her'))
        tmp = Sketch(5)
        tmp.on(140)
        tmp.at(-50)
        cast.put(tmp, cast.persephone('spring_up', expr='fear'), px, g(px), 0.95, 1)
        GIRL = at_time(tmp.items, 1e9)
        # flowers she held fall where she stood
        rng = np.random.default_rng(9)
        for k in range(6):
            fx, fy = px + rng.uniform(-60, 90), g(px) + rng.uniform(-6, 20)
            kd = ['rose', 'crocus', 'iris', 'violet', 'hyacinth', 'rose'][k]
            sk.on(55)
            sk.at(t_c + 0.3 + 0.12 * k)
            sets._rotated(sk, (fx, fy), rng.choice([-1, 1]) * rng.uniform(1.3, 1.7),
                          lambda kd=kd, fx=fx, fy=fy: sets.flower(sk, kd, fx, fy, s=1.0, a=0.85))
        H = cast.hades('hold_her')
        P_ = cast.persephone('lifted')
        H0 = cast.hades('drive')
        s0 = 0.95
        xc = px - 72 * s0              # the car where her place in it is where she stands
        # after the catch: the team turns for the chasm, leaps the near lip and plunges into the dark
        t_go = t_c + 0.45
        t_top = t_go + 1.6                        # the top of the leap, over the cleft
        t_low = max(t_top + 2.4, min(S.dur - 1.8, t_a + 1.0))   # gone below the lip ('carries her away')
        xm = cx - 260                  # where the leap peaks (car hub)
        y_top = cy + 115               # the car over the dark of the cleft, just behind the near lip
        def car_x(u):
            if u < t_c:
                return xc - 620 * (1 - u / t_c) ** 2          # galloping in, reining in at her side
            if u < t_top:
                return xc + (xm - xc) * ss((u - t_go) / (t_top - t_go)) if u > t_go else xc
            return xm + 300 * min(1.0, (u - t_top) / (t_low - t_top))
        def car_y(u):
            if u < t_top:
                k = ss((u - t_go) / (t_top - t_go)) if u > t_go else 0.0
                return g(px) + 8 + (y_top - g(px) - 8) * k - 80 * math.sin(math.pi * k) * 0.6
            k = min(1.0, (u - t_top) / (t_low - t_top))
            return y_top + 330 * k ** 1.35
        def car_s(u):
            k = ss((u - t_go) / (t_top - t_go)) if u > t_go else 0.0
            return s0 - 0.22 * k
        def car_ang(u):
            if u < t_top:
                k = ss((u - t_go) / (t_top - t_go)) if u > t_go else 0.0
                return -0.16 * math.sin(math.pi * k)
            return 0.42 * ss((u - t_top) / (t_low - t_top) * 1.4)
        t_close = min(S.dur - 0.9, t_low + 0.1)

        def dyn(u):
            out = list(A['dyn']['wind'](u))
            kc = ss((u - t_close) / 0.8) if u > t_close else 0.0
            out += ch2_scale_items(CH, (cx, cy), 1 - 0.75 * kc, 1 - 0.96 * kc)
            out += list(A['dyn']['dust'](u, k=0.6 * (1 - kc)))
            if u < t_c:
                out += GIRL
                its = ch2_car_dyn(u, car_x(u), car_y(u), s0, 1, speed=1.25, layer=80, team=2, driver=H0)
            elif u < t_low + 0.1:
                x, y, s = car_x(u), car_y(u), car_s(u)
                its = ch2_car_dyn(u, x, y, s, 1, speed=1.25, layer=80, team=2, driver=H, passenger=P_)
                its = ch2_rot_items(its, (x + 120 * s, y - 60 * s), car_ang(u))
                if u > t_top:
                    its = ch2_clip_above(its, lip, lx0, lx1)
            else:
                its = []
            return out + its
        S.dyn = dyn
        S.cam = _cam_keys([(0.0, (1.32, 330, 740)), (t_c, (1.36, 330, 730)), (t_go + 0.3, (1.3, 380, 730)),
                           (t_top, (1.18, 640, 720)), (t_low, (1.14, 700, 740)), (S.dur, (1.12, 720, 745))])
    return draw


# ======================================================================= p17: the cry
def _static_items(fn, seed=5):
    """items of a drawing made by fn(sk) in a scratch sketch, fully drawn (to switch poses in S.dyn)"""
    k = Sketch(seed)
    k.at(-50)
    fn(k)
    return at_time(k.items, 1e9)


def d035_scream(TM):
    def draw(S):
        sk = S.sk
        sk.on(0)
        sk.at(-50)
        sets.sky(sk, -300, 3200, -200, 1200, SKYW, 0.38)
        for (x, y, s_) in [(380, 170, 1.0), (1250, 120, 0.8), (2050, 260, 1.1), (2700, 150, 0.9)]:
            sets.cloud(sk, x, y, s_, a=0.5)
        # fix round 3: a hand raised to her mouth as she cries out (elbow down and in), so the near sleeve no longer
        # stands out from the shoulder as a boxy, square-looking arm
        B = cast.bust('persephone', 'fear', 'profile', gesture='hand_chin', seed=7)
        bx, by, bs = 560, 1120, 1.18
        _fig(sk, B, bx, by, bs, 1, layer=20)
        mx, my = cast.anchor(B, 'mouth', bx, by, bs, 1)
        t_s = S.t(TM.w(17, 'screams')) + 0.1
        t_n = S.t(TM.w(17, 'He does not'))
        sk.on(40)
        pts = [(mx + 18, my + 2), (mx + 300, my - 60), (mx + 800, my - 40), (mx + 1300, my - 140), (mx + 1800, my - 120),
               (mx + 2100, my - 170)]
        ch2_cry(sk, pts, t_s, max(1.6, t_n + 0.6 - t_s), w=2.8)
        x_end = mx + 2100
        S.cam = _cam_keys([(0.0, (1.12, 760, 620)), (t_s, (1.12, 780, 610)), (t_n + 0.4, (1.0, x_end - 620, 470)),
                           (S.dur, (1.0, x_end - 560, 462))])
    return draw


def d035_zeus_far(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_olympus(sk, 'far', pre=True, x0=0, width=1920, layer=0)
        zx, zy = A['zeus']
        _fig(sk, cast.zeus('enthroned_away'), zx - 6, zy - 2, 0.27, 1, layer=12)
        # the cry arrives from the left and dies away below the mountain
        sk.on(40)
        ch2_cry(sk, [(-160, 760), (120, 690), (420, 720), (640, 640), (760, 620)], 0.1, 1.6, w=2.4, amp=5)
        t_s = S.t(TM.w(17, 'far off'))
        t_o = S.t(TM.w(17, 'receiving offerings'))
        S.cam = _cam_keys([(0.0, (1.0, 960, 560)), (t_s - 0.2, (1.0, 950, 560)), (t_o, (2.1, zx + 40, zy - 30)),
                           (S.dur, (2.3, zx + 50, zy - 40))])
        smoke = A['dyn']['smoke']
        S.dyn = lambda u: smoke(u)
    return draw


def d036_hecate(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_cave(sk, 'close', pre=True, x0=0, width=1920, layer=0)
        mx, my = A['mouth']
        g = A['ground']
        x = mx + 60
        t_h = S.t(TM.w(17, 'hears the cry'))
        F0 = cast.hecate('stand_torch')
        F1 = cast.hecate('look_up')
        sk.on(40)
        ch2_cry(sk, [(-200, 300), (400, 250), (1000, 330), (1600, 260), (2200, 300)], 0.15, 2.2, w=2.4, amp=6)
        def dyn(u):
            F = F0 if u < t_h + 0.35 else F1
            its = cast.dynfig(u, lambda **k: F, x, g(x) + 2, s=1.15, f=1, layer=20, light=0.85)
            return its + A['dyn']['wind'](u)
        S.dyn = dyn
        S.cam = drift(1.0, (960, 600), 1.12, (x + 60, 640), S.dur)
        S.night = A['night']
    return draw


def d036_helios(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_sun_sky(sk, 'high', pre=True, x0=0, width=1920, layer=0)
        cx, cy = A['chariot']
        sk.at(-50)
        ch2_car(sk, cx + 140, cy, 0.82, -1, phase=0.0, gait='stand', team=2, gold=True, horse_col=GOLDW,
                driver=cast.helios('rein_in'), layer=20)
        sk.on(80)
        ch2_cry(sk, [(-200, 560), (300, 520), (800, 560), (1150, 520)], 0.1, 1.5, w=2.4, amp=6)
        S.cam = drift(1.0, (960, 540), 1.14, (1080, 560), S.dur)
        rays = A['dyn']['rays']
        S.dyn = lambda u: rays(u)
    return draw


def d037_mother(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_fields(sk, 'wheat', pre=True, x0=0, width=1920, layer=0)
        g = A['ground']
        x = 1300
        t_h = S.t(TM.w(17, 'hears it'))
        sk.on(40)
        F0 = cast.demeter('stand', expr='calm')
        F1 = cast.demeter('stand', expr='grief')
        G0 = _static_items(lambda k: (k.on(30), cast.put(k, F0, x, g(x) + 4, 1.2, 1)))
        G1 = _static_items(lambda k: (k.on(30), cast.put(k, F1, x, g(x) + 4, 1.2, -1)))
        hx, hy = cast.anchor(F1, 'head', x, g(x) + 4, 1.2, -1)
        ch2_cry(sk, [(-200, hy - 220), (350, hy - 170), (800, hy - 90), (hx - 70, hy - 6)], 0.1, max(1.2, t_h - 0.1), w=2.4,
                amp=6)
        wind = A['dyn']['wind']
        S.dyn = lambda u: (G0 if u < t_h + 0.15 else G1) + wind(u)
        S.cam = _cam_keys([(0.0, (1.0, 960, 540)), (t_h, (1.05, 1000, 530)), (S.dur, (1.7, hx - 40, hy + 60))])
    return draw


# ======================================================================= p18: what the poem has done
def _ticks(sk, t0, dur):
    cards.hymn_ticks(sk, x0=268, y0=300, cols=33, n=495, t0=t0, dur=dur)


def _tick_xy(i):
    r, c = divmod(i, 33)
    return 268 + c * 42, 300 + r * 38


def _tick_span(sk, a, b, col, alpha, t0, dur=0.8):
    """a wash behind ticks a..b (inclusive), row by row"""
    ra, ca = divmod(a, 33)
    rb, cb = divmod(b, 33)
    for r in range(ra, rb + 1):
        c0 = ca if r == ra else 0
        c1 = cb if r == rb else 32
        x0, y = _tick_xy(r * 33 + c0)
        x1 = _tick_xy(r * 33 + c1)[0]
        P = np.array([(x0 - 16, y - 18), (x1 + 16, y - 18), (x1 + 16, y + 18), (x0 - 16, y + 18)])
        sk.at(t0 + dur * (r - ra) / max(1, rb - ra + 1))
        sk.wash(P, col, alpha, dur=0.4)


def _ticks_title(sk, t0):
    sk.at(t0)
    cards._text(sk, 'Homeric Hymn to Demeter: 495 lines', 960, 200, size=40, font='serif_i', dur=0.8)
    cards.red_rule(sk, 960, 240, w=90, dur=0.3)


def d038_forty(TM):
    def draw(S):
        sk = S.sk
        sk.on(0)
        _ticks_title(sk, -50)
        _ticks(sk, -0.45, 0.9)                   # the grid is up within half a second of the cut
        t_f = S.t(TM.w(18, 'first forty'))
        sk.on(1)
        _tick_span(sk, 0, 38, OCHRE, 0.55, t_f, 0.5)
        sk.on(5)
        x, y = _tick_xy(38)
        ch2_note(sk, 'lines 1-39: the meadow, the snare, the cry', 270, 300 + 15 * 38 + 70, size=40,
                 t0=t_f + 0.5, dur=1.0)
        S.cam = drift(1.0, (960, 560), 1.08, (900, 540), S.dur)
    return draw


def d038_empty(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_meadow(sk, 'empty', pre=True, x0=0, width=MW, layer=0, seed=MSEED)
        bx, by = A['basket']
        S.cam = drift(1.35, (bx + 120, 720), 1.6, (bx + 140, 760), S.dur)
        wind = A['dyn']['wind']
        S.dyn = lambda u: wind(u)
    return draw


def ch2_roundel(sk, cx, cy, r, t0, content, label, t_label, L, t_ring=None):
    """an inked roundel (a vignette): content() drawn inside, a paper ring hides what spills over the edge, the
    label lettered beneath"""
    sk.on(L)
    sk.at(t0)
    content()
    sk.on(L + 9)
    t0 = t0 if t_ring is None else t_ring
    outer = np.array([(cx - r - 90, cy - r - 90), (cx + r + 90, cy - r - 90), (cx + r + 90, cy + r + 90),
                      (cx - r - 90, cy + r + 90)])
    sk.at(t0)
    sk.occ(sets._holed(outer, (cx, cy), r, r, 64), dur=0.01)
    sk.add(ell(cx, cy, r, r, start=250, over=8), w=2.4, dur=0.5)
    sk.add(ell(cx, cy, r + 9, r + 9, start=260, over=6), w=1.1, a=0.75, dur=0.5)
    sk.wash(ellpoly(cx, cy, r, r, 48), SKYW, 0.35, dur=0.6)
    sk.at(t_label)
    cards._text(sk, label, cx, cy + r + 62, size=40, font='serif_i', dur=0.7)


def d039_emblems(TM):
    def draw(S):
        sk = S.sk
        t1 = S.t(TM.w(18, "a father's bargain"))
        t2 = S.t(TM.w(18, 'a flower set'))
        t3 = S.t(TM.w(18, 'a girl the poet'))
        r = 205
        ys = 450
        def zh():
            _fig(sk, cast.bust('zeus', 'calm', 'profile'), 300, ys + r - 10, 0.42, 1, layer=10, t0=t1 - 0.15, dur=0.8)
            _fig(sk, cast.bust('hades', 'calm', 'profile'), 540, ys + r - 10, 0.42, -1, layer=20, t0=t1 + 0.25, dur=0.8)
        ch2_roundel(sk, 420, ys, r, t1 - 0.2, zh, 'a father’s bargain', t1 + 0.5, 10, t_ring=-0.55)
        ch2_roundel(sk, 960, ys, r, t2 - 0.2,
                    lambda: _ink(sk, t2 - 0.15, 1.2, lambda: cast.narcissus(sk, 960, ys + 170, s=0.95, blooms=100, seed=8),
                                 layer=40), 'a trap', t2 + 0.9, 40, t_ring=-0.45)
        ch2_roundel(sk, 1500, ys, r, t3 - 0.2,
                    lambda: _fig(sk, cast.bust('persephone', 'fear', 'profile'), 1490, ys + r - 10, 0.5, 1, layer=70,
                                 t0=t3 - 0.15, dur=0.9), 'unwilling', t3 + 1.2, 70, t_ring=-0.35)
        # build 7 (Gemini): all three roundels whole in frame from the start (a ring cut by the frame edge read as a
        # stray fourth circle); a slow push instead of the pan
        S.cam = _cam_keys([(0.0, (1.0, 960, 540)), (S.dur, (1.05, 960, 520))])
    return draw


# ======================================================================= p19: the poem leaves her
def d040_sealed(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_chasm(sk, 'sealed', pre=True, x0=0, width=1920, layer=0, seed=21)
        S.cam = drift(1.1, (960, 760), 1.0, (960, 80), S.dur)
        wind = A['dyn']['wind']
        S.dyn = lambda u: wind(u)
    return draw


def d041_unseen(TM):
    def draw(S):
        sk = S.sk
        sk.on(0)
        sk.at(-50)
        _ticks_title(sk, -50)
        _ticks(sk, -50, 0.1)
        sk.on(1)
        _tick_span(sk, 0, 38, OCHRE, 0.55, -50, 0.1)
        t_n = S.t(TM.w(19, 'three hundred'))
        sk.on(2)
        _tick_span(sk, 39, 341, UMBERW, 0.36, t_n - 0.2, 1.6)
        sk.on(5)
        ch2_note(sk, 'lines 40-342: Persephone unseen', 270, 300 + 15 * 38 + 70, size=40, t0=t_n + 1.2, dur=1.2)
        S.cam = drift(1.08, (900, 540), 1.0, (960, 560), S.dur)
    return draw


def d042_demeter(TM):
    def draw(S):
        sk = S.sk
        A = sets.set_night_road(sk, 'night', pre=True, x0=0, width=1920, layer=0)
        g = A['ground']
        T = 7.8                      # six half cycles of the walk: she stops with her feet together
        xa, xb = -170, 700
        xf = lambda u: xa + (xb - xa) * min(1.0, u / T)
        sk.on(12)
        sk.at(-50)
        sets._glow(sk, xb + 20, g(xb) - 200, 330, a=0.55)
        F = cast.demeter('stand', expr='grief')
        STAND = _static_items(lambda k: (k.on(20), cast.put(k, F, xb, g(xb) + 4, 1.05, 1)))
        hx, hy = cast.anchor(F, 'head', xb, g(xb) + 4, 1.05, 1)
        sea = A['dyn']['sea']
        wind = A['dyn']['wind']

        def dyn(u):
            if u < T:
                fig = cast.dynfig(u, cast.demeter, xf, lambda uu: g(xf(uu)) + 4, 1.05, 1, layer=20, walk=1.3,
                                  pose='walk', expr='grief')
            else:
                fig = STAND
            # build 7 (Gemini): her cloak is wash only, so the hill line showed through it while she walked; paper
            # under each of her washes keeps everything behind her hidden
            paper = [('f', it[1], 1.0, it[4] - 0.001) for it in fig if it[0] == 'w' and it[4] >= 15]
            return paper + fig + sea(u) + wind(u)
        S.dyn = dyn
        S.cam = _cam_keys([(0.0, (1.0, 900, 540)), (T - 1.0, (1.08, 820, 560)), (S.dur, (2.2, hx + 30, hy + 120))])
        S.night = 0.62
    return draw


# ======================================================================= the shots
def shots(TM):
    W_ = lambda k, ph, d=0.25: TM.w(k, ph) - d
    out = [
        cards.chapter_shot(TM.card_start(12), None, 'II', 'A Snare for the Girl'),
        Shot(TM.card_end(12), d023_manuscript(TM), name='023 one manuscript', seed=231),
        Shot(W_(12, 'Most scholars'), d024_attica(TM), name='024 Attica: Athens to Eleusis', seed=241),
        Shot(TM.ps(13) - 0.25, d025_tree(TM), name='025 the family tree inks', seed=251),
        Shot(W_(13, "in the translator's", 0.2), d025_quote(TM), name='025q quote: given to him by Zeus', seed=252),
        Shot(W_(13, 'Her father'), d026_tree_gave(TM), name='026 the red line: gave', seed=261),
        Shot(TM.ps(14) - 0.25, d028_meadow(TM), name='028 the meadow, flowers as named', seed=281),
        Shot(W_(14, 'Then she sees'), d029_narcissus(TM), name='029 the narcissus', seed=291),
        Shot(TM.ps(15) - 0.25, d030_cutaway(TM), name='030 the root of the snare', seed=301),
        Shot(W_(15, 'as the Hymn puts', 0.2), d031_quote(TM), name='031 quote: a snare for the bloom-like girl', seed=311),
        Shot(TM.ps(16) - 0.25, d032_reach(TM), name='032 she reaches with both hands', seed=321),
        Shot(W_(16, 'The ground gapes'), d033_gape(TM), name='033 the ground gapes, the horses burst out', seed=331),
        Shot(W_(16, 'He catches'), d034_caught(TM), name='034 he catches her up', seed=341),
        Shot(TM.ps(17) - 0.25, d035_scream(TM), name='035 she screams for her father', seed=351),
        Shot(W_(17, 'He is sitting'), d035_zeus_far(TM), name='035b Zeus far off, receiving offerings', seed=352),
        Shot(W_(17, 'Hecate hears'), d036_hecate(TM), name='036 Hecate hears in her cave', seed=361),
        Shot(W_(17, 'So does Helios'), d036_helios(TM), name='036b so does Helios', seed=362),
        Shot(W_(17, 'And at the last'), d037_mother(TM), name='037 her mother hears it', seed=371),
        Shot(TM.ps(18) - 0.25, d038_forty(TM), name='038 the first forty lines', seed=381),
        Shot(W_(18, 'There is no courtship'), d038_empty(TM), name='038b no courtship, no choice: the empty meadow', seed=382),
        Shot(W_(18, "There is a father's"), d039_emblems(TM), name='039 a bargain, a trap, unwilling', seed=391),
        Shot(TM.ps(19) - 0.25, d040_sealed(TM), name='040 the poem leaves her: the sealed ground', seed=401),
        Shot(W_(19, 'For the next'), d041_unseen(TM), name='041 three hundred lines unseen', seed=411),
        Shot(W_(19, 'The story stays'), d042_demeter(TM), name='042 the story stays with Demeter', seed=421),
    ]
    return out
