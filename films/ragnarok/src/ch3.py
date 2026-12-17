"""Myths in Ink, film 2 (Ragnarok): CHAPTER III, The Wolf Age (parts p29-p40).

The Fimbulwinter at the farmstead and its tally, the brothers with axes and the axe-time lines, the wolf that catches
and swallows the sun (the OCHRE DRAINS out of the film here: from shot 063 on every wash in this chapter is drained to
umber-grey and the night stays up; the film stays so until the daughter-sun at p66), the moon and the stars going
out, the versions table on who takes the sun and the Iron Wood stone, Garm and the refrain strip, Loki's children,
Tyr's hand, Fenrir's jaws from earth to sky, the Midgard Serpent and the flood, Naglfar and Snorri's advice on nails,
who steers, the split southern sky and Surt's riders, Bifrost breaking, Heimdall's horn, Odin at Mimir's well and the
ash Yggdrasil shivering.

Every time inside a shot follows the voice through TM (ps / w / we / sent_end); nothing is fixed in seconds.

Helpers defined here (prefix ch3_):
  ch3_build(fig, ...)        a figure's items inked from t0 (or complete), its paper down with its first stroke
  ch3_show / ch3_phases      items visible at shot time u (one figure pose snapping to the next)
  ch3_drain_col, ch3_drained the ochre drained out of a wash colour / out of every wash of a list of items
  ch3_shot(..., drained=k)   a Shot whose sketch and dyn are drained (every shot after the wolf takes the sun)
  ch3_fix(items, cam)        items laid out in SCREEN coords kept fixed on screen while the camera moves
  ch3_retime(sk, i0, fn)     regroup a card's items onto the words (rows, helms, tallies inked as they are named)
  ch3_tally                  the tally card of shot 058, the snow strokes and the war strokes inked on their words
  ch3_emblem                 the four struck emblems of shot 061 (axe, sword, split shield, wolf's head)
  ch3_star_items             stars as points of lifted light that go out one by one
  ch3_soundwaves             Heimdall's horn: widening ink arcs
  ch3_bridge_items           Bifrost as fine parallel strands (no colour at all) that break and fall
  ch3_label                  a small-capitals label lit on a night picture
"""
import math
import numpy as np
import ink2
from ink2 import (Sketch, seg, poly, arc, ell, ellpoly, bez, quad, smooth, rot, at_time, clip_below, GLOW, HIC)
import myth
from myth import Shot, drift, env, ss
import cast
import beasts as B
import sets
import cards
import stone
from pal import (OCHRE, GOLDW, OLIVE, SAGE, UMBERW, DARK, STONE, SEA, SKYW, CREAMW, SKIN, LINEN, FIRE, EMBER, IRON,
                 GOLDH)

NIGHT_CARD = 0.42       # cards after the drain: the umber lies over the card paper too (lettering stays legible;
                        # fix round 1: the umber rule wants cards, desk and stone at ~0.35-0.45 until the daughter-sun)


# =================================================================== helpers
def ch3_build(fig, x, y, s=1.0, f=1, layer=20, t0=-100.0, dur=None, seed=7, rig='cast', fill_at=None, lw=None):
    """the items of a placed figure (cast rig: cast.put, beasts rig: rig='beasts'), inked from shot time t0 (squeezed
    into dur s when given); t0 < 0: complete. Its paper (occluders) is down with its first stroke."""
    sk = Sketch(seed, speed=2600.0)
    sk.on(layer)
    sk.at(t0)
    if rig == 'beasts':
        B.put(sk, fig, x, y, s, f, lw=lw)
    else:
        cast.put(sk, fig, x, y, s, f)
    if dur is not None and t0 >= 0:
        sk.squeeze(0, t0, t0 + dur)
    if t0 >= 0:
        tf = t0 if fill_at is None else fill_at
        sk.items = [it[:-2] + (tf, 0.05) if it[0] == 'f' else it for it in sk.items]
    return sk.items


def ch3_show(items, u, t_on=-1e9, t_off=1e9):
    if u < t_on or u >= t_off:
        return []
    return at_time(items, u)


def ch3_phases(u, phases):
    """phases = [(t_start, items), ...] in time order: the items of the latest phase begun by u"""
    cur = None
    for t, its in phases:
        if u >= t:
            cur = its
    return [] if cur is None else at_time(cur, u)


_KEEP = (tuple(GLOW), tuple(HIC))


def ch3_drain_col(col, k=1.0):
    """a wash colour with its ochre drained out (k 0..1): toward a grey-brown of the same lightness"""
    col = tuple(col)
    if col in _KEEP or k <= 0:
        return col
    r, g, b = col
    L = 0.3 * r + 0.59 * g + 0.11 * b
    tgt = (L * 1.03, L * 0.99, L * 0.93)     # the paper's own warmth only: no yellow left in it
    out = tuple(int(round((c + (t - c) * k) / 4.0) * 4) for c, t in zip(col, tgt))
    return out


def ch3_drained(items, k=1.0):
    """every wash of a list of items (built or dynamic form) drained of its ochre"""
    if k <= 0:
        return items
    out = []
    for it in items:
        if it[0] == 'w':
            it = it[:2] + (ch3_drain_col(it[2], k),) + it[3:]
        out.append(it)
    return out


def ch3_shot(start, draw, name, seed, drained=1.0):
    """a Shot whose sketch and dyn come out drained (drained = 0 .. 1, or None for a normal shot)"""
    if not drained:
        return Shot(start, draw, name=name, seed=seed)

    def draw2(S):
        draw(S)
        S.sk.items = ch3_drained(S.sk.items, drained)
        if S.dyn is not None:
            d0 = S.dyn
            S.dyn = lambda u: ch3_drained(list(d0(u)), drained)
    return Shot(start, draw2, name=name, seed=seed)


def ch3_cam(S, u):
    return S.cam(u) if callable(S.cam) else S.cam


def ch3_fix(items, cam):
    """items laid out in SCREEN coordinates (1920x1080 at zoom 1) -> world items that stay put on screen under cam"""
    z, cx, cy = cam
    out = []

    def tf(P):
        return (np.asarray(P, float) - (960.0, 540.0)) / z + (cx, cy)
    for it in items:
        k = it[0]
        if k in ('s', 'r'):
            out.append((k, tf(it[1]), it[2] / z) + tuple(it[3:]))
        elif k == 't':
            pay = dict(it[1])
            x, y = tf([(pay['x'], pay['y'])])[0]
            pay.update(x=x, y=y, size=pay['size'] / z)
            out.append(('t', pay) + tuple(it[2:]))
        else:
            out.append((k, tf(it[1])) + tuple(it[2:]))
    return out


def _centre(it):
    if it[0] == 't':
        return it[1]['x'], it[1]['y']
    P = np.asarray(it[1], float)
    return float(P[:, 0].mean()), float(P[:, 1].mean())


def ch3_retime(sk, i0, fn, lead=0.0):
    """regroup items i0.. by fn(x, y) -> group key or None (unchanged); fn.times[key] = new start time. Each group
    keeps its own internal timing and starts at its key's time."""
    groups = {}
    for i in range(i0, len(sk.items)):
        it = sk.items[i]
        if it[0] != 't':
            P = np.asarray(it[1], float)
            if np.ptp(P[:, 0]) > 1300 or np.ptp(P[:, 1]) > 500:
                continue
        key = fn(*_centre(it))
        if key is not None:
            groups.setdefault(key, []).append(i)
    for key, idx in groups.items():
        t_new = fn.times[key] + lead
        t_old = min(sk.items[i][-2] for i in idx)
        for i in idx:
            it = sk.items[i]
            sk.items[i] = it[:-2] + (it[-2] - t_old + t_new, it[-1])


def ch3_label(sk, txt, x, y, size=40, t0=None, sub=None, lift=0.0, anchor='mm', a=1.0):
    """small capitals (and an optional italic line under them), lit by a soft light on a night picture"""
    if t0 is not None:
        sk.at(t0)
    if lift > 0:
        f = ink2.font('serif', size)
        wd = (f.getbbox(txt.upper())[2] + 40) * 0.5 + 40
        if sub:
            wd = max(wd, (ink2.font('serif_i', size * 0.9).getbbox(sub)[2]) * 0.5 + 40)
        cxx = x if anchor[0] == 'm' else (x + wd - 40 if anchor[0] == 'l' else x - wd + 40)
        hh = size * (1.4 if not sub else 2.3)
        sk.glow(ellpoly(cxx, y + (size * 0.5 if sub else 0), wd + 40, hh, 30), a=lift, dur=0.4)
    cards.label(sk, txt, x, y, size=size, anchor=anchor, a=a)
    if sub:
        cards._text(sk, sub, x, y + size * 1.15, size=max(cards.SUB_MIN, int(size * 0.9)), font='serif_i',
                    anchor=anchor, a=0.9 * a)


def ch3_pale(items, f=0.6):
    """the pale memory line: every line, fill and wash of a built item list at f of its strength (paper kept)"""
    out = []
    for it in items:
        k = it[0]
        if k in ('s', 'r'):
            it = it[:3] + (it[3] * f,) + it[4:]
        elif k in ('k', 'q'):
            it = it[:2] + (it[2] * f,) + it[3:]
        elif k == 'w':
            it = it[:3] + (it[3] * f * 0.6,) + it[4:]
        out.append(it)
    return out


def _rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def ch3_head(sk, i0, i1=None, k=0.6):
    """fix round 1: items i0..i1 (a set, a card frame) moved earlier in time, keeping their order and pace, so that a
    share k of their inking is already done at the shot's first frame (no shot opens on empty paper)"""
    its = sk.items
    i1 = len(its) if i1 is None else i1
    if i1 <= i0:
        return
    beg = min(it[-2] for it in its[i0:i1])
    end = max(it[-2] + it[-1] for it in its[i0:i1])
    sh = beg + k * (end - beg)
    for j in range(i0, i1):
        its[j] = its[j][:-2] + (its[j][-2] - sh, its[j][-1])


def ch3_retime_span(sk, idx, t0, dur):
    """the items at indices idx re-inked between t0 and t0 + dur, keeping their order"""
    if not idx:
        return
    beg = min(sk.items[j][-2] for j in idx)
    end = max(sk.items[j][-2] + sk.items[j][-1] for j in idx)
    f = dur / max(1e-6, end - beg)
    for j in idx:
        it = sk.items[j]
        sk.items[j] = it[:-2] + (t0 + (it[-2] - beg) * f, max(0.02, it[-1] * f))


