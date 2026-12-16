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

NIGHT_CARD = 0.3        # cards after the drain: the umber lies over the card paper too (lettering stays legible)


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


def ch3_umber_sky(sk, x0, x1, y0, y1, a=0.85):
    """a deep umber wash over the sky (the night as paint, so that stars can be cut through it as dots of paper)"""
    sk.wash(_rect(x0, y0, x1, y1), DARK, a, dur=0.1)


def ch3_soundwaves(cx, cy, u, t0, period=0.55, n=7, r0=60, speed=520, L=60, ang=(-75, 75), a=0.8):
    """widening ink arcs from a horn's bell at (cx, cy), opening toward +x between angles ang (degrees)"""
    out = []
    if u < t0:
        return out
    for j in range(n):
        tj = t0 + j * period
        if u < tj:
            continue
        r = r0 + (u - tj) * speed
        f = max(0.0, 1.0 - r / 2600.0)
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
        an = sets.set_farm(sk, 'winter', t0=0.05, dur=5.2, layer=0)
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
        ch3_tally(sk, 0.0, max(0.9, t_snow + 0.1), t_war - 0.35)
        S.cam = drift(1.0, (960, 540), 1.07, (990, 545), S.dur)
        S.night = 0.0
    out.append(ch3_shot(cut(29, 'three winters together'), d_tally, '058 tally: three winters and three', 332,
                        drained=None))

    # 059 ... in which no one spares kin: two men of one household, drawn alike, face each other with axes across
    # the threshold; the Seeress's line 'Brothers shall fight and fell each other' as a strip when it is spoken.
    def d_brothers(S):
        sk = S.sk
        an = sets.set_farm(sk, 'yard', t0=0.05, dur=3.6, layer=0)
        (lx, ly), (rx, ry) = an['left'], an['right']
        dx, gy = an['door']
        t_fig = 2.0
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
                          y=232)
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

    # 064 ... and the stars go out: the emptied umber sky; the stars, points of lifted light, go out one by one.
    def d_stars(S):
        sk = S.sk
        an = sets.set_sky(sk, 'dark', t0=0.0, dur=0.6, layer=0)
        rng = np.random.default_rng(64)
        stars = [(rng.uniform(40, 1880), rng.uniform(30, 780), rng.uniform(2.6, 5.4), rng.uniform(0.02, 1.0))
                 for _ in range(75)]
        t_out = S.t(w(31, 'stars go out'))
        kf = lambda u: ss((u - t_out + 0.1) / 3.2) * 1.02
        sk.on(1)
        sk.at(-5)
        ch3_umber_sky(sk, -200, 2120, -200, an['horizon'] - 20, a=0.4)
        sk.wash(_rect(-200, an['horizon'] - 60, 2120, 1300), DARK, 0.55, dur=0.1)
        S.dyn = lambda u: ch3_star_items(stars, u, kf(u), 2)
        S.cam = drift(1.0, (960, 560), 1.07, (960, 470), S.dur)
        S.night = 0.58
    out.append(ch3_shot(cut(31, 'and the stars go out'), d_stars, '064 the stars go out', 343))
    # ------------------------------------------------------------------ p32
    # 065 The sources do not agree on the animal: the versions table, each row inked as its source is named.
    def d_versions_sun(S):
        sk = S.sk
        sk.on(10)
        i0 = len(sk.items)
        r = cards.versions_table(sk, 'wolf_sun', t0=0.0, dur=3.0)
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
        S.cam = drift(1.0, (960, 520), 1.06, (960, 560), S.dur)
        S.night = NIGHT_CARD
    out.append(ch3_shot(ps(32) - 0.25, d_versions_sun, '065 versions: who takes the sun', 351))

    # 066 ... one of Fenrir's brood, born to a giantess in the Iron Wood: the carved stone of the old giantess among
    # bare trunks with the cubs at her knees; a slow push in on the cubs; the line from Voluspa 40 above.
    def d_ironwood(S):
        sk = S.sk
        sk.on(10)
        an = stone.iron_wood(sk, 960, 430, s=1.0, t0=0.0, dur=2.4)
        cx = sum(c[0] for c in an['cubs']) / 3
        cy = an['cubs'][0][1]
        q = Sketch(5)
        q.on(80)
        cards.quote_strip(q, cards.QUOTES['066'][1], cards.QUOTES['066'][2], t0=1.2, dur=1.4, y=955, lift=0.5)
        Q = q.items
        S.dyn = lambda u: ch3_fix(at_time(Q, u), ch3_cam(S, u))
        S.cam = drift(1.0, (960, 500), 1.12, (cx - 120, 480), S.dur)
        S.night = 0.38
    out.append(ch3_shot(cut(32, 'born to a giantess'), d_ironwood, '066 the Iron Wood, carved stone', 352))

    # ------------------------------------------------------------------ p33
    # 067 Garm, the hound at the mouth of the underworld, howls: the hound on its rock at the cave mouth, chained to an
    # iron ring; it throws its head back at 'howls' and the howl goes out in widening arcs. The chain is drawn link by
    # link, one link open; the camera pushes in from the hound to the open link.
    def d_garm(S):
        sk = S.sk
        an = sets.set_helroad(sk, 'cave', t0=0.0, dur=2.6, layer=0)
        hx, hy = an['hound']
        t_howl = S.t(w(33, 'howls'))
        hs = 1.55
        Fa = B.wolf('stand', kind='garm', head=-0.1)
        Fb = B.wolf('howl_stand', kind='garm', jaw=0.5)
        A = ch3_build(Fa, hx - 60, hy, hs, 1, 20, t0=1.6, dur=1.4, rig='beasts')
        Bh = ch3_build(Fb, hx - 60, hy, hs, 1, 20, rig='beasts')
        col = B.anchor(Fa, 'collar', hx - 60, hy, hs, 1)
        colb = B.anchor(Fb, 'collar', hx - 60, hy, hs, 1)
        ring = an['ring']
        mouth = B.anchor(Fb, 'nose', hx - 60, hy, hs, 1)
        t_ch = 3.2
        ca = Sketch(6); ca.on(32); ca.at(t_ch)
        links = B.chain(ca, col, ring, link=20, sag=0.18, open_at=5, col=IRON)
        cb = Sketch(6); cb.on(32); cb.at(-10)
        B.chain(cb, colb, ring, link=20, sag=0.18, open_at=5, col=IRON)
        ol = links[5]
        sk.on(60)
        ch3_label(sk, 'Garm', hx - 60, hy - 380, size=46, t0=0.9, lift=0.55)

        def dyn(u):
            if u < t_howl:
                its = at_time(A, u) + at_time(ca.items, u)
            else:
                its = at_time(Bh, u) + at_time(cb.items, u)
            its += ch3_soundwaves(mouth[0] + 10, mouth[1] - 10, u, t_howl + 0.2, period=0.6, n=5, r0=40, speed=380,
                                  L=40, ang=(-150, -20), a=0.55)
            return its
        S.dyn = dyn
        t_ring = S.t(w(33, 'and the Seeress repeats'))
        S.cam = lambda u: env(u, [(0, (1.0, 960, 540)), (t_howl + 1.0, (1.12, hx + 40, hy - 160)),
                                  (t_ring + 0.4, (1.12, hx + 40, hy - 150)), (S.dur, (1.7, ol[0], ol[1] - 30))])
        S.night = 0.62
    out.append(ch3_shot(ps(33) - 0.25, d_garm, '067 Garm howls; one link open', 361))

    # 068 ... the fetters will burst, and the wolf run free: the refrain strip over the dark of the cave, lettered once
    # and ghosted twice behind itself like a bell; the camera slides along the strip into its echoes.
    def d_refrain(S):
        sk = S.sk
        an = sets.set_helroad(sk, 'cave', pre=True, x0=-200, width=3400, layer=0)
        sk.on(80)
        r = cards.refrain_strip(sk, cards.QUOTES['068'][1][0], 'Voluspa 44, 49, 58 (refrain), tr. Bellows', t0=0.0,
                                dur=3.2, lift=0.7)
        xs = r['xs']
        t_free = S.t(w(33, 'and the wolf run free'))
        S.cam = lambda u: env(u, [(0, (1.0, 960, 540)), (t_free, (1.02, 980, 540)),
                                  (S.dur, (1.02, min(xs[1] - 300, 960 + 900), 540))])
        S.night = 0.62
    out.append(ch3_shot(cut(33, 'the fetters will burst'), d_refrain, '068 refrain: the fetters will burst', 362))

    # ------------------------------------------------------------------ p34
    # 069 The wolf is Fenrir, Loki's son: the family tree; at 'whom the gods bound' a short fettered chain is drawn
    # under FENRIR.
    def d_tree(S):
        sk = S.sk
        sk.on(10)
        r = cards.family_tree(sk, 'loki', t0=0.0, dur=2.4)
        fx, fy = r['pos']['fenrir']
        sk.on(14)
        sk.at(S.t(w(34, 'whom the gods bound')))
        i0 = len(sk.items)
        B.chain(sk, (fx - 110, fy + 110), (fx + 110, fy + 110), link=16, sag=0.12, col=IRON)
        sk.squeeze(i0, S.t(w(34, 'whom the gods bound')), S.t(w(34, 'whom the gods bound')) + 0.9)
        S.cam = drift(1.0, (960, 520), 1.08, (820, 560), S.dur)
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
        sk.on(60)
        ch3_label(sk, 'Tyr', gx - 170, gy - 470, size=40, t0=0.6)
        S.cam = drift(1.3, (gx + 60, gy - 260), 1.7, ((gx + hx) / 2 + 20, hy - 40), S.dur)
        S.night = 0.3
    out.append(ch3_shot(cut(34, 'at the cost of'), d_tyr, "071 Tyr's hand (memory)", 372))

    # 070 ... he comes with his lower jaw scraping the earth and his upper jaw against the sky: Fenrir's head too big
    # for the frame on the far edge of the plain, the lower jaw ploughing a furrow, the upper jaw out of the top; the
    # snapped fetter on the foreleg. The camera tilts up from the jaw on the earth to the jaw in the sky.
    def d_fenrir(S):
        sk = S.sk
        an = sets.set_vigrid(sk, 'empty', t0=0.0, dur=1.6, layer=0)
        gy = 900
        t_up = S.t(w(34, 'his upper jaw'))
        sk.on(40)
        sk.at(0.3)
        i0 = len(sk.items)
        B.fenrir_jaws(sk, 420, gy, f=-1, jaw=0.9)
        sk.squeeze(i0, 0.3, 2.6)
        sk.items[i0:] = [it[:-2] + (0.3, 0.05) if it[0] == 'f' else it for it in sk.items[i0:]]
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
        sk.squeeze(0, 0.0, 0.8)
        t_trim = S.t(w(36, 'untrimmed'))
        hand_l = Sketch(3)
        hand_l.on(20)
        hand_l.at(0.3)
        cast.big_hand_norse(hand_l, 760, 560, s=0.95, pose='open', ang=-0.25, f=1, flip=-1)
        hand_l.squeeze(0, 0.3, 1.2)
        tip = np.array([1085.0, 470.0])

        def knife_hand(u):
            q = Sketch(4)
            q.on(30)
            q.at(-10)
            k = env(u, [(0, 0.0), (t_trim - 0.5, 0.0), (t_trim, 1.0), (t_trim + 0.35, 0.0)])
            cast.big_hand_norse(q, 1400 - 40 * k, 300 + 30 * k, s=0.95, pose='grasp', ang=2.25, f=1, holding='knife')
            return at_time(q.items, 1e9)
        Kin = Sketch(4); Kin.on(30); Kin.at(0.5)
        cast.big_hand_norse(Kin, 1400, 300, s=0.95, pose='grasp', ang=2.25, f=1, holding='knife')
        Kin.squeeze(0, 0.5, 1.4)
        new = Sketch(6); new.on(15); new.at(-10)
        B.nail_parings(new, 0, 0, n=1, s=2.2, spread=0.0, seed=9)
        NP = at_time(new.items, 1e9)
        q = Sketch(5)
        q.on(80)
        cards.caption(q, 'Naglfar: Voluspa 50  ·  the nails: Snorri, Gylfaginning 51', t0=1.0, size=38)
        Cq = q.items

        def dyn(u):
            its = at_time(hand_l.items, u)
            its += at_time(Kin.items, u) if u < 1.5 else knife_hand(u)
            if u > t_trim + 0.05:
                k = ss((u - t_trim - 0.05) / 0.7)
                c = tip + (np.array([1210.0, 700.0]) - tip) * k
                its += [(it[0], np.asarray(it[1]) + c) + tuple(it[2:]) for it in NP]
            its += ch3_fix(at_time(Cq, u), ch3_cam(S, u))
            return its
        S.dyn = dyn
        S.cam = lambda u: (1.0 + 0.08 * ss(u / S.dur), 980 + 40 * ss(u / S.dur), 540, )
        S.night = 0.3
    out.append(ch3_shot(cut(36, 'and Snorri pauses'), d_parings, '075 trim the nails of the dead', 392))

    # ------------------------------------------------------------------ p37
    # 076 Who steers it depends on whom you ask: two helms side by side, each inked as its teller is named.
    def d_steers(S):
        sk = S.sk
        sk.on(10)
        i0 = len(sk.items)
        cards.versions_table(sk, 'steers', t0=0.0, dur=3.0)
        t1 = S.t(w(37, 'in Snorri'))
        t2 = S.t(w(37, "the Seeress's poem"))

        def fn(x, y):
            if y < 236:
                return None
            return 0 if x < 960 else 1
        fn.times = {0: t1 - 0.1, 1: t2 - 0.1}
        ch3_retime(sk, i0, fn)
        S.cam = lambda u: env(u, [(0, (1.0, 960, 540)), (t1, (1.08, 720, 600)), (t2 - 0.3, (1.08, 760, 600)),
                                  (t2 + 1.0, (1.08, 1200, 600)), (S.dur, (1.1, 1220, 600))])
        S.night = NIGHT_CARD
    out.append(ch3_shot(ps(37) - 0.25, d_steers, '076 who steers: two helms', 401))

    # 077 ... a ship comes over the sea with Loki, free of his cave at last, standing at the helm: Loki at the steering
    # oar on the dark sea, a broken iron band on his wrist, the crew behind him in grey silhouette; push in on his face.
    def d_loki_helm(S):
        sk = S.sk
        an = sets.set_sea(sk, 'dark', t0=0.0, dur=1.0, layer=0)
        hy = an['horizon']
        sx, sy = 1000, hy + 150
        ss_ = 1.7
        Fs = B.longship('side', 'naglfar', steering=False)
        sk.on(30)
        sk.at(0.2)
        i0 = len(sk.items)
        B.put(sk, Fs, sx, sy, ss_)
        sk.squeeze(i0, 0.2, 1.4)
        helm = B.anchor(Fs, 'helm', sx, sy, ss_)
        deck = [B.anchor(Fs, 'deck', sx, sy, ss_)] if False else [tuple(np.array(p) * ss_ + (sx, sy)) for p in Fs.anchors['deck']]
        crew = []
        for j, p in enumerate(deck[2:-1:2]):
            crew += ch3_build(cast.crowd('crew', 'stand', variant=j % 5, mode='grey'), p[0], p[1] + 6, 0.95, 1,
                              14 + 0.1 * j, t0=1.0 + 0.15 * j, dur=0.6)
        sk.items += crew
        Fl = cast.loki('steer', dress='oar')
        L = ch3_build(Fl, helm[0], helm[1] + 4, 1.2, 1, 40, t0=1.2, dur=1.2)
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
        an = sets.set_sky(sk, 'split', t0=0.0, dur=max(1.2, t_split + 0.9), layer=0)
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
        sk.on(69)
        sk.at(t_sword)
        sk.glow(ellpoly(tip[0] + 70, tip[1] + 160, 160, 300, 30), a=0.9, dur=1.0)
        sk.on(90)
        lab = Sketch(5)
        lab.on(90)
        ch3_label(lab, 'Surt', 1010, 950, size=48, t0=t_surt + 0.3, sub='and the sons of Muspell', anchor='rm', lift=0.45)
        Lb = lab.items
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
        an = sets.set_tree(sk, 'roots', t0=0.0, dur=2.2, layer=0)
        st_x, st_y = an['seat']
        fx, fy = an['stand']
        t_up = S.t(w(39, 'stand up'))
        t_horn = S.t(w(39, 'blow the horn'))
        hs = 1.5
        A = ch3_build(cast.young_god('seated', as_='heimdall'), st_x, st_y + 62, hs, 1, 20, t0=1.6, dur=1.2)
        Bs = ch3_build(cast.young_god('stand', as_='heimdall'), fx - 120, fy, hs, 1, 20)
        Fh = cast.young_god('rise_horn', as_='heimdall')
        C = ch3_build(Fh, fx - 120, fy, hs, 1, 20)
        head = cast.anchor(Fh, 'head', fx - 120, fy, hs, 1)
        lab = Sketch(5)
        lab.on(90)
        ch3_label(lab, 'Heimdall', 1560, 170, size=46, t0=1.0, sub='the watchman of the gods', lift=0.5)
        Lb = lab.items
        S.dyn = lambda u: ch3_phases(u, [(-1, A), (t_up, Bs), (t_horn, C)]) + ch3_fix(at_time(Lb, u), ch3_cam(S, u))
        S.cam = lambda u: env(u, [(0, (1.2, fx - 140, fy - 230)), (t_up, (1.2, fx - 140, fy - 240)),
                                  (t_horn + 1.2, (1.3, fx - 60, head[1] + 40)), (S.dur, (1.32, fx - 40, head[1] + 20))])
        S.night = 0.45
    out.append(ch3_shot(ps(39) - 0.25, d_heimdall, '080 Heimdall stands and lifts the horn', 421))

    # 081 ... loud blows Heimdall, the horn is aloft: the sound drawn as widening ink arcs from the horn across the whole
    # frame, crossing three small pale vignettes of the world (a farm, the sea, a hall); the camera pulls back with them.
    def d_horn(S):
        sk = S.sk
        an = sets.set_tree(sk, 'roots', pre=True, layer=0)
        fx, fy = an['stand']
        hs = 1.5
        Fh = cast.young_god('rise_horn', as_='heimdall')
        sk.items += ch3_build(Fh, fx - 120, fy, hs, 1, 20)
        bell = cast.anchor(Fh, 'horn_bell', fx - 120, fy, hs, 1) if 'horn_bell' in Fh.anchors else \
            cast.anchor(Fh, 'hand_n', fx - 120, fy, hs, 1)
        # three pale vignettes of the world the sound crosses
        boxes = [(1500, 70, 1840, 250), (1560, 310, 1900, 490), (1500, 550, 1840, 730)]
        sk.on(50)
        for (kind, var), box, t0 in zip((('farm', 'winter'), ('sea', 'dark'), ('hall', 'hel')), boxes, (0.5, 0.9, 1.3)):
            q = Sketch(7)
            q.on(0)
            q.at(-10)
            fn = {'farm': sets.set_farm, 'sea': sets.set_sea, 'hall': sets.set_hall}[kind]
            a2 = fn(q, var, pre=True, pale=0.7, layer=0)
            sets.inset(q, a2, box)
            its = [it[:-3] + (50.1 + 0.05 * it[-3], t0, 0.6) for it in q.items]
            sk.items.append(('f', _rect(*box), 1.0, 50.0, t0, 0.3))
            sk.items += its
        q = Sketch(5)
        q.on(80)
        cards.quote_strip(q, cards.QUOTES['081'][1], cards.QUOTES['081'][2], t0=S.t(w(39, 'loud blows')) - 0.1, dur=1.4,
                          y=955, lift=0.5)
        Q = q.items
        t0w = 0.2
        S.dyn = lambda u: (ch3_soundwaves(bell[0], bell[1], u, t0w, period=0.38, n=16, r0=50, speed=520, L=60,
                                          ang=(-80, 80), a=0.9) + ch3_fix(at_time(Q, u), ch3_cam(S, u)))
        S.cam = drift(1.25, (min(bell[0] + 200, 1220), bell[1] + 60), 1.0, (960, 540), S.dur)
        S.night = 0.45
    out.append(ch3_shot(cut(39, 'and the Seeress says'), d_horn, '081 loud blows Heimdall', 422))

    # ------------------------------------------------------------------ p40
    # 082 Odin rides to the well of Mimir to ask for advice one last time: Odin kneels at the dark well under the arching
    # root, his eight-legged horse standing behind him; a head is suggested in the water by three strokes only.
    def d_well(S):
        sk = S.sk
        an = sets.set_tree(sk, 'well', t0=0.0, dur=2.0, layer=0)
        kx, ky = an['kneel']
        wx, wy, wrx, wry = an['water']
        t_adv = S.t(w(40, 'to ask for advice'))
        Hs = B.sleipnir(0.0, 'stand')
        hx_ = kx - 290
        sk.items += ch3_build(Hs, hx_, an['ground'](hx_) + 6, 0.8, 1, 20, t0=1.0, dur=1.2, rig='beasts')
        sk.items += ch3_build(cast.odin('kneel'), kx, ky, 1.2, 1, 40, t0=1.3, dur=1.2)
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
        an = sets.set_tree(sk, 'whole', t0=0.0, dur=1.2, layer=0)
        tx, ty = an['tree_base']
        t_sh = S.t(w(40, 'shivers from root'))
        Tin = ch3_build(B.yggdrasil(worlds=True), tx, ty, 0.86, 1, 30, t0=0.4, dur=2.6, rig='beasts')
        lab = Sketch(5)
        lab.on(90)
        ch3_label(lab, 'Yggdrasil', 150, 960, size=46, t0=1.0, anchor='lm', lift=0.45)
        Lb = lab.items

        def dyn(u):
            k = ss((u - t_sh) / 0.8) * (1 - 0.6 * ss((u - t_sh - 3.0) / 2.0))
            if u < t_sh:
                its = at_time(Tin, u)
            else:
                its = B.yggdrasil_dyn(u, tx, ty, 0.86, shiver=7.0 * k, layer=30, falling=int(14 * min(1, k * 2)),
                                      worlds=True)
            its += ch3_fix(at_time(Lb, u), ch3_cam(S, u))
            return its
        S.dyn = dyn
        trem = lambda u: (3.0 * math.sin(u * 37) * ss((u - t_sh) / 0.6) * (1 - ss((u - t_sh - 3.5) / 2.0)))
        base = lambda u: env(u, [(0, (1.7, tx + 60, ty - 180)), (t_sh - 0.4, (1.25, tx, ty - 330)),
                                 (t_sh + 2.2, (1.0, tx, 540)), (S.dur, (1.0, tx, 530))])
        S.cam = lambda u: (base(u)[0], base(u)[1] + 0.6 * trem(u + 1.3), base(u)[2] + trem(u))
        S.night = 0.45
    out.append(ch3_shot(cut(40, 'and the ash tree'), d_tree_shiver, '083 Yggdrasil shivers', 432))
    return out