def ch3_drop_near(sk, i0, i1, x, y, r, layers=None):
    """drop the items of i0..i1 whose centre lies within r of (x, y) (e.g. the winter set's pale sun disc)"""
    keep = []
    for j, it in enumerate(sk.items):
        if i0 <= j < i1 and it[0] != 't' and (layers is None or it[-3] in layers):
            cx, cy = _centre(it)
            if math.hypot(cx - x, cy - y) < r:
                continue
        keep.append(it)
    sk.items[:] = keep


def ch3_tab(sk, x0, y0, x1, y1, lift=0.6):
    """a paper tab under a label on a busy or dark picture: the paper hides every line behind it, a soft light lifts
    the night off it, and a hair-line rule edges its top and bottom"""
    sk.occ(_rect(x0, y0, x1, y1), dur=0.15)
    sk.glow(_rect(x0 + 10, y0 + 6, x1 - 10, y1 - 6), a=lift, dur=0.2)
    sk.add(seg((x0 + 6, y0), (x1 - 6, y0)), w=1.2, a=0.6, dur=0.15, wob=0.2)
    sk.add(seg((x0 + 6, y1), (x1 - 6, y1)), w=1.2, a=0.6, dur=0.15, wob=0.2)


def ch3_screen_label(txt, x, y, t0, size=46, sub=None, anchor='mm', lift=0.6, layer=90):
    """a label laid out in SCREEN coordinates on its own paper tab (use with ch3_fix in the shot's dyn, so it stays
    whole inside the title-safe area for the whole camera move); returns its timed items"""
    q = Sketch(5)
    q.on(layer)
    q.at(t0)
    f = ink2.font('serif', size)
    wd = f.getbbox(txt.upper())[2] + size * 0.16 * len(txt)
    if sub:
        wd = max(wd, ink2.font('serif_i', int(size * 0.8)).getbbox(sub)[2])
    xl = x - wd / 2 if anchor[0] == 'm' else (x if anchor[0] == 'l' else x - wd)
    ch3_tab(q, xl - 34, y - size * 0.95, xl + wd + 34, y + size * (2.0 if sub else 0.85), lift=lift)
    cards.label(q, txt, x, y, size=size, anchor=anchor, dur=0.25)
    if sub:
        cards._text(q, sub, x, y + size * 1.15, size=max(cards.SUB_MIN, int(size * 0.8)), font='serif_i', anchor=anchor,
                    a=0.9, dur=0.25)
    return q.items


# ------------------------------------------------------------------- card pieces
def ch3_tally(sk, t_frame, t_snow, t_war):
    """shot 058: FIMBULVETR, 'the great winter'; six tally strokes: three under snowflakes (inked at t_snow), three under
    crossed swords (inked at t_war, the three winters of war that come BEFORE them: on the left)."""
    cards.runestone_band(sk, cards.CARD_RECT, t_frame, 1.2)
    sk.at(t_frame + 0.5)
    cards.label(sk, 'Fimbulvetr', 960, 200, size=50)
    cards._text(sk, '“the great winter”', 960, 262, size=44, font='serif_i', a=0.9)
    cards.accent_rule(sk, 960, 310, w=100, dur=0.3)
    xs = [520 + 150 * k + (90 if k >= 3 else 0) for k in range(6)]
    for grp, t0 in (((3, 4, 5), t_snow), ((0, 1, 2), t_war)):
        for j, k in enumerate(grp):
            sk.at(t0 + 0.42 * j)
            x = xs[k]
            if k < 3:
                cards._swords_glyph(sk, x, 440, s=1.0)
            else:
                cards.weather_mark(sk, 'snow', x, 440, s=0.8)
            sk.add(seg((x + 2, 530), (x - 2, 760)), w=4.2, wob=0.4, dur=0.15)
        sk.at(t0 + 1.4)
        if k >= 3:
            cards._text(sk, 'three winters, no summer', (xs[3] + xs[5]) / 2, 830, size=44, font='serif_i')
        else:
            cards._text(sk, 'three winters of war', (xs[0] + xs[2]) / 2, 830, size=44, font='serif_i')
    return xs


def ch3_emblem(sk, kind, x, y, s=1.0):
    """shot 061: an emblem struck onto the snow like a stamp: bold ink, paper first. kind: axe | sword | shield | wolf"""
    if kind == 'axe':
        haft = seg((x - 70 * s, y + 90 * s), (x + 40 * s, y - 80 * s), 12)
        hw = np.array([(-7, 0), (7, 0)]) * s
        d = np.array([110, -170.0]); d /= np.hypot(*d); n = np.array([-d[1], d[0]])
        H = np.vstack([haft + n * 7 * s, (haft - n * 7 * s)[::-1]])
        sk.occ(H)
        sk.add(np.vstack([H, H[:1]]), w=3.0)
        sk.wash(H, UMBERW, 0.5)
        c = np.array([x + 26 * s, y - 58 * s])
        blade = np.vstack([c + n * 6 * s, c + n * 6 * s + d * 26 * s, c + n * 70 * s + d * 50 * s,
                           c + n * 84 * s + d * 2 * s, c + n * 70 * s - d * 46 * s, c + n * 6 * s - d * 24 * s])
        blade = smooth(*blade, *blade[:1])
        sk.occ(blade)
        sk.inkfill(blade, a=0.92)
        sk.add(blade, w=2.6)
    elif kind == 'sword':
        tip, hilt = np.array([x + 20 * s, y - 110 * s]), np.array([x - 16 * s, y + 70 * s])
        d = tip - hilt; L = np.hypot(*d); d /= L; n = np.array([-d[1], d[0]])
        bl = np.vstack([hilt + n * 13 * s, tip - d * 26 * s + n * 11 * s, tip, tip - d * 26 * s - n * 11 * s,
                        hilt - n * 13 * s])
        sk.occ(bl)
        sk.add(np.vstack([bl, bl[:1]]), w=3.0)
        sk.add(seg(hilt + d * 8 * s, tip - d * 30 * s), w=1.6, a=0.7)
        g = np.vstack([hilt + n * 44 * s + d * 4 * s, hilt + n * 44 * s - d * 10 * s, hilt - n * 44 * s - d * 10 * s,
                       hilt - n * 44 * s + d * 4 * s])
        sk.inkfill(g, a=0.95)
        grip = np.vstack([hilt - d * 10 * s + n * 8 * s, hilt - d * 58 * s + n * 7 * s, hilt - d * 58 * s - n * 7 * s,
                          hilt - d * 10 * s - n * 8 * s])
        sk.inkfill(grip, a=0.9)
        sk.inkfill(ellpoly(*(hilt - d * 68 * s), 13 * s, 13 * s, 16), a=0.95)
    elif kind == 'shield':
        # a round shield split down the middle by a jagged crack, the two halves pulled a little apart
        R = 96 * s
        jy = np.linspace(y - R, y + R, 11)
        jx = np.array([0, 6, -5, 8, -4, 5, -7, 4, -6, 5, 0], float) * s
        for side in (-1, 1):
            cx = x + side * 14 * s
            dyy = side * 6 * s
            if side == -1:
                rim = arc(cx, y + dyy, R, R, 90, 270, 32)                # bottom -> left -> top
                jag = np.stack([cx + jx, jy + dyy], 1)                  # top -> bottom
            else:
                rim = arc(cx, y + dyy, R, R, -90, 90, 32)               # top -> right -> bottom
                jag = np.stack([cx + jx, jy + dyy], 1)[::-1]            # bottom -> top
            Pp = np.vstack([rim, jag])
            sk.occ(Pp)
            sk.wash(Pp, UMBERW, 0.45)
            sk.add(np.vstack([Pp, Pp[:1]]), w=3.2)
            a0 = 90 if side == -1 else -90
            sk.add(arc(cx, y + dyy, R * 0.8, R * 0.8, a0 + 10, a0 + 170, 24), w=1.4, a=0.7)
            for j in range(3):
                aa = math.radians(a0 + 45 + 45 * j)
                sk.add(seg((cx + side * 24 * s * abs(math.cos(aa)), y + dyy + 24 * s * math.sin(aa)),
                           (cx + R * 0.78 * math.cos(aa), y + dyy + R * 0.78 * math.sin(aa))), w=1.1, a=0.5)
            boss = arc(cx + jx[5], y + dyy, 24 * s, 24 * s, a0, a0 + 180, 14)
            sk.inkfill(np.vstack([boss, boss[:1]]), a=0.85)
    elif kind == 'wolf':
        # the wolf rig's own head (snarling, jaws a little open), drawn as a stamp: its paper first, then the line
        F = B.wolf('snarl', jaw=0.55, detail=1)
        G = B.BFig()
        G.parts = [p for p in F.parts if p['g'] == 'head']
        hx, hy = F.anchors['head']
        B.put(sk, G, x - hx * 2.0 * s, y - hy * 2.0 * s + 10 * s, 2.0 * s, 1)


def ch3_star_items(stars, u, k, L):
    """stars as dots of bare paper cut through the sky's umber wash (occluders on layer L, above the wash): each goes
    out when k passes its threshold (the dot closes over a short moment); a faint halo of light round the big ones"""
    out = []
    for (x, y, r, th) in stars:
        a = max(0.0, min(1.0, (th - k) * 10.0))
        if a <= 0.02:
            continue
        tw = 0.9 + 0.1 * math.sin(u * 2.3 + x * 0.7)
        rr = r * (0.35 + 0.65 * a)
        out.append(('f', ellpoly(x, y, rr, rr, 10), a * tw, L))
        out.append(('w', ellpoly(x, y, r * 4, r * 4, 12), GLOW, (0.8 if r > 4 else 0.5) * a, L))
    return out


def ch3_far_world(sk, gfn, farm=880, sea=(1180, 1540), hall=1730, layer=6):
    """shot 081: the world far off on the horizon, a few strokes each: a turf-roofed farmstead (longhouse and byre), a
    reach of sea, a gabled hall. Drawn complete (they are there when the shot opens). Returns their centres."""
    L0 = sk.layer
    sk.on(layer).at(-50)
    out = []
    # the farmstead
    gy = gfn(farm) - 4
    for (cx, wd, hh) in ((farm, 120, 66), (farm + 190, 64, 44)):
        wy = gy - hh * 0.38                       # the top of the low wall under the turf roof
        wall = np.array([(cx - wd * 0.92, gy), (cx - wd * 0.92, wy), (cx + wd * 0.92, wy), (cx + wd * 0.92, gy)])
        sk.occ(wall)
        sk.wash(wall, STONE, 0.5)
        sk.add(np.vstack([wall, wall[:1]]), w=1.6, a=0.9)
        for xx in np.arange(cx - wd * 0.85, cx + wd * 0.85, 14):
            sk.add(seg((xx, gy - 3), (xx + 6, wy + 3)), w=0.8, a=0.45)
        roof = smooth((cx - wd, wy + 4), (cx - wd * 0.85, gy - hh * 0.85), (cx, gy - hh), (cx + wd * 0.85, gy - hh * 0.85),
                      (cx + wd, wy + 4))
        P = np.vstack([roof, roof[:1]])
        sk.occ(P)
        sk.wash(P, UMBERW, 0.6)
        sk.add(roof, w=2.0, a=0.95)
        sk.add(seg((cx - wd, wy + 4), (cx + wd, wy + 4)), w=1.4, a=0.85)
        sk.inkfill(_rect(cx - 7, gy - hh * 0.3, cx + 7, gy), a=0.85)
    # a bare tree by the house
    tx_ = farm - 175
    sk.add(smooth((tx_, gy), (tx_ + 2, gy - 50), (tx_ - 4, gy - 90)), w=2.2)
    for (a_, l_) in ((-0.8, 40), (0.7, 36), (-0.2, 30), (1.1, 26)):
        b0 = np.array([tx_ - 1, gy - 60 - 8 * abs(a_)])
        sk.add(seg(b0, b0 + l_ * np.array([math.sin(a_), -math.cos(a_)])), w=1.2, a=0.85)
    out.append((farm + 40, gy - 30))
    # the sea: a paler reach on the horizon with a few wave ticks
    xa, xb = sea
    gy = gfn((xa + xb) / 2) - 6
    band = np.array([(xa, gy - 26), (xb, gy - 30), (xb + 40, gy + 6), (xa - 40, gy + 6)])
    sk.occ(band)
    sk.wash(band, SEA, 0.55)
    sk.glow(band, a=0.25)
    sk.add(seg((xa - 30, gy - 26), (xb + 30, gy - 30)), w=2.0, a=0.95)
    rng = np.random.default_rng(81)
    for row, yo in enumerate((-17, -7)):
        for x in np.arange(xa + 10 + 20 * row, xb - 10, 52):
            y = gy + yo + rng.uniform(-2, 2)
            sk.add(smooth((x, y), (x + 11, y - 4), (x + 22, y)), w=1.2, a=0.75)
    out.append(((xa + xb) / 2, gy - 10))
    # the hall: a long gabled hall with crossed gable ends
    gy = gfn(hall) - 4
    body = np.array([(hall - 86, gy), (hall - 86, gy - 30), (hall + 86, gy - 30), (hall + 86, gy)])
    roof = np.array([(hall - 98, gy - 26), (hall - 64, gy - 74), (hall + 64, gy - 74), (hall + 98, gy - 26)])
    for P in (body, roof):
        sk.occ(P)
        sk.wash(P, UMBERW, 0.6 if P is roof else 0.45)
        sk.add(np.vstack([P, P[:1]]), w=2.0, a=0.95)
    for gx_ in (hall - 64, hall + 64):
        sk.add(seg((gx_ - 12, gy - 90), (gx_ + 12, gy - 60)), w=1.6, a=0.9)
        sk.add(seg((gx_ + 12, gy - 90), (gx_ - 12, gy - 60)), w=1.6, a=0.9)
    sk.add(seg((hall - 10, gy), (hall - 10, gy - 20)), w=1.4, a=0.8)
    out.append((hall, gy - 40))
    sk.on(L0)
    return out


def ch3_umber_sky(sk, x0, x1, y0, y1, a=0.85):
    """a deep umber wash over the sky (the night as paint, so that stars can be cut through it as dots of paper)"""
    sk.wash(_rect(x0, y0, x1, y1), DARK, a, dur=0.1)


def ch3_soundwaves(cx, cy, u, t0, period=0.55, n=7, r0=60, speed=520, L=60, ang=(-75, 75), a=0.8, reach=2600.0):
    """widening ink arcs from a horn's bell at (cx, cy), opening toward +x between angles ang (degrees); each fades
    out as its radius nears reach"""
    out = []
    if u < t0:
        return out
    for j in range(n):
        tj = t0 + j * period
        if u < tj:
            continue
        r = r0 + (u - tj) * speed
        f = max(0.0, 1.0 - r / reach)
        if f <= 0.02:
            continue
        P = arc(cx, cy, r, r * 0.92, ang[0], ang[1], 60)
        out.append(('s', P, 3.2 * (0.5 + 0.5 * f), a * f, L))
        out.append(('s', arc(cx, cy, r - 10, (r - 10) * 0.92, ang[0] + 6, ang[1] - 6, 50), 1.3, 0.5 * a * f, L))
    return out


# =================================================================== the shots
def shots(TM):
    w, we, ps, pe = TM.w, TM.we, TM.ps, TM.pe

    def cut(k, phrase):
        """a cut 0.25 s before the first word of a sentence or clause"""
        return w(k, phrase) - 0.25

    out = [cards.chapter_shot(TM.card_start(29), None, 'III', 'The Wolf Age')]

    # ------------------------------------------------------------------ p29
    # 057 The end begins with weather: the farmstead in the great winter, snow driving in from all four edges, a pale
    # sun with no ochre in it; a slow push through the snow to the buried door.
    def d_winter(S):
        sk = S.sk
        an = sets.set_farm(sk, 'winter', t0=-2.9, dur=5.2, layer=0)        # over half inked at the cut (fix round 1)
        dx, dy = an['door']
        snow = an['dyn']['snow']
        S.dyn = lambda u: snow(u, k=min(1.0, 0.25 + u / 3.0), edges=True)
        S.cam = drift(1.0, (960, 540), 1.32, (dx + 40, dy - 110), S.dur)
        S.night = 0.05
    out.append(ch3_shot(TM.card_end(29), d_winter, '057 the farm in the great winter', 331, drained=None))

    # 058 Three winters together with no summer between them (the snow strokes), after three years of war (the war
    # strokes, inked at their words on the left: they come first in time).
    def d_tally(S):
        sk = S.sk
        sk.on(10)
        t_snow = S.t(w(29, 'three winters together'))
        t_war = S.t(w(29, 'three years of war'))
        ch3_tally(sk, -0.7, max(0.9, t_snow + 0.1), t_war - 0.35)    # the band half run at the cut
        S.cam = drift(1.0, (960, 540), 1.07, (990, 545), S.dur)
        S.night = 0.0
    out.append(ch3_shot(cut(29, 'three winters together'), d_tally, '058 tally: three winters and three', 332,
                        drained=None))

    # 059 ... in which no one spares kin: two men of one household, drawn alike, face each other with axes across
    # the threshold; the Seeress's line 'Brothers shall fight and fell each other' as a strip when it is spoken.
    def d_brothers(S):
        sk = S.sk
        an = sets.set_farm(sk, 'yard', t0=-2.9, dur=3.6, layer=0)          # the doorway mostly there at the cut
        (lx, ly), (rx, ry) = an['left'], an['right']
        dx, gy = an['door']
        t_fig = 0.7
        A = ch3_build(cast.crowd('farmer', 'axe', variant=2), dx - 300, ly, 1.75, 1, 20, t0=t_fig, dur=1.6, seed=3)
        Bm = ch3_build(cast.crowd('farmer', 'axe', variant=2), dx + 300, ry, 1.75, -1, 30, t0=t_fig + 0.5, dur=1.6, seed=4)
        sk.items += A + Bm
        t_q = S.t(w(30, 'brothers shall fight'))
        q = Sketch(5)
        q.on(80)
        cards.quote_strip(q, cards.QUOTES['060'][1], 'Voluspa 45, tr. Bellows', t0=t_q - 0.1, dur=1.8)
        Q = q.items
        snow = an['dyn']['snow']
        S.dyn = lambda u: snow(u, k=0.5, edges=False) + ch3_fix(at_time(Q, u), ch3_cam(S, u))
        S.cam = drift(1.12, (dx - 140, ly - 300), 1.18, (dx + 140, ly - 290), S.dur)
        S.night = 0.08
    out.append(ch3_shot(cut(29, 'in which no one'), d_brothers, '059 brothers with axes at the threshold', 333,
                        drained=None))

    # ------------------------------------------------------------------ p30
    # 061 Axe-time, sword-time, shields are sundered, wind-time, wolf-time: four emblems struck onto the snow as they
    # are named, wind lines across them, a crack runs across the field at 'ere the world falls'. The lines as a strip
    # held fixed at the top of the screen while the camera moves emblem to emblem.
    def d_emblems(S):
        sk = S.sk
        an = sets.set_farm(sk, 'winter', pre=True, layer=0)
        # fix round 1: the pale sun disc sat half cut by the top edge behind the strip: this shot leaves it out
        ch3_drop_near(sk, *an['items'], 0.76 * 1920, 190, 80, layers=(0,))
        names = (('axe', 'axe-time'), ('sword', 'sword-time'), ('shield', 'shields are sundered'), ('wolf', 'wolf-time'))
        sx = an['weepers'][0][0]
        xs = (300, 690, 1080 if abs(sx - 1080) > 170 else sx - 220, 1600)
        y0 = 868
        sk.on(12)
        for (kind, ph), x in zip(names, xs):
            sk.at(S.t(w(30, ph)) + 0.05)
            i0 = len(sk.items)
            ch3_emblem(sk, kind, x, y0, s=1.25)
            sk.squeeze(i0, S.t(w(30, ph)) + 0.05, S.t(w(30, ph)) + 0.6)
        t_wind = S.t(w(30, 'wind-time'))
        t_fall = S.t(w(30, 'ere the world falls'))
        # the strip, laid out on the screen and kept there
        q = Sketch(5)
        q.on(80)
        cards.quote_strip(q, cards.QUOTES['061'][1], 'Voluspa 45, tr. Bellows', t0=S.t(w(30, 'axe-time')) - 0.1, dur=1.6,
                          y=300)      # two lines: the band's top clear of the title-safe edge
        Q = q.items
        # the second line arrives with 'wind-time'
        for i, it in enumerate(Q):
            if it[0] == 't' and it[1]['txt'].startswith('Wind'):
                Q[i] = it[:-2] + (t_wind - 0.05, it[-1])
        snow = an['dyn']['snow']
        crack = an['dyn']['crack']
        rng = np.random.default_rng(3)
        winds = [(rng.uniform(200, 1700), rng.uniform(760, 1000), rng.uniform(300, 700), rng.uniform(0, 1)) for _ in range(14)]

        def dyn(u):
            its = snow(u, k=0.6, edges=False)
            if u > t_wind:
                kk = min(1.0, (u - t_wind) / 0.8)
                for (x, y, Lw, ph) in winds:
                    xx = x + ((u * 900 + ph * 2000) % 2400) - 1200
                    P = np.array([(xx + t, y + 10 * math.sin(t / 90.0 + ph * 6)) for t in np.linspace(0, Lw, 16)])
                    its.append(('s', P, 1.6, 0.55 * kk, 40))
            if u > t_fall:
                its += crack(u, k=min(1.0, (u - t_fall) / 1.4))
            its += ch3_fix(at_time(Q, u), ch3_cam(S, u))
            return its
        S.dyn = dyn
        S.cam = lambda u: env(u, [(0, (1.12, 860, 620)), (S.t(w(30, 'wolf-time')) - 0.3, (1.12, 1010, 620)),
                                  (S.dur, (1.16, 1080, 625))])
        S.night = 0.08
    out.append(ch3_shot(cut(30, 'and then'), d_emblems, '061 axe-time, wolf-time: emblems on the snow', 334,
                        drained=None))
    # ------------------------------------------------------------------ p31
    SKY_W = 2600

    def wolf_items(u, x, y, s, f=1, jaw=0.5, speed=2.2, layer=40, ang=0.0, ph0=0.0):
        F = B.wolf('gallop', (ph0 + u * speed) % 1.0, jaw=jaw, detail=0, ground=False)
        return B.items(B.silhouette(F), x, y, s, f, layer, ang), F

    # 062 Then the sky fails: the sun, a woman driving a bright disc across an ochre sky; behind her a running wolf in
    # silhouette, gaining. The camera runs with the chase.
    def d_chase(S):
        sk = S.sk
        sets.set_sky(sk, 'chase', pre=True, x0=0, width=SKY_W, layer=0)
        D = S.dur
        camx = lambda u: 1000 + 75 * u
        S.cam = lambda u: (1.14, camx(u), 470)
        disc_y = lambda u: 330 + 12 * math.sin(u * 0.9)
        Wm = cast.woman('drive', as_='sun')
        rx, ry = Wm.anchors['reins']

        def dyn(u):
            cx = camx(u)
            xd, yd = cx + 380, disc_y(u)
            q = Sketch(9)
            q.on(30)
            q.at(-10)
            d = B.sun_disc(q, xd, yd, 78, drain=0.0)
            q.items = [it[:-2] + (0.0, 0.7) for it in q.items]
            fx, fy = xd - 78 - 70 - rx * 0.78, yd + 120 + 3 * math.sin(u * 3.1)
            its = at_time(q.items, u)
            its += ch3_show(ch3_build(Wm, fx, fy, 0.78, 1, 20, t0=0.0, dur=0.9), u)
            hx, hy = fx + rx * 0.78, fy + ry * 0.78
            gx, gy = d['grip']
            if u > 0.6:
                its.append(('s', smooth((hx, hy), ((hx + gx) / 2, (hy + gy) / 2 + 8), (gx, gy)), 1.4, 0.9, 26))
            # the wolf: in from the left, gaining
            k = ss(min(1.0, u / (D * 0.95)))
            xw = cx - 1250 + 1090 * k
            its += wolf_items(u, xw, 560 + 10 * math.sin(u * 6.0), 1.45, jaw=0.45, layer=50)[0]
            return its
        S.dyn = dyn
        S.night = 0.0
    out.append(ch3_shot(ps(31) - 0.25, d_chase, '062 the wolf hunts the sun', 341, drained=None))

    # 063 ... catches her at last and swallows her: close on the jaws; the jaws close on the disc, the disc goes into the
    # dark of the head, and THE OCHRE DRAINS: the warm washes of the sky shrink into the wolf's mouth while the umber
    # comes up over the paper. A second wolf leaps for the pale moon and takes it.
    def d_swallow(S):
        sk = S.sk
        an = sets.set_sky(sk, 'chase', pre=True, x0=0, width=SKY_W, layer=0)
        washes = [it for it in sk.items if it[0] == 'w']
        sk.items = [it for it in sk.items if it[0] != 'w']
        t_c = S.t(w(31, 'catches her'))
        t_sw = S.t(w(31, 'swallows her'))
        t_moon = S.t(w(31, 'a second wolf'))
        t_take = S.t(w(31, 'takes the moon'))
        drain = lambda u: ss((u - (t_c + 0.35)) / max(0.8, (t_sw + 1.7) - (t_c + 0.35)))
        camx = lambda u: 1300 + 60 * u
        S.cam = lambda u: (1.0, camx(u), 540)
        ws = 3.0
        jaw = lambda u: env(u, [(0, 0.95), (t_c + 0.05, 0.95), (t_c + 0.55, 0.42), (t_sw, 0.42), (t_sw + 0.5, 0.0)])
        lunge = lambda u: env(u, [(0, 0.0), (t_c + 0.05, 0.0), (t_c + 0.55, 70.0), (t_sw + 0.6, 90.0),
                                  (t_sw + 1.1, 90.0), (t_sw + 2.6, 1500.0)])
        Fm = B.wolf('gallop', 0.0, jaw=0.95, detail=0, ground=False)
        uj = np.array(Fm.anchors['upper_jaw_tip']); lj = np.array(Fm.anchors['jaw_tip'])
        hj = np.array(Fm.anchors['jaw_hinge'])
        mouth0 = (uj + lj) / 2 * 0.65 + hj * 0.35
        moonx = lambda u: camx(u) - 720
        moon = (camx(0) - 720, 250)
        mw_s = 1.6

        Fm2 = B.wolf('gallop', 0.35, jaw=0.9, detail=0, ground=False)
        m2 = (np.array(Fm2.anchors['upper_jaw_tip']) + np.array(Fm2.anchors['jaw_tip'])) / 2

        def mw_path(u):
            # the moon-wolf's leap: up from below the frame at the lower left; its mouth meets the moon at 'takes'
            k = (u - (t_moon - 0.2)) / max(0.6, (t_take + 0.15) - (t_moon - 0.2))
            ang = -0.6 + 0.45 * min(k, 1.3)
            mx, my = moonx(u), moon[1]
            off = rot(m2[None] * mw_s, (0, 0), ang)[0]
            ex, ey = mx - off[0], my - off[1]                  # the feet when the mouth is at the moon
            x = ex - 620 * (1 - k)
            y = ey + 700 * (1 - k) - 260 * (1 - k) * k * 2
            return x, y, ang, k

        def dyn(u):
            k = drain(u)
            cx = camx(u)
            its = []
            # the sky's washes go over to their drained colours, while the warm colour gathers in rings that close in
            # on the wolf's mouth and go down it
            wx = cx - 60 + lunge(u)
            wy = 760
            J = np.array([wx, wy]) + mouth0 * ws
            for it in washes:
                P, col, a, L = it[1], it[2], it[3], it[4]
                if k < 0.999:
                    its.append(('w', P, col, a * (1 - k), L))
                if k > 0.001:
                    its.append(('w', P, ch3_drain_col(col, 1.0), a * k, L))
            if k < 0.999:
                its.append(('w', _rect(cx - 1400, -300, cx + 1400, 1400), OCHRE, 0.16 * (1 - k), 1))
            if 0.0 < k < 0.995:
                gather = math.sin(math.pi * k) ** 0.8
                R0 = 2600 * (1 - k) ** 1.7 + 20
                for j in range(7):
                    rr = R0 * (1 - j * 0.13)
                    col = (206, 164 - 3 * j, 92 - 2 * j)
                    its.append(('w', ellpoly(J[0], J[1], rr * 1.15, rr * 0.8, 40), col, 0.075 * gather, 3))
            # the sun: ahead of the jaws, then taken in
            q = Sketch(9)
            q.on(30)
            q.at(-10)
            sw = ss((u - t_sw) / 0.6)
            Fw = B.wolf('gallop', (u * 2.0) % 1.0, jaw=jaw(u), detail=0, ground=False)
            mouth = np.array([wx, wy]) + ((np.array(Fw.anchors['upper_jaw_tip']) + np.array(Fw.anchors['jaw_tip'])) / 2) * ws
            hinge = np.array([wx, wy]) + np.array(Fw.anchors['jaw_hinge']) * ws
            dpos = mouth + np.array([70 - 30 * ss((u - t_c) / 0.5), 0]) * (1 - sw) + (hinge - mouth) * 0.55 * sw
            if sw < 0.999:
                B.sun_disc(q, dpos[0], dpos[1], 74 * (1 - 0.45 * sw), drain=k)
                its += at_time(q.items, 1e9)
            its += B.items(B.silhouette(Fw), wx, wy, ws, 1, 50)
            # the moon, and the second wolf that takes it
            mk = ss((u - t_take - 0.1) / 0.45)
            if mk < 0.999:
                q2 = Sketch(11)
                q2.on(20)
                q2.at(-10)
                B.moon_disc(q2, moonx(u) + 30 * mk, moon[1] - 10 * mk, 60 * (1 - 0.5 * mk), glow=True)
                its += at_time(q2.items, 1e9)
            if u > t_moon - 0.25:
                x, y, ang, kk = mw_path(u)
                if kk < 1.6:
                    jm = env(u, [(0, 0.9), (t_take - 0.1, 0.9), (t_take + 0.3, 0.05)])
                    F2 = B.wolf('gallop', 0.35, jaw=jm, detail=0, ground=False)
                    its += B.items(B.silhouette(F2), x, y, mw_s, 1, 60, ang)
            return its
        S.dyn = dyn
        S.night = lambda u: 0.72 * drain(u)
    out.append(ch3_shot(cut(31, 'catches her'), d_swallow, '063 the jaws close on the sun: the ochre drains', 342,
                        drained=None))

    # 064 ... and the stars go out: (fix round 1: a drawn landscape, not an empty sky) the winter farm again, now at
    # night under an umber sky full of stars; as the words come the stars wink out one after another (each flares a
    # little, then closes to nothing), until only the dark farm is left.
    def d_stars(S):
        sk = S.sk
        an = sets.set_farm(sk, 'winter', pre=True, layer=0)
        ch3_drop_near(sk, *an['items'], 0.76 * 1920, 190, 80, layers=(0,))
        sk.on(1)
        sk.at(-5)
        ch3_umber_sky(sk, -300, 2220, -300, 455, a=0.5)
        sk.wash(_rect(-300, 440, 2220, 520), DARK, 0.25, dur=0.1)
        sk.wash(_rect(-300, 500, 2220, 1400), DARK, 0.22, dur=0.1)
        rng = np.random.default_rng(64)
        t_out = S.t(w(31, 'stars go out'))
        n = 64
        stars = []
        for q in range(n):
            x, y = rng.uniform(40, 1880), rng.uniform(-60, 400)
            if y > 300 and (380 < x < 1380):
                y -= 200               # not behind the roofs
            stars.append((x, y, rng.uniform(4.0, 8.5), rng.uniform(0.0, 1.0)))
        span = max(1.6, S.dur - t_out - 0.6)
        kf = lambda u: (u - t_out + 0.15) / span

        def dyn(u):
            k = kf(u)
            out = []
            for (x, y, r, th) in stars:
                d = (th - k) * 6.0            # > 1: lit; 1 .. 0: flares then closes; < 0: gone
                if d <= 0:
                    continue
                tw = 0.88 + 0.12 * math.sin(u * 2.7 + x * 0.37)
                if d >= 1:
                    rr, a = r, tw
                else:
                    rr, a = r * (1.0 + 0.6 * math.sin(math.pi * min(1.0, (1 - d) * 1.6))) * (d ** 0.5), d
                out.append(('f', ellpoly(x, y, rr, rr, 10), a, 2))
                out.append(('w', ellpoly(x, y, rr * 3.2, rr * 3.2, 14), GLOW, 0.9 * a, 2))

            return out
        S.dyn = dyn
        S.cam = drift(1.0, (960, 470), 1.05, (960, 430), S.dur)
        S.night = 0.55
    out.append(ch3_shot(cut(31, 'and the stars go out'), d_stars, '064 the stars go out', 343))
    # ------------------------------------------------------------------ p32
    # 065 The sources do not agree on the animal: the versions table, each row inked as its source is named.
    def d_versions_sun(S):
        sk = S.sk
        sk.on(10)
        i0 = len(sk.items)
        r = cards.versions_table(sk, 'wolf_sun', t0=-0.6, dur=3.0)
        rows = r['rows']
        t1 = S.t(w(32, 'one poem says'))
        t2 = S.t(w(32, 'the Seeress says only'))

        def fn(x, y):
            for k, (ya, yb, _) in enumerate(rows):
                if ya + 2 <= y < yb + 2:
                    return k
            if y >= rows[-1][1] + 2:
                return 'foot'
            return None
        fn.times = {0: t1 - 0.1, 1: t2 - 0.1, 'foot': t2 + 1.6}
        ch3_retime(sk, i0, fn)
        S.cam = drift(1.0, (960, 540), 1.025, (960, 540), S.dur)     # fix round 1: the band stays inside the frame
        S.night = NIGHT_CARD
    out.append(ch3_shot(ps(32) - 0.25, d_versions_sun, '065 versions: who takes the sun', 351))

    # 066 ... one of Fenrir's brood, born to a giantess in the Iron Wood: the carved stone of the old giantess among
    # bare trunks with the cubs at her knees; a slow push in on the cubs; the line from Voluspa 40 above.
    def d_ironwood(S):
        sk = S.sk
        sk.on(10)
        an = stone.iron_wood(sk, 960, 430, s=1.0, t0=-1.3, dur=2.4)     # the panel half cut at the cut
        cx = sum(c[0] for c in an['cubs']) / 3
        cy = an['cubs'][0][1]
        q = Sketch(5)
        q.on(80)
        cards.quote_strip(q, cards.QUOTES['066'][1], cards.QUOTES['066'][2], t0=0.5, dur=1.4, y=955, lift=0.5)
        Q = q.items
        S.dyn = lambda u: ch3_fix(at_time(Q, u), ch3_cam(S, u))
        S.cam = drift(1.0, (960, 500), 1.12, (cx - 120, 480), S.dur)
        S.night = 0.42
    out.append(ch3_shot(cut(32, 'born to a giantess'), d_ironwood, '066 the Iron Wood, carved stone', 352))

    # ------------------------------------------------------------------ p33
    # 067 Garm, the hound at the mouth of the underworld, howls: the hound on its rock at the cave mouth, chained to an
    # iron ring; it throws its head back at 'howls' and the howl goes out in widening arcs. The chain is drawn link by
    # link, one link open; the camera pushes in from the hound to the open link.
    def d_garm(S):
        sk = S.sk
        an = sets.set_helroad(sk, 'cave', t0=-1.6, dur=2.6, layer=0)       # the cave mouth mostly there at the cut
        hx, hy = an['hound']
        t_howl = S.t(w(33, 'howls'))
        hs = 1.55
        Fa = B.wolf('stand', kind='garm', head=-0.1)
        Fb = B.wolf('howl_stand', kind='garm', jaw=0.5)
        A = ch3_build(Fa, hx - 60, hy, hs, 1, 20, t0=0.3, dur=1.4, rig='beasts')
        Bh = ch3_build(Fb, hx - 60, hy, hs, 1, 20, rig='beasts')
        col = B.anchor(Fa, 'collar', hx - 60, hy, hs, 1)
        colb = B.anchor(Fb, 'collar', hx - 60, hy, hs, 1)
        ring = an['ring']
        mouth = B.anchor(Fb, 'nose', hx - 60, hy, hs, 1)
        t_ch = 1.9
        ca = Sketch(6); ca.on(32); ca.at(t_ch)
        links = B.chain(ca, col, ring, link=20, sag=0.18, open_at=5, col=IRON)
        cb = Sketch(6); cb.on(32); cb.at(-10)
        B.chain(cb, colb, ring, link=20, sag=0.18, open_at=5, col=IRON)
        ol = links[5]
        # fix round 1: the label was crossed by the cliff line: it now sits on its own paper tab, fixed on the screen
        # in the open dark at the upper left, whole for the whole push-in
        Lb = ch3_screen_label('Garm', 300, 170, 0.5, size=48)

        def dyn(u):
            if u < t_howl:
                its = at_time(A, u) + at_time(ca.items, u)
            else:
                its = at_time(Bh, u) + at_time(cb.items, u)
            its += ch3_fix(at_time(Lb, u), ch3_cam(S, u))
            its += ch3_soundwaves(mouth[0] + 10, mouth[1] - 10, u, t_howl + 0.2, period=0.6, n=5, r0=40, speed=380,
                                  L=40, ang=(-150, -20), a=0.55)
            return its
        S.dyn = dyn
        t_ring = S.t(w(33, 'and the Seeress repeats'))
        S.cam = lambda u: env(u, [(0, (1.0, 960, 540)), (t_howl + 1.0, (1.12, hx + 40, hy - 160)),
                                  (t_ring + 0.4, (1.12, hx + 40, hy - 150)), (S.dur, (1.7, ol[0], ol[1] - 30))])
        S.night = 0.62
    out.append(ch3_shot(ps(33) - 0.25, d_garm, '067 Garm howls; one link open', 361))

    # 068 ... the fetters will burst, and the wolf run free: the refrain strip over the dark of the cave, lettered once,
    # then (fix round 1: it was cut at both ends by a slide along the strip) its echoes rise above it, fainter and
    # smaller each time, like a bell dying away: every line whole inside the frame, the camera only leaning in.
    def d_refrain(S):
        sk = S.sk
        an = sets.set_helroad(sk, 'cave', pre=True, x0=-200, width=2400, layer=0)
        line, ref = cards.QUOTES['068'][1][0], 'Voluspa 44, 49, 58 (refrain), tr. Bellows'
        y = 610
        sk.on(80)
        cards.refrain_strip(sk, line, ref, t0=-0.3, dur=3.2, lift=0.7, ghosts=0, y=y)
        t_free = S.t(w(33, 'and the wolf run free'))
        txt = '“' + line + '”'
        for k, (dy, size, a) in enumerate(((-160, 60, 0.45), (-262, 52, 0.24))):
            tk = t_free + 0.9 + 0.7 * k
            wd = cards.tw(txt, size, 'serif_i')
            sk.on(78).at(tk)
            # a soft lens of paper under each echo (the cave's lines never run through the lettering)
            rr_ = size * 0.72
            cy_ = y + dy - size * 0.08
            hx_ = wd / 2 + 40
            lens = np.vstack([arc(960 + hx_, cy_, rr_, rr_, -90, 90, 14), arc(960 - hx_, cy_, rr_, rr_, 90, 270, 14)])
            sk.items.append(('f', lens, 0.9, 78, tk, 0.4))
            sk.glow(lens, a=0.5 * a / 0.45, dur=0.5)
            sk.on(80)
            cards._text(sk, txt, 960, y + dy, size=size, font='serif_i', a=a, dur=0.5)
        S.cam = drift(1.0, (960, 540), 1.03, (960, 525), S.dur)
        S.night = 0.62
    out.append(ch3_shot(cut(33, 'the fetters will burst'), d_refrain, '068 refrain: the fetters will burst', 362))

    # ------------------------------------------------------------------ p34
    # 069 The wolf is Fenrir, Loki's son: the family tree; at 'whom the gods bound' a short fettered chain is drawn
    # under FENRIR.
    def d_tree(S):
        sk = S.sk
        sk.on(10)
        r = cards.family_tree(sk, 'loki', t0=-0.6, dur=2.4)
        fx, fy = r['pos']['fenrir']
        sk.on(14)
        sk.at(S.t(w(34, 'whom the gods bound')))
        i0 = len(sk.items)
        B.chain(sk, (fx - 110, fy + 110), (fx + 110, fy + 110), link=16, sag=0.12, col=IRON)
        sk.squeeze(i0, S.t(w(34, 'whom the gods bound')), S.t(w(34, 'whom the gods bound')) + 0.9)
        S.cam = drift(1.0, (960, 540), 1.025, (940, 545), S.dur)     # fix round 1: no push past the card
        S.night = NIGHT_CARD
    out.append(ch3_shot(ps(34) - 0.25, d_tree, "069 Loki's children", 371))

    # 071 ... at the cost of the god Tyr's right hand: a pale memory in lighter line: Tyr on the assembly field, his
    # right arm ending at the wrist.
    def d_tyr(S):
        sk = S.sk
        an = sets.set_field(sk, 'ring', pre=True, pale=True, layer=0)
        gx = 1010
        Ft = cast.young_god('speak', as_='tyr')
        gy = an['ground'](gx)
        its = ch3_build(Ft, gx, gy, 1.6, 1, 20, t0=0.05, dur=0.9)
        hx, hy = cast.anchor(Ft, 'hand_n', gx, gy, 1.6, 1)
        sk.items += ch3_pale(its, 0.62)
        # fix round 1: the label on its own tab, fixed on the screen (the push-in used to carry it toward the edge)
        Lb = ch3_screen_label('Tyr', 330, 190, 0.5, size=46, sub="his right hand", lift=0.5)
        S.dyn = lambda u: ch3_fix(at_time(Lb, u), ch3_cam(S, u))
        S.cam = drift(1.3, (gx + 60, gy - 260), 1.7, ((gx + hx) / 2 + 20, hy - 40), S.dur)
        S.night = 0.42
    out.append(ch3_shot(cut(34, 'at the cost of'), d_tyr, "071 Tyr's hand (memory)", 372))

    # 070 ... he comes with his lower jaw scraping the earth and his upper jaw against the sky: Fenrir's head too big
    # for the frame on the far edge of the plain, the lower jaw ploughing a furrow, the upper jaw out of the top; the
    # snapped fetter on the foreleg. The camera tilts up from the jaw on the earth to the jaw in the sky.
    def d_fenrir(S):
        sk = S.sk
        an = sets.set_vigrid(sk, 'empty', t0=-1.0, dur=1.6, layer=0)
        gy = 900
        t_up = S.t(w(34, 'his upper jaw'))
        sk.on(40)
        sk.at(0.0)
        i0 = len(sk.items)
        B.fenrir_jaws(sk, 420, gy, f=-1, jaw=0.9)
        sk.squeeze(i0, -1.0, 1.6)            # the head already half inked at the cut (no bare paper cut-out)
        sk.items[i0:] = [it[:-2] + (-1.0, 0.05) if it[0] == 'f' else it for it in sk.items[i0:]]
        S.cam = lambda u: env(u, [(0, (1.15, 760, 600)), (t_up - 0.4, (1.15, 800, 600)), (t_up + 1.4, (1.15, 900, 470)),
                                  (S.dur, (1.15, 920, 470))])
        S.night = 0.42
    out.append(ch3_shot(cut(34, 'and he comes'), d_fenrir, '070 Fenrir: jaws from earth to sky', 373))

    # ------------------------------------------------------------------ p35
    # 072 Beside him the Midgard Serpent ... leaves the ocean where it has lain around all lands: the horizon bulges and a
    # coil rises, then others far off, implying a body round the whole world; a long slow pan from coil to coil.
    def d_coils(S):
        sk = S.sk
        SW = 3000
        an = sets.set_sea(sk, 'empty', pre=True, x0=0, width=SW, layer=0)
        hy = an['horizon']
        t_leave = S.t(w(35, 'leaves the ocean'))
        t_all = S.t(w(35, 'around all lands'))
        sk.on(60)
        lab = Sketch(5)
        lab.on(80)
        ch3_label(lab, 'Jormungand', 130, 930, size=44, t0=S.t(w(35, 'the Midgard Serpent')), sub='the Midgard Serpent',
                  anchor='lm', lift=0.5)
        Lb = lab.items

        def dyn(u):
            k1 = ss((u - 0.2) / max(1.0, t_leave - 0.2 + 1.0))
            k2 = ss((u - S.t(w(35, 'where it has lain')) + 0.3) / 2.0)
            q = Sketch(4)
            q.on(30)
            q.at(-10)
            its = []
            if k1 > 0.01:
                B.serpent_coils(q, 500, 1500, hy, n=2, height=170 * k1, thick=58, phase=0.05 * u, far=0.0, seed=4)
            if k2 > 0.01:
                B.serpent_coils(q, 1900, 2900, hy, n=3, height=90 * k2, thick=34, phase=0.04 * u + 0.3, far=0.8, seed=7)
            its += at_time(q.items, 1e9)
            its += ch3_fix(at_time(Lb, u), ch3_cam(S, u))
            return its
        S.dyn = dyn
        S.cam = lambda u: (1.1, 900 + (SW - 1800) * ss(u / S.dur), hy - 80)
        S.night = 0.5
    out.append(ch3_shot(ps(35) - 0.25, d_coils, "072 the Serpent's coils on the horizon", 381))

    # 073 ... and the sea follows it up over the shore as it comes, breathing poison across sky and water: the flood
    # runs up over the farm fields; the serpent's head rises at the right, mouth open, breathing dark stippled vapour.
    def d_flood(S):
        sk = S.sk
        an = sets.set_farm(sk, 'flooded', pre=True, layer=0)
        flood = [i for i, it in enumerate(sk.items) if it[-3] == 5 or (it[0] == 's' and it[-3] == 5)]
        fl_items = [sk.items[i] for i in range(len(sk.items)) if sk.items[i][-3] == 5]
        sk.items = [it for it in sk.items if it[-3] != 5]
        t_sea = S.t(w(35, 'and the sea follows'))
        t_br = S.t(w(35, 'breathing poison'))
        sxp, syp = an['serpent']
        rise = lambda u: ss((u - 0.3) / 3.2)
        hrise = lambda u: ss((u - t_br + 1.6) / 1.8)

        def dyn(u):
            d = (1 - rise(u)) * 460
            its = [(it[0], np.asarray(it[1]) + (0, d)) + tuple(it[2:]) for it in at_time(fl_items, 1e9)]
            hk = hrise(u)
            if hk > 0.01:
                q = Sketch(8)
                q.on(40)
                q.at(-10)
                B.serpent_head(q, sxp - 60, 712 + 8 * math.sin(u * 1.3) + 300 * (1 - hk), s=1.25, f=-1,
                               mouth=0.42, vapour=u > t_br - 1.0, u=max(0.0, u - t_br + 1.0), water=True)
                its += at_time(q.items, 1e9)
            return its
        S.dyn = dyn
        S.cam = lambda u: env(u, [(0, (1.15, 900, 720)), (t_br - 1.4, (1.15, 1000, 700)), (t_br + 0.8, (1.12, 1140, 500)),
                                  (S.dur, (1.14, 1150, 480))])
        S.night = 0.5
    out.append(ch3_shot(cut(35, 'and the sea follows'), d_flood, '073 the flood and the serpent\'s breath', 382))
    # ------------------------------------------------------------------ p36
    # 074 On that flood a ship floats free, called Naglfar, built from the nails of dead men: the funeral beach, dark
    # and awash; the ship lifts and drifts free on it; a push in until its strakes read as rows of nail parings.
    def d_naglfar(S):
        sk = S.sk
        an = sets.set_shore(sk, 'awash', pre=True, layer=0)
        sx, sy = an['ship']
        Fs = B.longship('side', 'naglfar', steering=False)
        t_name = S.t(w(36, 'called Nagulfar'))
        t_nails = S.t(w(36, 'built from the nails'))
        sk.on(70)
        lab = Sketch(5)
        lab.on(80)
        ch3_label(lab, 'Naglfar', 1500, 150, size=50, t0=t_name, lift=0.55)
        Lb = lab.items
        ship_in = ch3_build(Fs, sx, sy, 1.35, 1, 30, t0=0.0, dur=1.2, rig='beasts')
        bob = lambda u: (sx + 60 * ss(u / 6.0), sy - 26 * ss(u / 2.5) + 5 * math.sin(u * 1.4), 0.018 * math.sin(u * 1.1))

        def dyn(u):
            x, y, a = bob(u)
            if u < 1.25:
                its = [(it[0], np.asarray(it[1]) + (x - sx, y - sy)) + tuple(it[2:]) for it in at_time(ship_in, u)]
            else:
                its = B.items(Fs, x, y, 1.35, 1, 30, a)
            its += an['dyn']['sea'](u)
            its += ch3_fix(at_time(Lb, u), ch3_cam(S, u))
            return its
        S.dyn = dyn
        S.cam = lambda u: env(u, [(0, (1.0, 960, 560)), (t_nails - 0.2, (1.08, sx + 20, sy - 60)),
                                  (S.dur, (2.4, sx + 120, sy - 75))])
        S.night = 0.62
    out.append(ch3_shot(ps(36) - 0.25, d_naglfar, '074 Naglfar floats free', 391))

    # 075 ... and Snorri pauses to advise that no one should be buried with nails untrimmed: the desk, top-down; a hand
    # with a small knife over a few crescent parings; at 'untrimmed' it trims one more and the paring drops.
    def d_parings(S):
        sk = S.sk
        sk.on(0)
        sk.at(0.0)
        pts = sets.set_desk_parings(sk, 1150, 690, n=6, s=2.2)
        sk.squeeze(0, -0.6, 0.2)
        t_trim = S.t(w(36, 'untrimmed'))
        hand_l = Sketch(3)
        hand_l.on(20)
        hand_l.at(-0.4)
        cast.big_hand_norse(hand_l, 760, 560, s=0.95, pose='open', ang=-0.25, f=1, flip=-1)
        hand_l.squeeze(0, -0.4, 0.5)
        tip = np.array([1085.0, 470.0])

        def knife_hand(u):
            q = Sketch(4)
            q.on(30)
            q.at(-10)
            k = env(u, [(0, 0.0), (t_trim - 0.5, 0.0), (t_trim, 1.0), (t_trim + 0.35, 0.0)])
            cast.big_hand_norse(q, 1400 - 40 * k, 300 + 30 * k, s=0.95, pose='grasp', ang=2.25, f=1, holding='knife')
            return at_time(q.items, 1e9)
        Kin = Sketch(4); Kin.on(30); Kin.at(0.1)
        cast.big_hand_norse(Kin, 1400, 300, s=0.95, pose='grasp', ang=2.25, f=1, holding='knife')
        Kin.squeeze(0, 0.1, 1.0)
        new = Sketch(6); new.on(15); new.at(-10)
        B.nail_parings(new, 0, 0, n=1, s=2.2, spread=0.0, seed=9)
        NP = at_time(new.items, 1e9)
        q = Sketch(5)
        q.on(80)
        cards.caption(q, 'Naglfar: Voluspa 50  ·  the nails: Snorri, Gylfaginning 51', t0=0.6, size=38)
        Cq = q.items

        def dyn(u):
            its = at_time(hand_l.items, u)
            its += at_time(Kin.items, u) if u < 1.05 else knife_hand(u)
            if u > t_trim + 0.05:
                k = ss((u - t_trim - 0.05) / 0.7)
                c = tip + (np.array([1210.0, 700.0]) - tip) * k
                its += [(it[0], np.asarray(it[1]) + c) + tuple(it[2:]) for it in NP]
            its += ch3_fix(at_time(Cq, u), ch3_cam(S, u))
            return its
        S.dyn = dyn
        S.cam = lambda u: (1.0 + 0.08 * ss(u / S.dur), 980 + 40 * ss(u / S.dur), 540, )
        S.night = 0.42
    out.append(ch3_shot(cut(36, 'and Snorri pauses'), d_parings, '075 trim the nails of the dead', 392))

    # ------------------------------------------------------------------ p37
    # 076 Who steers it depends on whom you ask: two helms side by side, each inked as its teller is named.
    def d_steers(S):
        sk = S.sk
        sk.on(10)
        i0 = len(sk.items)
        cards.versions_table(sk, 'steers', t0=-0.6, dur=3.0)
        t1 = S.t(w(37, 'in Snorri'))
        t2 = S.t(w(37, "the Seeress's poem"))

        def fn(x, y):
            if y < 236:
                return None
            return 0 if x < 960 else 1
        fn.times = {0: t1 - 0.1, 1: t2 - 0.1}
        ch3_retime(sk, i0, fn)
        # full build 1 (Kokoro voice, Gemini): the right helm was still drawing at the cut; ink each helm in ~1.3 s
        for key, tk in ((0, t1 - 0.1), (1, t2 - 0.4)):
            idx = [j for j in range(i0, len(sk.items)) if (sk.items[j][0] == 't'
                   or (np.ptp(np.asarray(sk.items[j][1], float)[:, 0]) <= 1300
                       and np.ptp(np.asarray(sk.items[j][1], float)[:, 1]) <= 500)) and fn(*_centre(sk.items[j])) == key]
            ch3_retime_span(sk, idx, tk, 1.6)
        # fix round 1: the card stays whole in the frame (it was pushed off-frame); a small lean toward each helm
        S.cam = lambda u: env(u, [(0, (1.0, 960, 540)), (t1, (1.02, 940, 545)), (t2 - 0.3, (1.02, 945, 545)),
                                  (t2 + 1.0, (1.025, 980, 545)), (S.dur, (1.03, 975, 545))])
        S.night = NIGHT_CARD
    out.append(ch3_shot(ps(37) - 0.25, d_steers, '076 who steers: two helms', 401))

    # 077 ... a ship comes over the sea with Loki, free of his cave at last, standing at the helm: Loki at the steering
    # oar on the dark sea, a broken iron band on his wrist, the crew behind him in grey silhouette; push in on his face.
    def d_loki_helm(S):
        sk = S.sk
        an = sets.set_sea(sk, 'dark', t0=-0.8, dur=1.0, layer=0)
        hy = an['horizon']
        sx, sy = 1000, hy + 150
        ss_ = 1.7
        Fs = B.longship('side', 'naglfar', steering=False)
        sk.on(30)
        sk.at(-0.5)
        i0 = len(sk.items)
        B.put(sk, Fs, sx, sy, ss_)
        sk.squeeze(i0, -0.5, 0.8)
        helm = B.anchor(Fs, 'helm', sx, sy, ss_)
        deck = [B.anchor(Fs, 'deck', sx, sy, ss_)] if False else [tuple(np.array(p) * ss_ + (sx, sy)) for p in Fs.anchors['deck']]
        crew = []
        for j, p in enumerate(deck[2:-1:2]):
            crew += ch3_build(cast.crowd('crew', 'stand', variant=j % 5, mode='grey'), p[0], p[1] + 6, 0.95, 1,
                              14 + 0.1 * j, t0=0.5 + 0.15 * j, dur=0.6)
        sk.items += crew
        Fl = cast.loki('steer', dress='oar')
        L = ch3_build(Fl, helm[0], helm[1] + 4, 1.2, 1, 40, t0=0.6, dur=1.2)
        sk.items += L
        head = cast.anchor(Fl, 'head', helm[0], helm[1] + 4, 1.2, 1)
        t_helm = S.t(w(37, 'standing at the helm'))
        S.dyn = lambda u: an['dyn']['swell'](u) if 'dyn' in an and 'swell' in an['dyn'] else []
        S.cam = lambda u: env(u, [(0, (1.0, 960, 560)), (t_helm - 1.6, (1.25, head[0] + 120, head[1] + 120)),
                                  (S.dur, (1.85, head[0] + 40, head[1] + 60))])
        S.night = 0.55
    out.append(ch3_shot(cut(37, 'with Loki'), d_loki_helm, '077 Loki at the helm of Naglfar', 402))

    # ------------------------------------------------------------------ p38
    rider_cells = []

    def rider_cell(ph):
        q = Sketch(8)
        q.on(10)
        q.at(-10)
        Hs = cast.horse(ph, 'gallop')
        B.put(q, B.silhouette(Hs), 0, 0, 1.0)
        sad = cast.anchor(Hs, 'withers', 0, 0, 1.0, 1)
        q.on(11)
        cast.mount(q, cast.crowd('fire_rider', 'ride_lean', int(ph * 10) % 5, mode='ink'), (sad[0] - 30, sad[1] + 4),
                   1.0, 1)
        return at_time(q.items, 1e9)

    def ch3_xf(items, s, x, y, f=1, dl=0.0):
        out_ = []
        for it in items:
            k = it[0]
            P = np.asarray(it[1], float) * (f * s, s) + (x, y)
            if k in ('s', 'r'):
                out_.append((k, P, it[2] * s ** 0.6) + tuple(it[3:-1]) + (it[-1] + dl,))
            else:
                out_.append((k, P) + tuple(it[2:-1]) + (it[-1] + dl,))
        return out_

    # 078 From the south the sky splits, and through the gap ride the sons of Muspell behind Surt ... whose sword is
    # brighter than the sun: the sky tears along a jagged line; riders in silhouette pour through the bright gap and
    # down; ahead of them the tall dark figure of Surt, his sword bare paper, the brightest thing on the page.
    def d_split(S):
        sk = S.sk
        t_split = S.t(w(38, 'the sky splits'))
        t_ride = S.t(w(38, 'ride the sons'))
        t_surt = S.t(w(38, 'behind Surt'))
        t_sword = S.t(w(38, 'whose sword'))
        # fix round 1: the smoke-dark sky and the land are there at the cut; only the tear inks, on 'the sky splits'
        an = sets.set_sky(sk, 'split', pre=True, layer=0)
        i0, i1 = an['items']
        ch3_retime_span(sk, [j for j in range(i0, i1) if sk.items[j][-3] in (1, 2)], max(0.2, t_split - 0.1), 1.0)
        gx, gy = an['gap']
        if not rider_cells:
            rider_cells.extend(rider_cell(p) for p in (0.1, 0.35, 0.6, 0.85))
        rng = np.random.default_rng(38)
        riders = [(t_ride - 0.3 + 0.42 * j + rng.uniform(0, 0.15), (-1) ** j * rng.uniform(120, 420), rng.uniform(0, 3.99))
                  for j in range(11)]
        sx, sy = 1480, 1000
        sk.on(70)
        sk.at(t_surt - 0.1)
        i0 = len(sk.items)
        tip = cast.surt(sk, sx, sy, 1.55, -1, 'raised')
        sk.squeeze(i0, t_surt - 0.1, t_surt + 0.9)
        # fix round 1: his dark body comes with its paper (no pale ghost of him before the ink)
        for j in range(i0, len(sk.items)):
            it = sk.items[j]
            if it[0] in ('f', 'k', 'q'):
                sk.items[j] = it[:-2] + (t_surt - 0.1, 0.3)
        sk.on(69)
        sk.at(t_sword)
        sk.glow(ellpoly(tip[0] + 70, tip[1] + 160, 160, 300, 30), a=0.9, dur=1.0)
        sk.on(90)
        # fix round 1: the label was covered by the riders: now on a paper tab at the upper left, under the tear, where
        # no rider passes
        Lb = ch3_screen_label('Surt', 140, 390, t_surt + 0.3, size=48, sub='and the sons of Muspell', anchor='lm',
                              lift=0.5)
        D = S.dur

        def dyn(u):
            its = []
            for (t0r, dx, ph0) in riders:
                k = (u - t0r) / 4.2
                if k <= 0 or k >= 1.2:
                    continue
                x = gx + dx * (0.3 + k) - 700 * k
                y = gy + 30 + 720 * k ** 1.25
                s_ = 0.22 + 0.62 * k
                cell = rider_cells[int(ph0 + u * 6) % 4]
                its += ch3_xf(cell, s_, x, y, -1, dl=20 + 30 * k)
            its += ch3_fix(at_time(Lb, u), ch3_cam(S, u))
            return its
        S.dyn = dyn
        S.cam = lambda u: env(u, [(0, (1.15, 960, 400)), (t_ride + 0.5, (1.15, 940, 420)), (t_surt + 1.0, (1.0, 960, 540)),
                                  (D, (1.04, 1000, 560))])
        S.night = 0.66
    out.append(ch3_shot(ps(38) - 0.25, d_split, '078 the sky splits: Surt and the sons of Muspell', 411))

    # 079 ... and the bridge of the gods, the rainbow, breaks under them: Bifrost as an arc of fine strands (no colour),
    # small riders crossing it; it breaks and the strands fall; the camera follows one strand down.
    def d_bifrost(S):
        sk = S.sk
        an = sets.set_sky(sk, 'bifrost', pre=True, layer=0)
        bridge = an['dyn']['bridge']
        bx, by = an['break']
        t_br = S.t(w(38, 'breaks under them'))
        kf = lambda u: ss((u - t_br + 0.1) / 2.6)
        lab = Sketch(5)
        lab.on(90)
        ch3_label(lab, 'Bifrost', 150, 940, size=46, t0=0.6, sub='the bridge of the gods', anchor='lm', lift=0.45)
        Lb = lab.items
        cx, cy, rx, ry = 960, 1180, 1920 * 0.6, 900
        if not rider_cells:
            rider_cells.extend(rider_cell(p) for p in (0.1, 0.35, 0.6, 0.85))

        def dyn(u):
            k = kf(u)
            its = bridge(u, k=k)
            for j in range(7):
                a = math.radians(200 + ((u * 9 + j * 19) % 140))
                if abs(math.degrees(a) - 270 - 10) < 14 and k > 0:
                    continue
                x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
                fall = 0.0 if k <= 0 or abs(x - bx) > 260 else 900 * k ** 1.5
                its += ch3_xf(rider_cells[int(u * 6 + j) % 4], 0.2, x, y - 4 + fall, 1, dl=20)
            its += ch3_fix(at_time(Lb, u), ch3_cam(S, u))
            return its
        S.dyn = dyn
        S.cam = lambda u: env(u, [(0, (1.0, 960, 540)), (t_br + 0.2, (1.1, bx, 470)), (S.dur, (1.1, bx + 30, 640))])
        S.night = 0.6
    out.append(ch3_shot(cut(38, 'and the bridge of the gods'), d_bifrost, '079 Bifrost breaks', 412))

    # ------------------------------------------------------------------ p39
    # 080 Only now does Heimdall, the watchman of the gods, stand up and blow the horn: Heimdall on his stone seat by the
    # roots of the ash; he stands at 'stand up' and lifts the long horn at 'blow the horn'; the camera rises with it.
    def d_heimdall(S):
        sk = S.sk
        an = sets.set_tree(sk, 'roots', t0=-1.9, dur=2.2, layer=0)        # roots and seat mostly there at the cut
        st_x, st_y = an['seat']
        fx, fy = an['stand']
        t_up = S.t(w(39, 'stand up'))
        t_horn = S.t(w(39, 'blow the horn'))
        hs = 1.5
        A = ch3_build(cast.young_god('seated', as_='heimdall'), st_x, st_y + 62, hs, 1, 20, t0=0.3, dur=1.0)
        Bs = ch3_build(cast.young_god('stand', as_='heimdall'), fx - 120, fy, hs, 1, 20)
        Fh = cast.young_god('rise_horn', as_='heimdall')
        C = ch3_build(Fh, fx - 120, fy, hs, 1, 20)
        head = cast.anchor(Fh, 'head', fx - 120, fy, hs, 1)
        lab = Sketch(5)
        lab.on(90)
        ch3_label(lab, 'Heimdall', 1560, 170, size=46, t0=0.6, sub='the watchman of the gods', lift=0.5)
        Lb = lab.items
        S.dyn = lambda u: ch3_phases(u, [(-1, A), (t_up, Bs), (t_horn, C)]) + ch3_fix(at_time(Lb, u), ch3_cam(S, u))
        c0 = lambda u: env(u, [(0, (1.2, fx - 140, fy - 230)), (t_up, (1.2, fx - 140, fy - 240)),
                               (t_horn + 1.2, (1.3, fx - 60, head[1] + 40)), (S.dur, (1.32, fx - 40, head[1] + 20))])
        # fix round 1: never past the set's right edge (a bare strip of paper showed at the right)
        S.cam = lambda u: (c0(u)[0], min(c0(u)[1], 2010 - 960 / c0(u)[0]), c0(u)[2])
        S.night = 0.45
    out.append(ch3_shot(ps(39) - 0.25, d_heimdall, '080 Heimdall stands and lifts the horn', 421))

    # 081 ... loud blows Heimdall, the horn is aloft: (fix round 1: one clean move, no insets) Heimdall alone on a rock
    # at the left edge of one wide landscape, the horn up; the sound goes out as widening ink arcs across the open sky
    # and over the far world on the horizon: a farmstead, a reach of sea, a hall, each catching a pulse of light as an
    # arc passes it. The camera pulls back from the horn to the whole width. The quote sits at the top of the screen.
    def d_horn(S):
        sk = S.sk
        an = sets.set_tree(sk, 'whole', pre=True, x0=-60, width=2040, layer=0, seed=309)
        gfn = an['ground']
        hs = 1.0
        rx_, ry_ = 250, gfn(250) + 30
        sk.on(4).at(-50)
        sets.rock(sk, rx_, ry_, 230, 84, a=1.0, wa=0.45, cracks=2, w=2.6)
        fy = ry_ - 78
        Fh = cast.young_god('rise_horn', as_='heimdall')
        sk.items += ch3_build(Fh, rx_ - 20, fy, hs, 1, 20)
        bell = cast.anchor(Fh, 'horn_bell', rx_ - 20, fy, hs, 1)
        feats = ch3_far_world(sk, gfn, farm=820, sea=(1170, 1530), hall=1730, layer=6)
        q = Sketch(5)
        q.on(80)
        cards.quote_strip(q, cards.QUOTES['081'][1], cards.QUOTES['081'][2], t0=S.t(w(39, 'loud blows')) - 0.1, dur=1.4,
                          y=185, lift=0.5)
        Q = q.items
        t0w, period, speed = 0.25, 0.42, 620.0
        dists = [math.hypot(fx - bell[0], fy_ - bell[1]) for (fx, fy_) in feats]

        def dyn(u):
            its = ch3_soundwaves(bell[0], bell[1], u, t0w, period=period, n=16, r0=50, speed=speed, L=60,
                                 ang=(-52, 38), a=0.9, reach=2300)
            for (fx, fy_), dd in zip(feats, dists):
                pulse = 0.0
                for jj in range(16):
                    r = 50 + (u - (t0w + jj * period)) * speed
                    if r > 0:
                        pulse = max(pulse, 1 - abs(r - dd) / 90.0)
                if pulse > 0:
                    its.append(('w', ellpoly(fx, fy_ - 30, 150, 70, 24), GLOW, 0.5 * pulse, 9))
            its += ch3_fix(at_time(Q, u), ch3_cam(S, u))
            return its
        S.dyn = dyn
        S.cam = lambda u: env(u, [(0, (1.5, 600, bell[1] + 110)), (0.5, (1.5, 610, bell[1] + 105)),
                                  (3.6, (1.0, 960, 540)), (S.dur, (1.0, 960, 548))])
        S.night = 0.45
    out.append(ch3_shot(cut(39, 'and the Seeress says'), d_horn, '081 loud blows Heimdall', 422))

    # ------------------------------------------------------------------ p40
    # 082 Odin rides to the well of Mimir to ask for advice one last time: Odin kneels at the dark well under the arching
    # root, his eight-legged horse standing behind him; a head is suggested in the water by three strokes only.
    def d_well(S):
        sk = S.sk
        an = sets.set_tree(sk, 'well', t0=-1.2, dur=2.0, layer=0)         # the well mostly there at the cut
        kx, ky = an['kneel']
        wx, wy, wrx, wry = an['water']
        t_adv = S.t(w(40, 'to ask for advice'))
        Hs = B.sleipnir(0.0, 'stand')
        hx_ = kx - 290
        sk.items += ch3_build(Hs, hx_, an['ground'](hx_) + 6, 0.8, 1, 20, t0=0.2, dur=1.2, rig='beasts')
        sk.items += ch3_build(cast.odin('kneel'), kx, ky, 1.2, 1, 40, t0=0.4, dur=1.2)
        head = an['dyn']['head']
        lab = Sketch(5)
        lab.on(90)
        ch3_label(lab, 'Mimir', 1560, 170, size=46, t0=S.t(w(40, 'the well of Meemir')), sub="Mimir's well", lift=0.5)
        Lb = lab.items
        S.dyn = lambda u: head(min(1.0, max(0.0, (u - t_adv) / 1.4))) + ch3_fix(at_time(Lb, u), ch3_cam(S, u))
        S.cam = drift(1.0, (900, 560), 1.4, (wx - 80, wy - 70), S.dur)
        S.night = 0.45
    out.append(ch3_shot(ps(40) - 0.25, d_well, "082 Odin at Mimir's well", 431))

    # 083 ... and the ash tree Yggdrasil, which holds the worlds in its branches, shivers from root to crown, old as it
    # is: the whole ash, small worlds among its branches; the whole drawing shivers and a few leaves fall; a long tilt
    # up the trunk with a slight tremor.
    def d_tree_shiver(S):
        sk = S.sk
        an = sets.set_tree(sk, 'whole', t0=-1.0, dur=1.2, layer=0)
        tx, ty = an['tree_base']
        t_sh = S.t(w(40, 'shivers from root'))
        # fix round 1: the tree is scaled to stand whole in the frame (from its roots to the top of its crown, inside
        # the edges), and the camera arrives at that whole view before it shivers
        Fy = B.yggdrasil(worlds=True)
        P1 = np.vstack([np.asarray(it[1], float) for it in B.items(Fy, 0, 0, 1.0, 1, 30) if it[0] != 't'])
        (bx0, by0), (bx1, by1) = P1.min(0), P1.max(0)
        st = min(0.86, (ty - 46) / max(1.0, -by0), 1840 / max(1.0, bx1 - bx0))
        Tin = [it[:-2] + (it[-2] - 1.8, it[-1]) for it in ch3_build(Fy, tx, ty, st, 1, 30, t0=0.0, dur=2.8, rig='beasts')]
        # (built from 0 and moved 1.8 s earlier: about two thirds inked at the cut)
        top = ty + by0 * st
        lab = Sketch(5)
        lab.on(90)
        ch3_label(lab, 'Yggdrasil', 150, 960, size=46, t0=0.6, anchor='lm', lift=0.45)
        Lb = lab.items

        def dyn(u):
            k = ss((u - t_sh) / 0.8) * (1 - 0.6 * ss((u - t_sh - 3.0) / 2.0))
            if u < t_sh:
                its = at_time(Tin, u)
            else:
                its = B.yggdrasil_dyn(u, tx, ty, st, shiver=7.0 * k, layer=30, falling=int(14 * min(1, k * 2)),
                                      worlds=True)
            its += ch3_fix(at_time(Lb, u), ch3_cam(S, u))
            return its
        S.dyn = dyn
        trem = lambda u: (3.0 * math.sin(u * 37) * ss((u - t_sh) / 0.6) * (1 - ss((u - t_sh - 3.5) / 2.0)))
        cy_whole = min(540.0, (top + ty) / 2 + 20)
        t_whole = max(1.6, t_sh - 0.4)
        base = lambda u: env(u, [(0, (1.45, tx + 40, ty - 250)), (0.3, (1.45, tx + 40, ty - 255)),
                                 (t_whole, (1.0, tx, cy_whole)), (S.dur, (1.0, tx, cy_whole - 4))])
        S.cam = lambda u: (base(u)[0], base(u)[1] + 0.6 * trem(u + 1.3), base(u)[2] + trem(u))
        S.night = 0.45
    out.append(ch3_shot(cut(40, 'and the ash tree'), d_tree_shiver, '083 Yggdrasil shivers', 432))
    return out
